import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, bmesh
from mathutils import Vector
import setkit as sk, props
sk.reset()
h = props.load("dawn-suitcase", size=0.66, axis="z", loc=(0, 0, 0), turn_deg=0, sat=0.6)
bpy.context.view_layer.update()
for o in h.children_recursive:
    if o.type != "MESH": continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    mw = o.matrix_world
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
    print(o.name, len(bm.verts), "components", len(comps))
    comps.sort(key=len)
    for c in comps[-40:]:
        ps = [mw @ bm.verts[i].co for i in c]
        lo = Vector((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps))); hi = Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps)))
        print(f"  n={len(c):6d} x {lo.x:+.3f}..{hi.x:+.3f} y {lo.y:+.3f}..{hi.y:+.3f} z {lo.z:.3f}..{hi.z:.3f}")
    # bumps on the lid: vertices above z 0.5 with x > 0.03 (front half of the lid) clustered coarsely
    pts = [mw @ v.co for v in bm.verts]
    grid = {}
    for p in pts:
        if p.z > 0.47 and p.x > 0.02:
            k = (round(p.x / 0.02), round(p.y / 0.02)); grid[k] = max(grid.get(k, 0), p.z)
    for ky in range(-11, 12):
        print(f"y{ky*0.02:+.2f} " + " ".join(f"{grid.get((kx, ky), 0):.3f}" for kx in range(1, 7)))
