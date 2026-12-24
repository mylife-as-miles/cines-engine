"""Build the desert_road stage without rendering; project key points through each camera."""
import os, sys, time, importlib
ROOT = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path.insert(0, os.path.join(ROOT, "..", "..", "noir-kit"))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stages"))
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import setkit as sk
sk.reset()
mod = importlib.import_module("desert_road")
t0 = time.time()
mod.build(cast=False)
print("BUILD", round(time.time() - t0, 1), "s")
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()
def proj(p):
    v = world_to_camera_view(sc, sc.camera, Vector(p))
    return (round(v.x * 1280), round((1 - v.y) * 720), round(v.z, 1))
for n, c in mod.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], clip_end=c["clip_end"])
    cam["stage_camera"] = n
    mod.apply_camera(n)
    bpy.context.view_layer.update()
    print("==", n, "loc", [round(v, 2) for v in c["loc"]])
    pts = {"horizon_ahead": (0, 30000, 0), "road_100": (0, 100, 0.08), "road_30": (0, 30, 0.08)}
    for k, h in mod.V.items():
        if not h.hide_render:
            # bounding box of visible children
            xs, ys = [], []
            for o in mod.cars.REG[h.name]["parts"]:
                if o.type != "MESH" or o.hide_render:
                    continue
                for corner in o.bound_box:
                    p = proj(o.matrix_world @ Vector(corner))
                    xs.append(p[0]); ys.append(p[1])
            print(f"   {k}: x {min(xs)}..{max(xs)}  y {min(ys)}..{max(ys)}  ({max(xs)-min(xs)} x {max(ys)-min(ys)} px)")
    for k, p in pts.items():
        print("  ", k, proj(p))
    if n == "night_away":
        car = mod.V["night_car"]
        for o in mod.cars.REG[car.name]["tail"]:
            print("   tail", o.name, proj(o.matrix_world.translation))
    if n.startswith("stop"):
        print("   bar", proj(bpy.data.objects["patrol_s_barlens"].matrix_world.translation))
    if n == "day_side":
        for x in (-20.0,):
            print("   fence line at y", [proj((x, y, -0.4 + 1.0)) for y in (300, 310, 320)])
print("objects", len(bpy.data.objects))
for o in ("sage_field", "grass_field", "tpost_field", "barb_field", "pole_field"):
    ob = bpy.data.objects.get(o)
    print(o, len(ob.data.vertices) if ob else None)
