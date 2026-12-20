# 521 Days Missing: the working voice

Checked 3 December 2026.

## What it is

- **Kokoro** (hexgrad/Kokoro-82M, Apache-2.0), running locally and free. Voice **`am_michael`** (the last film's
  narrator), speed 1.0 on every line. There are no per-chapter speed changes.
- 91 lines, recorded one at a time into `scratch/<chapter>_<nn>.wav` (24 kHz mono, 16-bit, silence trimmed). Each
  line's text, file, duration, pause, word count and phonemes are in `scratch/lines.json`. `scratch/narration.wav`
  is the whole read: every line laid end to end with a 0.45 s pause after it, **771.8 s** (12 min 52 s). That is
  730.8 s of speech for 1,928 script words (after the 20 December re-record below; it was 766.0 s, 725.1 s and 1,903
  words). It measures -27.2 LUFS integrated with a sample peak of -3.4 dBFS, which
  is unmixed.
- `timing_scratch.json` gives the same layout per line (`id`, `t0`, `dur`, `pause_after`, `words`, `text`). The
  `t0` values come from the sample counts in `narration.wav`.
- The script's words are spoken exactly as written. The only thing changed on the way in is a pronunciation hint.

## Re-recorded 20 December 2026: the fact-check wordings

The author approved the ten wordings suggested in `design/FACTCHECK.md`. These lines were changed in the script and
re-recorded with the same voice and speed: 02_01, 02_02, 05_06, 06_03, 06_05, 08_03, 09_02, 09_03, 10_04 and 10_05.
The `Oregon` hint applies in 06_05, 09_02 and 09_03. The phonemes read right for the new words: Northern
`nˈɔɹðəɹn`, whom `hˈum`, pillow `pˈɪlO` and indicted `ɪndˈITᵻd` (in-DY-ted). In the round-trip check all ten are word
for word, except 09_03, where "thirty" is heard as 30 (a number spelling). The overall WER is 0.004 over 283 words.
The old takes, the old `lines.json`, `narration.wav` and the timing are in `out/vo_verify/pre_factcheck_2026-12-20/`.
`narration.wav` was rebuilt and still measures -27.2 LUFS, with a -3.4 dBFS sample peak. The duration changes add
up to +5.8 s, mostly from 10_04 (+2.6 s), 10_05 (+5.0 s), 09_02 (+1.9 s) and 05_06 (-2.6 s). The pace tables below
are from 3 December and have not been redone. A reel of the ten new takes for the author is
`out/521_revoiced_lines_2026-12-20.mp4`.

## Pronunciation hints (the `SAY` table in `tools/vo_kokoro.py`)

These hints change how a word is said, never which words are said. They use misaki's inline `[word](/phonemes/)`
syntax.

| Word | Default reading | Hint | Lines re-recorded |
| --- | --- | --- | --- |
| Oregon | `ˈɔɹəɡˌɑn` (OR-uh-gahn, with a full last vowel) | `ˈɔɹɪɡən` (OR-ih-gun) | 01_03, 02_03, 02_04, 02_08, 03_02, 03_05, 06_05, 08_02, 08_09, 09_01, 09_03 |
| Boise | `bˈYzi` (BOY-zee) | `bˈYsi` (BOY-see) | 10_02 |
| allege | `əlˈɛʤ` (the -dge is swallowed in 02_04) | `əlˈɛdʒ` (same sound, affricate spelled d + ʒ) | 02_04, 02_06 |

These names were already right from the phonemes, so they have no hint: Harmel `hˈɑɹmᵊl` (HAR-mul), Huntington
`hˈʌntɪŋtᵊn`, Ontario `ɔntˈɛɹiO` (on-TAIR-ee-oh), Logan Canyon `lˈOɡən kˈænjən`, Garden City `ɡˈɑɹdən sˈɪTi`,
Among Us `əmˈʌŋ ˌʌs`, FBI `ˌɛfbˌiˈI`, Utah `jˈutˌɔ` and Idaho `ˈIdəhˌO`.

## Round-trip check (`tools/asr_check.py`, faster-whisper small.en, run on all 91 lines on disk)

The overall word error rate was **0.009** over 1,942 normalised words before the 02_04 fix (0.008 after it).
Every difference is explained below.

- **Number spellings, not errors:** 01_03 (seventeen, fifteen), 02_03 (thirty-nine), 04_07 (seventeen), 09_01
  (seventeen), 09_03 (thirty) and 12_01 ("Five hundred and twenty-one" heard as 521). In each case the audio says
  the words.
