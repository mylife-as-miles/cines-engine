#!/usr/bin/env python3
"""Brain Dose Episode 01: the narration. The pilot (P1-P2, 00:00-00:45) was built first and is frozen; the episode
(P3-P18, one paragraph per script section) is placed after it.

    python3 tools/vo_ep01.py speak [ids]       # 3 Gemini TTS takes per line -> audio/vo/takes/ (skips takes it has)
    $EP tools/vo_ep01.py check [ids]           # pilot: Whisper word check, pace, pitch, earshot rank -> audio/vo/check.json
    $EP tools/vo_ep01.py assemble              # pilot: picks -> audio/vo/vo.wav (48 kHz, 24-bit), words.json, lines.json
    $EP tools/vo_ep01.py trim                  # pilot revision 2: shorten three P2 pauses (TRIM); the assembly is kept as
                                               # vo_untrimmed.wav, words_untrimmed.json, lines_untrimmed.json
    python3 tools/vo_ep01.py retake [ids]      # episode: takes 4-6 with PACE_CUE in the style
    $EP tools/vo_ep01.py check_ep [ids]        # episode: drift screen against the pilot's picks, earshot, Whisper -> check.json
    $EP tools/vo_ep01.py episode               # episode: vo_pilot.wav sample for sample, then P3-P18 -> vo.wav, words.json,
                                               # lines.json (the pilot's three are kept as vo_pilot.wav, words_pilot.json,
                                               # lines_pilot.json; `assemble` and `trim` refuse to run once they exist)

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


ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()
YEARS = {'2010': 'twenty ten'}


def say_number(n):
    """digits as words, for the word check only (0-99 and the episode's one year), so "31%" and "thirty-one percent"
    compare equal whichever way Whisper writes them"""
    if n in YEARS: return YEARS[n]
    if n in NUM: return NUM[n]
    k = int(n)
    if k < 20: return ONES[k]
    if k < 100: return TENS[k // 10 - 2] + ('' if k % 10 == 0 else ' ' + ONES[k % 10])
    return n


def plain(s):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def norm_words(s):
    s = plain(s)
    s = re.sub(r'\$(\d+)', r'\1 dollar', s)
    s = re.sub(r'(\d+)\s*%', r'\1 percent', s)
    s = re.sub(r'\b(\d+)\b', lambda m: say_number(m.group(1)), s)
    return _norm(s.replace('-', ' ').replace('—', ' '))


vo.norm_words = norm_words
vo.SOUNDALIKE.update({'favour': {'favor'},
                      # the researchers' names: every take of P10_4 is heard the same way, so these are Whisper's spellings
                      # of the same sounds (Shu as "Hsu", Gneezy as "Gnisi"/"Gnezzi"), not misreads
                      'shu': {'hsu'}, 'gneezy': {'gnisi', 'gnezzi'}})
_spell = vo.ctc_spell
vo.ctc_spell = lambda w: _spell(plain(w))          # "café" -> CAFE for the CTC alignment (no accents in its vocabulary)
PILOT = ('P1', 'P2')                               # the pilot's paragraphs: assembled by `assemble` + `trim`, then frozen


def pilot_script():
    s = vo.load_script()
    s['lines'] = [l for l in s['lines'] if l['para'] in PILOT]
    return s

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
    if os.path.exists(os.path.join(VO, 'vo_pilot.wav')):
        raise SystemExit('the pilot is frozen (vo_pilot.wav exists) and vo.wav is the episode: `trim` would overwrite it')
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
    script = pilot_script()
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
    if os.path.exists(os.path.join(VO, 'vo_pilot.wav')):
        raise SystemExit('the pilot is frozen (vo_pilot.wav exists) and vo.wav is the episode: `assemble` would overwrite it')
    script = pilot_script()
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


# ---------------------------------------------------------------- the episode: sections 3-18 after the frozen pilot
# Times are speech end to next speech start (what is heard), in seconds. The pilot (vo_pilot.wav, 0-48.747 s) is copied
# sample for sample; the new lines are placed after it, levelled the way `assemble` levelled the pilot's.
EP_LAND = 49.00          # "Let's", P3's first word: the lid snap (47.33) cuts straight into the cork, which gets ~1.3 s
EP_GAP = 0.60            # between two lines of a paragraph (the pilot's ran 0.45-0.79 s after the trim)
EP_PARA = 1.10           # between two paragraphs (script sections), where EP_HOLD says nothing
EP_SENT = (0.50, 0.75)   # a sentence break inside a take keeps the read's own pause, held inside this range
EP_TAIL = 21.0           # after the last word: ~9 s of silent lacing (Look's act layout), then section 19's 12 s with no
                         # narration (07:27-07:39 in the script); the exact length is Look's to confirm
EP_HOLD = {              # after this line: (gap, why). The script's holds, and room where the picture needs it
    'P3_5': (1.50, 'script hold: the choice OPEN TONIGHT / SAVE IT sways, 1.5 s, music and the dinner go on'),
    'P4_4': (1.50, 'script hold: the second choice, 1.5 s, glass clinks'),
    'P6_4': (1.20, 'the spiral match-cuts to Sam\'s shoes'),
    'P7_1': (3.60, 'after "Not even the price." (Look asked 3.6 s): the guard ushers the workers out, a tiny wedding invitation slides in, the NOT TODAY stamp'),
    'P9_1': (1.80, 'script hold: the prediction, 1.5-2 s, the fork and the café'),
    'P10_1': (0.90, 'the first bar lands (3 weeks, 31%)'),
    'P10_2': (1.20, 'the second bar lands (2 months, 6%) with the café bell'),
    'P11_4': (1.50, 'the calendar unfolds into a blank future month; the bell becomes a phone notification'),
    'P12_4': (1.50, 'Future Sam on his cloud: the tea, the signing'),
    'P14_3': (1.50, 'script hold: Future Sam freezes and looks to camera once, 1.5 s of silence (the music stops on the cut to '
                    'the closer framing), one teacup clink at its end; the page flips to today'),
    'P15_2': (2.00, 'the calendar fills, the two Sams merge, the grid becomes the museum floor plan; the opening theme returns quieter'),
    'P16_3': (1.20, 'track past the tiny guard, dwarfed by the hall'),
    'P17_3': (2.00, 'hold on the pristine shoes; match cut to the bedroom'),
    'P18_1': (1.50, 'Sam opens the box and lifts the pair; box rustle and room tone'),
}
EP_SPLIT = {             # gaps at the sentence breaks inside a take, in order; None keeps the read's own (EP_SENT)
    'P7_1': [1.50, 1.50, 1.50],      # script: four dry phrases, 1.5 s apart
    'P10_1': [0.70],                 # "...ten used it." / "About thirty-one percent."
    'P10_2': [0.70],
    'P12_3': [0.80],                 # the beat before "Suddenly, you're a very generous person."
    'P12_4': [0.80],                 # the beat before "Meet Future Sam."
    'P16_2': [0.80, 0.80],           # one exhibit at a time
    'P18_1': [1.10, 1.20],           # Tuesday: slower; the box and the room carry it (the lacing follows the last line)
    'P18_2': [1.60],
}
EP_PICKS = {'P6_2': 9}   # overrides of the scored pick, with the reasons below
EP_PICK_WHY = {          # the override, and the scored picks kept with a flag (each within reach of the pilot's range)
    'P6_2': 'pyin reads every take of this line high (113-175 Hz; the term is stressed) and finds no voicing in t6, the scored '
            'pick; a second estimator (YIN on the loud frames) puts t9, read "low and even", at 92.7 Hz, the pilot\'s pitch '
            '(M1 94.4, W2 95.4), and t6 at 101; t9 is word-perfect at 2.51 w/s',
    'P3_5': 'a question: its comma pause is taken out of the voiced-time pace (3.8), but its pace over the whole line is 2.78 w/s; '
            'the "quiet question" retake brings the pitch down to 96 Hz (the first six takes read 108-119)',
    'P4_4': 'the long question, 3.16 w/s voiced (2.53 over the line), 92.5 Hz: the "slow, deliberate" retake; the first six ran up to 3.9',
    'P8_1': 'a little slower than the pilot (2.18 w/s voiced) because of the list\'s commas; word-perfect, 97.8 Hz, the closest timbre',
    'P10_1': '3.09 w/s voiced, at the edge of the pilot\'s pace band (3.08); 95.2 Hz; the slowest and lowest of six word-perfect takes',
    'P10_2': '3.2 w/s voiced (2.5 over the line), 98 Hz: the "low and even" retake, so it matches P10_1 (the first six read 103-116 Hz)',
    'P13_2': 'slow (1.97 w/s) for a six-word line that names the term; 86.8 Hz, the "low and even" retake (the first six read 103-124 Hz)',
    'P14_1': 'deliberately dry and slow (2.1 w/s voiced) as it lists what Future Sam accepts; 95.2 Hz, word-perfect',
}
SPOKEN = {'2010': 'twenty ten'}     # how a written token is said, for the CTC alignment only
# The first three takes of the episode lines ran about 20 % faster than the pilot (3.07 vs 2.54 words a second of voiced
# time, all takes) and often higher (94-112 Hz against the pilot picks' 92). A test on four lines (8 requests) with a pace
# cue in the style annotation brought both back: "at a relaxed, measured pace" read 2.33-2.56 w/s (the pilot's picks:
# 2.07-2.68); "slow, deliberate" over-shot to 1.34-2.12. So every episode line gets takes 4-6 with this cue (`retake`).
PACE_CUE = 'at a relaxed, measured pace'
RETAKES = (4, 5, 6)


# After the drift screen, the lines whose every take still ran fast or high get takes 7-9 with a style of their own
# (`retake2`): the questions and the long fast lines a slower, lower read ("slow, deliberate" over-slows a plain line but
# suits these), the two lines that rose in pitch a low, even read.
SLOW, LOW = 'at a slow, deliberate pace', 'low and even'
QUIET_Q = 'gentle, a quiet question to the listener'
RESTYLE = {'P3_2': f'gentle, inviting, {SLOW}', 'P3_5': f'{QUIET_Q}, {LOW}, {PACE_CUE}', 'P4_4': f'{QUIET_Q}, {LOW}, {SLOW}',
           'P9_1': f'{QUIET_Q}, {LOW}, {SLOW}', 'P10_2': f'clear, matter-of-fact, {LOW}, {PACE_CUE}',
           'P13_2': f'calm, matter-of-fact, {LOW}, {PACE_CUE}', 'P6_2': f'calm, matter-of-fact, {LOW}, {PACE_CUE}',
           # the museum's return, read as calmly as its opening (M1 was the pilot's slowest line)
           'P16_1': f'calm, observational, {SLOW}', 'P16_2': f'calm, observational, listing them evenly, {SLOW}'}
RETAKES2 = (7, 8, 9)


def cmd_retake():
    """takes 4-6 of the episode lines (or the ids given), with PACE_CUE added to the line's style; with `retake2`,
    takes 7-9 of the RESTYLE lines in their own style"""
    from concurrent.futures import ThreadPoolExecutor
    second = sys.argv[1] == 'retake2'
    only = set(sys.argv[2:]) or (set(RESTYLE) if second else set())
    jobs = []
    for l in ep_lines():
        if only and l['id'] not in only:
            continue
        l = dict(l); l['style'] = RESTYLE[l['id']] if second else l['style'] + ', ' + PACE_CUE
        jobs += [(l, n) for n in (RETAKES2 if second else RETAKES)]
    with ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(vo.speak_one, l, n): (l['id'], n) for l, n in jobs}
        for f, (lid, n) in futs.items():
            try:
                print(lid, n, f.result()[1], flush=True)
            except Exception as e:
                print(lid, n, 'FAILED', e, flush=True)


def take_styles():
    """the style each take was requested with, from the request ledger (the last request for that take wins)"""
    st = {}
    for r in map(json.loads, open(os.path.join(vo.TAKES, 'requests.jsonl'))):
        st[(r['id'], r['take'])] = r['style']
    return st


def take_number(f):
    return int(re.search(r'_t(\d+)\.wav$', f).group(1))


def cmd_check_ep():
    """the episode lines' takes (all of them, 1-6): first the cheap measures on every take (pace, pitch, timbre against
    the pilot's picks; earshot's rank among the line's takes), then Whisper on the takes in that order until a
    word-perfect take with no drift is found (and on every take if none is). pick_ep then picks among the heard takes.
    Whisper takes ~10 s a take here, so the takes that cannot win are not transcribed."""
    import subprocess
    only = set(sys.argv[2:]) or {l['id'] for l in ep_lines()}
    cp = os.path.join(VO, 'check.json'); rep = json.load(open(cp)); styles = take_styles(); R = episode_ref(rep)
    ear = os.path.join(os.path.dirname(sys.executable), 'earshot')
    for line in ep_lines():
        lid = line['id']
        if lid not in only:
            continue
        old = {t['file']: t for t in rep['lines'].get(lid, {}).get('takes', [])}
        ref = norm_words(line['text']); takes = []
        for n in range(1, 10):
            p = os.path.join(vo.TAKES, f'{lid}_t{n}.wav'); f = os.path.relpath(p, EP01)
            if not os.path.exists(p):
                break
            t = dict(old.get(f, {'file': f}))
            if 'f0_median' not in t:
                x = vo.load(p, 16000); a, b = vo.speech_span(x, 16000)
                f0, spread = vo.pitch_median(vo.load(p, 24000), 24000)
                t.update({'speech_s': round(b - a, 3), 'lead_s': round(a, 3), 'trail_s': round(len(x) / 16000 - b, 3),
                          'wps': round(len(ref) / max(b - a, 0.1), 2), 'f0_median': f0 and round(f0, 1),
                          'f0_p90_p10': spread and round(spread, 2), 'peak': round(float(np.max(np.abs(vo.load(p, 24000)))), 3)})
            measure(t, len(ref), R); t['style'] = styles.get((lid, n))
            takes.append(t)
        if any('rank_z' not in t for t in takes):           # earshot ranks the line's takes against each other: all again
            out = subprocess.run([ear, 'rank', vo.RANK_QUERY, *[os.path.join(EP01, t['file']) for t in takes], '--json'],
                                 capture_output=True, text=True)
            try:
                for it in json.loads(out.stdout).get('results', []):
                    f = os.path.relpath(it.get('path') or it.get('file'), EP01)
                    for t in takes:
                        if t['file'] == f:
                            t['rank_z'] = it.get('z'); t['rank_verdict'] = it.get('verdict'); t['rank_like'] = it.get('sounds_most_like')
            except Exception:
                print('earshot failed', lid, out.stderr[-300:])
        for t in takes:
            t['pre_score'] = pre_score(t, R)
            if 'heard' in t:                                   # re-score what Whisper heard with today's word rules
                t['word_errors'], t['ops'] = vo.word_errors(ref, norm_words(t['heard']))
        for t in sorted(takes, key=lambda t: -t['pre_score']):
            if 'heard' not in t:
                r = vo.transcribe(vo.load(os.path.join(EP01, t['file']), 16000))
                t['heard'] = r['text'].strip(); t['word_errors'], t['ops'] = vo.word_errors(ref, norm_words(r['text']))
                print(lid, os.path.basename(t['file']), t['word_errors'], t['ops'], t['rate_wps'], 'w/s', t['f0_median'], 'Hz',
                      t['flags'], '|', t['heard'], flush=True)
            if t['word_errors'] == 0 and not t['flags']:
                break
        rep['lines'][lid] = {'text': line['text'], 'style': line['style'], 'takes': takes}
        pick_ep(rep, {lid})
        json.dump(rep, open(cp, 'w'), indent=1)
    vo._ASR.clear()
    bad = [lid for lid in only if rep['lines'][lid].get('retake')]
    print('lines whose pick still drifts or misreads:', bad or 'none')


def ep_lines(script=None):
    return [l for l in (script or vo.load_script())['lines'] if l['para'] not in PILOT]


def align(text, seg):
    """word times in a take (vo.ctc_align, then vo.refine) on the script's own words. An em dash splits two words; a
    token in SPOKEN is aligned as the words it is said as, then folded back into one word."""
    import soxr
    disp = text.replace('—', '— ').split()
    sub, owner = [], []
    for k, w in enumerate(disp):
        core = w.strip('.,?!:;')
        for s in (SPOKEN[core].split() if core in SPOKEN else [w]):
            sub.append(s); owner.append(k)
    W = vo.refine(vo.ctc_align(' '.join(sub), soxr.resample(seg, SR, 16000).astype(np.float32)), seg)
    out = []
    for k, w in enumerate(disp):
        idx = [i for i, o in enumerate(owner) if o == k]
        out.append([w, W[idx[0]][1], W[idx[-1]][2]])
    return out


def sentence_breaks(W):
    return [k for k in range(1, len(W)) if W[k - 1][0].endswith(('.', '?', '!'))]


def cut_take(p):
    """a take's speech, cut as `assemble` cut the pilot's: 40 ms before the voice, 120 ms after it, past any click"""
    x = vo.load(p, SR)
    a, b = vo.speech_span(x, SR, rel=-42.0)
    a = max(0.0, a - 0.040); b = min(len(x) / SR, b + 0.120)
    o = vo.onset(x)
    a = max(a, vo.zc(x, int(max(0.0, o - 0.10) * SR)) / SR)
    return x[int(round(a * SR)):int(b * SR)].copy()


def fade(seg):
    fi, fo = int(0.010 * SR), int(0.040 * SR)
    seg[:fi] *= np.linspace(0, 1, fi); seg[-fo:] *= np.linspace(1, 0, fo)
    return seg


def episode_segment(p, text, lid):
    """cut, tighten mid-sentence hesitations (CAP, as in the pilot), set each sentence break (EP_SPLIT, else the read's
    own pause held in EP_SENT), fade"""
    seg = cut_take(p)
    W = align(text, seg); br = sentence_breaks(W)
    natural = [W[k][1] - W[k - 1][2] for k in br]
    seg, tight = vo.tighten(seg, longest=CAP[0], keep=CAP[1])
    want = EP_SPLIT.get(lid) or [None] * len(br)
    assert len(want) == len(br), f'{lid}: {len(br)} sentence breaks, EP_SPLIT gives {len(want)}'
    W = align(text, seg); gaps = []
    for j in range(len(br) - 1, -1, -1):                      # last break first, so the earlier ones stay put
        k = br[j]
        w = want[j] if want[j] is not None else float(min(max(natural[j], EP_SENT[0]), EP_SENT[1]))
        seg, d = set_gap(seg, int(W[k - 1][2] * SR), int(W[k][1] * SR), w)
        gaps.append({'before': W[k][0], 'read_s': round(natural[j], 3), 'now_s': round(w, 3), 'set': want[j] is not None})
    return fade(seg), tight, gaps[::-1]


# ---- checks: pace, pitch and timbre against the pilot's picks, so a take that drifts from the pilot's voice is caught
BANDS = 100 * 2 ** (np.arange(19) / 3)                   # third-octave centres, 100 Hz - 6.4 kHz


def timbre(p, sr=24000):
    """level-normalised long-term spectrum of a take's voiced frames, in third-octave bands (dB)"""
    x = vo.load(p, sr); n, hop = 1024, 256
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    P = np.abs(np.fft.rfft(fr, axis=1)) ** 2; e = 10 * np.log10(P.sum(1) + 1e-12)
    P = P[e > np.percentile(e, 95) - 30].mean(0); f = np.fft.rfftfreq(n, 1 / sr)
    b = np.array([10 * np.log10(P[(f >= c * 2 ** -(1 / 6)) & (f < c * 2 ** (1 / 6))].sum() + 1e-12) for c in BANDS])
    return b - b.mean()


def artic_rate(p, nwords):
    """words per second of voiced time: the read's pace with its pauses (>= 0.2 s) taken out"""
    x = vo.load(p, 16000); e = vo.env_db(x, 16000); on = e > np.percentile(e, 95) - 40
    idx = np.where(on)[0]; on = on[idx[0]:idx[-1] + 1]
    t, run = 0, 0
    for v in on:
        if v: t += 1 + (run if run < 20 else 0); run = 0
        else: run += 1
    return nwords / max(t * 0.010, 0.1)


_pick_pilot = vo.pick


def episode_ref(rep):
    """the pilot's picks: median pitch and pace, mean timbre, and how far each pick sits from that timbre"""
    if 'episode_ref' in rep:
        return rep['episode_ref']
    script = {l['id']: l for l in pilot_script()['lines']}
    picks = {lid: PICKS.get(lid, L['pick']) for lid, L in rep['lines'].items() if lid in script}
    f0 = [rep['lines'][lid]['takes'][n - 1]['f0_median'] for lid, n in picks.items()]
    files = {lid: os.path.join(vo.TAKES, f'{lid}_t{n}.wav') for lid, n in picks.items()}
    tb = {lid: timbre(p) for lid, p in files.items()}; mean = np.mean(list(tb.values()), 0)
    rate = [artic_rate(p, len(norm_words(script[lid]['text']))) for lid, p in files.items() if not lid.startswith('Q')]
    R = {'about': "the pilot's picked takes (P1, P2), the voice the episode must match", 'f0_median': round(float(np.median(f0)), 1),
         'f0_range': [round(float(min(f0)), 1), round(float(max(f0)), 1)], 'rate_wps': round(float(np.median(rate)), 2),
         'rate_range': [round(float(min(rate)), 2), round(float(max(rate)), 2)], 'timbre_db': [round(float(v), 2) for v in mean],
         'timbre_dist_max': round(float(max(np.sqrt(np.mean((v - mean) ** 2)) for v in tb.values())), 2)}
    rep['episode_ref'] = R
    return R


def measure(t, nwords, R):
    """pace and timbre of a take against the pilot's picks, and its drift flags"""
    p = os.path.join(EP01, t['file'])
    if 'rate_wps' not in t: t['rate_wps'] = round(artic_rate(p, nwords), 2)
    if 'timbre_dist' not in t: t['timbre_dist'] = round(float(np.sqrt(np.mean((timbre(p) - np.array(R['timbre_db'])) ** 2))), 2)
    flags = []
    if t.get('f0_median') and abs(t['f0_median'] - R['f0_median']) > 10: flags.append(f"pitch {t['f0_median']} Hz")
    if not t.get('f0_median'): flags.append('no pitch reading (pyin finds no voicing: creak or breath?)')
    if abs(t['rate_wps'] / R['rate_wps'] - 1) > 0.12: flags.append(f"pace {t['rate_wps']} w/s")
    if t['timbre_dist'] > R['timbre_dist_max'] + 1.0: flags.append(f"timbre {t['timbre_dist']} dB off")
    if t['peak'] >= 0.999: flags.append('clipped')
    t['flags'] = flags
    return t


def pre_score(t, R):
    """everything but the words: 3 points for each drift flag, earshot's z, then closeness in pace, pitch and timbre"""
    s = -3.0 * len(t['flags']) + float(t.get('rank_z') or 0)
    d = abs((t.get('f0_median') or R['f0_median']) - R['f0_median'])
    s -= 6.0 * abs(t['rate_wps'] / R['rate_wps'] - 1) + 0.04 * d + 0.15 * max(0.0, d - 10)   # a big pitch jump costs more
    return round(s - 0.5 * t['timbre_dist'], 3)


def pick_ep(rep, only=()):
    """episode lines: word-perfect first; then no drift from the pilot's voice (pitch within 10 Hz of its median, pace
    within 12 % of its pace, timbre no further from its mean than the pilot's own picks + 1 dB); then earshot's
    preference and closeness in pace, pitch and timbre. Only takes Whisper has heard can be picked."""
    pil = [lid for lid in rep['lines'] if lid in {l['id'] for l in pilot_script()['lines']}]
    if any(lid in pil for lid in only) or not only:
        _pick_pilot(rep, [lid for lid in (only or pil) if lid in pil])
    R = episode_ref(rep)
    for lid, L in rep['lines'].items():
        if lid in pil or (only and lid not in only):
            continue
        nw = len(norm_words(L['text'])); best, bs = None, -1e9
        for n, t in enumerate(L['takes'], 1):
            assert take_number(t['file']) == n
            measure(t, nw, R)
            if 'word_errors' not in t:
                continue
            t['pick_score'] = round(pre_score(t, R) - 10.0 * t['word_errors'], 3)
            if t['pick_score'] > bs:
                best, bs = n, t['pick_score']
        L['pick'] = EP_PICKS.get(lid, best)
        pk = L['takes'][L['pick'] - 1]
        why = pk['flags'] + ([f"{pk['word_errors']} word error(s): {' '.join(pk['ops'])}"] if pk['word_errors'] else [])
        L['retake'] = bool(why)
        print('pick', lid, L['pick'], {take_number(t['file']): t.get('pick_score') for t in L['takes']}, 'RETAKE ' + '; '.join(why) if why else '', flush=True)


vo.pick = pick_ep


def pilot_level(PL, pil):
    """the gain `assemble` gave the pilot, recovered from M1: its take cut and levelled as `assemble` did, against M1 in
    vo_pilot.wav (least squares). A new line then gets M1's gain moved 70 % of the way its level differs, as in assemble."""
    out = {}
    for lid in ('M1', 'W4'):                                   # W4 only checks that the relation holds
        l = next(x for x in PL['lines'] if x['id'] == lid)
        seg, _ = vo.tighten(cut_take(os.path.join(EP01, l['take'])), longest=CAP[0], keep=CAP[1])
        seg = fade(seg)
        i0 = int(round(l['t0'] * SR))                         # t0 is rounded to 1 ms: find the exact sample
        lag = max(range(-48, 49), key=lambda d: np.dot(pil[i0 + d:i0 + d + len(seg)].astype(np.float64), seg))
        y = pil[i0 + lag:i0 + lag + len(seg)].astype(np.float64) / 2 ** 31
        k = float(np.dot(y, seg) / np.dot(seg, seg))
        out[lid] = {'gain': k, 'level_db': float(np.percentile(vo.env_db(seg, SR), 95)),
                    'residual_db': round(float(20 * np.log10(np.sqrt(np.mean((y - k * seg) ** 2)) / np.sqrt(np.mean(y ** 2)))), 1),
                    'gain_db_in_lines': l['gain_db']}
    m, w = out['M1'], out['W4']
    pred = m['gain'] * 10 ** (0.7 * (m['level_db'] - w['level_db']) / 20)
    out['check_W4_db'] = round(float(20 * np.log10(w['gain'] / pred)), 3)
    return out


def cmd_episode():
    import hashlib, shutil, soundfile as sf
    names = ('vo.wav', 'words.json', 'lines.json')
    P = {n: os.path.join(VO, n.replace('.', '_pilot.')) for n in names}
    if not os.path.exists(P['vo.wav']):
        assert 'episode' not in json.load(open(os.path.join(VO, 'lines.json'))), 'vo.wav is the episode and vo_pilot.wav is gone'
        for n in names: shutil.copy2(os.path.join(VO, n), P[n])
    pil, sr = sf.read(P['vo.wav'], dtype='int32'); assert sr == SR and pil.ndim == 1
    PL = json.load(open(P['lines.json'])); pwords = json.load(open(P['words.json']))
    script = vo.load_script(); chk = json.load(open(os.path.join(VO, 'check.json')))
    lev = pilot_level(PL, pil)
    print('pilot level from M1:', {k: v for k, v in lev['M1'].items()}, '| W4 predicted within', lev['check_W4_db'], 'dB', flush=True)
    assert abs(lev['check_W4_db']) < 0.05 and lev['M1']['residual_db'] < -40, 'the pilot level could not be recovered'
    pieces, lines, words = [], [], []
    cursor = len(pil); prev_end = PL['summary']['P2'][1]; prev_para = 'P2'
    for line in ep_lines(script):
        lid = line['id']; n = EP_PICKS.get(lid, chk['lines'][lid]['pick'])
        p = os.path.join(vo.TAKES, f'{lid}_t{n}.wav')
        seg, tight, gaps = episode_segment(p, line['text'], lid)
        lv = float(np.percentile(vo.env_db(seg, SR), 95))
        g = lev['M1']['gain'] * 10 ** (0.7 * (lev['M1']['level_db'] - lv) / 20)
        seg = (seg * g).astype(np.float64)
        W = align(line['text'], seg)
        prev = lines[-1]['id'] if lines else 'W4'
        if not lines:
            gap, why = EP_LAND - prev_end, f'lands "{W[0][0]}" at {EP_LAND} s (EP_LAND)'
        elif prev in EP_HOLD:
            gap, why = EP_HOLD[prev]
        elif line['para'] != prev_para:
            gap, why = EP_PARA, 'between paragraphs'
        else:
            gap, why = EP_GAP, None
        start = prev_end + gap - W[0][1]
        s0 = int(round(start * SR))
        assert s0 >= cursor, f'{lid}: the gap {gap} s is shorter than the takes\' own edges'
        pieces.append((s0, seg)); cursor = s0 + len(seg); t0 = s0 / SR
        for w, a, b in W:
            words.append({'w': w, 't0': round(t0 + a, 3), 't1': round(t0 + b, 3), 'line': lid, 'para': line['para']})
        L = {'id': lid, 'para': line['para'], 'text': line['text'], 'style': line['style'],
             't0': round(t0, 3), 't1': round(cursor / SR, 3), 'speech_t0': round(t0 + W[0][1], 3), 'speech_t1': round(t0 + W[-1][2], 3),
             'gap_before_s': round(t0 + W[0][1] - prev_end, 3), 'take': os.path.relpath(p, EP01),
             'alternates': [os.path.relpath(os.path.join(vo.TAKES, f'{lid}_t{k}.wav'), EP01) for k in range(1, vo.N_TAKES + 1) if k != n],
             'why': EP_PICK_WHY.get(lid, 'best score in check.json (pick_ep)'),
             'gain_db': round(lev['M1']['gain_db_in_lines'] + 0.7 * (lev['M1']['level_db'] - lv), 2)}
        if why: L['gap_why'] = why
        if tight: L['tightened'] = tight
        if gaps: L['sentence_gaps'] = gaps
        lines.append(L); prev_end = t0 + W[-1][2]; prev_para = line['para']
        print(lid, n, f'{L["speech_t0"]:.3f}-{L["speech_t1"]:.3f}', f'(+{L["gap_before_s"]:.2f})', ' '.join(f'{w}@{a + t0:.2f}' for w, a, b in W[:4]), '...', flush=True)
    N = int(round((prev_end + EP_TAIL) * SR))
    y = np.zeros(N, np.int32); y[:len(pil)] = pil
    for s0, seg in pieces:
        q = np.clip(np.round(seg * 2 ** 23), -2 ** 23, 2 ** 23 - 1).astype(np.int64)
        y[s0:s0 + len(seg)] = (q << 8).astype(np.int32)
    carried = None
    if 'keep-whisper' in sys.argv[2:]:
        # only the silences changed: the speech must be the same samples in the same order as in the vo.wav Whisper
        # last heard, and then that word check carries over instead of a second full CPU transcription
        old, _ = sf.read(os.path.join(VO, 'vo.wav'), dtype='int32')
        prev_w = json.load(open(os.path.join(VO, 'lines.json'))).get('episode', {}).get('whisper')
        assert prev_w, 'no Whisper result on the previous vo.wav to carry over'
        assert np.array_equal(old[old != 0], y[y != 0]), 'the speech changed, not just the silences: run Whisper again'
        carried = dict(prev_w, carried_over={
            'from_seconds': round(len(old) / SR, 3), 'from_md5_int32': hashlib.md5(old.tobytes()).hexdigest(),
            'why': 'only the digital silence between lines changed (every non-zero sample identical and in the same order), '
                   'so the full-file Whisper check on the previous vo.wav stands for this one'})
        del old
    sf.write(os.path.join(VO, 'vo.wav'), y, SR, subtype='PCM_24')
    back, _ = sf.read(os.path.join(VO, 'vo.wav'), dtype='int32')
    same = bool(np.array_equal(back[:len(pil)], pil))
    md5 = lambda a: hashlib.md5(a.tobytes()).hexdigest()
    assert same, 'the pilot samples changed'
    peak = float(20 * np.log10(np.abs(back[len(pil):]).max() / 2 ** 31))
    words_all = pwords + words
    json.dump(words_all, open(os.path.join(VO, 'words.json'), 'w'), indent=0, ensure_ascii=False)
    allL = PL['lines'] + lines
    S = dict(PL['summary'])
    for para in sorted({l['para'] for l in allL}, key=lambda s: int(s[1:])):
        ls = [l for l in allL if l['para'] == para]; S[para] = [ls[0]['speech_t0'], ls[-1]['speech_t1']]
    S['duration'] = round(N / SR, 3)
    holds = [{'after': l_prev['id'], 'word': next(w['w'] for w in reversed(words_all) if w['line'] == l_prev['id']),
              'gap_s': l['gap_before_s'], 'why': l.get('gap_why')} for l_prev, l in zip(allL, allL[1:]) if l.get('gap_before_s', 0) >= 0.95]
    inner = [{'line': l['id'], 'before': g['before'], 'gap_s': g['now_s']} for l in lines for g in l.get('sentence_gaps', []) if g['set'] and g['now_s'] >= 0.95]
    out = dict(PL); out['duration'] = S['duration']; out['summary'] = S; out['lines'] = allL
    out['episode'] = {
        'about': 'the whole episode: the pilot (P1-P2) copied sample for sample from vo_pilot.wav, then sections 3-18 (P3-P18), '
                 'one take per line, placed by speech-to-speech gaps (tools/vo_ep01.py episode); digital silence between lines',
        'pilot': {'samples': len(pil), 'seconds': round(len(pil) / SR, 3), 'identical': same, 'md5_int32': md5(pil)},
        'land': {'P3_1': EP_LAND}, 'gap_s': EP_GAP, 'paragraph_gap_s': EP_PARA, 'sentence_gap_range_s': list(EP_SENT),
        'tail_s': EP_TAIL, 'holds': holds, 'holds_inside_takes': inner,
        'level': {'how': "M1's gain recovered from vo_pilot.wav; each new line levelled 70 % of the way to it, as assemble did",
                  'M1': {k: round(v, 6) if isinstance(v, float) else v for k, v in lev['M1'].items()}, 'check_W4_db': lev['check_W4_db']},
        'new_peak_dbfs': round(peak, 2)}
    json.dump(out, open(os.path.join(VO, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
    print('vo.wav', S['duration'], 's; pilot identical:', same, '; new lines peak', round(peak, 2), 'dBFS', flush=True)
    for para in [k for k in S if k.startswith('P')]:
        w = next(x for x in words_all if x['para'] == para)
        print(f'  {para}: first word "{w["w"]}" at {w["t0"]:.3f} s ({int(w["t0"] // 60)}:{w["t0"] % 60:05.2f})')
    for h in holds: print('  hold after', h['after'], h['word'], h['gap_s'], 's', h['why'] or '')
    if carried:
        out['episode']['whisper'] = carried
        json.dump(out, open(os.path.join(VO, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
        print('whisper on vo.wav (carried over, speech identical):', carried['word_errors'], 'of', carried['words'], carried['ops'], flush=True)
        return
    r = vo.transcribe(vo.load(os.path.join(VO, 'vo.wav'), 16000))
    ref_w = [w for l in script['lines'] for w in norm_words(l['text'])]
    errs, ops = vo.word_errors(ref_w, norm_words(r['text']))
    out['episode']['whisper'] = {'word_errors': errs, 'words': len(ref_w), 'ops': ops, 'text': r['text'].strip()}
    json.dump(out, open(os.path.join(VO, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
    print('whisper on vo.wav:', errs, 'of', len(ref_w), ops, flush=True)


if __name__ == '__main__':
    os.makedirs(vo.TAKES, exist_ok=True)
    {'speak': vo.cmd_speak, 'check': vo.cmd_check, 'assemble': cmd_assemble, 'trim': cmd_trim,
     'retake': cmd_retake, 'retake2': cmd_retake, 'check_ep': cmd_check_ep, 'episode': cmd_episode}[sys.argv[1]]()
