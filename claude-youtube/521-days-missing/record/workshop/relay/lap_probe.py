import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
h = props.load("laptop", size=0.36, axis="long", loc=(0, 0, 0), turn_deg=0, sat=0.45, val=0.8, rough_add=0.45)
bpy.context.view_layer.update()
ms = props.meshes(h)
xs=[];ys=[];zs=[]
for o in ms:
    for v in o.data.vertices:
        w = o.matrix_world @ v.co; xs.append(w.x); ys.append(w.y); zs.append(w.z)
print("BOUNDS x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
tree = props.surface_bvh(h)
for x in [-0.20,-0.18,-0.17,-0.16,-0.15,-0.14,-0.12,-0.10,-0.06,0.0,0.04,0.06]:
    row=[]
    for y in [-0.17,-0.16,-0.15,-0.12,0.0,0.12,0.15,0.16,0.17]:
        r = tree.ray_cast(Vector((x,y,0.5)), Vector((0,0,-1)))
        row.append(f"{(0.5-r[3])*1000:5.1f}" if r[0] is not None else "  -  ")
    print(f"x={x:+.2f}", " ".join(row))
for o in ms:
    print("MAT", o.name, [s.material.name for s in o.material_slots if s.material])
