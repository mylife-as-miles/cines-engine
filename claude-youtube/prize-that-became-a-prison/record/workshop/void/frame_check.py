import sys, os, math
R = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, R); sys.path.insert(0, R + "/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
import void_stage as vs
cast = "--nocast" not in sys.argv
vs.build(cast=cast)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
def bbox(objs):
    pts = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != "MESH": continue
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts
def proj(cam, pts):
    vs_ = [world_to_camera_view(sc, cam, p) for p in pts]
    xs = [v.x for v in vs_]; ys = [v.y for v in vs_]
    return f"x {min(xs):.2f}..{max(xs):.2f}  y {min(ys):.2f}..{max(ys):.2f}"
named = {}
if cast:
    named["dawn"] = bbox([vs._STATE["cast"][0]] + list(vs._STATE["cast"][0].children_recursive))
named["bunk"] = bbox(bpy.data.objects["bunk-bed"].children_recursive)
named["case"] = bbox(bpy.data.objects["dawn-suitcase"].children_recursive)
named["duffel"] = bbox(bpy.data.objects["extra-bag-closed"].children_recursive)
named["slot"] = bbox([bpy.data.objects["cell_slot_pane"]])
named["combo"] = bbox([o for o in bpy.data.objects if o.name.startswith("combo_") and o.type == "MESH"])
named["cellbox"] = bbox([o for o in bpy.data.objects if o.name.startswith("cell_wall") or o.name == "cell_slab"])
for n, c in vs.CAMERAS.items():
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
    bpy.context.view_layer.update()
    print("CHECK", n)
    for k, pts in named.items():
        if not pts: continue
        ctr = sum(pts, Vector()) / len(pts)
        if (ctr - Vector(c["aim"])).length > 15: continue
        print("CHECK    ", k, proj(cam, pts))
    for ln, lo in vs.st.LIGHTS.items():
        v = world_to_camera_view(sc, cam, lo.location)
        if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0:
            print("CHECK     light IN FRAME", ln, tuple(round(a, 2) for a in v))
print("CHECK lights", {k: tuple(round(a, 2) for a in o.location) for k, o in vs.st.LIGHTS.items()})
h = bpy.data.objects["bunk-bed"]
print("CHECK bunk dims", [round(d, 3) for d in h.dimensions], tuple(round(a, 3) for a in h.location))
c = vs.CAMERAS["cell_close"]
for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
    bpy.data.objects.remove(o)
cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
bpy.context.view_layer.update()
cx, cy = vs.C
for nm, p in (("patch", (cx + 0.05, cy + 0.15, 0.12)), ("patch_l", (cx - 0.3, cy + 0.15, 0.12)), ("patch_r", (cx + 0.4, cy + 0.15, 0.12)),
              ("wall_top_back", (cx, cy + 1.8, 2.87)), ("floor_front", (cx, cy - 1.2, 0.12))):
    v = world_to_camera_view(sc, cam, Vector(p))
    print("CHECK point", nm, round(v.x, 2), round(v.y, 2))
