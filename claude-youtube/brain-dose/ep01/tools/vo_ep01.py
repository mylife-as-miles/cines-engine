#!/usr/bin/env python3
"""Brain Dose Episode 01, the pilot (00:00-00:45): the narration.

    python3 tools/vo_ep01.py speak [ids]       # 3 Gemini TTS takes per line -> audio/vo/takes/ (skips takes it has)
    $EP tools/vo_ep01.py check [ids]           # Whisper word check, pace, pitch, earshot rank -> audio/vo/check.json
    $EP tools/vo_ep01.py assemble              # picks -> audio/vo/vo.wav (48 kHz, 24-bit), words.json, lines.json
    $EP tools/vo_ep01.py trim                  # pilot revision 2: shorten three P2 pauses (TRIM); the assembly is kept as
                                               # vo_untrimmed.wav, words_untrimmed.json, lines_untrimmed.json (delete those
                                               # three before trimming a new assembly)

$EP is the earshot venv python (/home/user/leonxlnx/earshot/.venv/bin/python). Run from claude-youtube/brain-dose/ep01.

The machinery is the pop-test brain sample's (pop-test/tools/vo.py, imported, not copied): the same voice, model,
request shape and style annotation, the same checks (Whisper large-v3-turbo; earshot rank), the same word timing
(Viterbi CTC alignment on wav2vec2-base-960h, ends extended through the voiced sound). What is new here:
- the script is audio/vo/script.json: P1 and P2 of the locked voice-over, verbatim, cut at sentences, with the three
  question-and-answer pairs voiced as pairs (so the answer is said as an answer) and their beat set in the edit;
- numbers are normalised before the word check ("$12" / "12-dollar" -> "twelve dollar"), so "twelve-dollar" is
  checked word for word;
- the timing (assemble): a head of museum hush, P2's first word on the wardrobe reveal (LAND, a target the read is
  conformed to), and a deadpan beat (BEAT) between each question and its answer, set by cutting or adding silence
  only, at zero crossings with 5 ms fades.
"""
import json, os, re, sys
import numpy as np

EP01 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POP = os.path.normpath(os.path.join(EP01, '..', '..', 'pop-test'))
sys.path.insert(0, os.path.join(POP, 'tools'))
import vo                                     # noqa: E402

VO = os.path.join(EP01, 'audio', 'vo')
vo.ROOT = EP01
vo.SCRIPT = os.path.join(VO, 'script.json')
vo.VO = VO
vo.TAKES = os.path.join(VO, 'takes')
vo.PICKS, vo.PICK_WHY = {}, {}
SR = vo.SR

NUM = {'12': 'twelve'}
_norm = vo.norm_words


def norm_words(s):
    s = re.sub(r'\$(\d+)', r'\1 dollar', s)
    s = re.sub(r'\b(\d+)\b', lambda m: NUM.get(m.group(1), m.group(1)), s)
    return _norm(s.replace('-', ' ').replace('—', ' '))


vo.norm_words = norm_words

# ---------------------------------------------------------------- timing (seconds, in vo.wav)
HEAD = 1.00            # museum hush and the first bars of the music before the first word
TAIL = 1.60            # after "promoted.": the rope lands, then the shoe-box snap and the cut
GAP = 0.50             # between sentences where nothing below says otherwise
GAP_AFTER = {'M1': 0.50, 'M2': 0.55, 'W1': 0.55, 'W2': 0.60, 'W3': 0.55, 'Q1': 0.50, 'Q2': 0.50, 'Q3': 0.75}
CAP = (0.30, 0.25)     # a silence inside a take longer than 0.30 s is cut to 0.25 s (the TTS hesitates mid-sentence)
BEAT = {'Q1': 0.85, 'Q2': 0.85, 'Q3': 0.95, 'M3': 0.65}   # the silence between the two sentences of a pair take
# (the takes' own beats ran 0.95-1.47 s between question and answer: set near the short end, the same in each pair,
#  a little longer before 'Absolutely not.')
LAND = {'W1': 18.0}    # "And this is Sam's wardrobe." on the fold at 00:18 (if P1 leaves room for the click)
MIN_P1_P2 = 1.40       # at least this much between P1's last word and P2's first: the click at ~00:17, then the fold
PICKS = {'Q2': 2, 'M2': 2, 'W3': 2}    # overrides of the scored pick, with the reasons below
PICK_WHY = {
    'M2': 're-voiced without "unhurried" (the first three took 10.9-11.9 s); the quickest (2.18 w/s), word-perfect, "twelve-dollar" clean',
    'Q1': 'the question rises (+5.8 st) and the answer is flat; t2 runs them together ("birthday, too casual")',
    'Q2': 'the only take whose answer falls (-1.4 st): t1 and t3 lift "nicer" into a second question (+6.9, +5.1 st)',
    'Q3': 'the question lifts (+5.3 st) without t3\'s sing-song (+13.2 st); strongest earshot match of the two',
    'M3': 'both sentences fall; strongest earshot match',
    'W1': 'falls at the end (t2 lifts +7.6 st)',
    'W4': 'no lift at the end (-0.8 st; t2 lifts +3.8 st); strongest earshot match',
    'W3': 'the only fluent take: t1 breathes after "for a", t3 after "Sam is"; falls at the end (-0.6 st)',
    'W2': 'pitch at the voice median (t3 sits at 112 Hz); strongest earshot match',
}
FADE = 0.005


