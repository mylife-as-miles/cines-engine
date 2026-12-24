import sys, os, math
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, S); sys.path.insert(0, S + "/stages")
import bpy, bmesh
from mathutils import Vector
import setkit as sk, props
sk.reset()
# door prop raw
h = props.load("cell-door", size=2.1, axis="z", loc=(0, 0, 0), sat=0.5, val=0.82, rough_add=0.1)
bpy.context.view_layer.update()
ob = [o for o in h.children_recursive if o.type == "MESH"][0]
mw = ob.matrix_world
print("door mesh", ob.name, "faces", len(ob.data.polygons), "scale", tuple(round(v,4) for v in mw.to_scale()))
pts = [mw @ v.co for v in ob.data.vertices]
print("bounds x", min(p.x for p in pts), max(p.x for p in pts), "y", min(p.y for p in pts), max(p.y for p in pts), "z", min(p.z for p in pts), max(p.z for p in pts))
for m in ob.data.materials:
    print("MAT", m.name, [ (n.type, n.name) for n in m.node_tree.nodes])
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            print("  img", n.image.name, n.image.size[:], [l.to_socket.name + "->" + l.to_node.name for l in n.outputs[0].links])
# faces in window interior by x bins
import collections
bins = collections.Counter()
xs = collections.defaultdict(list)
for f in ob.data.polygons:
    c = mw @ f.center
    if abs(c.y) < 0.2 and 1.25 < c.z < 1.75:
        bins[round(c.x, 2)] += 1
        xs[round(c.x,2)].append((round(c.y,3), round(c.z,3)))
print("window faces by x:", sorted(bins.items()))
# interior faces (bars?) at y,z inside the opening
inner = [(round((mw@f.center).x,3), round((mw@f.center).y,3), round((mw@f.center).z,3)) for f in ob.data.polygons
         if abs((mw@f.center).y) < 0.165 and 1.31 < (mw@f.center).z < 1.69 and (mw@f.center).x > 0.05]
print("interior faces x>0.05:", len(inner))
ys = sorted(set(round(p[1],2) for p in inner)); zs = sorted(set(round(p[2],2) for p in inner))
print(" ys", ys[:60]); print(" zs", zs[:60])
print(" x range", min(p[0] for p in inner), max(p[0] for p in inner))
# window opening edges: faces near front with x>0.3
fr = [(mw@f.center) for f in ob.data.polygons if (mw@f.center).x > 0.30 and abs((mw@f.center).y) < 0.3 and 1.2 < (mw@f.center).z < 1.8]
print("front faces near window", len(fr))
# hatch
hv = [p for p in pts if p.x > 0.33 and abs(p.y) < 0.26 and 0.66 < p.z < 1.12]
print("hatch verts", len(hv), "x", min(p.x for p in hv), max(p.x for p in hv), "y", min(p.y for p in hv), max(p.y for p in hv), "z", min(p.z for p in hv), max(p.z for p in hv))
# profile of hatch: x max by z
for z0 in [0.66,0.7,0.75,0.8,0.85,0.9,0.95,1.0,1.05,1.1]:
    s = [p.x for p in hv if z0 <= p.z < z0+0.05]
    print("  hatch z", z0, "xmax", round(max(s),3) if s else None, "n", len(s))
# hinge side: find hinges (x > 0.35 at large |y|)
hg = [p for p in pts if p.x > 0.36 and abs(p.y) > 0.4]
print("proud verts |y|>0.4:", len(hg), "y mean", sum(p.y for p in hg)/max(1,len(hg)))
# bunk
for nm, size, ax in (("bunk-bed", 1.95, "long"), ("visitor-chair", 0.82, "z")):
    hb = props.load(nm, size=size, axis=ax, loc=(0,0,0))
    bpy.context.view_layer.update()
    pp = []
    for o in hb.children_recursive:
        if o.type == "MESH":
            pp += [o.matrix_world @ Vector(c) for c in o.bound_box]
    print(nm, "bounds x", round(min(p.x for p in pp),3), round(max(p.x for p in pp),3), "y", round(min(p.y for p in pp),3), round(max(p.y for p in pp),3), "z", round(max(p.z for p in pp),3), "dims", hb["dims"])
    for o in hb.children_recursive:
        if o.type == "MESH":
            for m in o.data.materials:
                print("  MAT", m.name, [n.type for n in m.node_tree.nodes])
