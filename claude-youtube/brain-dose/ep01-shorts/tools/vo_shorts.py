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

Short 04 (Why Anger Is Contagious, 2026-12-14) is a second batch with its own budget, on the same voice, model, ledger and
check.json. Name it (or one of its S4_ ids) and every command works on it alone; name nothing and they work on Shorts
01-03 exactly as before:

    python3 tools/vo_shorts.py plan short04            # no request
    python3 tools/vo_shorts.py speak short04 --dry     # no request: what `speak --go short04` would send, against the budget
    python3 tools/vo_shorts.py speak --go short04      # 3 takes a line: 42 requests
    $EP tools/vo_shorts.py check short04
    python3 tools/vo_shorts.py retake --go short04     # at most RETAKE_CAP lines (5 of 14): 15 requests; budget 57
    $EP tools/vo_shorts.py assemble short04            # -> short04/audio/vo/vo.wav, words.json, lines.json

- the budget is the batch's own (its lines x 3 + its retake cap x 3), counted against the ledger's entries for its own
  ids, so Shorts 01-03's 102 is untouched;
- its requests are sent once each: a cap, quota or rate-limit answer stops the run, and nothing is retried, by this
  tool or by the HTTP helper (call_once, in place of vo.call's back-off); a request that went out and failed is written
  to the ledger too ('failed'), so it counts against the budget and a re-run can never pass the cap;
- two new kinds, held to the voice (pitch, timbre) but not to the pace band, as the questions are: 'hook' (the cold
  open's two short statements) and 'term' (a three-word line that names the term: a voiced rate over three long words
  reads slow whatever the read);
- "2008" is aligned as "two thousand eight", and the check hears how each take reads it (wav2vec2's own spelling of
  the take, which writes numbers as words): a take that says it another way is flagged;
- the researchers' names: Whisper's spellings of the same sounds (Rae for Ray, and the like) are not misreads;
- assemble levels Short 04's lines among themselves, as 01-03 were levelled together, so 01-03 never change;
- `assemble ... --out DIR` and `speak/retake ... --dry` are dry runs: nothing is sent, nothing in the Shorts is written.

Shorts 05 (Would You Still Love It If AI Made It?) and 06 (Why You Suddenly Feel Behind in Life), 2026-12-16, are two
more batches made the way Short 04's was: name short05 (or an S5_ id) or short06 (or an S6_ id), one batch a command.

    python3 tools/vo_shorts.py speak --go short05      # 12 lines x 3: 36 requests; retake cap 4 lines (12); budget 48
    python3 tools/vo_shorts.py speak --go short06      # 11 lines x 3: 33 requests; retake cap 4 lines (12); budget 45
    flock <whisper.lock> $EP tools/vo_shorts.py check short05     (and assemble short05; the same for short06)

- one line per paragraph of the clean narration (script/Brain_Dose_Short_0N_Voiceover.txt), each inside one PDF row;
- page 3's direction: the questions to one person, the dry lines (kind 'dry', held to the voice only) ordinary; the holds
  before "All thirty." (0.50 s, S5_8) and "Six percent." (S6_6); 3 s after the last word (the PDF's last three seconds);
- the years are written as words and said as written: Whisper's digits fold back ("2023" = "twenty twenty three"), and
  the check reads wav2vec2's own spelling of the take (YEAR_WORDS), so "two thousand twenty-three" is flagged;
- the names (Bellaiche bel-ESH, Ziva ZEE-vuh, Kunda KOON-duh) are said by the style note; Whisper's spellings of those
  sounds are not misreads, and each take's wav2vec2 spelling is kept in check.json ('spelled') to hear the name by;
- the double quotes are kept in the text (the captions show them): a sentence ends at a stop inside a closing quote;
- Whisper's "A.I." reads as "AI", "should have" as "should've", "labeled" as "labelled" (these batches only).

Shorts 07 (Can You Really Read Someone's Face?) and 08 (Why You Want to Do Everything but Do Nothing), 2026-12-18, are two
more batches made the way Shorts 05 and 06 were (their rules, NEWER): name short07 (or an S7_ id) or short08 (an S8_ id).

    python3 tools/vo_shorts.py speak --go short07      # 11 lines x 3: 33 requests; retake cap 4 lines (12); budget 45
    python3 tools/vo_shorts.py speak --go short08      # 11 lines x 3: 33 requests; retake cap 4 lines (12); budget 45
    flock <whisper.lock> $EP tools/vo_shorts.py check short07     (and assemble short07; the same for short08)

- one line per paragraph of the clean narration (script/Brain_Dose_Short_0N_Voiceover.txt), each its own PDF row: the row
  is the line's cue on pages 1 and 3 of script/Brain_Dose_Shorts_07_08_Production_Scripts.pdf, to the next cue;
- the gaps land each line near its cue (LAND): the gap before a line is its cue less the last word's end, held in
  0.40-1.20 s, so a long read takes from the next gap and a quick one leaves a beat, never a hole; the directors re-time
  their pictures to the real word times in words.json. lines.json gives each line's cue and how far off it starts;
- the PDF sets cues, not 150-155 WPM, and the reads run ahead of them: a sentence break inside a take keeps the read's
  own pause in 0.35-0.75 s (SENT_NEWEST; 05-06 0.30-0.45), and S7_8 keeps its 0.80 s before "Change the clip" (BEAT), so
  the instruction stands as its own sentence;
- the performance notes: "They did." and "She did." in one style, word for word (and the same beat before each, HOLD);
  "One free hour. Pick a door." at a game's pace (0.45 s between); half a beat (0.35 s) after each offer in "Start that
  novel. Play piano. Bake bread."; 0.50 s before "And she spent her whole hour in the hallway." (the camera pulls back;
  the author: about 0.4-0.6 s, kept natural); after the last word, 2.0 s in Short 07 (the 48-frame close-up,
  so the last blink finishes in silence) and 2.0 s in Short 08 (the final second to the clock);
- Short 08's picture asked (2026-12-18, gaps only): a breath (0.45 s, HOLD) before "How about another?", 0.65 s after
  "With shrinking doors?" (0.5-0.8 s asked; SPLIT, one sentence break set by itself) and about 2 s after "hallway.";
- the years are written as words and said as written ("two thousand six", "two thousand four"): Whisper's digits fold
  back, and wav2vec2's spelling of the take must hear THOUSAND then the year, with no "and" (YEAR_WORDS); Whisper's "100"
  reads as "a hundred";
- the names (Mobbs MOBBS, Nikolaus Weiskopf NIK-oh-lus VICE-kopf, Kuleshov koo-leh-SHOFF, Jiwoong Shin JEE-woong SHIN,
  Ariely AIR-ee-lee) are said by the style note; Whisper's spellings of those sounds are not misreads (SOUNDALIKE), and
  each take's wav2vec2 spelling is kept in check.json ('spelled'). How each name is said is read as Ep02 reads its
  names, with the phoneme recogniser wav2vec2-lv-60-espeak-cv-ft (cached; check.json 'names' and 'phones'), and a take
  whose name breaks the guide is flagged (NAMES: the /v/ of VICE-kopf, the /f/ of SHOFF, AIR-ee-lee with no /ɛ/ before
  the /l/, ...). The first round said Weiskopf with a /w/ in all three takes, so it is flagged, not explained away;
- the retake round: a high read that already had 'low and even' loses its colour words (LIFTING); a name heard against
  the guide adds that name's note (NAME_NOTE); a line every first-round take missed the same way adds its own note
  (RETAKE_NOTE). The text is never changed. With more flagged lines than the cap, the lines are named on the command
  line, the misreads and the names first (check.json 'retake_round' says which and why).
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
def norm_words(s):
    """Ep01's (plain letters, numbers said, em dash and hyphen split); for Shorts 05-08 also "A.I." as AI and "'ve" as
    "have", on both sides of the check, so either way Whisper writes them compares equal; for Shorts 07-08 also "100" as
    "a hundred" and the hyphened "Ji-woong" as one word. Shorts 01-04: Ep01's, unchanged"""
    if BATCH not in NEWER:
        return E.norm_words(s)
    if BATCH in NEWEST:
        s = re.sub(r'\b(?:a |one )?100\b', 'a hundred', s)
        # the hyphened or split name as one word: "Ji-woong", and "Ji-Wung", Whisper's spelling of the same JEE-woong
        # (S8_6 t2, t4, t6, whose phones read /dʒ iː w uː|ʊ ŋ/); "Ji Wong" (/ɔ/, /ʌ/) joins too, and stays an error
        s = re.sub(r'\bJi[- ]w(oo|u|o)ng\b', lambda m: 'Jiw' + m.group(1).lower() + 'ng', s, flags=re.I)
    s = re.sub(r'\bA\.\s?I\b\.?', 'AI', s)
    out = []
    for w in E.norm_words(s):
        out += [w[:-3], 'have'] if w.endswith("'ve") else [w]
    return out


E.YEARS['2016'] = 'twenty sixteen'            # the word check: "2016" and "twenty sixteen" compare equal
E.SPOKEN['2016'] = 'twenty sixteen'           # the alignment: aligned as the words it is said as, folded back into one
E.YEARS['2008'] = 'two thousand eight'        # Short 04, the same two ways
E.SPOKEN['2008'] = 'two thousand eight'
YEAR_READ = {'2008': r'THOUSAN'}   # Short 04: the check wants the year heard as "two thousand (and) eight", not "twenty
                                   # oh eight" (year_reading; lenient to wav2vec2's spelling, which may drop a letter)
vo.SOUNDALIKE.update({         # Short 04's researchers: Whisper's spellings of the same sounds, not misreads
    'rebecca': {'rebekah'}, 'ray': {'rae', 'wray', 'rey'},
    'wilhelm': {'willhelm', 'wilhem', 'vilhelm'}, 'gross': {'gros', 'grosse', 'groce', 'grose'}})
SHORTS = ('short01', 'short02', 'short03')
S04 = ('short04',)
S05, S06 = ('short05',), ('short06',)
S07, S08 = ('short07',), ('short08',)
NEWEST = (S07, S08)            # Shorts 07 and 08: 05-06's rules, and the few below (2026-12-18)
NEWER = (S05, S06) + NEWEST    # Shorts 05 and 06: Short 04's rules, and the few below (2026-12-16)
E.YEARS['2023'] = 'twenty twenty three'      # Short 05: written as words; Whisper may write the digits
E.YEARS['1997'] = 'nineteen ninety seven'    # Short 06, the same
E.YEARS['2006'] = 'two thousand six'         # Short 07, the same
E.YEARS['2004'] = 'two thousand four'        # Short 08, the same
YEAR_WORDS = {'twenty twenty-three': r'TWENTY\s*TWENTY', 'nineteen ninety-seven': r'NINETEEN\s*NINET',   # wav2vec2's spelling
              'two thousand six': r'THOUSA\w*\s*SI', 'two thousand four': r'THOUSA\w*\s*FO'}   # 07-08: no "and" before it
vo.SOUNDALIKE.update({         # Shorts 05-06: Whisper's spellings of the same sounds, not misreads
    'bellaiche': {'bellesh', 'belesh', 'bellaish', 'belaish', 'bellech', 'belleche', 'beleche', 'belaiche', 'bellaishe',
                  'bellesch', 'bellash', 'bilesh', 'billesh', 'balesh'},   # 'bilesh': S5_5 t1, which wav2vec2 spells BALLECHE
    'ziva': {'zeeva', 'zivah', 'zeva', 'zieva'}, 'kunda': {'koonda', 'kundah', 'kounda', 'kunder'},
    'labelled': {'labeled'}, 'years': {"year's"}})
vo.SOUNDALIKE.update({         # Shorts 07-08: Whisper's spellings of the same sounds, not misreads
    'mobbs': {'mobs', "mobb's", 'mobb'},                                  # MOBBS
    'nikolaus': {'nicholas', 'nikolas', 'nicolas', 'nicolaus', 'nicholaus', 'nikolaos'},   # NIK-oh-lus
    'weiskopf': {'weisskopf', 'vicekopf', 'viceskopf', 'vyskopf', 'weiskoff', 'weisskoff', 'vicekoff',   # VICE-kopf
                 'vyskov'},    # 'vyskov': S7_6 t4 and t6, the /v/ retakes (phones /v aɪ s k ɑː f/)
    'kuleshov': {'kuleshoff', 'kuleshof', 'kulishov', 'koolashov', 'kulashov'},   # koo-leh-SHOFF
    'jiwoong': {'jiwung', 'jeewoong'},                                     # JEE-woong ('Ji-woong': norm_words)
    'ariely': {'arieli', 'ariley', 'airely'},                              # AIR-ee-lee
    "door's": {'doors'}})
BATCH = SHORTS                # the batch a command works on: Shorts 01-03 unless short04 or an S4_ id is named (__main__)
OUT_DIR = None                 # assemble --out DIR: a dry run, written to DIR/shortNN/ instead of shortNN/audio/vo/

# ---------------------------------------------------------------- requests
N_TAKES = 3                    # takes 1-3 of every line
RETAKES = (4, 5, 6)            # the retake round
RETAKE_LINES = 8               # at most this many lines (of 26) get a retake round: 24 requests
RETAKE_CAP = {SHORTS: RETAKE_LINES,
              S04: 5,          # Short 04: at most 5 of its 14 lines (about the same share as 8 of 26): 15 requests
              S05: 4, S06: 4,  # Shorts 05 and 06: at most 4 lines each (the author's cap): 12 requests each
              S07: 4, S08: 4}  # Shorts 07 and 08: the same (the author's cap): 12 requests each; budgets 45 and 45
RELAXED, LOW = 'at a relaxed, measured pace', 'low and even'
LIFTING = ('warm', 'playful', 'light', 'bright', 'a little urgent')   # 07-08: colour words a high retake drops


def retake_lines():
    return RETAKE_CAP[BATCH]


def budget():
    """every request the plan allows, counted against the ledger: 3 takes a line, plus the capped retake round"""
    return len(lines()) * N_TAKES + retake_lines() * len(RETAKES)


# ---------------------------------------------------------------- pace and voice
PACE = {'explain': (3.0, 0.08)}   # words a second of voiced time (pauses of 0.2 s or more taken out): target, tolerance
                                  # (2.75-3.25). The other kinds (question, pair, direct, closer) are held to the voice
                                  # only; their beats and holds are set here
REF_RATE = 2.78                   # Ep01's picks, the median voiced rate: the closeness target for the other kinds

# ---------------------------------------------------------------- timing (seconds of vo.wav; speech end to next speech start)
HEAD = 0.30          # before the first word: a Short starts on the voice
HEADS = {'short05': 0.25}  # a Short's own head: Short 05's director (frame 0 already moves: Sam's finger tracing)
TAIL = {'short01': 1.50,   # after "jewels.": Sam walks out, the hard cut to the guard by the crown jewels
        'short02': 1.50,   # after "problems.": the phone face-down, the book opening, the hard cut
        'short03': 1.20,   # after "thinking.": the bubble snaps into place (323), a tiny beat, the hard cut
        'short04': 1.40,   # after "mood.": the sphere set down, the quiet cup clink, a beat, the hard cut that loops to
                           # frame 0 (the Short 04 director's)
        'short05': 3.00,   # after "admiring?": the PDF's last three seconds, the guard ropes off the plaque (39.0-42.0)
        'short06': 3.00,   # after "deadline?": the PDF's last three seconds, the pullback and the one distant chime
        'short07': 2.00,   # after "She did.": the 48-frame (2.0 s) close-up plays once more, so the last blink finishes in
                           # silence wherever it falls in the clip (page 1: "Let the last blink finish in silence")
        'short08': 2.00}   # after "hallway.": the Short 08 picture (2026-12-18), about 2 s, so the final second belongs to
                           # the clock (page 4: "Leave the final second to the clock")
GAP = 0.40           # between two lines in one script row (Ep01: 0.60)
ROW_GAP = 0.55       # between two script rows (Ep01: 1.10 between sections)
SENT = (0.30, 0.45)  # a sentence break inside a take keeps the read's own pause, held inside this range (Ep01: 0.50-0.75)
SENT_NEWEST = (0.35, 0.75)   # Shorts 07-08: their PDF sets cues, not 150-155 WPM, and the reads run ahead of the cues:
                             # a sentence break keeps more of the read's own pause (to Ep01's ceiling)
CAP = (0.30, 0.25)   # a silence inside a sentence longer than 0.30 s is cut to 0.25 s (Ep01's)
BEAT = {'S1_9': 0.60, 'S2_1': 0.55, 'S2_8': 0.55,   # the pairs: the beat between the two sentences, set in the edit
        'S8_1': 0.45,   # Short 08, page 3: "Start like a game": "One free hour. Pick a door." at a game's pace (read: 0.84 s)
        'S8_2': 0.35,   # Short 08, page 3: "Give the viewer half a beat after each offer" (Start that novel. Play piano. ...):
                        # half of this edit's beat (0.55-0.60 s); the PDF gives the three offers 3.0 s (reads: 1.09, 0.99 s)
        'S7_8': 0.80}   # Short 07: the read's own pause before "Change the clip" (t5: 0.80 s), so the instruction stands as
                        # its own sentence (cut to 0.45 s, Whisper on the whole track ran it on: "felt, changed the clip")
SPLIT = {   # one sentence break inside a take, set by itself: id -> {the word after the break: gap}
    'S8_8': {'Nearly': 0.65},   # Short 08's picture (2026-12-18): 0.5-0.8 s after "With shrinking doors?", so the empty
                                # chart row holds before "Nearly seventeen." (the read: 0.34 s); the middle
}
# Shorts 07-08: the gap before a line lands its first word near the PDF cue (the line's row start): the cue less the last
# word's end, held in LAND_GAP; LAND_AFTER holds the gap after one line in its own range. A HOLD comes first
LAND_SHORTS = ('short07', 'short08')
LAND_GAP = (0.40, 1.20)
LAND_AFTER = {
    'S8_2': (0.35, 1.20, 'page 3: half a beat after each offer, the last one too'),
}
HOLD = {             # after this line: (gap, why); the directors' holds go here once their picture asks for room
    'S3_2': (1.80, 'the editorial hold after the arithmetic question (the PDF: 2.0 s at most): the tiny blink and the tick'),
    # Short 04: the director's holds (short04/design/REQUESTS.md, 2026-12-14)
    'S4_3': (0.60, "Sam's posture change lands before the match cut to the faces"),
    'S4_6': (0.50, 'the door click on "gone", then the cut to the machine'),
    'S4_12': (1.20, "the PDF's brief active hold (01:08-01:16) after the observer question: Sam watches the incident from the "
                    "side, the belt winds down"),
    # Shorts 05 and 06: page 3's holds
    'S5_8': (0.50, 'page 3: "All thirty" gets half a second of space before it (the frames tilt, then turn over on it)'),
    'S6_6': (0.70, 'page 3: "Six percent" stands alone, after the fourth-years question'),
    # Short 07, page 1: "Give 'They did' and 'She did' the same quiet rhythm": the same beat before each (the cue gap held
    # at LAND_GAP's top, where the landing put both)
    'S7_6': (1.20, 'page 1: the same beat before "They did." as before "She did." (the duplicate lands on it)'),
    'S7_10': (1.20, 'page 1: the same beat before "She did." as before "They did." (the photo is revealed on it)'),
    # Short 08, page 3: "Let the camera pull back before you say 'hallway'"; the author: about 0.4-0.6 s, kept natural
    'S8_10': (0.50, 'page 3: the camera pulls back before "hallway" (the author: about 0.4-0.6 s; the middle, kept natural)'),
    'S8_4': (0.45, 'the Short 08 picture (2026-12-18): a breath before "How about another?"'),
}
MAX_HOLD = {'S3_2': 2.0}   # the script's ceilings on a hold
PICKS = {'S4_7': 2,        # overrides of the scored pick, with the reasons
         'S7_11': 6}
PICK_WHY = {
    'S4_7': ("all three takes drift low and slow with 'low and even' (t1 83.4 Hz 2.37 w/s, t2 83.9 Hz 2.28, t3 77.4 Hz "
             "2.59; scores -4.87/-4.94/-4.86, a tie) and the retake round was refused (HTTP 402, prepayment credits "
             "depleted; nothing resent). t2 is the one without vocal fry, the nearest to Ep01's voice: pyin frames under "
             "75 Hz by sentence 0/0/10 % (t3 0/63/24 %, t1 7/33/33 %), and earshot hears its last sentence as a smooth "
             "narrator (gravelly 0.11 of the forced choice; t3 0.88). Still slow and low: a drift kept on purpose"),
    'S7_11': ("the author: 'They did.' and 'She did.' the same quiet rhythm. Every take of the six is flagged, so the pick is "
              "the one nearest S7_7's pick (t1: They 0.22 s, did 0.18 s, did 105 -> 103 Hz). t6: She 0.21 s, did 0.22 s "
              "(0.05 s from it in all), 'did' falls 123 -> 110 Hz, Whisper writes 'She did.'; its timbre and earshot sit "
              "level with t1's (6.2 dB vs 6.36, z 1.98 vs 1.97). t5's rhythm is closer still (0.02 s) but it is the loudest "
              "and brightest read (timbre 8.04 dB off, z 1.37): not quiet. t1 is heard as 'She did?', t2 and t4 rise on "
              "'did' (to 116 and 109 Hz), t3 rises to 155 Hz on it. pyin's 'no voicing' on t3-t5 is its 60 Hz floor and "
              "short frame on a half-second take: at 35 Hz with a 2048 frame they read 114-117 Hz. Every 'She did.' "
              "sits higher than 'They did.' (t6 about 118 Hz against 97): a drift kept, the retake round spent"),
    'S7_8': ("the scored pick, kept with its flag: t5 is the one take of six that says 'Change the clip' (t1-t4 and t6: "
             "'Changed', heard so by Whisper and by wav2vec2 both); it reads 3.41 w/s, 0.16 above the band, and the "
             "line's 9 s row leaves the gap after it room"),
    'S7_9': ("the scored pick, kept with its flag: Kuleshov ends on /v/ (koo-lih-SHAHV) in t5, where the guide has SHOFF; "
             "of six takes only t3 (breathy, 11 of 88 frames voiced) and t4 (115 Hz, timbre 4.57 dB off) end on /f/. No "
             "take puts the stress on SHOFF: in all six the first vowel, KOO, is the loudest. t4 is the alternate if the "
             "/f/ matters more than the pitch"),
    'S8_6': ("the scored pick, kept with its flag: no take of six says Ariely as AIR-ee-lee. t4-t6 (the retakes) begin it "
             "AIR, t1-t3 AR, and all six put an /ɛ/ before the /l/ (AIR-ee-EL-ee; wav2vec2: ARIELLI). t6 says JEE-woong "
             "(Whisper: Ji-Wung; the nasal reads /m/ before Shin, wav2vec2 'G WUM'), Shin and 'two thousand four', at "
             "94.2 Hz and 3.07 w/s. t4 is the alternate: the same name reads with a clean /uː ŋ/, at 105.7 Hz"),
}
assert all(HOLD[k][0] <= v for k, v in MAX_HOLD.items() if k in HOLD), 'a hold is longer than the script allows'


# the author's changes to a line after the script was recorded: id -> (new text, why). audio/vo/script.json keeps the
# voice-over as it was sent; every command here reads the line with its new text
TEXT_CHANGES = {
    'S6_3': ("Now he's doing math.", "the author, 2026-12-17: US English 'math' for 'maths', the same matter-of-fact "
                                     "delivery; re-recorded as takes 4-6 (the batch's last 3 requests)"),
}
SUPERSEDED = {'S6_3': (1, 2, 3)}   # takes of the old text: never checked or picked again


def lines(short=None):
    """one Short's lines, or (no Short named) the lines of the batch the command works on (TEXT_CHANGES applied)"""
    out = []
    for l in vo.load_script()['lines']:
        if not (l['short'] == short if short else l['short'] in BATCH): continue
        if l['id'] in TEXT_CHANGES:
            l = dict(l, text=TEXT_CHANGES[l['id']][0], text_was=l['text'], text_why=TEXT_CHANGES[l['id']][1])
        out.append(l)
    return out


def take_path(lid, n):
    return os.path.join(vo.TAKES, f'{lid}_t{n}.wav')


def ledger(batch_only=False):
    """the shared ledger of every request sent; batch_only: the entries for this batch's own lines (its budget's count)"""
    p = os.path.join(vo.TAKES, 'requests.jsonl')
    L = [json.loads(x) for x in open(p)] if os.path.exists(p) else []
    if batch_only:
        mine = {l['id'] for l in lines()}; L = [r for r in L if r['id'] in mine]
    return L


def call_once(body):
    """Short 04's HTTP call: vo.call's request, sent once. vo.call backs off and resends on 429 and 5xx; here any error is
    raised at once (run_jobs stops the run on a cap, quota or rate-limit answer), so nothing is ever resent"""
    import urllib.request, urllib.error
    h = {'Content-Type': 'application/json'}
    key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if key:
        h['x-goog-api-key'] = key
    req = urllib.request.Request(vo.BASE + '/interactions', data=json.dumps(body).encode(), method='POST', headers=h)
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: {e.read().decode(errors="replace")[:600]}')


def body(line):
    """the request speak_one sends (vo.speak_one builds it; this copy is only for `plan`, to show it)"""
    return {'model': vo.MODEL, 'response_format': {'type': 'audio'},
            'generation_config': {'speech_config': [{'voice': vo.VOICE}]},
            'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': line['text'],
                      'annotations': [{'type': 'speech_metadata', 'style': line['style']}]}]}]}


