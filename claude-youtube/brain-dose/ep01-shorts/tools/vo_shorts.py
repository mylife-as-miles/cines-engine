#!/usr/bin/env python3
"""Brain Dose Shorts: the narration for the three Shorts (the two Ep01 companions and the standalone Short 03), from one
script (audio/vo/script.json), so the voice is one session's.

    python3 tools/vo_shorts.py plan                    # no request: the lines, styles, request count and one request body
    python3 tools/vo_shorts.py speak --go [ids]        # 3 takes a line -> audio/vo/takes/ (skips takes it has; 78 requests)
    $EP tools/vo_shorts.py check [ids]                 # pace, pitch and timbre against Ep01's picks; earshot rank; Whisper
                                                       # -> audio/vo/check.json, with each line's pick and retake flag
    python3 tools/vo_shorts.py retake --go [ids]       # the capped retake round: takes 4-6 of the flagged lines (at most
                                                       # RETAKE_LINES lines, 24 requests), the style corrected by the flag
    $EP tools/vo_shorts.py assemble [short01 ...]      # the picks -> shortNN/audio/vo/vo.wav (48 kHz, 24-bit), words.json,
                                                       # lines.json, for the directors to re-time their cues to

$EP is the earshot venv python (/home/user/leonxlnx/earshot/.venv/bin/python). Run from claude-youtube/brain-dose/ep01-shorts.
`speak` and `retake` send paid TTS requests: they refuse to run without --go, which is given only once the author's go
has been relayed, and never past budget() requests in the ledger (audio/vo/takes/requests.jsonl).

The machinery is Ep01's (pop-test/tools/vo.py, imported, not copied, and Ep01's own helpers from ep01/tools/vo_ep01.py):
the same voice, model, request shape and style annotation, the same word check (Whisper large-v3-turbo, with Ep01's word
normalising), the same earshot rank, the same word timing (Viterbi CTC alignment on wav2vec2-base-960h, ends extended
through the voiced sound), the same cuts (zero crossings, 5 ms fades, silence only). What is new here:
- pace: the PDF asks 150-155 WPM on explanatory beats, where Ep01's sections ran about 136 (2.27 words a second from a
  section's first word to its last; 126 over the whole narration). Ep01's episode pace cue ('at a relaxed, measured
  pace') is dropped: its takes read 2.73 words a second of voiced time, the first-round takes without it 3.04, and the
  Shorts need about 3.0. The rest comes from the edit: 0.40 s between lines (Ep01 0.60), 0.55 s between script rows
  (Ep01 1.10 between sections), sentence breaks inside a take held at 0.30-0.45 s (Ep01 0.50-0.75);
- the check compares each take with the voice the audience heard in Ep01 (Ep01's 68 picked takes: pitch, timbre) and
  holds the explanatory lines to 2.75-3.25 words a second of voiced time;
- the questions use Ep01's settled question style from the start ('a quiet question to the listener, low and even'),
  and the lines that name a term use 'low and even' (Ep01's naming lines read 103-175 Hz until they had it);
- the retake round is capped, and its style follows the flag: a fast take gets Ep01's 'at a relaxed, measured pace',
  a high one 'low and even', a misread or a slow one the same style again;
- the Shorts are levelled together (each line 70 % of the way to the picks' median loud level, as Ep01's pilot was)
  and share one peak gain, so the voices match;
- Short 03's editorial hold after "What is seventeen times nineteen?" is set here and never longer than 2.0 s (MAX_HOLD);
  its "2016" is aligned as "twenty sixteen", as Ep01's 2010 was.
"""
import json, os, re, sys
import numpy as np

SH = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))      # brain-dose/ep01-shorts
EP01 = os.path.normpath(os.path.join(SH, '..', 'ep01'))
POP = os.path.normpath(os.path.join(SH, '..', '..', 'pop-test'))
sys.path.insert(0, os.path.join(POP, 'tools'))
sys.path.insert(0, os.path.join(EP01, 'tools'))
import vo                                     # noqa: E402
import vo_ep01 as E                           # noqa: E402  (Ep01's helpers and word rules; it points vo at Ep01, so re-point)

