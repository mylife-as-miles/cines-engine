"""One render worker on the GPU box: renders the frames of every shot in the given .list files, claiming one frame
at a time so any number of workers share the work and none idles at the end of a shot. Needs only Blender 5.3.

    blender -b --factory-startup -P render_queue3.py -- --worker 0 --lists moves3.list --out out_32_OPTIX
                     [--device OPTIX] [--spp 32] [--denoiser OPTIX|OIDN] [--only 00-02,..] [--skip ..] [--res WxH]

A .list file has one shot per line: `<id> <blend path relative to the list's folder> <first frame> <last frame>`;
blank lines and anything after # are skipped. Shots are taken in the order of the files and their lines.

- One blend holds every shot of one stage camera, each on its own camera `cam_<id>`; the worker selects it. (A blend
  with no such camera renders its scene camera.)
- --spp: the one sample-count setting (32 with the OptiX denoiser: option B; 128 with OIDN: package 2's quality). The
  blend's adaptive threshold and its minimum-sample ratio (scene["min_k"]) are kept.
- Resume-safe: a frame is done when <out>/frames/<id>/<nnnn>.png exists (written to a temporary name, then renamed).
  A worker claims a frame with an atomic mkdir of <out>/frames/<id>/.claim/<nnnn>; the runner clears stale claims
  before it starts the workers.
- After opening a blend, one warm-up frame at 1 sample (logged as WARM) builds the scene, so FRAME times are the
  steady per-frame cost the forecast needs.
- --device: every device of that type, never the CPU (exit 3 if none).
- One log line per frame: FRAME <id> <nnnn> <seconds> s worker <i> <device> <spp> <WxH> <denoiser>.
"""
import argparse
import glob
import os
import sys
import time

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import render as R  # noqa: E402  (device selection, never a CPU fallback)


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--worker", type=int, default=0)
    p.add_argument("--device", default="OPTIX", type=str.upper)
    p.add_argument("--lists", default=os.path.join(HERE, "moves3.list"), help="file or glob")
    p.add_argument("--out", default=os.path.join(HERE, "out_32_OPTIX"))
    p.add_argument("--spp", type=int, default=32)
    p.add_argument("--denoiser", default="OPTIX", type=str.upper, choices=("OIDN", "OPTIX"))
    p.add_argument("--res", default=None, help="WxH, default the file's (1920x1080)")
    p.add_argument("--only", default=None, help="comma-separated shot ids")
    p.add_argument("--skip", default=None, help="comma-separated shot ids to leave out")
    p.add_argument("--no-warm", action="store_true")
    return p.parse_args(argv)


def read_lists(pattern):
    shots = []
    for path in sorted(glob.glob(pattern)):
        base = os.path.dirname(os.path.abspath(path))
        for n, line in enumerate(open(path), 1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) != 4:
                R.fail(f"{path}:{n}: expected '<id> <blend> <first> <last>', got {line!r}", code=2)
            sid, blend, first, last = parts[0], os.path.join(base, parts[1]), int(parts[2]), int(parts[3])
            if not os.path.exists(blend):
                R.fail(f"{path}:{n}: no such blend {blend}", code=2)
            shots.append((sid, blend, first, last))
    ids = [s[0] for s in shots]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        R.fail(f"shot ids listed twice: {sorted(dup)}", code=2)
    if not shots:
        R.fail(f"no shots in {pattern}", code=2)
    return shots


def frame_path(d, f):
    return os.path.join(d, f"{f:04d}.png")


def claim(d, f):
    try:
        os.mkdir(os.path.join(d, ".claim", f"{f:04d}"))
        return True
    except FileExistsError:
        return False


def settings(sc, a):
    sc.cycles.samples = a.spp
    sc.cycles.adaptive_min_samples = int(round(a.spp * float(sc.get("min_k", 0.0))))
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPTIX" if a.denoiser == "OPTIX" else "OPENIMAGEDENOISE"
    if a.res:
        sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in a.res.lower().split("x"))
        sc.render.resolution_percentage = 100
    fmt = sc.render.image_settings
    fmt.file_format, fmt.color_mode, fmt.color_depth, fmt.compression = "PNG", "RGB", "8", 15


def main():
    a = parse()
    shots = read_lists(a.lists)
    if a.only:
        keep = set(a.only.split(","))
        shots = [s for s in shots if s[0] in keep]
    if a.skip:
        drop = set(a.skip.split(","))
        shots = [s for s in shots if s[0] not in drop]
    frames_dir = os.path.join(a.out, "frames")
    print(f"QUEUE worker {a.worker}: {len(shots)} shots, {a.spp} spp, denoiser {a.denoiser}, out {a.out}", flush=True)
    opened = None
    label = None
    tmp_warm = os.path.join(a.out, f".warm.w{a.worker}.png")
    for sid, blend, first, last in shots:
        d = os.path.join(frames_dir, sid)
        os.makedirs(os.path.join(d, ".claim"), exist_ok=True)
        todo = [f for f in range(first, last + 1) if not os.path.exists(frame_path(d, f))]
        if not todo:
            continue
        times = []
        for f in todo:
            if os.path.exists(frame_path(d, f)) or not claim(d, f):
                continue
            sc = bpy.context.scene
            if opened != blend:
                t_open = time.time()
                bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False, use_scripts=True)
                sc = bpy.context.scene
                label = R.use_device(sc, a.device)
                settings(sc, a)
                missing = [i.name for i in bpy.data.images if i.users and i.source == "FILE"
                           and i.packed_file is None and not os.path.exists(bpy.path.abspath(i.filepath))]
                if missing:
                    R.fail(f"{blend}: missing textures {missing[:5]} (is tex/ beside blend/?)", code=4)
                opened = blend
                print(f"QUEUE worker {a.worker} opened {os.path.relpath(blend, HERE)} in {time.time() - t_open:.1f} s",
                      flush=True)
                if not a.no_warm:
                    cam = bpy.data.objects.get(f"cam_{sid}")
                    if cam is not None:
                        sc.camera = cam
                    t_w = time.time()
                    sc.cycles.samples = 1
                    sc.frame_set(f)
                    sc.render.filepath = tmp_warm
                    bpy.ops.render.render(write_still=True)
                    settings(sc, a)
                    print(f"WARM {os.path.relpath(blend, HERE)} {time.time() - t_w:.2f} s worker {a.worker}", flush=True)
            cam = bpy.data.objects.get(f"cam_{sid}")
            if cam is not None and sc.camera != cam:
                sc.camera = cam
            t0 = time.time()
            sc.frame_set(f)
            tmp = os.path.join(d, f".{f:04d}.w{a.worker}.part.png")
            sc.render.filepath = tmp
            bpy.ops.render.render(write_still=True)
            os.replace(tmp, frame_path(d, f))
            try:
                os.rmdir(os.path.join(d, ".claim", f"{f:04d}"))
            except OSError:
                pass
            dt = time.time() - t0
            times.append(dt)
            print(f"FRAME {sid} {f:04d} {dt:7.2f} s worker {a.worker} {label} {sc.cycles.samples}spp "
                  f"{sc.render.resolution_x}x{sc.render.resolution_y} {a.denoiser}", flush=True)
        if times:
            print(f"QUEUE worker {a.worker} {sid}: {len(times)} frames, mean {sum(times) / len(times):.2f} s, total "
                  f"{sum(times):.0f} s", flush=True)
    if os.path.exists(tmp_warm):
        os.remove(tmp_warm)
    print(f"QUEUE worker {a.worker} done", flush=True)


if __name__ == "__main__":
    main()
