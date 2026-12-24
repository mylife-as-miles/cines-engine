# Build real Blender camera moves for 113 shots

*Helper report, 2026-11-29 15:21 UTC*

## Option B: 30 shots built, CPU-checked and packaged. All 30 come to about 188 credits, so I recommend 17 at about 111

The author's 30 shots are built as real Cycles camera moves, sized on **EDL_v3_4.json**. Every shot has 6-frame handles, 1920x1080, 24 fps, motion blur at 180 degrees, and the stage's own exposure and AgX look. Grade A is applied only in `encode.py`. The default setting is 32 spp with the OptiX denoiser.

**All 30 do not fit in 120.** At 32 spp + OptiX the estimate is about **188 credits**: 161 rendering, 11 for kernel builds, 7 for scene warm-ups and 8 for box setup. 128 spp + OIDN would be about 326.

**Recommended: drop 13 and render 17.**
- **Total: about 110.8 credits** for 2,726 frames, including the 8 for setup.
- An optional probe of those 17 adds about 4.4, for **about 115.2** in all.
- The runner now has a hard credit ceiling. With `CEILING=120 SPENT=<spent so far>` it stops the workers at 120 whatever the real times turn out to be. If the box is faster than the estimate, it carries on into the dropped shots in priority order.
- Commands: `SKIP=08-09,04-13,05-08,03-00,06-11,06-00,03-04b,06-08,07-10,05-09,08-11,02-01,01-18b CEILING=120 SPENT=<…> ./run_gpu.sh run`. The probe (optional) is the same `SKIP=…` with `./run_gpu.sh probe`.

The other 77 of the original 107 plate shots were not built, as you asked.

### The 30 shots
Box-s/frame is two workers on one RTX PRO 6000. Credits are at 32 spp + OptiX.

