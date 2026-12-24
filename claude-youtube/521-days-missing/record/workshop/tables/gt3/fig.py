"""One, two or three figures by themselves under a plain light: shape and stone."""
import sys, os, time, math
R='/home/user/cines-engine/claude-youtube/521-days-missing/scenes'
for p in (R+'/../../noir-kit',R,R+'/stages'): sys.path.insert(0,os.path.abspath(p))
sys.dont_write_bytecode=True
import bpy, setkit as sk, numpy as np
import game_table_set as st, game_table_mats as mt
sk.reset(); sc=bpy.context.scene
t=time.time()
K=[("friend",(0.055,0.070,0.095),(0.130,0.158,0.205),(0.36,0.40,0.46),7),("her",(0.070,0.062,0.055),(0.175,0.155,0.138),(0.42,0.36,0.30),6),("false",(0.085,0.012,0.012),(0.215,0.030,0.028),(0.45,0.25,0.22),4)]
for i,(n,d,l,v,s) in enumerate(K):
    kw=dict(seam=((0.62,0.20,0.035),0.85)) if n=="her" else dict(spots=0.8) if n=="false" else {}
    st.figure(n,(-0.30+0.30*i,0.03*(i%2)),s*11+3,mt.stone(n,d,l,v,float(s),**kw))
sl=mt.slab()
st.box("floor",(-3,-3,-0.05),(3,3,0),sl)
print('BUILD',time.time()-t)
def area(loc,aim,size,w,rgb=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=w; l.color=rgb; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o); o.location=loc
    from mathutils import Vector
    o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-1.2,-0.9,1.3),(0,0,0.2),0.25,26)
area((1.3,1.0,0.5),(0,0,0.2),0.35,16,(0.2,0.75,0.9))
cam=sk.camera((0.0,-1.35,0.27),(0,0,0.20),lens=46)
sk.render(sys.argv[-1],16,(640,400),exposure=0.0,world=0.01)
