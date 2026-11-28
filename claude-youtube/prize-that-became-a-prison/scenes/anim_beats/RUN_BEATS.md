# The animated key beats on the GPU box

Do not start until the author has approved the cost (the estimate is in the lead's report and in
`python3 scenes/anim_beats/estimate.py`).

`prize_beats_gpu.tar` unpacks into `gpu_pkg2/`, beside the camera-move package (`prize_moves_gpu.tar`, built by
`scenes/anim_moves/package.py`), which brings the runner: `run_gpu.sh`, `render_queue.py`, the calibration's
`render.py`, `encode.py`, `check_gpu.py` and `grade_A.txt`. The runner reads every `*.list` in the folder, so the beats
render in the same run as the camera moves, or alone with `ONLY=B1,B6,...`.

```sh
cd /workspace
sha256sum -c prize_beats_gpu.tar.sha256 && tar xf prize_beats_gpu.tar
cd gpu_pkg2 && sha256sum -c MANIFEST_beats.sha256 | grep -v ': OK$' || echo "all beat files OK"
./run_gpu.sh check          # lists the beats with the moves
ONLY=B1,B6,B7 ./run_gpu.sh run
```

Every file is self-contained (textures packed; the curtain strips' motion is stored as shape keys, the rain, dust and
ripples are node trees: nothing to bake or upload), renders frames 1-N at 1920x1080, 24 fps, Cycles 128 samples,
adaptive 0.03, the denoiser, motion blur at a 180-degree shutter, AgX at the stage's exposure. Grade A is applied by
`encode.py` afterwards, never in the render. The cut uses each file's frames 11 to N-10 (a 10-frame handle each end).

| Id | File | Frames | What moves |
| --- | --- | --- | --- |
| B1 | blend/beats/B1_typing.blend | 1-116 | Dawn's hands typing (calibration shot A) |
| B6 | blend/beats/B6_tote.blend | 1-128 | the officer raises the tote 7 cm off the bench; the camera tilts with it |
| B7 | blend/beats/B7_door.blend | 1-128 | the cell door swings shut (slam at frame 71, still by 78); the camera pushes in |
| B4 | blend/beats/B4_hk_rain.blend | 11-106 (file 1-116) | Dawn walking in the Hong Kong rain (out/ab_hk) |
| B5a | blend/beats/B5a_belt_overhead.blend | 1-140 | the bags along the belt from above; the camera trucks with them |
| B5b | blend/beats/B5b_belt_curtain.blend | 1-128 | the bags out through the strip curtain toward the lens |
| B2 | blend/beats/B2_walk.blend | 1-116 | the walk to the check-in scale (calibration shot B) |
| B3 | blend/beats/B3_corridor.blend | 11-106 (file 1-116) | dust in the corridor light (calibration shot C) |
| B5c | blend/beats/B5c_belt_tunnel.blend | 1-128, commented out in beats.list | the bags away down the tunnel (dropped to fit the budget) |

Checks before paying for the rest: render frame 64 of each beat first (`ONLY=B7 ...` with the queue, or
`$BLENDER -b --factory-startup -P render.py -- --blend blend/beats/B7_door.blend --out test/B7 --frames 64
--device OPTIX`) and compare it with the local preview still (`out/anim_beats/preview_<beat>_f*.jpg`).

A note on motion blur with persistent data (measured on B7 on 28 Nov): Cycles, keeping the scene between frames as
these renders do, left a stale shadow of an object that stopped moving (the shut door rendered black, shadowed by its
own open position). Every moving object in B5-B7 therefore keeps a sub-pixel drift and never stops; the frames rendered
in sequence matched frames rendered alone.
