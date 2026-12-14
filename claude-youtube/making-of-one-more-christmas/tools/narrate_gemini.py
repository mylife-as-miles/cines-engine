"""The narration, read by Gemini text-to-speech (the author's choice: voice Leda), and its word times on that clock.

  python3 tools/narrate_gemini.py [audio/vo/script.json] [--only C01,C02] [--force]
      -> out/vo/chapters/<C01>.wav (one request per chapter, so the reading flows), out/vo/narration.wav (48 kHz mono,
         24-bit: the chapters joined with their closing pause), audio/vo/lines.json (each chapter's start and end)
  /root/leonxlnx/earshot/.venv/bin/python tools/narrate_gemini.py --words [--only C02,C22 | --only -]
      -> audio/vo/words.json: Whisper small.en word times per chapter (each chapter cut at its pauses into pieces of at
         most 24 s), with the script's own spelling put back on the words that line up with it (difflib on the lowered
         words), so captions and word anchors read as written. --only re-times just those chapters after a re-voice or
         an added chapter; the others keep their words, moved to their chapter's new start and its air
         (audio/vo/lines_prev.json, written by the join, holds the clock the old words were on); --only - keeps them all.

script.json "air": {"C13": [[37.708, 0.15]]} puts that much silence into a chapter at that point of its own reading (the
seconds from its first sound, before any air), where a film clip needs a longer pause to play in. script.json "cut":
{"C05": [[7.072, 9.192]]} takes that span out of a chapter's reading (its own time, before air; cut in pauses), so a
wrong clause can be dropped without a new paid take; air times are then on the cut chapter's clock. A chapter with a
new cut is re-timed with --words --only <it>.

script.json: {"voice": "Leda", "style": "...", "lines": [{"id", "chapter", "text", "say"?, "pause_after"}]}. A line's "say"
is what is sent when it must be spelled for the ear ("Sin-eez engine"); its "text" stays the script's. The direction
("style") rides in a speech_metadata annotation, so it is never read aloud. Model gemini-3.8-flash-tts on the
Interactions API; the key comes from GEMINI_API_KEY or the session's network secret for generativelanguage.googleapis.com.
"""
import base64, difflib, json, os, re, subprocess, sys, time, urllib.error, urllib.request, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
MODEL = 'gemini-3.8-flash-tts'
SR_OUT = 48000


def arg(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def script():
    p = next((a for a in sys.argv[1:] if a.endswith('.json')), os.path.join(ROOT, 'audio/vo/script.json'))
    return p, json.load(open(p))


def chapters(S):
    out = {}
    for ln in S['lines']:
        out.setdefault('C%02d' % ln['chapter'], []).append(ln)
    return out


def tts(text, voice, style):
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    body = {'model': MODEL, 'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': voice}]},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': text,
                       'annotations': [{'type': 'speech_metadata', 'style': style}]}]}]}
    h = {'Content-Type': 'application/json'}
    if key:
        h['x-goog-api-key'] = key
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method='POST', headers=h)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            resp = json.load(r)
    except urllib.error.HTTPError as e:      # no automatic retry: a cap or a refusal is reported, not repeated
        raise SystemExit(f'HTTP {e.code}: ' + e.read().decode('utf-8', 'replace')[:400])
    blocks = [c for st in resp.get('steps', []) if st.get('type') == 'model_output' for c in st.get('content', []) if c.get('type') == 'audio']
    if not blocks:
        raise SystemExit('no audio: ' + json.dumps(resp)[:400])
    return base64.b64decode(blocks[-1]['data']), blocks[-1].get('mime_type', '')


