"""Camera `ear` alone: the hallway, the standing parent, nothing else.   ear_chk.py OUT.png WxH SPP [key=value ...] [crop=x0,x1,y0,y1]
   keys: a camera field (loc, aim, lens, fstop) or a light's name (watts), exposure"""
import sys, time, math, resource, subprocess
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0] = [R + "/../../noir-kit", R, R + "/stages"]
import bpy, setkit as sk, cast_link
from mathutils import Vector
import gamer_room as gr, gamer_room_set as st, gamer_room_props as pr, gamer_room_ear as er
out, size, spp = sys.argv[1], tuple(int(v) for v in sys.argv[2].split("x")), int(sys.argv[3]); kv = dict(a.split("=") for a in sys.argv[4:])
sk.reset(); t = time.time()
who = cast_link.place("parent", "stand", turn_deg=gr.STAND_TURN)
gone = [o for o in who.objects if any(k in o.name for k in ("trousers", "socks", "shoes", "Teeth"))]
for o in gone: bpy.data.objects.remove(o, do_unlink=True)
who.objects = [o for o in who.objects if o not in gone] if False else [o for o in bpy.data.collections["cast parent"].objects]
st.materials()
with st.zone("hall"):
    st.hall_shell(); pr.hall_things(); bpy.data.objects["h_lamp_shade"].visible_shadow = False
    sk.haze((1.28, 6.6, 2.4), (-0.15, 0.05, 1.2), gr.HAZE["hall"][0], colour=gr.HAZE["hall"][1]).name = "h_haze"
er.build(who.objects); er.lights(); print("built %.1f s" % (time.time() - t), flush=True)
c = dict(gr.CAMERAS["ear"]); w = dict(gr.WATTS["ear"])
for k, v in kv.items():
    if k in ("loc", "aim"): c[k] = tuple(float(x) for x in v.split(","))
    elif k in ("lens", "fstop"): c[k] = float(v)
    elif k in ("at",): er.AT = tuple(float(x) for x in v.split(","))
    elif k == "turn": er.TURN = float(v)
    elif k in ("crop", "exposure", "hold"): pass
    else: w[k] = float(v)
er.apply(True); print("grip at", [round(v, 3) for v in er.grip()], flush=True)
for n, o in st.LIGHTS.items(): o.data.energy = w.get(n, 0.0); o.hide_render = w.get(n, 0.0) <= 0
for o in st.ZONES["hall"] + st.ZONES["ear"]: o.hide_render = False
for o in who.objects:
    if o.get("cast_prop"): o.hide_render = True
f = bpy.data.objects.new("fx_ear", None); bpy.context.scene.collection.objects.link(f); f.location = er.grip()
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus="fx_ear", fstop=c["fstop"]); cam.data.clip_start, cam.data.clip_end = .03, 60
bpy.context.view_layer.update(); print("camera to grip %.3f m" % (cam.location - er.grip()).length)
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = size
ph = er._S["phone"].matrix_world
for n, p in {"grip": er.grip(), "phone top": ph @ Vector((0, .069, 0)), "phone foot": ph @ Vector((0, -.069, 0)), "window lo": Vector((-1.30, -4.8, .82)), "window hi": Vector((-.42, -4.8, 2.02)), "lamp": Vector((-.665, -1.34, 1.15))}.items():
    v = w2c(sc, cam, p); print("  %s %.3f,%.3f" % (n, v.x, 1 - v.y), end=";")
print(flush=True)
sc.render.threads_mode, sc.render.threads = "FIXED", 3
if "crop" in kv:
    x0, x1, y0, y1 = (float(v) for v in kv["crop"].split(",")); sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0, x1, 1 - y1, 1 - y0
gr._render(out, spp, size, float(kv.get("exposure", c.get("exposure", gr.EXPOSURE))), 0.0, 0.05)
src = open(R + "/shoot.py").read(); g = {}; exec(src[src.index("GRADE = ("):src.index("COLD_GRADE")], g)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out, "-vf", g["GRADE"], out.replace(".png", "_graded.png")], check=True)
print("EAR done %.0f s, %.2f GB" % (time.time() - t, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6), flush=True)