def cmd_plan():
    L = lines(); words = {s: sum(len(norm_words(l['text'])) for l in L if l['short'] == s) for s in BATCH}
    for l in L:
        print(f"{l['id']:5} {l['row']:12} {l['kind']:8} {len(norm_words(l['text'])):3}w  [{l['style']}]  {l['text']}")
    print('words:', words, '| lines:', len(L), '| first round:', len(L) * N_TAKES, 'requests; retake round at most',
          retake_lines() * len(RETAKES), '; budget', budget(), '; in the ledger now', len(ledger(True)))
    print(f"request body ({L[0]['id']}):", json.dumps(body(L[0]), ensure_ascii=False))
    if BATCH != SHORTS:
        print('the shared ledger:', len(ledger()), 'requests in all;', len(ledger(True)), 'of them for this batch, which is',
              'refused past its own budget' + ('; the words count "2008" as the three it is said as' if BATCH == S04 else ''))
        word_check_selftest()


# what Whisper may write for Short 04's names and year: each must read as no error (the word check's own rules)
HEARD_AS = {'S4_8': ['In 2008, researchers Rebecca Ray, Frank Wilhelm and James Gross conducted two studies in which '
                     'participants recalled an experience that had recently made them angry.',
                     'In two thousand eight, researchers Rebecca Rae, Frank Willhelm, and James Gross conducted two studies '
                     'in which participants recalled an experience that had recently made them angry.',
                     'In 2008 researchers Rebekah Wray, Frank Wilhelm and James Gros conducted two studies in which '
                     'participants recalled an experience that had recently made them angry']}