VO = os.path.join(SH, 'audio', 'vo')
vo.ROOT = SH
vo.SCRIPT = os.path.join(VO, 'script.json')
vo.VO = VO
vo.TAKES = os.path.join(VO, 'takes')
vo.PICKS, vo.PICK_WHY = {}, {}
SR = vo.SR
norm_words = E.norm_words                     # Ep01's: plain letters, numbers said, em dash and hyphen split
E.YEARS['2016'] = 'twenty sixteen'            # the word check: "2016" and "twenty sixteen" compare equal
E.SPOKEN['2016'] = 'twenty sixteen'           # the alignment: aligned as the words it is said as, folded back into one
SHORTS = ('short01', 'short02', 'short03')

# ---------------------------------------------------------------- requests
N_TAKES = 3                    # takes 1-3 of every line
RETAKES = (4, 5, 6)            # the retake round
RETAKE_LINES = 8               # at most this many lines (of 26) get a retake round: 24 requests
RELAXED, LOW = 'at a relaxed, measured pace', 'low and even'


def budget():
    """every request the plan allows, counted against the ledger: 3 takes a line, plus the capped retake round"""
    return len(lines()) * N_TAKES + RETAKE_LINES * len(RETAKES)


# ---------------------------------------------------------------- pace and voice
PACE = {'explain': (3.0, 0.08)}   # words a second of voiced time (pauses of 0.2 s or more taken out): target, tolerance
                                  # (2.75-3.25). The other kinds (question, pair, direct, closer) are held to the voice
                                  # only; their beats and holds are set here
REF_RATE = 2.78                   # Ep01's picks, the median voiced rate: the closeness target for the other kinds

# ---------------------------------------------------------------- timing (seconds of vo.wav; speech end to next speech start)
HEAD = 0.30          # before the first word: a Short starts on the voice
TAIL = {'short01': 1.50,   # after "jewels.": Sam walks out, the hard cut to the guard by the crown jewels
        'short02': 1.50,   # after "problems.": the phone face-down, the book opening, the hard cut
        'short03': 1.20}   # after "thinking.": the bubble snaps into place (323), a tiny beat, the hard cut
GAP = 0.40           # between two lines in one script row (Ep01: 0.60)
ROW_GAP = 0.55       # between two script rows (Ep01: 1.10 between sections)
SENT = (0.30, 0.45)  # a sentence break inside a take keeps the read's own pause, held inside this range (Ep01: 0.50-0.75)
CAP = (0.30, 0.25)   # a silence inside a sentence longer than 0.30 s is cut to 0.25 s (Ep01's)
BEAT = {'S1_9': 0.60, 'S2_1': 0.55, 'S2_8': 0.55}   # the pairs: the beat between the two sentences, set in the edit
HOLD = {             # after this line: (gap, why); the directors' holds go here once their picture asks for room
    'S3_2': (1.80, 'the editorial hold after the arithmetic question (the PDF: 2.0 s at most): the tiny blink and the tick'),
}
MAX_HOLD = {'S3_2': 2.0}   # the script's ceilings on a hold
PICKS, PICK_WHY = {}, {}   # overrides of the scored pick, with the reasons
assert all(HOLD[k][0] <= v for k, v in MAX_HOLD.items() if k in HOLD), 'a hold is longer than the script allows'


def lines(short=None):
    return [l for l in vo.load_script()['lines'] if short in (None, l['short'])]


def take_path(lid, n):
    return os.path.join(vo.TAKES, f'{lid}_t{n}.wav')


def ledger():
    p = os.path.join(vo.TAKES, 'requests.jsonl')
    return [json.loads(x) for x in open(p)] if os.path.exists(p) else []


def body(line):
    """the request speak_one sends (vo.speak_one builds it; this copy is only for `plan`, to show it)"""
    return {'model': vo.MODEL, 'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': vo.VOICE}]},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': line['text'],
                      'annotations': [{'type': 'speech_metadata', 'style': line['style']}]}]}]}


def cmd_plan():
    L = lines(); words = {s: sum(len(norm_words(l['text'])) for l in L if l['short'] == s) for s in SHORTS}
    for l in L:
        print(f"{l['id']:5} {l['row']:12} {l['kind']:8} {len(norm_words(l['text'])):3}w  [{l['style']}]  {l['text']}")
    print('words:', words, '| lines:', len(L), '| first round:', len(L) * N_TAKES, 'requests; retake round at most',
          RETAKE_LINES * len(RETAKES), '; budget', budget(), '; in the ledger now', len(ledger()))
    print('request body (S1_1):', json.dumps(body(L[0]), ensure_ascii=False))