def speak():
    import numpy as np, soundfile as sf, librosa
    sp, S = script()
    voice, style = S.get('voice', 'Leda'), S.get('style', 'warm, clear explainer narration')
    only = arg('--only')
    C = chapters(S)
    os.makedirs(os.path.join(ROOT, 'out/vo/chapters'), exist_ok=True)
    for cid, lines in C.items():
        dst = os.path.join(ROOT, 'out/vo/chapters', cid + '.wav')
        if only and cid not in only.split(','):
            continue
        if os.path.exists(dst) and '--force' not in sys.argv:
            continue
        text = '\n'.join(l.get('say', l['text']) for l in lines)
        raw, mime = tts(text, voice, style)
        if raw[:4] == b'RIFF':
            open(dst, 'wb').write(raw)
        else:
            rate = int(mime.split('rate=')[1].split(';')[0]) if 'rate=' in mime else 24000
            with wave.open(dst, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
        print(cid, f'{sf.info(dst).duration:.1f} s, {len(text.split())} words')
    lead = float(arg('--lead', S.get('lead_s', 0)))        # silence before the first word (the cold open plays there)
    parts, t, rows = [np.zeros(int(lead * SR_OUT))], lead, []
    for cid, lines in C.items():
        p = os.path.join(ROOT, 'out/vo/chapters', cid + '.wav')
        if not os.path.exists(p):
            continue
        a, sr = sf.read(p)
        env = np.abs(a) > 10 ** (-48 / 20) * max(1e-9, np.abs(a).max())
        i0, i1 = np.flatnonzero(env)[[0, -1]]
        a = a[max(0, i0 - int(0.04 * sr)):min(len(a), i1 + int(0.06 * sr))]
        a = librosa.resample(a.astype(np.float64), orig_sr=sr, target_sr=SR_OUT)
        cut = sorted(S.get('cut', {}).get(cid, []))           # [t0, t1]: a span taken out of the reading (the chapter's
        for c0, c1 in reversed(cut):                           # own time), to correct a line without a new paid take;
            x = int(0.008 * SR_OUT); r = np.linspace(1.0, 0.0, x)   # cut in pauses, joined with an 8 ms crossfade
            k0, k1 = int(c0 * SR_OUT), min(len(a), int(c1 * SR_OUT))
            if k1 >= len(a):
                a = a[:k0].copy(); a[-x:] *= r
            else:
                a = np.concatenate([a[:k0 - x], a[k0 - x:k0] * r + a[k1 - x:k1] * r[::-1], a[k1:]])
        air = sorted(S.get('air', {}).get(cid, []))           # [t, s]: s seconds of silence put in at t (the chapter's
        for at, s in reversed(air):                            # own time after any cut, before any air) for a clip's pause
            k = int(at * SR_OUT); a = np.concatenate([a[:k], np.zeros(int(s * SR_OUT)), a[k:]])
        rows.append({'id': cid, 'start': round(t, 3), 'end': round(t + len(a) / SR_OUT, 3),
                     'text': ' '.join(l['text'] for l in lines), 'lines': [l['id'] for l in lines], 'air': air,
                     **({'cut': cut} if cut else {})})
        parts.append(a); t += len(a) / SR_OUT
        gap = np.zeros(int(lines[-1].get('pause_after', 1.0) * SR_OUT)); parts.append(gap); t += len(gap) / SR_OUT
    y = np.concatenate(parts)
    y *= 10 ** (-1.0 / 20) / max(1e-9, np.abs(y).max())
    sf.write(os.path.join(ROOT, 'out/vo/narration.wav'), y.astype(np.float32), SR_OUT, subtype='PCM_24')
    lp = os.path.join(ROOT, 'audio/vo/lines.json')
    if os.path.exists(lp):                                   # the clock the timed words were made on, for --words --only
        prev = os.path.join(ROOT, 'audio/vo/lines_prev.json')
        if not os.path.exists(prev):
            os.replace(lp, prev)
    json.dump({'voice': voice, 'engine': 'gemini ' + MODEL, 'script': os.path.relpath(sp, ROOT), 'lines': rows}, open(lp, 'w'), indent=1)
    print(f'narration {t:.2f} s, {len(rows)} chapters')


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))


def pieces(y, sr, maxlen=24.0, minpause=0.18):
    """Cut a chapter at its pauses into pieces of at most maxlen seconds (Whisper's long-audio chunking looped and doubled
    passages on whole chapters; short pieces cut at silence have neither problem)."""
    import numpy as np
    hop = int(0.01 * sr); fr = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    quiet = fr < max(1e-6, fr.max()) * 10 ** (-38 / 20)
    gaps, i = [], 0
    while i < len(quiet):                       # pause centres (s) of runs of quiet frames at least minpause long
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) * 0.01 >= minpause:
                gaps.append((i + j) / 2 * 0.01)
            i = j
        else:
            i += 1
    cuts, start, dur = [0.0], 0.0, len(y) / sr
    while dur - start > maxlen:
        cand = [g for g in gaps if start + 4 < g <= start + maxlen]
        start = cand[-1] if cand else start + maxlen
        cuts.append(start)
    return cuts + [dur]