HEARD_AS.update({
    'S5_5': ['In 2023, Lucas Bellesh and his team showed people 30 paintings.',
             'In twenty twenty-three, Lucas Bellaiche and his team showed people thirty paintings.',
             'In 2023 Lucas Belaish and his team showed people thirty paintings'],
    'S5_6': ['They picked the labels at random. You see human. I see A.I. Same painting.',
             'They picked the labels at random. You see "human". I see "AI". Same painting.'],
    'S5_7': ['On average, paintings labeled "human" scored higher for beauty, depth and value.'],
    'S6_5': ['In 1997, Penelope Lockwood and Zeeva Koonda wrote a mock news story about an award-winning student.',
             'In nineteen ninety-seven, Penelope Lockwood and Ziva Kunda wrote a mock news story about an award winning student.'],
    'S6_6': ["Among first-years who read it, 82% expressed inspiration. Among fourth-years?",
             "Among first year's who read it, eighty-two percent expressed inspiration. Among fourth years?"],
    'S6_9': ['"I could do that" becomes "I should have done that by now."', 'I could do that becomes I should\'ve done that by now.'],
    'S6_10': ['And the 19-year-old?'],
    # Shorts 07-08: the years, "100", the names as Whisper may spell them
    'S7_6': ["In 2006, Dean Mobbs, Nikolaus Weiskopf and their team told volunteers they'd never see the same face twice.",
             "In two thousand six, Dean Mobs, Nicholas Weisskopf, and their team told volunteers they'd never see the same face twice.",
             "In 2006, Dean Mobbs, Nicholas Vyskov, and their team told volunteers they'd never see the same face twice."],
    'S7_9': ["That's the Kuleshov effect.", "That's the Kuleshoff effect."],
    'S8_6': ['In their 2004 study, Keeping Doors Open, Jiwoong Shin and Dan Ariely gave players 100 clicks.',
             'In their two thousand four study, "Keeping Doors Open," Ji-woong Shin and Dan Arieli gave players a hundred clicks.',
             'In their 2004 study, Keeping Doors Open, Ji-Wung Shin and Dan Ariely gave players 100 clicks.'],
    'S8_8': ['With fixed doors, players averaged just over 7 switches. With shrinking doors? Nearly 17.'],
    'S8_10': ["She did it. Every door's open.", 'She did it. Every doors open.']})
