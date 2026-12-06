#!/usr/bin/env python3
"""Voice-over for the Brain Dose sample: voice every script line three times, check the takes, assemble the read.

    python3 tools/vo.py speak                 # 3 takes per line -> audio/vo/takes/{id}_t{n}.wav (skips takes that exist)
    $EP tools/vo.py check                     # Whisper word check + earshot rank + pace/pitch -> audio/vo/check.json
    $EP tools/vo.py assemble                  # picks -> audio/vo/vo.wav (48 kHz), words.json, lines.json

$EP is the earshot venv python (/home/user/leonxlnx/earshot/.venv/bin/python): torch, transformers, librosa, soxr.

Voice: Quiet Essayist (US), Gemini voice design, model gemini-3.8-flash-tts (see audio/voice/voices.json). The line
goes in `text`; its direction goes in a speech_metadata annotation (`style`), so the direction is never spoken. The
key comes from the environment's network secret (x-goog-api-key is added on the way out); this script never sees it.
Every request is logged (no key, no audio) to audio/vo/takes/requests.jsonl.

Script: design/brain_sample_script.json (lines with id/text/style/beat; pauses after a line, in seconds, for the gags).
Gaps between the other lines are GAP below. All times in words.json / lines.json are in vo.wav time, in seconds.
"""
import base64, json, os, re, subprocess, sys, time, wave, difflib
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SCRIPT = os.path.join(ROOT, 'design', 'brain_sample_script.json')
VO = os.path.join(ROOT, 'audio', 'vo')
TAKES = os.path.join(VO, 'takes')
BASE = 'https://generativelanguage.googleapis.com/v1beta'
MODEL = 'gemini-3.8-flash-tts'
VOICE = json.load(open(os.path.join(ROOT, 'audio', 'voice', 'voices.json')))['us']['id']
N_TAKES = 3
SR = 48000

HEAD = 0.50          # silence before the first word
TAIL = 2.20          # "hold to the end, with room after the line"
GAP = 0.55           # between lines where the script names no pause
GAP_AFTER = {'B01': 0.95}   # "Mostly." is "a beat late"
RANK_QUERY = 'a calm, warm male narrator speaking clearly and unhurried, close to the microphone'
RANK_BAD = 'a glitchy, robotic or distorted synthetic voice'
PICKS = {}           # manual overrides: {'B03': 2}


def load_script():
    return json.load(open(SCRIPT))


# ---------------------------------------------------------------- speak
def call(body):
    h = {'Content-Type': 'application/json'}
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if key:
        h['x-goog-api-key'] = key
    data = json.dumps(body).encode()
    err = None
    for attempt in range(5):
        req = urllib.request.Request(BASE + '/interactions', data=data, method='POST', headers=h)
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                return json.loads(r.read() or b'{}')
        except urllib.error.HTTPError as e:
            err = f'HTTP {e.code}: {e.read().decode(errors="replace")[:600]}'
            if e.code not in (429, 500, 502, 503, 504):
                break
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            err = str(e)
        time.sleep(5 * 2 ** attempt)
    raise RuntimeError(err)


def save_audio(b64, mime, path):
    raw = base64.b64decode(b64)
    if raw[:4] == b'RIFF':
        open(path, 'wb').write(raw); return
    rate = 24000
    for part in (mime or '').split(';'):
        if part.strip().startswith('rate='):
            rate = int(part.strip()[5:])
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)


