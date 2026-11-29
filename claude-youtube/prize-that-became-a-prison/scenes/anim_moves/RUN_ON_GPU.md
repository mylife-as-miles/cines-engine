# Render the camera-move shots (and the animated beats) on a GPU box

Do not start until the author has approved the cost (see "Cost" below).

The package `prize_moves_gpu.tar` unpacks to `gpu_pkg2/`. It holds eight self-contained `.blend` files under
`blend/moves/`, with their textures packed in. Each one is a real Cycles camera move over one of the film's stages.
Each file is the body of the shot plus a 10-frame handle at each end, and the edit takes sub-ranges of the body.
They render at 1920x1080, 24 fps, with motion blur at a 180-degree shutter and the film's AgX view at each stage's
exposure. Cycles runs at 128 samples with adaptive sampling at the stage's own threshold and the denoiser on. Grade A
is applied afterwards by `encode.py`, never in the render.

The other agent's beats package unpacks into the same `gpu_pkg2/` folder, adding `blend/beats/` and `beats.list`.
`run_gpu.sh` renders every shot in every `*.list` file in its folder, in file-name order (`beats.list` before
`moves.list`).

| Id | Stage / camera | Frames | Move |
| --- | --- | --- | --- |
| M1 | visiting_room / empty | 1-212 | truck right with a slight push past the glass divider |
| M2 | home / dining_gene | 1-188 | truck along the foot-end wall: Gene slides across the frame, his striped shadow opens up |
| M3 | home / chair_gene | 1-140 | very slow push on Gene in his chair |
| M4 | void_stage / chair | 1-260 | slow push toward the empty chair |
| M5 | void_stage / pool | 1-212 | crane and tilt down the cone of light, through haze and drifting dust, to the letter |
| M6 | prison_exterior / gate | 1-260 | crane down from 8 m to eye level (the plate position), in falling rain |
| M7 | void_stage / cell_dawn | 1-140 | push in on Dawn on her bunk |
| M8 | void_stage / bags | 1-140 | slow push with a slight arc on the two bags |
| (M6U) | prison_exterior / gate | 1-164 | optional crane up for 07-01; commented out in `moves.list` (not approved) |

## 0. Unpack and verify

```sh
cd /workspace
sha256sum -c prize_moves_gpu.tar.sha256
tar xf prize_moves_gpu.tar            # -> gpu_pkg2/ (unpack the beats tar here too)
cd gpu_pkg2
sha256sum -c MANIFEST.sha256 | grep -v ': OK$' || echo "all files OK"
```

## 1. On every new box

Blender 5.3.0 is already on the persistent storage. Only `/workspace` survives a box, so reinstall its system
libraries, and ffmpeg for the encodes, on every new box:

```sh
apt-get update && apt-get install -y xz-utils libxi6 libxrender1 libxkbcommon0 libsm6 libice6 libgl1 libegl1 \
  libxxf86vm1 libxfixes3 libxext6 libx11-6 libglu1-mesa ffmpeg
export BLENDER=/workspace/blender/blender-5.3.0-linux-x64/blender
$BLENDER --version | head -1          # Blender 5.3.0: the version that built the files
```

## 2. Check the card and the lists

```sh
./run_gpu.sh check       # nvidia-smi, the OptiX devices (exits 1 if none), every listed shot and the frame total
```

Rendering never falls back to the CPU. With OptiX missing, every worker exits with code 3.

## 3. Render and encode

Start the work the moment the box is ready, and keep auto-pause short.

```sh
./run_gpu.sh run         # 2 workers per GPU; each shot is encoded to mp4/<id>.mp4 as soon as its frames are complete
```

- Each worker opens a shot's blend and claims one frame at a time, so the two workers on a card share every shot.
  When one shot runs out of frames, a worker moves straight on to the next, and the card never waits for the slower
  worker at the end of a shot. One syncs the next frame while the other samples.
- Frames already on disk are skipped. A stopped box resumes where it was if you run `./run_gpu.sh run` again.
- `./run_gpu.sh status` shows the frames done per shot, and `ONLY=M5,M6 ./run_gpu.sh run` renders just those shots.
- Logs go to `logs/run_<time>/worker_<i>.log`, one line per frame: `FRAME <id> <nnnn> <seconds> s worker <i> ...`.
- Copy `frames/` and `mp4/` home while it runs (for example `rsync -a frames mp4 <home>:...`), because anything left
  outside `/workspace` is lost when the box stops.

`encode.py` stops if a frame is missing. It applies grade A, converts to YUV with the BT.709 matrix, tags the file
BT.709 and encodes with x264 at CRF 14 (`CRF=` to change). Re-run the encodes alone with `./run_gpu.sh encode`.

## 4. Uncommenting the optional crane up (M6U)

M6 cannot be played backwards for the crane up in 07-01, because its rain falls. If the author approves the extra
frames, remove the `#` in front of the M6U line in `moves.list` and run `ONLY=M6U ./run_gpu.sh run`.

## Cost

Estimated from each blend measured on this project's CPU at the final settings, scaled by the ratio that the
calibration shots gave between the same CPU measurement and their real RTX PRO 6000 frames, with two Cycles
processes per card (`scenes/anim_moves/estimate.py`; the high column uses the hazy corridor's and the walk's ratio,
the low column the typing close-up's). The cost is 98 credits per GPU-hour.

| Id | Frames | CPU sampling per 1080p frame | Box seconds per frame | Credits | Low |
| --- | --- | --- | --- | --- | --- |
| M1 | 212 | 5,893 cpu-s | 7.7 | 45.0 | 31.4 |
| M2 | 188 | 3,639 | 4.7 | 25.0 | 17.6 |
| M3 | 140 | 2,714 | 3.5 | 14.3 | 10.1 |
| M4 | 260 | 931 | 1.2 | 9.4 | 6.7 |
| M5 | 212 | 1,229 | 1.6 | 10.0 | 7.2 |
| M6 | 260 | 3,525 | 4.6 | 33.3 | 23.3 |
| M7 | 140 | 1,768 | 2.3 | 9.6 | 6.9 |
| M8 | 140 | 861 | 1.1 | 5.1 | 3.8 |
| **All eight** | **1,552** | | | **158** | **113** |
| (M6U, optional) | 164 | 3,984 | 5.2 | 24 | 17 |

These totals include about 6 credits for building kernels. Starting the box, setting it up and copying the results
home are extra: the calibration spent 8.4 credits on box setup. The CPU sync per frame is 3-6 cpu-s for every shot,
so no shot is held back by the CPU while the GPU waits.
