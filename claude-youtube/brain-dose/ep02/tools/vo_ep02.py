#!/usr/bin/env python3
"""Brain Dose Episode 02 ("Is Your Past Really Controlling You?"): the narration, 973 words, on Episode 01's voice.
The contract is design/NARRATION.md; the lines, their styles and the holds are audio/vo/script.json.

    python3 tools/vo_ep02.py plan                  # no request: lines, styles, words (973, compared with the recording
                                                   # copy word for word), the holds, the budget, one request body
    python3 tools/vo_ep02.py speak --dry [ids]     # no request: what `speak --go` would send, against the budget
    python3 tools/vo_ep02.py speak --go [ids]      # paid: takes 1-3 of every line (or the ids), one request at a time
    $EP tools/vo_ep02.py check [ids] [--quick]     # pace, pitch, timbre against Ep01's voice; earshot; Whisper; the years
                                                   # and names -> audio/vo/check.json with each line's pick and retake flag
                                                   # (--quick: the measures only, no earshot, no Whisper, no pick)
    python3 tools/vo_ep02.py retake --dry [ids]    # no request: the capped retake round as it would be sent
    python3 tools/vo_ep02.py retake --go [ids]     # paid: takes 4-6 of the flagged lines, at most RETAKE_LINES lines
    $EP tools/vo_ep02.py assemble [--row-gap S] [--no-whisper] [--out DIR]
                                                   # the picks -> audio/vo/vo.wav (48 kHz, 24-bit, mono), words.json,
                                                   # lines.json; Whisper on the whole track
    $EP tools/vo_ep02.py verify [--rows]           # the acceptance list, measured on the delivered files alone
                                                   # (--rows: Whisper again, one script row at a time)
    $EP tools/vo_ep02.py v4 [--no-whisper] [--out DIR]
                                                   # v4 CANDIDATE: v3's vo.wav cut, reordered and re-spaced by the V4_*
                                                   # tables, "researchers" spliced in -> audio/vo/v4/ (nothing else written)

$EP is the earshot venv python (/home/user/leonxlnx/earshot/.venv/bin/python). Run from claude-youtube/brain-dose/ep02.
`speak` and `retake` send paid TTS requests: they refuse to run without --go (given only once the author's go has been
relayed), and never past budget() requests in the ledger (audio/vo/takes/requests.jsonl).

The machinery is imported, never copied: pop-test/tools/vo.py (the request, the audio helpers, Whisper, the CTC word
alignment, the zero-crossing cuts), ep01/tools/vo_ep01.py (the word rules, cut_take, align, set_gap, fade, the voiced
rate and the timbre measure) and ep01-shorts/tools/vo_shorts.py (call_once, which sends a request once and never
resends, and body(), the request shown by `plan`). The shared module is re-pointed at ep02/audio/vo, as vo_ep01.py and
vo_shorts.py re-point it. Nothing under ep01/, ep01-shorts/ or pop-test/ is written (no bytecode either).

What is Episode 02's own:
- the ledger is written before the request: a 'sent' line goes in first, then the request goes out, then its result
  line (vo.speak_one's on success, a 'failed' line otherwise). The budget counts the 'sent' lines, so a request that
  failed, or a run that was killed mid-request, still counts and is never sent twice: a take number that is in the
  ledger is not requested again, whether or not its file exists;
- one request at a time; ANY failure stops the run (a payment, quota, cap or rate-limit answer is marked 'refused');
  nothing is retried, by this tool or by the HTTP helper;
- the budget is lines x 3 + 36 (NARRATION.md): takes 1-3 of each line, and a retake round of takes 4-6 for at most 12
  lines, enforced against the ledger;
- pace: Episode 01's reading (146 wpm in-line, 2.75 words a second of voiced time). A line is held to 125-170 wpm
  measured as it will be assembled (first word to last word of the line, its sentence breaks set as `assemble` sets
  them); the hooks and the short questions (8 words or fewer) are held to the voice only;
- voice: Episode 01's limits, from ep01/audio/vo/check.json 'episode_ref' (read, never written): pitch within 10 Hz of
  its median, timbre no further from its mean than its own picks + 1 dB (vo_ep01.measure's rules);
- the years are spelled out in the copy, and Whisper writes them as digits either way, so the check also reads how
  each take says them (wav2vec2's own spelling: "two thousand AND nine" must have its "and");
- the researchers' names: Whisper's spellings of the same sounds are not misreads (SOUNDALIKE); how a name is said is
  read with a phoneme recogniser (wav2vec2-lv-60-espeak-cv-ft, cached locally) and compared with the director's guide;
- the timing: the holds of NARRATION.md's table (script.json 'holds') are exact, speech end to next speech start;
  0.55 s between lines of a row; the between-row gap is the one free figure, scaled within 0.85-1.40 s so the last
  word ends near 8:05 and "You've been here for five minutes" starts between 5:00 and 5:15; sentence breaks inside a
  take keep the read's own pause held in 0.45-0.70 s (and move inside that range, never outside it, when a line would
  otherwise leave 125-170 wpm). Inside a take, every quiet run (10 ms frames under the line's loud level - 45 dB)
  longer than 0.30 s is cut to 0.25 s of quiet (vo.tighten: zero crossings, 5 ms fades); the word-to-word gaps can stay
  longer, since a breath or a decay is not quiet by that rule. Each sentence break keeps v2's length to the sample, and
  since v3 its cut or pad goes where it takes no frame within 40 dB of the line's sample peak and no word's tail or
  onset (set_break);
- the length: nothing is stretched. Where the best-scored picks read too fast for the widest gap to reach 8:05,
  `check` ends with a length pass: a line gives up its scored pick for a slower take of its own, only a clean one
  (no flag, no word error), cheapest in score for each second won, and only until the last word is within half a
  second of its target (length_pass; check.json 'length' and each moved line's 'for_length');
- v3 (16 December, the checkers' F1-F9; audio/README.md "v3"): the breaks placed by set_break (F2); N25 starts 45 ms
  later in its take, past a pop (HEAD_TRIM, F1); N19's year timed by measurement, its unspoken "and" kept with no
  length and spoken: false (WORD_FIX, F3); every word's audible 'on' and 'off' and each line's audible_start and
  audible_end (audible(), F4); N32c +1 dB (LINE_TRIM_DB, F5); mouth clicks inside pauses softened 12 dB (soften_clicks,
  F6). Word times are aligned on a timing twin, each line as v2 had it, so no t0 or t1 moves but N19's year;
- second pass (16 December, the verifier's X1-X9; audio/README.md "Second pass"): 'on' after a pause is moved past a quiet
  gap or a valley to the word's own sound (X3; no 'off' moves); a click nearer a word than 30 ms is softened where a
  measured dip sets it apart (2 ms ramps), and loud clicks are taken down to -40 dBFS sample peak (X1, X2, X7); N32c's
  +1 dB is taken out (X4). No t0, t1 or edit point moves: the audio changes only by the click gains and N32c's level.
"""
import json, os, re, sys, time

sys.dont_write_bytecode = True                # importing the earlier episodes' tools must not write into their folders
os.environ.setdefault('HF_HUB_OFFLINE', '1')  # the listening models are cached locally: no request for them either
os.environ.setdefault('TRANSFORMERS_OFFLINE', '1')
import numpy as np                            # noqa: E402

EP02 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))     # brain-dose/ep02
BD = os.path.normpath(os.path.join(EP02, '..'))
EP01 = os.path.join(BD, 'ep01')
POP = os.path.normpath(os.path.join(BD, '..', 'pop-test'))
for _d in (os.path.join(POP, 'tools'), os.path.join(EP01, 'tools'), os.path.join(BD, 'ep01-shorts', 'tools')):
    sys.path.insert(0, _d)
import vo                                     # noqa: E402
import vo_ep01 as E                           # noqa: E402  (Ep01's helpers and word rules)
import vo_shorts as S                         # noqa: E402  (call_once and body; it points vo at the Shorts, so re-point)

VO = os.path.join(EP02, 'audio', 'vo')
vo.ROOT = EP02
vo.SCRIPT = os.path.join(VO, 'script.json')
vo.VO = VO
vo.TAKES = os.path.join(VO, 'takes')
vo.PICKS, vo.PICK_WHY = {}, {}
SR = vo.SR
LEDGER = os.path.join(vo.TAKES, 'requests.jsonl')
CHECK = os.path.join(VO, 'check.json')
COPY = os.path.join(EP02, 'script', 'Brain_Dose_Ep02_Draft_02.txt')
assert vo.VOICE == 'voice_6hu17124neiz' and vo.MODEL == 'gemini-3.8-flash-tts', (vo.VOICE, vo.MODEL)
WORDS = 973

# ---------------------------------------------------------------- the word check's rules
E.YEARS.update({'2000': 'two thousand', '2009': 'two thousand and nine', '2014': 'twenty fourteen'})   # as Whisper writes them
vo.SOUNDALIKE.update({         # Whisper's spellings of the same sounds, not misreads (the script's word -> what may be heard)
    'nora': {'norah'}, "nora's": {"norah's"}, 'ellie': {'elly', 'elli'}, "ellie's": {"elly's"},
    'ann': {'anne'}, 'hackmann': {'hackman', 'hakman'}, 'clark': {'clarke'}, 'freda': {'frieda', 'freida', 'freeda'},
    'mcmanus': {'macmanus', 'mcmanis'}, 'lovibond': {'lovabond', 'luvibond', 'lovebond', 'loveybond', 'lovibon', 'loveband', 'lovaband', 'lovabonde', 'loviebond'},
    'mitchell': {'mitchel'}, 'erin': {'aaron', 'eryn', 'erinn'}, 'minard': {'minnard', 'mynard'}, 'alison': {'allison', 'alyson', 'allyson'},
    'brady': {'bradey'}, 'menzies': {'menzes', 'mensies', 'menzeis'}, 'stefan': {'stephan', 'steffan', 'steffen', 'stefon'},
    'hofmann': {'hoffman', 'hoffmann', 'hofman'}, 'aleena': {'alina', 'aleina', 'alena', 'elina', 'alyna'}, 'hay': {'hey', 'haye'},
    'brooks': {'brookes'}, 'sigmund': {'siegmund'}, 'behaviour': {'behavior'}, 'coloured': {'colored'}})
_norm_e = E.norm_words


def norm_words(s):
    """Ep01's word normalising (plain letters, numbers said, hyphens split), after joining what Whisper may write in two"""
    s = s.replace('’', "'").replace('‘', "'")
    s = re.sub(r"\b[Ll][ou]v\w{0,3}[ -][Bb]ond\b", 'Lovibond', s)       # "Lovi Bond": the same sounds
    s = re.sub(r"\b[Mm]a?c[ -][Mm]anus\b", 'McManus', s)
    s = re.sub(r"\b([Bb])efore hand\b", r'\1eforehand', s)
    s = re.sub(r"\b[Ww]ood[- ]?[Bb]rooke?s\b", 'Wood Brooks', s)         # "Woodbrooks": the same sounds
    return _norm_e(s)


vo.norm_words = norm_words

# ---------------------------------------------------------------- requests
N_TAKES = 3                    # takes 1-3 of every line
RETAKES = (4, 5, 6)            # the retake round
RETAKES_2 = (7, 8, 9)          # a second set for a line that already has takes 4-6 (the director, 16 December: N19, N31)
RETAKE_LINES = 12              # at most this many sets of three (NARRATION.md): 36 requests
CUE, SLOW, LOW = E.PACE_CUE, E.SLOW, E.LOW     # 'at a relaxed, measured pace', 'at a slow, deliberate pace', 'low and even'
REFUSAL = re.compile(r'HTTP 40[23]\b|\b429\b|quota|rate.?limit|resource.?exhausted|\bcap\b|credits?\b.*deplet|'
                     r'payment.?required|billing|prepay', re.I)       # the Shorts' list (14 December: HTTP 402, credits depleted)
# the retake round: a line's own style, or one style a take, and why (id -> (style(s), why)); else retake_style().
# What round 1 measured: the slow cue takes a line about 14 % slower than the measured one; 'calm, observational'
# reads slower than 'calm, dry'; a line with no pace cue at all read fastest (N04 180-192 wpm, N07a 216-240).
_OBS, _YEAR = 'calm, observational', 'the year is said in full, "two thousand and nine", with the word "and"'
_PLAINQ = 'calm, dry, a plain question, every word given its time, ' + E.LOW + ', ' + E.SLOW
_OBSQ = 'calm, observational, a quiet question, ' + E.LOW + ', ' + E.SLOW
RESTYLE = {
    'N04': ('dry, a small smile, ' + E.SLOW, 'every take fast (179-192 wpm) with no pace cue: the slow cue'),
    'N07a': ([_OBS + ', ' + E.SLOW, 'calm, dry, unhurried, every word given its time, ' + E.SLOW, _OBS + ', then dry, ' + E.SLOW],
             "every take fast (216-240 wpm) as 'calm, dry' with no cue: the slow cue, and the slower register"),
    'N07b': ([_OBSQ, _PLAINQ, _OBSQ], 'a 12-word question at 182-209 wpm even with the slow cue: a slower register as well'),
    'N10a': ([_OBS + ', ' + E.SLOW, 'calm, dry, plain, ' + E.SLOW, _OBS + ', ' + E.SLOW],
             'every take fast (191-209 wpm) with the measured cue: the slow cue'),
    'N13': (['calm, plain, perfectly sincere, ' + E.LOW + ', ' + E.SLOW] * 2 + ['calm, quiet, perfectly sincere, ' + E.LOW + ', ' + E.SLOW],
            "every take fast (191-198 wpm) and high (104.5-105.1 Hz) as 'warm, inviting': plain and sincere, low, the slow cue"),
    'N19': (['clear, matter-of-fact, ' + E.PACE_CUE + '; the surname Lovibond is pronounced LUV-ih-bond and Menzies is pronounced MEN-zeez; ' + _YEAR] * 2
            + ['clear, matter-of-fact, ' + E.PACE_CUE + '; ' + _YEAR],
            "t2 and t3 say 'two thousand nine' (no 'and'); t1 says it but clips Lovibond to two syllables"),
    'N21': (['clear, matter-of-fact, ' + E.SLOW] * 2 + ['calm, matter-of-fact, ' + E.LOW + ', ' + E.SLOW],
            'every take fast (180-192 wpm) with the measured cue: the slow cue'),
    'N28c': (['gentle, a quiet question to the listener, ' + E.LOW + ', ' + E.SLOW, 'calm, dry, a plain question, ' + E.LOW,
              'calm, dry, a plain question, ' + E.LOW + ', ' + E.SLOW], 'every take high (102.7-113.6 Hz; the limit is 102.1)'),
    'N31': (['gentle, a quiet question to the listener, ' + E.LOW + ', ' + E.SLOW, _PLAINQ, _OBSQ],
            'a 14-word question at 194 and 210 wpm; the one take in the band (163) is high (106.9 Hz)'),
    'N34': ('calm, quiet, ' + E.LOW + ', ' + E.SLOW, 'fast with the measured cue (172-184 wpm); the slow take is in the band but high (108.8 Hz)'),
}


# The second set (takes 7-9), asked for by the director for the two lines no take had right. What takes 1-6 showed:
# a hint in the style does not decide how a name or the year is said (the "and" was said in 2 of 6 with and without
# the hint; Minard came out five ways), so these takes are steered in the text itself: a name is spelt as it should
# sound and the year is written so that its "and" stands as a word of its own. The words are the script's (same_words).
_N19 = ('Peter {lov}, Christopher Mitchell, Erin Minnerd, Alison Brady and Ross Menzies tested that question in {year}. '
        'First, people learned which coloured squares predicted a shock.')
_N31 = 'And what do you never get to find out, if you keep closing it?'      # a comma: a breath before the condition
SAY = {('N19', 7): _N19.format(lov='Luvvibond', year='2000 and nine'),
       ('N19', 8): _N19.format(lov='Luvvibond', year='two thousand and-nine'),
       ('N19', 9): _N19.format(lov='Lovibond', year='2000 and nine'),
       ('N31', 7): _N31, ('N31', 8): _N31, ('N31', 9): _N31}
RESPELT = {'luvvibond': 'lovibond', 'minnerd': 'minard'}     # a name as sent -> the script's
_N19_S = 'clear, matter-of-fact, ' + E.LOW + ', ' + E.PACE_CUE + '; the surname {lov}, Minnerd is said MIN-erd with the stress on MIN, ' \
         'and Menzies is said MEN-zeez; ' + _YEAR
RESTYLE_2 = {
    'N19': ([_N19_S.format(lov='Luvvibond is said LUV-ih-bond')] * 2 + [_N19_S.format(lov='Lovibond is pronounced LUV-ih-bond')],
            "takes 1-6: none says the 'and' of the year and all three names; t2 has the names, t1 the 'and'"),
    'N31': (['clear, matter-of-fact, slow and plain, ' + E.LOW + ', ' + E.SLOW, 'calm, quiet, slow and plain, ' + E.LOW + ', ' + E.SLOW,
             'clear, matter-of-fact, slow and plain, ' + E.LOW + ', ' + E.SLOW],
            "takes 1-6: fast (180-210 wpm) or high; asked as a 'gentle, quiet question' it is rushed, so the plain register of the study lines"),
}


def same_words(sent_text, script_text):
    """a take's text as sent says the script's words: the same after the word rules, a respelt name read as its own"""
    return [RESPELT.get(w, w) for w in norm_words(sent_text)] == norm_words(script_text)


def budget():
    """every request the spec allows: 3 takes a line, plus the capped retake round (lines x 3 + 36)"""
    return len(lines()) * N_TAKES + RETAKE_LINES * len(RETAKES)


def lines():
    return vo.load_script()['lines']


def take_path(lid, n):
    return os.path.join(vo.TAKES, f'{lid}_t{n}.wav')


def take_no(f):
    return int(re.search(r'_t(\d+)\.wav$', f).group(1))


def style_for(line, n):
    """the style take n of a line is requested with (script.json: 'style', or 'styles' for a take of its own)"""
    return line.get('styles', {}).get(str(n), line['style'])


def ledger():
    return [json.loads(x) for x in open(LEDGER) if x.strip()] if os.path.exists(LEDGER) else []


def sent(L=None):
    """the requests that went out: one 'sent' line each, written before the request"""
    return [r for r in (ledger() if L is None else L) if r.get('phase') == 'sent']


def log(entry):
    os.makedirs(vo.TAKES, exist_ok=True)
    with open(LEDGER, 'a') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n'); f.flush(); os.fsync(f.fileno())


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%S')


def take_styles():
    """the style each take was requested with, from the ledger"""
    return {(r['id'], r['take']): r['style'] for r in ledger() if 'style' in r}


def ids():
    a = sys.argv[2:]; skip = set()
    for flag in ('--out', '--row-gap'):
        if flag in a: skip.add(a[a.index(flag) + 1])
    known = {l['id'] for l in lines()}
    got = [x for x in a if not x.startswith('--') and x not in skip]
    bad = [x for x in got if x not in known]
    if bad:
        raise SystemExit(f'not a line id: {bad}')
    return set(got)


