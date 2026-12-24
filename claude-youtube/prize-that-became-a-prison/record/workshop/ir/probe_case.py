import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk, props
sk.reset()
h = props.load("dawn-suitcase", size=0.66, axis="z", loc=(0, 0, 0), turn_deg=0, sat=0.6)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
verts, polys = [], []
for o in h.children_recursive:
    if o.type != "MESH": continue
    me = o.evaluated_get(dg).to_mesh(); mw = o.matrix_world; b = len(verts)
    verts += [mw @ v.co for v in me.vertices]; polys += [[b + i for i in p.vertices] for p in me.polygons]
xs=[v.x for v in verts]; ys=[v.y for v in verts]; zs=[v.z for v in verts]
print("bbox x", round(min(xs),3), round(max(xs),3), "y", round(min(ys),3), round(max(ys),3), "z", round(min(zs),3), round(max(zs),3))
t = BVHTree.FromPolygons(verts, polys)
def hits(o, d, n=4):
    out=[]; p=Vector(o)
    for _ in range(n):
        r=t.ray_cast(p, Vector(d))
        if r[0] is None: break
        out.append(r[0].copy()); p=r[0]+Vector(d)*0.0005
    return out
for y in (-0.06,-0.04,-0.02,0.0):
    print("y",y)
    for i in range(-30,31,2):
        x=i*0.005
        hs=hits((x,y,1.0),(0,0,-1),3)
        print(f"  x{x:+.3f} " + " ".join(f"{p.z:.3f}" for p in hs))
# along the handle: top z vs y at x=-0.045
print("handle along y at x=-0.045:", [(round(y*0.02,2), round(hits((-0.045,y*0.02,1),(0,0,-1),1)[0].z,3)) for y in range(-12,13)])
# trolley tubes: highest points
print("top region z>0.6:", sorted({(round(v.x,2), round(v.y,2)) for v in verts if v.z>0.6})[:40])