def unair(a, air):
    """A time on an aired chapter clock (seconds from its start) back to the chapter's own time."""
    cum = 0.0
    for at, s in sorted(air):
        if a >= at + cum + s:
            cum += s
        elif a >= at + cum:
            return at
    return a - cum


def reair(r, air):
    return r + sum(s for at, s in air if at <= r)


def words():
    import numpy as np, librosa
    L = json.load(open(os.path.join(ROOT, 'audio/vo/lines.json')))
    x, _ = librosa.load(os.path.join(ROOT, 'out/vo/narration.wav'), sr=16000, mono=True)
    asr = None
    out = []
    only = arg('--only')            # --only C13,C22 re-times those; --only - keeps every chapter's words (after added air)
    only = only.split(',') if only else None
    kept, prev = {}, {}
    if only:        # re-time only these chapters; the others keep their words, moved to the chapter's new start and air
        prev_p = os.path.join(ROOT, 'audio/vo/lines_prev.json')
        prev = {r['id']: r for r in json.load(open(prev_p))['lines']}
        for w in json.load(open(os.path.join(ROOT, 'audio/vo/words.json')))['words']:
            kept.setdefault(w['chapter'], []).append(w)
    for ch in L['lines']:
        if only and ch['id'] not in only and ch['id'] in kept and ch['id'] in prev:
            p, n = prev[ch['id']], ch
            mv = lambda tt: round(n['start'] + reair(unair(tt - p['start'], p.get('air', [])), n.get('air', [])), 3)
            for w in kept[ch['id']]:
                out.append({'w': w['w'], 't0': mv(w['t0']), 't1': mv(w['t1']), 'chapter': ch['id']})
            print(ch['id'], f"kept {len(kept[ch['id']])} words, moved {n['start'] - p['start']:+.3f} s" + (f", air {n.get('air')}" if n.get('air') else ''), flush=True)
            continue
        if asr is None:
            import torch
            from transformers import pipeline
            torch.set_num_threads(2)
            asr = pipeline('automatic-speech-recognition', model='openai/whisper-small.en', device='cpu')
        a, b = int(max(0, ch['start'] - 0.05) * 16000), int((ch['end'] + 0.05) * 16000)
        y = x[a:b]; cuts = pieces(y, 16000)
        got = []
        for p0, p1 in zip(cuts[:-1], cuts[1:]):
            seg = y[int(p0 * 16000):int(p1 * 16000)]
            r = asr({'raw': seg, 'sampling_rate': 16000}, return_timestamps='word', generate_kwargs={'max_new_tokens': 220})
            for c in r['chunks']:
                if not c['text'].strip():
                    continue
                t0 = (c['timestamp'][0] or 0) + p0
                t1 = (c['timestamp'][1] if c['timestamp'][1] is not None else (c['timestamp'][0] or 0) + 0.3) + p0
                got.append([c['text'].strip(), t0, min(t1, p1)])
        want = ch['text'].replace('—', ' ').split()
        sm = difflib.SequenceMatcher(a=[norm(g[0]) for g in got], b=[norm(w) for w in want], autojunk=False)
        fixed = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    got[i1 + k][0] = want[j1 + k]; fixed += tag == 'replace'
        for w, t0, t1 in got:
            out.append({'w': w, 't0': round(t0 + a / 16000, 3), 't1': round(t1 + a / 16000, 3), 'chapter': ch['id']})
        print(ch['id'], f'{len(cuts) - 1} pieces, {len(got)} words heard, {len(want)} in the script, {fixed} respelled, ratio {sm.ratio():.3f}', flush=True)
    json.dump({'source': 'out/vo/narration.wav (' + L.get('engine', '') + ', ' + L['voice'] + ')', 'cuts_src_s': [], 'words': out},
              open(os.path.join(ROOT, 'audio/vo/words.json'), 'w'), indent=0)
    prev_p = os.path.join(ROOT, 'audio/vo/lines_prev.json')
    if os.path.exists(prev_p):
        os.remove(prev_p)                                    # the words now sit on the current clock
    print(len(out), 'words')


if __name__ == '__main__':
    words() if '--words' in sys.argv else speak()
