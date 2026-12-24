"""any.py STAGE CAM WIDTH SPP: a small test of any stage's camera with the film's grade, without the final renders' lock -> $S/any/<stage>_<cam>_g.png"""
import os, subprocess, sys, time, importlib
S = os.path.dirname(os.path.abspath(__file__))
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (ST + "/stages", ST, os.path.join(ST, "..", "..", "noir-kit")):
    sys.path.insert(0, p)
import bpy
import setkit as sk
stage, cam, w, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.environ.setdefault("LAYERS_DIR", S + "/L")
p = f"{S}/{stage}_{cam}.png"
sys.argv = ["shoot.py", "--", stage, cam, p]                                  # what the stages read
GRADE = eval("(" + open(ST + "/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
t0 = time.time()
sk.reset()
mod = importlib.import_module(stage)
mod.build(cast="nocast" not in sys.argv)
print(f"build {time.time() - t0:.1f} s, {len(bpy.data.objects)} objects", flush=True)
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = "FIXED", 4
c = mod.CAMERAS[cam]
f = c.get("focus")
o = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=f if f and f in bpy.data.objects else None, fstop=c.get("fstop", 4.0), **({"clip_end": c["clip_end"]} if "clip_end" in c else {}))
o["stage_camera"] = cam
sk.render(p, spp, (w, w * 9 // 16), exposure=c.get("exposure", getattr(mod, "EXPOSURE", -2.0)), noise_threshold=0.05)
import glob
for q in [p] + [x for x in glob.glob(p.replace(".png", "_*.png")) if not x.endswith("_g.png") and os.path.getmtime(x) > t0 - 1]:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", q, "-vf", GRADE, q.replace(".png", "_g.png")], check=True)
print(f"total {time.time() - t0:.1f} s", flush=True)
