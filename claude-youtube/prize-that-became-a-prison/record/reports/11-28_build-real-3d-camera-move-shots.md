# Build real 3D camera-move shots

*Helper report, 2026-11-28 19:50 UTC*

## Camera-move package (M1-M8): done, nothing rented or called

All eight blends are built, previewed here for free, measured, and packed into one tar with a runner. Nothing paid was touched (no GPU, no Higgsfield), and no permission prompts were denied.

**Total estimate: about 158 credits for 1,552 frames, or 113 at the calibration's best ratio, plus about 8 for box setup.** At the high figure that is over the 130-150 target. **Drop M3 first** (5 s hold on Gene; its 2.5D push over a depth map already reads), which brings it to about 144. After that, shorten or drop M1: it is the most expensive at 45 credits (glass plus room-wide haze), and its plate also has a depth map. Keep M5 (required), M2 and M6 (the biggest 3D gains), and M4/M7/M8 (cheap).

| Id | What it shows / move | Frames | %/s: tool / similarity fit | Credits (low) | Risks |
|---|---|---|---|---|---|
| M1 | Empty booth. Truck right 0.74 m with a push; the glass frame, baffles and back wall shift against each other; the near phone ends large enough for the 09-09/09-11 inserts | 1-212 | 3.04 / 2.04 | 45.0 (31.4) | The empty stool can't be shown: it sits below the inmates' counter, and no visitor-side eye height under about 2.5 m sees it. Far phone reaches the left edge in the last 0.5 s |
| M2 | Dining, Gene. 1.0 m truck along the foot-end wall: Gene slides right to left, his striped shadow opens on the end wall, the near chairs and table edge pass on the left | 1-188 | 3.56 / 2.92 | 25.0 (17.6) | Built from current home code. Since the plate Gene now holds a mug and the bowl has moved; nothing looked unfinished. TV is behind the camera, so no corner pins (none of the 8 shots sees a screen) |
| M3 | Gene in his chair. 0.42 m push, aim rising 11 cm to keep headroom | 1-140 | 2.26 / 2.16 | 14.3 (10.1) | Drop first |
| M4 | Empty chair. 0.70 m push, aim sinking 10 cm so the feet stay in | 1-260 | 2.79 / 2.01 | 9.4 (6.7) | 08-16 + 08-16b run 13.8 s against a 10 s body |
| M5 | Pool. Crane/tilt from mid-cone down into the pool. Haze raised to 0.020 with two still noise scales; 6,500 drifting dust motes inside the beam only; ends on a letter I added (unfolded trifold sheet, illegible handwriting) | 1-212 | 3.39 / 3.39 (v3.1: 0.12) | 10.0 (7.2) | **The letter is my reading of "ending on the letter"**: no letter existed in the stage. It also appears in the Ch 05 uses' last seconds. 07-14 is 14.3 s against 8 s |
| M6 | Gate. Crane down from 8 m to the plate position, level with the plate's lens shift; the cell block sinks behind the wall | 1-260 | 4.42 / 2.80 | 33.3 (23.3) | The stage's still rain would hang frozen, so I rebuilt it as falling rain (17,354 drops, lit per frame from the stage's own lamp model) and matched it side by side against the current stage still. **Cannot be played reversed** (the rain would rise). Optional crane-up M6U (6 s, 164 frames, about 24 credits) is packed, commented out in moves.list. 08-17 is 11.2 s against 10 s |
| M7 | Dawn on her bunk. 1.15 m push; window shaft and bunk come forward | 1-140 | 2.82 / 2.94 | 9.6 (6.9) | Right edge is the cell wall's end and the void, as in the plate |
| M8 | The bags. 4.5° arc with a 0.34 m push; the gap between case and duffel closes | 1-140 | 2.15 / 0.45 | 5.1 (3.8) | — |

- **Speed measurements:** on dark frames with parallax (truck, crane, arc), `shot_motion.py`'s full-homography fit reads high. On M6 it has a noise floor of about 4.5 %/s: per-pair readings spread from 2.2 to 12.3, and a 38% shorter crane barely moved the result. A similarity fit on the same matches tracks the real geometry, so I tuned to it where the two disagree and give both numbers above. M5 and the push-ins agree on both.
- **Cost basis:** each blend's CPU sampling cost was measured at final settings with `measure_cpu.py`, then scaled by the calibration's own ratio of CPU cost to RTX PRO 6000 box time (two processes per card). CPU sync is 3-6 cpu-s per frame for every shot, so no shot is CPU-bound. M1, M2, M4 and M6 were measured before their last move tweaks; the scene is the same, so the cost per frame should barely change.
- **Previews:** each was every 3rd frame at 640x360, 8-12 samples. Wall time was 7-15 minutes, but up to 23 minutes when the machine was shared, so some ran past the 15-minute guide.

## Runner and package
- `run_gpu.sh run` reads every `*.list` in its folder. The other agent's beats.list already parses with it, so that's 16 shots in all. Each worker claims one frame at a time, two per GPU, so a card never idles at a shot boundary. It resumes after a stop and encodes each finished shot with grade A at CRF 14 on the BT.709 path.
- I dry-ran the claiming, resume and encode locally on CPU at tiny size. That caught and fixed a bug where ffmpeg swallowed the rest of the shot list.
- The tar unpacks to `gpu_pkg2/`, and the beats tar should unpack there too. If it ships its own `run_gpu.sh` or `render.py`, they must be identical or left out. The runner renders each blend at its saved Cycles settings, so beats that need other options (Eevee, say) need another path.
- Tar: 161.8 MB, sha256 `91d7adb79ebcdd2280bb2bbb0db41a54de49574994be5642e8f44ce216071041`. I verified the checksum, the unpack and the manifest.

Files are in /home/user/cines-engine/claude-youtube/prize-that-became-a-prison:
- Code (not committed): `scenes/anim_moves/`, including `RUN_ON_GPU.md`, `run_gpu.sh`, `render_queue.py`, `build.py`, `shots.py`, `rain.py`, `estimate.py`
- Blends: `out/anim_moves/blend/*.blend`
- Previews: `out/anim_moves/preview/<id>_preview.mp4`, stills in `out/anim_moves/preview/stills/`
- Cost: `out/anim_moves/logs/measure_*.log`, `out/anim_moves/estimate.json`
- Tar: `out/anim_moves/prize_moves_gpu.tar` (+ `.sha256`)
- List: `out/gpu_pkg2/moves.list`

Free disk is 4.3 GB. I did not use stored memory.