MISHEARD_AS = {'S4_8': ['In 2008, researchers Rebecca Ray, Frank William and James Gross conducted two studies in which '
                        'participants recalled an experience that had recently made them angry.',
                        'In twenty oh eight, researchers Rebecca Ray, Frank Wilhelm and James Gross conducted two studies '
                        'in which participants recalled an experience that had recently made them angry.']}
MISHEARD_AS.update({
    'S5_5': ['In two thousand twenty-three, Lucas Bellaiche and his team showed people thirty paintings.',
             'In 2023, Lucas Bellatchy and his team showed people thirty paintings.'],
    'S5_6': ['They picked the labels at random. You see human. I see eye. Same painting.'],
    'S6_3': ["Now he's doing maths."],      # the author's change (TEXT_CHANGES): "math" is now the right read
    'S6_5': ['In 1997, Penelope Lockwood and Siva Kunda wrote a mock news story about an award-winning student.'],
    'S6_9': ['"I could do that" becomes "I should do that by now."'],
    'S7_6': ["In two thousand and six, Dean Mobbs, Nikolaus Weiskopf and their team told volunteers they'd never see the same face twice.",
             "In 2006, Dean Mobbs, Nicholas Wise and their team told volunteers they'd never see the same face twice."],
    'S8_6': ['In their 2004 study, Keeping Doors Open, Jiwoong Shin and Dan Ariely gave players 200 clicks.',
             'In their 2004 study, Keeping Doors Open, Jiwon Shin and Dan Ariely gave players a hundred clicks.',
             'In their 2004 study, Keeping Doors Open, Ji Wong Shin and Dan Ariely gave players 100 clicks.'],
    'S8_10': ['She did it. Every door is open.']})


