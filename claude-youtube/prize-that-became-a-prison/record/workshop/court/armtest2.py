import os, sys, time, math
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import courtroom as c, rigged
c.hands_on_ledge = lambda h: None
h = c.dawn()
body = bpy.data.objects[h["body"]]
print("body mods", [(m.name, m.type, m.show_viewport, m.show_render) for m in body.modifiers], "verts", len(body.data.vertices))
print("children", [(o.name, o.type) for o in h.children_recursive if o.type == "MESH"])
rig = rigged.rig_of(h); pb = rig.pose.bones; mw = rig.matrix_world
for wz in (1.12, 1.15, 1.18, 1.21):
    c.solve_arm(h, "L", 1, Vector((-0.185, 1.035, wz)), 80.0)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    w0, w1 = mw @ pb["hand_fk.L"].head, mw @ pb["hand_fk.L"].tail
    sel = []
    for v in me.vertices:
        p = body.matrix_world @ v.co
        if abs(p.x - (w0.x + w1.x) / 2) < 0.075 and w0.y - 0.03 < p.y < w1.y + 0.12 and 0.95 < p.z < w0.z + 0.04:
            sel.append((p.z, v.index, tuple(round(t, 3) for t in p)))
    sel.sort()
    print("wz", wz, "w0", tuple(round(t,3) for t in w0), "w1", tuple(round(t,3) for t in w1), "n", len(sel), "lowest", sel[:3])
    # which original groups for lowest index (if same topology)
    if len(me.vertices) == len(body.data.vertices) and sel:
        vi = sel[0][1]
        gs = sorted(((g.weight, body.vertex_groups[g.group].name) for g in body.data.vertices[vi].groups), reverse=True)[:3]
        print("   groups", gs)
    ev.to_mesh_clear()
