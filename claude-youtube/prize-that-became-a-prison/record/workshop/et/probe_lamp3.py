import math, sys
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
    if o.type != "MESH": continue
    me = o.evaluated_get(dg).to_mesh(); b = len(V)
    V += [o.matrix_world @ v.co for v in me.vertices]
    P += [[b + i for i in p.vertices] for p in me.polygons]
tree = BVHTree.FromPolygons(V, P)
d = Vector((0, 0.66, -0.75)).normalized(); p0 = Vector((0, 0.055, 0.43))
for it in range(4):
    e1 = Vector((1, 0, 0)); e2 = d.cross(e1).normalized()
    cents = []
    for k in range(2, 10):
        t = k * 0.01; c = p0 + d * t; pts = []
        for j in range(32):
            a = 2 * math.pi * j / 32; r = e1 * math.cos(a) + e2 * math.sin(a)
            hit = tree.ray_cast(c, r, 0.2)
            if hit[0] is not None: pts.append(hit[0])
        if len(pts) > 28:
            cc = sum(pts, Vector()) / len(pts)
            rad = sum((p - cc).length for p in pts) / len(pts)
            cents.append((t, cc, rad))
    # fit axis through centroids
    a0 = cents[0][1]; a1 = cents[-1][1]
    d = (a1 - a0).normalized() if (a1 - a0).length > 1e-4 else d
    p0 = a0 - d * cents[0][0]
    print("iter", it, "axis", [round(x, 3) for x in d], "p0", [round(x, 3) for x in p0])
    for t, cc, rad in cents: print(f"   t {t:.2f} centre {[round(x, 3) for x in cc]} r {rad:.3f}")
hb = tree.ray_cast(p0 + d * 0.03, -d)
print("socket at", [round(x, 3) for x in hb[0]] if hb[0] else None)
