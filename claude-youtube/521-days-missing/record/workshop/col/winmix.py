"""winmix.py LAYERS.npz SCALE OUT.png sky phone trace [sky phone trace ...]: the cellar window's kept layers with other gains, side by side"""
import os, sys, subprocess
R = "/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R + "/scenes/stages", R + "/scenes", R + "/noir-kit", R + "/../noir-kit"): sys.path.insert(0, p)
import numpy as np, bpy, light_layers as LL, house_exterior as he
z = np.load(sys.argv[1]); s = int(sys.argv[2]); L = {k: z[k].astype(np.float32)[::s, ::s] for k in z.files if z[k].ndim == 3}
GR = eval("(" + open(R + "/scenes/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip()); a = [float(x) for x in sys.argv[4:]]
sky = (0.62, 0.80, 1.12)                                            # night, not noon: what is left of the wall's light is cool
for i in range(0, len(a), 3):
    p = sys.argv[3].replace(".png", f"_{i // 3}.png")
    LL.develop(L, {"sky": tuple(a[i] * c for c in sky)}, he.EXPOSURE, p, signal={"phone": a[i + 1], "trace": a[i + 2]} if a[i + 1] else None, glow=((6, 0.16), (24, 0.10), (80, 0.05)), cold_bloom=((14, 0.03), (60, 0.02)))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GR, p.replace(".png", "_g.png")], check=True)