def run_jobs(jobs):
    from concurrent.futures import ThreadPoolExecutor
    if '--go' not in sys.argv:
        raise SystemExit('paid TTS: run with --go, and only once the author\'s go has been relayed')
    jobs = [(l, n) for l, n in jobs if not os.path.exists(take_path(l['id'], n))]
    spent = len(ledger())
    if spent + len(jobs) > budget():
        raise SystemExit(f'{spent} requests in the ledger + {len(jobs)} would pass the budget of {budget()}')
    print(len(jobs), 'requests;', spent, 'in the ledger before', flush=True)
    import threading
    stop = threading.Event()                  # a cap or quota answer stops the run: nothing queued after it is sent, nothing retried

    def one(l, n):
        if stop.is_set():
            raise RuntimeError('not sent: the run stopped after a cap or quota answer')
        try:
            return vo.speak_one(l, n)
        except Exception as e:
            if re.search(r'429|quota|rate.?limit|resource.?exhausted|\bcap\b', str(e), re.I):
                stop.set()
            raise

    with ThreadPoolExecutor(3) as ex:
        futs = {ex.submit(one, l, n): (l['id'], n) for l, n in jobs}
        for f, (lid, n) in futs.items():
            try:
                print(lid, n, f.result()[1], flush=True)
            except Exception as e:
                print(lid, n, 'FAILED', e, flush=True)
    if stop.is_set():
        raise SystemExit('stopped on a cap or quota answer; not retried')


def ids():
    return {a for a in sys.argv[2:] if not a.startswith('--')}


def cmd_speak():
    only = ids()
    run_jobs([(l, n) for l in lines() if not only or l['id'] in only for n in range(1, N_TAKES + 1)])


def retake_style(line, flags):
    """the style for the retake round, from the pick's flags: fast -> Ep01's measured cue (-10 % in its takes); high ->
    'low and even' (Ep01's naming lines came down to 87-98 Hz with it); a misread or a slow read -> the same style"""
    s = line['style']
    if any(f.startswith('pace') and 'fast' in f for f in flags) and RELAXED not in s:
        s += ', ' + RELAXED
    if any(f.startswith('pitch') and 'high' in f for f in flags) and LOW not in s:
        s += ', ' + LOW
    return s


def cmd_retake():
    rep = json.load(open(os.path.join(VO, 'check.json')))
    only = ids()
    want = [(lid, L) for lid, L in rep['lines'].items() if (lid in only if only else L.get('retake'))]
    want.sort(key=lambda x: x[1]['takes'][x[1]['pick'] - 1].get('pick_score', 0))       # the worst picks first
    if len(want) > RETAKE_LINES:
        print('capped at', RETAKE_LINES, 'lines; not retaken:', [lid for lid, _ in want[RETAKE_LINES:]])
        want = want[:RETAKE_LINES]
    by_id = {l['id']: l for l in lines()}
    jobs = []
    for lid, L in want:
        pk = L['takes'][L['pick'] - 1]
        l = dict(by_id[lid]); l['style'] = retake_style(l, pk.get('flags', []) + [f'misread {o}' for o in pk.get('ops', [])])
        print(lid, 'retake style:', l['style'])
        jobs += [(l, n) for n in RETAKES]
    run_jobs(jobs)


# ---------------------------------------------------------------- check
def take_styles():
    return {(r['id'], r['take']): r['style'] for r in ledger()}


