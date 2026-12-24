from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1280,720; bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type=='MESH' and any(k in o.name for k in ('lamp_shade','globe','bar_brass','bench_cap','dust')):
        P=[w2c(sc,sc.camera,o.matrix_world@Vector(c)) for c in o.bound_box]; print(o.name,'x',round(min(p.x for p in P)*1280),round(max(p.x for p in P)*1280),'y',round(min(1-p.y for p in P)*720),round(max(1-p.y for p in P)*720))
print(len(bpy.data.objects))
from mathutils import Vector
sc=bpy.context.scene; bpy.context.view_layer.update()
for n in ("haze","haze_high","dust"): bpy.data.objects[n].hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); o0=sc.camera.matrix_world.translation
fr=sc.camera.data.view_frame(scene=sc); mw=sc.camera.matrix_world
x0,x1=min(c.x for c in fr),max(c.x for c in fr); y0,y1=min(c.y for c in fr),max(c.y for c in fr)
seen={}
for u in range(20,1280,20):
  for v in range(10,720,20):
    c=Vector((x0+(x1-x0)*u/1280,y1-(y1-y0)*v/720,fr[0].z)); d=(mw@c-o0).normalized()
    h=sc.ray_cast(dg,o0,d)
    if h[0]:
        ob=h[4]; mi=ob.evaluated_get(dg).data.polygons[h[3]].material_index if h[3]<len(ob.evaluated_get(dg).data.polygons) else 0
        ma=ob.material_slots[min(mi,len(ob.material_slots)-1)].material.name if ob.material_slots else '?'
        seen.setdefault(ma,[0,ob.name,(u,v)]); seen[ma][0]+=1
for k,v in sorted(seen.items(),key=lambda t:-t[1][0]): print(k,v)