- **Name spelling, expected:** 10_04 "Harmel" was heard as "Harmal".
- **Checked by measurement and re-recorded once with the same text.** The new takes gave the same result, so the
  original takes are kept.
  - **02_04 "Prosecutors allege he..." was heard as "Prosecutors are led. He..." and was a real slur, now fixed.**
    With the G2P's own `əlˈɛʤ` the take ended "allege" in a decaying vowel with no affricate burst (2.5 to 8 kHz
    energy at 1 to 2 %), then paused 0.54 s where the script has no comma. Both takes with that reading did this.
    The verifier (3 Dec 2026) added the `allege` hint above and re-recorded 02_04 and 02_06 (the only lines with the
    whole word). 02_04 now has a clear burst at the end of "allege" (about 90 % of the energy in 2.5 to 8 kHz for
    60 ms) and a 0.28 s gap before "he"; the recogniser hears both lines word for word. The old takes are in
    `out/vo_verify/orig/`. Nobody has listened to the new 02_04 by ear yet.
  - 07_08 "listened to" heard as "listen to". There is a stop burst at the end of the word, so the -ed runs into
    "to". This is ordinary connected speech and is acceptable.
  - 04_01 "said its" heard as "set its". The d is devoiced before the vowel. This is mild and acceptable.
  - 01_05 "missing-person search" heard as "missing person's search". The s belongs to "search". This is acceptable.

The full report is `out/vo_check/asr_report.json`.

## Pace (reported only; no speeds were changed)

Words a minute over speech time use the script's word count. The spoken figure counts numbers as they are said.
The last column includes the 0.45 s pauses.

| Chapter | Words | Speech (s) | wpm | Spoken wpm | wpm with pauses |
| --- | --- | --- | --- | --- | --- |
| 01 | 158 | 58.9 | 161 | 169 | 153 |
| 02 | 202 | 78.9 | 154 | 156 | 147 |
| 03 | 154 | 58.7 | 158 | 158 | 148 |
| 04 | 156 | 59.5 | 157 | 161 | 149 |
| 05 | 151 | 52.8 | 172 | 174 | 159 |
| 06 | 194 | 72.4 | 161 | 164 | 152 |
| 07 | 160 | 59.4 | 162 | 164 | 152 |
| 08 | 180 | 68.9 | 157 | 159 | 148 |
| 09 | 112 | 46.4 | 145 | 151 | 136 |
| 10 | 164 | 70.0 | 141 | 142 | 135 |
| 11 | 143 | 53.7 | 160 | 160 | 152 |
| 12 | 129 | 45.6 | 170 | 183 | 159 |
| All | 1,903 | 725.1 | 157 | 161 | 149 |

The tables below use the script's word count. Lines under 3 s swing widely, because the trimmed edges count for a
lot in a short line.

- **Faster than 175 wpm (29 lines):** 01_02 (193), 02_07 (210), 03_07 (214), 03_08 (201), 05_02 (180),
  05_03 (205), 05_04 (186), 05_06 (183), 05_08 (179), 05_09 (218), 06_03 (179), 06_06 (180), 06_07 (194),
  06_08 (175.4), 06_09 (185), 07_01 (209), 07_06 (214), 08_04 (198), 08_07 (176), 09_05 (189), 09_07 (187),
  10_06 (182), 11_01 (189), 11_02 (205), 11_04 (181), 12_03 (191), 12_04 (179), 12_05 (196), 12_06 (205).
  Of these, 06_07, 12_03 and 12_04 matter most: they are 9 to 12 s reads at 179 to 194 wpm.
- **Slower than 135 wpm (11 lines):** 01_07 (124), 02_01 (92), 06_02 (128), 06_04 (116), 08_09 (120),
  09_01 (116), 09_06 (117), 10_04 (133), 11_03 (133), 12_02 (116), 12_07 (132).
  - Most of these are slow only on paper. The script writes numbers as digits ("521", "2025") and joins words with
    em dashes ("important—and"), so it counts fewer words than are spoken. Counted as spoken, 01_07, 02_01, 06_02,
    06_04, 09_06, 10_04, 12_02 and 12_07 all fall between 135 and 171.
  - Truly slow lines: 08_09 (120, "Huntington, Oregon" with its comma), 09_01 (126) and 11_03 (133, a list of
    short sentences).

Every line's duration and word count is in `scratch/lines.json` and `timing_scratch.json`.

## The final voice

This is a working voice for cutting to. **The final narration voice is the author's choice, by ear, from a test
line first.** Nothing paid was generated.
