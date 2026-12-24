# which pixels of the 'two' frame look past the table into the room
from mathutils import Vector
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=960,540; bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.name in ('lamp_haze',): o.hide_viewport=True
for g,obs in m.G.items():
    for o in obs: 
        if o.hide_render: o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); mw=sc.camera.matrix_world; o0=mw.translation
fr=sc.camera.data.view_frame(scene=sc); x0,x1=min(c.x for c in fr),max(c.x for c in fr); y0,y1=min(c.y for c in fr),max(c.y for c in fr)
rows=[]
for v in range(0,540,4):
    r=''
    for u in range(0,960,4):
        c=Vector((x0+(x1-x0)*(u+2)/960,y1-(y1-y0)*(v+2)/540,fr[0].z)); h=sc.ray_cast(dg,o0,((mw@c)-o0).normalized())
        r+='1' if (not h[0] or h[4].name=='floor') else '0'
    rows.append(r)
open('$WORK/tables/two_mask.txt','w').write('\n'.join(rows))
d=((mw@Vector((0,0,-1)))-o0).normalized(); print('cam',tuple(round(v,3) for v in o0),'dir',tuple(round(v,3) for v in d))
for (u,v) in ((0,0),(960,0),(480,0),(480,160),(0,170),(960,170)):
    c=Vector((x0+(x1-x0)*u/960,y1-(y1-y0)*v/540,fr[0].z)); e=((mw@c)-o0).normalized(); print((u,v),[round(x,3) for x in e])