def ep01_ref():
    """the voice the audience heard: Ep01's 68 picked takes, one a line. Pitch from Ep01's check.json; voiced rate and timbre measured
    here on the same files"""
    cp = os.path.join(VO, 'check.json')
    if os.path.exists(cp):
        r = json.load(open(cp)).get('ep01_ref')
        if r:
            return r
    chk = json.load(open(os.path.join(EP01, 'audio', 'vo', 'check.json')))
    L = json.load(open(os.path.join(EP01, 'audio', 'vo', 'lines.json')))['lines']
    f0, rate, tb = [], [], []
    for l in L:
        n = int(re.search(r'_t(\d+)\.wav$', l['take']).group(1)); p = os.path.join(EP01, l['take'])
        t = chk['lines'][l['id']]['takes'][n - 1]
        if t.get('f0_median'): f0.append(t['f0_median'])
        if 'question' not in l['style'] and 'deadpan:' not in l['style']:
            rate.append(E.artic_rate(p, len(norm_words(l['text']))))
        tb.append(E.timbre(p))
    mean = np.mean(tb, 0); dist = [float(np.sqrt(np.mean((v - mean) ** 2))) for v in tb]
    return {'about': "Ep01's picked takes (all 68 lines): the voice the Shorts must match", 'takes': len(L),
            'f0_median': round(float(np.median(f0)), 1), 'f0_p10_p90': [round(float(np.percentile(f0, q)), 1) for q in (10, 90)],
            'rate_wps': round(float(np.median(rate)), 2), 'rate_p10_p90': [round(float(np.percentile(rate, q)), 2) for q in (10, 90)],
            'timbre_db': [round(float(v), 2) for v in mean], 'timbre_dist_p90': round(float(np.percentile(dist, 90)), 2)}


def measure(t, line, R):
    p = os.path.join(SH, t['file']); nw = len(norm_words(line['text']))
    if 'f0_median' not in t:
        x = vo.load(p, 16000); a, b = vo.speech_span(x, 16000)
        f0, spread = vo.pitch_median(vo.load(p, 24000), 24000)
        t.update({'speech_s': round(b - a, 3), 'wps_line': round(nw / max(b - a, 0.1), 2), 'f0_median': f0 and round(f0, 1),
                  'f0_p90_p10': spread and round(spread, 2), 'peak': round(float(np.max(np.abs(vo.load(p, 24000)))), 3)})
    if 'rate_wps' not in t: t['rate_wps'] = round(E.artic_rate(p, nw), 2)
    if 'timbre_dist' not in t:
        t['timbre_dist'] = round(float(np.sqrt(np.mean((E.timbre(p) - np.array(R['timbre_db'])) ** 2))), 2)
    flags = []
    if t.get('f0_median') and t['f0_median'] - R['f0_median'] > 10: flags.append(f"pitch high {t['f0_median']} Hz")
    if t.get('f0_median') and R['f0_median'] - t['f0_median'] > 10: flags.append(f"pitch low {t['f0_median']} Hz")
    if not t.get('f0_median'): flags.append('no pitch reading (pyin finds no voicing: creak or breath?)')
    if line['kind'] in PACE:
        want, tol = PACE[line['kind']]
        if t['rate_wps'] > want * (1 + tol): flags.append(f"pace fast {t['rate_wps']} w/s")
        if t['rate_wps'] < want * (1 - tol): flags.append(f"pace slow {t['rate_wps']} w/s")
    if t['timbre_dist'] > R['timbre_dist_p90'] + 1.0: flags.append(f"timbre {t['timbre_dist']} dB off")
    if t['peak'] >= 0.999: flags.append('clipped')
    t['flags'] = flags
    return t


def pre_score(t, line, R):
    """everything but the words: 3 points a drift flag, earshot's z, then closeness in pace, pitch and timbre"""
    want = PACE[line['kind']][0] if line['kind'] in PACE else REF_RATE
    d = abs((t.get('f0_median') or R['f0_median']) - R['f0_median'])
    s = -3.0 * len(t['flags']) + float(t.get('rank_z') or 0)
    s -= 6.0 * abs(t['rate_wps'] / want - 1) + 0.04 * d + 0.15 * max(0.0, d - 10)
    return round(s - 0.5 * t['timbre_dist'], 3)


