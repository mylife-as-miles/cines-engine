import sys, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); cid = sys.argv[-1]
body = bpy.data.objects[f"{cid}_Fitted_body"]
m = body.modifiers.get("Hide toes inside the shoes"); m.show_viewport = False
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def ev(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world
    pts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear(); return pts, polys
pts, _ = ev(body)
gi = body.vertex_groups["cast_hidden_toes"].index
hid = [v.index for v in body.data.vertices if any(g.group == gi for g in v.groups)]
for sd in "lr":
    sp, spo = ev(bpy.data.objects[f"{cid}_shoes_{sd}"]); tree = BVHTree.FromPolygons(sp, spo)
    out = 0; tot = 0
    for i in hid:
        p = pts[i]
        c = tree.find_nearest(p, 0.25)
        if c[0] is None: continue
        tot += 1; n = 0; o = p.copy()
        for _ in range(20):
            h = tree.ray_cast(o, Vector((0.0013, 0.0007, 1)).normalized(), 2.0)
            if h[0] is None: break
            n += 1; o = h[0] + Vector((0, 0, 1e-4))
        out += (n % 2 == 0)
    print(cid, sd, "masked near this shoe", tot, "of them outside it", out)
