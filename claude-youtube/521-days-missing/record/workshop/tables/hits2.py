import math
from mathutils import Vector
sc=bpy.context.scene; cam=sc.camera
for o in bpy.data.objects:
    if o.type in ('MESH','CURVE') and (o.hide_render or not o.visible_camera or 'haze' in o.name.lower() or 'air' in o.name.lower().split('_') or 'dust' in o.name.lower()): o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
f=cam.matrix_world.to_3x3(); o=cam.matrix_world.translation
W,H=960,540; s=cam.data.sensor_width/cam.data.lens
for ny in (0.03,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,0.97):
    row=[]
    for nx in (0.01,0.04,0.08,0.11,0.16,0.22,0.3,0.4,0.5,0.6,0.7,0.8,0.9,0.98):
        d=(f@Vector(((nx-.5)*s,(.5-ny)*s*H/W,-1))).normalized(); h=sc.ray_cast(dg,o,d)
        row.append('-' if not h[0] else f"{h[4].name[:16]}@{(h[1]-o).length:.1f}")
    print(ny,' | '.join(row))
