"""One year_* camera of the dev stage through its own switch: ytest.py cam out.png W spp [key=value ...]   (keys: ev=, thr=, crop=x0,y0,x1,y1 0..1 from the top left)"""
import os, sys, time
S, RT = os.environ["S"], os.environ["ROOT"]
cam, out, W, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); opt = dict(a.split("=", 1) for a in sys.argv[5:])
D = RT
sys.path[:0] = [D + "/scenes/stages", RT + "/scenes", RT + "/scenes/stages", RT + "/../noir-kit", S]
sys.argv = ["x", "--", "lake_town", cam, "x"]
import bpy
import setkit as sk
sk.reset()
import lake_town as lt
assert lt.__file__.startswith(D), lt.__file__
t = time.time(); lt.build(); print("BUILD", round(time.time() - t, 1), "s", flush=True)
sc = bpy.context.scene
sc.render.threads_mode, sc.render.threads = "FIXED", 4
if "pre" in opt: exec(open(opt["pre"]).read())
c = lt.CAMERAS[cam]
o = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=None, fstop=c["fstop"], clip_end=c["clip_end"])
o["stage_camera"] = cam
r = sc.render
if "crop" in opt:
    x0, y0, x1, y1 = (float(v) for v in opt["crop"].split(",")); r.use_border, r.use_crop_to_border = True, True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
t = time.time()
sk.render(out, spp, (W, W * 9 // 16), exposure=float(opt.get("ev", c["exposure"])), noise_threshold=float(opt.get("thr", 0.03)))
print("YTEST", cam, W, spp, round(time.time() - t, 1), "s", flush=True)
