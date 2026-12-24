import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
h = props.load("laptop", size=0.36, axis="long")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
V, P = [], []
for o in h.children_recursive:
    if o.type != "MESH": continue
    me = o.evaluated_get(dg).to_mesh(); b = len(V)
    V += [o.matrix_world @ v.co for v in me.vertices]; P += [[b + i for i in p.vertices] for p in me.polygons]
tree = BVHTree.FromPolygons(V, P)
b = 0.293; a = None
hits = []
for yy in (-0.1, -0.05, 0.0, 0.05, 0.1):
    for zz in (0.07, 0.1, 0.13, 0.16, 0.19):
        r = tree.ray_cast(Vector((-0.4, yy, zz)), Vector((1, 0, 0)))
        if r[0] is not None and r[0].x > 0.05: hits.append(r[0])
mz = sum(p.z for p in hits) / len(hits); mx = sum(p.x for p in hits) / len(hits)
b = sum((p.z - mz) * (p.x - mx) for p in hits) / sum((p.z - mz) ** 2 for p in hits); a = mx - b * mz
up = Vector((b, 0, 1)).normalized(); nrm = Vector((-1, 0, b)).normalized()
base = Vector((a + b * 0.03, 0, 0.03))
print("deviation map (mm proud of plane; rows = height along lid, cols = y)")
for j in range(22, -1, -1):
    sdist = 0.0 + j * 0.01
    row = []
    for i in range(-16, 17):
        q = base + up * sdist + Vector((0, i * 0.01, 0))
        r = tree.ray_cast(q + nrm * 0.05, -nrm, 0.1)
        row.append(" .." if r[0] is None else f"{(0.05 - r[3]) * 1000:+3.0f}")
    print(f"s {sdist:.2f} " + "".join(row))
