import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import home
home.build(cast=True)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
    e = bpy.data.objects[n]
    sk_ = e.data.shape_keys
    print("EYE", n, "verts", len(e.data.vertices), "shapekeys", [k.name for k in sk_.key_blocks] if sk_ else None,
          "constraints", [c.type for c in e.constraints], "mods", [m.type for m in e.modifiers], "drivers", bool(e.animation_data and e.animation_data.drivers))
    ev = e.evaluated_get(dg)
    print("   eval matrix_world translation", tuple(round(x, 3) for x in ev.matrix_world.translation), " orig", tuple(round(x, 3) for x in e.matrix_world.translation))
    me = ev.to_mesh()
    vs = [v.co.copy() for v in me.vertices]
    ev.to_mesh_clear()
    c = sum(vs, Vector()) / len(vs)
    c0 = sum((v.co for v in e.data.vertices), Vector()) / len(e.data.vertices)
    print("   eval local centroid", tuple(round(x, 4) for x in c), " data local centroid", tuple(round(x, 4) for x in c0))
