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
