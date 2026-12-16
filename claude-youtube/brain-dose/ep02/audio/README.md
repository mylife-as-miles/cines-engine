# Brain Dose Episode 02: narration

The narration of "Is Your Past Really Controlling You?": 973 words on Episode 01's voice (Quiet Essayist,
`voice_6hu17124neiz` on `gemini-3.8-flash-tts`). The contract is `design/NARRATION.md`. Nora's sung line is in
`audio/sung/` with its own README; nothing here touches it.

Two lines are not right (N19, N31) and the length is done one way the contract does not describe. Both are set out
below before anything else.

## Files

| File | What it is |
|---|---|
| `audio/vo/script.json` | 49 lines in 36 rows, the styles as sent, the 15 holds with head and tail. Word for word the recording copy (draft 02, pages 10-11); `plan` compares them |
| `audio/vo/takes/` | 177 takes as the service returned them (24 kHz, 16-bit, mono), `N<row><letter>_t<n>.wav`, and the ledger `requests.jsonl` |
| `audio/vo/check.json` | every take's measures, flags, what Whisper heard, the pick and its reason; `ep01_voice` (the limits) and `length` (the length pass) |
| `audio/vo/vo.wav` | the track: 48 kHz, 24-bit, mono, 485.970 s, peak -3.0 dBFS |
| `audio/vo/words.json` | 973 words: `w`, `t0`, `t1`, `line`, `row` |
| `audio/vo/lines.json` | each line's start, end, take, alternates, reason, the silence after it and what it is for, its row's scripted time; `rows`, `holds`, `pace`, `five_minutes`, both Whisper passes |
| `tools/vo_ep02.py` | the tool: `plan`, `speak`, `check`, `retake`, `assemble`, `verify` |

## Measured on the delivered files (`verify --rows`)

| | |
|---|---|
| Words | 973 in `words.json`, the script's own, in order; no word overlaps the next |
| Whisper, whole track | 0 errors of 973 |
| Whisper, row by row | 0 errors in 36 rows |
| Last word ends | 8:04.470 (target 8:05.000: 0.53 s short) |
| Between-row gap | 1.400 s x 26, the top of its range (1.420 s would have landed 8:05.000) |
| "You've been here for five minutes" | starts 5:06.600 (window 5:00-5:15) |
| Holds | all 15, head and tail: 0 ms from the table, measured in `words.json` |
| Between lines of a row | 0.550 s x 7 |
| Sentence breaks inside takes | 60, between 0.59 and 0.70 s |
| Pace | 143.2 wpm in-line over the whole; the lines held to the band run 127.0-168.2 wpm |
| Outside 125-170 wpm | N14 192 (hook, 5 words), N32b 227 (hook, 5 words), N32c 201 (hook, 7 words); N31 195 (a 14-word question: not a short one, see below) |
| Voice | picks' pitch 84.6-101.5 Hz (Ep01's limits 82.1-102.1), timbre at most 4.71 dB from Ep01's (limit 5.42) |

Whisper's spellings of the names, counted as the same sounds: Anne Hackman, Frieda McManus, Lovabond, Aaron (Erin)
Minard, Stefan Hoffman, Alina Hay, Allison Woodbrooks.

## Not right

**N19** (row 19, "Peter Lovibond ... tested that question in two thousand and nine. ..."). No take of six has all of
it. The picked take, t2, says the year as "two thousand nine": the "and" is not spoken. `words.json` still carries the
word; the aligner gives it 255.58-255.76 s, which is really the join of "thousand" and "nine". The names in t2 are
right: LUV-uh-bond, MIN-erd, MEN-zeez. The alternatives, as the phoneme recogniser hears them:

| Take | Year | Lovibond | Minard | Other |
|---|---|---|---|---|
| t1 | "and" said | two syllables, "Lovebond" | "muh-NARD" (Whisper: Menard) | |
| t2 (picked) | no "and" | LUV-uh-bond | MIN-erd | |
| t3 | no "and" | LUV-uh-bond | "MAY-nard" | pitch 110.0 Hz, over the limit |
| t4 | no "and" | LUV-uh-bond | "MY-nard" | second sentence jumps to 125.7 Hz |
| t5 | "and" said, reduced | LUV-uh-bond | "MY-erd", no n (Whisper: Mayard) | |
| t6 | no "and" | "LAH-vuh-bond" | "muh-NARD" | |

