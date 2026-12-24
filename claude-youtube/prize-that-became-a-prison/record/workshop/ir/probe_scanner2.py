import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk, props
sk.reset()
h = props.load("xray-scanner", size=1.45, axis="z", loc=(0, 0, 0), turn_deg=0)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
verts, polys = [], []
for o in h.children_recursive:
    if o.type != "MESH": continue
    print("mesh", o.name, len(o.data.vertices), "mats", [s.material.name for s in o.material_slots])
    me = o.evaluated_get(dg).to_mesh(); mw = o.matrix_world; b = len(verts)
    verts += [mw @ v.co for v in me.vertices]; polys += [[b + i for i in p.vertices] for p in me.polygons]
t = BVHTree.FromPolygons(verts, polys)
print("first hit x from +X (rows z 1.35..0.5 step .025, cols y -0.55..0.35 step .05)")
ys=[-0.55+0.05*i for i in range(19)]
print("      "+" ".join(f"{y:+.2f}"[1:] if y<0 else f"{y:.2f}"[1:] for y in ys))
for k in range(35):
    z=1.35-0.025*k
    row=[]
    for y in ys:
        r=t.ray_cast(Vector((0.5,y,z)),Vector((-1,0,0)))
        row.append(f"{r[0].x:+.2f}"[1:] if r[0] and r[0].x>0 else (f"-{abs(r[0].x):.1f}" if r[0] else "  --"))
    print(f"z{z:.3f} "+" ".join(row))
# top face height and plate
for x in (0.0,0.1,0.15,0.2):
    r=t.ray_cast(Vector((x,-0.06,2)),Vector((0,0,-1))); print("top at x",x, r[0])
# tunnel floor inside: ray down at x=-0.05..0.1
for x in (-0.05,0.05,0.12):
    for y in (-0.3,-0.1,0.1):
        r=t.ray_cast(Vector((x,y,1.1)),Vector((0,0,-1))); print("floor x",x,"y",y, r[0].z if r[0] else None)
xs=[v.x for v in verts]
print("verts beyond x>0.18:", sum(1 for x in xs if x>0.18), "of", len(xs))
