import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk, props
sk.reset()
h = props.load("dawn-suitcase", size=0.66, axis="z", loc=(0, 0, 0), turn_deg=0, sat=0.6)
bpy.context.view_layer.update()
o = [o for o in h.children_recursive if o.type == "MESH"][0]
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); mw = o.matrix_world
seen = set(); comps = []
for v in bm.verts:
    if v.index in seen: continue
    stack = [v]; seen.add(v.index); comp = []
    while stack:
        u = stack.pop(); comp.append(u.index)
        for e in u.link_edges:
            w = e.other_vert(u)
            if w.index not in seen: seen.add(w.index); stack.append(w)
    comps.append(comp)
print("small components touching z>0.42:")
for c in comps:
    ps = [mw @ bm.verts[i].co for i in c]
    lo = Vector((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps))); hi = Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps)))
    inbox = any(0.05 < p.x < 0.125 and -0.14 < p.y < -0.04 and 0.40 < p.z < 0.53 for p in ps)
    if inbox:
        d = hi - lo
        print(f"  n={len(c):5d} x {lo.x:+.3f}..{hi.x:+.3f} y {lo.y:+.3f}..{hi.y:+.3f} z {lo.z:.3f}..{hi.z:.3f}  size {d.x:.3f} {d.y:.3f} {d.z:.3f}")
