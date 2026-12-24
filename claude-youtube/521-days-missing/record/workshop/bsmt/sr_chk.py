"""sr_chk.py <width> <spp> <tag> [nocast]: one test of the hospital room from the scratch copies."""
import os, subprocess, sys, time
S = os.path.dirname(os.path.abspath(__file__))
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (ST + "/stages", ST, os.path.join(ST, "..", "..", "noir-kit"), S, S + "/new"):
    sys.path.insert(0, p)
import bpy
import numpy as np
import setkit as sk
w, spp, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
os.environ["LAYERS_DIR"] = S + "/layers"
t0 = time.time()
if not os.path.exists(S + "/lut.npy"):
    exec(compile(open(S + "/agx_lut.py").read(), "agx_lut.py", "exec"), {})
sk.reset()
import safe_room as sr
sr.build(cast="nocast" not in sys.argv)
print(f"build {time.time() - t0:.1f} s, {len(bpy.data.objects)} objects", flush=True)
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = "FIXED", 4
c = sr.CAMERAS["night"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c["focus"], fstop=c["fstop"])
cam["stage_camera"] = "night"
print("lamp, shadow middle, chair, glass, window, blanket:", sr.where(sr.st.LAMP, (-0.17, sr.st.FRONT, 1.0), (*sr.st.CHAIR[:2], 0.7), sr.st.OBJ["glass_at"], (-2.87, 1.35, 1.6), (0.6, 0.17, 0.66)), flush=True)
if "shadow" in sr.G:                                                        # the projected outline on the curtain, as a flat mask
    X, Z = sr.G["shadow"]
    H, _, _ = np.histogram2d(Z, X, bins=(200, 200), range=((0.3, 1.9), (-1.1, 0.8)))
    m = (H[::-1] == 0).astype(np.uint8) * 255
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "200x200", "-i", "-", f"{S}/sr_{tag}_mask.png"], input=m.tobytes(), check=True)
p = f"{S}/sr_{tag}.png"
if spp:
    sk.render(p, spp, (w, w * 9 // 16), exposure=c["exposure"], noise_threshold=0.05)
    from grade import GRADE
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GRADE, p.replace(".png", "_g.png")], check=True)
print(f"total {time.time() - t0:.1f} s", flush=True)
