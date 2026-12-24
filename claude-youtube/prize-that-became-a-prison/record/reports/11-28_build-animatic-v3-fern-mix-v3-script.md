# Build animatic v3 (fern mix, V3 script)

*Helper report, 2026-11-28 10:53 UTC*

Animatic v3.1 is rendered with the camera moves and the three new narration lines. It runs **12:50.12** (18,483 frames, 1920x1080, 24 fps, BT.709), and the new camera speeds land on fern's ranges. Nothing is committed. One process at a time, 2 threads throughout; one exception: a short audio loudness read ran while the contact-sheet check was decoding.

**Files**
- Film: `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/film/animatic_v3_1.mp4`
- Review copy: `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/film/animatic_v3_1_review_720p.mp4` (CRF 27, AAC 128k, bt709 tags, 44 MB)
- Edit list: `design/edit/EDL_v3.md` and `EDL_v3.json` (each 3D shot is now listed as e.g. "tilt up at 5.5 %/s")

**Loudness**
- Film: -14.1 LUFS integrated, -1.3 dBTP, LRA 3.2.
- Review copy: -14.2 LUFS, -1.7 dBTP. A plain AAC 128k encode overshot to -0.8 dBTP, so I limited the peaks before encoding.
- The narration is its own stem (`out/audio/mix_v3_narration.flac`), beside `mix_v3_without_narration.flac`.

**Lines added in v3.1**
- **Tim's 2024 lines:** all 22 slots are read by the narrator, the GPO transcript's words exactly, 12 of them with a short lead-in. Each slot stays its own file (`audio/vo/scratch_v3/t24/`) and the captions follow the read.
- **Tim's promise (08.R3):** the Reuters interview, 177.80 to 195.62 s, plays after "He never saw Dawn come home." and 1.5 s of silence. It lands at **10:24** on this cut's clock, not 11:10, because it is anchored to that line.
  - Picture: the empty chair with his words as a card until Reuters cuts to him, then a medium close-up of Tim in the white hoodie.
  - No Reuters graphics and none of the Nelson Wells material.
- **Your three new lines** (1:24 sweepstakes, 5:17 "What her brother and the authorities both say:", 13:13 State Department):
  - Re-voiced with am_michael at 1.0, 1.0 and 0.81.
  - The ASR check heard every word right, and "Dawn" came through as Dawn.
  - They add 0.16, 1.21 and 1.96 s. I rounded each slot up to whole frames, so the rest of the film moved by whole frames.
  - I did not touch SCRIPT_V3.md.

**Camera motion**
- Every 3D shot now has a move chosen by content, a target speed and a pace (fast, story or hold), written per shot into `cut_v3.json`.
  - Moves: push 33, drift 30, pan 29, truck 28, crane 9, tilt 7, pull-out 5.
  - The three match-cut pairs keep a plain push carried across the cut.
  - Where a plate measured off its target in a trial, the shot carries a small correction (`gain`).
- The new moves in `tools/assemble.py`:
  - A moving crop centre for pans and tilts. Trucks, pedestals and cranes add a depth slide, so near layers travel further.
  - A pull-out halves the depth push so it stays inside the plate.
  - A slow drift: 0.15 % amplitude, under 0.5 Hz, eased in and out.
  - Easing never drops below 0.8 of the shot's average speed, so nothing stalls.
  - Moves start from at least 1.10 zoom, and a check found no shot pulling in a plate edge.
  - v2's shots are unchanged, and the colour check passes.
- Neighbouring shots alternate direction. No shot is planned below 1.25 %/s.
- Re-rendered every 3D shot one process at a time (153, then 6 after the speed floor).

**Measurement** (`shot_motion.py` on the 720p review copy, 152 shots in the 3D category):

| Group | Shots | Median %/s | p25 | p75 |
|---|---|---|---|---|
| All 3D | 152 | 4.30 | 3.04 | 5.75 |
| Fast (first 3 min, quick montage shots) | 74 | 5.60 | 5.05 | 6.25 |
| Story | 54 | 3.31 | 2.91 | 3.84 |
| Holds | 13 | 1.98 | 1.54 | 3.01 |

- For comparison, v3's 3D median was 0.94 %/s.
- 3 shots measure under 1 %/s:
  - **04-09 and 04-12:** the held split frame ("two conversations, in one room"). It is a graphics piece in the 3D category and is held still by design.
  - **07-14:** the 14.3 s pool of light under Tim's letter. It tilts and pushes at about 2.7 %/s, but a soft cone on black has almost no detail and the letter card does not move. It measures 0.12, the freeze check flags it, and it still looks still on screen.

**Other checks:** the frame count matches the EDL. No black frames, no red outside the seam, and the colour check passes. The other frozen stretches are the real-clip freezes and the type cards.

**What's weak**
- **07-14:** needs haze or dust in the void, or a different plate.
- **The metric on dark plates:** it misreads the dark void-stage and low-detail plates (00-19 reads 12.8, 01-29 reads 62, 06-13 reads 6.0) although their moves are on target. The per-shot corrections come from those same noisy readings.
- **Zoom softness:** most plates are only 1280x720, and long moves push to 1.5 to 1.8x, with inserts up to 2.1x (09-11), so they go soft. Higher-resolution plates would help.
- **No depth maps:** checkin_hall/scale, void_stage/cell_dawn and home/kitchen_over still have none, so their moves are flat.
- **Pronunciation:** Baiyun is still not confirmed by ASR (it hears "Bayouin"); needs a listen. In 07.T4, "refuse" is heard as "refused".
- **Licences:** still needed for Reuters (IN-16), NBC and C-SPAN, and the family's permission for the photographs.

**Changed files**
- `tools/assemble.py`
- `design/edit/cut_v3.json`. Your commit 560278d already has the camera moves; the speed floor needed no change to it.
- `design/edit/EDL_v3.json` and `EDL_v3.md`
- `audio/vo/scratch_v3/01_03.wav`, `04_11.wav`, `09_10.wav`, plus `lines.json` and `lines_parsed.json`
- `out/audio/mix_v3*`
- Scratch, in `$WORK/`:
  - The cut builder: `anim_v3/build_cut_v3.py`
  - The motion tools: `anim_v3/motion/` (`sim_motion.py`, `edge_check.py`, `report.py`)
  - The measurement: `analysis/v31_motion2.json`

5.9 GB of disk is free. v3's 663 MB film is still in out/film if you need the space.