def word_check_selftest():
    """the word check against spellings Whisper may give the names and the year (no audio, no request): the right
    reads score 0 errors, the misreads do not"""
    by_id = {l['id']: l for l in lines()}; ok = True
    for good, heard in ((True, HEARD_AS), (False, MISHEARD_AS)):
        for lid, alts in heard.items():
            if lid not in by_id: continue
            ref = norm_words(by_id[lid]['text'])
            for h in alts:
                e, ops = vo.word_errors(ref, norm_words(h)); ok &= (e == 0) == good
                print(f"  word check {lid}: {'right read' if good else 'misread  '} -> {e} error(s) {ops}  | {h[:70]}...")
    print('word check self-test:', 'passes' if ok else 'FAILS')


def run_jobs(jobs):
    from concurrent.futures import ThreadPoolExecutor
    if '--dry' in sys.argv:                   # a dry run: what --go would send, against the budget; nothing is sent
        todo = [(l, n) for l, n in jobs if not os.path.exists(take_path(l['id'], n))]; spent = len(ledger(True))
        print(f"dry run, nothing sent: {len(todo)} requests would be sent ({', '.join(sorted({l['id'] for l, _ in todo}, key=lambda s: (len(s), s))) or 'none'}); "
              f"{spent} in this batch's ledger; budget {budget()}; "
              f"{'within' if spent + len(todo) <= budget() else 'REFUSED: past'} the budget", flush=True)
        return
    if '--go' not in sys.argv:
        raise SystemExit('paid TTS: run with --go, and only once the author\'s go has been relayed')
    jobs = [(l, n) for l, n in jobs if not os.path.exists(take_path(l['id'], n))]
    spent = len(ledger(True))
    if spent + len(jobs) > budget():
        raise SystemExit(f'{spent} requests in the ledger + {len(jobs)} would pass the budget of {budget()}')
    if BATCH != SHORTS:
        vo.call = call_once                   # Short 04: each request sent once, never resent (vo.call backs off and resends)
    print(len(jobs), 'requests;', spent, 'in the ledger before', flush=True)
    import threading
    stop = threading.Event()                  # a cap or quota answer stops the run: nothing queued after it is sent, nothing retried
    lock = threading.Lock()

    def one(l, n):
        if stop.is_set():
            raise RuntimeError('not sent: the run stopped after a cap or quota answer')
        try:
            return vo.speak_one(l, n)
        except Exception as e:
            if re.search(r'HTTP 40[23]\b|429|quota|rate.?limit|resource.?exhausted|\bcap\b|credits?\b.*deplet|payment.?required|billing',
                         str(e), re.I):            # 402: "Your prepayment credits are depleted" (2026-12-14, S4_7's retakes)
                stop.set()
            if BATCH != SHORTS:               # Short 04: a request that went out and failed still counts against the
                with lock, open(os.path.join(vo.TAKES, 'requests.jsonl'), 'a') as f:     # budget, so a re-run can never
                    f.write(json.dumps({'id': l['id'], 'take': n, 'model': vo.MODEL, 'voice': vo.VOICE,  # pass the cap
                                        'text': l['text'], 'style': l['style'], 'failed': str(e)[:300],
                                        'at': __import__('time').strftime('%Y-%m-%dT%H:%M:%S')}) + '\n')
            raise

    # Short 04: one request at a time, so a cap answer stops the very next one (three at once sent S4_7's three retakes
    # together into a 402, 2026-12-14); Shorts 01-03 as they were
    with ThreadPoolExecutor(3 if BATCH == SHORTS else 1) as ex:
        futs = {ex.submit(one, l, n): (l['id'], n) for l, n in jobs}
        for f, (lid, n) in futs.items():
            try:
                print(lid, n, f.result()[1], flush=True)
            except Exception as e:
                print(lid, n, 'FAILED', e, flush=True)
    if stop.is_set():
        raise SystemExit('stopped on a cap or quota answer; not retried')


def ids():
    a = sys.argv[2:]; skip = {a[a.index('--out') + 1]} if '--out' in a else set()
    return {x for x in a if not x.startswith('--') and not x.startswith('short') and x not in skip}


def cmd_speak():
    only = ids()
    run_jobs([(l, n) for l in lines() if not only or l['id'] in only for n in range(1, N_TAKES + 1)])


