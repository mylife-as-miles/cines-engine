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
dirs = []
for i in range(24):
    for j in range(48):
        th = math.pi * (i + 0.5) / 24
        ph = 2 * math.pi * j / 48
        dirs.append((Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))), math.sin(th)))
best = []
for yi in range(-20, 21):
    for zi in range(0, 26):
        p = Vector((0.0, yi * 0.01, 0.30 + zi * 0.01))
        esc = Vector()
        w_esc = 0.0
        w_all = 0.0
        for d, w in dirs:
            w_all += w
            if tree.ray_cast(p, d)[0] is None:
                esc += d * w
                w_esc += w
        frac = w_esc / w_all
        if 0.05 < frac < 0.45:
            best.append((frac, p, esc.normalized(), esc.length / max(w_esc, 1e-6)))
best.sort(key=lambda t: t[0])
for frac, p, d, coh in best[:25]:
    print(f"p ({p.y:+.2f},{p.z:.2f}) esc {frac:.2f} dir ({d.x:+.2f},{d.y:+.2f},{d.z:+.2f}) coherence {coh:.2f}")
# shade rim: vertices in the head with the largest distance from the head axis guess
