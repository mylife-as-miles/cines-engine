import os, sys, math, time
R="/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0, R+"/../noir-kit"); sys.path.insert(0, R+"/scenes"); sys.path.insert(0, R+"/scenes/stages")
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import setkit as sk
t=time.time()
sk.reset()
import map_table as mtb
import map_table_set as st
mtb.build()
print("build", round(time.time()-t,1),"s")
sc=bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
def px(p):
    q=world_to_camera_view(sc, sc.camera, Vector(p)); return (round(q.x*1280), round((1-q.y)*720), round(q.z,3))
ax=st.pin_axes()
for n in ("string_low","sheet"):
    c=mtb.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"])
    st.lamp(c.get("lamp", n) if n in st.LAMP_MARKS else "sheet")
    bpy.context.view_layer.update()
    print("==",n,c["loc"],c["aim"],c["lens"])
    for k,(b,a) in ax.items():
        print("  ",k,"head",px(st.shaft_at(b,a,st.HEAD_H)),"base",px(b))
    a,b=st.OBJ["span"]; print("   span", px(a), px(b))
    hw,hh=st.SHEET_W/2,st.SHEET_H/2
    print("   corners", [px(st.sheet_to_world(x,y)) for x,y in ((-hw,hh),(hw,hh),(hw,-hh),(-hw,-hh))])
    fx=bpy.data.objects[c["focus"]]; fz=-(sc.camera.matrix_world.inverted()@fx.location).z
    print("   focus depth", round(fz,4))
    # lamp parts in frame?
    inside=[o.name for o in st.OBJ["lamp"] if 0<=px(o.matrix_world.translation)[0]<=1280 and 0<=px(o.matrix_world.translation)[1]<=720 and px(o.matrix_world.translation)[2]>0]
    print("   lamp parts in frame:", inside)
    for nm in ("spool_wound","spare_pin_a_head","spare_pin_b_head","pencil_body","pencil_lead"):
        o=bpy.data.objects.get(nm)
        if o: print("  ",nm,px(o.matrix_world.translation), tuple(round(v,4) for v in o.matrix_world.translation))
    # shadow tip of utah head on paper from the spot
    sp=st.OBJ["lamp_spot"].matrix_world.translation
    h=st.shaft_at(*ax["utah"],st.HEAD_H)
    d=h-sp; t_=(st.PAPER_TOP-sp.z)/d.z; tip=sp+d*t_
    print("   utah head shadow on paper", px(tip), "len", round((tip-ax['utah'][0]).length,4))
    W=st.WINDOW
    print("   window corners", [px((W["x"],y,z)) for y in (W["y0"],W["y1"]) for z in (W["z0"],W["z1"])])
    print("   table far corner NW", px((-1.2,0.65,st.TOP)), "N edge mid", px((-0.3,0.65,st.TOP)))
# coil check
thr=st.OBJ["string"]
me=thr.data
bu,au=ax["utah"]
import numpy as np
co=np.array([v.co[:] for v in me.vertices])
near=co[np.hypot(co[:,0]-bu.x,co[:,1]-bu.y)<0.004]
near=near[near[:,2]<st.PAPER_TOP+0.009]
near=near[near[:,2]>st.PAPER_TOP+0.0025]
r=np.hypot(near[:,0]-bu.x,near[:,1]-bu.y)
print("coil: max radius about shaft (m)", round(r.max(),5), "-> width", round(2*r.max()*1000,2),"mm; head", st.HEAD_R*2000,"mm; ratio", round(2*r.max()/(2*st.HEAD_R),2))
print("thread verts", len(me.vertices), "span_s", st.OBJ["span_s"], "mats", [m.name for m in me.materials])
print("min z of thread above paper (span)", )
# clearance of span to paper lift
a,b=st.OBJ["span"]
mn=1
for i in range(200):
    p=a+(b-a)*(i/199)
    # world to sheet
    c,s_=math.cos(math.radians(-st.SHEET_TURN)),math.sin(math.radians(-st.SHEET_TURN))
    x,y=p.x-st.SHEET_C[0],p.y-st.SHEET_C[1]
    lx,ly=c*x-s_*y,s_*x+c*y
    mn=min(mn,(p.z-st.THREAD_R)-(st.PAPER_TOP+st.paper_lift(lx,ly)))
print("min clearance span bottom to paper (mm)", round(mn*1000,2))
print("pencil tilt", round(st._pencil_tilt(),2))
