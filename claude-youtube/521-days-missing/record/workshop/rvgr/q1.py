"""q1.py -- <WxH> <spp> <out prefix>: only the quilt's own set, its light layers kept beside the picture (run through gate.sh)"""
import sys, os, time
R="/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R+"/../noir-kit",R+"/scenes",R+"/scenes/stages"): sys.path.insert(0,p)
import bpy, numpy as np, setkit as sk
a=sys.argv[sys.argv.index("--")+1:]; res=tuple(int(v) for v in a[0].split("x")); spp=int(a[1]); pre=a[2]
t=time.time(); sk.reset(); import girl_room_quilt as q, light_layers as ll, girl_room as g
optics,layers=q.build(); print("BUILD %.1f s"%(time.time()-t),flush=True)
sc=bpy.context.scene; sc.render.threads_mode="FIXED"; sc.render.threads=2
cam=sk.camera(optics["loc"],optics["aim"],lens=50,focus=optics["focus"],fstop=5.6); cam["stage_camera"]="phone_quilt"; cam.data.clip_start=0.02
vl=bpy.context.view_layer
for k in list(vl.lightgroups): vl.lightgroups.remove(k)
for n,o in layers.items(): ll.group(n,*o)
t=time.time(); L=ll.render_layers(g._render,spp,res,-1.5,0.0,0.03); print("DONE %.1f s"%(time.time()-t),flush=True)
np.savez(pre+".npz",**{k:v.astype(np.float16) for k,v in L.items()})
md=sk.screen_frame_metadata("phone_quilt",sc,(1920,1080),bpy.data.objects["quilt_screen_phone"]); print("META",md["corners"],md["focus_m"],flush=True)
import resource; print("PEAK MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
