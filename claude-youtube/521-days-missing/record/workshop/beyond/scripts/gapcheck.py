"""Distance from each garment's outer surface to the body (posed, evaluated), by dominant bone group."""
import sys, re, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2])
pat = sys.argv[-1]
dg = bpy.context.evaluated_depsgraph_get()
body = [o for o in bpy.data.objects if o.type == "MESH" and re.search(r"(body|Body)$", o.name) or o.name.endswith("_body")]
print("bodies", [o.name for o in body])
b = body[0]
ev = b.evaluated_get(dg); me = ev.to_mesh(); mw = b.matrix_world
bvh = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
ev.to_mesh_clear()
def grp(n):
    if re.match(r"upperarm", n): return "upperarm"
    if re.match(r"lowerarm", n): return "lowerarm"
    if re.match(r"clavicle", n): return "clavicle"
    if re.match(r"spine_0[45]", n): return "chest_hi"
    if re.match(r"spine_0[123]", n): return "spine_lo"
    if re.match(r"neck", n): return "neck"
    if re.match(r"pelvis", n): return "pelvis"
    if re.match(r"thigh", n): return "thigh"
    return "other"
for o in bpy.data.objects:
    if o.type != "MESH" or not re.search(pat, o.name):
        continue
    names = {g.index: g.name for g in o.vertex_groups}
    dom = []
    for v in o.data.vertices:
        gs = sorted(((g.weight, names[g.group]) for g in v.groups), reverse=True)
        dom.append(grp(gs[0][1]) if gs else "none")
    # evaluate without solidify to keep vertex order
    so = o.modifiers.get("Thickness"); st = so.show_viewport if so else None
    if so: so.show_viewport = False
    dg.update()
    e = o.evaluated_get(dg); m2 = e.to_mesh(); w = o.matrix_world
    d = []
    for v in m2.vertices:
        p = w @ v.co
        loc, nrm, _, dist = bvh.find_nearest(p)
        s = (p - loc).dot(nrm)
        d.append(s)
    e.to_mesh_clear()
    if so: so.show_viewport = st
    d = np.array(d); dom = np.array(dom)
    print(o.name, len(d), "thk", so.thickness if so else None)
    for g in sorted(set(dom)):
        x = d[dom == g]
        print(f"   {g:10s} n={len(x):5d} p10={np.percentile(x,10)*100:5.1f} p50={np.median(x)*100:5.1f} p90={np.percentile(x,90)*100:5.1f} max={x.max()*100:5.1f} cm  neg={np.mean(x<0)*100:4.1f}%")
