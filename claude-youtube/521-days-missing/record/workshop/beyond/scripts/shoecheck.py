import sys, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); cid = sys.argv[-1]
dg = bpy.context.evaluated_depsgraph_get()
def ev(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world
    pts = [mw @ v.co for v in me.vertices]; polys = [tuple(p.vertices) for p in me.polygons]
    e.to_mesh_clear(); return pts, polys
body = bpy.data.objects[f"{cid}_Fitted_body"]
pts, _ = ev(body)
gi = {g.index: g.name for g in body.vertex_groups}
for sd in "lr":
    sh = bpy.data.objects[f"{cid}_shoes_{sd}"]
    sp, spo = ev(sh); tree = BVHTree.FromPolygons(sp, spo)
    idx = [v.index for v in body.data.vertices if any(gi[g.group].endswith("_" + sd) and ("toe" in gi[g.group]) and g.weight > 0.5 for g in v.groups)]
    out = []
    for i in idx:
        p = pts[i]; n = 0; o = p.copy()
        for _ in range(20):
            h = tree.ray_cast(o, Vector((0.0013, 0.0007, 1)).normalized(), 2.0)
            if h[0] is None: break
            n += 1; o = h[0] + Vector((0, 0, 1e-4))
        if n % 2 == 0: out.append(p)
    zs = [pts[i].z for i in idx]
    zlo, zhi = min(zs), max(zs)
    low = [q for q in out if q.z < zlo + 0.5 * (zhi - zlo)]
    ball = bpy.data.objects[f"{cid}_rig"]
    arm = ball; bh = arm.matrix_world @ arm.pose.bones["ball_" + sd].head
    fwd = [q for q in out if (q - bh).length < 0.06]
    print(cid, sd, "foot z", round(zlo, 3), round(zhi, 3), "outside", len(out), "lower half", len(low), "near ball/toes", len(fwd), [tuple(round(c, 3) for c in q) for q in (low or fwd)[:5]])
