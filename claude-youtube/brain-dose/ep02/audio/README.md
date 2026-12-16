# Brain Dose Episode 02: narration

The narration of "Is Your Past Really Controlling You?": 973 words on Episode 01's voice (Quiet Essayist,
`voice_6hu17124neiz` on `gemini-3.8-flash-tts`). The contract is `design/NARRATION.md`. Nora's sung line is in
`audio/sung/` with its own README; nothing here touches it.

This is v3 with its second pass, two edit passes on the second delivery (16 December): the same 49 picks cut again, no
new take and no request (see "v3" and "Second pass" below). The second pass answers the verifier's X1-X9: mouth clicks
next to words softened, `on` moved off clicks and closures, N32c's +1 dB taken out. It moves no word time and no edit
point. After the first delivery, the director had the six unspent requests sent as takes 7-9 of the
two lines that were flagged. N31 is now right (t8). **N19 is still not right**: after nine takes none has both the
"and" of "two thousand and nine" and all three names, so it stays at t2 (names right, no "and"). The budget is spent:
183 of 183 requests, and the tool sends no more. The length is done one way the contract does not describe; that is
set out below.

## Files

| File | What it is |
|---|---|
| `audio/vo/script.json` | 49 lines in 36 rows, the styles as sent, the 15 holds with head and tail. Word for word the recording copy (draft 02, pages 10-11); `plan` compares them |
| `audio/vo/takes/` | 183 takes as the service returned them (24 kHz, 16-bit, mono), `N<row><letter>_t<n>.wav`, and the ledger `requests.jsonl` |
| `audio/vo/check.json` | every take's measures, flags, what Whisper heard, the pick and its reason; `ep01_voice` (the limits) and `length` (the length pass) |
| `audio/vo/vo.wav` | the track: 48 kHz, 24-bit, mono, 486.512 s, peak -3.0 dBFS |
| `audio/vo/words.json` | 973 words: `w`, `t0`, `t1`, `line`, `row`, and (v3) `on`, `off`; N19's "and" also has `"spoken": false` |
| `audio/vo/lines.json` | each line's start, end, take, alternates, reason, the silence after it and what it is for, its row's scripted time, (v3) `audible_start`, `audible_end`, `sentence_gaps[].set`, `head_trim_s`; `rows`, `holds` (with `audible_quiet_s`), `pace`, `five_minutes`, both Whisper passes; (v3) `audible` (the on/off method; second pass: `on_second_pass` and `moved_second_pass`, every `on` the second pass moved), `clicks` (done, each with its `cut_db`, `fade_ms`, `peak_after_dbfs` and, near a word, `near`; and refused), `word_fix` |
| `audio/vo/proof.json` | (v3) every picked take found again in the track, block by block: what is missing and where (F2) |
| `tools/vo_ep02.py` | the tool: `plan`, `speak`, `check`, `retake`, `assemble`, `verify` |
| `tools/vo_ep02_proof.py` | (v3) writes `proof.json` |

## Measured on the delivered files (`verify --rows`, 16 December, after the second pass)

