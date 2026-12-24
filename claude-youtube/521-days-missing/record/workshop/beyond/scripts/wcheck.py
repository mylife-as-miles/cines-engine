import sys, bpy
from mathutils.kdtree import KDTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); cid = sys.argv[-1]
body = bpy.data.objects[f"{cid}_Fitted_body"]
bg = {g.index: g.name for g in body.vertex_groups}
kd = KDTree(len(body.data.vertices))
for v in body.data.vertices: kd.insert(body.matrix_world @ v.co, v.index)
kd.balance()
def dom(v, names):
    gs = [(g.weight, names[g.group]) for g in v.groups if g.weight > 0]
    return max(gs)[1] if gs else None
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(cid + "_") or o.vertex_groups is None or not len(o.vertex_groups): continue
    if any(k in o.name for k in ("Fitted_body", "eye", "Teeth", "lashes", "brow", "hair")): continue
    og = {g.index: g.name for g in o.vertex_groups}
    bad = []; far = 0
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        _, i, d = kd.find(p)
        a = dom(v, og); b = dom(body.data.vertices[i], bg)
        if a != b and d < 0.05:
            bad.append((v.index, a, b, round(d, 3)))
    print(o.name, len(o.data.vertices), "dominant-bone mismatches", len(bad), bad[:6])
