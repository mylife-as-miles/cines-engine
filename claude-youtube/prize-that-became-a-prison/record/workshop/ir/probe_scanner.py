import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk, props
sk.reset()
h = props.load("xray-scanner", size=1.45, axis="z", loc=(0, 0, 0), turn_deg=0)
print("dims", h["dims"])
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
verts, polys = [], []
for o in h.children_recursive:
    if o.type != "MESH": continue
    me = o.evaluated_get(dg).to_mesh(); mw = o.matrix_world; b = len(verts)
    verts += [mw @ v.co for v in me.vertices]; polys += [[b + i for i in p.vertices] for p in me.polygons]
xs=[v.x for v in verts]; ys=[v.y for v in verts]; zs=[v.z for v in verts]
print("bbox x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
t = BVHTree.FromPolygons(verts, polys)
# top-down height map
print("height map (rows y from +, cols x)")
for y in [i*0.1 for i in range(6, -7, -1)]:
    row = []
    for x in [i*0.1 for i in range(-12, 12)]:
        r = t.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))
        row.append(f"{r[0].z:4.2f}" if r[0] else " -- ")
    print(f"y{y:+.1f} " + " ".join(row))
# rays along -X from +X side: first hit x per (y,z)
print("first hit x from +X side (rows z, cols y)")
for z in [i*0.1 for i in range(14, -1, -1)]:
    row=[]
    for y in [i*0.1 for i in range(-6, 7)]:
        r = t.ray_cast(Vector((3, y, z)), Vector((-1, 0, 0)))
        row.append(f"{r[0].x:+5.2f}" if r[0] else "  -- ")
    print(f"z{z:.1f} " + " ".join(row))
print("first hit y from -Y side (rows z, cols x)")
for z in [i*0.1 for i in range(14, -1, -1)]:
    row=[]
    for x in [i*0.1 for i in range(-12, 12)]:
        r = t.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
        row.append(f"{r[0].y:+5.2f}" if r[0] else "  -- ")
    print(f"z{z:.1f} " + " ".join(row))
print("first hit y from +Y side (rows z, cols x)")
for z in [i*0.1 for i in range(14, -1, -1)]:
    row=[]
    for x in [i*0.1 for i in range(-12, 12)]:
        r = t.ray_cast(Vector((x, 3, z)), Vector((0, -1, 0)))
        row.append(f"{r[0].y:+5.2f}" if r[0] else "  -- ")
    print(f"z{z:.1f} " + " ".join(row))