def speak_one(line, n):
    out = os.path.join(TAKES, f"{line['id']}_t{n}.wav")
    if os.path.exists(out):
        return out, 'exists'
    body = {'model': MODEL, 'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': VOICE}]},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': line['text'],
                      'annotations': [{'type': 'speech_metadata', 'style': line['style']}]}]}]}
    t = time.time()
    r = call(body)
    aud = None
    for st in r.get('steps', []):
        if st.get('type') == 'model_output':
            for c in st.get('content', []):
                if c.get('type') == 'audio':
                    aud = c
    if not aud:
        raise RuntimeError('no audio in response: ' + json.dumps(r)[:400])
    save_audio(aud['data'], aud.get('mime_type'), out)
    log = {'id': line['id'], 'take': n, 'model': MODEL, 'voice': VOICE, 'text': line['text'], 'style': line['style'],
           'mime': aud.get('mime_type'), 'seconds': round(time.time() - t, 1), 'at': time.strftime('%Y-%m-%dT%H:%M:%S')}
    with open(os.path.join(TAKES, 'requests.jsonl'), 'a') as f:
        f.write(json.dumps(log) + '\n')
    return out, aud.get('mime_type')


def cmd_speak():
    os.makedirs(TAKES, exist_ok=True)
    only = set(sys.argv[2:])
    jobs = [(l, n) for l in load_script()['lines'] for n in range(1, N_TAKES + 1) if not only or l['id'] in only]
    with ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(speak_one, l, n): (l['id'], n) for l, n in jobs}
        for f, (lid, n) in futs.items():
            try:
                out, how = f.result()
                print(lid, n, how, flush=True)
            except Exception as e:
                print(lid, n, 'FAILED', e, flush=True)


