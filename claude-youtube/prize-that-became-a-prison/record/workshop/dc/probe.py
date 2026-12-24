import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
import props
sk.reset()

def bvh(h):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    verts, polys = [], []
    for o in h.children_recursive:
        if o.type != "MESH": continue
        me = o.evaluated_get(dg).to_mesh(); mw = o.matrix_world
        b = len(verts); verts += [mw @ v.co for v in me.vertices]; polys += [[b + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(verts, polys), verts

for name, size, axis in (("cell-door", 2.1, "z"), ("visitor-chair", 0.82, "z")):
    h = props.load(name, size=size, axis=axis, loc=(0, 0, 0))
    print(name, "dims", h["dims"], "nmesh", len([o for o in h.children_recursive if o.type=="MESH"]))
    for o in h.children_recursive:
        if o.type == "MESH":
            print("  mesh", o.name, len(o.data.vertices), [s.material.name for s in o.material_slots if s.material])
            for s in o.material_slots:
                m = s.material
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == "TEX_IMAGE" and n.image:
                            print("    tex", n.image.name, n.image.size[:], [l.to_socket.name for l in n.outputs[0].links])
    t, verts = bvh(h)
    xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
    print("  bbox x", round(min(xs),3), round(max(xs),3), "y", round(min(ys),3), round(max(ys),3), "z", round(min(zs),3), round(max(zs),3))
    if name == "cell-door":
        hx, hy = (max(xs)-min(xs))/2, (max(ys)-min(ys))/2
        for d, lab in ((Vector((1,0,0)),"+X"),(Vector((-1,0,0)),"-X"),(Vector((0,1,0)),"+Y"),(Vector((0,-1,0)),"-Y")):
            prof = []
            for z in [0.3 + 0.1*i for i in range(18)]:
                row = []
                for s in [-0.4 + 0.1*j for j in range(9)]:
                    side = Vector((-d.y, d.x, 0))
                    o = d * 3 + side * s * (hx if d.y else hy) / 0.5 + Vector((0,0,z))
                    r = t.ray_cast(o, -d)
                    row.append(round((r[0] - Vector((0,0,0))).dot(d), 3) if r[0] else None)
                prof.append((round(z,2), row))
            vals = [v for _, r in prof for v in r if v is not None]
            print(" side", lab, "depth spread", round(max(vals)-min(vals),3), "mean", round(sum(vals)/len(vals),3))
            for z, r in prof[::2]:
                print("    z", z, r)
    else:
        hi = [v for v in verts if v.z > 0.65]
        lo = [v for v in verts if 0.38 < v.z < 0.5]
        c = lambda P: (round(sum(p.x for p in P)/len(P),3), round(sum(p.y for p in P)/len(P),3))
        print("  back centroid (z>0.65)", c(hi), "seat-height centroid", c(lo))
        seat = [v.z for v in verts if abs(v.x) < 0.1 and abs(v.y) < 0.1]
        r = t.ray_cast(Vector((0,0,2)), Vector((0,0,-1)))
        print("  seat top at centre", r[0])
