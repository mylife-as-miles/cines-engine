"""towermix.py SCALE OUTDIR 'JSON {ev, signal, trace, bulb, halo}' : the night tower's kept light layers mixed anew (both states), no render"""
import os, sys, json, subprocess, glob
S = "$WORK"; R = "/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R + "/scenes/stages", R + "/scenes", R + "/noir-kit", R + "/../noir-kit"): sys.path.insert(0, p)
import numpy as np, bpy, tower as T
scale, out, f = int(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3]); z = np.load(sorted(glob.glob(S + "/layers/tower/tower_1600_*.npz"))[-1]); L = {k: z[k].astype(np.float32)[::scale, ::scale] for k in z.files if z[k].ndim == 3}
T.SIGNAL = {k: f.get(k, 1.0) for k in ("signal", "trace", "bulb")}; T.HALO = tuple((r / scale, w * f.get("halo", 1.0)) for r, w in T.HALO)
T.MIX = {k: tuple(np.asarray(v, float) * np.ones(3) * f.get("mix", {}).get(k, 1.0)) for k, v in T.MIX.items()}
GR = eval("(" + open(R + "/scenes/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
for on in (0, 1):
    p = f"{out}/color_night{'_on' if on else ''}.png"; T.develop(L, bool(on), p, f.get("ev", 0.0) + T.EXPOSURE)
    if scale == 1:
        big = p.replace(".png", ".big.png"); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0", "-pix_fmt", "rgb24", big], check=True); os.replace(big, p)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GR, p.replace(".png", "_graded.png")], check=True)
