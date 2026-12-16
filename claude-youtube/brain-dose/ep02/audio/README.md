# Brain Dose Episode 02: narration

The narration of "Is Your Past Really Controlling You?": 973 words on Episode 01's voice (Quiet Essayist,
`voice_6hu17124neiz` on `gemini-3.8-flash-tts`). The contract is `design/NARRATION.md`. Nora's sung line is in
`audio/sung/` with its own README; nothing here touches it.

This is the second delivery. After the first, the director had the six unspent requests sent as takes 7-9 of the two
lines that were flagged. N31 is now right (t8). **N19 is still not right**: after nine takes none has both the "and" of
"two thousand and nine" and all three names, so it stays at t2 (names right, no "and"). The budget is spent: 183 of 183
requests, and the tool sends no more. The length is done one way the contract does not describe; that is set out below.

## Files

| File | What it is |
|---|---|
| `audio/vo/script.json` | 49 lines in 36 rows, the styles as sent, the 15 holds with head and tail. Word for word the recording copy (draft 02, pages 10-11); `plan` compares them |
| `audio/vo/takes/` | 183 takes as the service returned them (24 kHz, 16-bit, mono), `N<row><letter>_t<n>.wav`, and the ledger `requests.jsonl` |
| `audio/vo/check.json` | every take's measures, flags, what Whisper heard, the pick and its reason; `ep01_voice` (the limits) and `length` (the length pass) |
| `audio/vo/vo.wav` | the track: 48 kHz, 24-bit, mono, 486.512 s, peak -3.0 dBFS |
| `audio/vo/words.json` | 973 words: `w`, `t0`, `t1`, `line`, `row` |
| `audio/vo/lines.json` | each line's start, end, take, alternates, reason, the silence after it and what it is for, its row's scripted time; `rows`, `holds`, `pace`, `five_minutes`, both Whisper passes |
| `tools/vo_ep02.py` | the tool: `plan`, `speak`, `check`, `retake`, `assemble`, `verify` |

## Measured on the delivered files (`verify --rows`)

| | |
|---|---|
| Words | 973 in `words.json`, the script's own, in order; no word overlaps the next |
| Whisper, whole track | 0 errors of 973 (but see N36 under "Picks that were hard": this reading is not robust at the last line) |
| Whisper, row by row | 0 errors in 36 rows |
| Last word ends | 8:05.012 (target 8:05.000). The gap is one figure kept to the millisecond, and 26 gaps of 1.392 s land 12 ms after the target |
| Between-row gap | 1.392 s x 26 (range 0.85-1.40) |
| "You've been here for five minutes" | starts 5:06.472 (window 5:00-5:15) |
| Holds | all 15, head and tail: 0 ms from the table, measured in `words.json` |
| Between lines of a row | 0.550 s x 7 |
| Sentence breaks inside takes | 60, between 0.59 and 0.70 s |
| Pace | 142.9 wpm in-line over the whole; the 44 lines held to the band run 127.0-168.2 wpm |
| Outside 125-170 wpm | N14 192 (hook, 5 words), N32b 227 (hook, 5 words), N32c 201 (hook, 7 words). No held line is outside |
| Voice | picks' pitch 84.6-101.5 Hz (Ep01's limits 82.1-102.1), timbre at most 4.71 dB from Ep01's (limit 5.42) |

Whisper's spellings of the names, counted as the same sounds: Anne Hackman, Frieda McManus, Lovabond, Aaron (Erin)
Minard, Stefan Hoffman, Alina Hay, Allison Woodbrooks (Wood Brooks in the whole-track pass).

`verify` prints FAIL on one check: the flagged pick N19 (the year without its "and"). Everything else passes.

## Not right

**N19** (row 19, "Peter Lovibond ... tested that question in two thousand and nine. ..."). No take of nine has all of
it. The picked take, t2, says the year as "two thousand nine": the "and" is not spoken. `words.json` still carries the
word; the aligner gives it 255.484-255.664 s, which is really the join of "thousand" and "nine". The names in t2 are
right: LUV-uh-bond, MIN-erd, MEN-zeez. All nine, as the phoneme recogniser hears them:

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
No further take can be recorded inside the budget.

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
  after "find out", and the edit that every line gets (a silence over 0.30 s inside a sentence is cut to 0.25 s) took
  that pause down. As read the take is 147 wpm; as it sits in the track it is 166 wpm.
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

- **Every time after row 1 moved against the first delivery.** The between-row gap went from 1.400 to 1.392 s, so
  each row starts 8 ms earlier than the one before it did ("five minutes" is 0.128 s earlier); from row 32 on, N31's
  new take, 0.75 s longer, outweighs that (the last word is 0.542 s later, and so is the end of the file).
  `words.json` and `lines.json` are rewritten; `src/vo_timing.js` needs writing again from them.
- **A hold is measured from the last word's end in `words.json`.** The aligner closes a word at a final stop, so the
  release can sound a little into the hold. The quiet as heard (40 dB under the loud level) is shorter than the
  table by 0.18 s after N14 ("hook"), 0.16 s after N23a ("right") and 0.14 s after N34 ("asleep"). After N32a it is
  0.18 s shorter because a soft breath starts ahead of "That was the play button". At the other eleven holds the
  difference is 0.07 s or less.
- **The rows drift from the script's times** by up to 6.1 s (table below). Rows 2-13 start 3.1 to 4.7 s late; rows
  19-24 and 32-33 start 2.4 to 4.1 s early. Row 14 is 6.1 s late because the script's row 13 window (13 s) is shorter
  than its 29 words and 4.8 s hold.
- **Teleology** is said "tee-lee-OL-uh-jee" in the pick.
- The level is set for the mix to change: each line 70 % of the way to the picks' median loud level, peak at -3 dBFS.
- Inside takes, 119 hesitations longer than 0.30 s were cut to 0.25 s in 43 lines, and every sentence break was
  shortened to 0.70 s or less (the reads paused 0.7-1.7 s). All cuts are in silence.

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

`retake` sends takes 4-6 of a line, then 7-9 (`RETAKES_2`) if the line already has its 4-6; at most 12 sets of
three in all, and all 12 are used.
