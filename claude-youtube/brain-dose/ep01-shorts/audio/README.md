# Brain Dose Shorts 01-03: sound

Three vertical Shorts cut from Ep01's world. Each has its own narration, effects and mix. The mix's home is
`shortNN/out/shortNN_clean.mp4`, the uncaptioned delivery: the director's picture with its video stream copied
unchanged, plus this mix as AAC. `shortNN/out/shortNN.mp4` belongs to Captions: the captions burned in over the lossless
`shortNN_part.mkv`, with the AAC stream-copied from `_clean`, so the numbers below hold for both. All
three are mixed to -14 LUFS integrated, with a true peak at or under -2.0 dBTP measured on the AAC itself.

| Short | Picture | Narration | Music | Beds | Loudness and peak (AAC) |
|---|---|---|---|---|---|
| 01 The Specialness Spiral | 1110 frames, 46.25 s | 46.52 s; the words run 0.30-45.02 | Ep01's E2 from 3.59 s, placed so its anchor beat lands on the key click and cut dead on the cut to E; then E1's first downbeat on that cut. E1's second downbeat (the minuet's bar 2) is the button, and its ring fades over the last 0.3 s | room to the cut to E, then the hall hush | -14.0 LUFS, -2.21 dBTP; limiter 0.11 dB |
| 02 The Illusion of Future You | 1320 frames, 55.0 s | 55.42 s; the words run 0.30-53.92, and the silent tail is cut at the picture's end | Ep01's R4, two pieces: cloud A on W1 (fading over the cut to the board), cloud C from W2, cut dead on the merge's sink | birdsong, out on the sink, back after it | -14.0 LUFS, -2.23 dBTP; limiter 0.76 dB |
| 03 Why Eye Contact Makes Your Mind Go Blank | 1124 frames, 46.833 s | 46.81 s; the words run 0.30-45.61 | Ep01's R2 (the author's choice), in on the pull-back at 8.20 s, faded from s03.two2.turnBack to the snap - 0.25 s, so "323" lands dry | room, the filing office (office cut to TWO2), room | -14.0 LUFS, -2.22 dBTP; limiter 0.71 dB |

Short 01 opens on the guard's two heel clicks (Ep01's heel_1 and heel_2, f2 and f8): the first alone on frame 2 as the
hook, the second under the start of "Imagine", 10 dB under the voice's peak and 20 dB under its RMS. Short 02's phone
rings one pulse of the ring per buzz burst on the picture (50.67, 51.67, 52.67 s, the third cut where he turns it
over), all three at the under-words level.

In all three:
- Whisper, run over the finished mix, hears every word.
- The muxed video stream is byte-identical to the director's picture.
- The sync lag of the voice and effects is 0 frames.
- The reports are in `shortNN/audio/mix_report.json` and `listen_report.json`.

