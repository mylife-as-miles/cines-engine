from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene
for res in ((960,540),(1280,720)):
    sc.render.resolution_x,sc.render.resolution_y=res; bpy.context.view_layer.update()
    print(m.frame_metadata('page',sc,res)['corners'])
import json
pg=bpy.data.objects['page_main']; print(pg.matrix_world); print([tuple(v.co) for v in pg.data.vertices][:1], sc.camera.matrix_world)
import json, os
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=960,540; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
out={}
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or o.name in ('floor','room_walls') or 'haze' in o.name or 'air' in o.name: continue
    e=o.evaluated_get(dg); me=e.data; mw=e.matrix_world
    P=[w2c(sc,sc.camera,mw@v.co) for v in me.vertices]
    P=[(p.x*960,(1-p.y)*540,p.z) for p in P]
    if not any(0<=x<=960 and 0<=y<=540 and z>0 for x,y,z in P): continue
    out[o.name]=dict(p=[[round(a,1) for a in q] for q in P],e=[list(x.vertices) for x in me.edges][:20000])
    xs=[q[0] for q in P]; ys=[q[1] for q in P]; print(o.name,'x',round(min(xs)),round(max(xs)),'y',round(min(ys)),round(max(ys)),'z',round(min(q[2] for q in P),3))
json.dump(out,open(os.environ['PROBE_OUT'],'w'))