# ---------------------------------------------------------------- shared audio helpers
def load(path, sr=SR):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def env_db(x, sr, win=0.010):
    n = int(sr * win)
    m = len(x) // n
    e = np.sqrt(np.mean(x[:m * n].reshape(m, n) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(e)


def speech_span(x, sr, rel=-40.0):
    """first and last 10 ms frame within `rel` dB of the take's loud level (95th pct), in seconds"""
    e = env_db(x, sr)
    ref = np.percentile(e, 95)
    on = np.where(e > ref + rel)[0]
    if not len(on):
        return 0.0, len(x) / sr
    return on[0] * 0.010, (on[-1] + 1) * 0.010


def norm_words(s):
    s = s.lower().replace('mm-hmm', 'mmhmm').replace('mm hmm', 'mmhmm').replace('mhm', 'mmhmm').replace('mm-hm', 'mmhmm')
    s = s.replace('&', ' and ')
    s = re.sub(r"[^a-z0-9' ]+", ' ', s)
    return [w.strip("'") for w in s.split() if w.strip("'")]


SOUNDALIKE = {'phubbing': {'fubbing', 'phubbing', 'fubbin', 'phubbin', 'flubbing'}, 'phubbed': {'fubbed', 'phubbed', 'flubbed'},
              'mmhmm': {'mmhmm', 'mmm', 'hmm', 'mm', 'uhhuh', 'mhmm'}}


def same(a, b):
    return a == b or b in SOUNDALIKE.get(a, ())


def word_errors(ref, hyp):
    """Levenshtein over words, with known sound-alikes counted as right; returns (errors, ops)"""
    R, H = len(ref), len(hyp)
    D = np.zeros((R + 1, H + 1), int); D[:, 0] = range(R + 1); D[0, :] = range(H + 1)
    for i in range(1, R + 1):
        for j in range(1, H + 1):
            D[i, j] = min(D[i - 1, j] + 1, D[i, j - 1] + 1, D[i - 1, j - 1] + (0 if same(ref[i - 1], hyp[j - 1]) else 1))
    ops, i, j = [], R, H
    while i or j:
        if i and j and D[i, j] == D[i - 1, j - 1] + (0 if same(ref[i - 1], hyp[j - 1]) else 1):
            if not same(ref[i - 1], hyp[j - 1]):
                ops.append(f'{ref[i-1]}->{hyp[j-1]}')
            i, j = i - 1, j - 1
        elif i and D[i, j] == D[i - 1, j] + 1:
            ops.append(f'-{ref[i-1]}'); i -= 1
        else:
            ops.append(f'+{hyp[j-1]}'); j -= 1
    return int(D[R, H]), ops[::-1]


_ASR = {}


def asr(name='openai/whisper-large-v3-turbo'):
    if name not in _ASR:
        import torch
        from transformers import pipeline
        torch.set_num_threads(4)
        _ASR[name] = pipeline('automatic-speech-recognition', model=name, device='cpu')
    return _ASR[name]


def transcribe(x16, words=False):
    p = asr()
    r = p({'raw': x16, 'sampling_rate': 16000}, return_timestamps='word' if words else False,
          generate_kwargs={'language': 'en', 'task': 'transcribe'})
    return r


def pitch_median(x, sr):
    import librosa
    y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    f0, vf, _ = librosa.pyin(y, fmin=60, fmax=250, sr=16000, frame_length=1024)
    f0 = f0[vf & np.isfinite(f0)]
    return float(np.median(f0)) if len(f0) else None, (float(np.percentile(f0, 90) / np.percentile(f0, 10)) if len(f0) else None)


# ---------------------------------------------------------------- check
def cmd_check():
    script = load_script()
    rep = {'rank_query': RANK_QUERY, 'bad_query': RANK_BAD, 'lines': {}}
    import librosa  # noqa: F401  (fail early if the venv is wrong)
    for line in script['lines']:
        lid = line['id']
        paths = sorted(p for p in (os.path.join(TAKES, f'{lid}_t{n}.wav') for n in range(1, N_TAKES + 1)) if os.path.exists(p))
        ref = norm_words(line['text'])
        takes = []
        for p in paths:
            x = load(p, 16000)
            a, b = speech_span(x, 16000)
            r = transcribe(x)
            hyp = norm_words(r['text'])
            errs, ops = word_errors(ref, hyp)
            f0, spread = pitch_median(load(p, 24000), 24000)
            peak = float(np.max(np.abs(load(p, 24000))))
            takes.append({'file': os.path.relpath(p, ROOT), 'heard': r['text'].strip(), 'word_errors': errs, 'ops': ops,
                          'speech_s': round(b - a, 3), 'lead_s': round(a, 3), 'trail_s': round(len(x) / 16000 - b, 3),
                          'wps': round(len(ref) / max(b - a, 0.1), 2), 'f0_median': f0 and round(f0, 1),
                          'f0_p90_p10': spread and round(spread, 2), 'peak': round(peak, 3)})
            print(lid, os.path.basename(p), errs, ops, takes[-1]['wps'], 'w/s', takes[-1]['f0_median'], 'Hz', '|', r['text'].strip(), flush=True)
        rep['lines'][lid] = {'text': line['text'], 'style': line['style'], 'takes': takes}
        json.dump(rep, open(os.path.join(VO, 'check.json'), 'w'), indent=1)
    _ASR.clear()
    # earshot: one rank per line (forced choice among that line's takes), plus a glitch query
    ear = os.path.join(os.path.dirname(sys.executable), 'earshot')
    for lid, L in rep['lines'].items():
        paths = [os.path.join(ROOT, t['file']) for t in L['takes']]
        for q, key in ((RANK_QUERY, 'rank'), (f'{RANK_BAD}', 'glitch')):
            out = subprocess.run([ear, 'rank', q, *paths, '--json'], capture_output=True, text=True)
            try:
                res = json.loads(out.stdout)
            except Exception:
                print('earshot failed', lid, out.stderr[-400:]); continue
            L[key + '_raw'] = res
            items = res.get('results') or res.get('ranking') or res.get('files') or []
            for it in items:
                f = os.path.relpath(it.get('path') or it.get('file'), ROOT)
                for t in L['takes']:
                    if t['file'] == f:
                        for k in ('score', 'share', 'z', 'prob', 'p'):
                            if k in it:
                                t[f'{key}_{k}'] = it[k]
        print(lid, [(os.path.basename(t['file']), {k: v for k, v in t.items() if k.startswith(('rank_', 'glitch_'))}) for t in L['takes']], flush=True)
        json.dump(rep, open(os.path.join(VO, 'check.json'), 'w'), indent=1)
    pick(rep)
    json.dump(rep, open(os.path.join(VO, 'check.json'), 'w'), indent=1)


def pick(rep):
    """word-perfect first; then earshot preference; pace near 2.1 w/s and pitch near the voice's own median break ties"""
    allf0 = [t['f0_median'] for L in rep['lines'].values() for t in L['takes'] if t.get('f0_median')]
    f0ref = float(np.median(allf0)) if allf0 else 90.0
    for lid, L in rep['lines'].items():
        best, bs = None, -1e9
        for n, t in enumerate(L['takes'], 1):
            s = -10.0 * t['word_errors']
            s += 3.0 * float(t.get('rank_score', t.get('rank_share', 0)) or 0)
            s -= 2.0 * float(t.get('glitch_score', t.get('glitch_share', 0)) or 0)
            if len(norm_words(L['text'])) > 3:
                s -= 1.5 * abs(t['wps'] - 2.3)
            if t.get('f0_median'):
                s -= 0.04 * abs(t['f0_median'] - f0ref)
            if t['peak'] >= 0.999:
                s -= 2
            t['pick_score'] = round(s, 3)
            if s > bs:
                best, bs = n, s
        L['pick'] = PICKS.get(lid, best)
        print('pick', lid, L['pick'], [t['pick_score'] for t in L['takes']])


# ---------------------------------------------------------------- assemble
def cmd_assemble():
    import soxr
    script = load_script()
    chk = json.load(open(os.path.join(VO, 'check.json')))
    pauses = {p['after']: p for p in script.get('pauses', [])}
    pieces, lines, words = [], [], []
    t = HEAD
    pieces.append(np.zeros(int(HEAD * SR), np.float32))
    # level: each line's loud level (95th pct of 10 ms frames) matched to the median across picked lines
    picked = []
    for line in script['lines']:
        lid = line['id']
        n = PICKS.get(lid, chk['lines'][lid]['pick'])
        p = os.path.join(TAKES, f'{lid}_t{n}.wav')
        x = load(p, SR)
        a, b = speech_span(x, SR, rel=-42.0)
        a = max(0.0, a - 0.040); b = min(len(x) / SR, b + 0.120)
        seg = x[int(a * SR):int(b * SR)].copy()
        fade = int(0.010 * SR)
        seg[:fade] *= np.linspace(0, 1, fade); seg[-int(0.040 * SR):] *= np.linspace(1, 0, int(0.040 * SR))
        picked.append((line, n, p, seg, a))
    lv = [np.percentile(env_db(s, SR), 95) for *_, s, _ in picked]
    ref = float(np.median(lv))
    for (line, n, p, seg, a), l in zip(picked, lv):
        lid = line['id']
        g = 10 ** ((ref - l) / 20 * 0.7)          # pull 70 % of the way: keeps the read's own shape
        seg = seg * g
        t0 = t
        pieces.append(seg.astype(np.float32))
        t += len(seg) / SR
        # word timings: Whisper words on the trimmed segment, mapped onto the script's own spelling
        x16 = soxr.resample(seg, SR, 16000).astype(np.float32)
        r = transcribe(np.concatenate([np.zeros(1600, np.float32), x16, np.zeros(8000, np.float32)]), words=True)
        hw = [(c['text'].strip(), (c['timestamp'][0] or 0) - 0.1, (c['timestamp'][1] or c['timestamp'][0] or 0) - 0.1) for c in r['chunks']]
        lw = map_words(line['text'], hw, len(seg) / SR, seg)
        for w in lw:
            words.append({'w': w['w'], 't0': round(t0 + w['t0'], 3), 't1': round(t0 + w['t1'], 3), 'line': lid})
        lines.append({'id': lid, 'text': line['text'], 'style': line['style'], 'beat': line.get('beat'),
                      't0': round(t0, 3), 't1': round(t, 3), 'take': os.path.relpath(p, ROOT), 'gain_db': round(20 * np.log10(g), 2),
                      'heard': r['text'].strip()})
        gap = pauses[lid]['s'] if lid in pauses else GAP_AFTER.get(lid, GAP)
        if line is script['lines'][-1]:
            gap = TAIL
        if lid in pauses:
            lines[-1]['pause_after'] = {'t0': round(t, 3), 't1': round(t + gap, 3), 's': gap, 'for': pauses[lid]['for']}
        pieces.append(np.zeros(int(round(gap * SR)), np.float32))
        t += gap
        print(lid, n, f'{t0:.3f}-{lines[-1]["t1"]:.3f}', ' '.join(w['w'] for w in lw), flush=True)
    y = np.concatenate(pieces)
    pk = np.max(np.abs(y))
    y *= 10 ** (-3.0 / 20) / pk                   # VO stem: peak at -3 dBFS; the mix sets its level
    import soundfile as sf
    sf.write(os.path.join(VO, 'vo.wav'), y, SR, subtype='PCM_24')
    json.dump(words, open(os.path.join(VO, 'words.json'), 'w'), indent=0)
    json.dump({'file': 'audio/vo/vo.wav', 'sr': SR, 'duration': round(len(y) / SR, 3), 'voice': VOICE, 'model': MODEL,
               'head_s': HEAD, 'tail_s': TAIL, 'lines': lines}, open(os.path.join(VO, 'lines.json'), 'w'), indent=1)
    print('vo.wav', round(len(y) / SR, 3), 's,', len(words), 'words')


def map_words(text, hw, dur, seg):
    """script words (their own spelling and punctuation) <- Whisper word times; unmatched script words are spread
    between their matched neighbours. Then the first onset and the last offset are snapped to the energy envelope,
    and every boundary between two words is nudged to the quietest 10 ms frame within 60 ms."""
    sw = text.split()
    sn = [(norm_words(w) or [''])[0] for w in sw]
    hn = [(norm_words(w) or [''])[0] for w, _, _ in hw]
    sm = difflib.SequenceMatcher(a=[s if s not in SOUNDALIKE else s for s in sn],
                                 b=[next((k for k, v in SOUNDALIKE.items() if h in v), h) for h in hn], autojunk=False)
    T = [None] * len(sw)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            _, a, b = hw[blk.b + k]
            T[blk.a + k] = [max(0.0, a), max(0.0, b)]
    # fill gaps
    i = 0
    while i < len(sw):
        if T[i] is None:
            j = i
            while j < len(sw) and T[j] is None:
                j += 1
            lo = T[i - 1][1] if i > 0 else 0.0
            hi = T[j][0] if j < len(sw) else dur
            step = (hi - lo) / (j - i)
            for k in range(i, j):
                T[k] = [lo + step * (k - i), lo + step * (k - i + 1)]
            i = j
        else:
            i += 1
    e = env_db(seg, SR)
    ref = np.percentile(e, 95)
    on = np.where(e > ref - 30)[0]
    if len(on):
        T[0][0] = on[0] * 0.010
        T[-1][1] = min(dur, (on[-1] + 1) * 0.010)
    for k in range(len(T) - 1):
        bnd = (T[k][1] + T[k + 1][0]) / 2
        lo, hi = int(max(0, bnd - 0.06) / 0.010), int(min(dur, bnd + 0.06) / 0.010)
        if hi > lo and hi <= len(e):
            q = (lo + int(np.argmin(e[lo:hi]))) * 0.010 + 0.005
            if T[k][1] > T[k + 1][0] - 0.005:      # touching words share the quiet frame
                T[k][1] = T[k + 1][0] = q
            else:                                   # a real gap: keep it, but don't let a word cross the quiet frame
                T[k][1] = min(T[k][1], max(q, T[k][0] + 0.03)); T[k + 1][0] = max(T[k + 1][0], min(q, T[k + 1][1] - 0.03))
    for k in range(len(T)):
        T[k][1] = max(T[k][1], T[k][0] + 0.03)
    return [{'w': w, 't0': a, 't1': b} for w, (a, b) in zip(sw, T)]


if __name__ == '__main__':
    {'speak': cmd_speak, 'check': cmd_check, 'assemble': cmd_assemble}[sys.argv[1]]()