def pick(rep, only=()):
    """word-perfect first; then no drift (pitch within 10 Hz of Ep01's picks, timbre within their spread + 1 dB, the
    explanatory lines' pace in 2.75-3.25 w/s); then earshot and closeness. Only takes Whisper has heard can be picked."""
    by_id = {l['id']: l for l in lines()}
    for lid, L in rep['lines'].items():
        if only and lid not in only:
            continue
        best, bs = None, -1e9
        for n, t in enumerate(L['takes'], 1):
            if 'word_errors' not in t:
                continue
            t['pick_score'] = round(t['pre_score'] - 10.0 * t['word_errors'], 3)
            if t['pick_score'] > bs:
                best, bs = n, t['pick_score']
        L['pick'] = PICKS.get(lid, best)
        pk = L['takes'][L['pick'] - 1]
        why = pk['flags'] + ([f"{pk['word_errors']} word error(s): {' '.join(pk['ops'])}"] if pk['word_errors'] else [])
        L['retake'] = bool(why); L['why'] = PICK_WHY.get(lid, '; '.join(why) or 'best score')
        print('pick', lid, L['pick'], {int(re.search(r'_t(\d+)', t['file']).group(1)): t.get('pick_score') for t in L['takes']},
              'RETAKE ' + '; '.join(why) if why else '', flush=True)


def cmd_check():
    import subprocess
    only = ids()
    cp = os.path.join(VO, 'check.json')
    rep = json.load(open(cp)) if os.path.exists(cp) else {'rank_query': vo.RANK_QUERY, 'lines': {}}
    R = rep['ep01_ref'] = ep01_ref(); styles = take_styles()
    ear = os.path.join(os.path.dirname(sys.executable), 'earshot')
    print('Ep01 reference:', {k: v for k, v in R.items() if k != 'timbre_db'}, flush=True)
    for line in lines():
        lid = line['id']
        if only and lid not in only:
            continue
        old = {t['file']: t for t in rep['lines'].get(lid, {}).get('takes', [])}
        ref = norm_words(line['text']); takes = []
        for n in range(1, 10):
            p = take_path(lid, n)
            if not os.path.exists(p):
                break
            f = os.path.relpath(p, SH); t = dict(old.get(f, {'file': f}))
            measure(t, line, R); t['style'] = styles.get((lid, n))
            takes.append(t)
        if not takes:
            continue
        if any('rank_z' not in t for t in takes):
            out = subprocess.run([ear, 'rank', vo.RANK_QUERY, *[os.path.join(SH, t['file']) for t in takes], '--json'],
                                 capture_output=True, text=True)
            try:
                for it in json.loads(out.stdout).get('results', []):
                    f = os.path.relpath(it.get('path') or it.get('file'), SH)
                    for t in takes:
                        if t['file'] == f:
                            t['rank_z'] = it.get('z'); t['rank_verdict'] = it.get('verdict'); t['rank_like'] = it.get('sounds_most_like')
            except Exception:
                print('earshot failed', lid, out.stderr[-300:])
        for t in takes:
            t['pre_score'] = pre_score(t, line, R)
            if 'heard' in t:
                t['word_errors'], t['ops'] = vo.word_errors(ref, norm_words(t['heard']))
        for t in sorted(takes, key=lambda t: -t['pre_score']):     # Whisper in that order, until a clean take
            if 'heard' not in t:
                r = vo.transcribe(vo.load(os.path.join(SH, t['file']), 16000))
                t['heard'] = r['text'].strip(); t['word_errors'], t['ops'] = vo.word_errors(ref, norm_words(r['text']))
                print(lid, os.path.basename(t['file']), t['word_errors'], t['ops'], t['rate_wps'], 'w/s', t['f0_median'], 'Hz',
                      t['flags'], '|', t['heard'], flush=True)
            if t['word_errors'] == 0 and not t['flags']:
                break
        rep['lines'][lid] = {'short': line['short'], 'kind': line['kind'], 'text': line['text'], 'style': line['style'], 'takes': takes}
        pick(rep, {lid})
        json.dump(rep, open(cp, 'w'), indent=1, ensure_ascii=False)
    vo._ASR.clear()
    bad = [lid for lid, L in rep['lines'].items() if L.get('retake')]
    print('lines whose pick still drifts or misreads:', bad or 'none', '| retake round would take', min(len(bad), RETAKE_LINES) * len(RETAKES), 'requests')


