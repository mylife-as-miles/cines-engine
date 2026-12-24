from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1280,720; bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
o0=sc.camera.matrix_world.translation
def px(p):
    q=w2c(sc,sc.camera,Vector(p)); return round(q.x*1280),round((1-q.y)*720)
for o in bpy.data.objects:
    if o.type=='MESH' and ('bench_cap' in o.name or 'bench_top' in o.name):
        print(o.name,[round(v,2) for v in o.matrix_world@Vector(o.bound_box[0])],[round(v,2) for v in o.matrix_world@Vector(o.bound_box[6])])
print('X',m.st.XW,m.st.Y1,m.st.BENCH_Y,m.st.CAP_Z)
for p in [(2.2,4.74,m.st.CAP_Z),(2.5,4.74,m.st.CAP_Z),(4.2,m.st.Y1,2.75),(4.6,m.st.Y1,2.75),(5.0,m.st.Y1,2.75),(5.4,m.st.Y1,2.75),(m.st.XW-.2,2.75,3.0),(m.st.XW-.2,5.5,3.0)]:
    d=(Vector(p)-o0); hit=sc.ray_cast(dg,o0,d.normalized(),distance=d.length-.12)
    print(p,px(p),hit[4].name if hit[0] else 'clear')
for u in range(640,1280,64):
  row=[]
  for v in (120,200,280,340):
    fr=sc.camera.data.view_frame(scene=sc); mw=sc.camera.matrix_world
    x0,x1=min(c.x for c in fr),max(c.x for c in fr); y0,y1=min(c.y for c in fr),max(c.y for c in fr)
    c=Vector((x0+(x1-x0)*u/1280,y1-(y1-y0)*v/720,fr[0].z)); d=(mw@c-o0).normalized()
    h=sc.ray_cast(dg,o0,d); row.append((h[4].name if h[0] else '-')[:16])
  print(u,row)
