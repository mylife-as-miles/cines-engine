import game_table as gt, bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
sc=bpy.context.scene; bpy.context.view_layer.update()
n=sc.camera['stage_camera']
print('CAM',n,'thread shown',[ (o.name,o.hide_render) for o in gt.G['thread']][:3], 'visible groups', sorted({g for g,obs in gt.G.items() if any(not o.hide_render for o in obs)}))
def px(p): q=w2c(sc,sc.camera,Vector(p)); return (round(q.x*1920,1),round((1-q.y)*1080,1),round(q.z,3))
pts=gt.thread_path(25)
print('THREAD px',[px(p)[:2] for p in pts])
for ob in gt.S['pair']:
    c=Vector((ob.location.x,ob.location.y,gt.TOP)); print(ob.name,'foot',px(c),'r px', round(abs(px(c+Vector((0.012,0,0)))[0]-px(c)[0]),1))
q=[Vector(p) for p in pts]
d=[(b-a).length for a,b in zip(q,q[1:])]; print('length mm',round(sum(d)*1000,1),'straight',round((q[-1]-q[0]).length*1000,1))
z=px(pts[12])[2]; print('thickness px at 1920', round(gt.THREAD_D*sc.camera.data.lens/sc.camera.data.sensor_width*1920/z,1))
# how far below the foot's rim do the ends sit, mesh check
import mathutils
for ob,p in zip(gt.S['pair'],(pts[0],pts[-1])):
    dg=bpy.context.evaluated_depsgraph_get(); ev=ob.evaluated_get(dg); l=ob.matrix_world.inverted()@Vector(p); r=ev.closest_point_on_mesh(l); w=ob.matrix_world@r[1]
    print(ob.name,'end to surface mm',round((Vector(p)-w).length*1000,2),'inside' if (Vector(p)-w).dot(ob.matrix_world.to_3x3()@r[2])<0 else 'outside','surface z above table mm',round((w.z-gt.TOP)*1000,2))
