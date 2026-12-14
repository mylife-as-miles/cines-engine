"""The narration, read by Kokoro (local, Apache-2.0), and its word times on that clock.

  /root/kokoro-venv/bin/python tools/narrate_kokoro.py [audio/vo/script.json] [--voice am_michael] [--only C03_02]
      -> out/vo/lines/<id>.wav (24 kHz, one per line), out/vo/narration.wav (48 kHz mono, 24-bit, lines joined with their
         pauses), audio/vo/lines.json (each line's start and end on the narration clock)
  then (earshot venv, which has transformers):
  /root/leonxlnx/earshot/.venv/bin/python tools/narrate_kokoro.py --words
      -> audio/vo/words.json: Whisper small.en word times per line (each line transcribed on its own, so there are no
         window seams), with the script's own spelling put back where Whisper's words line up with it.

script.json: {"voice": "am_michael", "lines": [{"id", "text", "pause_after", "speed", "say"?}]}. "say" is what Kokoro reads
when it differs from the text (a pronunciation fix); the text stays the script's.
Kokoro models: /root/kokoro-models/kokoro-v1.0.onnx and voices-v1.0.bin (KOKORO_MODEL, KOKORO_VOICES override).
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR_OUT = 48000


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a else default


def speak():
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    script_path = next((a for a in sys.argv[1:] if a.endswith('.json')), os.path.join(ROOT, 'audio/vo/script.json'))
    S = json.load(open(script_path))
    voice = arg('--voice', S.get('voice', 'am_michael'))
    only = arg('--only')
    k = Kokoro(os.environ.get('KOKORO_MODEL', '/root/kokoro-models/kokoro-v1.0.onnx'),
               os.environ.get('KOKORO_VOICES', '/root/kokoro-models/voices-v1.0.bin'))
    os.makedirs(os.path.join(ROOT, 'out/vo/lines'), exist_ok=True)
    lang = 'en-us' if voice.startswith('a') else 'en-gb'
    for ln in S['lines']:
        p = os.path.join(ROOT, 'out/vo/lines', ln['id'] + '.wav')
        if only and ln['id'] not in only.split(','):
            continue
        if not only and os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(script_path):
            continue
        a, sr = k.create(ln.get('say', ln['text']), voice=voice, speed=ln.get('speed', 1.0), lang=lang)
        sf.write(p, a, sr)
        print(ln['id'], f'{len(a) / sr:.2f} s')
    # join: trim each line's own silence to 40 ms each side, then the scripted pause
    parts, t, rows = [], 0.0, []
    for ln in S['lines']:
        a, sr = sf.read(os.path.join(ROOT, 'out/vo/lines', ln['id'] + '.wav'))
        env = np.abs(a) > 10 ** (-48 / 20) * max(1e-9, np.abs(a).max())
        i0, i1 = (np.flatnonzero(env)[[0, -1]] if env.any() else (0, len(a) - 1))
        a = a[max(0, i0 - int(0.04 * sr)):min(len(a), i1 + int(0.04 * sr))]
        import librosa
        a = librosa.resample(a.astype(np.float64), orig_sr=sr, target_sr=SR_OUT)
        rows.append({'id': ln['id'], 'start': round(t, 3), 'end': round(t + len(a) / SR_OUT, 3), 'text': ln['text']})
        parts.append(a); t += len(a) / SR_OUT
        gap = np.zeros(int(ln.get('pause_after', 0.4) * SR_OUT)); parts.append(gap); t += len(gap) / SR_OUT
    y = np.concatenate(parts)
    y *= 10 ** (-1.0 / 20) / max(1e-9, np.abs(y).max())
    os.makedirs(os.path.join(ROOT, 'out/vo'), exist_ok=True)
    sf.write(os.path.join(ROOT, 'out/vo/narration.wav'), y.astype(np.float32), SR_OUT, subtype='PCM_24')
    json.dump({'voice': voice, 'script': os.path.relpath(script_path, ROOT), 'lines': rows}, open(os.path.join(ROOT, 'audio/vo/lines.json'), 'w'), indent=1)
    print(f'narration {t:.2f} s, {len(rows)} lines')


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


def words():
    import numpy as np, librosa, torch
    from transformers import pipeline
    torch.set_num_threads(2)
    L = json.load(open(os.path.join(ROOT, 'audio/vo/lines.json')))
    x, _ = librosa.load(os.path.join(ROOT, 'out/vo/narration.wav'), sr=16000, mono=True)
    asr = pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device='cpu')
    out = []
    for ln in L['lines']:
        a, b = int(max(0, ln['start'] - 0.05) * 16000), int((ln['end'] + 0.05) * 16000)
        r = asr({'raw': x[a:b], 'sampling_rate': 16000}, return_timestamps='word', generate_kwargs={'max_new_tokens': 200})
        got = [(c['text'].strip(), c['timestamp'][0], c['timestamp'][1]) for c in r['chunks'] if c['text'].strip()]
        script = ln['text'].replace('—', ' ').split()
        # put the script's spelling back where the word counts line up one for one
        if len(got) == len(script):
            got = [(s, t0, t1) for s, (_, t0, t1) in zip(script, got)]
        for w, t0, t1 in got:
            t0 = (t0 or 0) + a / 16000; t1 = (t1 if t1 is not None else (t0 + 0.3)) + a / 16000
            out.append({'w': w, 't0': round(t0, 3), 't1': round(min(t1, ln['end'] + 0.05), 3), 'line': ln['id']})
        print(ln['id'], len(got), 'words' + ('' if len(got) == len(script) else f' (script has {len(script)})'))
    json.dump({'source': 'out/vo/narration.wav (Kokoro ' + L['voice'] + ')', 'cuts_src_s': [], 'words': out},
              open(os.path.join(ROOT, 'audio/vo/words.json'), 'w'), indent=0)
    print(len(out), 'words')


if __name__ == '__main__':
    words() if '--words' in sys.argv else speak()
