"""chk.py CAM WIDTH SPP [states]: a small test of one camera of ship.py, without the final renders' lock."""
import os, subprocess, sys, time
S = os.path.dirname(os.path.abspath(__file__))
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (ST + "/stages", ST, os.path.join(ST, "..", "..", "noir-kit"), S):
    sys.path.insert(0, p)
import bpy
import setkit as sk
cam, w, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.environ["LANTERN_CAM"] = cam
os.environ.setdefault("LAYERS_DIR", S + "/L")
GRADE = open(ST + '/shoot.py').read().split('GRADE = (', 1)[1].split('COLD_GRADE', 1)[0].strip()
GRADE = eval('(' + GRADE)
t0 = time.time()
sk.reset()
import lantern as ship
ship.build()
print(f"build {time.time() - t0:.1f} s, {len(bpy.data.objects)} objects", flush=True)
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = "FIXED", 4
c = ship.CAMERAS[cam]
o = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c["focus"], fstop=c["fstop"])
o["stage_camera"] = cam
p = f"{S}/c_{cam}.png"
sk.render(p, spp / 4, (w, w * 9 // 16), exposure=c.get("exposure", ship.EXPOSURE))
for s in [""] + [f"_{k}" for k in ship.MIX[cam][1]]:
    q = p.replace(".png", s + ".png")
    if os.path.exists(q):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", q, "-vf", GRADE, q.replace(".png", "_g.png")], check=True)
print(f"total {time.time() - t0:.1f} s", flush=True)
