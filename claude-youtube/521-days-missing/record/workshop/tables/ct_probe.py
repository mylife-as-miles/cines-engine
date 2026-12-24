from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1280,720; bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=='MESH' and any(k in o.name for k in ('lamp_shade','globe','bar_brass','bench_cap','dust')):
        P=[w2c(sc,sc.camera,o.matrix_world@Vector(c)) for c in o.bound_box]; print(o.name,'x',round(min(p.x for p in P)*1280),round(max(p.x for p in P)*1280),'y',round(min(1-p.y for p in P)*720),round(max(1-p.y for p in P)*720))
print(len(bpy.data.objects))
