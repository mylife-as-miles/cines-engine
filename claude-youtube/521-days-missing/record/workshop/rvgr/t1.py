"""t1.py <WxH> <spp> <out prefix> <camera,camera...>: relay_void as shoot.py builds and renders it, small, for tests (run through gate.sh)"""
import sys, os, time
R="/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R+"/../noir-kit",R+"/scenes",R+"/scenes/stages"): sys.path.insert(0,p)
import bpy, setkit as sk
a=sys.argv[sys.argv.index("--")+1:]; res=tuple(int(v) for v in a[0].split("x")); spp=int(a[1]); pre=a[2]; cams=a[3].split(",")
t=time.time(); sk.reset(); import relay_void as m; m.build(); print("BUILD %.1f s"%(time.time()-t),flush=True)
sc=bpy.context.scene; sc.render.threads_mode="FIXED"; sc.render.threads=2
for n in cams:
    c=m.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); cam["stage_camera"]=n
    t=time.time(); sk.render(f"{pre}_{n}.png",spp,res,exposure=m.EXPOSURE,noise_threshold=0.03); print("DONE",n,"%.1f s"%(time.time()-t),flush=True)
    md=m.frame_metadata(n,sc,(1920,1080)); 
    if md: print("META",n,{k:v for k,v in md.items() if k in("phone_box_px","clear_px","word","word_box_px")},flush=True)
import resource; print("PEAK MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
