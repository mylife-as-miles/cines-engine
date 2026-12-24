import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
import props
sk.reset()
h = props.load("cell-door", size=2.1, axis="z", loc=(0, 0, 0))
bpy.context.view_layer.update()
o = [c for c in h.children_recursive if c.type == "MESH"][0]
mw = o.matrix_world
V = [mw @ v.co for v in o.data.vertices]
for lo, hi in ((0.45, 0.6), (0.33, 0.45)):
    P = [p for p in V if lo < p.x <= hi]
    if P:
        print(f"x in ({lo},{hi}]: n {len(P)} y {min(p.y for p in P):.3f}..{max(p.y for p in P):.3f} z {min(p.z for p in P):.3f}..{max(p.z for p in P):.3f}")
# clusters of protrusions by z
P = [p for p in V if p.x > 0.33]
zs = sorted(set(round(p.z, 1) for p in P))
print("protrusion z bands", zs)
for z in zs:
    Q = [p for p in P if abs(p.z - z) < 0.05]
    print(f"  z~{z}: y {min(p.y for p in Q):.3f}..{max(p.y for p in Q):.3f} x max {max(p.x for p in Q):.3f}")
tree = BVHTree.FromPolygons(V, [list(p.vertices) for p in o.data.polygons])
# fine grid on the front: depth map
print("front depth map (x of first hit from +X), rows z, cols y")
ys = [round(-0.56 + 0.04 * j, 2) for j in range(29)]
print("      " + " ".join(f"{y:+.2f}"[1:4] if False else f"{int(round(y*100)):+4d}" for y in ys))
for i in range(43):
    z = 2.12 - 0.05 * i
    row = []
    for y in ys:
        r = tree.ray_cast(Vector((1.0, y, z)), Vector((-1, 0, 0)))
        row.append(f"{int(round(r[0].x*100)):+4d}" if r[0] else "   .")
    print(f"{z:5.2f} " + " ".join(row))
# window: hits with x < 0.15
W = []
for i in range(120):
    z = 1.0 + i * 0.008
    for j in range(80):
        y = -0.4 + j * 0.01
        r = tree.ray_cast(Vector((1.0, y, z)), Vector((-1, 0, 0)))
        if r[0] is not None and r[0].x < 0.15:
            W.append((y, z, r[0].x))
print("window hole y", min(w[0] for w in W), max(w[0] for w in W), "z", min(w[1] for w in W), max(w[1] for w in W), "x", min(w[2] for w in W), max(w[2] for w in W))
# bars: rays at window band z, list y where x>0.2
for z in (1.35, 1.5, 1.65):
    bars = []
    for j in range(80):
        y = -0.4 + j * 0.01
        r = tree.ray_cast(Vector((1.0, y, z)), Vector((-1, 0, 0)))
        bars.append("#" if (r[0] is not None and r[0].x > 0.2) else ".")
    print("z", z, "".join(bars))
for y in (-0.06, 0.0, 0.06):
    col = []
    for i in range(120):
        z = 1.0 + i * 0.008
        r = tree.ray_cast(Vector((1.0, y, z)), Vector((-1, 0, 0)))
        col.append("#" if (r[0] is not None and r[0].x > 0.2) else ".")
    print("y", y, "".join(col))
