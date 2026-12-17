# Narration v4 (17 December)

**Accepted by the coordinator,** who copies this folder's files to `audio/vo/`. v3 now lives in `audio/vo/v3/`, byte for byte
the v3 this was cut from. `src/` was not touched here.

v4 is v3's `vo.wav` cut, reordered and re-spaced to the five reviews' consolidated spec, with two words spliced in:
- "Researchers", from N20, in N09a and N28a;
- "four", in N23b, from one new TTS take (1 of the 3 requests the coordinator authorised).

Built by `$EP tools/vo_ep02.py v4` (`$EP` = `/home/user/leonxlnx/earshot/.venv/bin/python`). To change the cut, edit the
`V4_*` tables in `tools/vo_ep02.py` and run it again: about 4 min with Whisper, seconds with `--no-whisper`, and
`--out DIR` for a trial. It reads v3 from `audio/vo/v3/` (or from `audio/vo/` while v3 is still there), puts "four" in
whenever its take is on disk (`V4_FOUR`), and writes only this folder.

| | v3 | v4 |
|---|---|---|
| Length | 486.512 s | **405.848 s** (6:45.8), 80.664 s shorter |
| Last word ends | 485.012 s | **404.348 s** (6:44.348) |
| Final take (1.6 s after the last word) | | 405.948 s (`lines.json` `final_take_t0_s`; `src`'s `EP.take` still says 08:07.0) |
| Words | 973 | 869 (106 dropped, 2 spliced; "five" is now "four") |
| Whisper, whole track | 0 errors | **0 errors** of 871 reference tokens (with "four"); also 0 on each of the 10 cut or patched lines heard alone |
| "You've been here for ... minutes" | "five", at 5:06.5 | **"four"**, at 4:09.689 (`lines.json` `five_minutes`): the claim now matches its time |
| Peak | -3.0 dBFS | -3.0 dBFS |

## What was cut

- **The cold open is reordered:** a 3.8 s head (v3's gap after N02a: the adult's sung attempt and the laugh), then N02b, N03,
  N01a's second sentence, the young-Nora hold (3.8 s, as v3), N01b, then N04 onwards. N02a and N01a's first sentence are gone.
- **Names (the roll calls):** N19 loses its first sentence; N26 starts "avoidance can protect you."; N09a and N28a lose
  everything before "interviewed" / "asked" and gain a spliced "Researchers". Freud (N08) and Adler (N12a) stay.
- **Other deletions:** N10a "Think about that.", N12a "That way of thinking is called teleology.", N13 "Let's see if I can
  get this little machine to work for you.", N29's first sentence. N28c and N11 stay.
- **Saved:** names 20.552 s (N19 8.840, N09a 4.211, N28a 3.941, N26 3.560); other deletions 25.842 s; the gap table
  37.07 s, minus 2.8 s for the longer head (net 34.27 s). A deletion is credited with its words and the shorter of the two
  gaps beside it, less the spliced word.

## The gap table (`V4_GAPS`)

Gaps are word to word (`t1` to the next `t0`), as in v3, keyed by the v3 end of the word before the gap. All 54 joins land
on their target to the millisecond (`edit_list.json` `joins`: target, got, and the gap as heard, `off` to `on`).

- As v3: 12.08 (young Nora, 3.8), 70.79 ("Listen carefully.", 3.0), 426.15 (the knock, 1.1), 453.74 (N34 "line,", 0.89),
  456.48 ("asleep.", 1.8). The head is 3.8 s; the tail 1.5 s.
- 196.35 (the sing-along) 3.0; 55.52 → 2.0; 303.27 → 1.4; 152.43 → 1.0; 413.10 → 1.0; 380.16 → 0.6.
- 0.8 s: 16.67, 32.92, 40.89, 166.32, 202.71, 238.98, 310.81, 398.45, 406.55, 431.76.
- 0.5 s: the 20 listed row gaps; any other gap of 0.8 s or more, and between rows by default.
- 0.35 s, pauses inside a sentence: 9.08 "twelve," 37.47 "ago," 48.46 "for" 144.27 "met" (heard 0.21-0.34 s).
- Between two lines of one row, where v3 had 0.55 s: 0.45 s (the first brief's rule; C does not list them).
- Sentence breaks inside a take that are not listed: as v3.

**Holds that were sized for picture or sound and are now shorter** (the act directors should check them): after N13 the six
notes take 3.33 s, but the gap is 3.0 s (2.98 s as heard); N04 "two taps, then the baby" 2.0; N10b the shoulders 1.0;
N14 the ticket 0.8; N17 the button 0.8; N23a the stamp 1.4; N28b the three scores 0.6; N30 0.8; N31 the two taps 1.0;
N32b two more taps 0.5.

## How the cuts are made

- Each kept stretch is v3 audio, copied unchanged. Between stretches is digital zero, as in v3 (the mix lays the room tone).
- Where a stretch ends at its v3 line end, nothing is faded (v3's own 40 ms fade and zeros). Where a cut lands inside a take
  (a deletion, a 0.35 s pause), it sits in the quiet with a 10 ms raised-cosine ramp, the ramp at least 20 ms clear of every
  kept word's `on`/`off` and of the dropped words. The smallest clearance is 21 ms; each join lists its own.
- **The splice.** "researchers" from N20 (take `N20_t1.wav`): v3 262.2868-262.930 s, starting at the zero crossing at its
  `t0`. It ends in the /k/ closure before "quietly". +1 dB, no pitch change, a 6 ms ramp in and a 10 ms ramp out, and the
  same audio in both lines. It begins inside N20's voiced "the researchers", so its 6 ms ramp is the one join not in
  silence. Its next word follows 0.12 s later (0.09-0.10 s as heard).
  - The pitch lift was dropped. The word is already at the narrator's sentence-start pitch: 120 Hz, against "In" 114,
    "For" 126 and "As" 115. A +0.5 st lift (by resampling) tipped N09a's line median from 100.9 to 115.3 Hz, over Ep01's
    102.1 Hz limit; pyin's median is bimodal on that line.
  - Without the lift, the lines measure as follows against Ep01's limits (82.1-102.1 Hz, timbre 5.42 dB):

    | Line | Line median | Timbre | "Researchers" | Next words |
    |---|---|---|---|---|
    | N09a | 100.9 Hz | 2.60 dB | 120 Hz, p95 -12.1 dB | "interviewed" 99.7 Hz, -14.9 dB |
    | N28a | 93.1 Hz | 3.19 dB | 120 Hz, p95 -12.1 dB | "asked" -20.5 dB (unvoiced), then "people" 86 Hz, -18.4 dB |

    Whisper hears both lines word for word.
- Cut-only lines are the same audio as v3, only shorter, but their medians move. N01a's second sentence reads 105.4 Hz and
  N19's second 103.9 Hz: over the line limit, which was set for whole takes. N29 reads 102.1 Hz. This is for information;
  nothing was changed for it.

## "four minutes" (N23b)

- **The request** (`v4-four-speak --go`): one request, not refused, on `gemini-3.8-flash-tts`, voice `voice_6hu17124neiz`
  (Quiet Essayist). It used N23b t2's style word for word and asked for "You've been here for four minutes.". The take is
  `takes/N23b_four_t1.wav`; the ledger is `takes/requests.jsonl` (a `sent` line before the request, the result after). It is
  kept apart from `audio/vo/takes/requests.jsonl` and outside the 183-request budget.
- **The take:** Whisper hears "You've been here for four minutes." Line median 91.2 Hz, timbre 3.28 dB: inside Ep01's limits.
- **Only the voiced part of "four" is used**: take 1.1303-1.4541 s. It goes over "five" in v4 251.357-251.681 s.
- **The left join** is in the quiet between the /f/ and the vowel: v4 -45.0 dB, take -46.4 dB, a 10 ms crossfade.
  v4's own /f/ (from "five") is kept. The new vowel lands within about 8 ms of where "five"'s did.
- **The right join** is at "minutes"'s `on` (251.676 s), in the end of "five"'s /v/ closure (about -47 dB). The take's vowel
  is crossfaded out over 10 ms there, so it is voiced on the take's side only.
- **Level:** -7.38 dB on the take, so that its vowel RMS equals "five"'s (-21.6 dB). "five" sat 0.5 dB under "for" and
  5.9 dB over "minutes", and "four" keeps that place. In the track "four" has p95 -19.6 dB, between "for" -16.0 and
  "minutes" -21.0.
- **Pitch:** no change. "four" is modal at 90.8 Hz, at Ep01's median (92.1). v3's pick said "for five minutes" in creak
  (pyin finds no pitch from 40 Hz up); N23b's other takes said "five" modal, t1 at 83.8 Hz and t3 at 101.4 Hz. Bringing
  91 Hz down to creak would take 4-5 semitones; resampling would move the formants by about 25 %.
- **The patched line** reads 93.1 Hz, timbre 3.05 dB: inside the limits.
- **Every other word keeps its v4 time exactly.** "four" keeps "five"'s `t0`/`t1`/`on`/`off`. Against the v4 that was
  accepted, only the 15,540 samples from 251.3572 to 251.6810 s differ, and nothing after 251.681 s changed.
- **Records:** `lines.json` and `edit_list.json` record it under `patches`. In `edit_list.json`, the word carries
  `replaces: "five"` and its v3 times are "five"'s.

## Files

| File | What it is |
|---|---|
| `vo.wav` | 48 kHz, 24-bit, mono, 405.848 s (md5 00ebf8693e5d9d61fafd719773cfe2ac) |
| `words.json` | v3's format: `w`, `t0`, `t1`, `line`, `row`, `on`, `off`. The v3 line ids are kept. N26's "avoidance" keeps its lowercase text, and `lines.json` gives the line capitalised. The three spliced words ("Researchers" twice, "four") carry a `spliced` note. N09a and N28a number their words afresh from "Researchers" |
| `lines.json` | `order` (the v4 line order), and for each line: `order`, `text`, `text_v3`, `start`/`end`, `audible_start`/`audible_end`, `v3_start`/`v3_end`, `dropped`, `spliced`, the gap after it and its rule. Also `five_minutes`, `patches`, `gap_table`, `accounting_s`, `splice` (the checks), `whisper`, `whisper_cut_lines` and `final_take_t0_s` |
| `takes/` | `N23b_four_t1.wav`, the new take, and its ledger `requests.jsonl` |
| `edit_list.json` | `patches` ("four"), `pieces` (each v3 stretch with `src_t0`/`src_t1`, `v4_t0`/`v4_t1`, its offset as `map`, and its ramps; the splice; the zeros); `joins` (every join and how it was cut); `cuts_v3` (every unused v3 span and the words it held); `words` (every kept word's v3 and v4 `t0`/`t1`/`on`/`off`, and its index in its line before and after, `k_v3`/`k_v4`); `removed_words` |

To re-hang a beat: a v3 time inside a piece maps to `v4_t0 + (t - src_t0)`. A time inside a cut has no v4 time.
"You've been here for four minutes" starts at 4:09.689.