def retake_style(line, flags):
    """the style for the retake round, from the pick's flags: fast -> Ep01's measured cue (-10 % in its takes); high ->
    'low and even' (Ep01's naming lines came down to 87-98 Hz with it); low (Short 04) -> without 'low and even'; a
    misread or a slow read -> the same style"""
    s = line['style']
    if any(f.startswith('pace') and 'fast' in f for f in flags) and RELAXED not in s:
        s += ', ' + RELAXED
    if any(f.startswith('pitch') and 'high' in f for f in flags) and LOW not in s:
        s += ', ' + LOW
    if BATCH != SHORTS and any(f.startswith('pitch') and 'low' in f for f in flags) and LOW in s:
        # Short 04: the mirror of the high rule. 'low and even' took S4_7's three takes to 77-84 Hz (Ep01's picks: 95),
        # so a low read loses it (Shorts 01-03 had no low flag; their rules are as they were)
        s = ', '.join(p for p in s.split(', ') if p != LOW)
    if BATCH in NEWEST and any(f.startswith('pitch') and 'high' in f for f in flags) and LOW in line['style']:
        # Shorts 07-08: a high read that already had 'low and even' was lifted by a colour word (S7_1's 'warm': its three
        # takes 108-151 Hz; the settled question style read 87-104 Hz in 04-06): the retake loses the colour words and
        # keeps the author's direction ('as a friend would ask it', 'like the start of a game')
        s = ', '.join(p for p in s.split(', ') if p not in LIFTING)
    if BATCH in NEWER and any(f.startswith('no pitch reading') for f in flags):
        # Shorts 05-06: a take pyin finds no voicing in is creaked or breathed (S6_7's "Six percent.", all three takes):
        # the retake loses 'no lift at the end' (which drops the voice into fry) and asks for a clear, voiced read
        s = ', '.join(p for p in s.split(', ') if p != 'no lift at the end') + ', clear and fully voiced'
    if BATCH in NEWEST and any(f.startswith('no pitch reading') for f in flags):
        # Shorts 07-08: the colour words also whisper a read (S8_3, 'playful, a little urgent': t1 and t3 have no voiced
        # frame at all), so a take with no voicing loses them too
        s = ', '.join(p for p in s.split(', ') if p not in LIFTING)
    if BATCH in NEWEST:
        # Shorts 07-08: a name heard against the guide gets its note; a line every take missed the same way gets its own
        for nm in [m.group(1) for f in flags for m in [re.match(r'(\w+) heard as /', f)] if m and m.group(1) in NAME_NOTE]:
            s += '; ' + NAME_NOTE[nm]
        if line['id'] in RETAKE_NOTE:
            s += '; ' + RETAKE_NOTE[line['id']]
    return s


def cmd_retake():
    rep = json.load(open(os.path.join(VO, 'check.json')))
    only = ids(); by_id = {l['id']: l for l in lines()}
    want = [(lid, L) for lid, L in rep['lines'].items() if lid in by_id and (lid in only if only else L.get('retake'))]
    want.sort(key=lambda x: x[1]['takes'][x[1]['pick'] - 1].get('pick_score', 0))       # the worst picks first
    cap = retake_lines()
    if len(want) > cap:
        print('capped at', cap, 'lines; not retaken:', [lid for lid, _ in want[cap:]])
        want = want[:cap]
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
    for y, want in YEAR_READ.items():         # Short 04's year: heard as the words it must be said as
        if re.search(rf'\b{y}\b', line['text']):
            if 'year_read' not in t: t['year_read'] = year_reading(p, line['text'], y)
            if not re.search(want, t['year_read']): flags.append(f"{y} read as '{t['year_read'].lower()}'")
    for ph, want in YEAR_WORDS.items():       # Shorts 05-06: the year said as written (wav2vec2's own spelling of the take)
        if ph in line['text'].lower():
            if 'spelled' not in t: t['spelled'] = spelled(p)
            if not re.search(want, t['spelled']): flags.append(f"year '{ph}' not heard as written")
    if BATCH in NEWER and 'spelled' not in t:  # the names and AI: kept to listen by, not flagged
        t['spelled'] = spelled(p)
    if line['id'] in NAMES:                    # Shorts 07-08: each name as the phoneme recogniser hears it, against the guide
        if 'names' not in t:
            t['names'], t['phones'] = name_phones(p, line)
        for nm, pat in NAMES[line['id']].items():
            if not re.search(pat, t['names'].get(nm, '')):
                flags.append(f"{nm} heard as /{t['names'].get(nm, '')}/")
    t['flags'] = flags
    return t


# Shorts 07-08: how each name must sound, from the author's guide, in the phoneme recogniser's IPA (Ep02's method,
# ep02/tools/vo_ep02.py: wav2vec2-lv-60-espeak-cv-ft, cached locally; the phones inside the name's aligned span +-30 ms)
PHONE_MODEL = 'facebook/wav2vec2-lv-60-espeak-cv-ft'
_V = '(ɑ|ɑː|ɒ|ɔ|ɔː|a|aː|ʌ|o|oː|oʊ)'      # the open back vowel of MOBBS and SHOFF
NAMES = {
    'S7_6': {'Mobbs': rf'm {_V} b',                               # MOBBS
             'Nikolaus': r'n (ɪ|i|iː) k',                         # NIK-oh-lus
             'Weiskopf': r'v (aɪ|a|aː|ɑ|ɑː|æ)'},                  # VICE-kopf: a /v/ and the "ai" of vice, not /w/
    'S7_9': {'Kuleshov': rf'k (uː|u|ʊ) l .*ʃ {_V} ?f'},           # koo-leh-SHOFF: SHOFF, ending on /f/
    'S8_6': {'Jiwoong': r'(dʒ|d ʒ|ʒ) (iː|i|ɪ) w (uː|u|ʊ|oʊ|o)',  # JEE-woong: the "oo", not "wahng" or "wung"
             'Shin': r'ʃ (ɪ|i|iː) n',                             # SHIN
             'Ariely': r'(ɛ|e|æ|eɪ|eə)ː? ?ɹ (i|iː|ɪ) l (i|iː|ɪ)'},  # AIR-ee-lee: no /ɛ/ between the ee and the l
}
NAME_SPAN = 0.06   # the name's aligned word +-60 ms (Ep02's 30 ms put S8_6 t2's /ʃ/ of Shin in Jiwoong's span)
# a retake of a line whose pick says a name against the guide adds this to its style (the text stays as written)
NAME_NOTE = {'Mobbs': 'Mobbs rhymes with mobs', 'Nikolaus': 'Nikolaus is NIK-oh-lus',
             'Weiskopf': 'Weiskopf begins with a V sound, like the word vice: VICE-kopf',
             'Kuleshov': 'Kuleshov ends on an F sound, with the stress on the last syllable: koo-leh-SHOFF',
             'Jiwoong': 'Jiwoong is JEE-woong, with the oo of soon',
             'Shin': 'Shin is said SHIN', 'Ariely': 'Ariely is three syllables, AIR-ee-lee, beginning like the word air'}
