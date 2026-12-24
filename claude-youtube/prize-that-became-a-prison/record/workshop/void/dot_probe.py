import sys, math
ROOT = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
sys.path.insert(0, ROOT + "/scenes"); sys.path.insert(0, ROOT + "/scenes/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import void_stage as vs
h = vs.dawn()
body = bpy.data.objects[h["body"]]
c = vs.CAMERAS["dawn"]
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"])
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
sc = bpy.context.scene
W, H = 960, 540
mw = cam.matrix_world
for px, py in ((490, 186), (489, 185), (491, 187), (488, 188), (476, 174)):
    # camera space direction: sensor 36 mm wide
    x = (px + 0.5 - W / 2) / W * 36.0
    y = -(py + 0.5 - H / 2) / W * 36.0
    d = (mw.to_3x3() @ Vector((x, y, -c["lens"]))).normalized()
    hit, loc, nrm, idx, ob, _ = sc.ray_cast(dg, mw.translation, d)
    print("DOT", (px, py), ob.name if ob else None, tuple(round(v, 3) for v in loc) if hit else None, tuple(round(v, 2) for v in nrm) if hit else None, idx)
# where are the landmarks (evaluated): eyes, lips, nose tip region
for o in h.children_recursive:
    if "eye" in o.name:
        e = o.evaluated_get(dg); me = e.to_mesh()
        cc = sum((o.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
        print("EYE", o.name, tuple(round(v, 3) for v in cc)); e.to_mesh_clear()
be = body.evaluated_get(dg); me = be.to_mesh()
print("BODY eval verts", len(me.vertices))
