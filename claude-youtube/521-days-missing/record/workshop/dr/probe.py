import sys, os, time, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t0 = time.time()
sk.reset()
import desert_road as dr
dr.build(cast=False)
print("BUILD", time.time() - t0)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 960, 540
dg = bpy.context.evaluated_depsgraph_get()
def bbox_px(holder):
    xs, ys = [], []
    for o in dr.cars.REG[holder.name]["parts"]:
        if o.type not in ("MESH", "CURVE") or o.hide_render:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            p = world_to_camera_view(sc, sc.camera, oe.matrix_world @ Vector(c))
            if p.z > 0:
                xs.append(p.x * 960); ys.append((1 - p.y) * 540)
    if not xs: return None
    return [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]
def px(pt):
    p = world_to_camera_view(sc, sc.camera, Vector(pt))
    return (round(p.x * 960), round((1 - p.y) * 540), round(p.z, 1))
for n, c in dr.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=None, fstop=4, clip_end=c["clip_end"])
    cam["stage_camera"] = n
    t = dr.apply_camera(n)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    print("==", n, t)
    for k, h in dr.V.items():
        if not h.hide_render:
            print("  ", k, "bbox px", bbox_px(h), "loc", tuple(round(v, 2) for v in h.location))
    print("   horizon far ahead", px((c["loc"][0] + 20000 * (c["aim"][0]-c["loc"][0]) / max(1e-6, math.hypot(c["aim"][0]-c["loc"][0], c["aim"][1]-c["loc"][1])),
                                   c["loc"][1] + 20000 * (c["aim"][1]-c["loc"][1]) / max(1e-6, math.hypot(c["aim"][0]-c["loc"][0], c["aim"][1]-c["loc"][1])), c["loc"][2])))
    if n == "stop":
        print("   road VP", px((0, 30000, 0)), "near edge line", px((-3.66, 505, 0)), px((3.66, 505, 0)), "patrol bar", px((4.42, 519.8, 1.65)))
    if n == "stop_bar":
        b = bpy.data.objects["patrol_s_barlens"]
        print("   bar lens", px(b.matrix_world.translation), "ant", px(bpy.data.objects["patrol_s_ant1"].matrix_world.translation))
    if n == "night_away":
        for o in dr.cars.REG["night_car"]["tail"]:
            print("   tail", o.name, px(o.matrix_world.translation))
for k, h in dr.V.items():
    b = bpy.data.objects[k + "_body"]
    be = b.evaluated_get(dg)
    print(k, "body faces", len(be.data.polygons), "dims", tuple(round(v, 2) for v in b.dimensions))
    g = bpy.data.objects[k + "_greenhouse"]
    print("   greenhouse dims", tuple(round(v, 2) for v in g.dimensions), "loc", tuple(g.location))
for o in bpy.data.objects:
    if o.name.startswith("v00") and "sage" in o.name:
        print(o.name, len(o.data.polygons), tuple(round(v, 2) for v in o.dimensions))
print("TOTAL", time.time() - t0)
