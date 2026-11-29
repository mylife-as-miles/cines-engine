# GPU package 3: option B, real camera moves on plate shots (29 Nov 2026)

Status: **rendered.** The author approved 17 shots at an estimated 111 credits, with a hard stop at 120. The run spent
**118.69 credits** (two boxes; see below). All 17 MP4s are in `out/gpu_pkg3_results/mp4/` (1920x1080, 24 fps, BT.709,
grade A, 6-frame handles at each end), checked against the box's checksums (`SHA256SUMS` there). The package and its
tools are in `scenes/anim_moves3/` (`RUN_ON_GPU.md`, `SHOTS.md`, `estimate.json`, `drop_order.txt`).

**Film GPU total: 496.62 credits** (package 1 and tests 120.41, package 2 257.52, package 3 118.69), inside the
author's 300-500.

## Run report

| Box | When (UTC) | Credits | How it ended |
| --- | --- | --- | --- |
| 313b55b0 | 18:08-18:17 | 13.82 | Idle stop. Both workers quit on their first frame: `Failed to create OptiX denoiser` on this RTX PRO 6000 (Blackwell). |
| 0d826278 | 18:42-19:46 | 104.87 | Stopped by me after the 17 MP4s were uploaded. 32 spp with OIDN on the card (`denoising_use_gpu`). |

- The runner's ceiling was set to 117 (with the first box counted), leaving room for the uploads under 120.
- Measured: 3233 s wall for 2726 frames on two workers, about 1.19 box-seconds a frame against an estimate of 1.18.
  02-00 and 04-00 ran slower than estimated, most others faster.

**What to do next time**
- Probe one frame on the box before a run. The OptiX denoiser does not start on these boxes; use `DENOISER=OIDN` (the
  worker now sets `denoising_use_gpu`).
- A run that fails leaves the box idle until its auto-pause: watch the first log lines.

## Checks (`check_clip.py`, every MP4)

- Camera steps even: the largest change of step is 0.15 px at 480 px wide, except 07-01's crane, 0.36 px, in its end
  handle.
- No flicker: the largest frame-to-frame luma jump is 0.10.
- Noise after the camera step: 0.27-1.42 median; highest on the rain shots (06-09, 07-00), as expected.
- The first clip (01-00) was also looked at full size before the run went on: clean, no denoiser blotches.

## In the cut (v3.5)

16 of the 17 play in place of their 2D plate moves (clips `R-3-<id>`). **09-13 stays a plate**: 09-14 continues its
push through the exact match cut from the inspection table to the bags (YES to WHEN?), which the fresh review asks to
keep; the render's 3D arc would break the match.
