import sys, os
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import home
home.build(cast=False)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
sp = bpy.data.objects["street"]
src = sp.matrix_world.translation
print("street at", tuple(round(v, 2) for v in src), "aim dir", tuple(round(v, 3) for v in (sp.matrix_world.to_3x3() @ Vector((0, 0, -1)))))
ch = bpy.data.objects["chair_head"]
print("chair_head loc", tuple(ch.location), "rot", tuple(round(v, 3) for v in ch.rotation_euler))
for tgt in [(4.15, -0.05, 0.47), (4.4, 0.02, 0.75), (4.68, 0.02, 0.92), (3.8, 0.0, 0.76), (3.2, 0.2, 0.76), (2.9, -0.2, 0.76), (4.99, -0.3, 0.5), (4.99, -0.5, 0.8)]:
    t = Vector(tgt)
    d = (t - src).normalized()
    hits = []
    o = src.copy()
    for k in range(6):
        hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, o, d)
        if not hit:
            break
        hits.append((ob.name, tuple(round(v, 2) for v in loc)))
        if ob.name.startswith("d_haze") or "glass" in ob.name or "night" in ob.name or "haze" in ob.name:
            o = loc + d * 0.002
            continue
        break
    print("to", tgt, "->", hits)
# where does the central ray land