def set_gap(seg, a, b, want, sr=SR):
    """make the silence between sample a (end of sentence 1) and b (start of sentence 2) last `want` s: cut or pad in
    its quietest 10 ms, at a zero crossing, with 5 ms fades either side"""
    e = vo.env_db(seg[a:b], sr)
    if len(e) < 3:
        return seg, 0.0
    k = int(np.argmin(np.convolve(e, np.ones(3) / 3, 'same')))
    c = vo.zc(seg, a + k * int(0.010 * sr) + int(0.005 * sr), sr)
    nf = int(FADE * sr)
    left, right = seg[:c].copy(), seg[c:].copy()
    left[-nf:] *= np.linspace(1, 0, nf); right[:nf] *= np.linspace(0, 1, nf)
    d = want - (b - a) / sr
    if d >= 0:
        return np.concatenate([left, np.zeros(int(round(d * sr)), np.float32), right]), d
    n = int(round(-d * sr))                       # cut n samples centred on c, inside the silence
    c0 = vo.zc(seg, max(a + nf, c - n // 2), sr); c1 = vo.zc(seg, min(b - nf, c0 + n), sr)
    left, right = seg[:c0].copy(), seg[c1:].copy()
    left[-nf:] *= np.linspace(1, 0, nf); right[:nf] *= np.linspace(0, 1, nf)
    return np.concatenate([left, right]), -(c1 - c0) / sr


# Pilot revision 2: three P2 sentence pauses shortened after assembly (speech end to next speech start, in s).
# assemble writes vo.wav and its words/lines; trim keeps those as *_untrimmed and writes the trimmed ones in their place.
TRIM = {'W1': 0.50, 'W2': 0.55, 'W3': 0.45}     # after "wardrobe." (was 0.73), "use." (0.81), "occasion." (0.76)
XF = 0.005                                     # crossfade at each cut


def cmd_trim():
    """cut each TRIM pause down inside the digital silence assemble put between the two takes (never into a take's
    own head or tail), with a 5 ms equal-gain crossfade; shift every later word and line by the samples removed"""
    import shutil, soundfile as sf
    names = ('vo.wav', 'words.json', 'lines.json')
    U = {n: os.path.join(VO, n.replace('.', '_untrimmed.')) for n in names}
    if not os.path.exists(U['vo.wav']):
        for n in names: shutil.copy2(os.path.join(VO, n), U[n])
    y, sr = sf.read(U['vo.wav']); words = json.load(open(U['words.json'])); L = json.load(open(U['lines.json']))
    assert sr == SR
    lines = {l['id']: l for l in L['lines']}; order = [l['id'] for l in L['lines']]
    cuts = []
    for lid, want in TRIM.items():
        a = lines[lid]; b = lines[order[order.index(lid) + 1]]
        was = b['speech_t0'] - a['speech_t1']
        n = int(round((was - want) * SR)); nx = int(XF * SR)
        z0, z1 = int(round(a['t1'] * SR)), int(round(b['t0'] * SR))      # the zeros between the two takes
        c0 = (z0 + z1 - n - nx) // 2; c1 = c0 + n
        assert z0 <= c0 and c1 + nx <= z1, f'{lid}: the cut does not fit in the silence between the takes'
        cuts.append({'after': lid, 'word': next(w['w'] for w in reversed(words) if w['line'] == lid), 'was_s': round(was, 3),
                     'now_s': want, 'cut_s': round(n / SR, 5), 'at_untrimmed_s': round(c0 / SR, 4), 'c0': c0, 'c1': c1,
                     'peak_in_cut_dbfs': round(float(20 * np.log10(np.abs(y[c0:c1 + nx]).max() + 1e-12)), 1)})
    out, pos, shift = [], 0, []
    for c in cuts:                                 # keep [pos, c0), crossfade c0..c0+nx with c1..c1+nx, carry on from c1+nx
        nx = int(XF * SR); fo = np.cos(np.linspace(0, np.pi / 2, nx)) ** 2; fi = 1 - fo
        out += [y[pos:c['c0']], y[c['c0']:c['c0'] + nx] * fo + y[c['c1']:c['c1'] + nx] * fi]
        pos = c['c1'] + nx
        shift.append((c['c0'] / SR, (c['c1'] - c['c0']) / SR))
    out.append(y[pos:]); out = np.concatenate(out)
    sh = lambda t: round(t - sum(d for at, d in shift if t > at), 3)
    for w in words: w['t0'], w['t1'] = sh(w['t0']), sh(w['t1'])
    for l in L['lines']:
        for k in ('t0', 't1', 'speech_t0', 'speech_t1'): l[k] = sh(l[k])
        if 'beat' in l:
            for k in ('question_t1', 'answer_t0'): l['beat'][k] = sh(l['beat'][k])
    S = L['summary']
    S['P2'] = [sh(t) for t in S['P2']]; S['beats'] = {k: [sh(t) for t in v] for k, v in S['beats'].items()}
    S['duration'] = L['duration'] = round(len(out) / SR, 3)
    L['trim'] = {'about': 'Pilot revision 2: three P2 sentence pauses shortened in the silence between takes (tools/vo_ep01.py trim); '
                          'the words, the question-to-answer beats, the 1.40 s gap before "And" and the gap before "Apparently" are unchanged. '
                          'The untrimmed assembly is kept as vo_untrimmed.wav, words_untrimmed.json and lines_untrimmed.json.',
                 'crossfade_s': XF, 'cuts': [{k: v for k, v in c.items() if k not in ('c0', 'c1')} for c in cuts],
                 'removed_s': round(sum(d for _, d in shift), 4), 'duration_untrimmed_s': round(len(y) / SR, 3)}
    sf.write(os.path.join(VO, 'vo.wav'), out, SR, subtype='PCM_24')
    json.dump(words, open(os.path.join(VO, 'words.json'), 'w'), indent=0)
    json.dump(L, open(os.path.join(VO, 'lines.json'), 'w'), indent=1)
    for c in cuts: print('cut after', c['word'], c['was_s'], '->', c['now_s'], 's; removed', c['cut_s'], 's at', c['at_untrimmed_s'], '; peak in cut', c['peak_in_cut_dbfs'], 'dBFS')
    print('vo.wav', round(len(out) / SR, 3), 's (was', round(len(y) / SR, 3), ')')
    script = vo.load_script()
    r = vo.transcribe(vo.load(os.path.join(VO, 'vo.wav'), 16000))
    ref_w = [w for l in script['lines'] for w in norm_words(l['text'])]
    errs, ops = vo.word_errors(ref_w, norm_words(r['text']))
    print('whisper on vo.wav:', errs, ops, '|', r['text'].strip())


def sentence_split(text):
    """word index where the second sentence of a pair take starts"""
    w = text.split()
    for i, t in enumerate(w[:-1]):
        if t.endswith(('?', '.')):
            return i + 1
    return None


def cmd_assemble():
    import soxr, soundfile as sf
    script = vo.load_script()
    chk = json.load(open(os.path.join(VO, 'check.json')))
    pieces, lines, words = [np.zeros(int(HEAD * SR), np.float32)], [], []
    t = HEAD
    picked = []
    for line in script['lines']:
        lid = line['id']
        n = PICKS.get(lid, chk['lines'][lid]['pick'])
        p = os.path.join(vo.TAKES, f'{lid}_t{n}.wav')
        x = vo.load(p, SR)
        a, b = vo.speech_span(x, SR, rel=-42.0)
        a = max(0.0, a - 0.040); b = min(len(x) / SR, b + 0.120)
        o = vo.onset(x)                           # past any click at the file's start
        a = max(a, vo.zc(x, int(max(0.0, o - 0.10) * SR)) / SR)
        seg = x[int(round(a * SR)):int(b * SR)].copy()
        seg, tight = vo.tighten(seg, longest=CAP[0], keep=CAP[1])
        beat = None
        if lid in BEAT:                           # the pair's beat: from the end of sentence 1 to the start of sentence 2
            k = sentence_split(line['text'])
            W = vo.refine(vo.ctc_align(line['text'], soxr.resample(seg, SR, 16000).astype(np.float32)), seg)
            e0, s1 = int(W[k - 1][2] * SR), int(W[k][1] * SR)
            was = (s1 - e0) / SR
            seg, d = set_gap(seg, e0, s1, BEAT[lid])
            beat = {'was_s': round(was, 3), 'now_s': BEAT[lid], 'changed_s': round(d, 3)}
        fi, fo = int(0.010 * SR), int(0.040 * SR)
        seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
        picked.append((line, n, p, seg, beat, tight))
    lv = [np.percentile(vo.env_db(q[3], SR), 95) for q in picked]   # each line 70 % of the way to the median level
    ref = float(np.median(lv))
    p1_end = None
    for (line, n, p, seg, beat, tight), l in zip(picked, lv):
        lid = line['id']
        g = 10 ** ((ref - l) / 20 * 0.7)
        seg = (seg * g).astype(np.float32)
        x16 = soxr.resample(seg, SR, 16000).astype(np.float32)
        al = vo.ctc_align(line['text'], x16)
        W = vo.refine(al, seg)
        if lid in LAND:                           # size the silence before this line so its first word lands on time
            prev_gap = len(pieces[-1]) / SR
            want = max(LAND[lid], (p1_end or 0) + MIN_P1_P2)
            new_gap = max(0.2, prev_gap + (want - W[0][1]) - t)
            t += new_gap - prev_gap
            pieces[-1] = np.zeros(int(round(new_gap * SR)), np.float32)
        t0 = t
        pieces.append(seg); t += len(seg) / SR
        for (w, a, b) in W:
            words.append({'w': w, 't0': round(t0 + a, 3), 't1': round(t0 + b, 3), 'line': lid, 'para': line['para']})
        L = {'id': lid, 'para': line['para'], 'text': line['text'], 'style': line['style'],
             't0': round(t0, 3), 't1': round(t, 3), 'speech_t0': round(t0 + W[0][1], 3), 'speech_t1': round(t0 + W[-1][2], 3),
             'take': os.path.relpath(p, EP01),
             'alternates': [os.path.relpath(os.path.join(vo.TAKES, f'{lid}_t{k}.wav'), EP01) for k in range(1, vo.N_TAKES + 1) if k != n],
             'why': PICK_WHY.get(lid, 'best score in check.json'), 'gain_db': round(float(20 * np.log10(g)), 2)}
        if tight:
            L['tightened'] = tight
        if beat:
            k = sentence_split(line['text'])
            beat.update({'question_t1': round(t0 + W[k - 1][2], 3), 'answer_t0': round(t0 + W[k][1], 3)})
            L['beat'] = beat
        if line['para'] == 'P1':
            p1_end = t0 + W[-1][2]
        lines.append(L)
        last = line is script['lines'][-1]
        gap = TAIL if last else GAP_AFTER.get(lid, GAP)
        pieces.append(np.zeros(int(round(gap * SR)), np.float32)); t += gap
        print(lid, n, f'{t0:.3f}-{L["t1"]:.3f}', ' '.join(f'{w}@{a + t0:.2f}' for w, a, b in W), flush=True)
    y = np.concatenate(pieces)
    y *= 10 ** (-3.0 / 20) / np.max(np.abs(y))    # the stem peaks at -3 dBFS; the mix sets its level
    sf.write(os.path.join(VO, 'vo.wav'), y, SR, subtype='PCM_24')
    json.dump(words, open(os.path.join(VO, 'words.json'), 'w'), indent=0)
    p1 = [l for l in lines if l['para'] == 'P1']; p2 = [l for l in lines if l['para'] == 'P2']
    summary = {'P1': [p1[0]['speech_t0'], p1[-1]['speech_t1']], 'P2': [p2[0]['speech_t0'], p2[-1]['speech_t1']],
               'duration': round(len(y) / SR, 3),
               'beats': {l['id']: [l['beat']['question_t1'], l['beat']['answer_t0']] for l in lines if 'beat' in l and l['id'].startswith('Q')}}
    json.dump({'file': 'audio/vo/vo.wav', 'sr': SR, 'duration': round(len(y) / SR, 3), 'voice': vo.VOICE, 'model': vo.MODEL,
               'head_s': HEAD, 'tail_s': TAIL, 'land': LAND, 'beat_s': BEAT,
               'word_timing': f'CTC forced alignment ({vo.CTC_MODEL}) + energy refine', 'summary': summary,
               'lines': lines}, open(os.path.join(VO, 'lines.json'), 'w'), indent=1)
    print('vo.wav', round(len(y) / SR, 3), 's,', len(words), 'words;', json.dumps(summary))
    r = vo.transcribe(vo.load(os.path.join(VO, 'vo.wav'), 16000))
    ref_w = [w for l in script['lines'] for w in norm_words(l['text'])]
    errs, ops = vo.word_errors(ref_w, norm_words(r['text']))
    print('whisper on vo.wav:', errs, ops, '|', r['text'].strip())


if __name__ == '__main__':
    os.makedirs(vo.TAKES, exist_ok=True)
    {'speak': vo.cmd_speak, 'check': vo.cmd_check, 'assemble': cmd_assemble, 'trim': cmd_trim}[sys.argv[1]]()
