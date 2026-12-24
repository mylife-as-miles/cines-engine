import sys, math, random
R = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, R); sys.path.insert(0, R + "/stages")
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
import void_stage as vs
vs.build(cast=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
# remove the haze boxes and the pane for ray casting (they do not block light)
for o in list(bpy.data.objects):
    if o.name.startswith("haze") or o.name == "cell_slot_pane":
        bpy.data.objects.remove(o)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
li = bpy.data.objects["cell_window_light"]
mw = li.matrix_world
half = li.data.spot_size / 2
hits = {}
pts = []
random.seed(1)
for i in range(4000):
    # sample a direction in the (scaled) cone: local -Z, x spread, y spread scaled by 0.42
    a = random.uniform(-half, half); b = random.uniform(-half, half)
    if (a / half) ** 2 + (b / half) ** 2 > 1: continue
    d_local = Vector((math.tan(a), math.tan(b) * li.scale[1], -1.0))
    d = (mw.to_3x3().normalized() @ d_local).normalized()
    ok, loc, nrm, idx, ob, _ = sc.ray_cast(dg, mw.translation, d)
    if ok:
        hits[ob.name] = hits.get(ob.name, 0) + 1
        if ob.name in ("cell_slab", "bunk-bed", "stage_floor") or ob.name.startswith("tripo") or loc.z < 0.5:
            pts.append(loc)
print("WIN hits", sorted(hits.items(), key=lambda kv: -kv[1])[:12])
if pts:
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    print("WIN low hits box", tuple(round(v - c, 2) for v, c in zip(lo, (40, 0, 0))), tuple(round(v - c, 2) for v, c in zip(hi, (40, 0, 0))), len(pts))
    for n in ("cell_close", "cell_far"):
        c = vs.CAMERAS[n]
        for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
            bpy.data.objects.remove(o)
        cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35))
        bpy.context.view_layer.update()
        vv = [world_to_camera_view(sc, cam, p) for p in pts]
        print("WIN in", n, "x", round(min(v.x for v in vv), 2), round(max(v.x for v in vv), 2), "y", round(min(v.y for v in vv), 2), round(max(v.y for v in vv), 2))
# the cell spot's pool edge on the stage floor in front of the slab
sp = bpy.data.objects["spot_cell"]
print("WIN spot", tuple(round(v, 2) for v in sp.location), round(math.degrees(sp.data.spot_size), 1))
