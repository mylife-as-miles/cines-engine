import bpy, sys
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="out/anim_tests/blend/B_walk.blend", load_ui=False, use_scripts=True)
sc = bpy.context.scene
names = None
for f in (16, 58, 100):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    case = bpy.data.objects["dawn-suitcase"]
    parts = [o for o in case.children_recursive if o.type == "MESH"]
    vs, ps = [], []
    for o in parts:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); b = len(vs)
        vs += [ev.matrix_world @ v.co for v in me.vertices]; ps += [[b + i for i in p.vertices] for p in me.polygons]; ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(vs, ps)
    body = bpy.data.objects["Dawn_body"]
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    deep, n, where = 0.0, 0, None
    for v in me.vertices:
        p = ev.matrix_world @ v.co
        loc, nrm, idx, d = bvh.find_nearest(p, 0.03)
        if loc is not None and (p - loc).dot(nrm) < 0:
            n += 1
            if d > deep: deep, where = d, p
    ev.to_mesh_clear()
    print("PEN frame", f, "verts inside", n, "deepest", round(deep * 1000, 1), "mm at", tuple(round(c, 3) for c in where) if where else None)
from collections import Counter
sc.frame_set(58)
dg = bpy.context.evaluated_depsgraph_get()
body = bpy.data.objects["Dawn_body"]
for m in body.modifiers: m.show_viewport = m.type == "ARMATURE"
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
vs, ps = [], []
for o in parts:
    e = o.evaluated_get(dg); me = e.to_mesh(); b = len(vs)
    vs += [e.matrix_world @ v.co for v in me.vertices]; ps += [[b + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
bvh = BVHTree.FromPolygons(vs, ps)
ev = body.evaluated_get(dg); me = ev.to_mesh()
gn = {g.index: g.name for g in body.vertex_groups}
c = Counter(); deep = Counter()
for v, vo in zip(me.vertices, body.data.vertices):
    p = ev.matrix_world @ v.co
    loc, nrm, idx, d = bvh.find_nearest(p, 0.03)
    if loc is not None and (p - loc).dot(nrm) < 0:
        dg_ = [g for g in vo.groups if gn[g.group].startswith("DEF-")]; g = max(dg_, key=lambda g: g.weight) if dg_ else None
        n = gn[g.group] if g else "none"
        c[n + " %.1f" % g.weight if g else n] += 1; deep[n] = max(deep[n], round(d * 1000, 1))
print("CAGE inside by group:", dict(c), "deepest mm:", dict(deep))