`short03/out/short03_alt_score_clean.mp4` keeps Short 03 with its own code-made score (below) in place of R2: the
alternate the author passed over, not delivered (`short03_alt_score.mp4` is its captioned copy, Captions'):
- the score is silent through the stare and the hold, in on the pull-back at 8.25 s, and out by the snap - 0.25 s;
- -14.0 LUFS, -2.18 dBTP; limiter 0.98 dB;
- plan `short03/audio/mix_plan_alt_score.json`, outputs with the suffix `_alt_score` (`short03_alt_score_mix.flac`,
  `stems_alt_score/`, `mix_report_alt_score.json`, `listen_report_alt_score.json`).

Short 03 was first delivered with the code score and R2 as the comparison; when the author chose R2, the files were
renamed, with no re-mix. Nothing in Sound's tools writes a captioned `shortNN.mp4`: a re-mix goes to the `_clean` file.

## Rebuild

Run every step from `ep01-shorts/` in the earshot venv (`/home/user/leonxlnx/earshot/.venv/bin/python`), except the
paid `speak`/`retake` steps, which ran with `python3`. The tools import Ep01's (`../ep01/tools`) and
`../../pop-test/tools` rather than copying them.

| Step | Command | Writes |
|---|---|---|
| Narration (paid; refuses without `--go` and past the budget of 102) | `tools/vo_shorts.py speak --go`, `check`, `retake --go` (flagged lines only, at most 8), `check <ids>`, `assemble` | `audio/vo/takes/` and the ledger `requests.jsonl`, `audio/vo/check.json`, `shortNN/audio/vo/vo.wav`, `words.json`, `lines.json` |
| Effects | `tools/foley_shorts.py cand`, `rank`, `final` | `audio/gen/` (gitignored), `audio/sfx/*.flac`, `audio/sfx/plan.json` |
| Short 03 alternate score | `tools/score_short03.py cand`, `rank`, `final kalimba_xtilt` (re-run `final` whenever `short03/design/cues.json` changes) | `audio/gen/score_s03/` (gitignored), `short03/audio/score/short03_score.flac`, `score_events.json` |
| Mix | `tools/mix_shorts.py shortNN --mux --listen` (`--plan short03/audio/mix_plan_alt_score.json` for Short 03's alternate) | `shortNN/audio/shortNN_mix.flac`, `stems/`, `mix_report.json`, `listen_report.json`; `out/shortNN_clean.mp4` (the alternate: `out/short03_alt_score_clean.mp4`) |
| Picture fixed, no cue moved | `tools/mix_shorts.py shortNN --remux`: the AAC stream-copied from `_clean` onto the new picture (refuses if the length changed) | `out/shortNN_clean.mp4`, `mix_report.json` (`mp4`) |

The mix plans (`shortNN/audio/mix_plan.json`) place every sound by a cue id from the director's
`shortNN/design/cues.json`, so a re-timed sheet re-times the mix. Each cue and music piece carries its reason in `why`.

## Narration

- The voice and model are Ep01's: Quiet Essayist (US), `voice_6hu17124neiz` on `gemini-3.8-flash-tts`.
- Script: 26 lines across the three Shorts. Three takes each, with no pace cue in the first round, which made 78 requests.
- `check` measures each take against Ep01's voice (voiced pace, pitch, timbre), ranks it with earshot and has Whisper
  hear it.
- Retakes: 6 lines were flagged and got one retake round of 3 takes each, 18 requests, 96 in all. S1_5 and S2_3 came
  out clean.
- Four picks still drift slightly but are the best of their six takes:
  - S1_1, slow;
  - S1_7, a little fast;
  - S2_7, slow;
  - S2_8, slightly low on its deadpan.
- `assemble` spaces the lines (0.4 s between sentences, 0.55 s between script rows), levels them together and times
  every word (CTC alignment).
- Short 03's arithmetic question is followed by a 1.80 s hold (2.0 s at most).

## Short 03's alternate score (not delivered)

The author chose Ep01's R2 for Short 03; this score is kept as the alternate. Made here at no cost (the skill's `sound.md` §12):
- The note list is data on the film's clock, rendered from earshot's local note designs with a small room reverb.
- The checks run in code: nothing before the entry or after the end, the tritone present, the tempo 84-104 BPM.

The cue, by beat:
- **Stare and hold:** dry. The cue enters on the pull-back (s03.cut.TWO1, 8.25 s).
- **Section A, to the office:** a thumb piano over a wood-block tick and a short plucked bass, in A dorian at 88.4 BPM,
  with 7 bars from the pull-back to the office cut.
- **The tilt, from the office cut to the avert:**
  - the pulse drags and drops beats;
  - the figure sticks on two low notes in threes, going up to 30 cents flat, on a brittle xylophone;
  - a tritone in the bass on s03.office.diff;
  - one low breath on the avert.
- **Section B:** the thumb piano returns with the clerks.
- **The close:** a closing question cell after the turn back. Nothing sounds from the snap - 0.25 s, so "323" lands dry.

Four candidates were ranked with earshot's forced choice in three windows (A, the tilt, B):

| Candidate | Score | Result |
|---|---|---|
| `kalimba_xtilt` | 1.061 | Won. A 0.89, tilt 0.60, B 0.70 |
| `kalimba` | 0.962 | Its tilt read as a calm, steady melody |
| `kalimba_tick` | 0.94 | |
| `xylo` | 0.78 | B read as pizzicato |

The details are in `audio/gen/score_s03/rank.json`.

## Effects

- **New:** 22 earshot designs, five of them layered in code (`tools/foley_shorts.py`).
- **Reused:** 43 of Ep01's, by reference.
- `audio/sfx/plan.json` lists each one with its recipe, ranking score and use.
- **Low scores, kept on purpose:** the glass, book and single-tick sounds score low in earshot's forced choice. Every
  candidate for them read as breaking glass, tearing paper or a drip. They are the best of their candidates and are
  plainly audible in the mix.

## Known listen-check notes

- **Short 01's extra word:** Whisper reports one extra "you" ("If you You can't") over the full mix. It is a seam
  artefact of Whisper's 30 s windows. The same mix from 20 to 35 s, and the voice stem, are heard word for word.
- **Short 01's stamp and slam:** they sit under words. Their "unmasked" figure (measured only from 400 Hz up) is
  negative because both are low thumps. earshot still hears the stamp at 89 % over the voice.

## Shorts 05 and 06 (2026-12-16)

Two more standalone Shorts, made the way Short 04 was. Each is its own batch in `tools/vo_shorts.py` (`short05`, `short06`),
on the same voice, model, ledger and `check.json`. Shorts 01-04 rebuild as before: `plan` and the caption plans for
01-04 compare identical with the earlier tools.

| Short | Picture | Narration | Music | Beds | Loudness and peak (AAC) |
|---|---|---|---|---|---|
| 05 Would You Still Love It If AI Made It? | 1008 frames, 42.0 s | 42.00 s; the words run 0.25-39.00, then 3.00 s of silence | Ep01's E1 (the museum's minuet) from frame 0, cut dead 50 ms before the wooden clack on "All thirty"; E1 again from its top on the match to the opening composition, held 4 dB lower under the last question and faded out before the clasp click | the gallery's hush (Ep01's `hush`) to the research grid, and back from `s05.bias.room` (room tone returns) | -14.0 LUFS, -2.2 dBTP |
| 06 Why You Suddenly Feel Behind in Life | 990 frames, 41.25 s | 41.24 s; the words run 0.30-38.24, then 3.00 s of silence (re-assembled 17 Dec on 'math') | Ep01's R5 (the hall) from its first beat on the clock's drop, faded out before the calendars' ticking; its last phrase (51-61 s in the take) under the pullback, faded with the last question so "deadline?" falls into quiet | the hush to the campus paper, and from the sketchbook match to the end; one distant chime (low-passed, long hall reverb) | -14.0 LUFS, -2.3 dBTP |

