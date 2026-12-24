import math
import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import props

bpy.ops.wm.read_factory_settings(use_empty=True)
h = props.load("desk-lamp", size=0.55, axis="z")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
V, P = [], []
for o in h.children_recursive:
    if o.type != "MESH":
        continue
    me = o.evaluated_get(dg).to_mesh()
    b = len(V)
    V += [o.matrix_world @ v.co for v in me.vertices]
    P += [[b + i for i in p.vertices] for p in me.polygons]
tree = BVHTree.FromPolygons(V, P)

for d0 in ((0, 0.61, -0.79), (0, 0.66, -0.75), (0, 0.7, -0.71)):
    d = Vector(d0).normalized()
    p0 = Vector((0, 0.055, 0.43))
    # back along -d to the socket
    hb = tree.ray_cast(p0, -d)
    print("axis", [round(x, 3) for x in d], "back hit", round(hb[3], 4) if hb[0] else None)
    e1 = Vector((1, 0, 0))
    e2 = d.cross(e1).normalized()
    for k in range(-4, 18):
        t = k * 0.01
        c = p0 + d * t
        rs = []
        for j in range(16):
            a = 2 * math.pi * j / 16
            r = e1 * math.cos(a) + e2 * math.sin(a)
            hit = tree.ray_cast(c, r, 0.3)
            rs.append(hit[3] if hit[0] else None)
        got = [x for x in rs if x is not None]
        print(f"  t {t:+.2f} c ({c.y:+.3f},{c.z:.3f}) hits {len(got):2d}/16 r min {min(got) if got else 0:.3f} max {max(got) if got else 0:.3f} "
              f"mean {sum(got) / len(got) if got else 0:.3f}")
# outer extents of head for the shade outside
head = [v for v in V if v.z > 0.33]
print("head y range", min(v.y for v in head), max(v.y for v in head))
# where is the lowest point of the rim (front)
front = [v for v in V if v.y > 0.15]
print("front verts z range", min(v.z for v in front), max(v.z for v in front))
