"""mix.py LAYERS LOOKS.py OUTDIR: looks from kept layers (no render), through the film's own AgX and grade."""
import os, subprocess, sys, runpy
S = "$WORK"
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.dont_write_bytecode = True
for p in (ST, ST + "/stages"):
    sys.path.insert(0, p)
import bpy
import numpy as np
import light_layers as LL
GRADE = eval("(" + open(ST + "/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
tag, looks, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
Z = np.load(f"{S}/agents/sun/L/{tag}.npz")
L = {k: Z[k].astype(np.float32) for k in Z.files}
K = np.load(f"{S}/agents/sun/L/{tag}_skies.npz") if os.path.exists(f"{S}/agents/sun/L/{tag}_skies.npz") else {}
K = {k: K[k].astype(np.float32) for k in K} if len(K) else {}
A = L.pop("alpha", None)
def look(name, gains, sky=None, sky_gain=1.0, exposure=0.0, bloom=((4, .03), (16, .02), (70, .015)), seen="a"):
    lin = np.zeros_like(L["sky"])
    for g, k in gains.items():
        lin += L[g] * np.asarray(k, np.float32)
    if sky is not None:
        a = A[..., None]
        old = K[seen] * np.asarray(gains.get("sky", 1.0), np.float32)
        lin = lin + (1 - a) * (K[sky] * np.asarray(sky_gain, np.float32) - old)
        lin = np.maximum(lin, 0)
    if bloom:
        lin = lin + LL.bloom(lin, bloom) - lin * sum(w for _, w in bloom)
    d = LL.view(lin, exposure)
    p = f"{out}/{name}.png"
    LL.write_png(p, d)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GRADE, p.replace(".png", "_g.png")], check=True)
    os.unlink(p)
    return lin
G = runpy.run_path(looks, init_globals=dict(look=look, out=out, GRADE=GRADE, os=os, subprocess=subprocess, L=L, K=K, A=A, np=np, LL=LL))