**Narration.** One line per paragraph of the clean voice-over, each inside one PDF row. Requests: Short 05 39 of its 48
(36 + one retake line, S5_6), Short 06 42 of its 45 (33 + three retake lines, S6_6-S6_8); none refused.
- Page 3's direction is in the styles, the holds (0.50 s before "All thirty.", 0.70 s before "Six percent.") and the tails
  (`TAIL` 3.00 s). Short 05's head is 0.25 s (its director's).
- The names are said by a style note (Bellaiche bel-ESH; Ziva ZEE-vuh, Kunda KOON-duh). Whisper's spellings of those sounds
  count as right (S5_5's pick is heard "Bilesh"; wav2vec2 spells it BALLECHE). The years are written as words, and each
  take's wav2vec2 spelling must say them so.
- Drifts kept on purpose: S5_6 t6 is fast and a little high (4.0 w/s, 107.5 Hz), the only take of six that says "picked"
  (the others read "pick"); S5_7 reads its list slowly (2.58 w/s, all three takes). The timbre flag on the short lines
  (S5_2, S5_8, S5_9, S5_11) and the missing pitch reading on S6_7 ("Six percent.", all six takes) are measurement limits
  on lines of two to six words: Whisper hears them word for word.

**Effects.** New earshot designs: `wood_clack` (gavel1), `pencil_click` (ball1), `chime` (words1). The dry brush is
Ep01's `pen`, cut at 0.6 s (it ranked above every new brush). The rest is reused (`REUSE_S0506` in `tools/foley_shorts.py`).

**Listen notes.** Over the full mixes Whisper hears Short 05's "AI" as "AI I" (assemble's pass over `vo.wav` heard it
right), and Short 06's "should've" as "should have", which the mixer's word check counts as two errors.