The retake round asked for the year in full and for LUV-ih-bond in the style direction; it did not get both in one
take. The names were put first. NARRATION.md gives no guide for Minard, so MIN-erd is the reading as spelled.

**N31** (row 31, "And what do you never get to find out if you keep closing it?"). Every take of six is flagged. The
picked take, t4, is 195 wpm: 4.3 s for 14 words, against a band that ends at 170, and with the slow pace cue. It is
the closest to Ep01's voice (93.3 Hz). The one take inside the band, t3 at 163 wpm, has a pitch median of 106.9 Hz
against a limit of 102.1; it starts high and falls to 88.9 Hz by its end. If pace matters more than the pitch figure
here, t3 is the swap: put `'N31': 3` in `PICKS` and run `check` and `assemble`.

Six requests of the budget are unspent (177 of 183). The tool only sends takes 1-6 and both lines have had theirs, so
a further set for these two lines is a decision for the director, not something the tool does by itself.

## Done differently from NARRATION.md

1. **The length is reached with slower takes as well as the gap.** With the best-scored pick of every line the
   narration reads at 147 wpm and the last word ends at 7:52.8 even with the between-row gap at 1.40 s, and "five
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
   as `for_length`.
2. **A question longer than 8 words is held to the pace band.** The acceptance list frees "a short question or a
   hook". N07b (12 words) and N31 (14 words) were therefore flagged and retaken; N07b came into the band (168 wpm).
3. **The first round was sent in three sittings, and the pace cue was set per take.** The first 12 lines went out with
   the planned styles and were measured at once. Lines with no pace cue read at 180-240 wpm. The styles of the lines
   not yet sent were then changed: most carry Ep01's measured-pace cue, and many its slow cue on one or two of the
   three takes, which read about 14 % slower. `script.json` (`style`, `styles`) and the ledger hold what each
   request carried.
4. **The ledger has two lines a request.** A `sent` line is written before the request goes out and a result line
   after. The budget counts the `sent` lines, so a failed or killed request would still have counted.
5. **`verify` is an added command.** It measures the acceptance list on the delivered files alone.
6. **Names are also read by a phoneme recogniser** (`facebook/wav2vec2-lv-60-espeak-cv-ft`, cached locally), since
   Whisper writes a familiar spelling whatever was said.

## Requests

| Round | Requests | Lines |
|---|---|---|
| First round, takes 1-3 | 147 (sittings of 36, 12 and 99) | all 49 |
| Retake round, takes 4-6 | 30 | N04, N07a, N07b, N10a, N13, N19, N21, N28c, N31, N34 |
| Total | 177 of a budget of 183 | |

No request failed and none was refused. Nothing was sent twice.

After the first round ten lines had no clean take: seven for pace (172-240 wpm), N13 for pace and pitch, N28c for
pitch, N19 for the year. The retake round cleared eight of them. Nine picks are retakes; forty are from the first
round.

## Picks that were hard

- **N19, N31**: above.
- **N36** (the last line). Kept at t2, the best-scored take, by hand (`PICKS`). The slower t3 that the length pass
  would have taken is heard by Whisper as "no say in who left" once it sits in the track, though as "who laughed" on
  its own. The phoneme recogniser hears "laughed" in both.
- **N12a**. t2 opens "Alfred" on a breathy onset; the recogniser is unsure of the first vowel (Whisper and the
  spelling recogniser both write "Alfred"). t1 and t3 open cleanly but score lower (84.9 Hz, 160-167 wpm). t2 kept.
- **N28a**. t2 was first scored as two word errors because Whisper wrote "Woodbrooks"; that is now counted as the
  same sounds, and t2 is the pick.
- **N13** (the sincere row). The three first takes, sent as "warm, inviting", were all fast and high (191-198 wpm,
  104.5-105.1 Hz). The pick is a retake sent as "plain, perfectly sincere, low and even": 161 wpm, 93.6 Hz.

## Things to know when cutting to it

- **A hold is measured from the last word's end in `words.json`.** The aligner closes a word at a final stop, so the
  release can sound a little into the hold. The quiet as heard (40 dB under the loud level) is shorter than the
  table by 0.18 s after N14 ("hook"), 0.15 s after N23a ("right") and 0.14 s after N34 ("asleep"). After N32a it is
  0.17 s shorter because a soft breath starts ahead of "That was the play button". At the other eleven holds the
  difference is 0.07 s or less.
