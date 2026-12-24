"""One small test picture of a stage, through the gate: shot.py -- <stage> <cam,cam> <w>x<h> <spp> <out prefix>. The light layers stay in layT."""
import sys, os, time, subprocess, re, importlib
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; T="$WORK/callroom/"
sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np, setkit as sk
a=sys.argv[sys.argv.index("--")+1:]; stage,cams,res,spp,out=a[0],a[1].split(","),tuple(int(v) for v in a[2].split("x")),int(a[3]),a[4]
os.environ["LAYERS_DIR"]=T+"layT"
GRADE=eval("("+re.search(r"^GRADE = \((.*?)\)\n",open(R+"scenes/shoot.py").read(),re.S|re.M).group(1)+")")
t=time.time(); sk.reset(); mod=importlib.import_module(stage); mod.build(cast=True); sc=bpy.context.scene; print("BUILD %.0f s"%(time.time()-t),flush=True)
for n in cams:
    c=mod.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    f=c.get("focus"); k=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=f if f in bpy.data.objects else None,fstop=c["fstop"]); k["stage_camera"]=n
    p=f"{T}{out}_{n}.png"; t=time.time(); sk.render(p,spp,res,exposure=mod.EXPOSURE); g=p.replace(".png","_graded.png")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,g],check=True)
    l=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",g,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(res[1],res[0],3)@np.array([.2126,.7152,.0722])
    print("SHOT %s %.0f s | graded mean %.1f p50 %.0f p90 %.0f p99 %.0f"%(n,time.time()-t,l.mean(),*np.percentile(l,[50,90,99])),flush=True)
    if hasattr(mod,"frame_metadata"): print("META",mod.frame_metadata(n,sc,res))