# a retake of these lines adds this note: what every first-round take missed the same way (check.json has the takes)
RETAKE_NOTE = {
    'S7_8': "'Change the clip' is an instruction to the listener: change, not changed",   # t1-t3: Whisper and wav2vec2
                                                                                          # both hear CHANGED THE CLIP
    'S7_11': 'a settled answer, falling at the end, not a question',   # t1 heard as "She did?", t2 rises 92 -> 117 Hz
}
RETAKE_ROUND = {    # Shorts 07-08: the lines named for the capped retake round, and why (written to check.json by check)
    'short07': {
        'lines': ['S7_6', 'S7_8', 'S7_9', 'S7_11'],
        'not_retaken': ['S7_1', 'S7_7'],
        'why': ("six lines flagged, four allowed: the misread and the author's names first. S7_8: every take says 'changed "
                "the clip' (Whisper and wav2vec2 both). S7_6: every take says Weiskopf with a /w/ (the guide: VICE-kopf). "
                "S7_9: t1 and t2 end Kuleshov on /v/ (the guide: SHOFF); t3 ends on /f/ but is breathy (11 of 88 frames "
                "voiced) and about 107 Hz (pyin's 201.8 is an octave error). S7_11: no take to keep: t1 is heard as 'She "
                "did?', t2 rises 92 -> 117 Hz, t3 is creak (no voicing). Not retaken: S7_1 t1 (word-perfect, 108.2 Hz, the "
                "rise of a friend's question at its end, earshot z 3.76) and S7_7 t1 (96.4 Hz, falling; the timbre flag is on "
                "a 0.53 s take, where the third-octave spectrum is thin)")},
    'short08': {
        'lines': ['S8_6', 'S8_3', 'S8_2', 'S8_9'],
        'not_retaken': ['S8_1', 'S8_4', 'S8_5', 'S8_8', 'S8_10'],
        'why': ("nine lines flagged, four allowed: the names, then the lines with no take in Ep01's voice. S8_6: every take "
                "says Jiwoong as JEE-wahng/-wung (Whisper: Jiwon, Ji Wong, Ji-Wung) and Ariely with an /ɛ/ before the /l/ "
                "(the guide: JEE-woong, AIR-ee-lee). S8_3: t1 and t3 are whispered (no voiced frame), t2 climbs to 170-200 "
                "Hz. S8_2: every take lifts each offer towards 200 Hz (t3 sits at 147-204 Hz). S8_9: t1 and t3 read 108-109 "
                "Hz; t2 is on pitch but slow (2.69 w/s) and wav2vec2 hears 'payout' swallowed ('PAL'). Not retaken: S8_1 t3 "
                "(94.9 Hz with a game's lift on 'hour'; timbre 5.57 dB off), S8_4 t3 (98 Hz with a question's rise, 105.7 Hz "
                "by the check's pyin), S8_5 t3 and S8_10 t2 (on pitch; the timbre flag on short takes; S8_10 t2 is the one "
                "take that says door's, not door is), S8_8 t3 (word-perfect, 96.4 Hz, but 2.35 w/s: all three takes read "
                "2.35-2.39, so a retake in the same style would not be quicker)")},
}
_PM = {}


