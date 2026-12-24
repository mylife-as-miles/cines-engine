"""remix.py CAMERA SCALE OUTDIR 'JSON gains by group (number: times the table)' [state 'JSON'] ...   the crew's kept light layers mixed anew, no render"""
import os, sys, json
S = "$WORK"; R = "/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R + "/scenes/stages", R + "/scenes", R + "/noir-kit"): sys.path.insert(0, p)
import numpy as np, subprocess
import bpy, light_layers as LL, lantern as LN
cam, scale, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
z = np.load(f"{S}/layers/lamp/lantern_{cam}_1600.npz"); L = {k: z[k].astype(np.float32)[::scale, ::scale] for k in z.files if z[k].ndim == 3}
print("groups", list(L), next(iter(L.values())).shape, flush=True)
main, states = LN.MIX[cam]
def mixed(base, f): return {k: tuple(np.asarray(v, float) * f.get(k, f.get("*", 1.0))) for k, v in base.items()}
job = sys.argv[4:]; sets = {"": json.loads(job[0])}
for a, b in zip(job[1::2], job[2::2]): sets["_" + a] = json.loads(b)
ex = LN.CAMERAS[cam].get("exposure", getattr(LN, "EXPOSURE", 0.0)); GR = eval("(" + open(R + "/scenes/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
for s, f in sets.items():
    b = main if not s else states.get(s[1:], main); p = f"{out}/color_{cam}{s}.png"
    LL.develop(L, mixed(b, f), ex, p, cold_bloom=((6, 0.07), (30, 0.07), (120, 0.06)))
    if scale == 1:
        big = p.replace(".png", ".big.png"); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0", big], check=True); os.replace(big, p)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GR, p.replace(".png", "_graded.png")], check=True)
