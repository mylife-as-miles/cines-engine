"""The two lamps before the window, with the orange lamp at a part of its light: the kept light layers of lantern/two mixed again, no render.
two_states.py NAME=PART ...   writes agents/look/two/<NAME>.png at 1920x1080, developed and enlarged exactly as the stage does it"""
import os, subprocess, sys
R = "/home/user/cines-engine/claude-youtube/521-days-missing"; S = "$WORK"
sys.path.insert(0, R + "/scenes/stages")
import bpy, numpy as np
import light_layers as LL
z = np.load(S + "/layers/lamp/lantern_two_1600.npz"); L = {n: z[n].astype(np.float32) for n in z.files}
MAIN = dict(l_her=(1.0, 0.30, 0.03), l_ice=(0.30, 0.66, 1.0), stars=(24, 27, 30), planet=(1.0, 2.3, 3.4), key=(0.40, 0.70, 1.0))
bpy.context.scene.view_settings.view_transform = "AgX"
for a in sys.argv[1:]:
    n, f = a.split("="); f = float(f); p = f"{S}/agents/look/two/{n}.png"
    LL.develop(L, dict(MAIN, l_her=tuple(f * c for c in MAIN["l_her"])), 0.0, p, cold_bloom=((6, 0.07), (30, 0.07), (120, 0.06)))
    big = p.replace(".png", ".big.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0", big], check=True); os.replace(big, p)
    print("wrote", p, flush=True)