- **The rows drift from the script's times** by up to 6.2 s (table below). Rows 2-13 start 3 to 5 s late; rows 19-24
  and 32-33 start 2 to 4.5 s early. Row 14 is 6.2 s late because the script's row 13 window (13 s) is shorter than its 29 words and
  4.8 s hold.
- **Teleology** is said "tee-lee-OL-uh-jee" in the pick.
- The level is set for the mix to change: each line 70 % of the way to the picks' median loud level, peak at -3 dBFS.
- Inside takes, 119 hesitations longer than 0.30 s were cut to 0.25 s in 43 lines, and every sentence break was
  shortened to 0.70 s or less (the reads paused 0.7-1.7 s). All cuts are in silence.

## Rows: scripted start, actual start, difference

| Row | Scripted | Actual | Diff | Row | Scripted | Actual | Diff | Row | Scripted | Actual | Diff |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0:00 | 0:01.0 | +1.0 | 13 | 3:02 | 3:05.6 | +3.6 | 25 | 5:32 | 5:30.1 | -1.9 |
| 2 | 0:15 | 0:18.1 | +3.1 | 14 | 3:15 | 3:21.2 | +6.2 | 26 | 5:44 | 5:42.1 | -1.9 |
| 3 | 0:30 | 0:34.3 | +4.3 | 15 | 3:24 | 3:24.3 | +0.3 | 27 | 5:56 | 5:54.6 | -1.4 |
| 4 | 0:39 | 0:42.3 | +3.3 | 16 | 3:41 | 3:41.6 | +0.6 | 28 | 6:02 | 6:01.2 | -0.8 |
| 5 | 0:54 | 0:58.5 | +4.5 | 17 | 3:51 | 3:52.3 | +1.3 | 29 | 6:26 | 6:25.9 | -0.1 |
| 6 | 1:10 | 1:13.8 | +3.8 | 18 | 4:01 | 4:00.4 | -0.6 | 30 | 6:41 | 6:40.0 | -1.0 |
| 7 | 1:23 | 1:27.8 | +4.8 | 19 | 4:10 | 4:07.7 | -2.3 | 31 | 6:50 | 6:48.2 | -1.8 |
| 8 | 1:41 | 1:44.9 | +3.9 | 20 | 4:25 | 4:21.4 | -3.6 | 32 | 6:59 | 6:54.5 | -4.5 |
| 9 | 1:55 | 1:59.0 | +4.0 | 21 | 4:36 | 4:32.4 | -3.6 | 33 | 7:17 | 7:12.6 | -4.4 |
| 10 | 2:15 | 2:18.8 | +3.9 | 22 | 4:50 | 4:46.0 | -4.0 | 34 | 7:29 | 7:26.7 | -2.3 |
| 11 | 2:30 | 2:34.0 | +4.0 | 23 | 5:02 | 4:58.1 | -3.9 | 35 | 7:40 | 7:37.7 | -2.3 |
| 12 | 2:44 | 2:47.8 | +3.8 | 24 | 5:16 | 5:12.3 | -3.7 | 36 | 7:53 | 7:51.8 | -1.2 |

## Rebuild

Run from `claude-youtube/brain-dose/ep02`. `$EP` is the earshot venv python
(`/home/user/leonxlnx/earshot/.venv/bin/python`); the listening models are cached locally and run offline, one job at
a time. The tool imports `pop-test/tools/vo.py`, `ep01/tools/vo_ep01.py` and `ep01-shorts/tools/vo_shorts.py` and
writes nothing under those folders.

| Step | Command | Writes |
|---|---|---|
| Plan, no request | `python3 tools/vo_ep02.py plan` | nothing; compares `script.json` with the recording copy and prints the budget |
| Record (paid; refuses without `--go`, past the budget, or a take already in the ledger) | `python3 tools/vo_ep02.py speak --go`, `retake --go` | `audio/vo/takes/`, `requests.jsonl` |
| Check and pick | `$EP tools/vo_ep02.py check` | `audio/vo/check.json` (what was already heard is kept, so a re-run only re-scores) |
| Assemble | `$EP tools/vo_ep02.py assemble` | `vo.wav`, `words.json`, `lines.json` |
| Verify | `$EP tools/vo_ep02.py verify --rows` | adds the row-by-row Whisper pass to `lines.json` |

`verify` prints FAIL on two checks as delivered, and both are the two lines above: N31's pace, and the flagged picks
N19 and N31.
