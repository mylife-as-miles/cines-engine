import math
from mathutils import Vector
sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get(); cam=sc.camera
f=cam.matrix_world.to_3x3(); o=cam.matrix_world.translation
import os
W,H=960,540
s=cam.data.sensor_width/cam.data.lens
for ny in (0.05,0.15,0.25,0.33,0.38,0.42,0.5):
    row=[]
    for nx in (0.05,0.2,0.35,0.5,0.65,0.8,0.95):
        d=(f@Vector(((nx-.5)*s,(.5-ny)*s*H/W,-1))).normalized(); q=o.copy(); names=[]
        for _ in range(6):
            h=sc.ray_cast(dg,q,d,distance=60)
            if not h[0]: names.append('-'); break
            ob=h[4]; 
            mt_=[x.material.name if x.material else '?' for x in ob.material_slots]
            names.append(f"{ob.name}[{','.join(mt_)[:26]}]@{(h[1]-o).length:.2f}")
            if 'haze' not in ob.name.lower(): break
            q=h[1]+d*1e-4
        row.append(names[-1])
    print(ny,' | '.join(row))