| | |
|---|---|
| Words | 973 in `words.json`, the script's own, in order; no word overlaps the next. One is not spoken: N19's "and" (zero length, `"spoken": false`) |
| Whisper, whole track | 0 errors of 973. This reading is not robust: see N36 under "Picks that were hard", and the second pass, where softening 79 clicks more deeply made Whisper write "her her" at a row gap in which no sample had changed |
| Whisper, row by row | 0 errors in 36 rows |
| Last word ends | 8:05.012 (target 8:05.000). The gap is one figure kept to the millisecond, and 26 gaps of 1.392 s land 12 ms after the target |
| Between-row gap | 1.392 s x 26 (range 0.85-1.40) |
| "You've been here for five minutes" | starts 5:06.472 (window 5:00-5:15) |
| Holds | all 15, head and tail: 0 ms from the table, measured word to word (`t1` to the next `t0`). As heard, off to on, see "Things to know" |
| Between lines of a row | 0.550 s x 7 |
| Sentence breaks inside takes | 60. The quiet the tool leaves between a word's tail and the next word's onset is 0.589-0.700 s (the reads paused 0.68-1.66 s). Word to word in `words.json` they are 0.590-0.740 s; as heard (off to on) 0.480-0.695 s |
| Pauses inside sentences | 119 quiet runs over 0.30 s (10 ms frames under the line's loud level - 45 dB) were cut to 0.25 s of quiet in 43 lines; they were 0.31-1.58 s, 45.3 s in all. Word to word, 91 gaps inside sentences are still over 0.30 s (longest 0.89 s, N34 "line," to "her"); off to on, 56 (longest 0.86 s) |
| Pace | 142.9 wpm in-line over the whole; the 44 lines held to the band run 127.0-168.2 wpm |
| Outside 125-170 wpm | N14 192 (hook, 5 words), N32b 227 (hook, 5 words), N32c 201 (hook, 7 words). No held line is outside |
| Voice | picks' pitch 84.6-101.5 Hz (Ep01's limits 82.1-102.1), timbre at most 4.71 dB from Ep01's (limit 5.42) |
| Loudness | -22.1 LUFS integrated, LRA 5.4 LU, sample peak -3.0 dBFS, true peak -3.0 dBFS (ffmpeg `ebur128=peak=sample+true`); the same as v2. By line (BS.1770-4 gating on each line's own samples) the median is -22.11 LUFS; N32c is -21.82 (37th quietest of 49) |
| on / off | `t0 - on`: median 3 ms, 95th percentile 73 ms, at most 152 ms, least -33 ms. `off - t1`: median -2 ms, 95th percentile 92 ms, at most 293 ms, least -138 ms |
| Clicks | 125 softened in pauses (12.0-28.1 dB; sample peaks after -61.2 to -37.2 dBFS), none with its ramps inside any spoken word's `on`..`off`; 40 refused (second pass, item X1) |
| Proof | no take audio at or above -40 dB re its line's peak is missing anywhere inside a line (`proof.json`): 63,174 blocks checked, 38 under 0.95, 16 of them there under a fade, 22 removed, all in the first 55 ms of four takes before the line's cut (v3, item 2); the same blocks as v3 |

Whisper's spellings of the names, counted as the same sounds: Anne Hackman, Frieda McManus, Lovabond, Aaron (Erin)
Minard, Stefan Hoffman, Alina Hay, Allison Woodbrooks (Wood Brooks in the whole-track pass).

`verify` prints FAIL on one check: the flagged pick N19 (the year without its "and"). Everything else passes.

## Not right

**N19** (row 19, "Peter Lovibond ... tested that question in two thousand and nine. ..."). No take of nine has all of
it. The picked take, t2, says the year as "two thousand nine": the "and" is not spoken. `words.json` keeps the word,
so it still has the script's 973, but marks it `"spoken": false` with no length, at 255.462 s, where "thousand" ends
and "nine." begins. v2 gave it 255.484-255.664 s, which was really the join of "thousand" and "nine". The v3 times are
measured on the track (`word_fix` in `lines.json`): the nasal that ends "thousand" and starts "nine" runs
255.400-255.525 s and is split at its middle; the vowel of "nine" starts at 255.525 s; the voicing ends at 255.760 s,
the last 10 ms frame above the loud level - 32 dB (the aligner's own rule for a word end). So "thousand" is
255.144-255.462 s, "and" 255.462 s (not spoken) and "nine." 255.462-255.760 s. Cue the year on "two" or "thousand",
never on "and". The names in t2 are right: LUV-uh-bond, MIN-erd, MEN-zeez. All nine, as the phoneme recogniser
hears them:

| Take | Year | Lovibond | Minard | Other |
|---|---|---|---|---|
| t1 | "and" said | two syllables, "Lovebond" | "muh-NARD" (Whisper: Menard) | |
| t2 (picked) | no "and" | LUV-uh-bond | MIN-erd | 136.4 wpm, 95.8 Hz |
| t3 | no "and" | LUV-uh-bond | "MAY-nard" | pitch 110.0 Hz, over the limit |
| t4 | no "and" | LUV-uh-bond | "MY-nard" | second sentence jumps to 125.7 Hz |
| t5 | "and" said, reduced | LUV-uh-bond | "MY-erd", no n (Whisper: Mayard) | |
| t6 | no "and" | "LAH-vuh-bond" | "muh-NARD" | |
| t7 | "and" said, reduced to "'n'" (0.08 s) | LUV-ee-bond | "MIN-ert": the last consonant is unvoiced (Whisper: Minnert) | 127.2 wpm, 95.2 Hz, timbre 1.35 dB; earshot's best of the nine |
| t8 | "and" said, clearly | two syllables, "Lovebond" | MIN-erd | 124.7 wpm, 0.3 under the band |
| t9 | no "and" | "LEV-uh-bond" (Whisper: Levibond) | MIN-erd | 131.7 wpm, 91.2 Hz |

Menzies is MEN-zeez in all nine.

Takes 4-6 asked for the year in full and for LUV-ih-bond in the style direction. That did not decide either: the "and"
was said in one take of the three with the hint and in one of the three without. Takes 7-9 were therefore steered in
the text itself (below):
the surnames spelt as they sound and the year written with its "and" set apart. The "and" was then said in two of
three, Minard came out MIN-erd or MIN-ert in all three, and Lovibond came out right in one.

The director's rule for this set: if no new take has both the "and" and all the names, keep t2, names first. That is
what was done. **t7 is the near miss** and is worth a listen against t2: it has the "and" (short), Lovibond and
Menzies, and only the "d" of Minard is hard. If it is good enough by ear, the swap is `'N19': 7` in `PICKS`, then
`check N19` and `assemble`; the line is 0.89 s longer and the between-row gap would take that up (about 1.357 s).
`WORD_FIX` (N19's year by measurement) is for t2 only and must then be removed. No further take can be recorded
inside the budget.

## Done differently from NARRATION.md

1. **The length is reached with slower takes as well as the gap.** With the best-scored pick of every line the
   narration reads at 147 wpm and the last word ends at 7:53.6 even with the between-row gap at 1.40 s, and "five
   minutes" starts at 5:00.5. Nothing is stretched, so `check` ends with a length pass: a line gives up its
   best-scored take for a slower take of its own, only a clean one (no flag, no word error), cheapest in score for
   each second won, until the last word is within half a second of 8:05 at the widest gap. Seven lines moved:

   | Line | Scored pick | Used | Won |
   |---|---|---|---|
   | N01a | t1, 159 wpm | t3, 135 wpm | 1.68 s |
   | N04 | t5, 138 wpm | t4, 127 wpm | 1.04 s |
   | N05 | t1, 162 wpm | t3, 147 wpm | 1.18 s |
   | N06 | t1, 151 wpm | t3, 134 wpm | 1.41 s |
   | N11 | t3, 155 wpm | t2, 145 wpm | 0.77 s |
   | N33 | t1, 163 wpm | t3, 127 wpm | 2.79 s |
   | N35 | t2, 165 wpm | t3, 128 wpm | 2.84 s |

   All seven are inside every limit. `check.json` keeps each line's best-scored take as `scored_pick` and the trade
   as `for_length`. The pass ran once, for the first delivery. Its seven moves are now fixed in the tool
   (`LENGTH_FIXED`), so that the second set of retakes changed no pick but N31's. N31's new take is 0.75 s longer
   than the old one, which brought the gap for 8:05 from 1.420 s (outside the range, held at 1.400) to 1.392 s.
2. **A question longer than 8 words is held to the pace band.** The acceptance list frees "a short question or a
   hook". N07b (12 words) and N31 (14 words) were therefore flagged and retaken; both are now in the band (168 and
   166 wpm).
3. **The first round was sent in three sittings, and the pace cue was set per take.** The first 12 lines went out with
   the planned styles and were measured at once. Lines with no pace cue read at 180-240 wpm. The styles of the lines
   not yet sent were then changed: most carry Ep01's measured-pace cue, and many its slow cue on one or two of the
   three takes, which read about 14 % slower. `script.json` (`style`, `styles`) and the ledger hold what each
   request carried.
4. **Takes 7-9 were sent with the text spelt to steer the read.** The words are the script's; the tool refuses a
   text that does not normalise to the script's words (`same_words`). The ledger's `text` is what was sent:

   | Take | Text as sent (the part that differs) | Style |
   |---|---|---|
   | N19 t7 | "Peter Luvvibond, ... Erin Minnerd, ... in 2000 and nine." | clear, matter-of-fact, low and even, at a relaxed, measured pace; the surname Luvvibond is said LUV-ih-bond, Minnerd is said MIN-erd with the stress on MIN, and Menzies is said MEN-zeez; the year is said in full, "two thousand and nine", with the word "and" |
   | N19 t8 | "Peter Luvvibond, ... Erin Minnerd, ... in two thousand and-nine." | the same |
   | N19 t9 | "Peter Lovibond, ... Erin Minnerd, ... in 2000 and nine." | the same, but "the surname Lovibond is pronounced LUV-ih-bond" |
   | N31 t7, t9 | "And what do you never get to find out, if you keep closing it?" (a comma) | clear, matter-of-fact, slow and plain, low and even, at a slow, deliberate pace |
   | N31 t8 | the same | calm, quiet, slow and plain, low and even, at a slow, deliberate pace |

   `script.json` keeps the script's text for both lines.
5. **The ledger has two lines a request.** A `sent` line is written before the request goes out and a result line
   after. The budget counts the `sent` lines, so a failed or killed request would still have counted.
6. **`verify` is an added command.** It measures the acceptance list on the delivered files alone.
7. **Names are also read by a phoneme recogniser** (`facebook/wav2vec2-lv-60-espeak-cv-ft`, cached locally), since
   Whisper writes a familiar spelling whatever was said.

## Requests

| Round | Requests | Lines |
|---|---|---|
| First round, takes 1-3 | 147 (sittings of 36, 12 and 99) | all 49 |
| Retake round, takes 4-6 | 30 | N04, N07a, N07b, N10a, N13, N19, N21, N28c, N31, N34 |
| Second set, takes 7-9 (the director, 16 December) | 6 | N19, N31 |
| v3 edit pass (16 December) | 0 | none |
| Second pass (16 December) | 0 | none |
| Total | 183 of a budget of 183 | |

No request failed and none was refused. Nothing was sent twice. The budget is spent: every take the tool can ask for
is in the ledger, and a request past 183 is refused in code.

After the first round ten lines had no clean take: seven for pace (172-240 wpm), N13 for pace and pitch, N28c for
pitch, N19 for the year. The retake round cleared eight of them and the second set cleared N31. Nine picks are
retakes (N31's is from the second set); forty are from the first round.

## Picks that were hard

- **N19**: above.
- **N31** (row 31, "And what do you never get to find out if you keep closing it?"). The pick is t8: 5.05 s for 14
  words, 166.3 wpm, 99.7 Hz, timbre 3.31 dB, no flag, heard word for word. It is the one take of nine inside both the
  band and Ep01's pitch limits. t7 is 171.8 wpm and 106.3 Hz, t9 is 191.8 wpm and 105.1 Hz; both miss on pace and on
  pitch. Of takes 1-6 only t3 was in the band, at 106.9 Hz. One thing to know about t8: it paused 0.82 s at the comma
  after "find out", and the edit that every line gets (a quiet run over 0.30 s inside a sentence is cut to 0.25 s)
  took that pause down. As read the take is 147 wpm; as it sits in the track it is 166 wpm.
- **N36** (the last line). Kept at t2, the best-scored take, by hand (`PICKS`). The slower t3 that the length pass
  would have taken is heard by Whisper as "no say in who left" once it sits in the track, though as "who laughed" on
  its own. t2 is heard as "laughed" on its own, by row and in the delivered track. That reading is not robust: in a
  trial assembly whose between-row gaps differed from the delivered ones by half a millisecond, Whisper wrote "who
  left" for t2 as well and added a "thank you" in the silence of the tail (3 errors of 973). The audio of the line
  was the same. The phoneme recogniser hears "laughed" (l-ae-f-t) in both takes.
- **N12a**. t2 opens "Alfred" on a breathy onset; the recogniser is unsure of the first vowel (Whisper and the
  spelling recogniser both write "Alfred"). t1 and t3 open cleanly but score lower (84.9 Hz, 160-167 wpm). t2 kept.
- **N28a**. t2 was first scored as two word errors because Whisper wrote "Woodbrooks"; that is now counted as the
  same sounds, and t2 is the pick.
- **N13** (the sincere row). The three first takes, sent as "warm, inviting", were all fast and high (191-198 wpm,
  104.5-105.1 Hz). The pick is a retake sent as "plain, perfectly sincere, low and even": 161 wpm, 93.6 Hz.

## Things to know when cutting to it

- **v3 moves no word time but N19's year.** Every `t0` and `t1` is the v2 value to the millisecond except "thousand"
  (t1 22 ms earlier), "and" (now zero length at 255.462 s) and "nine." (t0 202 ms earlier, t1 4 ms earlier). The lines'
  starts and ends, the holds and the act cuts (`design/acts.json`) are unchanged. The file is the same length,
  486.512 s. The second pass moves no word time at all.
- **Against the first delivery every time after row 1 moved.** The between-row gap went from 1.400 to 1.392 s, so
  each row starts 8 ms earlier than the one before it did ("five minutes" is 0.128 s earlier); from row 32 on, N31's
  new take, 0.75 s longer, outweighs that (the last word is 0.542 s later, and so is the end of the file).
- **`t0`/`t1` are the aligner's; `on`/`off` are what is heard** (the known exceptions are listed under "Second pass",
  X3). Hang a cue that must land with the sound on `on` (frication, a burst or aspiration can start up to 152 ms
  before `t0`, median 3 ms; where the aligner's `t0` is early, `on` can be up to 33 ms after it) and an end on `off` (a
  stop's release or a decay can run up to 293 ms past `t1`; inside a phrase a word's `off` is the next word's `on`).
  The method is under v3, item 4, and the second pass. `src/sync.js` passes only `w`, `t0`, `t1`, `line` and `row` to
  `src/vo_timing.js`, so a page that wants `on`/`off` reads `audio/vo/words.json`; 136 `on` times changed in the
  second pass.
- **A hold is measured from the last word's end in `words.json`.** As heard (`audible_quiet_s`, the next line's first
  `on` minus the line's last `off`) the holds are: head 0.995 s; after N01a 3.724, N02a 3.755, N04 2.980, N05 2.971,
  N10b 1.455, N13 4.784, N14 1.428, N17 1.291, N23a 3.045, N28b 1.984, N30 1.420, N31 1.960, N32a 1.088, N32b 1.046,
  N34 1.652; tail (after N36) 1.433 s. The second pass moved two of them: the head, as "Imagine"'s `on` went from
  0.968 to 0.995 s, and after N32a, as "That"'s went from 427.212 to 427.232 s. The largest shortfalls are after N23a
  ("right": 0.155 s), N34 ("asleep": 0.148 s) and N30 (0.080 s). After N32a a soft breath (not a word) starts about
  0.18 s ahead of "That was the play button": the quiet at 40 dB under the loud level is 0.92 s there.
- **The rows drift from the script's times** by up to 6.1 s (table below). Rows 2-13 start 3.1 to 4.7 s late; rows
  19-24 and 32-33 start 2.4 to 4.1 s early. Row 14 is 6.1 s late because the script's row 13 window (13 s) is shorter
  than its 29 words and 4.8 s hold.
- **Teleology** is said "tee-lee-OL-uh-jee" in the pick.
- The level is set for the mix to change: each line 70 % of the way to the picks' median loud level, peak at -3 dBFS.
  v3 lifted N32c 1 dB; the second pass took that out again (X4).
- **Not every cut is in silence.** Inside takes, 119 quiet runs over 0.30 s were cut to 0.25 s (10 ms frames under
  the line's loud level - 45 dB, so a cut takes only room noise, breath or the very end of a decay at that level;
  `proof.json` checks audio down to 40 dB under the peak, not below), and every sentence break
  was set to 0.70 s of quiet or less (the reads paused 0.68-1.66 s). In v2, 4 of the 20 break cuts took speech (v3,
  item 2); in v3 none does. The long pauses inside sentences that the 0.25 s rule left are kept as read (91 word gaps
  over 0.30 s).
- **The silences between lines are digital zero** (17.1 % of the track's samples). Room tone is for the mix.

## v3 (16 December): the edit fixes

No new take and no request: the same 49 picks, cut again from the takes on disk. Findings F1-F9 of the checkers:

1. **N25's pop is gone (F1).** The raw take `N25_t2.wav` opens with a low-frequency pop (one ~5 ms cycle at
   0.020-0.036 s, 97 % of its energy under 300 Hz). In v2 it sat at 329.892 s, sample peak -5.8 dBFS, 54 ms before
   "Then". The line now starts 45 ms later in its take (`HEAD_TRIM`, at a zero crossing: 2205 samples at 48 kHz,
   45.9 ms), with the usual 10 ms fade-in. "Then" keeps 329.946 s. From 329.85 s to "Then" the sample peak is now
   -23.1 dBFS (the "th" itself), and under 150 Hz -34.5 dBFS (v2: -14.9 dBFS).
2. **No sentence break cuts speech (F2).** v2 cut or padded each break at the quietest 10 ms between the aligner's
   word end and the next word's start. For a word ending in a stop that is the closure, so 4 of the 20 cuts took
   speech: the /k/ releases of "public." (N01a) and "shock?" (N21), two creak pulses after "row." (N07a), the first
   8-10 ms of "And" (N06). v3 keeps each break's length to the sample (v2's own count, so no word moves) and chooses
   only where the samples go: cuts and pads sit in quiet runs at least 20 ms after the word's tail (release, decay
   or creak, looked for up to 0.20 s past the aligner's end), at least 60 ms before the next onset, and at least
   20 ms from any 10 ms frame whose sample peak reaches the line's peak - 40 dB. 20 breaks are cut and 40 padded
   (`sentence_gaps[].set`).
   **The proof** (`tools/vo_ep02_proof.py`, written to `proof.json`): each picked take is resampled 24 to 48 kHz
   (polyphase) and found again in the track by normalised cross-correlation, first its loudest 200 ms, then every
   10 ms block (5 ms hop) whose sample peak is at or above -40 dB re the take's peak, in order, within 1.5 s of the
   block before. A block is there if it correlates at 0.95 or more. A block that is not there whole is tested in
   2.5 ms pieces as the take under a gain that changes linearly across the piece (a fade); a piece passes at 0.95.
   Softened clicks (item 6) are undone first. On the v2 track it finds exactly the four losses above (take times
   N01a 6.80-6.89 s, N06 7.875-7.935 s, N07a 7.44-7.865 s, N21 6.325-6.40 s) and nothing else inside a line. **On v3
   nothing is missing inside any line.** 22 blocks are missing in all, every one from the first 55 ms of four takes,
   before the line's cut begins, and the same in v2: ticks at the very start of the takes of N01a (0-25 ms of take,
   up to -22.1 dB re the take's peak), N12a (0-40 ms, up to -33.5 dB) and N29 (0-20 ms, up to -32.1 dB), 100 ms or
   more before each voice, and N25's pop (0-55 ms, item 1). They are not speech and are left out on purpose. Every
   other block under 0.95 is there under a fade: a line's 10 ms fade-in or 40 ms fade-out, or an edit's.
3. **Lines that begin in their voice start at the take's first sample.** When the cut's start (40 ms before the
   voice, at a zero crossing) lands within 10 ms of the take's first sample (`TAKE_HEAD_MAX`), the line now starts at
   sample 0 with the same 10 ms fade-in. N09a's "In" is at -20 dB re the take's peak from sample 0, and v2 left out its
   first 2.2 ms. 44 lines start 1-141 samples (at most 2.9 ms) earlier in their take; no word time moves (a line is
   placed by its first word's `t0`).
4. **`on` and `off` (F4).** Two times per word, measured on `vo.wav` in 10 ms Hann frames every 5 ms, `t0`/`t1`
   untouched (`lines.json` `audible` has the full text). Per line, a frame is sound if its broadband level, or its
   level above 2.5 kHz, is within 45 dB of the line's loud level in that band (the 95th percentile of its frames that
   are not digital zero) and 12 dB over that band's floor; the walks follow envelopes median-filtered over 25 ms, so a
   click cannot carry one. A frame more than 25 dB under the word's own nearby peak is weak.
   - `on` after a pause: from `t0` back over sound (quiet under 15 ms bridged), at most 30 ms of weak frames running
     (weak frication is allowed only before a word spelt with a first fricative or h; before any other word it is a
     breath), stopping at a dip once the level rises 6 dB over it for 15 ms, no earlier than the previous word's `t1`
     nor 0.30 s before `t0`. A word spelt with a first stop then reaches back to its own burst (up to 60 ms before
     `t0`); with a first p, t or k, to the earliest 10 dB step in one 5 ms frame up to 100 ms before its voice.
   - `on` inside a phrase (no gap, sound across `t0`): `t0`, except for a word spelt with a first fricative, which
     goes back over frication (the band above 2.5 kHz within 35 dB of its loud level and not under the band below
     1 kHz) no further than the middle of the previous word; frication shared with a previous word that ends in one
     ("Let's see") is split at its middle.
   - `off`: from `t1` on over sound (quiet under 30 ms bridged; at most 60 ms of weak frames; stopping at a dip once
     the level rises 6 dB over it for 15 ms). After a word spelt with a final stop, over the closure to a release: the
     first rise of 10 dB in one 5 ms step within 0.24 s, 15 dB over the closure, then on to where it falls 20 dB
     under its peak within 0.15 s (further bursts within 50 ms join it). Never past the next word's `on`, nor 0.30 s
     past `t1`. A word not spoken has `on = off = t0`. `audible_start`/`audible_end` of a line are its first `on` and
     last `off`.
   - **Checked by eye**: 40 words on spectrogram crops (0.9 s, 0-10 kHz, with a level strip), stratified through the
     track: 10 after a pause (`on`), 10 fricative-initial inside a phrase (`on`), 10 stop-final (`off`), 10 others
     (`on`). 39 are right as drawn. One is uncertain: "spent" (N01a) has `off` 3.672 s, 222 ms after `t1`, on a 5 ms
     transient at -48.6 dBFS sample peak (15 dB over the closure) 40 ms before "her"; it may be the held /t/'s release
     or a mouth click, and the voicing ends at about 3.50 s. "excited" (N28b) has `on` 152 ms before `t0`, the largest
     lead, and that is right: the aligner put `t0` at the /k/ burst and the first vowel sits before it. 13 more words
     with the longest leads outside fricatives and stops were then cropped: 12 right (nasal or glide murmurs, /h/,
     breathy vowel onsets, "Follow"'s long /f/) and one wrong: "Most" (N09b) had `on` 138 ms early, on a breath. The
     weak-frication rule above was changed for it and the track re-assembled: 23 words' `on` or `off` moved (18 later,
     5 earlier, by 4-105 ms); the audio is bit-identical. "Most" is now 133.379 s, 33 ms before `t0` and still about
     40 ms before its voice, in the breath. One side effect: "You" (N10a) moved 19 ms earlier, to 140.142 s, about
     20 ms before its voice and onto a click (item 6). The 7 voiceless-stop words with leads over 70 ms were cropped
     last: 4 are right (a burst standing apart from the vowel: "Tonight", "can", "closing", "to"), one is doubtful
     ("tested", N19, `on` 253.811 s at the end of a breath, about 40 ms before its burst) and two are wrong, on a
     click or tick in the quiet before the word: "ten" (N30, `on` 401.632 s, 134 ms before its burst at `t0`
     401.766 s) and "trying" (N33, `on` 437.755 s, about 80 ms before its burst at `t0` 437.838 s). The rule that
     reaches back to "the earliest 10 dB step up to 100 ms before the voice" cannot tell a mouth click from a burst.
     v3 listed as wrong or doubtful the `on` of "ten" (N30), "trying" (N33), "tested" (N19), "Most" (N09b) and "You"
     (N10a), and the `off` of "spent" (N01a). **The second pass fixed the five `on` times** ("Second pass", X3);
     "spent"'s `off` is unchanged and still doubtful.
   - **Against Whisper**, word starts from a row-by-row pass (under the lock): Whisper's starts lead the sound (median
     100 ms before `on`, 90th percentile 388 ms; after a pause they often sit in the pause), so they catch only gross
     errors. 945 of the 972 spoken words were matched. `on` is nearer Whisper's start than `t0` is for 817 of them and
     farther for 112; no `on` is more than 243 ms before Whisper's start ("audience", N10a, where Whisper is late).
5. **N32c +1 dB (F5), taken out in the second pass (X4).** v3 raised its loud level (95th percentile of 10 ms
   frames) 1.00 dB and its speech RMS 0.96 dB, with a peak-guarded local dip of 0.22 dB to hold it at -3.0 dBFS. That
   made it the loudest line of 49 by BS.1770 (-20.83 LUFS). It is now at its v2 level again.
6. **Mouth clicks (F6).** A click is a run (gaps up to 3 ms joined) of 1 ms sample peaks, broadband or above 2 kHz,
   20 dB over the median of the 61 ms around it (digital zero left out), at least -50 dBFS, at most 15 ms long. One
   is softened by 12 dB (5 ms raised-cosine ramps) only when all of it, padded 2 ms, lies inside a pause (a word's
   `off` to the next `on`) with 30 ms to spare on both sides, and not within 50 ms after a stop-final word's `off`,
   240 ms after one whose release was not found, or 100 ms before a word spelt with a first p, t or k. (The second
   pass changed this rule; the figures in this item are v3's, and "Second pass", X1, has the new ones.) **74 were
   softened** (sample peaks -49.2 to -17.1 dBFS, 20-51 dB over their surroundings) and **57 refused**: 49 for under
   30 ms to spare, 6 as a possible release, 2 as a possible burst. `lines.json` `clicks` lists each with its time,
   level, neighbours and reason. The checkers' list: 436.769 s done (436.763, -19.3 dBFS); 281.061/281.067 done
   (281.063-281.073, -23.9 dBFS); 354.84 done (354.843-354.859, -17.9 dBFS; nothing over -54 dBFS after it up to
   354.90); 395.341 done (395.342, -25.7 dBFS); 140.144 not done (a -15.0 dBFS click 15-25 ms before the voice of
   "You": under 30 ms to spare, and now inside that word's `on`); **437.763 not done, wrongly**: the `on` rule took
   it as the burst of "trying" (item 4), so it never counted as inside a pause; by eye it is a mouth click
   (-19.8 dBFS) about 75 ms before the burst, with the quiet of a pause on both sides (softened in the second pass,
   X2); 138.756 not done (the onset of "Think"); 159.467 not a click (a sustained, unvoiced -28 dBFS sound of 40 ms
   or more between "ask" and "what", likely a breath); 463.907 not a click (steady noise at about -50 dBFS). The
   loudest refused: 417.251 (-8.7 dBFS, possibly the release of "slept"), 363.996 (-10.2, 11 ms before "Alison"),
   343.314 (-10.7, before "and"), 80.277 (-11.9, before "And"), 31.008 (-11.9, before "again."): the ones right
   before a vowel are likely its hard attack. **That was wrong for 80.277 s** (X5): it is a mouth click, 18-31 ms
   before the voicing of "And", with 16 ms of quiet between them. v2's cut had taken it out together with the first
   8-10 ms of "And", and v3's F2 fix (item 2) brought both back. The second pass softens it by 28 dB, and also
   140.144 s and 437.763 s (X1, X2).
7. **Room tone (F7), not done here.** The 50 silences (head, 48 between lines, tail) and the sentence breaks' pads
   are digital zero: 17.1 % of the track's samples. Laying room tone is the mix's. The take's own tone, measured in
   the 421 pauses inside lines that are not digital zero (50 ms windows): RMS median -55.3 dBFS (10th-90th
   percentile -64.1 to -47.2); the quieter half -59.8 dBFS. Its spectrum peaks near 410 Hz, is within 10 dB of that
   peak from about 60 Hz to 1.9 kHz and within 20 dB to 4.2 kHz (band means: 100-300 Hz -90.8 dB/Hz, 1-3 kHz -96.6,
   3-8 kHz -111.6, 8-16 kHz -133.2).
8. **Long pauses inside sentences (F8): left as read**, as asked.
9. **This README (F9).** v2 said all cuts were in silence and quoted the breaks as 0.59-0.70 s; both are corrected
   above.

## Second pass (16 December): the verifier's X1-X9

No new take and no request. The verifier checked v3 and found X1-X9. Each was measured again here before it was
changed. Nothing in the second pass moves a `t0`, a `t1`, a line, a cut or a pad: against v3 every word time is the
same to the millisecond, and against v2 the only words more than 2 ms off are N19's "thousand", "and" and "nine."
(v3, as before). The last word ends at 485.012 s and the file is 486.512 s. The audio differs from v3 in two ways only.
First, the click gains: every differing sample lies inside a softened click's stretch and ramps, v3's or the second
pass's. Second, N32c's level: -0.99 dB RMS over the line, sample peak -3.00 to -3.78 dBFS. The track's integrated
loudness and peaks are as before. `vo_timing.js` and `design/acts.json` are byte for byte the same as v3's but the
md5 line: 12072 frames, 503 s, the final take at 487.0 s.

- **X1 (blocker), the click before "And" at 80.277 s (N06): confirmed, softened by 28 dB.**
  - Measured on v3 in 1 ms sample peaks and 2 ms RMS: a click from 80.277 to 80.290 s, with a sample peak of
    -11.9 dBFS at 80.280 s.
    - Its 2 ms RMS is -21.4 dBFS: -31.5 under 500 Hz and -34.0 over 3 kHz.
    - It decays to -48 dBFS by 80.290 s, then -48 to -56 dBFS (2 ms RMS) until 80.306 s.
    - The voicing of "And" starts at 80.308-80.310 s.
  - In the take, `N06_t3.wav`, it is at 7.882-7.892 s (peak -10.0 dBFS). The track holds the take there at -2.08 dB,
    correlation 1.0000.
  - v2's cut, at take 7.875-7.935 s, removed it together with the start of "And". v3 put both back (F2). v3's click
    rule then refused it as 10 ms before the `on` of "And", and v3's item 6 misread it as an attack (X5).
  - Moving the cut again would break F2's 60 ms margin before an onset, so the click is attenuated instead.
  - The click rule now:
    - The stretch reaches over a click's own decay: 1 ms peaks 6 dB over their median, for at most 10 ms.
    - The cut is 12 dB, or deeper, down to a -40 dBFS sample peak, but never below the median around the click + 6 dB.
    - Nearer a word than 30 ms, a click is softened with 2 ms ramps if:
      - the ramps end 3 ms or more from the word;
      - and 2.5 ms RMS frames run for 10 ms or longer between the click and the word, at 20 dB under the click and
        30 dB under the word's peak.
    - The same dip, 20 ms long, before a word spelt with a first p, t or k shows that the click is not the word's
      burst. v3 refused anything in the 100 ms before such a word.
    - Where two stretches meet, the deeper gain holds (one gain map, not a product).
  - At 80.277 s: the stretch is 80.277-80.293 s, cut 28.07 dB, with 2 ms ramps ending 8 ms before the `on` of "And"
    (80.303 s), after a 15 ms dip. The sample peak is now -40.0 dBFS.
  - In all, **125 clicks are softened** (v3: 74, all still done, and 51 new) and **40 are refused** (v3: 57).
    - The softened clicks are cut 12.0-28.1 dB and end at sample peaks of -61.2 to -37.2 dBFS. 38 are near a word,
      with 2 ms ramps. 31 are cut deeper than 12 dB.
    - The refusals:
      - 25 are under 30 ms from a word with no 10 ms dip;
      - 13 may be a stop's release;
      - 1 has too little room for its ramps;
      - 1 may be a burst.
  - `verify` checks that no softened stretch, ramps included, overlaps any spoken word's `on`..`off`.
  - The loud refusals are unchanged, and each is within a few ms of a word with no dip, most likely its attack or
    release:
    - 417.251 s (-8.7 dBFS): the /t/ release of "slept" running into "on", seen on a crop;
    - 363.996 and 363.985 s, before "Alison";
    - 343.314 s, before "and";
    - 31.008 s, before "again.";
    - 191.328 s, before "I'd";
    - 159.269 and 159.250 s, the release of "ask";
    - 352.247 s, after "works";
    - 317.118 s, after "choir".
- **X2, clicks at 140.144 s (N10a "You") and 437.763 s (N33 "trying"): confirmed, softened, `on` moved.**
  - 140.142-140.147 s: sample peak -15.0 dBFS, all above 2.5 kHz (-75 dBFS under 500 Hz). It is followed by quiet at
    -65 to -70 dBFS (2 ms RMS) from 140.150 to 140.164 s; the voice starts at 140.166 s.
    - Now 140.140-140.153 s is cut 24.97 dB, with 2 ms ramps and a 17.5 ms dip; the peak is -40.0 dBFS.
    - "You"'s `on` moves from 140.142 to **140.166 s**.
  - 437.758-437.766 s: -19.8 dBFS, followed by quiet at -70 to -79 dBFS from 437.770 to 437.832 s; the burst of
    "trying" is at 437.834 s.
    - Now 437.756-437.775 s is cut 20.16 dB, with 5 ms ramps; the peak is -40.0 dBFS.
    - "trying"'s `on` moves from 437.755 to **437.834 s**.
- **X3, `on` early on a separate sound: confirmed and fixed for all but six words.**
  - The v3 rule walked back from `t0` over sound. A click, a thump or the previous word's decay before a closure
    counted as sound.
  - My version of the verifier's audit found 89 such words on v3. The audit flags an `on` that lies before a run of
    20 ms of quiet ahead of the word's main onset, by more than 7.5 ms, where quiet means 2.5 ms RMS under -58 dBFS
    or the word's maximum - 40 dB, whichever is lower.
  - Of the 215 words spelt with a first stop, v3 put 52 `on` times more than 40 ms before `t0`.
  - After a pause, `on` is now moved later past:
    - **a gap**: 10 ms or more (20 ms before a word spelt with a first stop) of 2.5 ms frames at or under the line's
      sound thresholds (broadband, and above 2.5 kHz + 6 dB) between it and the word's first sound at or after `t0`.
    - **a valley**: the level (7.5 ms) falls 10 dB or more from `on` into a minimum 30 dB or more under the word's
      peak, then rises. `on` goes to the start of that rise (3 frames 6 dB over the valley, in either band).
      - For a word spelt with a first stop, the valley test applies only where `on` is at the previous word's end, so
        a stop's own burst is not skipped (a trial without this skipped the /t/ of "to", N27, at 355.922 s).
      - For a word spelt with a first fricative or h, the valley must also be quiet above 2.5 kHz, and `on` goes no
        later than `t0`.
    - A word's `off` is bounded by the next word's `on` as the v3 rule put it, so **no `off` moved**. Without that
      bound, "And" (N25) gained 216 ms and "couldn't" 184 ms, on mouth thumps.
  - 136 `on` times moved, all later, by 9-133 ms (median 33 ms): 82 by a gap, 53 by a valley, 1 by both.
    `lines.json` `audible.moved_second_pass` lists each, with its v3 value.
  - The audit now finds 6 words, with leads of 19-50 ms: "classmates." (N01a), "this?" (N07b), "take." (N15a), "Who"
    (N21), "thumb" (N22) and "they" (N28c). Two are stop closures that are not quiet enough for either test; four are
    weak frication or /h/ onsets.
  - Two first-stop `on` times are still more than 40 ms before `t0`:
    - "David" (64 ms): the voice bar of the /d/, which is right;
    - "take." (40 ms).
  - Checked by eye on spectrogram crops: 66 of the 136 moved onsets, among them all five of v3's wrong or doubtful
    ones:
    - "ten" is now 401.765 s, at its burst (v3: 401.632 s, on a click);
    - "trying" is 437.834 s;
    - "You" is 140.166 s;
    - "tested" is 253.886 s (v3: 253.811 s, in a breath);
    - "Most" is 133.406 s (v3: 133.379 s).
  - All 66 are right as drawn, with three exceptions:
    - "part" (N15a) is about 10-15 ms early;
    - "Who" (N21) is still in the /h/ rise;
    - "Nora" (N05, 67.120 s) is 17 ms after a 7 ms low pulse that v3 had used (67.103 s).
  - Where the aligner's `t0` is early, `on` can now be after `t0`, by at most 33 ms ("we're" in N08, whose `t0` sits in
    the /z/ of "ways"; checked).
  - The `t0 - on` statistics are now: median 3 ms, 95th percentile 73 ms, most 152 ms, least -33 ms.
  - The tool's text in `lines.json` says 60 crops; the last 6 were made on the delivered track.
- **X4, N32c +1 dB: confirmed, set to 0.**
  - BS.1770-4 per line on v3 put N32c at -20.83 LUFS, the loudest of 49 (its neighbours: N32a -22.31, N32b -22.73,
    N33 -21.27; the line median -22.11).
  - Now it is -21.82 LUFS (37th quietest), with a speech RMS of -21.09 dBFS and a sample peak of -3.78 dBFS.
  - `LINE_TRIM_DB` is empty.
- **X5, this README: done.** v3 item 6 is corrected (80.277 s is a mouth click, now softened). v3 item 4's list of
  wrong `on` times now points here, and the six words left over are named above.
- **X6, a voiced sound before "never" (N31): confirmed, left for the mix.**
  - It runs 409.458-409.505 s, 10-55 ms before the voice of "never" (409.515 s; `on` 409.503 s).
  - 5 ms RMS is -36 to -32 dBFS over 409.460-409.480 s, then -40 to -49 dBFS.
  - F0 is 217-232 Hz (Praat autocorrelation, 5 ms step), and its spectral peaks are at 234, 410 and 516 Hz. The start
    of "never" has 94, 188 and 275 Hz.
  - So it is not the onset of the word: it is a separate sound at about 2.4 times the voice's pitch, 12-16 dB under
    the line's speech RMS (-20.85 dBFS). From the measurement, a listener would likely hear a brief chirp just before
    "never".
  - At 45 ms and voiced, it is not a click to the tool (15 ms at most), and nothing in the tool removes it. It is under
    "For the mix" below.
- **X7, quieter clicks: done where the rules reach.**
  - 101.467 s: cut 22.53 dB (-17.5 to -40.0 dBFS).
  - 354.791 s, after "Does": cut 13.72 dB, 2 ms ramps, a 17.5 ms dip.
  - 354.843 s: cut 22.07 dB (v3: 12).
  - 467.573, 467.598 and 467.626 s, before "Can": cut 12.0, 12.0 and 13.94 dB. v3 had refused the first two as
    possible bursts; a 20 ms dip now shows they are not.
  - 436.763 s: cut 20.67 dB.
  - The 95.49, 95.52 and 95.565 s clicks (N07a, between "row." and "She") were already softened 12 dB in v3 and stay
    at sample peaks of -41.3, -40.0 and -40.9 dBFS. They are about 10 dB over the -50 dBFS around them.
  - A -50 dBFS target was tried: 79 clicks deeper, these at -50. The whole-track Whisper pass then wrote "her her" at
    the N22/N23a row gap (296.6-298.0 s), where no sample had changed. The tool was put back to -40, with 0 errors.
    These three are under "For the mix".
- **X8, `on`/`off` just under a frame out: no change, as advised.**
  - They are unchanged from v3:
    - "How" (N07b): `on` 99.216, `t0` 99.218.
    - "a" / "study" (N28a): `off` / `on` 361.320.
    - "Except" (N06): `off` 84.858, `t1` 84.716.
    - "again." (N02b): `off` 31.460, `t1` 31.432.
  - Each is under one frame at 24 fps (41.7 ms).
- **X9, lines that start in voice at the take's first sample under the 10 ms fade-in: no change, as advised.** The
  proof finds those first blocks there under the fade.

**For the mix**

- The 409.46 s chirp (X6): if it is heard, a 15-20 dB dip over 409.455-409.500 s with 3 ms ramps ends before "never".
- The three 95.5 s clicks (X7): if they are heard over the room tone, about 10 dB more.
- The loud refusals (X1): 417.251, 363.996, 343.314, 31.008 and 191.328 s are worth a listen.
- Room tone (v3 item 7): every softened stretch also lowers the room tone under it by 12-28 dB, for 10-25 ms.

## Rows: scripted start, actual start, difference

| Row | Scripted | Actual | Diff | Row | Scripted | Actual | Diff | Row | Scripted | Actual | Diff |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0:00 | 0:01.0 | +1.0 | 13 | 3:02 | 3:05.5 | +3.5 | 25 | 5:32 | 5:29.9 | -2.1 |
| 2 | 0:15 | 0:18.1 | +3.1 | 14 | 3:15 | 3:21.1 | +6.1 | 26 | 5:44 | 5:42.0 | -2.0 |
| 3 | 0:30 | 0:34.3 | +4.3 | 15 | 3:24 | 3:24.2 | +0.2 | 27 | 5:56 | 5:54.4 | -1.6 |
| 4 | 0:39 | 0:42.3 | +3.3 | 16 | 3:41 | 3:41.5 | +0.5 | 28 | 6:02 | 6:01.0 | -1.0 |
| 5 | 0:54 | 0:58.5 | +4.5 | 17 | 3:51 | 3:52.2 | +1.2 | 29 | 6:26 | 6:25.7 | -0.3 |
| 6 | 1:10 | 1:13.8 | +3.8 | 18 | 4:01 | 4:00.3 | -0.7 | 30 | 6:41 | 6:39.8 | -1.2 |
| 7 | 1:23 | 1:27.7 | +4.7 | 19 | 4:10 | 4:07.6 | -2.4 | 31 | 6:50 | 6:48.0 | -2.0 |
| 8 | 1:41 | 1:44.9 | +3.9 | 20 | 4:25 | 4:21.3 | -3.7 | 32 | 6:59 | 6:55.1 | -3.9 |
| 9 | 1:55 | 1:58.9 | +3.9 | 21 | 4:36 | 4:32.3 | -3.7 | 33 | 7:17 | 7:13.1 | -3.9 |
| 10 | 2:15 | 2:18.8 | +3.8 | 22 | 4:50 | 4:45.9 | -4.1 | 34 | 7:29 | 7:27.3 | -1.7 |
| 11 | 2:30 | 2:33.9 | +3.9 | 23 | 5:02 | 4:58.0 | -4.0 | 35 | 7:40 | 7:38.3 | -1.7 |
| 12 | 2:44 | 2:47.7 | +3.7 | 24 | 5:16 | 5:12.2 | -3.8 | 36 | 7:53 | 7:52.3 | -0.7 |

Actual is the row's first word's `t0`, rounded to 0.1 s; unchanged in v3. (`verify` prints the same starts cut to
0.1 s, so some of its figures read 0.1 s lower: row 2 starts at 18.062 s.)

## Rebuild

Run from `claude-youtube/brain-dose/ep02`. `$EP` is the earshot venv python
(`/home/user/leonxlnx/earshot/.venv/bin/python`); the listening models are cached locally and run offline, one job at
a time. The tool imports `pop-test/tools/vo.py`, `ep01/tools/vo_ep01.py` and `ep01-shorts/tools/vo_shorts.py` and
writes nothing under those folders.

| Step | Command | Writes |
|---|---|---|
| Plan, no request | `python3 tools/vo_ep02.py plan` | nothing; compares `script.json` with the recording copy and prints the budget |
| Record (paid; refuses without `--go`, past the budget, or a take already in the ledger; the budget is spent) | `python3 tools/vo_ep02.py speak --go`, `retake --go` | `audio/vo/takes/`, `requests.jsonl` |
| Check and pick | `$EP tools/vo_ep02.py check` | `audio/vo/check.json` (what was already heard is kept, so a re-run only re-scores) |
| Assemble | `$EP tools/vo_ep02.py assemble` | `vo.wav`, `words.json`, `lines.json` |
| Verify | `$EP tools/vo_ep02.py verify --rows` | adds the row-by-row Whisper pass to `lines.json` |
| Proof (v3) | `$EP tools/vo_ep02_proof.py` | `audio/vo/proof.json` |
| The pages' timing | `node src/sync.js vo && node src/sync.js acts` | `src/vo_timing.js`, `design/acts.json` (the director's) |

`retake` sends takes 4-6 of a line, then 7-9 (`RETAKES_2`) if the line already has its 4-6; at most 12 sets of
three in all, and all 12 are used.
