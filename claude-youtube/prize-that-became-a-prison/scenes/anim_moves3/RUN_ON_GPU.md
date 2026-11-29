# Render the plate shots as real camera moves on a GPU box (package 3, option B)

Do not start until the spend is approved.

**Option B:** the author chose 30 shots, at 32 samples with the OptiX denoiser. Moves are sized on
`design/edit/EDL_v3_4.json`.

**Cost:**

- All 30 shots are estimated at about 188 credits.
- The 17 recommended shots are about 111 credits, or about 115 with a probe.
- `estimate.json` has the numbers per shot, `SHOTS.md` has the shot table, and `drop_order.txt` (in `source/`)
  explains the 13 shots left out.
- After a probe, `./run_gpu.sh forecast` re-forecasts from the box's own times.

`prize_moves3_gpu.tar` unpacks to `gpu_pkg3/`:

- `blend/<stage>/<camera>.blend`: one file per stage camera. Each shot is its own moving camera `cam_<id>` in the
  file. The figures and the set stand still; only the camera moves.
- `tex/`: every texture, stored once. The blends reference it by relative path (`//../../tex/...`), so `tex/` must
  stay beside `blend/`. A worker stops with exit code 4 if a texture is missing.
- `moves3.list`: every shot, as `<id> <blend> <first> <last>`.
  - Each file is the shot plus a 6-frame handle at each end. The cut uses `first+6..last-6`.
  - The 17 recommended shots come first, grouped by blend.
  - The 13 drop candidates follow, the most dispensable last.
- `probe.list`: the middle frame of every shot. `probe_mini.list`: the middle frame of one shot per stage.

Render settings, baked into every blend:

- 1920x1080, 24 fps, Cycles, motion blur at 180 degrees, persistent data and an animated seed.
- Each stage's own exposure, AgX look, world, adaptive threshold and Cycles trims.
- Grade A is never in the render. `encode.py` applies it afterwards, with BT.709 at CRF 14.

**The one quality setting is `SPP` with `DENOISER`:**

- The default is `SPP=32 DENOISER=OPTIX`, option B.
- `SPP=128 DENOISER=OIDN` is package 2's quality.
- Each setting writes to its own folder, `out_<SPP>_<DENOISER>/` (`frames/`, `mp4/`, `logs/`), so the two never mix.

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

Rendering never falls back to the CPU: with no OptiX device, every worker exits with code 3.

## 2. The recommended run: 17 shots, with a hard ceiling

```sh
DROP=08-09,04-13,05-08,03-00,06-11,06-00,03-04b,06-08,07-10,05-09,08-11,02-01,01-18b
SKIP=$DROP ./run_gpu.sh probe                      # optional, about 4 credits beyond the run: real per-frame times
SKIP=$DROP CEILING=120 SPENT=<setup + probe so far> ./run_gpu.sh run
```

- **`CEILING`** stops the workers when this run's box time reaches the given credits. It counts 98 credits per
  GPU-hour, plus `SPENT`.
  - Frames already on disk are kept, and shots that finished are encoded.
  - Run the same command again to resume.
- **Drop candidates.** Without `SKIP`, the run goes on into the 13 drop candidates in priority order, until the
  ceiling stops it.
- **Probe frames.** Probe frames are part of the run at the same setting, so they are not rendered again.

## 3. Run options

```sh
./run_gpu.sh run                          # every shot in moves3.list (or with SKIP / ONLY)
ONLY=02-00,05-09 ./run_gpu.sh run         # some shots only
./run_gpu.sh status                       # frames per shot, and which MP4s exist
SPP=128 DENOISER=OIDN LIST=probe_mini.list ./run_gpu.sh probe   # package 2's quality, to compare
```

- **Workers.** `run` starts 2 workers per GPU (`PER_GPU`). Each worker claims one frame at a time, so the two
  workers on a card share every shot.
- **Encoding.** Each shot is encoded to `out_<SPP>_<DENOISER>/mp4/<id>.mp4` as soon as its frames are complete: all
  its frames, handles included, with grade A.
- **Logs.** One line per frame goes to `out_*/logs/<list>_<time>/worker_<i>.log`, as
  `FRAME <id> <nnnn> <seconds> s ...`. After each blend opens there is one warm-up line, `WARM <blend> <seconds>`.
- **This script uploads nothing.** Copy `out_*/mp4` (and `frames/` if wanted) home in small batches while it runs.
  If you use presigned upload links, issue them just before each upload: they expire within 1-2 hours.

## Fixed since package 2

- `run_gpu.sh` runs under `set -eu` without `pipefail`. The newest-frame test is a `find -newer -quit` with no
  pipe. In package 2, `ls -t | head -1` took SIGPIPE and the script exited.
- Uploading is no longer in the runner; see the last bullet of step 3.
