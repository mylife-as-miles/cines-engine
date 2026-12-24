import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
from mathutils import Vector
import assemble as A, tailor as tl, groom
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load("agent_a", "seated")
b = tl.Body(body_obj, arm)
for e in ("Left_eye", "Right_eye"):
    o = bpy.data.objects["agent_a_" + e]
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    c = sum((o.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    c0 = o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
    print("EYE", e, [round(x,3) for x in c], "raw", [round(x,3) for x in c0], "parent", o.parent.name if o.parent else None, o.parent_type, o.parent_bone, [m.type for m in o.modifiers])
    ev.to_mesh_clear()
print("HEAD", [round(x,3) for x in b.j["head"]], [round(x,3) for x in b.t["head"]])
hv = b.co[b.region == "head"]; print("HEADREG", hv.min(0).round(3), hv.max(0).round(3))
eyes = []
for e in ("Left_eye", "Right_eye"):
    o = bpy.data.objects["agent_a_" + e]
    eyes.append(o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)))
fr = groom.head_frame(b, eyes)
print("FRAME", [np.round(x, 3) for x in fr])
m = groom.scalp_mask(b, fr)
rel = b.co[m] - fr[0]
print("MASK", m.sum(), "of head", (b.region == "head").sum(), "u range", (rel @ fr[1]).min().round(3), (rel @ fr[1]).max().round(3), "f range", (rel @ fr[2]).min().round(3), (rel @ fr[2]).max().round(3))
