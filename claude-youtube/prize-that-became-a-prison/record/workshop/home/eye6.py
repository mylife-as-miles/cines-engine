import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit")); sys.path.insert(0, S); sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector, Matrix
import setkit as sk
import rigged
mode = sys.argv[sys.argv.index("--") + 1]
sk.reset()
import home
if mode == "mesh":
    def seat_eyes(holder, forward=0.002, grow=1.06):
        rig = rigged.rig_of(holder)
        pb = rig.pose.bones["DEF-spine.006"]
        bpy.context.view_layer.update()
        hc = rig.matrix_world @ ((pb.head + pb.tail) / 2)
        for o in [c for c in holder.children_recursive if c.type == "MESH" and "_eye" in c.name]:
            mw = o.matrix_world.copy()
            inv = mw.inverted()
            ws = [mw @ v.co for v in o.data.vertices]
            c = sum(ws, Vector()) / len(ws)
            off = (c - hc).normalized() * forward
            for v, w in zip(o.data.vertices, ws):
                v.co = inv @ (c + off + (w - c) * grow)
            o.data.update()
        bpy.context.view_layer.update()
    home.seat_eyes = seat_eyes
home.build(cast=True)
def pos(tag):
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for n in ("Dawn_body_eye0", "Dawn_body_eye1"):
        e = bpy.data.objects[n]
        ev = e.evaluated_get(dg); me = ev.to_mesh()
        c = sum((ev.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices); ev.to_mesh_clear()
        out.append(tuple(round(x, 3) for x in c))
    print("EYEPOS", mode, tag, out, "data shared", bpy.data.objects["Dawn_body_eye0"].data == bpy.data.objects["Dawn_body_eye1"].data, flush=True)
pos("built")
for m in bpy.data.objects["Dawn_body"].modifiers:
    if m.type == "SUBSURF":
        m.levels = 2
bpy.context.view_layer.update()
pos("after body levels change")
rig = bpy.data.objects["Dawn_rig"]
rig.update_tag()
bpy.context.view_layer.update()
pos("after rig retag")