Rebuild: `python3 tools/vo_shorts.py speak --go short05` (paid), `flock <whisper.lock> $EP tools/vo_shorts.py check short05`,
`retake --go S5_6`, `assemble short05`; `$EP tools/foley_shorts.py cand|rank|final short05_06`; `$EP tools/mix_shorts.py
short05 --mux --listen`; `python3 tools/captions.py plan|render|check short05`. The same for short06.

### Round 2 (2026-12-17): the author's review and the final pictures

- **"math".** The author changed S6_3 "Now he's doing maths." to "Now he's doing math." (US English). The change lives in
  `TEXT_CHANGES` in `tools/vo_shorts.py` (`script.json` keeps the old text); the old takes 1-3 are `SUPERSEDED` (never
  checked or picked again). Takes 4-6 used Short 06's last 3 requests: 45 of 45, none refused. Picked t4 (Whisper hears
  "math", 2.9 w/s; pitch 83.4 Hz is flagged low, the old take was 85.3). Short 06 re-assembled: 41.24 s, last word 38.24.
- **Captions.** Short 05 spells "labeled" (`SHORTS['short05']['spell']` in `tools/captions.py`; the narration's words.json
  keeps Whisper's spelling); Short 06's follow the new words. A segment moved off the safe box's edge is now measured again
  after the move (Short 06's raised top band drew its pop frames 1 px over y 240); segments of Shorts 01-05 that were
  inside place exactly as before.
- **Re-mixed on the final pictures** (Short 05: 1008 frames, 12 cuts with the two new inserts; Short 06: 990 frames).
  Raised under the voice: Short 05's second offset click (`s05.view.click.R`, +7 dB and allowed 2 dB over the voice's
  peak: unmasked +6.3 dB, as the first click's +6.9; the forced-choice label stays low, 18 %, because it sits on the vowel
  of "AI"); Short 06's page turns (story class: 72 % and 84 % in the forced choice). Short 06's stair tick moved 30 ms
  later inside its frame: on the frame start its click summed with the "p" of "upward" into a 2.5 dB limiter hit (now
  0.1 dB). Both: -14.0 LUFS, true peak -2.2 (05) and -2.3 (06) dBTP on the AAC, video stream identical to the picture,
  sync lag 0 frames.
- The plan scripts that write `shortNN/audio/mix_plan.json` were one-off; the plans themselves are the record.


## Shorts 07 and 08 (2026-12-18)

Two more standalone Shorts, made the way 05 and 06 were. Their narration is the `short07` / `short08` batches in
`tools/vo_shorts.py`. The music is reused, with no new request.

| Short | Picture | Narration | Music | Beds | Loudness and peak (AAC) |
|---|---|---|---|---|---|
| 07 Can You Really Read Someone's Face? | 1104 frames, 46.000 s | 45.05 s; last word 43.05 s | Ep01's R3 (the café) from the widen, cut dead as the replay lands; Ep02's N2 (study) under the filmstrip, out before "They did."; R3 again on the café's return, out before "She did." The dogs are silent | Ep01's `cafe`. Its first two seconds are made a seamless cycle (`cyclic_to`), then copied sample for sample, beds and effects, wherever the clip plays from its frame 0: the replay (f296), both stack passes (f344, f392), both faces (f700, f784) and the last frame run (f1056, byte-identical to f0). The café return ends on the copy's start (`ends_on_src`, `same_gain_as`), so the last frame's chatter runs into frame 0's. `room` under the filmstrip and the pair; none on the dogs | -14.0 LUFS, -2.1 dBTP (decoded -2.15) |
| 08 Why You Want to Do Everything but Do Nothing | 1126 frames, 46.917 s | 46.87 s; last word 44.87 s | Ep02's N3 (the clockwork minuet). From its first note on frame 0, faded out before the first handle tap. From a downbeat on the mouse click that opens the study, cut dead on the last click, so the chime rings alone. Its next phrase under the pullback, faded out after "hallway" so the final second is the clock's | Ep01's `room` in the hall, cut dead on the study's click and back on the chime; none on the study screen | -14.0 LUFS, -2.2 dBTP (decoded -2.25) |

**Effects.** 10 new earshot designs: `dry_click`, `latch`, `type_key`, `piano_note` (D5), `crust` (an earshot `build`), `creak_short`, `hall_tick`, `mouse_click`, `coin` and `skid`. The rest is Ep01's (`REUSE_S0708`), plus Short 06's `chime`.

**Mixer.** Four new bed options and one new step:
- `offset_s`: start a bed partway into its loop.
- `cyclic_to` (with `cyclic_xf_s`, default 0.5 s): crossfade the bed's head with what follows the given point, so the span from `from` to that point loops seamlessly into itself (and into its copies).
- `ends_on_src`: place a bed so it ends just before a given point in its loop.
- `same_gain_as`: give a bed the gain of an earlier bed, so pieces of one continuous bed join with no step.
- `replay`: copy the bed and effect stems of a span onto a later span.

With none of these set, the mixer computes exactly what it did before.

**Short 08 listen notes.**
- **Whisper:** 2 of 100 words differ, both the name "Jiwoong" (heard "Ji wung"). The narration's check counts this the same way.
- **Level changes from the first pass:**
  - Mouse clicks and the crust are aligned on their onsets; on their loudest events the press came 2-3 frames early and the crackle 6 frames early.
  - The chime is aligned on its onset at the cut. It is no longer turned down for "She", which starts 33 ms after it: at the word's -5 dB it was heard as a drum hit (6 %, now 72 %).
  - The tap pairs' ticks are 4 dB up (the first two had been masked by "minute" and "another"). The first coin and the creak are 3 dB up.
- **Low labels, kept:** the creak (31 %) and the first coin (46 %) under the voice. Both are plainly audible: unmasked +14.7 and +21.8 dB.
- **Limiter:** at most 2.0 dB, on voice peaks.
- **Sync:** the video stream is identical to the picture, lag 0 frames.

**Short 08 captions.**
- One lower band (y 1460), as the director planned, with one break override: "Clicks inside" / "could earn money".
- After the re-time the study's coin pile lands at y 1376-1410, under the band, so the "Three rooms ... cost a click" paragraph is raised to y 1290 (`SHORTS['short08']['extra_segments']` in `tools/captions.py`), over the doors' plain bottoms. The pile stays visible through the switch, as the PDF asks.
- `check`: 0 px outside the safe box; the audio is stream-copied (MD5 equal to `_clean`).

**Short 07 listen notes.**
- **Whisper:** 0 of 98 words differ on the mix.
- **"Change the clip" (S7_8):** the narration's notes say Whisper hears "changed" on the full track. On the mixed track the listen check's Whisper hears
  "Change the clip". wav2vec2 (base-960h, greedy) spells "CHANGE THE CLIP" on the voice, the mix and the delivered AAC. Whisper says "Changed" only when given
  a whole 45 s file (the voice or the AAC), and "Change" on any window around the line, so it is Whisper's context, not the audio.
- **Effects heard:** buzz 66 %, offer flick 65 %, blink click 84 %, duplicate's pat 93 %. Off-frame cues: 0.
- **Copies:** each copy's stems equal the open's (differences up to 8e-4, from the limiter's gain; f1056 exactly 0). 50 ms RMS is smooth across every join
  and across the loop from the last frame into frame 0.
- **Music:** 11.3 LU under the voice while speaking (median; p10 6.9, p90 17.2). Limiter at most 1.6 dB, on voice peaks.
- **Sync:** the video stream is identical to the picture, lag 0 frames.

**Short 07 captions.**
- The director's bands: top for S7_2, S7_3 (to "detail") and S7_5, a mid band at y 1230 for S7_6-S7_7, lower (y 1395) elsewhere. One break override:
  "That's the" / "Kuleshov effect".
- Clearance checked on frame crops (f438, f446, f453, f628, f636, f880) of the shrink into the strip, the duplicate print's landing and the KULESHOV EFFECT label: each caption sits on a jacket,
  a frame border or the strip, never a face or the label.
- `check`: 0 px outside the safe box; the audio is stream-copied (MD5 equal to `_clean`).

Rebuild: `$EP tools/foley_shorts.py cand|rank|final short07_08`; `flock <whisper.lock> $EP tools/mix_shorts.py short07|short08 --mux --listen`;
`python3 tools/captions.py plan|render|check short07|short08`.
