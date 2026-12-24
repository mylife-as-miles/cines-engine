"""night_chk.py <width> <spp> <tag> <what,...>: tests of the basement cameras with her, from the scratch copies. what: plan, play, light"""
import os, subprocess, sys, time
S = os.path.dirname(os.path.abspath(__file__))
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (ST + "/stages", ST, os.path.join(ST, "..", "..", "noir-kit"), S, S + "/new"):
    sys.path.insert(0, p)
import bpy
import setkit as sk
w, spp, tag, what = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4].split(",")
os.environ["LAYERS_DIR"] = S + "/layers"
from grade import GRADE
t0 = time.time()
if not os.path.exists(S + "/lut.npy"):
    exec(compile(open(S + "/agx_lut.py").read(), "agx_lut.py", "exec"), {})
sk.reset()
import basement_room as br
br.build(cast=True)
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = "FIXED", 4
print(f"build {time.time() - t0:.1f} s", flush=True)
if "plan" in what:
    import close_plan
    close_plan.run(br.G["who"])
def shoot(n):
    c = br.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=c["focus"], fstop=c["fstop"])
    cam["stage_camera"] = n
    p = f"{S}/{tag}_{n}.png"
    sk.render(p, spp, (w, w * 9 // 16), exposure=c.get("exposure", br.EXPOSURE), noise_threshold=0.05)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-vf", GRADE, p.replace(".png", "_g.png")], check=True)
if "play" in what:
    for n in ("play_night", "play_night_s_teal", "play_night_s_violet", "play_night_s_red"):
        shoot(n)
if "light" in what:
    shoot("call_light")
if "close" in what:
    shoot("call_close")
print(f"total {time.time() - t0:.1f} s", flush=True)