# ---------------------------------------------------------------- assemble
def segment(p, text, lid):
    """a take cut as Ep01's were (40 ms before the voice, 120 ms after, past any click), mid-sentence hesitations capped
    (CAP), each sentence break set (BEAT for a pair, else the read's own pause held in SENT), faded"""
    seg = E.cut_take(p)
    W = E.align(text, seg); br = E.sentence_breaks(W)
    natural = [W[k][1] - W[k - 1][2] for k in br]
    seg, tight = vo.tighten(seg, longest=CAP[0], keep=CAP[1])
    W = E.align(text, seg); gaps = []
    for j in range(len(br) - 1, -1, -1):                      # last break first, so the earlier ones stay put
        k = br[j]
        w = BEAT[lid] if lid in BEAT else float(min(max(natural[j], SENT[0]), SENT[1]))
        seg, d = E.set_gap(seg, int(W[k - 1][2] * SR), int(W[k][1] * SR), w)
        gaps.append({'before': W[k][0], 'read_s': round(natural[j], 3), 'now_s': round(w, 3), 'beat': lid in BEAT})
    return E.fade(seg), tight, gaps[::-1]


def wpm(ws):
    return round(60 * len(ws) / max(ws[-1]['t1'] - ws[0]['t0'], 0.1), 1)


