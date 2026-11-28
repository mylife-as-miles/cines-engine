"""One render worker on the GPU box: renders the frames of every shot listed in the package's *.list files, claiming
one frame at a time so any number of workers share the work and none idles at the end of a shot.
Needs only Blender 5.3 (no repository, no add-ons).

    blender -b --factory-startup -P render_queue.py -- --worker 0 [--device OPTIX] [--lists 'pkg/*.list']
                                                       [--frames-dir frames] [--samples N] [--res WxH] [--only M1,M5]

A .list file has one shot per line: `<id> <blend path relative to the list's folder> <first frame> <last frame>`;
blank lines and lines starting with # are skipped. Shots are taken in the order of the files (sorted by name) and
their lines.

- Resume-safe: a frame is done when frames/<id>/<nnnn>.png exists (written to a temporary name and renamed when
  complete). A worker claims a frame by creating frames/<id>/.claim/<nnnn> (atomic mkdir); the runner clears the
  claims before it starts the workers, so a killed run resumes from the frames on disk.
- --device: as render.py (OPTIX by default): every device of that type, never the CPU; exit code 3 if none.
- One log line per frame: FRAME <id> <nnnn> <seconds> s worker <i> <device> <spp> <WxH>; a worker ends with
  QUEUE worker <i> done.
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
import render as R  # noqa: E402  (the calibration renderer: device selection, never a CPU fallback)


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--worker", type=int, default=0)
    p.add_argument("--device", default="OPTIX", type=str.upper)
    p.add_argument("--lists", default=os.path.join(HERE, "*.list"))
    p.add_argument("--frames-dir", default=os.path.join(HERE, "frames"))
    p.add_argument("--samples", type=int, default=None, help="default: the file's (128)")
    p.add_argument("--res", default=None, help="WxH, default the file's (1920x1080)")
    p.add_argument("--only", default=None, help="comma-separated shot ids")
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
    return shots


def frame_path(d, f):
    return os.path.join(d, f"{f:04d}.png")


def claim(d, f):
    try:
        os.mkdir(os.path.join(d, ".claim", f"{f:04d}"))
        return True
    except FileExistsError:
        return False


def main():
    a = parse()
    shots = read_lists(a.lists)
    if a.only:
        keep = set(a.only.split(","))
        shots = [s for s in shots if s[0] in keep]
    print(f"QUEUE worker {a.worker}: {len(shots)} shots {[s[0] for s in shots]}", flush=True)
    opened = None
    label = None
    for sid, blend, first, last in shots:
        d = os.path.join(a.frames_dir, sid)
        os.makedirs(os.path.join(d, ".claim"), exist_ok=True)
        todo = [f for f in range(first, last + 1) if not os.path.exists(frame_path(d, f))]
        if not todo:
            continue
        times = []
        for f in todo:
            if os.path.exists(frame_path(d, f)) or not claim(d, f):
                continue
            if opened != blend:
                t_open = time.time()
                bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False, use_scripts=True)
                sc = bpy.context.scene
                label = R.use_device(sc, a.device)
                if a.samples:
                    sc.cycles.samples = a.samples
                if a.res:
                    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in a.res.lower().split("x"))
                    sc.render.resolution_percentage = 100
                fmt = sc.render.image_settings
                fmt.file_format, fmt.color_mode, fmt.color_depth, fmt.compression = "PNG", "RGB", "8", 15
                opened = blend
                print(f"QUEUE worker {a.worker} opened {sid} ({os.path.basename(blend)}) in "
                      f"{time.time() - t_open:.1f} s", flush=True)
            sc = bpy.context.scene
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
                  f"{sc.render.resolution_x}x{sc.render.resolution_y}", flush=True)
        if times:
            print(f"QUEUE worker {a.worker} {sid}: {len(times)} frames, first {times[0]:.1f} s, mean "
                  f"{sum(times) / len(times):.1f} s, total {sum(times):.0f} s", flush=True)
    print(f"QUEUE worker {a.worker} done", flush=True)


if __name__ == "__main__":
    main()
