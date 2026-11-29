# Render the plate shots as real camera moves on a GPU box (package 3)

Do not start until the author has approved the spend. The estimate is in `estimate.json` and in the shot table
`SHOTS.md`; `./run_gpu.sh forecast` re-forecasts from the box's own times after the probe.

`prize_moves3_gpu.tar` unpacks to `gpu_pkg3/`:

- `blend/<stage>/<camera>.blend`: one file per stage camera. Each shot of the cut that used that plate is its own
  moving camera `cam_<id>` in the file. The figures and the set stand still; only the camera moves.
- `tex/`: every texture, stored once. The blends reference it by relative path (`//../../tex/...`), so `tex/` must stay
  beside `blend/`. A worker stops with exit code 4 if a texture is missing.
- `moves3.list`: every shot, `<id> <blend> <first> <last>`, grouped by blend. Each file is the shot plus a 6-frame
  handle at each end; the cut uses `first+6..last-6`. The last block holds shots whose stage camera already has a
  rendered package-2 move in the cut: render them last, or `SKIP` them.
- `probe.list`: the middle frame of every shot. `probe_mini.list`: the middle frame of one shot per stage.

Render settings, baked into every blend: 1920x1080, 24 fps, Cycles, motion blur at 180 degrees, each stage's own
exposure, AgX look, world, adaptive threshold and Cycles trims, persistent data and an animated seed. Grade A is
never in the render: `encode.py` applies it afterwards with BT.709 at CRF 14.

**The one quality setting is `SPP` (with `DENOISER`):**

- `SPP=128 DENOISER=OIDN` is the default and package 2's quality.
- `SPP=32 DENOISER=OPTIX` is the cheap alternative to test.

Each setting writes to its own folder, `out_<SPP>_<DENOISER>/` (`frames/`, `mp4/`, `logs/`), so the two never mix.

## 0. Unpack and verify

```sh
cd /workspace
sha256sum -c prize_moves3_gpu.tar.sha256
tar xf prize_moves3_gpu.tar && cd gpu_pkg3
sha256sum -c MANIFEST.sha256 | grep -v ': OK$' || echo "all files OK"
```

## 1. On every new box

Blender 5.3.0 is on the persistent storage. Reinstall its libraries and ffmpeg:

```sh
apt-get update && apt-get install -y xz-utils libxi6 libxrender1 libxkbcommon0 libsm6 libice6 libgl1 libegl1 \
  libxxf86vm1 libxfixes3 libxext6 libx11-6 libglu1-mesa ffmpeg
export BLENDER=/workspace/blender/blender-5.3.0-linux-x64/blender
./run_gpu.sh check        # OptiX card, ffmpeg, tex/, every blend, the frame totals
```

Rendering never falls back to the CPU: with no OptiX device every worker exits with code 3.

## 2. Probe first

```sh
LIST=probe_mini.list ./run_gpu.sh probe                      # 128 spp, one frame per stage
LIST=probe_mini.list SPP=32 DENOISER=OPTIX ./run_gpu.sh probe  # the same frames at 32 spp + OptiX
```

- Compare the two sets of frames side by side: `out_128_OIDN/frames/<id>/` and `out_32_OPTIX/frames/<id>/`.
- Each probe ends with `./run_gpu.sh forecast`. It gives the box seconds per frame it measured, and the credits for
  the whole run at that setting.
- `LIST=probe.list` probes every shot (one frame each) instead. See `estimate.json` for what each probe costs.
- Probe frames are part of the run at the same setting: they are not rendered again.

## 3. Run

```sh
./run_gpu.sh run                          # or: SPP=32 DENOISER=OPTIX ./run_gpu.sh run
SKIP=05-04,05-06,07-10,09-09,09-11,08-14,00-23,09-14,08-16 ./run_gpu.sh run   # without the package-2 cameras
ONLY=00-02,00-03 ./run_gpu.sh run         # some shots only
./run_gpu.sh status                       # frames per shot, and which MP4s exist
```

- `run_gpu.sh run` starts 2 workers per GPU (`PER_GPU`). Each worker claims one frame at a time, so the two workers
  on a card share every shot.
- Each shot is encoded to `out_<SPP>_<DENOISER>/mp4/<id>.mp4` as soon as its frames are complete: all its frames,
  handles included, with grade A.
- The run is resumable. Frames on disk are skipped, so run the same command again after a stop.
- Logs, one line per frame: `out_*/logs/<list>_<time>/worker_<i>.log`, `FRAME <id> <nnnn> <seconds> s ...`.
  After each blend opens there is one warm-up line, `WARM <blend> <seconds>`.
- **This script uploads nothing.** Copy `out_*/mp4` (and `frames/` if wanted) home in small batches while it runs.
  If you use presigned upload links, issue them just before each upload: they expire within 1-2 hours.

## Fixed since package 2

- `run_gpu.sh` runs under `set -eu` without `pipefail`. The newest-frame test is a `find -newer -quit` with no
  pipe. In package 2, `ls -t | head -1` took SIGPIPE and the script exited.
- Uploading is no longer in the runner; see the last bullet of step 3.