def cmd_assemble():
    import hashlib, soundfile as sf
    want = [s for s in ([a for a in sys.argv[2:] if a in SHORTS] or SHORTS) if lines(s)]
    chk = json.load(open(os.path.join(VO, 'check.json')))
    picked = {}
    for line in lines():                                      # every Short, so the levelling is shared
        lid = line['id']; n = PICKS.get(lid, chk['lines'][lid]['pick'])
        p = take_path(lid, n); seg, tight, gaps = segment(p, line['text'], lid)
        picked[lid] = (line, n, p, seg, tight, gaps, float(np.percentile(vo.env_db(seg, SR), 95)))
    ref = float(np.median([q[6] for q in picked.values()]))
    gain = {lid: 10 ** ((ref - q[6]) / 20 * 0.7) for lid, q in picked.items()}
    peak = max(float(np.max(np.abs(q[3]))) * gain[lid] for lid, q in picked.items())
    G = 10 ** (-3.0 / 20) / peak                              # one gain for both: the louder Short's peak at -3 dBFS
    for short in want:
        pieces, L, words = [], [], []
        t = HEAD; prev = None
        for line in lines(short):
            lid = line['id']; _, n, p, seg, tight, gaps, lv = picked[lid]
            seg = (seg * gain[lid] * G).astype(np.float64)
            W = E.align(line['text'], seg)
            if prev is None:
                gap, why = HEAD, 'head'
                start = HEAD - W[0][1]
            else:
                gap, why = HOLD.get(prev['id']) or ((ROW_GAP, 'between rows') if line['row'] != prev['row'] else (GAP, None))
                start = prev_end + gap - W[0][1]
            s0 = int(round(start * SR))
            assert not pieces or s0 >= pieces[-1][0] + len(pieces[-1][1]), f"{lid}: the gap {gap} s is shorter than the takes' own edges"
            assert s0 >= 0, f'{lid}: HEAD is shorter than the take\'s lead-in'
            pieces.append((s0, seg)); t0 = s0 / SR
            for w, a, b in W:
                words.append({'w': w, 't0': round(t0 + a, 3), 't1': round(t0 + b, 3), 'line': lid, 'row': line['row']})
            rec = {'id': lid, 'row': line['row'], 'kind': line['kind'], 'text': line['text'], 'style': line['style'],
                   't0': round(t0, 3), 't1': round(t0 + len(seg) / SR, 3), 'speech_t0': round(t0 + W[0][1], 3),
                   'speech_t1': round(t0 + W[-1][2], 3), 'gap_before_s': round(t0 + W[0][1] - (prev_end if prev else 0.0), 3),
                   'take': os.path.relpath(p, SH),
                   'alternates': [os.path.relpath(take_path(lid, k), SH) for k in range(1, 10) if k != n and os.path.exists(take_path(lid, k))],
                   'why': chk['lines'][lid].get('why', 'best score in check.json'), 'gain_db': round(float(20 * np.log10(gain[lid] * G)), 2)}
            if why and prev is not None: rec['gap_why'] = why
            if tight: rec['tightened'] = tight
            if gaps: rec['sentence_gaps'] = gaps
            L.append(rec); prev = line; prev_end = t0 + W[-1][2]
            print(short, lid, n, f"{rec['speech_t0']:.3f}-{rec['speech_t1']:.3f}", f"(+{rec['gap_before_s']:.2f})",
                  ' '.join(f'{w}@{a + t0:.2f}' for w, a, b in W[:4]), '...', flush=True)
        N = int(round((prev_end + TAIL[short]) * SR))
        y = np.zeros(N, np.float64)
        for s0, seg in pieces:
            y[s0:s0 + len(seg)] = seg
        out = os.path.join(SH, short, 'audio', 'vo'); os.makedirs(out, exist_ok=True)
        sf.write(os.path.join(out, 'vo.wav'), y.astype(np.float32), SR, subtype='PCM_24')
        json.dump(words, open(os.path.join(out, 'words.json'), 'w'), indent=0, ensure_ascii=False)
        rows = []
        for row in dict.fromkeys(l['row'] for l in L):
            ws = [w for w in words if w['row'] == row]; ls = [l for l in L if l['row'] == row]
            rows.append({'row': row, 'pdf': row, 'speech_t0': ws[0]['t0'], 'speech_t1': ws[-1]['t1'], 'words': len(ws),
                         'wpm': wpm(ws), 'explanatory': all(l['kind'] == 'explain' for l in ls), 'lines': [l['id'] for l in ls]})
        ex = [r for r in rows if r['explanatory']]
        pace = {'words': len(words), 'speech_s': round(words[-1]['t1'] - words[0]['t0'], 3), 'wpm_first_to_last_word': wpm(words),
                'wpm_explanatory_rows_median': float(np.median([r['wpm'] for r in ex])) if ex else None,
                'target_wpm': [150, 155], 'how': 'words / (first word start to last word end), per script row and over the Short'}
        rec = {'file': os.path.relpath(os.path.join(out, 'vo.wav'), SH), 'sr': SR, 'duration': round(N / SR, 3),
               'target_s': vo.load_script()['shorts'][short]['target_s'], 'voice': vo.VOICE, 'model': vo.MODEL,
               'word_timing': f'CTC forced alignment ({vo.CTC_MODEL}) + energy refine (Ep01\'s)',
               'head_s': HEAD, 'tail_s': TAIL[short], 'gap_s': GAP, 'row_gap_s': ROW_GAP, 'sentence_gap_range_s': list(SENT),
               'beat_s': {k: v for k, v in BEAT.items() if k in {l['id'] for l in L}}, 'holds': {k: {'gap_s': v[0], 'why': v[1], 'max_s': MAX_HOLD.get(k)} for k, v in HOLD.items() if k in {l['id'] for l in L}},
               'level': {'how': "each line 70 % of the way to the median loud level of all the Shorts' picks; one peak gain for all "
                                 "(the loudest Short peaks at -3 dBFS); the mix sets the level",
                         'peak_dbfs': round(float(20 * np.log10(np.abs(y).max() + 1e-12)), 2)},
               'pace': pace, 'rows': rows, 'lines': L,
               'md5_f32': hashlib.md5(y.astype(np.float32).tobytes()).hexdigest()}
        r = vo.transcribe(vo.load(os.path.join(out, 'vo.wav'), 16000))
        ref_w = [w for l in lines(short) for w in norm_words(l['text'])]
        errs, ops = vo.word_errors(ref_w, norm_words(r['text']))
        rec['whisper'] = {'word_errors': errs, 'words': len(ref_w), 'ops': ops, 'text': r['text'].strip()}
        json.dump(rec, open(os.path.join(out, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
        print(short, 'vo.wav', rec['duration'], 's (target', rec['target_s'], ') |', pace, '| whisper', errs, 'of', len(ref_w), ops, flush=True)
        for rw in rows: print('  ', rw['row'], rw['speech_t0'], '-', rw['speech_t1'], rw['wpm'], 'wpm', '(explanatory)' if rw['explanatory'] else '')


if __name__ == '__main__':
    os.makedirs(vo.TAKES, exist_ok=True)
    vo.pick = pick
    {'plan': cmd_plan, 'speak': cmd_speak, 'retake': cmd_retake, 'check': cmd_check, 'assemble': cmd_assemble}[sys.argv[1]]()
