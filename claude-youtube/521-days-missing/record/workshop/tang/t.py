import sys,math
R='/home/user/cines-engine/claude-youtube'
sys.path[:0]=[R+'/noir-kit',R+'/521-days-missing/scenes']
import bpy,setkit as sk,cast_link
from mathutils import Vector
sk.reset()
who=cast_link.place('teen','sit_floor')
f=who.front(); f=Vector((f.x,f.y,0)).normalized(); print('front',f)
bpy.ops.mesh.primitive_plane_add(size=20)
def area(loc,e,s,aim=(0,0,.5)):
    d=bpy.data.lights.new('a','AREA'); d.energy=e; d.size=s; o=bpy.data.objects.new('a',d); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((3,-3,4),160,3); area((-3,3,3),220,2); area((-3,-3,3),90,3)
sc=bpy.context.scene; sc.render.threads_mode='FIXED'; sc.render.threads=1
import math
base=math.atan2(f.y,f.x)
for deg,h in ((158,.95),(180,.95),(-165,.95),(-150,.95),(-165,.5)):
    a=base+math.radians(deg); c=(math.cos(a)*4.4,math.sin(a)*4.4,h)
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    assert cast_link.check_teen(who,c)>=140
    sk.camera(c,(0,0,.45),lens=100,fstop=16)
    sk.render(f'$WORK/tang/a{deg}_{h}.png',10,(400,400),exposure=0.3,world=.25)
