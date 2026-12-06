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
Word timings: Viterbi forced alignment of the script's own words on wav2vec2 character posteriors, ends extended
through the voiced sound that follows. (Whisper's word stamps were 0.3-1 s off here and it drops "mm-hmm".)
The earshot 'glitch' query is recorded in check.json but not scored: it tracks voice-ness, not glitches.
"""
import base64, json, os, re, subprocess, sys, time, wave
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
GAP_AFTER = {}       # per-line gap overrides (round 3 had B01: 0.95; round 4 lands "Mostly." by time instead, see LAND)
# Round 4, the opening: "Sunday lunch. / Everyone is here. / Mostly." was 4.49 s to "Mostly."; the review asked for
# about 3.2-3.5 s. Only silence is cut (zero crossings, 5 ms fades), never a word, a breath or a word's decay.
TIGHTEN = {'B01': (0.30, 0.20)}   # (longest, keep) for the silence between "lunch." and "Everyone" (0.69 s quiet -> 0.20)
LEAD = {'B02': 0.10}              # keep only this much of B02's leading silence before the "M" of "Mostly."
LAND = {'B02': 3.45}              # first-word onset (s in vo.wav): the gap before the line is sized to land it here
MIN_GAP = 0.20                    # digital silence between two lines never goes below this
OPEN_WAS = {'lunch_to_everyone_s': 0.71, 'here_to_mostly_s': 1.43, 'mostly_t0': 4.49}   # round 3, for the record
FADE = 0.005
RANK_QUERY = 'a calm, warm male narrator speaking clearly and unhurried, close to the microphone'
RANK_BAD = 'a glitchy, robotic or distorted synthetic voice'
CTC_MODEL = 'facebook/wav2vec2-base-960h'   # character CTC, for word timings (safetensors, cached locally)
PICKS = {'B01': 1, 'B08': 1}      # overrides of the scored pick, with the reasons below
PICK_WHY = {
    'B01': 'falls at the end (t3 lifts +2.7 st on "here", which reads as a question); pitch at the voice median',
    'B07': 'round 4 line, scored pick: word-perfect, strongest narration match (earshot z 3.35 vs 2.25/3.33), slows from 2.3 to 1.5 w/s with a 0.65 s beat before "Dex" (t1 stalls 0.5 s after "Then"; t3 is choppy throughout and lifts +2.4 st at the end)',
    'B08': 'slowest (2.09 w/s) and falls at the end as the script asks (t2 2.65 w/s, t3 lifts +8.8 st)',
}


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
    s = re.sub(r"\bm+-?h+m+\b|\bmhm\b", 'mmhmm', s.lower())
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
    r = p({'raw': x16, 'sampling_rate': 16000}, return_timestamps='word' if words else len(x16) > 29 * 16000,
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
    only = set(sys.argv[2:])
    cp = os.path.join(VO, 'check.json')
    rep = json.load(open(cp)) if (only and os.path.exists(cp)) else {'rank_query': RANK_QUERY, 'bad_query': RANK_BAD, 'lines': {}}
    import librosa  # noqa: F401  (fail early if the venv is wrong)
    for line in script['lines']:
        lid = line['id']
        if only and lid not in only:
            continue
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
        if only and lid not in only:
            continue
        paths = [os.path.join(ROOT, t['file']) for t in L['takes']]
        for q, key in ((RANK_QUERY, 'rank'), (f'{RANK_BAD}', 'glitch')):
            out = subprocess.run([ear, 'rank', q, *paths, '--json'], capture_output=True, text=True)
            try:
                res = json.loads(out.stdout)
            except Exception:
                print('earshot failed', lid, out.stderr[-400:]); continue
            L[key + '_summary'] = res.get('summary')
            items = res.get('results', [])
            for it in items:
                f = os.path.relpath(it.get('path') or it.get('file'), ROOT)
                for t in L['takes']:
                    if t['file'] == f:
                        t[f'{key}_z'] = it.get('z'); t[f'{key}_verdict'] = it.get('verdict')
                        t[f'{key}_like'] = it.get('sounds_most_like')
        print(lid, [(os.path.basename(t['file']), {k: v for k, v in t.items() if k.startswith(('rank_', 'glitch_'))}) for t in L['takes']], flush=True)
        json.dump(rep, open(os.path.join(VO, 'check.json'), 'w'), indent=1)
    pick(rep, only)
    json.dump(rep, open(os.path.join(VO, 'check.json'), 'w'), indent=1)


def pick(rep, only=()):
    """word-perfect first; then earshot preference; pace near 2.1 w/s and pitch near the voice's own median break ties"""
    allf0 = [t['f0_median'] for L in rep['lines'].values() for t in L['takes'] if t.get('f0_median')]
    f0ref = float(np.median(allf0)) if allf0 else 90.0
    for lid, L in rep['lines'].items():
        if only and lid not in only:
            continue
        best, bs = None, -1e9
        for n, t in enumerate(L['takes'], 1):
            s = -10.0 * t['word_errors']
            s += 1.0 * float(t.get('rank_z') or 0)
            if len(norm_words(L['text'])) > 3:
                s -= 1.5 * abs(t['wps'] - 2.1)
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
_CTC = {}


def ctc_model():
    if not _CTC:
        import torch
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        _CTC['p'] = Wav2Vec2Processor.from_pretrained(CTC_MODEL)
        _CTC['m'] = Wav2Vec2ForCTC.from_pretrained(CTC_MODEL).eval()
    return _CTC['p'], _CTC['m']


def ctc_spell(word):
    w = word.upper().replace('-', '').replace('’', "'")
    return ''.join(c for c in w if c.isalpha() or c == "'")


def ctc_align(text, x16):
    """Viterbi forced alignment of the script's words on wav2vec2 character posteriors (20 ms frames).
    Returns [(word, t0, t1, score)] in seconds of x16; t0 is the first character's frame, t1 the frame after its last."""
    import torch
    proc, model = ctc_model()
    with torch.no_grad():
        inp = proc(x16, sampling_rate=16000, return_tensors='pt')
        lp = torch.log_softmax(model(inp.input_values).logits[0], -1).numpy()
    voc = proc.tokenizer.get_vocab(); blank = voc['<pad>']; sep = voc['|']
    sw = text.split()
    toks, owner = [], []
    for k, w in enumerate(sw):
        if k:
            toks.append(sep); owner.append(-1)
        for c in ctc_spell(w):
            toks.append(voc.get(c, voc['<unk>'])); owner.append(k)
    ext = [blank]; eo = [-1]
    for tk, o in zip(toks, owner):
        ext += [tk, blank]; eo += [o, -1]
    ext = np.array(ext); S = len(ext); T = lp.shape[0]
    allow2 = np.zeros(S, bool)
    allow2[2:] = (ext[2:] != blank) & (ext[2:] != ext[:-2])
    D = np.full((T, S), -np.inf); Bk = np.zeros((T, S), np.int8)
    D[0, 0] = lp[0, ext[0]]; D[0, 1] = lp[0, ext[1]]
    E = lp[:, ext]
    for t in range(1, T):
        a = D[t - 1]
        b = np.concatenate([[-np.inf], a[:-1]])
        c = np.concatenate([[-np.inf, -np.inf], a[:-2]]); c[~allow2] = -np.inf
        st = np.stack([a, b, c]); k = np.argmax(st, 0)
        D[t] = st[k, np.arange(S)] + E[t]; Bk[t] = k
    s = S - 1 if D[T - 1, S - 1] >= D[T - 1, S - 2] else S - 2
    path = np.zeros(T, int)
    for t in range(T - 1, -1, -1):
        path[t] = s; s -= int(Bk[t, s])
    out = []
    for k, w in enumerate(sw):
        fr = [t for t in range(T) if eo[path[t]] == k]
        if not fr:
            out.append([w, None, None, None]); continue
        out.append([w, fr[0] * 0.02, (fr[-1] + 1) * 0.02, float(np.mean([E[t, path[t]] for t in fr]))])
    for k in range(len(out)):                       # a word the posteriors never reached: split its neighbours' gap
        if out[k][1] is None:
            lo = out[k - 1][2] if k else 0.0
            hi = next((o[1] for o in out[k + 1:] if o[1] is not None), len(x16) / 16000)
            out[k][1], out[k][2] = lo, max(lo + 0.03, hi)
    return out


def refine(words, seg, sr=SR):
    """CTC character frames are spiky: a word's last letter fires early and the sound rings on. Extend each word's end
    through the voiced region that follows (10 ms frames above loud level - 32 dB), never past the next word's start;
    pull every onset back over the loud frames just before it (within 120 ms, never into the previous word)."""
    e = env_db(seg, sr); ref = np.percentile(e, 95); on = e > ref - 32
    dur = len(seg) / sr
    W = [[w, a, b] for w, a, b, _ in words]
    for k, (w, a, b) in enumerate(W):
        nxt = W[k + 1][1] if k + 1 < len(W) else dur
        f = int(b / 0.010)
        while f < len(on) and on[f] and (f + 1) * 0.010 <= nxt:
            f += 1
        W[k][2] = max(b, min(nxt, f * 0.010))
    loud = e > ref - 24                             # onsets: CTC fires on the vowel; pull t0 back over the consonant
    for k in range(len(W)):
        prev = W[k - 1][2] if k else 0.0
        f = g = int(W[k][1] / 0.010)
        while g > 0 and loud[g - 1] and (g - 1) * 0.010 >= prev and (f - g) < 12:
            g -= 1
        W[k][1] = g * 0.010
        W[k][2] = max(W[k][2], W[k][1] + 0.06)
        if k + 1 < len(W):
            W[k][2] = min(W[k][2], max(W[k + 1][1], W[k][1] + 0.03))
    return W


def zc(x, i, sr=SR, w=0.005):
    """the zero crossing nearest sample i (within w s), so a cut never clicks"""
    a, b = max(1, i - int(w * sr)), min(len(x) - 1, i + int(w * sr))
    sg = np.signbit(x[a - 1:b]); z = np.where(sg[1:] != sg[:-1])[0] + a
    return int(z[np.argmin(np.abs(z - i))]) if len(z) else int(i)


def onset(seg, sr=SR, rel=-40.0, skip=0.030):
    """first 10 ms frame (after `skip`, past any click at the file's start) that starts 3 frames above loud level + rel"""
    e = env_db(seg, sr); ref = np.percentile(e, 95); on = e > ref + rel
    for f in range(int(skip / 0.010), len(on) - 3):
        if on[f:f + 3].all():
            return f * 0.010
    return 0.0


def tighten(seg, sr=SR, longest=0.65, keep=0.50):
    """shorten silences inside a take longer than `longest` s to `keep` s (cut in the middle of the silence, at zero
    crossings, with 5 ms fades either side of each cut)"""
    e = env_db(seg, sr); ref = np.percentile(e, 95); quiet = e < ref - 45
    cuts, f = [], 0
    while f < len(quiet):
        if quiet[f]:
            g = f
            while g < len(quiet) and quiet[g]:
                g += 1
            if f > 0 and g < len(quiet) and (g - f) * 0.010 > longest:
                cuts.append((f * 0.010, g * 0.010))
            f = g
        else:
            f += 1
    bounds, log, nf = [0], [], int(FADE * sr)
    for a, b in cuts:
        mid = (a + b) / 2; drop = (b - a) - keep
        c0, c1 = zc(seg, int((mid - drop / 2) * sr), sr), zc(seg, int((mid + drop / 2) * sr), sr)
        bounds += [c0, c1]
        log.append({'at': round(a, 3), 'was_s': round(b - a, 3), 'now_s': round(b - a - (c1 - c0) / sr, 3)})
    bounds.append(len(seg))
    out = []
    for k in range(0, len(bounds), 2):
        q = seg[bounds[k]:bounds[k + 1]].copy()
        if k > 0:
            q[:nf] *= np.linspace(0, 1, nf)
        if k + 2 < len(bounds):
            q[-nf:] *= np.linspace(1, 0, nf)
        out.append(q)
    return np.concatenate(out), log


def cmd_assemble():
    import soxr, soundfile as sf
    script = load_script()
    chk = json.load(open(os.path.join(VO, 'check.json')))
    pauses = {p['after']: p for p in script.get('pauses', [])}
    pieces, lines, words = [np.zeros(int(HEAD * SR), np.float32)], [], []
    t = HEAD
    picked = []
    for line in script['lines']:
        lid = line['id']
        n = PICKS.get(lid, chk['lines'][lid]['pick'])
        p = os.path.join(TAKES, f'{lid}_t{n}.wav')
        x = load(p, SR)
        a, b = speech_span(x, SR, rel=-42.0)
        a = max(0.0, a - 0.040); b = min(len(x) / SR, b + 0.120)
        if lid in LEAD:                               # cut the take's leading silence down to LEAD s before the voice
            a = max(a, zc(x, int((onset(x) - LEAD[lid]) * SR)) / SR)
        seg = x[int(round(a * SR)):int(b * SR)].copy()
        lg, kp = TIGHTEN.get(lid, (0.65, 0.50))
        seg, tight = tighten(seg, longest=lg, keep=kp)
        fi, fo = int(0.010 * SR), int(0.040 * SR)
        seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
        picked.append((line, n, p, seg, tight))
    # level: each line's loud level (95th pct of 10 ms frames) pulled 70 % of the way to the median of the picked lines
    lv = [np.percentile(env_db(q[3], SR), 95) for q in picked]
    ref = float(np.median(lv))
    for (line, n, p, seg, tight), l in zip(picked, lv):
        lid = line['id']
        g = 10 ** ((ref - l) / 20 * 0.7)
        seg = (seg * g).astype(np.float32)
        x16 = soxr.resample(seg, SR, 16000).astype(np.float32)
        al = ctc_align(line['text'], x16)
        W = refine(al, seg)
        if lid in LAND:                               # resize the silence before this line so its first word lands on time
            prev_gap = len(pieces[-1]) / SR
            new_gap = max(MIN_GAP, prev_gap + (LAND[lid] - W[0][1]) - t)
            t += new_gap - prev_gap
            pieces[-1] = np.zeros(int(round(new_gap * SR)), np.float32)
            if lines and 'pause_after' in lines[-1]:
                raise SystemExit(f'LAND on {lid} would change a script pause')
        t0 = t
        pieces.append(seg); t += len(seg) / SR
        for (w, a, b), (_, _, _, sc) in zip(W, al):
            words.append({'w': w, 't0': round(t0 + a, 3), 't1': round(t0 + b, 3), 'line': lid})
        L = {'id': lid, 'text': line['text'], 'style': line['style'], 'beat': line.get('beat'),
             't0': round(t0, 3), 't1': round(t, 3), 'speech_t0': round(t0 + W[0][1], 3), 'speech_t1': round(t0 + W[-1][2], 3),
             'take': os.path.relpath(p, ROOT), 'alternates': [os.path.relpath(os.path.join(TAKES, f'{lid}_t{k}.wav'), ROOT)
                                                               for k in range(1, N_TAKES + 1) if k != n],
             'why': PICK_WHY.get(lid, 'best score in check.json'), 'gain_db': round(float(20 * np.log10(g)), 2)}
        if tight:
            L['tightened'] = tight
        gap = TAIL if line is script['lines'][-1] else pauses[lid]['s'] if lid in pauses else GAP_AFTER.get(lid, GAP)
        if lid in pauses:
            L['pause_after'] = {'t0': round(t, 3), 't1': round(t + gap, 3), 's': gap, 'for': pauses[lid]['for']}
        lines.append(L)
        pieces.append(np.zeros(int(round(gap * SR)), np.float32)); t += gap
        print(lid, n, f'{t0:.3f}-{L["t1"]:.3f}', ' '.join(f'{w}@{a + t0:.2f}' for w, a, b in W), flush=True)
    y = np.concatenate(pieces)
    y *= 10 ** (-3.0 / 20) / np.max(np.abs(y))    # VO stem peaks at -3 dBFS; the mix sets its level
    sf.write(os.path.join(VO, 'vo.wav'), y, SR, subtype='PCM_24')
    json.dump(words, open(os.path.join(VO, 'words.json'), 'w'), indent=0)
    wd = {w['w'].strip('.,').lower(): w for w in words if w['line'] in ('B01', 'B02')}
    opening = {'was': OPEN_WAS, 'now': {'lunch_to_everyone_s': round(wd['everyone']['t0'] - wd['lunch']['t1'], 3),
                                        'here_to_mostly_s': round(wd['mostly']['t0'] - wd['here']['t1'], 3),
                                        'mostly_t0': wd['mostly']['t0']},
               'how': 'silence only: zero-crossing cuts with 5 ms fades; head, words and every later pause unchanged'}
    json.dump({'file': 'audio/vo/vo.wav', 'sr': SR, 'duration': round(len(y) / SR, 3), 'voice': VOICE, 'model': MODEL,
               'head_s': HEAD, 'tail_s': TAIL, 'word_timing': f'CTC forced alignment ({CTC_MODEL}) + energy refine',
               'opening': opening, 'lines': lines}, open(os.path.join(VO, 'lines.json'), 'w'), indent=1)
    print('vo.wav', round(len(y) / SR, 3), 's,', len(words), 'words')
    # word check on the assembled file
    r = transcribe(load(os.path.join(VO, 'vo.wav'), 16000))
    ref_w = [w for l in script['lines'] for w in norm_words(l['text'])]
    errs, ops = word_errors(ref_w, norm_words(r['text']))
    print('whisper on vo.wav:', errs, ops, '|', r['text'].strip())


if __name__ == '__main__':
    {'speak': cmd_speak, 'check': cmd_check, 'assemble': cmd_assemble}[sys.argv[1]]()
