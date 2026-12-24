import os, sys, time, math
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import courtroom as c, rigged
h = c.dawn()
body = bpy.data.objects[h["body"]]
rig = rigged.rig_of(h); pb = rig.pose.bones; mw = rig.matrix_world
print("VG", [g.name for g in body.vertex_groups if any(t in g.name.lower() for t in ("thumb","hand","palm","middle"))][:30], len(body.vertex_groups))
print("palm bones", [b.name for b in pb if "palm" in b.name and b.name.endswith(".L")])
for m in body.modifiers:
    if m.type in ("SUBSURF", "MASK"): m.show_viewport = False
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = body.evaluated_get(dg); me = ev.to_mesh()
gi = {g.index: g.name for g in body.vertex_groups}
cats = {}
for v in body.data.vertices:
    best = max(((g.weight, gi[g.group]) for g in v.groups), default=(0, ""))
    n = best[1]
    if n.endswith(".L") and any(t in n for t in ("thumb", "f_index", "f_middle", "f_ring", "f_pinky", "palm", "hand")):
        cat = n.split("-")[-1].split(".")[0]
        p = body.matrix_world @ me.vertices[v.index].co
        cur = cats.get(cat)
        if cur is None or p.z < cur[0]:
            cats[cat] = (round(p.z, 3), tuple(round(t, 3) for t in p))
for k in sorted(cats): print(k, cats[k])
ev.to_mesh_clear()
