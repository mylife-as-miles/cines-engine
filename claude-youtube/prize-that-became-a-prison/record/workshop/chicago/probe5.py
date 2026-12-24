import sys, math
R = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, R); sys.path.insert(0, R + "/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
sk.reset()
import chicago_night as mod
mod.build(cast=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
dg = bpy.context.evaluated_depsgraph_get()
head = mod.eye_centre(mod._STATE["dawn"])
print("PROBE eye", [round(v, 3) for v in head])
for n in ("wide", "window"):
    c = mod.CAMERAS[n]
    cam = Vector(c["loc"])
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]:
        bpy.data.objects.remove(o)
    co = sk.camera(c["loc"], c["aim"], lens=c["lens"])
    bpy.context.view_layer.update()
    side = (head - cam).cross(Vector((0, 0, 1))).normalized()
    out = []
    for lab, off in (("centre", Vector()), ("top", Vector((0, 0, 0.1))), ("left", side * 0.14), ("right", -side * 0.14), ("shoulderL", side * 0.22 - Vector((0, 0, 0.2)))):
        p = head + off
        d = (p - cam).normalized()
        o = p + d * 1.0
        hits = []
        for _ in range(4):
            hit, loc, nor, idx, ob, _m = sc.ray_cast(dg, o, d)
            if not hit:
                hits.append("miss"); break
            if ob.name.startswith("glass") or ob.name.startswith("win_"):
                hits.append(ob.name); o = loc + d * 1e-3; continue
            hits.append(f"{ob.name}@{(loc - cam).length:.0f}m z{loc.z:.0f}")
            break
        v = world_to_camera_view(sc, co, p)
        out.append(f"{lab}({v.x:.2f},{v.y:.2f}): {' > '.join(hits)} hdg {math.degrees(math.atan2(d.x, d.y)):.1f}")
    print("PROBE", n, "\n   " + "\n   ".join(out))
