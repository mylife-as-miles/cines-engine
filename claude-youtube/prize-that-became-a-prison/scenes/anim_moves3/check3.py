"""Cheap CPU checks of a built stage camera: for every shot in the blend, its first, middle and last frame (the file's
extremes, handles included) at 480x270 and a few samples, rendered from the package blend itself (so a missing texture
or a wrong relative path shows here), plus the CPU cost the GPU estimate is scaled from.

    flock /tmp/cines_render.lock <bpy python> -I scenes/anim_moves3/check3.py -- <blend> [--spp 12] [--res 480x270]
          [--only 00-02,..] [--no-measure] [--out out/anim_moves3/check]

Per shot, in one process with persistent data (as on the GPU box):
  a. the middle frame at 1 sample   (a new camera and frame: the per-frame overhead)
  b. the middle frame at --spp      (the check still; its sampling cost = b - c)
  c. the middle frame at 1 sample   (the same frame again: everything but the sampling)
  d. the first and e. the last frame at --spp
CPU seconds (all threads of this process) are recorded: they are the stable measure on a machine other agents share.
A blend from an earlier package (scenes/anim_moves) has no shot cameras: --cam-free measures its scene camera.
"""
import argparse
import json
import os
import sys
import time

import bpy

ap = argparse.ArgumentParser()
ap.add_argument("blend")
ap.add_argument("--spp", type=int, default=12)
ap.add_argument("--res", default="480x270")
ap.add_argument("--only", default=None)
ap.add_argument("--no-measure", action="store_true")
ap.add_argument("--out", default=None)
ap.add_argument("--cam-free", default=None, help="id for a blend without shot cameras (calibration)")
ap.add_argument("--frames", default=None, help="first,mid,last for --cam-free")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
a = ap.parse_args(argv)
HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.dirname(os.path.dirname(HERE))
OUT = a.out or os.path.join(PROD, "out", "anim_moves3", "check")
FR = os.path.join(OUT, "frames")
os.makedirs(FR, exist_ok=True)
os.makedirs(os.path.join(OUT, "timing"), exist_ok=True)

t_open = time.time()
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend), load_ui=False, use_scripts=True)
sc = bpy.context.scene
missing = [i.name for i in bpy.data.images if i.users and i.source == "FILE" and i.packed_file is None
           and not os.path.exists(bpy.path.abspath(i.filepath))]
print(f"CHECK opened {a.blend} in {time.time() - t_open:.1f} s; missing images: {missing or 'none'}", flush=True)
w, h = (int(v) for v in a.res.split("x"))
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.resolution_percentage = 100
sc.cycles.device = "CPU"
sc.render.threads_mode = "AUTO"
if a.cam_free:
    f0, fm, f1 = (int(v) for v in a.frames.split(","))
    shots = {a.cam_free: dict(cam=sc.camera.name, first=f0, last=f1, mid=fm)}
else:
    shots = json.loads(sc["anim3"])
if a.only:
    keep = set(a.only.split(","))
    shots = {k: v for k, v in shots.items() if k in keep}
tmp = os.path.join(OUT, f".check-{os.getpid()}.png")


def render(frame, spp, path=None):
    sc.cycles.samples = spp
    sc.cycles.adaptive_min_samples = min(sc.cycles.adaptive_min_samples, spp)
    if sc.frame_current != frame:
        sc.frame_set(frame)
    sc.render.filepath = path or tmp
    w0, c0 = time.time(), time.process_time()
    bpy.ops.render.render(write_still=True)
    return time.time() - w0, time.process_time() - c0


spp_file = sc.cycles.samples
min_file = sc.cycles.adaptive_min_samples
timing = dict(blend=os.path.abspath(a.blend), spp=a.spp, res=a.res, missing=missing, shots={})
first_open = True
for sid, s in shots.items():
    sc.camera = bpy.data.objects[s["cam"]]
    f0, f1 = s["first"], s["last"]
    fm = s.get("mid") or (f0 + f1) // 2
    t = {}
    if first_open and not a.no_measure:
        t["warmup"] = render(max(f0, fm - 1), 1)
        first_open = False
    if not a.no_measure:
        t["new_1"] = render(fm, 1)
    t["mid"] = render(fm, a.spp, os.path.join(FR, f"{sid}_{fm:04d}.png"))
    if not a.no_measure:
        t["same_1"] = render(fm, 1)
    t["first"] = render(f0, a.spp, os.path.join(FR, f"{sid}_{f0:04d}.png"))
    t["last"] = render(f1, a.spp, os.path.join(FR, f"{sid}_{f1:04d}.png"))
    rec = {k: dict(wall=round(v[0], 2), cpu=round(v[1], 2)) for k, v in t.items()}
    rec["frames"] = [f0, fm, f1]
    if not a.no_measure:
        samp = max(0.0, t["mid"][1] - t["same_1"][1])
        rec["sampling_cpu"] = round(samp, 2)
        rec["overhead_cpu"] = round(t["new_1"][1], 2)
        k = (1920 * 1080) / (w * h)
        rec["sampling_cpu_1080_per_spp"] = round(samp * k / a.spp, 3)
    timing["shots"][sid] = rec
    print(f"CHECK {sid}: frames {f0},{fm},{f1}; " + ", ".join(f"{k} {v['wall']:.1f}s/{v['cpu']:.0f}cpu"
                                                            for k, v in rec.items() if isinstance(v, dict)), flush=True)
if os.path.exists(tmp):
    os.remove(tmp)
name = os.path.splitext(os.path.basename(a.blend))[0]
stage = os.path.basename(os.path.dirname(os.path.abspath(a.blend)))
tag = a.cam_free or f"{stage}__{name}"
tpath = os.path.join(OUT, "timing", f"{tag}.json")
if a.only and os.path.exists(tpath):          # a re-check of some shots keeps the others' records
    old = json.load(open(tpath))
    old["shots"].update(timing["shots"])
    timing["shots"] = old["shots"]
with open(tpath, "w") as f:
    json.dump(timing, f, indent=1)
print(f"CHECK done {a.blend} in {time.time() - t_open:.0f} s", flush=True)