def name_phones(p, line):
    """the phoneme recogniser's reading of a take: each name's phones (inside its aligned word +-NAME_SPAN) and the whole"""
    import glob, torch
    from transformers import Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor
    if not _PM:
        vp = glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--' + PHONE_MODEL.replace('/', '--') + '/snapshots/*/vocab.json'))[0]
        _PM['fe'] = Wav2Vec2FeatureExtractor.from_pretrained(PHONE_MODEL)
        _PM['m'] = Wav2Vec2ForCTC.from_pretrained(PHONE_MODEL).eval()
        _PM['inv'] = {v: k for k, v in json.load(open(vp)).items()}
    fe, m, inv = _PM['fe'], _PM['m'], _PM['inv']
    with torch.no_grad():
        idx = m(fe(vo.load(p, 16000), sampling_rate=16000, return_tensors='pt').input_values).logits[0].argmax(-1).numpy()
    ph, prev = [], -1
    for i, k in enumerate(idx):
        if k != prev and k != m.config.pad_token_id:
            ph.append((i * 0.02, inv[int(k)]))
        prev = k
    W = E.align(line['text'], vo.load(p, SR)); out = {}
    for w, a, b in W:
        core = w.strip('.,?!:;"\'')
        if core in NAMES[line['id']]:
            out[core] = ' '.join(x for s, x in ph if a - NAME_SPAN <= s < b + NAME_SPAN)
    return out, ' '.join(x for _, x in ph)


def spelled(p):
    """wav2vec2-base-960h's greedy spelling of a whole take (numbers come out as words)"""
    import torch
    proc, model = vo.ctc_model()
    with torch.no_grad():
        ids_ = torch.argmax(model(proc(vo.load(p, 16000), sampling_rate=16000, return_tensors='pt').input_values).logits[0], -1)
    return proc.decode(ids_).upper()


def year_reading(p, text, year):
    """how a take says a year: wav2vec2-base-960h's own spelling of the take (greedy CTC; it was trained on LibriSpeech,
    which writes numbers as words), between the script's words before and after the year. Returns e.g. 'TWO THOUSAND
    EIGHT', or the whole spelling if its neighbours are not found"""
    import torch
    proc, model = vo.ctc_model()
    with torch.no_grad():
        ids_ = torch.argmax(model(proc(vo.load(p, 16000), sampling_rate=16000, return_tensors='pt').input_values).logits[0], -1)
    s = proc.decode(ids_).upper()
    w = text.replace(',', ' ').split(); k = next(i for i, x in enumerate(w) if x.strip('.,?!:;') == year)
    a = w[k - 1].upper().strip('.,?!:;') if k else ''; b = w[k + 1].upper().strip('.,?!:;') if k + 1 < len(w) else ''
    pat = (rf"\b{re.escape(a)}\s+(.*?)\s+{re.escape(b[:5])}" if a and b else rf"\b{re.escape(a)}\s+(.*)$" if a
           else rf"^(.*?)\s+{re.escape(b[:5])}" if b else r'(.*)')
    m = re.search(pat, s)
    return (m.group(1) if m else s).strip()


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
            if n in SUPERSEDED.get(lid, ()):
                continue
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
    for s in BATCH:                           # Shorts 07-08: the lines the capped retake round took, and why
        if s in RETAKE_ROUND:
            rep.setdefault('retake_round', {})[s] = RETAKE_ROUND[s]
            json.dump(rep, open(cp, 'w'), indent=1, ensure_ascii=False)
    mine = {l['id'] for l in lines()}
    bad = [lid for lid, L in rep['lines'].items() if lid in mine and L.get('retake')]
    print('lines whose pick still drifts or misreads:', bad or 'none', '| retake round would take', min(len(bad), retake_lines()) * len(RETAKES), 'requests')


# ---------------------------------------------------------------- assemble
def segment(p, text, lid):
    """a take cut as Ep01's were (40 ms before the voice, 120 ms after, past any click), mid-sentence hesitations capped
    (CAP), each sentence break set (BEAT for a pair, else the read's own pause held in SENT), faded"""
    seg = E.cut_take(p)
    W = E.align(text, seg); br = sentence_breaks(W)
    natural = [W[k][1] - W[k - 1][2] for k in br]
    seg, tight = vo.tighten(seg, longest=CAP[0], keep=CAP[1])
    W = E.align(text, seg); gaps = []
    for j in range(len(br) - 1, -1, -1):                      # last break first, so the earlier ones stay put
        k = br[j]
        lo, hi = SENT_NEWEST if BATCH in NEWEST else SENT
        split = SPLIT.get(lid, {}).get(W[k][0].strip('.,?!:;"\''))
        w = split if split is not None else BEAT[lid] if lid in BEAT else float(min(max(natural[j], lo), hi))
        seg, d = E.set_gap(seg, int(W[k - 1][2] * SR), int(W[k][1] * SR), w)
        gaps.append({'before': W[k][0], 'read_s': round(natural[j], 3), 'now_s': round(w, 3), 'beat': lid in BEAT or split is not None})
    if BATCH in (S06,) + NEWEST:
        # Short 06 (and 07-08, made after it): a take whose cut runs on past its last word (S6_3 t3: 0.6 s of
        # near-silence, -61 dB, after "maths.", which overlapped the next line at a 0.55 s row gap) ends 0.15 s after the
        # last word, at a zero crossing. Short 05
        # was assembled without it (none of its picks needed it; the re-alignment would move its words by a few ms)
        W = E.align(text, seg); end = int((W[-1][2] + 0.15) * SR)
        if len(seg) > end + int(0.05 * SR):
            seg = seg[:vo.zc(seg, end)].copy()
    return E.fade(seg), tight, gaps[::-1]


def sentence_breaks(W):
    """Ep01's; for Shorts 05-06 a stop inside a closing quote ends a sentence too (You see \u201chuman.\u201d I see ...)"""
    if BATCH not in NEWER:
        return E.sentence_breaks(W)
    return [k for k in range(1, len(W)) if W[k - 1][0].rstrip('\u201d"\u2019').endswith(('.', '?', '!'))]


def wpm(ws):
    return round(60 * len(ws) / max(ws[-1]['t1'] - ws[0]['t0'], 0.1), 1)


def row_start(row):
    """a row's cue in seconds: '00:18.2-26.5' -> 18.2"""
    m, s = re.match(r'(\d+):(\d+(?:\.\d+)?)', row).groups()
    return round(60 * int(m) + float(s), 3)


def cmd_assemble():
    import hashlib, soundfile as sf
    want = [s for s in ([a for a in sys.argv[2:] if a in BATCH] or BATCH) if lines(s)]
    chk = json.load(open(os.path.join(VO, 'check.json')))
    picked = {}
    for line in lines():                                      # every Short, so the levelling is shared
        lid = line['id']; n = PICKS.get(lid, chk['lines'][lid]['pick'])
        if lid in SUPERSEDED and lid not in PICKS:   # check.json's pick counts the takes it lists, which skip the superseded
            n = int(re.search(r'_t(\d+)\.wav$', chk['lines'][lid]['takes'][n - 1]['file']).group(1))
        p = take_path(lid, n); seg, tight, gaps = segment(p, line['text'], lid)
        picked[lid] = (line, n, p, seg, tight, gaps, float(np.percentile(vo.env_db(seg, SR), 95)))
    ref = float(np.median([q[6] for q in picked.values()]))
    gain = {lid: 10 ** ((ref - q[6]) / 20 * 0.7) for lid, q in picked.items()}
    peak = max(float(np.max(np.abs(q[3]))) * gain[lid] for lid, q in picked.items())
    G = 10 ** (-3.0 / 20) / peak                              # one gain for both: the louder Short's peak at -3 dBFS
    for short in want:
        pieces, L, words = [], [], []
        head = HEADS.get(short, HEAD); prev = None
        for line in lines(short):
            lid = line['id']; _, n, p, seg, tight, gaps, lv = picked[lid]
            seg = (seg * gain[lid] * G).astype(np.float64)
            W = E.align(line['text'], seg)
            cue = row_start(line['row']) if short in LAND_SHORTS else None
            if prev is None:
                gap, why = head, 'head'
                start = head - W[0][1]
            elif prev['id'] not in HOLD and cue is not None:          # Shorts 07-08: land the line near its cue
                lo, hi = LAND_AFTER.get(prev['id'], LAND_GAP)[:2]
                gap = float(min(max(cue - prev_end, lo), hi))
                why = (f'lands near the PDF cue {cue:.1f} s, the gap held in {lo:.2f}-{hi:.2f} s'
                       + (f' ({LAND_AFTER[prev["id"]][2]})' if prev['id'] in LAND_AFTER else ''))
                start = prev_end + gap - W[0][1]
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
                   'alternates': [os.path.relpath(take_path(lid, k), SH) for k in range(1, 10) if k != n and k not in SUPERSEDED.get(lid, ()) and os.path.exists(take_path(lid, k))],
                   'why': chk['lines'][lid].get('why', 'best score in check.json'), 'gain_db': round(float(20 * np.log10(gain[lid] * G)), 2)}
            if why and prev is not None: rec['gap_why'] = why
            if cue is not None: rec['cue_s'] = cue; rec['cue_off_s'] = round(rec['speech_t0'] - cue, 3)
            if tight: rec['tightened'] = tight
            if gaps: rec['sentence_gaps'] = gaps
            L.append(rec); prev = line; prev_end = t0 + W[-1][2]
            print(short, lid, n, f"{rec['speech_t0']:.3f}-{rec['speech_t1']:.3f}", f"(+{rec['gap_before_s']:.2f})",
                  ' '.join(f'{w}@{a + t0:.2f}' for w, a, b in W[:4]), '...', flush=True)
        N = int(round((prev_end + TAIL[short]) * SR))
        y = np.zeros(N, np.float64)
        for s0, seg in pieces:
            y[s0:s0 + len(seg)] = seg
        out = os.path.join(OUT_DIR, short) if OUT_DIR else os.path.join(SH, short, 'audio', 'vo')   # --out: a dry run
        os.makedirs(out, exist_ok=True)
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
        rec = {'file': os.path.relpath(os.path.join(SH, short, 'audio', 'vo', 'vo.wav'), SH), 'sr': SR, 'duration': round(N / SR, 3),
               'target_s': vo.load_script()['shorts'][short]['target_s'], 'voice': vo.VOICE, 'model': vo.MODEL,
               'word_timing': f'CTC forced alignment ({vo.CTC_MODEL}) + energy refine (Ep01\'s)',
               'head_s': head, 'tail_s': TAIL[short], 'gap_s': GAP, 'row_gap_s': ROW_GAP,
               'sentence_gap_range_s': list(SENT_NEWEST if BATCH in NEWEST else SENT),
               'beat_s': {k: v for k, v in BEAT.items() if k in {l['id'] for l in L}}, 'holds': {k: {'gap_s': v[0], 'why': v[1], 'max_s': MAX_HOLD.get(k)} for k, v in HOLD.items() if k in {l['id'] for l in L}},
               'level': {'how': ("each line 70 % of the way to the median loud level of all the Shorts' picks; one peak gain for all "
                                 "(the loudest Short peaks at -3 dBFS); the mix sets the level") if BATCH == SHORTS else
                                (f"each line 70 % of the way to the median loud level of {short}'s own picks (its own batch, so "
                                 "Shorts 01-03 never change); one peak gain, the peak at -3 dBFS; the mix sets the level"),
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


def batch_of(args):
    """Shorts 01-03 (the default, as before), or Short 04, 05, 06, 07 or 08 when it or one of its S4_ ... S8_ ids is
    named; one batch at a time"""
    hit = [b for b, pre in ((S04, 'S4_'), (S05, 'S5_'), (S06, 'S6_'), (S07, 'S7_'), (S08, 'S8_'))
           if any(a in b or a.startswith(pre) for a in args)]
    old = any(a in SHORTS or re.match(r'S[123]_', a) for a in args)
    if len(hit) + old > 1:
        raise SystemExit('one batch at a time: Shorts 01-03, short04, short05, short06, short07 or short08')
    return hit[0] if hit else SHORTS


if __name__ == '__main__':
    os.makedirs(vo.TAKES, exist_ok=True)
    vo.pick = pick
    BATCH = batch_of(sys.argv[2:])
    if '--out' in sys.argv:
        OUT_DIR = os.path.abspath(sys.argv[sys.argv.index('--out') + 1])
    {'plan': cmd_plan, 'speak': cmd_speak, 'retake': cmd_retake, 'check': cmd_check, 'assemble': cmd_assemble}[sys.argv[1]]()
