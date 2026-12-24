import sys, os
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
import cast as castkit
sk.reset()
h = castkit.person("Dawn", gender=0.0, height_cm=168, age=0.45, hair="bun")
bpy.context.view_layer.update()
for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
    o = bpy.data.objects[n]
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(vs, Vector()) / len(vs)
    r = max((v - c).length for v in vs)
    print("EYE", n, "centre", tuple(round(x, 4) for x in c), "radius", round(r, 4), "parent", o.parent.name if o.parent else None, o.parent_bone)
# the socket openings: body vertices near each eye centre
body = bpy.data.objects[h["body"]]
dg = bpy.context.evaluated_depsgraph_get()
me = body.evaluated_get(dg).to_mesh()
for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
    o = bpy.data.objects[n]
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    c = sum(vs, Vector()) / len(vs)
    near = [body.matrix_world @ v.co for v in me.vertices if (body.matrix_world @ v.co - c).length < 0.025]
    front = min(p.y for p in near) if near else None
    print("SOCKET near", n, len(near), "front-most y", front, "eye front y", round(min(v.y for v in vs), 4))
