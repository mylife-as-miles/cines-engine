import os, sys, math
R="/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, R+"/../noir-kit"); sys.path.insert(0, R+"/scenes"); sys.path.insert(0, R+"/scenes/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import map_table as mtb
import map_table_set as st
mtb.build()
st.lamp("string_low")
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
sp=st.OBJ["lamp_spot"].matrix_world.translation.copy()
print("spot at", tuple(round(v,3) for v in sp), "rim energy", st.OBJ["rim"].data.energy)
ax=st.pin_axes()
pts={"F":(0.077,-0.245),"F2":(0.164,-0.161),"P(-0.05,-0.1)":(-0.05,-0.1),"near utah front":(0.06,-0.16),"utah base":tuple(ax["utah"][0])[:2],"mid":(-0.168,0.039),"behind utah":(0.10,-0.06),"F3":(0.0,-0.25),"F4":(0.12,-0.25),"F5":(-0.1,-0.2)}
for k,(x,y) in pts.items():
    p=Vector((x,y,st.PAPER_TOP+0.0003))
    d=(p-sp); L=d.length
    hit,loc,n,i,ob,mx=bpy.context.scene.ray_cast(dg, sp+d.normalized()*0.025, d.normalized(), distance=L-0.026)
    el=math.degrees(math.atan2(-d.z, math.hypot(d.x,d.y))); az=math.degrees(math.atan2(d.y,d.x))
    print(f"  {k:18s} dist {L:.3f} el {el:.1f} az {az:.1f} -> {'BLOCKED by '+ob.name if hit else 'lit'}")
h=st.shaft_at(*ax["utah"],st.HEAD_H)
d=h-sp; hit,loc,n,i,ob,mx=bpy.context.scene.ray_cast(dg, sp+d.normalized()*0.025, d.normalized(), distance=d.length-0.031)
print("  utah head", 'BLOCKED by '+ob.name if hit else 'lit')
# coil geometry near utah
import numpy as np
me=st.OBJ["string"].data
co=np.array([v.co[:] for v in me.vertices]); bu=ax["utah"][0]
r=np.hypot(co[:,0]-bu.x,co[:,1]-bu.y); z=co[:,2]-st.PAPER_TOP
sel=(r<0.003)&(z>0.0035)
print("coil band: z %.2f..%.2f mm, max r %.2f mm -> width %.2f mm vs head %.1f mm (ratio %.2f)"%(z[sel].min()*1e3,z[sel].max()*1e3,r[sel].max()*1e3,2*r[sel].max()*1e3,st.HEAD_R*2e3,r[sel].max()/st.HEAD_R))
# where is the tail relative to the camera? project tail tip
from bpy_extras.object_utils import world_to_camera_view
c=mtb.CAMERAS["string_low"]
cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"])
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1280,720
bpy.context.view_layer.update()
pts_,(i0,i1),_=st.string_path()
for nm,p in (("utah tail tip",pts_[0]),("utah tail touch?",pts_[40]),("utah head",h),("utah base",bu)):
    q=world_to_camera_view(sc,sc.camera,p); print("  ",nm,round(q.x*1280),round((1-q.y)*720),round(q.z,3))
# tag ends: height above paper and screen position
for nm,p in (("utah tag tip",pts_[0]),("oregon tag tip",pts_[-1])):
    q=world_to_camera_view(sc,sc.camera,p); print("  ",nm,"z above paper %.2f mm"%((p.z-st.PAPER_TOP)*1e3),round(q.x*1280),round((1-q.y)*720))
# foreground grid: which screen points are lit
import itertools
for (u,v) in itertools.product((0.1,0.3,0.5,0.7,0.9),(0.75,0.85,0.95)):
    # cast from camera through pixel to the paper/wood
    from bpy_extras import view3d_utils
    cm=sc.camera; fr=cm.data.view_frame(scene=sc)
    tr=cm.matrix_world
    tl,bl=fr[3],fr[2]; trc,brc=fr[0],fr[1]
    top=tl.lerp(trc,u); bot=bl.lerp(brc,u); pl=top.lerp(bot,v)
    o=tr.translation; dvec=(tr@pl-o).normalized()
    hit,loc,n,i,ob,mx=sc.ray_cast(dg,o,dvec)
    if not hit: print("   px",u,v,"nothing"); continue
    d=loc-sp; L=d.length
    h2,l2,n2,i2,ob2,m2=sc.ray_cast(dg, sp+d.normalized()*0.025, d.normalized(), distance=L-0.027)
    el=math.degrees(math.atan2(-d.z, math.hypot(d.x,d.y)))
    print(f"   px ({u:.1f},{v:.2f}) {ob.name:16s} el {el:.1f} -> {'shadow:'+ob2.name if h2 else 'lit'}")