def run_jobs(jobs):
    """send each (line, take, style) once, one at a time, the ledger first; stop at the first failure of any kind"""
    L = ledger(); done = {(r['id'], r['take']) for r in sent(L)}
    todo = [(l, n, s) for l, n, s in jobs if (l['id'], n) not in done and not os.path.exists(take_path(l['id'], n))]
    lost = [(l['id'], n) for l, n, s in jobs if (l['id'], n) in done and not os.path.exists(take_path(l['id'], n))]
    spent = len(sent(L))
    retaken = {(i, (n - 1) // 3) for i, n in done if n > N_TAKES} | {(l['id'], (n - 1) // 3) for l, n, s in todo if n > N_TAKES}
    over = spent + len(todo) > budget()
    order = {l['id']: k for k, l in enumerate(lines())}
    which = ', '.join(sorted({l['id'] for l, _, _ in todo}, key=order.get)) or 'none'
    dur = sum(len(l['text'].split()) for l, _, _ in todo) / 146 * 60
    print(f"{len(todo)} requests to send ({which}); {spent} in the ledger; budget {budget()} "
          f"({len(lines())} lines x {N_TAKES} + {RETAKE_LINES} x {len(RETAKES)}); retake sets {len(retaken)} of {RETAKE_LINES}; "
          f"about {dur:.0f} s of audio, about ${dur / 10 * 0.00225:.3f}", flush=True)
    if lost:
        print('sent before, no file, never sent again:', lost)
    for l, n, s in todo:
        if s != l['style']:
            print(f"  {l['id']} take {n}: [{s}]")
        if (l['id'], n) in SAY:
            if not same_words(SAY[(l['id'], n)], l['text']):
                raise SystemExit(f"REFUSED: {l['id']} take {n}: the text to send does not say the script's words")
            print(f"  {l['id']} take {n} is sent as: {SAY[(l['id'], n)]}")
    if len(retaken) > RETAKE_LINES:
        raise SystemExit(f'REFUSED: {len(retaken)} sets of retakes; the round is capped at {RETAKE_LINES}')
    if over:
        raise SystemExit(f'REFUSED: {spent} requests in the ledger + {len(todo)} would pass the budget of {budget()}')
    if '--dry' in sys.argv:
        print('dry run, nothing sent: within the budget', flush=True)
        return
    if '--go' not in sys.argv:
        raise SystemExit("paid TTS: run with --go, and only once the author's go has been relayed (or --dry)")
    vo.call = S.call_once                     # each request sent once, never resent (vo.call backs off and resends)
    for k, (l, n, s) in enumerate(todo, 1):
        txt = SAY.get((l['id'], n), l['text'])                         # the text as sent (the ledger's 'text')
        base = {'id': l['id'], 'take': n, 'model': vo.MODEL, 'voice': vo.VOICE, 'text': txt, 'style': s}
        log(dict(base, phase='sent', at=now()))                       # the ledger first
        try:
            out, mime = vo.speak_one(dict(l, style=s, text=txt), n)             # vo.py's request (vo_shorts.body()); logs its result
        except BaseException as e:
            msg = f'{type(e).__name__}: {e}'[:600]; refused = bool(REFUSAL.search(msg))
            log(dict(base, failed=msg, refused=refused, at=now()))
            print(f"{k}/{len(todo)} {l['id']} t{n} FAILED {msg}", flush=True)
            raise SystemExit(('REFUSED (payment, quota, cap or rate limit)' if refused else 'a request failed') +
                             f": stopped after {k} of {len(todo)}; nothing retried; {len(todo) - k} not sent")
        print(f"{k}/{len(todo)} {l['id']} t{n} {mime} {os.path.getsize(out) / 48000:.1f} s", flush=True)
    print('sent', len(todo), '; in the ledger now', len(sent()), 'of', budget(), flush=True)


def cmd_speak():
    only = ids()
    run_jobs([(l, n, style_for(l, n)) for l in lines() if not only or l['id'] in only for n in range(1, N_TAKES + 1)])


def retake_style(line, flags):
    """the retake round's style, from the pick's flags: fast -> the measured cue (or, if it has it, the slow one);
    slow -> without the cue; high -> 'low and even'; low -> without it; a misread or a timbre flag -> the same style"""
    s = line['style']

    def drop(s, c):                               # a cue is a phrase with a comma of its own: take it out whole
        return s.replace(', ' + c, '').replace(c + ', ', '').replace(c, '').strip(' ,')
    if any(f.startswith('pace fast') for f in flags):
        s = s.replace(CUE, SLOW) if CUE in s else s if SLOW in s else s + ', ' + CUE
    if any(f.startswith('pace slow') for f in flags):
        s = s.replace(SLOW, CUE) if SLOW in s else drop(s, CUE)
    if any(f.startswith('pitch high') for f in flags) and LOW not in s:
        s += ', ' + LOW
    if any(f.startswith('pitch low') for f in flags) and LOW in s:
        s = drop(s, LOW)
    return s


def cmd_retake():
    rep = json.load(open(CHECK)); only = ids(); by_id = {l['id']: l for l in lines()}
    had = {(r['id'], (r['take'] - 1) // 3) for r in sent() if r['take'] > N_TAKES}       # the sets of three already sent

    def next_set(lid):
        """takes 4-6, then 7-9; a set that is already in the ledger is the one to finish"""
        return RETAKES if (lid, (RETAKES[0] - 1) // 3) not in had else RETAKES_2
    want = [(lid, L) for lid, L in rep['lines'].items() if lid in by_id and (lid in only if only else L.get('retake'))]
    want.sort(key=lambda x: x[1]['takes'][[take_no(t['file']) for t in x[1]['takes']].index(x[1]['pick'])].get('pick_score', 0))
    room = RETAKE_LINES - len(had - {(lid, (next_set(lid)[0] - 1) // 3) for lid, _ in want})
    if len(want) > room:
        print('capped at', RETAKE_LINES, 'sets; not retaken:', [lid for lid, _ in want[room:]])
        want = want[:room]
    jobs = []
    for lid, L in sorted(want, key=lambda x: list(by_id).index(x[0])):
        pk = next(t for t in L['takes'] if take_no(t['file']) == L['pick'])
        flags = pk.get('flags', []) + [f'misread {o}' for o in pk.get('ops', [])]
        nos = next_set(lid); table = RESTYLE if nos == RETAKES else RESTYLE_2
        s, why = table[lid] if lid in table else (retake_style(by_id[lid], flags), 'by the flags')
        ss = list(s) if isinstance(s, (list, tuple)) else [s] * len(nos)      # one style, or one a take
        assert len(ss) == len(nos), lid
        print(f"{lid} pick t{L['pick']} {flags} (takes {nos[0]}-{nos[-1]}: {why})")
        jobs += [(by_id[lid], n, st) for n, st in zip(nos, ss)]
    run_jobs(jobs)


# ---------------------------------------------------------------- plan
def recording_copy():
    """pages 10-11 of the draft, the clean recording copy, as one string (straight quotes, single spaces)"""
    out, on = [], False
    for ln in open(COPY, encoding='utf-8').read().replace('\f', '\n').split('\n'):
        s = ln.strip()
        if 'RECORDING COPY' in s:
            on = 'title'; continue                 # the page header; the next line is the title with the page's window
        if on == 'title':
            if s: on = True
            continue
        if on is True:
            if s.startswith('THE RELIEF MACHINE'):
                on = False
            elif s:
                out.append(s)
    s = ' '.join(out)
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def mmss(t):
    return f'{int(t // 60)}:{t % 60:06.3f}'


def clock(s):
    m, x = s.split(':'); return int(m) * 60 + int(x)


# what Whisper may write for the names and years: each must read as no error; the misreads must not
HEARD_AS = {
    'N09a': ['In 2000, Anne Hackman, David Clark, and Frieda McManus interviewed 22 people with social phobia.',
             'In two thousand, Ann Hackmann, David Clarke and Freda Mac Manus interviewed twenty-two people with social phobia.'],
    'N12a': ['Alfred Adler was interested in the goals our behavior serves. That way of thinking is called teleology.'],
    'N19': ['Peter Lovibond, Christopher Mitchell, Aaron Minard, Allison Brady, and Ross Menzies tested that question in 2009. '
            'First, people learned which colored squares predicted a shock.',
            'Peter Lovi Bond, Christopher Mitchell, Erin Minard, Alison Brady and Ross Menzies tested that question in two '
            'thousand and nine. First, people learned which coloured squares predicted a shock.'],
    'N26': ["As Stephan Hoffman and Alina Hay point out, avoidance can protect you. Norah's machine has one small design flaw. "
            "It works in every room."],
    'N28a': ['For a study published in 2014, Allison Wood Brooks asked people to sing in front of a stranger.'],
}
MISHEARD_AS = {
    'N09a': ['In 2000, Ann Hackman, David Clark and Freda McManus interviewed 20 people with social phobia.',
             'In 2001, Ann Hackman, David Clark and Freda McManus interviewed 22 people with social phobia.'],
    'N12a': ['Alfred Adler was interested in the goals our behavior serves. That way of thinking is called theology.'],
    'N19': ['Peter Lovibond, Christopher Mitchell, Erin Minard, Alison Brady and Ross Menzies tested that question in 2019. '
            'First, people learned which colored squares predicted a shock.',
            'Peter Lovibond, Christopher Mitchell, Erin Maynard, Alison Brady and Ross Menzies tested that question in 2009. '
            'First, people learned which colored squares predicted a shock.'],
    'N28a': ['For a study published in 2040, Alison Wood Brooks asked people to sing in front of a stranger.'],
}


def selftest():
    """no audio, no request: the word check against spellings Whisper may give, and the request body against vo_shorts'"""
    by_id = {l['id']: l for l in lines()}; ok = True
    for good, heard in ((True, HEARD_AS), (False, MISHEARD_AS)):
        for lid, alts in heard.items():
            ref = norm_words(by_id[lid]['text'])
            for h in alts:
                e, ops = vo.word_errors(ref, norm_words(h)); ok &= (e == 0) == good
                print(f"  word check {lid}: {'right read' if good else 'misread  '} -> {e} error(s) {ops}")
    print('word check self-test:', 'passes' if ok else 'FAILS')

    class Caught(Exception):
        pass
    seen = {}

    def catch(b):                                 # vo.speak_one's request, caught before it is sent
        seen['body'] = b; raise Caught()
    l = dict(by_id['N01a']); keep = vo.call; vo.call = catch
    try:
        vo.speak_one(l, 0)                        # take 0 never exists; nothing is sent, saved or logged
    except Caught:
        pass
    finally:
        vo.call = keep
    same = seen.get('body') == S.body(l)
    print("request body: vo.speak_one's is", 'identical to' if same else 'DIFFERENT FROM', 'vo_shorts.body()')
    print(' ', json.dumps(S.body(l), ensure_ascii=False))
    return ok and same


def cmd_plan():
    script = vo.load_script(); L = script['lines']; rows = {r['row']: r for r in script['rows']}
    for l in L:
        print(f"{l['id']:5} r{l['row']:02d} {rows[l['row']]['t0']} {l['kind']:8} {len(l['text'].split()):3}w  [{l['style']}]  {l['text']}")
        for n, s in sorted(l.get('styles', {}).items()):
            print(f"{'':10}take {n}: [{s}]")
    n = sum(len(l['text'].split()) for l in L); copy = recording_copy(); mine = ' '.join(l['text'] for l in L)
    print(f"\nwords: {n} (the spec: {WORDS}); the recording copy (pages 10-11): {len(copy.split())} words; "
          f"script.json against it, word for word: {'IDENTICAL' if copy == mine else 'DIFFERENT'}")
    if copy != mine:
        a, b = copy.split(), mine.split()
        k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        print('  first difference at word', k, a[max(0, k - 3):k + 4], b[max(0, k - 3):k + 4])
    print(f"lines: {len(L)} in {len({l['row'] for l in L})} rows; kinds {dict((k, sum(1 for l in L if l['kind'] == k)) for k in dict.fromkeys(l['kind'] for l in L))}")
    print(f"word-check tokens (hyphens split): {sum(len(norm_words(l['text'])) for l in L)}")
    by_id = {l['id']: l for l in L}; okh = True
    print(f"holds: head {script['head_s']:.2f} s", end='')
    for h in script['holds']:
        end = by_id[h['after']]['text'].endswith(h['words'].lstrip('.')); okh &= end
        print(f"; {h['after']} {h['s']:.2f}" + ('' if end else ' (WORDS DO NOT MATCH)'), end='')
    print(f"; tail {script['tail_s']:.2f} s | {len(script['holds'])} holds, {sum(h['s'] for h in script['holds']):.2f} s"
          f" + head and tail; the hold words end their lines: {okh}")
    sp = sent()
    print(f"first round: {len(L) * N_TAKES} requests; retake round at most {RETAKE_LINES * len(RETAKES)}; budget {budget()}; "
          f"in the ledger now: {len(sp)} sent, {sum(1 for r in ledger() if 'failed' in r)} failed")
    ok = selftest()
    if n != WORDS or copy != mine or not okh or not ok or len({l['id'] for l in L}) != len(L):
        raise SystemExit('PLAN FAILS: see above')
    print('plan: passes')


# ---------------------------------------------------------------- pace, voice, timing
WPM = (125.0, 170.0)           # a line's in-line pace, as assembled (NARRATION.md's acceptance); Ep01's picks: 146
WPM_KEEP = (127.0, 168.0)      # sentence breaks move inside SENT to keep a line this far inside it
SHORT_Q = 8                    # the hooks and the short questions are held to the voice, not to the pace band;
#                                a question is short at this many words or fewer, a longer one is held to the band too


def pace_free(kind, text):
    """a hook, or a short question: outside the pace band by the acceptance list's own exception"""
    return kind == 'hook' or (kind == 'question' and len(text.split()) <= SHORT_Q)

HEAD_TOL = 0.010               # the holds: exact to 10 ms
GAP = 0.55                     # between two lines of one row (Ep01's figure)
ROW_GAP = 1.10                 # between two rows, nominal (Ep01's between sections) ...
ROW_GAP_RANGE = (0.85, 1.40)   # ... and the range it may be scaled in to land the last word
SENT = (0.45, 0.70)            # a sentence break inside a take: the read's own pause, held inside this range
CAP = E.CAP                    # a silence inside a sentence longer than 0.30 s is cut to 0.25 s (Ep01's)
LAST_WORD = 485.0              # 8:05, so that the film is 8:23 with the 16-second final take and wordmark
FIVE = ('N23b', 300.0, 315.0)  # "You've been here for five minutes" must start between 5:00 and 5:15
LENGTH_TOL = 0.5               # the length pass stops when the last word, at the widest between-row gap, is this near its target (s)
# The pass ran once, for the first delivery, and moved these seven lines. They are fixed here since: when N19 and N31
# got their takes 7-9 no other line's pick was to change (the director). None: let the pass search again.
LENGTH_FIXED = {'N01a': 3, 'N04': 4, 'N05': 3, 'N06': 3, 'N11': 2, 'N33': 3, 'N35': 3}
LENGTH_LOSS = 2.5              # ... and never gives a line a take that scores worse than its best by more than this (a flag is 3)
PICKS = {'N36': 2}             # a pick fixed by hand (id -> take): the length pass leaves it
PICK_WHY = {                   # the hand-fixed pick, and the two lines that had a second set of retakes
    'N36': "the scored pick, kept by hand: the slower t3 the length pass would take is heard by Whisper as 'who left' once it is in "
           "the track (as 'who laughed' on its own). t2 is heard as 'laughed' on its own, by row and in the track as assembled, but not "
           "robustly: in a trial assembly whose between-row gaps differed by half a millisecond Whisper wrote 'who left' for t2 as well "
           "(and a 'thank you' in the silence of the tail). The phoneme recogniser hears l-ae-f-t in both",
    'N19': "kept at t2 after nine takes: none has both the 'and' of the year and all three names (the director's rule: then t2, the "
           "names first). t2 says every name as the guide has it (LUV-uh-bond, MIN-erd, MEN-zeez) but the year as 'two thousand nine'. "
           "Of takes 7-9, sent with the names spelt as they sound and the 'and' set apart: t7 says the 'and' (reduced: thousand-'n'-nine), "
           "LUV-ee-bond and MEN-zeez, but ends Minard on an unvoiced stop (Whisper writes 'Minnert'); t8 says a clear 'and' and MIN-erd "
           "but Lovibond in two syllables ('Lovebond'), and is 124.7 wpm; t9 drops the 'and' and says 'LEV-uh-bond'",
    'N31': "t8, of the second set of retakes: the one take of nine inside the band (166.3 wpm) and inside Ep01's pitch limits (99.7 Hz). "
           "t7 is 171.8 wpm and 106.3 Hz, t9 191.8 wpm and 105.1 Hz; of takes 1-6 only t3 was in the band, at 106.9 Hz",
}

# how the years must be heard in wav2vec2's own spelling of a take (lenient to a dropped letter)
YEAR_SAID = {'N09a': ('two thousand', r'TWO +THOU?SAN'), 'N19': ('two thousand and nine', r'THOU?SAN\w*? ?(AND|AN|EN|UN|IN|N|ANT|END|A)\w* +NI'),
             'N28a': ('twenty fourteen', r'TWENT\w* +FOU?RTEE')}
# the names whose sounds are read by the phoneme recogniser; a pattern where the director's guide fixes a sound
NAMES = {'N08': {'Sigmund': None, 'Freud': None},
         'N09a': {'Ann': None, 'Hackmann': r'h æ k m', 'Freda': r'f ɹ iː d', 'McManus': r'm æ n'},
         'N12a': {'Adler': r'æ d l', 'teleology': r't (ɛ|iː|ɪ|i) l (i|iː|ɪ) ?(ɑː|ɔː|ɔ|ɒ|ɑ)'},
         'N19': {'Lovibond': r'l (ʌ|ə|ɐ) v', 'Minard': None, 'Menzies': r'm ɛ n z (iː|i|ɪ) z'},
         'N26': {'Stefan': None, 'Hofmann': r'h (ɑː|ɔː|ɔ|ɒ|ɑ) f', 'Aleena': r'(ə|ɐ|æ|ʌ) l iː n', 'Hay': r'h eɪ'},
         'N28a': {'Alison': r'æ l', 'Wood': None, 'Brooks': None}}
PHONE_MODEL = 'facebook/wav2vec2-lv-60-espeak-cv-ft'


def ep01_voice():
    """Episode 01's voice: the reference its own episode lines were held to (ep01/audio/vo/check.json, read only)"""
    R = dict(json.load(open(os.path.join(EP01, 'audio', 'vo', 'check.json')))['episode_ref'])
    R['source'] = "ep01/audio/vo/check.json 'episode_ref'"
    R['limits'] = {'pitch_hz': [round(R['f0_median'] - 10, 1), round(R['f0_median'] + 10, 1)],
                   'timbre_dist_db': round(R['timbre_dist_max'] + 1.0, 2), 'wpm_in_line': list(WPM),
                   'how': "vo_ep01.measure's rules: pitch within 10 Hz of the median, timbre within the picks' own spread + 1 dB"}
    return R


def breaks(W):
    """word indices that start a sentence inside a take (a closing quotation mark after the stop is still a stop)"""
    return [k for k in range(1, len(W)) if W[k - 1][0].rstrip('"\'’”)').endswith(('.', '?', '!'))]


# ---------------------------------------------------------------- v3: where a sentence break is cut (16 December)
# v2 cut or padded each sentence break (E.set_gap) at the quietest 10 ms between the aligner's word end and the next
# word's start. For a word ending in a stop that is the closure, and the aligner ends the word inside the closure, so
# 4 of the 20 cuts took speech (the /k/ releases of "public." N01a and "shock?" N21, two creak pulses after "row." N07a,
# the first 8-10 ms of "And" N06); tools/vo_ep02_proof.py on the v2 track finds no other take audio missing. v3 keeps every
# break's length to the sample (the v2 rule's own count, so no word moves) and only chooses WHERE the samples go:
BREAK_SOUND_DB = 45.0   # a 10 ms frame above (the line's loud level, its 95th percentile) - 45 dB is sound: tail, breath, onset
BREAK_KEEP_DB = 40.0    # a 10 ms frame whose sample peak reaches (the line's sample peak) - 40 dB is never cut, anywhere
TAIL_AFTER = 0.020      # a cut starts at least this long after the word's tail (release, decay, creak) ...
ONSET_BEFORE = 0.060    # ... ends at least this long before the next word's onset ...
KEEP_MARGIN = 0.020     # ... and stays this far from any frame that reaches BREAK_KEEP_DB (so its fades never touch one)
CLOSURE = 0.200         # the tail is looked for this far past the aligner's word end (a stop's closure, then its release)
TAIL_MAX = 0.200        # ... and is at most this long: sound past it (a breath) is kept by BREAK_KEEP_DB, not as the tail
BRIDGE = 0.030          # quiet shorter than this inside a tail or an onset does not end it (creak pulses, the gap before a burst)
LONG_FADE = 0.020       # a cut's fade is 20 ms where the 20 ms beside it is sound (above loud - BREAK_SOUND_DB; the
#                         proposal's -45 dBFS is a subset of that), else 5 ms; the margins are never shorter than a fade


def _runs(mask):
    """(start, end) of each run of True"""
    d = np.diff(np.concatenate([[0], mask.astype(np.int8), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def v2_count(seg, a, b, want):
    """the samples v2's rule (E.set_gap) removed (< 0) or inserted (> 0) at this break: kept, so every gap keeps its
    v2 length to the sample. The count only: where they go is break_room's choice"""
    d = want - (b - a) / SR
    e = vo.env_db(seg[a:b], SR)
    if len(e) < 3:
        return 0
    if d >= 0:
        return int(round(d * SR))
    k = int(np.argmin(np.convolve(e, np.ones(3) / 3, 'same')))
    c = vo.zc(seg, a + k * int(0.010 * SR) + int(0.005 * SR), SR); nf = int(E.FADE * SR); n = int(round(-d * SR))
    c0 = vo.zc(seg, max(a + nf, c - n // 2), SR); c1 = vo.zc(seg, min(b - nf, c0 + n), SR)
    return -(c1 - c0)


def break_room(seg, a, b, margin=1.0):
    """the samples of the break a..b that may be cut: not the word's tail (the first sound within CLOSURE of the word
    end, with what follows it across quiet shorter than BRIDGE) + TAIL_AFTER, not the onset (the sound reaching b,
    across quiet shorter than BRIDGE) - ONSET_BEFORE, not within KEEP_MARGIN of a frame that reaches BREAK_KEEP_DB.
    Returns the free runs (sample ranges), the sound mask and the tail end and onset start (samples)."""
    F = int(0.010 * SR); e = vo.env_db(seg, SR); snd = e > np.percentile(e, 95) - BREAK_SOUND_DB
    pk = float(np.max(np.abs(seg))); fa, fb = -(-a // F), b // F; br = int(BRIDGE / 0.010)
    tail = a
    first = next((f for f in range(fa, min(fa + int(CLOSURE / 0.010), fb)) if snd[f]), None)
    if first is not None:
        last = f = first; tmax = first + int(round(TAIL_MAX / 0.010))
        while f < min(fb, tmax) and f - last <= br:
            if snd[f]: last = f
            f += 1
        tail = (last + 1) * F
    on = b
    near = [f for f in range(max(fa, fb - br), fb) if snd[f]]
    if near:
        first = f = near[-1]
        while f >= fa and first - f <= br:
            if snd[f]: first = f
            f -= 1
        on = first * F
    free = np.zeros(b - a, bool)
    lo, hi = tail + int(TAIL_AFTER * margin * SR), on - int(ONSET_BEFORE * margin * SR)
    if hi > lo:
        free[lo - a:hi - a] = True
    km = int(KEEP_MARGIN * margin * SR)
    for f in range(max(0, fa - 3), min(len(e), fb + 3)):
        if np.max(np.abs(seg[f * F:(f + 1) * F])) >= pk * 10 ** (-BREAK_KEEP_DB / 20):
            free[max(0, f * F - km - a):max(0, (f + 1) * F + km - a)] = False
    return [(a + int(s), a + int(t)) for s, t in _runs(free)], snd, tail, on, np.percentile(e, 95) - BREAK_SOUND_DB


def set_break(seg, a, b, want):
    """v3's E.set_gap: the same number of samples as v2 removed or inserted (v2_count), placed in break_room: a cut in
    the window (or, when no free run holds it, the fewest windows, shared by length) that removes the least energy; a
    pad of digital silence at the middle of the longest quiet stretch. Fades: 5 ms, or LONG_FADE where the audio beside
    a cut is sound (a breath). Returns the segment, the change (s) and what was done."""
    n = v2_count(seg, a, b, want)
    if n == 0:
        return seg, 0.0, {'kind': 'none'}
    for margin in (1.0, 0.5):                                 # half margins only if the full ones leave no room (never, measured)
        free, snd, tail, on, thr = break_room(seg, a, b, margin)
        if n > 0 or sum(t - s for s, t in free) >= -n:
            break
    else:
        raise SystemExit(f'set_break: {-n / SR:.3f} s to cut at {a / SR:.3f}-{b / SR:.3f} s and only {sum(t - s for s, t in free) / SR:.3f} s is free')
    info = {'kind': 'cut' if n < 0 else 'pad', 'samples': abs(n), 'tail_end_s': round(tail / SR, 4), 'onset_s': round(on / SR, 4),
            'margins': margin}
    if n > 0:                                                 # a pad: the longest quiet stretch inside the free runs
        F = int(0.010 * SR); best = None
        for s, t in free:
            q = ~snd[-(-s // F):t // F]
            for u, v in _runs(q):
                if best is None or v - u > best[1] - best[0]:
                    best = ((-(-s // F) + u) * F, (-(-s // F) + v) * F)
        if best is None:
            best = max(free, key=lambda r: r[1] - r[0]) if free else (a, b)
        c = vo.zc(seg, (best[0] + best[1]) // 2, SR); nf = int(E.FADE * SR)
        left, right = seg[:c].copy(), seg[c:].copy()
        left[-nf:] *= np.linspace(1, 0, nf); right[:nf] *= np.linspace(0, 1, nf)
        info['at_s'] = round(c / SR, 4)
        return np.concatenate([left, np.zeros(n, seg.dtype), right]), n / SR, info
    m = -n; c2 = np.concatenate([[0.0], np.cumsum(seg.astype(np.float64) ** 2)])
    fit = [r for r in free if r[1] - r[0] >= m]
    if fit:
        parts = [(r, m) for r in fit]
        cand = []
        for (s, t), k in parts:
            st = np.arange(s, t - k + 1); en = c2[st + k] - c2[st]; j = int(np.argmin(en)); cand.append((en[j], int(st[j]), k))
        _, s0, k = min(cand); pieces = [(s0, s0 + k)]
    else:
        rs = sorted(free, key=lambda r: r[0] - r[1]); use, tot = [], 0
        for r in rs:
            use.append(r); tot += r[1] - r[0]
            if tot >= m: break
        share = [int(m * (r[1] - r[0]) / tot) for r in use]; share[0] += m - sum(share)
        pieces = []
        for (s, t), k in zip(use, share):
            st = np.arange(s, t - k + 1); en = c2[st + k] - c2[st]; s0 = int(st[int(np.argmin(en))]); pieces.append((s0, s0 + k))
    out = seg; nlf, nsf = int(LONG_FADE * SR), int(E.FADE * SR); fades = []

    def lvl(x):
        return 20 * np.log10(np.sqrt(np.mean(x.astype(np.float64) ** 2)) + 1e-12)
    for c0, c1 in sorted(pieces, reverse=True):               # last first: the earlier positions stay put
        nl = nlf if lvl(out[max(0, c0 - nlf):c0]) > thr else nsf
        nr = nlf if lvl(out[c1:c1 + nlf]) > thr else nsf
        fades.append([nl / SR, nr / SR])
        left, right = out[:c0].copy(), out[c1:].copy()
        left[-nl:] *= np.linspace(1, 0, nl); right[:nr] *= np.linspace(0, 1, nr)
        out = np.concatenate([left, right])
    info['pieces_s'] = [[round(c0 / SR, 4), round(c1 / SR, 4)] for c0, c1 in pieces]; info['fades_s'] = fades[::-1]
    return out, n / SR, info


HEAD_TRIM = {   # take seconds dropped from the head of a line's cut, at a zero crossing, before the usual 10 ms fade-in
    # N25: the raw take N25_t2.wav opens with a low-frequency pop (one ~5 ms cycle at 0.020-0.036 s, sample peak
    # -3.1 dBFS in the take, -5.8 dBFS in the v2 track at 329.892 s; 97 % of its energy below 300 Hz), then its
    # sub-150 Hz decay. No voicing before 0.10 s (pitch); the frication of "Then" rises at 0.072-0.076 s, its t0 is
    # 0.080 s. Dropping 45 ms (fade-in 0.045-0.055 s) removes the pop; "Then" keeps its track time (it is placed by t0).
    'N25': 0.045,
}
TAKE_HEAD_MAX = 0.010   # a cut that starts this close to its take's first sample (the take begins in its voice: N09a's
#                         "In" is at -20 dB re the take's peak from sample 0, and cut_take's zero crossing left out 2.2 ms
#                         of it) starts at the take's first sample instead, with the same 10 ms fade-in; nothing moves


def cut_start(p, seg0):
    """where E.cut_take's segment starts in its take (samples at SR): the cut is a copy of the loaded take"""
    x = vo.load(p, SR); n = min(len(seg0), 512)
    a = next((a for a in range(0, min(len(x) - n, int(0.5 * SR))) if np.array_equal(x[a:a + n], seg0[:n])), None)
    return x, a


def segment(p, text, kind, lid=None, twin=False):
    """a take cut as Ep01's were (40 ms before the voice, 120 ms after, past any click), hesitations inside a sentence
    capped (CAP), each sentence break set to the read's own pause held in SENT, faded. If the line would then leave
    WPM_KEEP, its breaks move inside SENT (all by the same share) to bring it back. Returns the segment, the cuts, the
    breaks and the line's speech length as it will be heard.
    v3: each break is set by set_break (v2's length, placed where there is no sound), and a line's head can be trimmed
    (HEAD_TRIM, after everything else, so nothing else in the line moves), or start at its take's first sample
    (TAKE_HEAD_MAX; head is then negative). With twin=True it also returns the timing
    twin: the same segment with its breaks placed as v2 placed them (E.set_gap) and its head untrimmed, the same length
    to the sample. The words are timed on the twin (cmd_assemble): the edits are only in silence, so the words sit at
    the same samples in both, and the twin is the segment v2 was aligned on, so no word time moves with a cut."""
    seg = E.cut_take(p); seg0 = seg.copy()
    W = E.align(text, seg); br = breaks(W)
    natural = [W[k][1] - W[k - 1][2] for k in br]
    seg, tight = vo.tighten(seg, longest=CAP[0], keep=CAP[1])
    W = E.align(text, seg)
    now_ = [W[k][1] - W[k - 1][2] for k in br]
    want = [float(min(max(g, SENT[0]), SENT[1])) for g in natural]
    nw = len(text.split()); dur = (W[-1][2] - W[0][1]) - sum(now_) + sum(want); moved = 0.0
    if br and not pace_free(kind, text):
        lo, hi = 60 * nw / WPM_KEEP[1], 60 * nw / WPM_KEEP[0]            # the length that keeps the line in WPM_KEEP
        if dur > hi:
            room = sum(w - SENT[0] for w in want); f = min(1.0, (dur - hi) / room) if room > 1e-6 else 0.0
            new = [w - f * (w - SENT[0]) for w in want]
        elif dur < lo:
            room = sum(SENT[1] - w for w in want); f = min(1.0, (lo - dur) / room) if room > 1e-6 else 0.0
            new = [w + f * (SENT[1] - w) for w in want]
        else:
            new = want
        moved = sum(new) - sum(want); dur += moved; want = new
    gaps = []; tw = seg.copy()
    for j in range(len(br) - 1, -1, -1):                      # last break first, so the earlier ones stay put
        k = br[j]; a, b = int(W[k - 1][2] * SR), int(W[k][1] * SR)
        seg, d, how = set_break(seg, a, b, want[j])
        tw, _ = E.set_gap(tw, a, b, want[j])                  # v2's placement, for the timing twin
        assert len(tw) == len(seg), (p, j, len(tw), len(seg))
        gaps.append({'before': W[k][0], 'read_s': round(natural[j], 3), 'now_s': round(want[j], 3), 'set': how})
    head = vo.zc(seg, int(HEAD_TRIM[lid] * SR), SR) if lid in HEAD_TRIM else 0
    if lid not in HEAD_TRIM:
        x, a0 = cut_start(p, seg0)
        if a0 is not None and 0 < a0 <= int(TAKE_HEAD_MAX * SR):  # the take begins in its voice: from its first sample
            seg = np.concatenate([x[:a0].astype(seg.dtype), seg]); head = -a0
    out = (E.fade(seg[max(head, 0):]), tight, gaps[::-1], dur, moved)
    return out + ((E.fade(tw), head),) if twin else out


def pitch(p):
    """vo.pitch_median's own reading (the same call, so the same numbers as Ep01's and the Shorts'), and the pyin
    track it was taken from, for the pitch of each sentence"""
    import librosa
    cap = {}; orig = librosa.pyin

    def spy(*a, **k):
        r = orig(*a, **k); cap['f0'], cap['vf'] = r[0], r[1]; return r
    librosa.pyin = spy
    try:
        med, spread = vo.pitch_median(vo.load(p, 24000), 24000)
    finally:
        librosa.pyin = orig
    return med, spread, np.where(cap['vf'] & np.isfinite(cap['f0']), cap['f0'], np.nan), 256 / 16000.0


def sentence_pitch(W, f0, hop):
    """median pitch of each sentence of a take, and how far the last voiced third of a second sits from its sentence
    (semitones: a statement that lifts at the end reads as a question)"""
    br = [0] + breaks(W) + [len(W)]; out = []; end = None
    for a, b in zip(br, br[1:]):
        v = f0[int(W[a][1] / hop):int(W[b - 1][2] / hop) + 1]; v = v[np.isfinite(v)]
        out.append(round(float(np.median(v)), 1) if len(v) >= 5 else None)
        if b == len(W) and len(v) >= 30:
            end = round(float(12 * np.log2(np.median(v[-20:]) / np.median(v))), 1)
    return out, end


def ctc_spelling(p):
    """wav2vec2-base-960h's own spelling of a take (greedy CTC; it writes numbers as words), as vo_shorts.year_reading read it"""
    import torch
    proc, model = vo.ctc_model()
    with torch.no_grad():
        i = torch.argmax(model(proc(vo.load(p, 16000), sampling_rate=16000, return_tensors='pt').input_values).logits[0], -1)
    return proc.decode(i).upper()


def measure(t, line, R):
    """a take's measures (kept once made) and its flags"""
    p = os.path.join(EP02, t['file']); text = line['text']; nw = len(norm_words(text)); nws = len(text.split())
    if 'f0_median' not in t:
        x = vo.load(p, 16000); a, b = vo.speech_span(x, 16000)
        f0, spread, track, hop = pitch(p)
        Wr = E.align(text, vo.load(p, SR)); sf0, end = sentence_pitch(Wr, track, hop)
        t.update({'seconds': round(len(x) / 16000, 2), 'speech_s': round(b - a, 3), 'wpm_read': round(60 * nws / max(b - a, 0.1), 1),
                  'f0_median': f0 and round(f0, 1), 'f0_p90_p10': spread and round(spread, 2), 'f0_sentences': sf0, 'end_st': end,
                  'peak': round(float(np.max(np.abs(vo.load(p, 24000)))), 3)})
    if 'rate_wps' not in t: t['rate_wps'] = round(E.artic_rate(p, nw), 2)
    if 'timbre_dist' not in t:
        t['timbre_dist'] = round(float(np.sqrt(np.mean((E.timbre(p) - np.array(R['timbre_db'])) ** 2))), 2)
    held = not pace_free(line['kind'], text)
    if 'wpm' not in t or t.get('pace_held') != held:           # the take as it will be edited (again if the rule for it changed)
        seg, tight, gaps, dur, moved = segment(p, text, line['kind'])
        t.update({'wpm': round(60 * nws / dur, 1), 'edit_s': round(dur, 3), 'breaks_moved_s': round(moved, 3), 'pace_held': held})
    if line['id'] in YEAR_SAID and 'spelled' not in t: t['spelled'] = ctc_spelling(p)
    lo, hi = R['limits']['pitch_hz']; flags = []
    if t.get('f0_median') and t['f0_median'] > hi: flags.append(f"pitch high {t['f0_median']} Hz")
    if t.get('f0_median') and t['f0_median'] < lo: flags.append(f"pitch low {t['f0_median']} Hz")
    if not t.get('f0_median'): flags.append('no pitch reading (pyin finds no voicing: creak or breath?)')
    if held:
        if t['wpm'] > WPM[1]: flags.append(f"pace fast {t['wpm']} wpm")
        if t['wpm'] < WPM[0]: flags.append(f"pace slow {t['wpm']} wpm")
    if t['timbre_dist'] > R['limits']['timbre_dist_db']: flags.append(f"timbre {t['timbre_dist']} dB off")
    if t['peak'] >= 0.999: flags.append('clipped')
    if line['id'] in YEAR_SAID:
        said, pat = YEAR_SAID[line['id']]
        if not re.search(pat, t['spelled']): flags.append(f"'{said}' not heard in the take's own spelling")
    t['flags'] = flags
    # the names are a note, not a flag: the recogniser's window can take in a neighbour's sound, so they are read by hand
    t['name_notes'] = [f"{nm} heard as /{ph}/" for nm, ph in t.get('names', {}).items()
                       if NAMES[line['id']].get(nm) and not re.search(NAMES[line['id']][nm], ph)]
    return t


def pre_score(t, R):
    """everything but the words: 3 points a flag, earshot's z, then closeness to Ep01 in pace, pitch and timbre
    (vo_shorts' score), and half a point a semitone for a statement that lifts more than 2 st at its end"""
    d = abs((t.get('f0_median') or R['f0_median']) - R['f0_median'])
    s = -3.0 * len(t['flags']) + float(t.get('rank_z') or 0)
    s -= 6.0 * abs(t['rate_wps'] / R['rate_wps'] - 1) + 0.04 * d + 0.15 * max(0.0, d - 10)
    s -= 0.5 * t['timbre_dist']
    if t.get('end_st') is not None and t.get('ends') == '.':
        s -= 0.5 * max(0.0, t['end_st'] - 2.0)
    return round(s, 3)


def pick(rep, only=()):
    """word-perfect first; then no drift from Ep01's voice and no pace outside the band; then earshot and closeness.
    Only takes Whisper has heard can be picked."""
    for lid, L in rep['lines'].items():
        if only and lid not in only:
            continue
        best, bs = None, -1e9
        for t in L['takes']:
            if 'word_errors' not in t:
                continue
            t['pick_score'] = round(t['pre_score'] - 10.0 * t['word_errors'], 3)
            if t['pick_score'] > bs:
                best, bs = take_no(t['file']), t['pick_score']
        if best is None:
            continue
        L['scored_pick'] = best; why = settle(lid, L)
        print('pick', lid, f"t{L['pick']}", {take_no(t['file']): t.get('pick_score') for t in L['takes']},
              'FLAGGED ' + '; '.join(why) if why else '', flush=True)


def take_of(L, n):
    return next(t for t in L['takes'] if take_no(t['file']) == n)


def settle(lid, L):
    """a line's pick before the length is looked at: the scored one, or the one named by hand (PICKS)"""
    L['pick'] = PICKS.get(lid, L['scored_pick']); pk = take_of(L, L['pick']); L.pop('for_length', None)
    why = pk['flags'] + ([f"{pk['word_errors']} word error(s): {' '.join(pk['ops'])}"] if pk['word_errors'] else [])
    L['retake'] = bool(why); L['why'] = PICK_WHY.get(lid, '; '.join(why) or 'best score')
    return why


def length_pass(rep):
    """The length (NARRATION.md: the last word at about 8:05 by the between-row gap alone, inside 0.85-1.40 s, and "five
    minutes" inside its window). The takes are never stretched and no pause is; so where the scored picks read too
    fast for the gap to reach, a line gives up its scored pick for a slower take of its own, only a clean one (no
    flag, no word error), the cheapest in score for each second won, and only as many as the length needs. Lines
    picked by hand are left. Works on the lengths the check measured (each take as it will be edited)."""
    script = vo.load_script(); L = script['lines']; hold = {h['after']: h['s'] for h in script['holds']}
    C = rep['lines']
    if any('scored_pick' not in C.get(l['id'], {}) for l in L):
        return
    for l in L:
        settle(l['id'], C[l['id']])

    def layout():
        """everything but the between-row gaps, their count, and the same up to the five-minute line"""
        fixed = script['head_s']; n_row = 0; five = None
        for i, l in enumerate(L):
            if l['id'] == FIVE[0]: five = (fixed, n_row)
            fixed += take_of(C[l['id']], C[l['id']]['pick'])['edit_s']
            if i + 1 < len(L):
                if l['id'] in hold: fixed += hold[l['id']]
                elif l['row'] != L[i + 1]['row']: n_row += 1
                else: fixed += GAP
        return fixed, n_row, five

    def gap():
        fixed, n_row, five = layout(); g = (LAST_WORD - fixed) / n_row
        gc = min(max(g, ROW_GAP_RANGE[0]), ROW_GAP_RANGE[1])
        return g, five[0] + five[1] * gc, fixed + n_row * gc
    order = [l['id'] for l in L]; i5 = order.index(FIVE[0]); swaps = []
    g, five, end = gap(); print(f"length: the scored picks want a between-row gap of {g:.3f} s (range {ROW_GAP_RANGE}); "
                                f"at {min(max(g, ROW_GAP_RANGE[0]), ROW_GAP_RANGE[1]):.2f} the last word ends {mmss(end)}, 'five minutes' starts {mmss(five)}")
    top = ROW_GAP_RANGE[1] + LENGTH_TOL / layout()[1]          # the widest gap, and what LENGTH_TOL is worth a gap

    def move(lid, n):
        nonlocal g, five, end
        c = C[lid]; old = c['pick']; cur = take_of(c, old); t = take_of(c, n)
        won = t['edit_s'] - cur['edit_s']; lost = cur['pick_score'] - t['pick_score']
        c['pick'] = n; swaps.append(lid); g, five, end = gap()
        c['for_length'] = {'scored_pick': c['scored_pick'], 'won_s': round(take_of(c, n)['edit_s'] - take_of(c, c['scored_pick'])['edit_s'], 3),
                           'score': [take_of(c, c['scored_pick'])['pick_score'], take_of(c, n)['pick_score']]}
        c['why'] = (f"for the length: t{n} ({take_of(c, n)['wpm']} wpm) over the scored t{c['scored_pick']} "
                    f"({take_of(c, c['scored_pick'])['wpm']} wpm); both clean, score {take_of(c, n)['pick_score']} against {take_of(c, c['scored_pick'])['pick_score']}")
        c['retake'] = False
        print(f"  {lid}: t{old} -> t{n}  +{won:.2f} s for {lost:.2f} points; the gap {g:.3f} s, the last word {mmss(end)}, 'five minutes' {mmss(five)}")
    if LENGTH_FIXED is not None:                               # the pass as it ran for the first delivery, kept: no search
        for lid in order:
            n = LENGTH_FIXED.get(lid)
            if n is not None and C[lid]['pick'] != n:
                t = take_of(C[lid], n)
                assert not t['flags'] and t.get('word_errors') == 0 and lid not in PICKS, (lid, n)
                move(lid, n)
    while LENGTH_FIXED is None and (g > top or five < FIVE[1] + 0.5):
        best = None
        for k, l in enumerate(L):
            lid = l['id']; c = C[lid]; cur = take_of(c, c['pick'])
            if lid in PICKS or (g <= top and k >= i5):               # only the window is short: only a line before it helps
                continue
            for t in c['takes']:
                if t.get('flags') or t.get('word_errors') != 0 or t.get('name_notes') or t['wpm'] < WPM[0]:
                    continue
                won = t['edit_s'] - cur['edit_s']; lost = cur['pick_score'] - t['pick_score']
                if won < 0.3 or lost > LENGTH_LOSS:
                    continue
                cost = max(lost, 0.05) / won
                if best is None or cost < best[0]:
                    best = (cost, lid, take_no(t['file']), won, lost)
        if best is None:
            print('length: no clean slower take is left to give'); break
        move(best[1], best[2])
    rep['length'] = {'target_last_word_s': LAST_WORD, 'within_s': LENGTH_TOL, 'row_gap_wanted_s': round(g, 3), 'last_word_s': round(end, 2),
                     'five_minutes_s': round(five, 2), 'lines_moved': sorted(set(swaps), key=order.index),
                     'how': ' '.join(length_pass.__doc__.split('. Works')[0].split())}
    if LENGTH_FIXED is not None:
        rep['length']['fixed'] = ("the seven lines the pass moved for the first delivery (N19 at t2, N31 at t4) are kept as they were when "
                                  "N19 and N31 got their takes 7-9, so that no other line's pick changed; the pass does not search again")


def phone_model():
    import glob, torch                                        # noqa: F401
    from transformers import Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor
    fe = Wav2Vec2FeatureExtractor.from_pretrained(PHONE_MODEL); m = Wav2Vec2ForCTC.from_pretrained(PHONE_MODEL).eval()
    vp = glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--' + PHONE_MODEL.replace('/', '--') + '/snapshots/*/vocab.json'))[0]
    return fe, m, {v: k for k, v in json.load(open(vp)).items()}


def phones(p, pm):
    """the phoneme recogniser's own reading of a take: [(seconds, phone)], greedy CTC on 20 ms frames"""
    import torch
    fe, m, inv = pm
    with torch.no_grad():
        idx = m(fe(vo.load(p, 16000), sampling_rate=16000, return_tensors='pt').input_values).logits[0].argmax(-1).numpy()
    out, prev = [], -1
    for i, k in enumerate(idx):
        if k != prev and k != m.config.pad_token_id:
            out.append((i * 0.02, inv[int(k)]))
        prev = k
    return out


def cmd_check():
    import subprocess
    only = ids(); quick = '--quick' in sys.argv
    rep = json.load(open(CHECK)) if os.path.exists(CHECK) else {'rank_query': vo.RANK_QUERY, 'lines': {}}
    R = rep['ep01_voice'] = ep01_voice(); styles = take_styles()
    print('Ep01 voice:', {k: v for k, v in R.items() if k != 'timbre_db'}, flush=True)
    todo = [l for l in lines() if not only or l['id'] in only]

    def save():
        json.dump(rep, open(CHECK, 'w'), indent=1, ensure_ascii=False)

    # 1. the measures (pyin, the CTC alignment, the take as it will be edited): every take of every line
    for line in todo:
        lid = line['id']; old = {t['file']: t for t in rep['lines'].get(lid, {}).get('takes', [])}; takes = []
        for n in range(1, 10):
            p = take_path(lid, n)
            if not os.path.exists(p):
                continue
            f = os.path.relpath(p, EP02); t = dict(old.get(f, {'file': f}))
            t['style'] = styles.get((lid, n)); t['ends'] = line['text'].rstrip('"')[-1]
            measure(t, line, R); takes.append(t)
            print(f"{lid} t{n} {t['wpm']:6.1f} wpm ({t['rate_wps']:.2f} w/s voiced, read {t['wpm_read']:.0f}) {t['f0_median']} Hz "
                  f"{t['f0_sentences']} end {t['end_st']} st  timbre {t['timbre_dist']}  {t['flags'] or ''}"
                  + (f"  | {t['spelled']}" if 'spelled' in t else ''), flush=True)
        if takes:
            rep['lines'][lid] = dict(rep['lines'].get(lid, {}), row=line['row'], kind=line['kind'], text=line['text'],
                                     style=line['style'], takes=takes)
            save()
    vo._CTC.clear()
    if quick:
        return summary(rep, todo)
    # 2. the names, as the phoneme recogniser hears them (one model at a time)
    need = [l for l in todo if l['id'] in NAMES and any('names' not in t for t in rep['lines'].get(l['id'], {}).get('takes', []))]
    if need:
        pm = phone_model()
        for line in need:
            for t in rep['lines'][line['id']]['takes']:
                if 'names' in t:
                    continue
                p = os.path.join(EP02, t['file']); W = E.align(line['text'], vo.load(p, SR)); ph = phones(p, pm); t['names'] = {}
                for w, a, b in W:
                    core = w.strip('.,?!:;"')
                    if core in NAMES[line['id']]:
                        t['names'][core] = ' '.join(x for s, x in ph if a - 0.03 <= s < b + 0.03)
                t['phones'] = ' '.join(x for _, x in ph)
                measure(t, line, R)
                print(line['id'], f"t{take_no(t['file'])}", t['names'], t['name_notes'] or '', flush=True)
            save()
        del pm; vo._CTC.clear()
    # 3. earshot's rank among a line's takes
    ear = os.path.join(os.path.dirname(sys.executable), 'earshot')
    for line in todo:
        L = rep['lines'].get(line['id'])
        if not L or all('rank_z' in t for t in L['takes']):
            continue
        out = subprocess.run([ear, 'rank', vo.RANK_QUERY, *[os.path.join(EP02, t['file']) for t in L['takes']], '--json'],
                             capture_output=True, text=True)
        try:
            for it in json.loads(out.stdout).get('results', []):
                f = os.path.relpath(it.get('path') or it.get('file'), EP02)
                for t in L['takes']:
                    if t['file'] == f:
                        t['rank_z'] = it.get('z'); t['rank_verdict'] = it.get('verdict'); t['rank_like'] = it.get('sounds_most_like')
        except Exception:
            print('earshot failed', line['id'], out.stderr[-300:])
        print(line['id'], 'earshot', [(take_no(t['file']), t.get('rank_z') and round(t['rank_z'], 2)) for t in L['takes']], flush=True)
        save()
    # 4. Whisper hears every take; then the pick
    for line in todo:
        lid = line['id']; L = rep['lines'].get(lid)
        if not L:
            continue
        ref = norm_words(line['text'])
        for t in L['takes']:
            measure(t, line, R); t['pre_score'] = pre_score(t, R)
            if 'heard' not in t:
                r = vo.transcribe(vo.load(os.path.join(EP02, t['file']), 16000)); t['heard'] = r['text'].strip()
            t['word_errors'], t['ops'] = vo.word_errors(ref, norm_words(t['heard']))
            print(lid, f"t{take_no(t['file'])}", t['word_errors'], t['ops'], t['wpm'], 'wpm', t['f0_median'], 'Hz', t['flags'], '|', t['heard'], flush=True)
        pick(rep, {lid}); save()
    vo._ASR.clear()
    length_pass(rep); save()
    summary(rep, todo)


def summary(rep, todo):
    R = rep['ep01_voice']; rows = []
    for l in todo:
        for t in rep['lines'].get(l['id'], {}).get('takes', []):
            rows.append((l, t))
    if not rows:
        return
    for key, name in (('wpm', 'in-line wpm'), ('rate_wps', 'voiced w/s'), ('f0_median', 'pitch Hz'), ('timbre_dist', 'timbre dB')):
        v = np.array([t[key] for l, t in rows if t.get(key) and (key != 'wpm' or not pace_free(l['kind'], l['text']))])
        print(f"  {name:12} median {np.median(v):.2f}  p10-p90 {np.percentile(v, 10):.2f}-{np.percentile(v, 90):.2f}  (n={len(v)})")
    print('  takes with a flag:', sum(1 for l, t in rows if t['flags']), 'of', len(rows))
    mine = {l['id'] for l in todo}
    bad = [lid for lid, L in rep['lines'].items() if lid in mine and L.get('retake')]
    none = [l['id'] for l in todo if l['id'] in rep['lines'] and all(t['flags'] for t in rep['lines'][l['id']]['takes'])]
    print('lines with every take flagged (before the words):', none or 'none')
    if any('pick' in L for L in rep['lines'].values()):
        print('lines whose pick is flagged:', bad or 'none', '| a retake round would take', min(len(bad), RETAKE_LINES) * len(RETAKES), 'requests')


# ---------------------------------------------------------------- assemble
LINE_TRIM_DB = {   # a line's own level change in dB, after the peak gain (the track's peak stays where the other lines put it)
    # v3 gave N32c "Occasionally, it was also the repeat button." +1 dB (F5: the second quietest by its 95th-percentile
    # frame level). Second pass (X4): by BS.1770 gated loudness it never was quiet: -21.8 LUFS without the trim against a
    # line median of -22.1 and its neighbours N32a -22.3, N32b -22.7; with it, -20.8, the loudest line of the 49. Its
    # sibilance is what the unweighted measures miss. Taken out; the mechanism stays for the mix's notes.
}


PEAK_DBFS = -3.0


def line_trim(seg, db):
    """LINE_TRIM_DB on a line, its samples kept under the track's peak (PEAK_DBFS): where the trim would lift one over,
    the gain dips around it (running minimum over +-10 ms, smoothed by a 10 ms Hann, so never above the ceiling).
    Returns the line and the deepest dip (dB, 0 if none)"""
    from scipy.ndimage import minimum_filter1d, convolve1d
    y = seg * 10 ** (db / 20); ceil = 10 ** (PEAK_DBFS / 20)
    g = np.minimum(1.0, ceil / np.maximum(np.abs(y), 1e-12))
    if g.min() >= 1.0:
        return y, 0.0
    g = minimum_filter1d(g, 2 * int(0.010 * SR) + 1, mode='nearest')
    h = np.hanning(int(0.010 * SR) + 1); g = convolve1d(g, h / h.sum(), mode='nearest')   # (edges held, not zero-padded)
    return y * g, round(float(20 * np.log10(g.min())), 2)


# ---------------------------------------------------------------- v3: what the ear gets, word by word
# t0 and t1 are the aligner's (CTC + Ep01's energy refine). After a pause t0 is the energy onset to a few ms; inside a
# phrase a word that starts with frication (s, sh, f, th) or aspiration starts up to 0.16 s before t0; a word that
# ends in a stop ends at t1 inside its closure, and its release sounds up to 0.17 s later. Two measured fields carry
# what is heard, t0 and t1 left as they are: 'on', the first moment the word's own sound is above the background,
# frication and aspiration included; 'off', the last moment it is, release and decay included.
AUD_HOP, AUD_WIN = 0.005, 0.010   # frames: a 10 ms Hann window every 5 ms
AUD_HIGH = 2500.0                 # Hz: the band for frication, aspiration and bursts (2.5-12 kHz) ...
AUD_LOW = 1000.0                  # ... against the band under 1 kHz (voicing), for frication inside a phrase
AUD_SOUND_DB = 45.0               # a frame is sound if broadband or the high band is above (its line's loud level, the 95th
#                                   percentile of its frames) - 45 dB: the line's own threshold, as the cuts' (BREAK_SOUND_DB)
AUD_BRIDGE_ON, AUD_BRIDGE_OFF = 0.015, 0.030   # quiet shorter than this does not end an onset / a decay
AUD_MEDIAN = 0.025                # the envelopes the walks follow are median-filtered over this (a click is not a word)
AUD_WEAK_DB = 25.0                # a frame this far under the word's own peak nearby (the first or last 50 ms of the
AUD_WEAK_ON, AUD_WEAK_OFF = 0.030, 0.060   # word as aligned) is weak: at most this much of it, running, before an
#                                   onset (unless it is frication) or after an end (a decay's last, not a breath)
AUD_REACH = 0.30                  # an onset is looked for at most this far before t0, an end this far after t1
STOP_START = re.compile(r"^(?:(?!th|ph|kn)[ptkbdgj]|ch|c(?![eihy])|qu)")   # a first stop or affricate ("the", "phone", "know" are not)
FRIC_START = re.compile(r"^(?:s|z|f|ph|th|sh|ch|c[eiy]|v|x|j|g[eiy])")     # spellings that start with frication
FRIC_END = re.compile(r"(?:s|z|x|ce|se|ze|sh|ch|f|ph|th|ve|ge)$")          # ... and that end with it
H_START = re.compile(r"^(?:h|wh(?=o))")    # a first h ("who", "whole": wh before o); with FRIC_START, the words whose onset
#                                            after a pause may run back over weak frication (any other word: a breath)
AUD_BURST_BEFORE = 0.060   # a word that starts with a stop: 'on' goes back to its burst, up to 60 ms before t0 ...
AUD_VOT = 0.100            # ... or, spelt with a voiceless one (p, t, k), to an abrupt rise up to 100 ms before its voice
VOICELESS_START = re.compile(r"^(?:(?!th|ph|kn)[ptk]|ch|c(?![eihy])|qu)")
AUD_BURST_GAP = 0.050      # a further burst within 50 ms of a release's end is part of it
AUD_BURST_DB, AUD_BURST_RISE = 10.0, 0.015   # a burst: a rise of 10 dB in one 5 ms step (15 over a closure), its peak within 15 ms
AUD_RISE_DB, AUD_RISE_FOR = 6.0, 0.015   # a walk stops at a dip once the level rises 6 dB over it for 15 ms (a breath, a click)
AUD_FLOOR_DB = 12.0               # ... and at least 12 dB over the band's own floor (its 5th percentile): the high band's
#                                   loud level is low, and 45 dB under it is the band's noise
AUD_CLOSURE, AUD_RELEASE = 0.20, 0.15   # after a stop-final word: a release is sound starting within 0.20 s of the decay's
AUD_RELEASE_DB = 20.0             # end (the closure), lasting at most 0.15 s, and ending where it falls 20 dB under its peak
AUD_FRIC_DB = 35.0                # inside a phrase: frication is a frame whose high band is above loud_high - 35 dB and
#                                   not under the band below 1 kHz; the run of it that reaches t0 starts the word
STOP_END = re.compile(r"(?:[ptkbdgc]|ck|[ptkbd]e|que)$")   # spellings that end in a stop (make, note, side: the e is silent; not -ge)
# second pass (16 December, the verifier's X3): after a pause, 'on' could land on a separate sound before the word (a
# mouth click, a lip thump, the tail of the word before) because the stop rule took the earliest 10 dB step up to 100 ms
# before the voice, and the walk bridged short quiet. A word's sound is connected: so 'on' is moved past any run of
# quiet (2.5 ms frames under the line's own sound threshold in both bands) between it and the word's anchor (the first
# such frame of sound at or after t0) that lasts AUD_GAP, or AUD_GAP_STOP before a word spelt with a first stop (a
# stop's burst is joined to its aspiration or voice; a voiced stop's burst-to-voice interval is shorter than this).
AUD_FINE = 0.0025                 # s: the fine frames (RMS, rectangular) for the gap test
AUD_GAP, AUD_GAP_STOP = 0.010, 0.020
AUD_VALLEY_DB, AUD_VALLEY_DEEP = 10.0, 30.0   # ... and past a valley: from 'on' the level falls (its highest within the
#                                   first 10 ms) by this much into a minimum this far under the word's peak, then rises: the
#                                   fall is the word before's decay or a separate sound, the word starts where the rise does
#                                   ("was twelve", "Her prediction", "Did they": the closure or pause never reaches the quiet);
#                                   for a word spelt with a first stop only where 'on' is the word before's end (its own burst
#                                   falls into a dip before the voice), with a first fricative or h only where the valley is
#                                   quiet above 2.5 kHz too, and no later than t0 (a weak th or f may never rise 6 dB)
AUD_GAP_HIGH_DB = 6.0             # the high band's quiet is its threshold + this: that threshold is its 5th percentile + 12 dB,
#                                   and the 5th percentile sits in the lines' fades, under the pauses' own breath noise
#                                   ("ten", N30: -72 to -79 dBFS above 2.5 kHz between a tick and the burst, threshold -74)


def _aud_frames(x):
    """broadband, high-band and low-band level (dBFS) of 10 ms Hann frames every 5 ms; frame k is centred at k * hop"""
    from scipy.signal import butter, sosfiltfilt
    hop, win = int(AUD_HOP * SR), int(AUD_WIN * SR); w = np.hanning(win); w /= w.sum()
    out = []
    for z in (x, sosfiltfilt(butter(4, AUD_HIGH, 'high', fs=SR, output='sos'), x), sosfiltfilt(butter(4, AUD_LOW, 'low', fs=SR, output='sos'), x)):
        p = np.convolve(z.astype(np.float64) ** 2, w, 'same')[::hop]
        out.append(10 * np.log10(np.maximum(p, 1e-18)))
    return out


def _aud_fine(x, thrB, thrH):
    """AUD_FINE frames (RMS, rectangular) of x: quiet where both broadband and the band above AUD_HIGH are at or under the
    line's own sound thresholds; and the broadband level (dBFS)"""
    from scipy.signal import butter, sosfiltfilt
    n = int(round(AUD_FINE * SR)); m = len(x) // n
    hx = sosfiltfilt(butter(4, AUD_HIGH, 'high', fs=SR, output='sos'), x)
    lv = lambda z: 10 * np.log10(np.mean(z[:m * n].astype(np.float64).reshape(m, n) ** 2, 1) + 1e-18)   # noqa: E731
    Bf, Hf = lv(x), lv(hx)
    return (Bf <= thrB) & (Hf <= thrH + AUD_GAP_HIGH_DB), Bf, Hf


def _valley(Bf, Hf, a, z0, e, r0, hq=None):
    """the AUD_VALLEY rule on fine frames (broadband Bf, above AUD_HIGH Hf; dBFS) for a word whose 'on' is frame a, t0
    frame z0, t1 frame e: None, or the time where the word's own rise out of the valley begins, in either band (a weak
    th or f rises above 2.5 kHz first). hq (a word spelt with a first fricative or h): the valley must also be quiet above
    2.5 kHz, at or under hq dBFS, or its frication runs through it and the 'fall' is its own onset ("First,")"""
    n = len(Bf); e = min(e, n - 1)
    if e - z0 < 4 or a >= n - 3: return None
    L = 10 * np.log10(np.convolve(10 ** (Bf / 10), np.ones(3) / 3, 'same') + 1e-18)   # 7.5 ms
    wpk = float(L[z0:min(e, z0 + 80)].max())                   # the word's peak (its first 0.2 s)
    z = z0
    while z < e and L[z] < wpk - AUD_VALLEY_DEEP: z += 1        # where the word clearly sounds, at or after t0
    if z - a < 6: return None
    m = a + int(np.argmin(L[a:z])); first = float(L[a:a + 4].max())
    if (m - a < 4 or first < L[m] + AUD_VALLEY_DB or L[m] > wpk - AUD_VALLEY_DEEP
            or int(np.argmax(L[a:m + 1])) > 3                     # it falls from 'on' (highest in its first 10 ms)
            or (hq is not None and float(Hf[max(a, m - 1):m + 2].max()) > hq)):
        return None
    Lh = 10 * np.log10(np.convolve(10 ** (Hf / 10), np.ones(3) / 3, 'same') + 1e-18); hm = float(Lh[max(a, m - 2):m + 3].min())
    f = m                                                      # the rise: 3 frames running 6 dB over the valley's floor
    while f + 2 < z + 4 and not ((Bf[f:f + 3] >= L[m] + 6.0).all() or (Hf[f:f + 3] >= hm + 6.0).all()): f += 1
    return r0 + f * AUD_FINE if f + 2 < z + 4 else None


def audible(y, words, recs):
    """'on' and 'off' for every word (seconds, 5 ms resolution), measured on the track; t0 and t1 are not touched.
    Per line: its loud level is the 95th percentile of its frames that are not digital silence, broadband and high band
    each; a frame is sound if either is within AUD_SOUND_DB of it, on envelopes median-filtered over AUD_MEDIAN (so a
    click cannot carry a walk; the release search alone uses the unfiltered ones). A frame more than AUD_WEAK_DB under
    the word's own nearby peak is weak: a breath, room noise, the last of a decay.
    'on' after a pause: from t0 back over sound (quiet under AUD_BRIDGE_ON bridged), at most AUD_WEAK_ON of weak frames
    running (weak frication is not counted for a word spelt with a first fricative or h, FRIC_START or H_START; before
    any other word it is a breath), no earlier than the previous word's t1 nor AUD_REACH before t0; if t0 is in quiet,
    forward to the first sound; a word spelt with a first stop (STOP_START) then reaches back to its own burst (unfiltered,
    gaps under AUD_BRIDGE_OFF bridged, up to AUD_BURST_BEFORE before t0; a first p, t or k: to the earliest 10 dB step up
    to AUD_VOT before its voice). 'on' inside a phrase (the previous word runs into t0): back over frication
    (AUD_FRIC_DB), for a word spelt with a first fricative, no further than AUD_REACH or the middle of the previous word,
    split at its middle when the previous word ends in one (FRIC_END); a word's off is never after the next word's on.
    'off': from t1 on over sound (quiet under AUD_BRIDGE_OFF bridged), at most AUD_WEAK_OFF of weak frames running;
    after a word spelt with a final stop (STOP_END), over the closure (up to AUD_CLOSURE) to a release (the first rise of
    AUD_BURST_DB in one 5 ms step within AUD_CLOSURE + 40 ms, AUD_BURST_DB + 5 over the closure; its peak within AUD_BURST_RISE; further bursts within AUD_BURST_GAP),
    to where it falls AUD_RELEASE_DB under its peak (AUD_RELEASE at most); back to the last sound if t1 is in quiet; never past the next
    word's 'on' nor AUD_REACH after t1. A band's threshold is never less than AUD_FLOOR_DB over its own floor."""
    from scipy.signal import medfilt
    hop = AUD_HOP; by = {}; md = int(round(AUD_MEDIAN / hop)) | 1
    for w in words: by.setdefault(w['line'], []).append(w)
    out = []; moved_on = {}; idx = {id(w): i for i, w in enumerate(words)}
    w_index = lambda w: idx[id(w)]                            # noqa: E731
    for rec in recs:
        ws = by[rec['id']]; r0 = max(0.0, rec['file_t0'] - AUD_REACH - 0.05); r1 = min(len(y) / SR, rec['file_t1'] + AUD_REACH + 0.05)
        B, H, Lo = _aud_frames(y[int(r0 * SR):int(r1 * SR)])
        Bm, Hm = medfilt(B, md), medfilt(H, md)
        live = B > -150
        thrB = max(np.percentile(B[live], 95) - AUD_SOUND_DB, np.percentile(B[live], 5) + AUD_FLOOR_DB)
        loudH = np.percentile(H[live], 95); thrH = max(loudH - AUD_SOUND_DB, np.percentile(H[live], 5) + AUD_FLOOR_DB)
        snd = (Bm > thrB) | (Hm > thrH); raw = (B > thrB) | (H > thrH)
        fric = (Hm > max(loudH - AUD_FRIC_DB, thrH)) & (H >= Lo)
        fr = lambda t: int(round((t - r0) / hop))             # noqa: E731
        tm = lambda k: round(r0 + k * hop, 3)                 # noqa: E731
        q2, B2, H2 = _aud_fine(y[int(r0 * SR):int(r1 * SR)], thrB, thrH)   # 2.5 ms frames: quiet at the line's own threshold
        fr2 = lambda t: int(np.floor((t - r0) / AUD_FINE + 1e-9))     # noqa: E731
        rec['audible_thr_dbfs'] = {'broadband': round(float(thrB), 1), 'above_2_5_khz': round(float(thrH), 1)}
        n = len(snd); ons, ont, pre = [], [], []             # pre: each 'on' before the gap test (frame), the bound for the ends
        for j, w in enumerate(ws):                            # onsets first: an end never runs past the next onset
            k0 = min(fr(w['t0']), n - 1); prev_t1 = ws[j - 1]['t1'] if j else w['t0'] - AUD_REACH
            if w.get('spoken') is False:                      # a word in the script the take does not say: no sound of its own
                ons.append(k0); ont.append(w['t0']); pre.append(k0); continue
            joined = j and w['t0'] - prev_t1 < 0.0125 and snd[max(0, k0 - 2):k0].all()
            if joined:                                        # inside a phrase: frication running into t0
                lo = max(fr(w['t0'] - AUD_REACH), fr((ws[j - 1]['t0'] + prev_t1) / 2))
                k = k0; wn = re.sub(r"[^a-z]", '', w['w'].lower())
                if FRIC_START.match(wn) and fric[k0:k0 + 3].any():
                    g = k0 + int(np.argmax(fric[k0:k0 + 3])); k = g; q = 0
                    while k - 1 >= lo and q * hop < AUD_BRIDGE_ON:
                        k -= 1; q = 0 if fric[k] else q + 1
                    k = k + q
                    while k < g and not fric[k]: k += 1
                    k = min(k, k0)
                    if FRIC_END.search(re.sub(r"[^a-z]", '', ws[j - 1]['w'].lower())):
                        k = (k + k0) // 2                     # "Let's see": one frication for two words, split at its middle
                ons.append(k); ont.append(tm(k) - hop / 2); pre.append(k)
                continue
            lo = max(fr(prev_t1), fr(w['t0'] - AUD_REACH), 0)
            wn = re.sub(r"[^a-z]", '', w['w'].lower()); fw = bool(FRIC_START.match(wn) or H_START.match(wn))
            if snd[k0] or fric[k0]:
                pk = float(np.max(Bm[k0:k0 + 10])); k = k0; q = weak = up = 0; km = k0
                while k - 1 >= lo:
                    f = k - 1
                    q = 0 if (snd[f] or fric[f]) else q + 1
                    if q * hop >= AUD_BRIDGE_ON: break
                    weak = 0 if (Bm[f] > pk - AUD_WEAK_DB or (fw and fric[f])) else weak + 1
                    if weak * hop > AUD_WEAK_ON: break
                    if Bm[f] < Bm[km]: km = f
                    up = up + 1 if Bm[f] > Bm[km] + AUD_RISE_DB else 0
                    if up * hop >= AUD_RISE_FOR and Bm[km] < pk - AUD_RISE_DB:    # back down, then up again: a sound before it
                        k = km; break
                    k = f
                while k < k0 and not (snd[k] or fric[k]): k += 1
            else:
                k = k0
                while k < min(fr(w['t1']), n - 1) and not (snd[k] or fric[k]): k += 1
            if STOP_START.match(wn):                          # its own burst may stand apart from the vowel
                lo2 = max(lo, fr(w['t0'] - AUD_BURST_BEFORE)); g = k - 1; q = 0; kv = min(k, k0)
                while g >= lo2:
                    if raw[g]: k = g; q = 0
                    else:
                        q += 1
                        if q * hop >= AUD_BRIDGE_OFF: break
                    g -= 1
                reach = AUD_VOT if VOICELESS_START.match(wn) else AUD_BURST_BEFORE   # p t k: burst, then aspiration, then voice
                lo3 = max(lo, 1, kv - int(round(reach / hop)))
                jump = [f for f in range(lo3, k) if raw[f] and B[f] - B[f - 1] >= AUD_BURST_DB]
                if jump: k = jump[0]
            pre.append(k); t_on = tm(k) - hop / 2             # (X3) a word's sound is connected: past any quiet run
            a2, z2, e2_ = max(0, fr2(t_on)), fr2(w['t0']), fr2(w['t1'])   # of AUD_GAP (AUD_GAP_STOP) between 'on' and
            while z2 < min(e2_, len(q2)) and q2[z2]: z2 += 1  # the anchor, the first sound at or after t0
            need = int(round((AUD_GAP_STOP if STOP_START.match(wn) else AUD_GAP) / AUD_FINE))
            long_ = [(s_, e_) for s_, e_ in _runs(q2[a2:z2]) if e_ - s_ >= need] if z2 > a2 else []
            how = None
            if long_:
                t_on = r0 + (a2 + int(long_[-1][1])) * AUD_FINE; how = 'gap'
            stop0 = bool(STOP_START.match(wn)); at_prev = j > 0 and t_on <= ws[j - 1]['t1'] + 0.0075
            t_on2 = (None if stop0 and not at_prev else        # a stop's own burst falls into a dip before its voice:
                     _valley(B2, H2, fr2(t_on), fr2(w['t0']), fr2(w['t1']), r0, thrH + AUD_GAP_HIGH_DB if fw else None))
            #                                                     for a stop, only the word before's decay is cut ("have to")
            if t_on2 is not None and fw: t_on2 = min(t_on2, w['t0'])    # a weak th, f or h may not rise 6 dB: no later than t0
            if t_on2 is not None and t_on2 > t_on: t_on = t_on2; how = 'valley' if how is None else how + '+valley'
            if how:
                moved_on[w_index(w)] = (round(tm(k) - hop / 2, 3), round(t_on, 3), how)
                k = max(k, int(np.floor((t_on - r0) / hop + 0.5)))
            ons.append(k); ont.append(t_on)
        for j, w in enumerate(ws):
            if w.get('spoken') is False:
                out.append(dict(w, on=w['t0'], off=w['t0'])); continue
            k1 = min(fr(w['t1']), n - 1); hi = min(fr(w['t1'] + AUD_REACH), n - 1)
            nx = next((i for i in range(j + 1, len(ws)) if ws[i].get('spoken') is not False), None)
            if nx is not None: hi = min(hi, pre[nx] - 1)       # (X3) not into a sound before the next word, nor into its own
            else:
                nxt = next((x for x in words if x['t0'] > w['t1']), None)
                if nxt is not None: hi = min(hi, fr(nxt['t0']) - 1)
            if snd[k1] or (k1 > 0 and snd[k1 - 1]):
                pe = float(np.max(Bm[max(ons[j], k1 - 10):k1 + 1])); k = k1; q = weak = up = 0; km = k1
                while k + 1 <= hi:
                    f = k + 1
                    q = 0 if snd[f] else q + 1
                    if q * hop >= AUD_BRIDGE_OFF: break
                    weak = 0 if Bm[f] > pe - AUD_WEAK_DB else weak + 1
                    if weak * hop > AUD_WEAK_OFF: break
                    if Bm[f] < Bm[km]: km = f
                    up = up + 1 if Bm[f] > Bm[km] + AUD_RISE_DB else 0
                    if up * hop >= AUD_RISE_FOR and Bm[km] < pe - AUD_RISE_DB:   # fallen, then up again: a new sound
                        k = km; break
                    k = f
                while k > ons[j] and not snd[k]: k -= 1
            else:
                k = k1
                while k > ons[j] and not snd[k]: k -= 1
            end = k
            if STOP_END.search(re.sub(r"[^a-z]", '', w['w'].lower())):   # the closure, then the release
                a, b = end + 2, min(hi, end + int(round((AUD_CLOSURE + 0.04) / hop)))
                steps = [f for f in range(a, b + 1)                 # a closure, then an abrupt rise: 10 dB in one 5 ms step,
                         if raw[f] and B[f] - B[f - 1] >= AUD_BURST_DB and B[f] - np.min(B[end + 1:f]) >= AUD_BURST_DB + 5]   # 15 over the closure
                rel_end = None
                while steps:                                  # a release may come in more than one burst (k, g often do)
                    g = steps[0]; pk_ = g + int(np.argmax(B[g:g + int(round(AUD_BURST_RISE / hop)) + 1]))
                    rtop = pk_ + int(round(AUD_RELEASE / hop)); top = min(hi, rtop); e2 = pk_   # down to 20 dB under the burst
                    while e2 + 1 <= top and raw[e2 + 1] and B[e2 + 1] > B[pk_] - AUD_RELEASE_DB: e2 += 1
                    if e2 >= rtop: break                      # it did not fall away: a breath, not a release
                    rel_end = e2                              # it fell away, or the next word took over: a release
                    nb = min(b, hi, e2 + int(round(AUD_BURST_GAP / hop)))
                    steps = [f for f in range(e2 + 1, nb + 1) if raw[f] and B[f] - B[f - 1] >= AUD_BURST_DB]
                if rel_end is not None: end = rel_end
            on_t, off_t = ont[j], tm(max(end, ons[j])) + hop / 2
            if nx is not None:
                off_t = min(off_t, tm(pre[nx]) - hop / 2, ont[nx])   # inside a phrase a word's sound ends where the next one's begins
            out.append(dict(w, on=round(on_t, 3), off=round(max(off_t, on_t + hop), 3)))
        rec['audible_end'] = out[-1]['off']; rec['audible_start'] = out[-len(ws)]['on']
    audible.moved_on = moved_on                               # word index -> (on by v3's rule, on, which test moved it)
    return out


AUDIBLE_HOW = {
    'on': "the first moment the word's own sound is above the background, frication and aspiration included (s, 5 ms resolution)",
    'off': "the last moment the word's own sound is above the background, release and decay included (s, 5 ms resolution)",
    'frames': f'{AUD_WIN * 1000:.0f} ms Hann windows every {AUD_HOP * 1000:.0f} ms, on vo.wav itself',
    'background': f"per line: a frame is sound if its broadband level, or its level above {AUD_HIGH / 1000:.1f} kHz, is within "
                  f"{AUD_SOUND_DB:.0f} dB of the line's loud level in that band (the 95th percentile of the line's frames that are not digital "
                  f"silence) and at least {AUD_FLOOR_DB:.0f} dB over that band's floor (its 5th percentile); the walks follow envelopes "
                  f"median-filtered over {AUD_MEDIAN * 1000:.0f} ms (a click is not a word); a frame more than {AUD_WEAK_DB:.0f} dB under the word's "
                  f"own peak nearby (its first or last 50 ms as aligned) is weak (a breath, room noise, the last of a decay)",
    'on_after_a_pause': f"from t0 back over sound (quiet under {AUD_BRIDGE_ON * 1000:.0f} ms bridged; at most {AUD_WEAK_ON * 1000:.0f} ms of weak "
                        f"frames running, frication included unless the word is spelt with a first fricative or h (before any other word a weak hiss is a breath); stopping at a dip with sound before it), no earlier than the previous word's t1 nor {AUD_REACH:.2f} s before t0; "
                        f"if t0 is in quiet, forward to the first sound; a word spelt with a first stop then goes back to its burst (unfiltered "
                        f"sound, gaps under {AUD_BRIDGE_OFF * 1000:.0f} ms bridged, up to {AUD_BURST_BEFORE * 1000:.0f} ms before t0; with a first p, t or k, "
                        f"to the earliest rise of {AUD_BURST_DB:.0f} dB in one 5 ms step up to {AUD_VOT * 1000:.0f} ms before its voice, the burst before the aspiration)",
    'on_inside_a_phrase': f"where the previous word runs into t0 (no gap, sound across it) and the word is spelt with a first fricative: back over frication, a frame whose level above "
                          f"{AUD_HIGH / 1000:.1f} kHz is within {AUD_FRIC_DB:.0f} dB of the line's loud level there and not under its level below "
                          f"{AUD_LOW / 1000:.0f} kHz, no further than {AUD_REACH:.2f} s nor the middle of the previous word; when the previous word is spelt with a last fricative "
                          f"(\"Let's see\") the frication is shared and split at its middle; otherwise on is t0",
    'off_rule': f"from t1 on over sound (quiet under {AUD_BRIDGE_OFF * 1000:.0f} ms bridged; at most {AUD_WEAK_OFF * 1000:.0f} ms of weak frames "
                f"running; stopping at a dip once the level rises {AUD_RISE_DB:.0f} dB over it for {AUD_RISE_FOR * 1000:.0f} ms); after a word spelt with a final stop, over the closure (up to {AUD_CLOSURE:.2f} s) to a release (the first rise "
                f"of {AUD_BURST_DB:.0f} dB in one 5 ms step within {AUD_CLOSURE + 0.04:.2f} s, {AUD_BURST_DB + 5:.0f} dB over the closure; its peak within "
                f"{AUD_BURST_RISE * 1000:.0f} ms; a further burst within {AUD_BURST_GAP * 1000:.0f} ms of its end is part of it), to where it falls "
                f"{AUD_RELEASE_DB:.0f} dB under its peak within {AUD_RELEASE:.2f} s (sound that does not fall so is a breath, not a release); back to the last sound if t1 is in quiet; never past "
                f"where sound before the next word begins (its on by the rule above, before the second pass's tests: so no off moved in the second pass) nor the next word's on "
                f"(inside a phrase a word's off is the next word's on), nor {AUD_REACH:.2f} s after t1",
    'on_second_pass': f"(16 December, the verifier's X3) after a pause, 'on' as above is then moved later past (1) any run of {AUD_GAP * 1000:.0f} ms or longer "
                      f"({AUD_GAP_STOP * 1000:.0f} ms before a word spelt with a first stop) of {AUD_FINE * 1000:.1f} ms RMS frames that are quiet, at or under the line's "
                      f"broadband sound threshold and its threshold above {AUD_HIGH / 1000:.1f} kHz + {AUD_GAP_HIGH_DB:.0f} dB, between it and the first sound at or "
                      f"after t0 (a click, a thump, a tick: a word's sound is connected); and (2) a valley: from 'on' the level (7.5 ms) falls, highest in its "
                      f"first 10 ms, by {AUD_VALLEY_DB:.0f} dB or more into a minimum {AUD_VALLEY_DEEP:.0f} dB or more under the word's peak, then rises: 'on' goes to "
                      f"where the rise begins (3 frames running 6 dB over the valley, in either band). The valley test is used for a word spelt with a first stop "
                      f"only where 'on' is the previous word's end (its decay; a stop's own burst also falls into a dip before its voice), and for a word spelt "
                      f"with a first fricative or h only where the valley is quiet above {AUD_HIGH / 1000:.1f} kHz too and no later than t0. "
                      f"'moved_second_pass' lists every word moved, with its on by the v3 rule and the test that moved it",
    'unspoken': "a word marked spoken: false has on = off = t0",
    'line_audible_end': "the off of the line's last word; holds' audible_quiet_s is the next line's first on minus it",
    'checked': 'see audio/README.md (v3 and second pass): by eye on spectrogram crops (v3: 40 words; second pass: 60 of the moved onsets), against Whisper word starts in a row pass, and an audit for quiet before the main onset',
}


# ---------------------------------------------------------------- v3: word times fixed by measurement
WORD_FIX = {
    # N19 is take 2, which says "two thousand nine" with no "and" (the director kept it for the five names). The
    # aligner still gave "and" 0.18 s, which was really the start of "nine", and "nine." 0.15-0.18 s late. Measured on
    # the track (Praat formants and pitch, 2.5 kHz band, 5 ms frames; spectrogram): the frication of "thousand" ends
    # 255.365, its schwa 255.370-255.400; one long nasal 255.400-255.525 (F1 about 270 Hz, no frication) is the n of
    # "thousand" and the n of "nine" in one; the vowel of "nine" starts 255.525 (F1 434 rising to 800); voicing ends
    # 255.760 (the last 10 ms frame above loud - 32 dB, the aligner's own rule for a word end). The shared nasal is split
    # at its middle, 255.462. 973 entries are kept (the engine and the checks count the script's words): "and" has no
    # length, at that boundary, and is marked spoken: false. Times are from the line's first word ("Peter" t0) so a
    # re-assembly keeps them; 'check' is the aligner's own t0 of "thousand" and t1 of "nine." (from the line's first
    # word) for this take as edited: if either differs, the line has changed and the fix is refused, to be measured again.
    # Words are keyed by their place in the line, from 0: the line says "and" twice ("Brady and Ross" is spoken).
    'N19': {'take': 'audio/vo/takes/N19_t2.wav', 'check': {16: ('thousand', 't0', 7.520), 18: ('nine.', 't1', 8.140)},
            'words': {16: ('thousand', 7.520, 7.838), 17: ('and', 7.838, 7.838, False), 18: ('nine.', 7.838, 8.136)},
            'measured': {'nasal_s': [7.776, 7.901], 'vowel_nine_s': 7.901, 'voicing_ends_s': 8.136},
            'why': 'take 2 says "two thousand nine", no "and": the aligner gave "and" the start of "nine"; times measured on the track'},
}


def fix_words(words, recs):
    """WORD_FIX into words (in place): each listed word's t0, t1 (and spoken: false), by its place in the line, from the
    line's first word t0; refused unless the take and the aligner's own times at the 'check' words are as measured"""
    for lid, fx in WORD_FIX.items():
        rec = next(r for r in recs if r['id'] == lid); ws = [w for w in words if w['line'] == lid]; base = ws[0]['t0']
        bad = [f"{i} {ws[i]['w'] if i < len(ws) else None} {k} {round(ws[i][k] - base, 3) if i < len(ws) else None} (measured {word} {v})"
               for i, (word, k, v) in fx['check'].items() if i >= len(ws) or ws[i]['w'] != word or abs(ws[i][k] - base - v) > 1e-6]
        bad += [f"{i} is {ws[i]['w'] if i < len(ws) else None}, not {v[0]}" for i, v in fx['words'].items() if i >= len(ws) or ws[i]['w'] != v[0]]
        if rec['take'] != fx['take'] or bad:
            raise SystemExit(f"WORD_FIX {lid}: the line is not the one measured ({rec['take']}; {'; '.join(bad)}): measure again")
        rec['word_fix'] = {}
        for i, v in sorted(fx['words'].items()):
            w = ws[i]; w['t0'], w['t1'] = round(base + v[1], 3), round(base + v[2], 3)
            if len(v) > 3 and v[3] is False: w['spoken'] = False
            rec['word_fix'][f"{i} {v[0]}"] = [w['t0'], w['t1']] + (['not spoken'] if len(v) > 3 and v[3] is False else [])


# ---------------------------------------------------------------- v3: mouth clicks in pauses (checkers' F6; second pass X1, X2)
CLICK_DB = 20.0          # a 1 ms frame whose sample peak is this far over the median of the 61 ms around it, broadband or above 2 kHz
CLICK_ABS = -50.0        # ... and at least this loud (dBFS, either band): 47 dB under the track's peak, quieter is left alone
CLICK_MAX = 0.015        # a click is short: runs of such frames (gaps up to 3 ms joined) no longer than this
CLICK_PAD = 0.002        # the softened stretch reaches this far either side of the run ...
CLICK_DECAY, CLICK_DECAY_DB = 0.010, 6.0   # ... and on over the click's own decay, while its 1 ms peaks stay 6 dB over their
#                          median, for at most 10 ms (second pass: N06's click at 80.277 s rings for 10 ms)
CLICK_CUT_DB = 12.0      # attenuation, at least ...
CLICK_TARGET = -40.0     # ... and more where 12 dB leaves the click's sample peak above this (dBFS) (second pass: a -12 dBFS
CLICK_ABOVE = 6.0        # click was left at -24, X1), but never under (the median around it + this): a click is brought down
#                          to about its surroundings, never into a hole. -50 (CLICK_ABS) was tried: 79 clicks deeper, and the
#                          whole-track Whisper pass then wrote "her her" at the N22/N23a row gap, where no sample had changed
#                          (its reading is not robust, README); -40 is kept, with 0 errors
CLICK_FADE = 0.005       # raised-cosine ramps into and out of it, outside the stretch
CLICK_SPARE = 0.030      # the stretch and its ramps lie wholly inside a pause: from the last word's off + this to the next word's on - this
CLICK_NEAR_FADE = 0.002  # second pass: nearer a word than CLICK_SPARE, a click is still softened, with 2 ms ramps, where the
CLICK_NEAR_SPARE = 0.003 # stretch and its ramps end this far from the word's on (start this far after its off) and the click
CLICK_DIP = 0.010        # stands apart from the word: between them, 2.5 ms frames this long or longer run CLICK_DIP_CLICK_DB under
CLICK_DIP_CLICK_DB, CLICK_DIP_WORD_DB = 20.0, 30.0   # the click and CLICK_DIP_WORD_DB under the word's own peak (its first or
#                          last 0.2 s). The same dip, AUD_GAP_STOP long, before a word spelt with a first p, t or k shows the
#                          click is not its burst (v3 refused anything within 100 ms before such a word)


def click_gain(e, sr=None):
    """the gain of one softened click (an entry of lines.json clicks.done) by sample: CLICK_CUT_DB (or its 'cut_db') over
    t0..t1, raised-cosine ramps of 'fade_ms' (5 ms by default) outside it. tools/vo_ep02_proof.py undoes the same curves."""
    sr = sr or SR; i0, i1 = int(round(e['t0'] * sr)), int(round(e['t1'] * sr)); f = int(round(e.get('fade_ms', 5.0) / 1000 * sr))
    g = 10 ** (-e.get('cut_db', CLICK_CUT_DB) / 20); ramp = g + (1 - g) * 0.5 * (1 + np.cos(np.linspace(0, np.pi, f)))
    out = {i0 - f + k: float(ramp[k]) for k in range(f)}
    out.update({i: g for i in range(i0, i1)}); out.update({i1 + k: float(ramp[::-1][k]) for k in range(f)})
    return out


def soften_clicks(y, words, recs):
    """F6: find short transients in the pauses of vo.wav (between one word's off and the next word's on, holds, head and
    tail included) and soften each where it lies wholly inside the pause: CLICK_SPARE from both words, or nearer with a
    measured dip between (CLICK_NEAR_*, CLICK_DIP); by CLICK_CUT_DB or down to CLICK_TARGET; in place. Returns {'method',
    'done': [...], 'refused': [...]} with each click's times, level, where it is, what was done and why."""
    from scipy.signal import butter, sosfiltfilt
    import warnings
    ms = SR // 1000; n = len(y) // ms
    hp = sosfiltfilt(butter(4, 2000, 'highpass', fs=SR, output='sos'), y)
    lv = lambda x: 20 * np.log10(np.abs(x[:n * ms]).reshape(n, ms).max(1) + 1e-9)   # noqa: E731
    F, Hh = lv(y), lv(hp)
    n2 = int(round(AUD_FINE * SR)); m2 = len(y) // n2                 # 2.5 ms RMS frames, for the dips
    R2 = 10 * np.log10(np.mean(y[:m2 * n2].astype(np.float64).reshape(m2, n2) ** 2, 1) + 1e-18)
    f2 = lambda t: int(np.floor(t / AUD_FINE + 1e-9))                  # noqa: E731

    def med(x, w=61):                                         # the median of the frames around, digital silence left out
        xs = np.where(F < -150, np.nan, x); xp = np.pad(xs, w // 2, constant_values=np.nan); out = np.empty_like(x)
        V = np.lib.stride_tricks.sliding_window_view(xp, w)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            for i in range(0, len(x), 50000): out[i:i + 50000] = np.nanmedian(V[i:i + 50000], axis=1)
        return out
    mF, mH = med(F), med(Hh)
    hit = ((F > mF + CLICK_DB) | (Hh > mH + CLICK_DB)) & (np.maximum(F, Hh) >= CLICK_ABS)
    spoken = [w for w in words if w.get('spoken') is not False]
    line_of = lambda t: next((r['id'] for r in recs if r['file_t0'] - 0.3 <= t <= r['file_t1'] + 0.3), None)   # noqa: E731

    def dip(t_a, t_b, click_db, word_db):
        """the longest run (s) of 2.5 ms frames in t_a..t_b under both the click - CLICK_DIP_CLICK_DB and the word -
        CLICK_DIP_WORD_DB"""
        i, j = f2(t_a), f2(t_b)
        if j <= i: return 0.0
        q = R2[i:j] <= min(click_db - CLICK_DIP_CLICK_DB, word_db - CLICK_DIP_WORD_DB)
        return max((int(e_) - int(s_) for s_, e_ in _runs(q)), default=0) * AUD_FINE
    done, refused = [], []
    G = {}                                                    # sample -> gain: where two stretches meet, the deeper gain
    prev_off, prev_w = 0.0, None                              # holds (a minimum, never a product)
    for w in spoken + [None]:
        a, b = prev_off, (w['on'] if w else len(y) / SR)
        if b - a > 2 * (CLICK_NEAR_SPARE + CLICK_NEAR_FADE + CLICK_PAD):
            k = np.where(hit[int(np.ceil(a * 1000)):int(b * 1000)])[0] + int(np.ceil(a * 1000)); runs = []
            for i in k:
                if runs and i - runs[-1][1] <= 3: runs[-1][1] = i
                else: runs.append([i, i])
            for r0, r1 in runs:
                d1 = r1                                       # the click's own decay
                while d1 + 1 < min(n, int(b * 1000)) and d1 - r1 < CLICK_DECAY * 1000 and max(F[d1 + 1] - mF[d1 + 1], Hh[d1 + 1] - mH[d1 + 1]) >= CLICK_DECAY_DB:
                    d1 += 1
                c0, c1 = r0 / 1000 - CLICK_PAD, (d1 + 1) / 1000 + CLICK_PAD
                pk = float(max(F[r0:r1 + 1].max(), Hh[r0:r1 + 1].max())); over = float(max(np.nanmax((F - mF)[r0:r1 + 1]), np.nanmax((Hh - mH)[r0:r1 + 1])))
                e = {'t0': round(c0, 3), 't1': round(c1, 3), 'peak_dbfs': round(pk, 1), 'over_median_db': round(over, 1),
                     'line': line_of(c0) or 'hold', 'after': prev_w['w'] if prev_w else None, 'before': w['w'] if w else None,
                     'spare_ms': [round((c0 - CLICK_FADE - a) * 1000), round((b - c1 - CLICK_FADE) * 1000)]}
                if (r1 - r0 + 1) / 1000 > CLICK_MAX:
                    e['why'] = f'longer than {CLICK_MAX * 1000:.0f} ms: not a click'; refused.append(e); continue
                cdb = float(R2[f2(r0 / 1000):f2((r1 + 1) / 1000) + 1].max())   # the click's own 2.5 ms level
                near = {}                                     # side -> the dip that sets it apart from the word there
                for side, wd in ((0, prev_w), (1, w)):
                    if wd is None or e['spare_ms'][side] >= CLICK_SPARE * 1000: continue
                    if side == 1:
                        wpk = float(R2[f2(wd['on']):f2(min(wd['off'], wd['on'] + 0.2)) + 1].max()); near[1] = dip((r1 + 1) / 1000, wd['on'], cdb, wpk)
                    else:
                        wpk = float(R2[f2(max(wd['on'], wd['off'] - 0.2)):f2(wd['off']) + 1].max()); near[0] = dip(wd['off'], r0 / 1000, cdb, wpk)
                stop = prev_w and STOP_END.search(re.sub(r"[^a-z]", '', prev_w['w'].lower()))
                rel = stop and (c0 - a < AUD_BURST_GAP or (c0 - a < AUD_CLOSURE + 0.04 and prev_w['off'] - prev_w['t1'] < 0.020))
                bur = w and VOICELESS_START.match(re.sub(r"[^a-z]", '', w['w'].lower())) and b - c1 < AUD_VOT
                if bur:                                       # not its burst if a dip AUD_GAP_STOP long lies between
                    wpk = float(R2[f2(w['on']):f2(min(w['off'], w['on'] + 0.2)) + 1].max())
                    e['dip_to_word_ms'] = round(dip((r1 + 1) / 1000, w['on'], cdb, wpk) * 1000, 1)
                    bur = e['dip_to_word_ms'] < AUD_GAP_STOP * 1000 - 1e-6
                if rel or bur:
                    e['why'] = (f"may be the release of '{e['after']}' ({e['spare_ms'][0]} ms after its off)" if rel
                                else f"may be the burst of '{e['before']}' ({e['spare_ms'][1]} ms before its on, a dip of {e['dip_to_word_ms']} ms between)"); refused.append(e); continue
                fade = CLICK_FADE
                if near:
                    room = [round((c0 - CLICK_NEAR_FADE - a) * 1000, 1), round((b - c1 - CLICK_NEAR_FADE) * 1000, 1)]
                    bad = [s_ for s_ in near if room[s_] < CLICK_NEAR_SPARE * 1000 or near[s_] < CLICK_DIP - 1e-6]
                    e['near'] = {('after_off' if s_ == 0 else 'before_on'): {'dip_ms': round(near[s_] * 1000, 1), 'room_ms': room[s_]} for s_ in near}
                    if bad:
                        s_ = bad[0]
                        e['why'] = ((f"{e['spare_ms'][0]} ms after the off of '{e['after']}'" if s_ == 0 else f"{e['spare_ms'][1]} ms before the on of '{e['before']}'")
                                    + f" (under {CLICK_SPARE * 1000:.0f} ms to spare, and " + (f"only {room[s_]} ms of room for 2 ms ramps" if room[s_] < CLICK_NEAR_SPARE * 1000
                                                                                               else f"no dip of {CLICK_DIP * 1000:.0f} ms between, only {near[s_] * 1000:.1f} ms") + ")")
                        refused.append(e); continue
                    fade = CLICK_NEAR_FADE
                cut = max(CLICK_CUT_DB, min(pk - CLICK_TARGET, over - CLICK_ABOVE))
                cut = round(cut, 2); e['cut_db'] = cut; e['fade_ms'] = round(fade * 1000, 1); e['peak_after_dbfs'] = round(pk - cut, 1)
                for i, gi in click_gain(e).items(): G[i] = min(G.get(i, 1.0), gi)
                done.append(e)
        if w: prev_off, prev_w = max(prev_off, w['off']), w
    if G:
        idx = np.fromiter(G.keys(), int, len(G)); y[idx] *= np.fromiter(G.values(), float, len(G))
    method = (f"1 ms sample peaks of vo.wav, broadband and above 2 kHz (4th-order Butterworth, both ways); a click is a run "
              f"(gaps up to 3 ms joined) of frames {CLICK_DB:.0f} dB over the median of the 61 ms around them (digital silence left out) in either band and at least "
              f"{CLICK_ABS:.0f} dBFS, no longer than {CLICK_MAX * 1000:.0f} ms, inside a pause (a word's off to the next word's on, holds, head and "
              f"tail); softened over the run +- {CLICK_PAD * 1000:.0f} ms and its own decay (1 ms peaks {CLICK_DECAY_DB:.0f} dB over their median, up to "
              f"{CLICK_DECAY * 1000:.0f} ms) by {CLICK_CUT_DB:.0f} dB, or down to a sample peak of {CLICK_TARGET:.0f} dBFS where that is deeper but never under "
              f"its surroundings' median + {CLICK_ABOVE:.0f} dB ('cut_db'), with {CLICK_FADE * 1000:.0f} ms raised-cosine ramps outside it, where all of that "
              f"lies {CLICK_SPARE * 1000:.0f} ms or more from both words; nearer a word, with {CLICK_NEAR_FADE * 1000:.0f} ms ramps ending {CLICK_NEAR_SPARE * 1000:.0f} ms "
              f"or more from it, only where 2.5 ms frames run {CLICK_DIP * 1000:.0f} ms or longer between the click and the word at {CLICK_DIP_CLICK_DB:.0f} dB "
              f"under the click and {CLICK_DIP_WORD_DB:.0f} dB under the word's peak ('near'); not within {AUD_BURST_GAP * 1000:.0f} ms after "
              f"a word spelt with a last stop (a further burst of its release), nor {(AUD_CLOSURE + 0.04) * 1000:.0f} ms after one whose off is not 20 ms or "
              f"more past its t1 (its release, not found), nor {AUD_VOT * 1000:.0f} ms before one spelt with a first p, t or k unless such a dip "
              f"{AUD_GAP_STOP * 1000:.0f} ms or longer lies between (else it may be its burst); times in track seconds")
    return {'method': method, 'done': done, 'refused': refused}


def wpm_of(ws):
    return round(60 * len(ws) / max(ws[-1]['t1'] - ws[0]['t0'], 0.1), 1)


def cmd_assemble():
    import hashlib, soundfile as sf
    a = sys.argv[2:]
    out = os.path.abspath(a[a.index('--out') + 1]) if '--out' in a else VO          # --out DIR: a dry run
    script = vo.load_script(); chk = json.load(open(CHECK)); L = script['lines']
    hold = {h['after']: h for h in script['holds']}; rows = {r['row']: r for r in script['rows']}
    HEAD, TAIL = script['head_s'], script['tail_s']
    picked = {}
    for line in L:
        lid = line['id']; n = PICKS.get(lid, chk['lines'][lid]['pick'])
        seg, tight, gaps, dur, moved, (tw, head) = segment(take_path(lid, n), line['text'], line['kind'], lid, twin=True)
        picked[lid] = (n, seg, tight, gaps, float(np.percentile(vo.env_db(tw, SR), 95)), moved, tw, head)
    # the level is v2's to the bit: measured on the timing twins (the segments as v2 had them)
    ref = float(np.median([q[4] for q in picked.values()]))
    gain = {lid: 10 ** ((ref - q[4]) / 20 * 0.7) for lid, q in picked.items()}     # each line 70 % of the way to the median level
    G = 10 ** (-3.0 / 20) / max(float(np.max(np.abs(q[6]))) * gain[lid] for lid, q in picked.items())   # the peak at -3 dBFS
    A, trims = {}, {}
    for line in L:                                            # the words are timed on the twin, then moved by the head trim
        lid = line['id']; tw, head = picked[lid][6], picked[lid][7]
        seg = (picked[lid][1] * gain[lid] * G).astype(np.float64)
        if lid in LINE_TRIM_DB:
            seg, dip = line_trim(seg, LINE_TRIM_DB[lid]); trims[lid] = dip
        W = E.align(line['text'], (tw * gain[lid] * G).astype(np.float64))
        A[lid] = (seg, [[w, a_ - head / SR, b_ - head / SR] for w, a_, b_ in W])

    def gap_after(i, g):
        a_, b_ = L[i], L[i + 1]
        if a_['id'] in hold: return hold[a_['id']]['s'], 'hold'
        return (g, 'row') if a_['row'] != b_['row'] else (GAP, 'line')

    def starts(g):
        """each line's first-word time and the last word's end, for a between-row gap g"""
        t = HEAD; st = {}
        for i, line in enumerate(L):
            W = A[line['id']][1]; st[line['id']] = t; t += W[-1][2] - W[0][1]
            if i + 1 < len(L): t += gap_after(i, g)[0]
        return st, t
    n_row = sum(1 for i in range(len(L) - 1) if gap_after(i, 0)[1] == 'row')
    n_five = sum(1 for i in range([l['id'] for l in L].index(FIVE[0])) if gap_after(i, 0)[1] == 'row')
    base = starts(0.0); free = (LAST_WORD - base[1]) / n_row
    g = float(min(max(free, ROW_GAP_RANGE[0]), ROW_GAP_RANGE[1])); note = []
    if abs(g - free) > 1e-9:
        note.append(f'the gap that lands the last word on {mmss(LAST_WORD)} would be {free:.3f} s, outside {ROW_GAP_RANGE}: held at {g:.2f}')
    five = base[0][FIVE[0]] + n_five * g
    if not FIVE[1] <= five <= FIVE[2]:                        # the window comes first: move g, inside its range, to meet it
        g2 = float(min(max((min(max(five, FIVE[1] + 0.05), FIVE[2] - 0.05) - base[0][FIVE[0]]) / n_five, ROW_GAP_RANGE[0]), ROW_GAP_RANGE[1]))
        note.append(f'at {g:.3f} s "five minutes" would start at {mmss(five)}; the gap is moved to {g2:.3f} s for its window')
        g = g2
    if '--row-gap' in a:
        g = float(a[a.index('--row-gap') + 1]); note.append(f'the gap was given by hand: {g}')
        assert ROW_GAP_RANGE[0] <= g <= ROW_GAP_RANGE[1], 'the between-row gap must stay in its range'
    g = round(g, 3)                                           # one gap, to the millisecond: every time in the track stays on the
    #                                                           millisecond, and the last word lands within 13 ms of its target (26 gaps)
    pieces, recs, words = [], [], []; prev_end = None
    for i, line in enumerate(L):
        lid = line['id']; seg, W = A[lid]; n, _, tight, gaps, lv, moved = picked[lid][:6]
        gap, kind = (HEAD, 'head') if i == 0 else gap_after(i - 1, g)
        start = (0.0 if i == 0 else prev_end) + gap - W[0][1]
        s0 = int(round(start * SR))
        assert s0 >= 0 and (not pieces or s0 >= pieces[-1][0] + len(pieces[-1][1])), f"{lid}: the gap {gap} s is shorter than the takes' own edges"
        pieces.append((s0, seg)); t0 = s0 / SR
        for j, (w, a_, b_) in enumerate(W):                   # a word ends where the next begins at the latest (the aligner's
            if j + 1 < len(W): b_ = min(b_, W[j + 1][1])      # refine can leave 10 ms of overlap between two words of a line)
            words.append({'w': w, 't0': round(t0 + a_, 3), 't1': round(t0 + b_, 3), 'line': lid, 'row': line['row']})
        c = chk['lines'][lid]; pk = next(t for t in c['takes'] if take_no(t['file']) == n)
        rec = {'id': lid, 'row': line['row'], 'row_scripted': f"{rows[line['row']]['t0']}-{rows[line['row']]['t1']}", 'kind': line['kind'],
               'text': line['text'], 'style': pk.get('style') or line['style'],
               'start': round(t0 + W[0][1], 3), 'end': round(t0 + W[-1][2], 3), 'gap_before_s': round(gap, 3), 'gap_before': kind,
               'words': len(W), 'wpm': round(60 * len(W) / (W[-1][2] - W[0][1]), 1),
               'take': os.path.relpath(take_path(lid, n), EP02),
               'alternates': [os.path.relpath(take_path(lid, k), EP02) for k in range(1, 10) if k != n and os.path.exists(take_path(lid, k))],
               'why': c.get('why', 'best score'), 'flags': pk.get('flags', []), 'f0_median': pk.get('f0_median'),
               'timbre_dist': pk.get('timbre_dist'), 'gain_db': round(float(20 * np.log10(gain[lid] * G)) + LINE_TRIM_DB.get(lid, 0.0), 2),
               'file_t0': round(t0, 3), 'file_t1': round(t0 + len(seg) / SR, 3)}
        if lid in LINE_TRIM_DB: rec['trim_db'] = {'db': LINE_TRIM_DB[lid], 'peak_dip_db': trims[lid], 'why': 'LINE_TRIM_DB'}
        if lid in HEAD_TRIM: rec['head_trim_s'] = {'take_s': HEAD_TRIM[lid], 'samples': picked[lid][7], 'why': 'HEAD_TRIM: a pop in the raw take'}
        elif picked[lid][7] < 0: rec['head_trim_s'] = {'take_s': round(picked[lid][7] / SR, 5), 'samples': picked[lid][7],
                                                        'why': 'TAKE_HEAD_MAX: the take begins in its voice, so the line starts at its first sample'}
        if tight: rec['tightened'] = tight
        if gaps: rec['sentence_gaps'] = gaps
        if abs(moved) > 1e-4: rec['sentence_gaps_moved_s'] = round(moved, 3)
        recs.append(rec); prev_end = t0 + W[-1][2]
    for i, rec in enumerate(recs):                            # the silence after each line, and what it is
        if i + 1 < len(recs):
            s, kind = gap_after(i, g); rec['gap_after_s'] = round(s, 3); rec['gap_after'] = kind
            if kind == 'hold': rec['hold_after'] = {'s': hold[rec['id']]['s'], 'for': hold[rec['id']]['for'],
                                                    'got_s': round(recs[i + 1]['start'] - rec['end'], 3)}
        else:
            rec['gap_after_s'] = TAIL; rec['gap_after'] = 'tail'; rec['hold_after'] = {'s': TAIL, 'for': script['tail_for']}
    N = int(round((prev_end + TAIL) * SR))
    y = np.zeros(N, np.float64)
    for s0, seg in pieces:
        y[s0:s0 + len(seg)] = seg
    fix_words(words, recs)                                    # v3: N19's year, by measurement
    words = audible(y, words, recs)                           # v3: 'on' and 'off' of every word (second pass: X3)
    moved = [{'i': i, 'line': words[i]['line'], 'w': words[i]['w'], 'on_v3_rule': v[0], 'on': words[i]['on'], 'by': v[2]}
             for i, v in sorted(audible.moved_on.items())]
    clicks = soften_clicks(y, words, recs)                    # v3: mouth clicks inside pauses, -12 dB
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, 'vo.wav'), y.astype(np.float32), SR, subtype='PCM_24')
    json.dump(words, open(os.path.join(out, 'words.json'), 'w'), indent=0, ensure_ascii=False)
    rtab = []
    for r in script['rows']:
        ws = [w for w in words if w['row'] == r['row']]; sc = clock(r['t0'])
        rtab.append({'row': r['row'], 'scripted': f"{r['t0']}-{r['t1']}", 'scripted_start': sc, 'start': ws[0]['t0'],
                     'diff_s': round(ws[0]['t0'] - sc, 3), 'end': ws[-1]['t1'], 'words': len(ws),
                     'lines': [x['id'] for x in recs if x['row'] == r['row']]})
    first = next(w for w in words if w['line'] == FIVE[0])
    holds = [{'after': 'head', 'words': '(before the first word)', 's': HEAD, 'got_s': words[0]['t0'], 'for': script['head_for']}]
    holds += [{'after': x['id'], 'words': hold[x['id']]['words'], 's': x['hold_after']['s'], 'got_s': x['hold_after']['got_s'],
               'audible_quiet_s': round(recs[i + 1]['audible_start'] - x['audible_end'], 3),
               'for': x['hold_after']['for']} for i, x in enumerate(recs[:-1]) if x.get('gap_after') == 'hold']
    holds[0]['audible_quiet_s'] = recs[0]['audible_start']
    holds.append({'after': recs[-1]['id'], 'words': '...who hears the next note.', 's': TAIL, 'got_s': round(N / SR - words[-1]['t1'], 3),
                  'audible_quiet_s': round(N / SR - recs[-1]['audible_end'], 3), 'for': script['tail_for']})
    held = [x for x in recs if not pace_free(x['kind'], x['text'])]
    rec = {'file': 'audio/vo/vo.wav', 'sr': SR, 'bits': 24, 'channels': 1, 'duration': round(N / SR, 3), 'voice': vo.VOICE, 'model': vo.MODEL,
           'word_timing': f"CTC forced alignment ({vo.CTC_MODEL}) + energy refine (Ep01's); gaps are speech end to next speech start",
           'head_s': HEAD, 'tail_s': TAIL, 'gap_s': GAP, 'row_gap_s': g, 'row_gap_nominal_s': ROW_GAP, 'row_gap_range_s': list(ROW_GAP_RANGE),
           'row_gaps': n_row, 'row_gap_notes': note, 'sentence_gap_range_s': list(SENT),
           'target_last_word_s': LAST_WORD, 'last_word_end_s': words[-1]['t1'], 'last_word_end': mmss(words[-1]['t1']),
           'five_minutes': {'line': FIVE[0], 'word': first['w'], 't0': first['t0'], 'at': mmss(first['t0']), 'window_s': [FIVE[1], FIVE[2]],
                            'inside': FIVE[1] <= first['t0'] <= FIVE[2]},
           'pace': {'words': len(words), 'wpm_in_line': round(60 * len(words) / sum(x['end'] - x['start'] for x in recs), 1),
                    'wpm_in_line_median': float(np.median([x['wpm'] for x in held])), 'band': list(WPM),
                    'outside_band': [{'id': x['id'], 'kind': x['kind'], 'words': x['words'], 'wpm': x['wpm']} for x in recs if not WPM[0] <= x['wpm'] <= WPM[1]],
                    'how': 'words / (first word start to last word end) of a line; the whole: words / the sum of the lines'},
           'level': {'how': "each line 70 % of the way to the median loud level of the picks; one peak gain, the peak at -3 dBFS; the mix sets the level",
                     'peak_dbfs': round(float(20 * np.log10(np.abs(y).max() + 1e-12)), 2)},
           'holds': holds, 'rows': rtab, 'lines': recs, 'audible': dict(AUDIBLE_HOW, moved_second_pass=moved), 'clicks': clicks, 'word_fix': {k: {'why': v['why'], 'measured_s_after_first_word': v['measured'], 'set': next(r.get('word_fix') for r in recs if r['id'] == k)}
                                                                            for k, v in WORD_FIX.items()},
           'md5_f32': hashlib.md5(y.astype(np.float32).tobytes()).hexdigest()}
    json.dump(rec, open(os.path.join(out, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
    print(f"vo.wav {rec['duration']} s; last word ends {rec['last_word_end']} (target {mmss(LAST_WORD)}); between-row gap {g} s x {n_row}"
          f" (the gap for the target: {free:.3f}); 'five minutes' starts {rec['five_minutes']['at']}; in-line {rec['pace']['wpm_in_line']} wpm", flush=True)
    for nline in note: print('  note:', nline)
    for h in holds: print(f"  hold after {h['after']:5} {h['s']:.2f} s, got {h['got_s']:.3f} (audible quiet {h['audible_quiet_s']:.3f})  {h['words']}")
    print(f"  clicks softened: {len(clicks['done'])}, refused: {len(clicks['refused'])}")
    if '--no-whisper' not in a:
        r = vo.transcribe(vo.load(os.path.join(out, 'vo.wav'), 16000))
        ref_w = [w for l in L for w in norm_words(l['text'])]
        errs, ops = vo.word_errors(ref_w, norm_words(r['text']))
        rec['whisper'] = {'word_errors': errs, 'tokens': len(ref_w), 'words': len(words), 'ops': ops, 'text': r['text'].strip()}
        json.dump(rec, open(os.path.join(out, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
        print('whisper on vo.wav:', errs, 'of', len(words), 'words', ops, flush=True)


# ---------------------------------------------------------------- verify: the acceptance list, on the delivered files alone
def cmd_verify():
    import soundfile as sf
    script = vo.load_script(); J = json.load(open(os.path.join(VO, 'lines.json'))); words = json.load(open(os.path.join(VO, 'words.json')))
    chk = json.load(open(CHECK)); R = chk['ep01_voice']; ok = True

    def say(good, text):
        nonlocal ok; ok &= bool(good); print(('  ok   ' if good else '  FAIL ') + text, flush=True)
    info = sf.info(os.path.join(VO, 'vo.wav')); y, sr = sf.read(os.path.join(VO, 'vo.wav'), dtype='float64')
    say(info.samplerate == 48000 and info.subtype == 'PCM_24' and info.channels == 1, f'vo.wav is {info.samplerate} Hz, {info.subtype}, {info.channels} channel(s), {len(y) / sr:.3f} s')
    toks = [w for l in script['lines'] for w in l['text'].split()]
    say(len(words) == WORDS and [w['w'] for w in words] == toks, f'words.json has {len(words)} words, the script\'s own, in order')
    mute = [w for w in words if w.get('spoken') is False]
    say(all(a['t0'] < a['t1'] or (a.get('spoken') is False and a['t0'] == a['t1']) for a in words)
        and all(a['t1'] <= b['t0'] + 1e-9 for a, b in zip(words, words[1:])),
        f"every word has t0 < t1 (the {len(mute)} not spoken: t0 = t1: {', '.join(w['line'] + ' ' + w['w'] for w in mute) or 'none'}) and none overlaps the next")
    by_line = {}
    for w in words: by_line.setdefault(w['line'], []).append(w)
    # v3: 'on' and 'off', the audible extent (lines.json 'audible' says how they are measured)
    has = all('on' in w and 'off' in w for w in words)
    say(has, "every word has 'on' and 'off'")
    if has:
        sp = lambda ws: [w for w in ws if w.get('spoken') is not False]   # noqa: E731
        order_ok = all(w['on'] <= w['off'] for w in words) and all(a['off'] <= b['on'] + 1e-9 for ws in by_line.values() for a, b in zip(sp(ws), sp(ws)[1:]))
        near = max(max(abs(w['on'] - w['t0']), abs(w['off'] - w['t1'])) for w in words)
        say(order_ok and near <= AUD_REACH + 0.01 and all(w['on'] == w['off'] == w['t0'] for w in mute),
            f"on <= off for every word, a word's off never after the next word's on in its line, none more than {near * 1000:.0f} ms from t0/t1 (reach {AUD_REACH:.2f} s); not spoken: on = off = t0")
        d_on = np.array([w['t0'] - w['on'] for w in sp(words)]) * 1000; d_off = np.array([w['off'] - w['t1'] for w in sp(words)]) * 1000
        print(f"  t0 - on: median {np.median(d_on):.0f} ms, 95th percentile {np.percentile(d_on, 95):.0f}, most {d_on.max():.0f}, least {d_on.min():.0f}; "
              f"off - t1: median {np.median(d_off):.0f} ms, 95th {np.percentile(d_off, 95):.0f}, most {d_off.max():.0f}, least {d_off.min():.0f}")
        say(all('audible_end' in l and 'audible_start' in l for l in J['lines']) and all(abs(l['audible_end'] - by_line[l['id']][-1]['off']) < 1e-9 for l in J['lines']),
            "every line has audible_start and audible_end (its first on, its last off)")
        cd = J.get('clicks', {}).get('done', [])               # second pass: the softened clicks never touch a word
        ov = [(e['t0'], w['line'], w['w']) for e in cd for w in sp(words)
              if e['t0'] - e.get('fade_ms', 5.0) / 1000 < w['off'] and e['t1'] + e.get('fade_ms', 5.0) / 1000 > w['on']]
        if cd:
            say(not ov, f"{len(cd)} softened clicks, each with its ramps outside every spoken word's on..off{': ' + str(ov[:5]) if ov else ''}; "
                        f"cut {min(e.get('cut_db', 12) for e in cd):.1f}-{max(e.get('cut_db', 12) for e in cd):.1f} dB, sample peaks after "
                        f"{min(e.get('peak_after_dbfs', e['peak_dbfs'] - 12) for e in cd):.1f} to {max(e.get('peak_after_dbfs', e['peak_dbfs'] - 12) for e in cd):.1f} dBFS")
    e = vo.env_db(y.astype(np.float32), sr); loud = np.percentile(e[e > -80], 95); on = e > loud - 40      # 10 ms frames within 40 dB of the loud level

    def silence(t_end, t_start):
        """the quiet between two words as the audio has it: last loud frame before the middle, first after"""
        mid = int((t_end + t_start) / 2 / 0.010); a = mid
        while a > 0 and not on[a - 1]: a -= 1
        b = mid
        while b < len(on) and not on[b]: b += 1
        return a * 0.010, b * 0.010
    print('holds (words.json: the next word\'s start minus the last word\'s end; audio: the quiet at -40 dB re the loud level):')
    order = [l['id'] for l in script['lines']]; worst = 0.0
    got = words[0]['t0']
    say(abs(got - script['head_s']) <= HEAD_TOL, f"head {script['head_s']:.2f} s: first word at {got:.3f} (audio: voice from {int(np.argmax(on)) * 0.010:.2f})")
    for h in script['holds']:
        nxt = order[order.index(h['after']) + 1]; t1 = by_line[h['after']][-1]['t1']; t0 = by_line[nxt][0]['t0']
        a_, b_ = silence(t1, t0); worst = max(worst, abs(t0 - t1 - h['s']))
        aq = next((x.get('audible_quiet_s') for x in J.get('holds', []) if x.get('after') == h['after']), None)
        say(abs(t0 - t1 - h['s']) <= HEAD_TOL, f"after {h['after']:5} {h['s']:.2f} s: {t0 - t1:.3f} ({t1:.3f} -> {t0:.3f}; audio quiet {a_:.2f}-{b_:.2f} = {b_ - a_:.2f} s; "
                                                f"off to on {aq} s)  {h['words']}")
    tail = len(y) / sr - words[-1]['t1']; worst = max(worst, abs(tail - script['tail_s']))
    say(abs(tail - script['tail_s']) <= HEAD_TOL, f"tail {script['tail_s']:.2f} s: {tail:.3f} after the last word ({words[-1]['t1']:.3f})")
    print(f'  the worst hold is {worst * 1000:.1f} ms from its figure')
    gl = [(a['line'], b['t0'] - a['t1']) for a, b in zip(words, words[1:]) if a['line'] != b['line']]
    holds = {h['after'] for h in script['holds']}; row_of = {l['id']: l['row'] for l in script['lines']}
    rowg = [d for (lid, d) in gl if lid not in holds and row_of[lid] != row_of[order[order.index(lid) + 1]]]
    lineg = [d for (lid, d) in gl if lid not in holds and row_of[lid] == row_of[order[order.index(lid) + 1]]]
    say(max(abs(d - GAP) for d in lineg) <= HEAD_TOL, f'between lines of a row: {len(lineg)} gaps, {min(lineg):.3f}-{max(lineg):.3f} s (0.55)')
    say(ROW_GAP_RANGE[0] - HEAD_TOL <= min(rowg) and max(rowg) <= ROW_GAP_RANGE[1] + HEAD_TOL, f'between rows: {len(rowg)} gaps, {min(rowg):.3f}-{max(rowg):.3f} s (range 0.85-1.40)')
    sg = [g['now_s'] for l in J['lines'] for g in l.get('sentence_gaps', [])]
    say(min(sg) >= SENT[0] - 1e-6 and max(sg) <= SENT[1] + 1e-6, f'sentence breaks inside takes: {len(sg)}, {min(sg):.2f}-{max(sg):.2f} s (0.45-0.70)')
    last = words[-1]['t1']; five = by_line[FIVE[0]][0]
    print(f"length: the last word ends at {mmss(last)} ({last:.3f} s; the target {mmss(LAST_WORD)}: {last - LAST_WORD:+.2f} s); the file is {len(y) / sr:.3f} s; between-row gap {J['row_gap_s']} s")
    say(FIVE[1] <= five['t0'] <= FIVE[2], f"\"{five['w']} been here for five minutes\" starts at {mmss(five['t0'])} ({five['t0']:.3f} s; window 5:00-5:15)")
    print('rows (scripted start, actual start, difference):')
    for r in script['rows']:
        ws = [w for w in words if w['row'] == r['row']]; sc = clock(r['t0'])
        print(f"  {r['row']:2d} {r['t0']} {mmss(ws[0]['t0'])[:-2]} {ws[0]['t0'] - sc:+6.1f}  {' '.join(w['w'] for w in ws[:4])}")
    print('pace (in-line wpm per line; the band 125-170):')
    out_band = []
    for l in script['lines']:
        ws = by_line[l['id']]; v = 60 * len(ws) / (ws[-1]['t1'] - ws[0]['t0'])
        if not WPM[0] <= v <= WPM[1]: out_band.append((l['id'], l['kind'], len(ws), round(v, 1)))
    tot = 60 * len(words) / sum(by_line[i][-1]['t1'] - by_line[i][0]['t0'] for i in order)
    say(all(k == 'hook' or (k == 'question' and n_ <= SHORT_Q) for _, k, n_, _ in out_band), f'in-line {tot:.1f} wpm over the lines; outside the band: {out_band or "none"}')
    print('voice (each picked take against Ep01\'s limits):')
    bad = []
    for l in J['lines']:
        t = next(t for t in chk['lines'][l['id']]['takes'] if t['file'] == l['take'])
        if t['flags'] or t.get('word_errors'): bad.append((l['id'], take_no(l['take']), t['flags'], t.get('ops')))
    f0 = [next(t for t in chk['lines'][l['id']]['takes'] if t['file'] == l['take'])['f0_median'] for l in J['lines']]
    tb = [next(t for t in chk['lines'][l['id']]['takes'] if t['file'] == l['take'])['timbre_dist'] for l in J['lines']]
    say(not bad, f"picks' pitch {min(f0)}-{max(f0)} Hz (median {np.median(f0):.1f}; limits {R['limits']['pitch_hz']}), timbre up to {max(tb)} dB (limit {R['limits']['timbre_dist_db']}); flagged picks: {bad or 'none'}")
    w = J.get('whisper')
    if w: say(w['word_errors'] == 0, f"Whisper on the whole track: {w['word_errors']} errors of {w['words']} words {w['ops']}")
    if '--rows' in sys.argv:                                  # Whisper again, one script row at a time (no 30 s seams, no long silences)
        x16 = vo.load(os.path.join(VO, 'vo.wav'), 16000); tot_e = 0; res = []
        for r in script['rows']:
            ws = [w_ for w_ in words if w_['row'] == r['row']]
            clip = x16[int(max(0, ws[0]['t0'] - 0.3) * 16000):int((ws[-1]['t1'] + 0.3) * 16000)]
            h = vo.transcribe(clip)['text'].strip(); ref = [t for l in script['lines'] if l['row'] == r['row'] for t in norm_words(l['text'])]
            e_, ops = vo.word_errors(ref, norm_words(h)); tot_e += e_; res.append({'row': r['row'], 'word_errors': e_, 'ops': ops, 'text': h})
            print(f"  row {r['row']:2d} {e_} {ops if e_ else ''} | {h}", flush=True)
        J['whisper_by_row'] = {'word_errors': tot_e, 'rows': res}
        json.dump(J, open(os.path.join(VO, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
        say(tot_e == 0, f'Whisper row by row: {tot_e} errors')
    print('verify:', 'every check passes' if ok else 'SOMETHING FAILS (see above)')


# ---------------------------------------------------------------- v4 (17 December): a CANDIDATE, cut from the v3 track
# No take and no request: v4 is v3's vo.wav cut, reordered and re-spaced (the five reviews' consolidated spec), plus one
# word ("researchers", N20) spliced into the two lines that lose their researchers' names. It reads audio/vo/vo.wav,
# words.json and lines.json (v3) and writes only audio/vo/v4/. Change the tables below and run `v4` again.
V4_DIR = os.path.join(VO, 'v4')
V4_SRC = os.path.join(VO, 'v3')   # where v3 is read from (falls back to audio/vo/ while v3 is still there)
V4_OPEN = ['N02b', 'N03', 'N01a', 'N01b']     # the cold open, reordered; then N04 onwards in script order (N02a dropped)
V4_DROP = {   # line -> its words dropped, exactly as the script has them (a run at the start or the end of the line)
    'N01a': 'Imagine a woman who has spent her entire adult life avoiding singing in public.',
    'N02a': "Sixteen years later, she's recording herself singing in an empty bedroom.",          # the whole line
    'N09a': 'In two thousand, Ann Hackmann, David Clark and Freda McManus',                       # names
    'N10a': 'Think about that.',
    'N12a': 'That way of thinking is called teleology.',
    'N13': "Let's see if I can get this little machine to work for you.",
    'N19': 'Peter Lovibond, Christopher Mitchell, Erin Minard, Alison Brady and Ross Menzies tested that question in two thousand and nine.',
    'N26': 'As Stefan Hofmann and Aleena Hay point out,',                                         # names
    'N28a': 'For a study published in twenty fourteen, Alison Wood Brooks',                      # names
    'N29': 'There was no clear difference in reported anxiety between the groups.',
}
V4_NAMES = ('N09a', 'N19', 'N26', 'N28a')      # the roll calls (for the accounting only)
V4_SPLICE = {'N09a': 'interviewed', 'N28a': 'asked'}     # "Researchers" goes in before this word
V4_SPLICE_SRC = {'line': 'N20', 'w': 'researchers', 'as': 'Researchers', 'take': 'audio/vo/takes/N20_t1.wav',
                 'v3_s': (0.0, 262.930),      # start: N20's "researchers" t0 (set below); end: in the /k/ closure before "quietly"
                 'fade_in_s': 0.006,          # it starts in voice ("the" runs into it): a short ramp, the one join not in silence
                 'fade_out_s': 0.010, 'gain_db': 1.0, 'pitch_st': 0.0}   # "a little lift": +1 dB. Not in pitch: the word is
#   already at the narrator's sentence-start pitch (120 Hz; "In" 114, "For" 126, "As" 115), and +0.5 st (by resampling)
#   tipped N09a's line median (pyin, bimodal there) from 100.9 to 115.3 Hz, over Ep01's 102.1 Hz limit.
V4_HEAD = 3.8         # before the first word: v3's 3.80 s after N02a, where the adult's sung attempt and the laugh play (the coordinator)
V4_TAIL = 1.5         # after the last word, as v3 (the final take is the director's: 1.6 s after the last word, V4_FINAL_TAKE)
V4_FINAL_TAKE = 1.6
V4_ROW = 0.50         # between rows, and any gap of 0.8 s or more that the table does not list (C)
V4_LINE = 0.45        # between two lines of one row, where v3 had under 0.8 s (0.55) and the table does not list it (the brief)
V4_SPLICE_GAP = 0.12  # "Researchers" t1 to the next word's t0 (about 0.10 s off to on)
V4_GAPS = {           # the gap after a kept word, by that word's v3 end (t1, the gap's start in v3): seconds, or None = as v3
    12.08: None,      # young Nora's sung hold, before "Someone laughed." (3.80)
    70.79: None,      # "Listen carefully." (the playback, 3.00)
    426.15: None,     # the knock (1.10)
    453.74: None,     # N34 "line," / "her" inside the sentence (0.89)
    456.48: None,     # "asleep." (1.80)
    196.35: 3.0,      # the sing-along after N13 (v3 4.80)
    55.52: 2.0, 303.27: 1.4, 152.43: 1.0, 413.10: 1.0, 380.16: 0.6,
    16.67: 0.8, 32.92: 0.8, 40.89: 0.8, 166.32: 0.8, 202.71: 0.8, 238.98: 0.8, 310.81: 0.8, 398.45: 0.8, 406.55: 0.8, 431.76: 0.8,
    86.34: 0.5, 103.50: 0.5, 117.54: 0.5, 137.40: 0.5, 184.15: 0.5, 220.09: 0.5, 230.80: 0.5, 246.23: 0.5, 259.94: 0.5,
    270.91: 0.5, 284.53: 0.5, 296.62: 0.5, 328.55: 0.5, 340.61: 0.5, 353.01: 0.5, 359.60: 0.5, 384.34: 0.5, 428.57: 0.5,
    445.90: 0.5, 470.92: 0.5,
    9.08: 0.35, 37.47: 0.35, 144.27: 0.35, 48.46: 0.35,      # pauses inside a sentence (inside the take)
}   # 23.19 (after N02a, the adult's sung attempt) is the head now (V4_HEAD). Sentence breaks inside a take not listed: as v3.
V4_CLEAR = 0.020      # a cut, with its fade, stays this far from any kept word's on/off (and any dropped word's)
V4_FADE = 0.010       # raised-cosine ramps where a cut lands in room tone (not where it lands in v3's digital zero)
V4_KEEP = 0.020       # a cut inside a take keeps this much quiet beyond the clearance and the ramp, then the quietest spot near it


def _v4_rule(t1):
    k = next((k for k in V4_GAPS if abs(k - t1) < 0.006), None)
    return (k, V4_GAPS[k]) if k is not None else (None, None)


def cmd_v4():
    import soundfile as sf, hashlib
    from fractions import Fraction
    from scipy.signal import resample_poly
    args = sys.argv[2:]
    out = os.path.abspath(args[args.index('--out') + 1]) if '--out' in args else V4_DIR
    SRC = V4_SRC if os.path.isdir(V4_SRC) else VO             # v3: audio/vo/v3/ since the coordinator promoted v4 to audio/vo/
    J = json.load(open(os.path.join(SRC, 'lines.json'))); W3 = json.load(open(os.path.join(SRC, 'words.json')))
    assert 'file_t0' in J['lines'][0] and len(W3) == WORDS, f'{SRC} does not hold v3'
    y, sr = sf.read(os.path.join(SRC, 'vo.wav'), dtype='float32'); assert sr == SR
    SRC_REL = os.path.relpath(SRC, EP02)
    V3_DUR = len(y) / SR
    L3 = {l['id']: l for l in J['lines']}; ids = [l['id'] for l in J['lines']]
    byl = {}
    for i, w in enumerate(W3):
        byl.setdefault(w['line'], []).append(dict(w, i=i, k=len(byl.get(w['line'], [])), src='v3'))
    order = V4_OPEN + ids[ids.index('N04'):]
    gone = [l for l in ids if l not in order]
    fl = lambda t: round(np.floor(t * 1000 + 1e-6) / 1000, 3)    # noqa: E731
    ce = lambda t: round(np.ceil(t * 1000 - 1e-6) / 1000, 3)     # noqa: E731

    def db(arr, t0, t1):
        a, b = max(int(round(t0 * SR)), 0), max(int(round(t1 * SR)), 0); s = arr[a:b]
        return -200.0 if not len(s) or not np.any(s) else float(20 * np.log10(np.sqrt(np.mean(np.asarray(s, np.float64) ** 2))))

    # the splice: N20's "researchers" from the v3 track (N20 t1 at its v3 gain), +1 dB, +0.5 st by resampling
    S = V4_SPLICE_SRC; sw3 = next(w for w in byl[S['line']] if w['w'] == S['w'])
    s0 = int(round(sw3['t0'] * SR)); s1 = int(round(S['v3_s'][1] * SR))
    zc = np.where(np.diff(np.signbit(y[s0 - 48:s0 + 48])))[0]                   # the zero crossing nearest t0 (within 1 ms)
    if len(zc): s0 = s0 - 48 + int(zc[np.argmin(np.abs(zc - 48))]) + 1
    x = y[s0:s1].astype(np.float64) * 10 ** (S['gain_db'] / 20)
    fi, fo = int(S['fade_in_s'] * SR), int(S['fade_out_s'] * SR)
    x[:fi] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi); x[-fo:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, fo + 1) / fo)
    r = Fraction(2 ** (S['pitch_st'] / 12)).limit_denominator(64)                # 35/34
    x = resample_poly(x, r.denominator, r.numerator); x = x[:len(x) // 48 * 48]   # whole milliseconds
    sc = r.denominator / r.numerator; loc = lambda t: round(max(t - s0 / SR, 0.0) * sc, 3)   # noqa: E731
    spl_src = {'v3_s0': round(s0 / SR, 5), 'v3_s1': round(s1 / SR, 5)}

    def spliced(lid):
        w = {'w': S['as'], 't0': loc(sw3['t0']), 't1': loc(sw3['t1']), 'on': loc(sw3['on']), 'off': loc(sw3['off']),
             'line': lid, 'row': L3[lid]['row'], 'src': 'splice', 'from': dict(line=S['line'], w=S['w'], k=sw3['k'], t0=sw3['t0'], t1=sw3['t1'])}
        return {'src': 'splice', 'arr': x, 'words': [w], 'lo': 0.0, 'hi': len(x) / SR, 'lo_nat': True, 'hi_nat': True, 'line': lid}

    # the runs: stretches of one source kept whole, in v4 order
    runs, drops = [], {}
    for lid in order:
        ws, L = byl[lid], L3[lid]; parts = [[ws, L['file_t0'], True, L['file_t1'], True]]
        if lid in V4_DROP:
            tok = V4_DROP[lid].split(); n = len(tok)
            i0 = next(i for i in range(len(ws) - n + 1) if [w['w'] for w in ws[i:i + n]] == tok)
            d = ws[i0:i0 + n]; drops[lid] = d; parts = []
            if i0: parts.append([ws[:i0], L['file_t0'], True, d[0]['on'] - V4_CLEAR, False])
            if i0 + n < len(ws): parts.append([ws[i0 + n:], d[-1]['off'] + V4_CLEAR, False, L['file_t1'], True])
        for p in parts:                                        # split at a listed pause inside the take
            cur = dict(src='v3', arr=y, words=[p[0][0]], lo=p[1], lo_nat=p[2], line=lid)
            for a_, b_ in zip(p[0], p[0][1:]):
                if _v4_rule(a_['t1'])[0] is not None:
                    cur.update(hi=b_['on'] - V4_CLEAR, hi_nat=False); runs.append(cur)
                    cur = dict(src='v3', arr=y, words=[b_], lo=a_['off'] + V4_CLEAR, lo_nat=False, line=lid)
                else:
                    cur['words'].append(b_)
            cur.update(hi=p[3], hi_nat=p[4])
            if lid in V4_SPLICE and cur['words'][0]['w'] == V4_SPLICE[lid]: runs.append(spliced(lid))
            runs.append(cur)
    for lid in gone:
        assert V4_DROP.get(lid, '').split() == [w['w'] for w in byl[lid]], f'{lid} is left out of the order but not dropped whole'
        drops[lid] = byl[lid]

    def end_of(run, L):
        a_min = ce(L['off'] + V4_CLEAR + V4_FADE)
        if run['hi_nat']: return ce(run['hi']), a_min, True
        hi = fl(run['hi']); a = min(hi, round(a_min + V4_KEEP, 3))
        c = [round(t, 3) for t in np.arange(max(a_min, a - 0.015), min(hi, a + 0.015) + 1e-9, 0.001)]
        return min(c, key=lambda t: db(run['arr'], t - V4_FADE, t)), a_min, False

    def start_of(run, R):
        b_max = fl(R['on'] - V4_CLEAR - V4_FADE)
        if run['lo_nat']: return fl(run['lo']), b_max, True
        lo = ce(run['lo']); b = max(lo, round(b_max - V4_KEEP, 3))
        c = [round(t, 3) for t in np.arange(max(lo, b - 0.015), min(b_max, b + 0.015) + 1e-9, 0.001)]
        return min(c, key=lambda t: db(run['arr'], t, t + V4_FADE)), b_max, False

    def target(L, R, rl, rr):
        if L['src'] == 'splice': return V4_SPLICE_GAP, 'splice', None, None
        k, v = _v4_rule(L['t1']); nxt = W3[L['i'] + 1] if L['i'] + 1 < len(W3) else None
        g3 = round(nxt['t0'] - L['t1'], 3) if nxt else None
        if k is not None: return (g3 if v is None else v), ('keep' if v is None else 'table'), k, g3
        if rl['line'] == rr['line']: raise SystemExit(f"a split inside {rl['line']} with no table entry")
        same_row = L3[rl['line']]['row'] == L3[rr['line']]['row']
        return (V4_LINE, 'default: lines of one row', None, g3) if same_row else (V4_ROW, 'default: between rows', None, g3)

    A_, B_, Z, joins = [None] * len(runs), [None] * len(runs), [0.0] * len(runs), []
    B_[0] = fl(runs[0]['lo']); head_z = round(V4_HEAD - (runs[0]['words'][0]['t0'] - B_[0]), 3)
    nat = {}
    for i in range(len(runs) - 1):
        rl, rr = runs[i], runs[i + 1]; L, R = rl['words'][-1], rr['words'][0]
        G, how, key, g3 = target(L, R, rl, rr)
        a, a_min, an = end_of(rl, L); b, b_max, bn = start_of(rr, R)
        z = round(G - (a - L['t1']) - (R['t0'] - b), 3); short = 0.0
        if z < 0:                                              # the takes' own tails and heads are longer than the gap: trim
            need = -z; da = min(need, max(0.0, a - a_min)); a = round(a - da, 3); need -= da; an = an and da == 0
            dbb = min(need, max(0.0, b_max - b)); b = round(b + dbb, 3); need -= dbb; bn = bn and dbb == 0
            short = round(need, 3); z = 0.0 if need > 1e-9 else round(G - (a - L['t1']) - (R['t0'] - b), 3)
        if rl['arr'] is rr['arr'] and rl['src'] == 'v3' and rr['src'] == 'v3' and rl['line'] == rr['line']: assert a <= b, (L, R)
        A_[i], B_[i + 1], Z[i] = a, b, z; nat[(i, 'out')] = an; nat[(i + 1, 'in')] = bn
        joins.append({'after': {'line': L['line'], 'w': L['w'], 'src': L['src']}, 'before': {'line': R['line'], 'w': R['w'], 'src': R['src']},
                      'v3_after_t1': L['t1'] if L['src'] == 'v3' else None, 'table_key': key, 'rule': how, 'target_s': G,
                      'v3_gap_s': g3 if L['src'] == 'v3' and R['src'] == 'v3' and R['i'] == L['i'] + 1 else None,
                      'v3_next_word_t0': W3[L['i'] + 1]['t0'] if L['src'] == 'v3' and L['i'] + 1 < len(W3) else None,
                      'left_end_src_s': a, 'right_start_src_s': b, 'zeros_s': z, 'not_reached_by_s': short,
                      'left_end': 'line end (v3 digital zero)' if an else 'cut, ramp out', 'right_start': 'line start (v3 digital zero)' if bn else 'cut, ramp in'})
    A_[-1] = ce(runs[-1]['hi']); nat[(len(runs) - 1, 'out')] = True; nat[(0, 'in')] = True
    tail_z = round(V4_TAIL - (A_[-1] - runs[-1]['words'][-1]['t1']), 3)

    # assemble
    pieces, words, edits = [np.zeros(int(round(head_z * SR)))], [], []
    cur = len(pieces[0]); edits.append({'kind': 'silence', 'v4_t0': 0.0, 'v4_t1': round(cur / SR, 3), 'what': 'head (digital zero)'})
    for i, run in enumerate(runs):
        bs, as_ = int(round(B_[i] * SR)), int(round(A_[i] * SR)); seg = np.asarray(run['arr'][bs:as_], np.float64).copy()
        n = int(V4_FADE * SR); fin = fout = 0
        if not nat[(i, 'in')] and np.any(seg[:n]): seg[:n] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(n) / n); fin = 10
        if not nat[(i, 'out')] and np.any(seg[-n:]): seg[-n:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, n + 1) / n); fout = 10
        v0 = cur / SR
        for w in run['words']:
            nw = {'w': w['w'], 't0': round(v0 + w['t0'] - B_[i], 3), 't1': round(v0 + w['t1'] - B_[i], 3), 'line': w['line'], 'row': w['row'],
                  'on': round(v0 + w['on'] - B_[i], 3), 'off': round(v0 + w['off'] - B_[i], 3)}
            if w['src'] == 'splice': nw['spliced'] = f"{S['line']} '{S['w']}' {w['from']['t0']:.3f}-{w['from']['t1']:.3f} s of v3, +{S['gain_db']:g} dB, +{S['pitch_st']:g} st"
            words.append((nw, w))
        e = {'kind': 'v3' if run['src'] == 'v3' else 'splice', 'line': run['line'], 'v4_t0': round(v0, 3), 'v4_t1': round(v0 + len(seg) / SR, 3),
             'source': f'{SRC_REL}/vo.wav (v3)', 'src_t0': B_[i], 'src_t1': A_[i], 'fade_in_ms': fin, 'fade_out_ms': fout,
             'words': f"{run['words'][0]['w']} ... {run['words'][-1]['w']}" if len(run['words']) > 1 else run['words'][0]['w']}
        if run['src'] == 'splice':
            e.update(src_t0=spl_src['v3_s0'], src_t1=spl_src['v3_s1'], source_line=S['line'], source_take=S['take'], gain_db=S['gain_db'],
                     pitch_st=round(12 * np.log2(float(r)), 3), resample=f'{r.denominator}/{r.numerator} (played at 48 kHz: pitch x{float(r):.4f}, length x{sc:.4f})',
                     fade_in_ms=S['fade_in_s'] * 1000, fade_out_ms=S['fade_out_s'] * 1000,
                     note="the source's start is a word boundary inside N20's phrase 'the researchers' (voiced): the one join not in silence")
        else:
            e['map'] = f"v4 = v3 + {round(v0 - B_[i], 3):+.3f} s"
        edits.append(e); pieces.append(seg); cur += len(seg)
        zz = Z[i] if i + 1 < len(runs) else tail_z
        zs = np.zeros(int(round(zz * SR))); pieces.append(zs)
        edits.append({'kind': 'silence', 'v4_t0': round(cur / SR, 3), 'v4_t1': round((cur + len(zs)) / SR, 3),
                      'what': 'tail (digital zero)' if i + 1 == len(runs) else 'digital zero between the joined stretches'})
        cur += len(zs)
    yv = np.concatenate(pieces); patches = []
    if os.path.exists(V4_FOUR['take']):                      # "four" over "five" in N23b (the coordinator, 17 December)
        yv, info = v4_four_patch(yv, words); patches.append(info)
    W4 = [w for w, _ in words]
    for a_, b_ in zip(W4, W4[1:]): assert a_['t1'] <= b_['t0'] + 1e-9 and a_['on'] <= a_['off'], (a_, b_)
    k4 = {}
    for nw, w in words: nw_k = k4.setdefault(nw['line'], 0); k4[nw['line']] += 1; w['k4'] = nw_k
    # every join: its gap as heard, and its clearance from the words (verified)
    wi = {id(w): j for j, (_, w) in enumerate(words)}
    for jn, i in zip(joins, range(len(runs) - 1)):
        Lw, Rw = runs[i]['words'][-1], runs[i + 1]['words'][0]; L4, R4 = W4[wi[id(Lw)]], W4[wi[id(Rw)]]
        jn.update(v4_after_t1=L4['t1'], v4_before_t0=R4['t0'], got_s=round(R4['t0'] - L4['t1'], 3), audible_quiet_s=round(R4['on'] - L4['off'], 3),
                  clear_left_ms=None if nat[(i, 'out')] else round((A_[i] - V4_FADE - Lw['off']) * 1000),
                  clear_right_ms=None if nat[(i + 1, 'in')] else round((Rw['on'] - B_[i + 1] - V4_FADE) * 1000))
        for c in ('clear_left_ms', 'clear_right_ms'):
            assert jn[c] is None or jn[c] >= V4_CLEAR * 1000 - 0.5, jn
    # the v3 audio not used: every cut, and what it held
    used = sorted((B_[i], A_[i]) for i, r_ in enumerate(runs) if r_['src'] == 'v3'); cuts, t = [], 0.0
    for b_, a_ in used + [(V3_DUR, V3_DUR)]:
        if b_ - t > 0.0005:
            gone_w = [w for w in W3 if w['t0'] >= t - 1e-9 and w['t1'] <= b_ + 1e-9]
            cuts.append({'v3_t0': round(t, 3), 'v3_t1': round(b_, 3), 's': round(b_ - t, 3),
                         'words': ' '.join(w['w'] for w in gone_w) or None, 'lines': sorted({w['line'] for w in gone_w}) or None})
        t = max(t, a_)
    kept = {w['i'] for _, w in words if w['src'] == 'v3'}
    removed = [{'line': w['line'], 'k_v3': next(x['k'] for x in byl[w['line']] if x['i'] == i), 'w': w['w'], 'v3_t0': w['t0'], 'v3_t1': w['t1']}
               for i, w in enumerate(W3) if i not in kept]
    os.makedirs(out, exist_ok=True)
    sf.write(os.path.join(out, 'vo.wav'), yv.astype(np.float32), SR, subtype='PCM_24')
    json.dump(W4, open(os.path.join(out, 'words.json'), 'w'), indent=0, ensure_ascii=False)
    # the accounting
    def drop_saving(lid):
        d = drops[lid]; i0, i1 = d[0]['i'], d[-1]['i']
        gl = d[0]['t0'] - W3[i0 - 1]['t1'] if i0 else 0.0; gr = W3[i1 + 1]['t0'] - d[-1]['t1'] if i1 + 1 < len(W3) else 0.0
        s = d[-1]['t1'] - d[0]['t0'] + min(gl, gr)
        if lid in V4_SPLICE: s -= (loc(sw3['t1']) - loc(sw3['t0'])) + V4_SPLICE_GAP
        return round(s, 3)
    sav = {lid: drop_saving(lid) for lid in drops}
    total = round(V3_DUR - len(yv) / SR, 3); names = round(sum(sav[l] for l in V4_NAMES), 3); other = round(sum(v for l, v in sav.items() if l not in V4_NAMES), 3)
    # lines
    recs = []
    for o, lid in enumerate(order):
        ws = [w for w in W4 if w['line'] == lid]; L = L3[lid]
        text = ' '.join(w['w'] for w in ws); text = text[0].upper() + text[1:]
        rec = {'id': lid, 'order': o + 1, 'row': L['row'], 'kind': L['kind'], 'text': text, 'text_v3': L['text'],
               'start': ws[0]['t0'], 'end': ws[-1]['t1'], 'audible_start': ws[0]['on'], 'audible_end': ws[-1]['off'], 'words': len(ws),
               'wpm': round(60 * len(ws) / (ws[-1]['t1'] - ws[0]['t0']), 1), 'take': L['take'], 'v3_start': L['start'], 'v3_end': L['end']}
        if lid in drops: rec['dropped'] = V4_DROP[lid]
        if lid in V4_SPLICE: rec['spliced'] = {'w': S['as'], 'before': V4_SPLICE[lid], 'from': f"{S['line']} ({S['take']}), v3 {spl_src['v3_s0']:.3f}-{spl_src['v3_s1']:.3f} s"}
        recs.append(rec)
    for o, rec in enumerate(recs):
        if o + 1 < len(recs):
            jn = next(j for j in joins if j['after']['line'] == rec['id'] and j['before']['line'] == recs[o + 1]['id'] and j['after']['w'] == [w for w in W4 if w['line'] == rec['id']][-1]['w'])
            rec.update(gap_after_s=jn['got_s'], gap_after=jn['rule'], gap_after_key=jn['table_key'], audible_quiet_after_s=jn['audible_quiet_s'])
        else:
            rec.update(gap_after_s=V4_TAIL, gap_after='tail')
    last = W4[-1]['t1']
    rec = {'status': 'v4 (17 December), accepted by the coordinator: built in audio/vo/v4/ from v3 (audio/vo/v3/); the coordinator copies it to audio/vo/; src/ untouched here',
           'file': 'audio/vo/v4/vo.wav', 'sr': SR, 'bits': 24, 'channels': 1, 'duration': round(len(yv) / SR, 3),
           'v3_duration': round(V3_DUR, 3), 'saved_s': total, 'order': order, 'dropped_lines': gone,
           'head_s': V4_HEAD, 'tail_s': V4_TAIL, 'last_word_end_s': last, 'last_word_end': mmss(last),
           'final_take_t0_s': round(last + V4_FINAL_TAKE, 3),
           'final_take_note': f'the final take starts {V4_FINAL_TAKE} s after the last word (the spec); src/ (EP.take) still says 08:07.0 or 1.6 s after the last word, whichever is later, and was not changed',
           'words': len(W4), 'gap_table': {'after_v3_t1': {f'{k:.2f}': v for k, v in sorted(V4_GAPS.items())}, 'head_s': V4_HEAD, 'tail_s': V4_TAIL,
                                           'row_default_s': V4_ROW, 'line_in_row_default_s': V4_LINE, 'splice_gap_s': V4_SPLICE_GAP,
                                           'how': 'gaps are word to word (t1 to the next t0), as v3; None = as v3; sentence breaks inside a take not listed are as v3'},
           'accounting_s': {'total': total, 'names': names, 'names_by_line': {l: sav[l] for l in V4_NAMES}, 'other_deletions': other,
                            'other_by_line': {l: v for l, v in sav.items() if l not in V4_NAMES}, 'gaps_and_head': round(total - names - other, 3),
                            'how': "a deletion saves its words (first t0 to last t1) and the shorter of the two gaps beside them, less the spliced word and its gap; the rest is the gap table, with the head's change from v3's 1.0 s included (" + f"{V4_HEAD - 1.0:+.1f} s)"},
           'peak_dbfs': round(float(20 * np.log10(np.abs(yv).max())), 2), 'patches': patches, 'lines': recs,
           'md5_f32': hashlib.md5(yv.astype(np.float32).tobytes()).hexdigest()}
    n23 = next(x for x in recs if x['id'] == FIVE[0]); says = 'four minutes' if 'four minutes' in n23['text'] else 'five minutes'
    rec['five_minutes'] = {'line': FIVE[0], 'word': "You've", 't0': n23['start'], 'at': mmss(n23['start']), 'says': says,
                           'note': ("the claim now matches its time: the line starts at " + mmss(n23['start']) + ", so it says 'four minutes' ('five' "
                                    "replaced from a new take, `patches`)") if says == 'four minutes' else "the line says 'five minutes' but starts at " + mmss(n23['start'])}
    # the splice: voice against Ep01's limits (check.json), level and pitch against its neighbours
    chk = json.load(open(CHECK)); R = chk['ep01_voice']; spl = {}
    import librosa
    for lid in V4_SPLICE:
        ws = [w for w in W4 if w['line'] == lid]; a_, b_ = max(ws[0]['on'] - 0.05, 0), ws[-1]['off'] + 0.05
        clip = yv[int(a_ * SR):int(b_ * SR)].astype(np.float32); tmp = os.path.join(out, f'_check_{lid}.wav'); sf.write(tmp, clip, SR, subtype='PCM_24')
        f0, spread = vo.pitch_median(librosa.resample(clip, orig_sr=SR, target_sr=24000), 24000)
        tim = round(float(np.sqrt(np.mean((E.timbre(tmp) - np.array(R['timbre_db'])) ** 2))), 2); os.remove(tmp)

        def wf(w):
            s_ = yv[int(w['on'] * SR):int(w['off'] * SR)].astype(np.float32); e_ = vo.env_db(s_, SR)
            f, v, _ = librosa.pyin(librosa.resample(s_, orig_sr=SR, target_sr=16000), fmin=60, fmax=250, sr=16000, frame_length=1024, hop_length=80)
            f = f[v & np.isfinite(f)]
            return {'w': w['w'], 'f0_median': round(float(np.median(f)), 1) if len(f) else None, 'level_p95_db': round(float(np.percentile(e_, 95)), 1)}
        lv = [wf(w) for w in ws[:3]]
        spl[lid] = {'line_f0_median': round(f0, 1), 'line_timbre_dist_db': tim, 'limits': R['limits'],
                    'inside_limits': R['limits']['pitch_hz'][0] <= f0 <= R['limits']['pitch_hz'][1] and tim <= R['limits']['timbre_dist_db'],
                    'v3_take': {'f0_median': L3[lid]['f0_median'], 'timbre_dist': L3[lid]['timbre_dist']}, 'first_words': lv}
    rec['splice'] = {'how': f"N20's 'researchers' (v3 {spl_src['v3_s0']:.3f}-{spl_src['v3_s1']:.3f} s; take {S['take']}), +{S['gain_db']:g} dB, "
                            f"+{S['pitch_st']:g} st by resampling ({r.denominator}/{r.numerator}), ramps {S['fade_in_s'] * 1000:g}/{S['fade_out_s'] * 1000:g} ms; the same audio in both lines",
                     'checks': spl}
    print(f"v4 vo.wav {rec['duration']} s (v3 {V3_DUR:.3f}, saved {total} s); last word {mmss(last)} ({last}); final take at {rec['final_take_t0_s']}; peak {rec['peak_dbfs']} dBFS")
    print(f"  saved: names {names} s {rec['accounting_s']['names_by_line']}; other deletions {other} s; gap table and head {rec['accounting_s']['gaps_and_head']} s")
    for jn in joins:
        if jn['not_reached_by_s']: print('  NOT REACHED:', jn)
    for lid, c in spl.items(): print(f"  splice {lid}: line f0 {c['line_f0_median']} Hz, timbre {c['line_timbre_dist_db']} dB, inside limits {c['inside_limits']}; {c['first_words']}")
    if '--no-whisper' not in args:
        ref = [t for x in recs for t in norm_words(x['text'])]
        r_ = vo.transcribe(vo.load(os.path.join(out, 'vo.wav'), 16000)); errs, ops = vo.word_errors(ref, norm_words(r_['text']))
        rec['whisper'] = {'word_errors': errs, 'words': len(ref), 'ops': ops, 'text': r_['text'].strip()}
        print('whisper on v4 vo.wav:', errs, 'of', len(ref), ops, flush=True)
        x16 = vo.load(os.path.join(out, 'vo.wav'), 16000); by = []
        for x_ in recs:
            if x_['id'] not in V4_SPLICE and x_['id'] not in drops and not any(p_['line'] == x_['id'] for p_ in patches): continue
            h = vo.transcribe(x16[int(max(0, x_['start'] - 0.3) * 16000):int((x_['end'] + 0.3) * 16000)])['text'].strip()
            e_, o_ = vo.word_errors(norm_words(x_['text']), norm_words(h)); by.append({'line': x_['id'], 'word_errors': e_, 'ops': o_, 'text': h})
            print(f"  {x_['id']:5} {e_} {o_ if e_ else ''} | {h}", flush=True)
        rec['whisper_cut_lines'] = by
    json.dump(rec, open(os.path.join(out, 'lines.json'), 'w'), indent=1, ensure_ascii=False)
    el = {'status': rec['status'], 'source': f'{SRC_REL}/vo.wav, words.json, lines.json (v3, 486.512 s)', 'target': 'audio/vo/v4/vo.wav',
          'how_to_map': "a v3 time inside a 'v3' piece maps to v4 = v4_t0 + (t - src_t0) (its 'map'); a v3 time inside a cut has no v4 time. "
                        "Beats hung on words: 'words' gives every kept word's v3 and v4 times and its index in its line (k), before and after",
          'order': order, 'pieces': edits, 'patches': patches, 'joins': joins, 'cuts_v3': cuts,
          'words': [{'line': nw['line'], 'w': nw['w'], 'k_v4': w['k4'], 'k_v3': w.get('k') if w['src'] == 'v3' else None,
                     'v3': {k: w[k] for k in ('t0', 't1', 'on', 'off')} if w['src'] == 'v3' else None,
                     'v4': {k: nw[k] for k in ('t0', 't1', 'on', 'off')}, **({'spliced': nw['spliced']} if 'spliced' in nw else {}),
                     **({'replaces': w['w']} if w['src'] == 'v3' and w['w'] != nw['w'] else {})} for nw, w in words],
          'removed_words': removed}
    json.dump(el, open(os.path.join(out, 'edit_list.json'), 'w'), indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- v4: "four minutes" (N23b), the coordinator's job of 17 December
# "You've been here for five minutes" plays at 4:09.7 in v4, so "five" becomes "four", cut from a new take of the
# sentence on the same model, voice and style as N23b t2 (the request body is vo.speak_one's). At most V4_FOUR_MAX
# requests, authorised on their own, outside the 183-request budget. Takes and their ledger go to audio/vo/v4/takes/
# (never audio/vo/takes/): a 'sent' line before each request, its result after; any failure stops the run.
V4_FOUR_DIR = os.path.join(V4_DIR, 'takes')
V4_FOUR_LEDGER = os.path.join(V4_FOUR_DIR, 'requests.jsonl')
V4_FOUR_MAX = 3
V4_FOUR_TEXT = "You've been here for four minutes."
V4_FOUR_LIKE = ('N23b', 2)       # the take whose model, voice and style are matched


V4_FOUR = {   # how "four" goes in over "five" (N23b); applied by `v4` whenever the take is on disk
    'take': os.path.join(V4_FOUR_DIR, 'N23b_four_t1.wav'), 'line': 'N23b', 'replace': 'five', 'as': 'four',
    'dip_v4': (0.140, 0.181),     # the join, searched after "five"'s on (v4 251.337-251.378 s): the quiet between its /f/ and
    'dip_take': (1.110, 1.138),   # its voice; and in the take (s) between the /f/ of "four" and its voice. v4's /f/ is kept
    'xfade_s': 0.010,             # raised-cosine crossfades at both joins
    'level': 'five',              # the take's vowel is set to "five"'s vowel RMS (so it keeps five's place between "for",
}   # 0.5 dB louder, and "minutes", 5.9 dB quieter); no pitch change: 91 Hz modal, at Ep01's median 92.1 (v4's "five" is creak)


def v4_four_patch(yv, words):
    """put "four" in over "five" in N23b: the take's voiced part, from the dip before its vowel to "minutes"'s on; every
    other word keeps its time to the sample. Returns the new track and the record of what was done."""
    P = V4_FOUR; fv = next(nw for nw, _ in words if nw['line'] == P['line'] and nw['w'] == P['replace'])
    mi = next(nw for nw, _ in words if nw['line'] == P['line'] and nw['t0'] > fv['t0'])
    x = vo.load(P['take'], SR).astype(np.float64)
    def rms_min(sig, a, b):                     # the quietest 2.5 ms window, its start (s)
        n = int(0.0025 * SR); s0 = int(a * SR); seg = sig[s0:int(b * SR)]
        e = np.array([np.sqrt(np.mean(seg[i:i + n] ** 2)) for i in range(0, len(seg) - n, 24)])
        i = int(np.argmin(e)); return round((s0 + i * 24 + n // 2) / SR, 4), float(20 * np.log10(e[i] + 1e-12))
    jv, jv_db = rms_min(yv, fv['on'] + P['dip_v4'][0], fv['on'] + P['dip_v4'][1])
    jt, jt_db = rms_min(x, *P['dip_take'])
    s1 = mi['on']; end_take = jt + (s1 - jv)              # the take's audio runs to where "minutes" starts in v4
    rms = lambda sig, a, b: float(20 * np.log10(np.sqrt(np.mean(sig[int(a * SR):int(b * SR)] ** 2))))   # noqa: E731
    five_db = rms(yv, jv + 0.010, s1 - 0.020); four_db = rms(x, jt + 0.010, end_take - 0.020)
    g = 10 ** ((five_db - four_db) / 20)
    xf = int(P['xfade_s'] * SR); a = int(round(jv * SR)) - xf // 2; b = int(round(s1 * SR)) + xf // 2
    off = int(round(jt * SR)) - int(round(jv * SR))       # take sample = v4 sample + off
    T = x[a + off:b + off] * g
    c = np.ones(b - a); r = 0.5 - 0.5 * np.cos(np.pi * np.arange(xf) / xf)
    c[:xf] = r; c[-xf:] = r[::-1]
    out = yv.copy(); out[a:b] = (1 - c) * yv[a:b] + c * T
    fv.update(w=P['as'], spliced=f"{os.path.basename(P['take'])} (new take, {V4_FOUR_TEXT!r}): its voice from {jt:.4f} s, "
                                   f"{20 * np.log10(g):+.1f} dB, no pitch change; replaces 'five' (v4's /f/ kept)")
    info = {'kind': 'replace', 'line': P['line'], 'replaces': P['replace'], 'with': P['as'], 'source_take': os.path.relpath(P['take'], EP02),
            'take_t0': round((a + off) / SR, 4), 'take_t1': round((b + off) / SR, 4), 'v4_t0': round(a / SR, 4), 'v4_t1': round(b / SR, 4),
            'map': f'v4 = take {jv - jt:+.4f} s', 'gain_db': round(float(20 * np.log10(g)), 2), 'pitch_st': 0.0, 'xfade_ms': P['xfade_s'] * 1000,
            'left_join_v4_s': jv, 'left_join_take_s': jt, 'left_join_db': [round(jv_db, 1), round(jt_db, 1)],
            'left_join': "in the quiet between the /f/ and the voice of the word: v4's /f/ (from 'five') is kept, the take's voice follows",
            'right_join_v4_s': s1, 'right_join': "at 'minutes' on, in the end of five's /v/ closure (v4 about -47 dB), the take's vowel crossfaded out into it",
            'vowel_rms_db': {'five_v4': round(five_db, 1), 'four_take': round(four_db, 1), 'four_v4': round(five_db, 1)},
            'word_times': f"'four' keeps five's t0/t1/on/off; every other word is unchanged; the audio outside v4 {a / SR:.4f}-{b / SR:.4f} s is unchanged"}
    # the voice: the line against Ep01's limits; "four" in the track beside "for" and "minutes" (pyin from 40 Hz: creak reads as none)
    import librosa, soundfile as sf
    R = json.load(open(CHECK))['ep01_voice']; lw = [nw for nw, _ in words if nw['line'] == P['line']]
    clip = out[int((lw[0]['on'] - 0.05) * SR):int((lw[-1]['off'] + 0.05) * SR)].astype(np.float32)
    tmp = os.path.join(V4_FOUR_DIR, '_check_N23b.wav'); sf.write(tmp, clip, SR, subtype='PCM_24')
    f0, _ = vo.pitch_median(librosa.resample(clip, orig_sr=SR, target_sr=24000), 24000)
    tim = round(float(np.sqrt(np.mean((E.timbre(tmp) - np.array(R['timbre_db'])) ** 2))), 2); os.remove(tmp)

    def word(nw):
        s = out[int(nw['on'] * SR):int(nw['off'] * SR)].astype(np.float32)
        f, v, _ = librosa.pyin(librosa.resample(s, orig_sr=SR, target_sr=16000), fmin=40, fmax=250, sr=16000, frame_length=1024, hop_length=160)
        f = f[v & np.isfinite(f)]; e = vo.env_db(s, SR)
        return {'w': nw['w'], 'f0_median': round(float(np.median(f)), 1) if len(f) else 'none (creak)', 'level_p95_db': round(float(np.percentile(e, 95)), 1)}
    i = lw.index(fv)
    info['checks'] = {'line_f0_median': round(f0, 1), 'line_timbre_dist_db': tim, 'limits': R['limits'],
                      'inside_limits': R['limits']['pitch_hz'][0] <= f0 <= R['limits']['pitch_hz'][1] and tim <= R['limits']['timbre_dist_db'],
                      'v3_take': 'N23b t2: f0 median and timbre in audio/vo/check.json', 'words': [word(nw) for nw in lw[i - 2:i + 2]],
                      'other_takes_say_five': 'N23b t1 83.8 Hz and t3 101.4 Hz, modal; t2 (the pick) in creak'}
    return out, info


def cmd_v4_four_speak():
    L = [json.loads(x) for x in open(V4_FOUR_LEDGER)] if os.path.exists(V4_FOUR_LEDGER) else []
    spent = sum(1 for r in L if r.get('phase') == 'sent')
    like = next(r for r in ledger() if r['id'] == V4_FOUR_LIKE[0] and r['take'] == V4_FOUR_LIKE[1] and r.get('phase') == 'sent')
    assert like['model'] == vo.MODEL and like['voice'] == vo.VOICE, like
    n = spent + 1; out = os.path.join(V4_FOUR_DIR, f'N23b_four_t{n}.wav')
    print(f"request {n} of {V4_FOUR_MAX}: {V4_FOUR_TEXT!r} [{like['style']}] on {vo.MODEL}, {vo.VOICE}", flush=True)
    if spent >= V4_FOUR_MAX: raise SystemExit(f'REFUSED: {spent} of {V4_FOUR_MAX} requests already sent')
    if os.path.exists(out): raise SystemExit(f'REFUSED: {out} exists')
    if '--go' not in sys.argv: raise SystemExit('paid TTS: run with --go (the coordinator authorised at most 3)')
    os.makedirs(V4_FOUR_DIR, exist_ok=True)
    base = {'id': 'N23b', 'take': f'four_t{n}', 'model': vo.MODEL, 'voice': vo.VOICE, 'text': V4_FOUR_TEXT, 'style': like['style'],
            'like': f'{V4_FOUR_LIKE[0]} t{V4_FOUR_LIKE[1]}'}

    def logv4(e):
        with open(V4_FOUR_LEDGER, 'a') as f:
            f.write(json.dumps(e, ensure_ascii=False) + '\n'); f.flush(); os.fsync(f.fileno())
    logv4(dict(base, phase='sent', at=now()))
    body = {'model': vo.MODEL, 'response_format': {'type': 'audio'},              # vo.speak_one's body, word for word
            'generation_config': {'speech_config': [{'voice': vo.VOICE}]},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': V4_FOUR_TEXT,
                      'annotations': [{'type': 'speech_metadata', 'style': like['style']}]}]}]}
    t = time.time()
    try:
        r = S.call_once(body); aud = None                                        # sent once, never resent
        for st in r.get('steps', []):
            if st.get('type') == 'model_output':
                for c in st.get('content', []):
                    if c.get('type') == 'audio': aud = c
        if not aud: raise RuntimeError('no audio in response: ' + json.dumps(r)[:400])
        vo.save_audio(aud['data'], aud.get('mime_type'), out)
    except BaseException as e:
        msg = f'{type(e).__name__}: {e}'[:600]; refused = bool(REFUSAL.search(msg))
        logv4(dict(base, failed=msg, refused=refused, at=now()))
        raise SystemExit(('REFUSED (payment, quota, cap or rate limit): ' if refused else 'the request failed: ') + msg)
    logv4(dict(base, mime=aud.get('mime_type'), seconds=round(time.time() - t, 1), file=os.path.relpath(out, EP02), at=now()))
    print('saved', os.path.relpath(out, EP02), aud.get('mime_type'), flush=True)


if __name__ == '__main__':
    os.makedirs(vo.TAKES, exist_ok=True)
    {'plan': cmd_plan, 'speak': cmd_speak, 'retake': cmd_retake, 'check': cmd_check, 'assemble': cmd_assemble,
     'verify': cmd_verify, 'v4': cmd_v4, 'v4-four-speak': cmd_v4_four_speak}[sys.argv[1]]()