| Id | Stage/camera | Move | Frames | Box-s/frame | Credits | Plan |
|---|---|---|---|---|---|---|
| 01-00 | chicago_night/wide | dolly +0.98 m, crane arc -4.3°, arc +2.2° (starts on the plate) | 120 | 0.99 | 3.23 | keep |
| 01-18b | evidence_table/laptop | arc +9.0°, dolly +0.37 m | 181 | 1.28 | 6.33 | drop 13 |
| 02-00 | hongkong_street/wide | push 4.24 m down the street, arc +8.3° | 156 | 1.56 | 6.61 | keep |
| 02-01 | hongkong_street/window | arc +2.2°, dolly +0.11 m | 132 | 1.37 | 4.92 | drop 12 |
| 02-03 | hotel_room/window | arc -20° round Dawn | 172 | 0.97 | 4.52 | keep |
| 03-00 | hotel_room/overhead_pre | arc +11.9°, dolly +0.15 m | 156 | 1.01 | 4.31 | drop 4 |
| 03-01 | hotel_room/pack | arc +6.9°, dolly +0.32 m | 193 | 1.01 | 5.30 | keep |
| 03-04b | leather_market/stall | safe push 0.40 m (arc +1.6°) | 150 | 1.28 | 5.23 | drop 7 |
| 03-18 | baggage_belt/curtain | arc +8.3°, dolly +0.73 m | 165 | 1.16 | 5.22 | keep |
| 04-00 | departure_gate/wide | arc +11.3°, dolly +0.34 m | 156 | 1.40 | 5.96 | keep |
| 04-13 | inspection_room/overhead | arc -17.5° (top-down) | 147 | 1.36 | 5.44 | drop 2 |
| 05-00 | detention_corridor/corridor | arc +2.7°, dolly +0.09 m | 156 | 1.44 | 6.12 | keep |
| 05-04 | void_stage/pool | rises 0.44 m, tilts down 4.9°, arc +1.5°; **no letter** | 198 | 0.85 | 4.56 | keep |
| 05-08 | baggage_belt/overhead | arc +14.8° (top-down) | 128 | 1.15 | 4.00 | drop 3 |
| 05-09 | hongkong_street/wide | push 5.08 m, arc +9.0° | 135 | 1.73 | 6.34 | drop 10 |
| 06-00 | courtroom/bench | arc +6.5°, dolly +0.07 m | 156 | 1.43 | 6.08 | drop 6 |
| 06-08 | prison_exterior/wall | safe push 2.40 m down the road, in rain | 216 | 1.19 | 7.00 | drop 8 |
| 06-09 | prison_exterior/**tower** | crane arc -12° plus 2.92 m dolly, settling onto the plate framing, in rain | 225 | 1.11 | 6.77 | keep |
| 06-11 | courtroom/bench | arc +8.8° | 137 | 1.41 | 5.25 | drop 5 |
| 06-13 | void_stage/dawn_close | arc +9.8°, dolly +0.08 m | 129 | 1.01 | 3.56 | keep |
| 07-00 | prison_exterior/tower | arc +9.9°, dolly +0.60 m, in rain | 156 | 1.07 | 4.56 | keep |
| 07-01 | prison_exterior/gate | crane up 3.11 m from eye level, in rain | 146 | 1.31 | 5.21 | keep |
| 07-10 | home/dining_gene | arc +10.4°, dolly +0.12 m | 129 | 1.25 | 4.39 | drop 9 |
| 08-00 | home/blinds | arc +21.1°, dolly +0.29 m | 156 | 1.02 | 4.32 | keep |
| 08-09 | tim_desk/letters | arc +9.0°, dolly +0.93 m (174 mm, top-down) | 224 | 1.33 | 8.08 | drop 1 |
| 08-10 | tim_desk/desk | arc +20° round Tim | 171 | 1.38 | 6.44 | keep |
| 08-11 | tim_desk/window | arc +20° | 179 | 1.32 | 6.42 | drop 11 |
| 09-00 | visiting_room/wide | arc -16.3°, dolly +0.23 m, ending on the plate: Dawn comes out from behind the partition | 156 | 1.36 | 5.79 | keep |
| 09-03 | visiting_room/reverse | arc +7.0°, dolly +0.06 m | 137 | 1.37 | 5.10 | keep |
| 09-13 | inspection_room/match | arc +8.2°, dolly +0.22 m | 134 | 1.18 | 4.29 | keep |

All 30 come to 4,796 frames with handles.

**Chapter cards.** Seven of the eight are kept, each with a slow arc or crane at about 2 %/s: 01-00, 02-00, 04-00, 05-00, 07-00, 08-00, 09-00. The eighth, 03-00, is drop 4.

**The v3.4 changes are in:**
- 06-09 is now on the tower camera (8.88 s).
- 08-09 is 8.83 s and 08-11 is 6.96 s.
- 03-18 was re-cut one frame shorter.
- 06-08 ends on the wall push, and 06-09 opens high and frontal on the tower, so they do not share a framing.

### Why these 13 drop first
In drop order:
1. **Top-down shots** (08-09, 04-13, 05-08, 03-00): with almost no parallax, a 2D turn or zoom of the plate looks nearly the same.
2. **Stage changed since the plate** (06-11, 06-00): see the first decision below. That needs the author's call first.
3. **Safe pushes only** (03-04b, 06-08).
4. **Already covered** (07-10): package 2's M2 already gives that room a real move.
5. **The rest** (05-09, 08-11, 02-01, 01-18b): the costliest, or ones where the 2D push is close.

The reasons are also in `scenes/anim_moves3/drop_order.txt`.

### Shots that could not move freely
- **03-04b** stands inside a narrow stall: any arc sees past the partition into void, so it is a safe push.
- **06-08**: any arc along the wall shows the backs of the far end and the yard flats, so it is a safe push.
- **Prison rain**: the stage's still rain is single-sided ribbons that hang in the air under a move. It is replaced by falling rain, as in package 2's M6.
- **07-01 and 06-09**: the automatic back-face check flagged geometry seen from above. I judged both on the frames instead and found nothing broken at check resolution.
- **01-00, 02-00 and 09-00** were re-planned: the default arc either went through a wall, or (09-00) hid Dawn at both ends.

### Decisions for the author
1. **Four stages changed after the plates the cut was approved on.** The renders follow the current stage code; I did not revert anyone's edits.
   - **Courtroom bench (06-00, 06-11):** reframed in commit d16d76a, 27 Nov 08:22. It now shows one chair instead of three.
   - **Baggage belt overhead (05-08):** rolled 17° in commit 4fd08df.
   - **Inspection room overhead (04-13):** the table no longer has the duffel.
   - **Smaller differences:** 02-03 frames slightly tighter, and 07-10 now has a mug on the table.
2. **32 spp + OptiX saves less than expected.** Adaptive sampling already stops most pixels early at 128 spp. The measured 128/32 sampling ratio is about 1.5-1.6 at threshold 0.03, and about 4 at 0.012. A fixed per-frame cost of about 0.57 box-seconds then dominates.
3. **The 32 spp + OptiX look in motion is untested.** Possible denoiser crawl, rain and motion blur can only be judged on GPU frames. Suggestion: check the first finished MP4 before letting the rest run, or run `probe_mini.list` at both settings.

### Package
- **File:** `/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/anim_moves3/prize_moves3_gpu.tar`, 408.2 MB.
- **sha256:** `a7fb79eef8f738213229b5e390a26266fa966688b78f4a245aee186ce3125104` (also in `.tar.sha256` beside it).
- **Contents:**
  - 27 blends, one per stage camera, with each shot on its own camera `cam_<id>`: 257 MB.
  - One shared `tex/` folder of 75 textures (151 MB), referenced by relative path.
  - `moves3.list`: the 17 keepers first, then the 13 drops with the most dispensable last.
  - `probe.list` (the middle frame of each of the 30 shots) and `probe_mini.list`.
  - The runner `run_gpu.sh`, which renders and encodes only and never uploads. It runs without `pipefail`, and the newest-frame test no longer uses a pipe.
  - Its worker `render_queue3.py`, with `SPP` and `DENOISER` as the one quality setting.
  - `encode.py` and `grade_A.txt`, `forecast.py`, `estimate.json`, `SHOTS.md`, `RUN_ON_GPU.md`, `MANIFEST.sha256`, and `source/`.

### Contact sheets
`out/anim_moves3/check/sheet_<stage>.jpg`, 15 sheets. Each row is one shot: the edit's crop of the plate, then the first, middle and last frame of the file, handles included.

### What I looked at, and what is estimated
- **Looked at by eye:**
  - First, middle and last frames of all 30 shots: CPU, 480x270, 12 spp, OIDN, rendered from the package blends.
  - Three frames rendered by the GPU worker (on CPU) from the unpacked tar. Their checksums and manifest passed, and they match the check frames, rain and textures included.
  - The grade-A encode of a dry run, and the ceiling stop, tested with a stand-in for Blender.
- **Not verified:** motion smoothness, motion blur, OptiX denoising, the rain at full resolution, and any real GPU time.
- **Estimated:** every credit figure.
  - Method: each shot's CPU sampling cost, measured on its middle frame, put through a line fitted to package 2's eight measured GPU times. The line is box-s = 0.568 + 0.000935 × CPU-s at 1080p; its fit is within -26% to +15% of package 2's measured times.
  - Kernel builds are counted at a conservative 400 s.
  - Probe extra counts only warm-ups, since probe frames are kept for the run.

### Code
`scenes/anim_moves3/`, pushed to ccr-1ecbd2a4-3qp65v. `scenes/stages` was not touched. No GPU, Higgsfield or paid tool was used.

### Memory
I applied two of the author's notes:
- **Never put on-screen labels in the videos:** the shot labels are only on the internal contact sheets, never in a render.
- **Look at edits before reporting them done:** I looked at every sheet before reporting.

Nothing new to save.
