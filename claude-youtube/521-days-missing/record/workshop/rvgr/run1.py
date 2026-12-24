"""run1.py -- <stage> <cam,cam> <WxH> <spp> <out prefix>: cameras of a stage as shoot.py builds them, on two threads, no machine lock (through gate.sh)"""
import sys, os, time, subprocess
R="/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R+"/../noir-kit",R+"/scenes",R+"/scenes/stages"): sys.path.insert(0,p)
import bpy, importlib, setkit as sk
a=sys.argv[sys.argv.index("--")+1:]; stage,cams,res,spp,pre=a[0],a[1].split(","),tuple(int(v) for v in a[2].split("x")),int(a[3]),a[4]
t=time.time(); sk.reset(); m=importlib.import_module(stage); m.build(False); print("BUILD %.1f s"%(time.time()-t),flush=True)
sc=bpy.context.scene; sc.render.threads_mode="FIXED"; sc.render.threads=2
os.environ["LAYERS_DIR"]=os.path.join(os.path.dirname(os.path.abspath(__file__)),"lay"); os.makedirs(os.environ["LAYERS_DIR"],exist_ok=True)
_t=open(R+"/scenes/shoot.py").read(); _i=_t.index("\nGRADE = (")+1; exec(_t[_i:_t.index("\nCOLD_GRADE =")])
for n in cams:
    c=m.CAMERAS[n]; f=c.get("focus"); f=f if f and f in bpy.data.objects else None
    cam=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=f,fstop=c.get("fstop",4.0)); cam["stage_camera"]=n
    t=time.time(); out=f"{pre}_{n}.png"; sk.render(out,spp,res,exposure=c.get("exposure",m.EXPOSURE),noise_threshold=0.03); print("DONE %s %.1f s"%(n,time.time()-t),flush=True)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out,"-vf",GRADE,out.replace(".png","_graded.png")],check=True)
    if hasattr(m,"frame_metadata"): print("META",m.frame_metadata(n,sc,(1920,1080)),flush=True)
import resource; print("PEAK MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
