import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import baggage_belt as bb
bb.build()
for name, r in bb._STATE["roots"].items():
    t = [o for o in r.children if o.name.startswith("tag_")]
    for o in t:
        vs = [v.co for v in o.data.vertices]
        print(name, "half", [round(v, 3) for v in r["half"]], "tag n", len(vs), "x", round(min(v.x for v in vs), 3), round(max(v.x for v in vs), 3),
              "y", round(min(v.y for v in vs), 3), round(max(v.y for v in vs), 3), "z", round(min(v.z for v in vs), 3), round(max(v.z for v in vs), 3))
# profile of dawn_case along its tag line
r = bb._STATE["roots"]["dawn_case"]
objs = [o for o in bb._meshes(r) if not o.name.startswith("tag_")]
inv = r.matrix_world.inverted()
dg = bpy.context.evaluated_depsgraph_get()
verts, polys = [], []
for o in objs:
    ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = inv @ o.matrix_world; off = len(verts)
    verts += [mw @ v.co for v in me.vertices]; polys += [[off + i for i in p.vertices] for p in me.polygons]; ev.to_mesh_clear()
bvh = BVHTree.FromPolygons(verts, polys)
for x in [0.3, 0.2, 0.1, 0.0, -0.1, -0.15, -0.18, -0.2, -0.22, -0.24, -0.26, -0.28, -0.3, -0.32, -0.34, -0.36, -0.4]:
    row = []
    for y in (-0.15, 0.0, 0.053, 0.15):
        h = bvh.ray_cast(Vector((x, y, 1.5)), Vector((0, 0, -1)), 2.0)
        row.append(None if h[0] is None else round(h[0].z, 3))
    print("x", x, row)
