"""redev.py <npz> <out.png> <json> [<out> <json> ...]: mix kept layers again, raw + graded, prints luma"""
import sys, json, subprocess, os
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path.insert(0,R)
import bpy, numpy as np
import light_layers as ll
bpy.ops.wm.read_factory_settings(use_empty=True)
GRADE = ("curves=r='0/0.02 0.5/0.46 1/0.95':g='0/0.03 0.5/0.5 1/0.97':b='0/0.06 0.5/0.56 1/1',"
         "hue=s=0.55,format=rgb24,vignette=angle=PI/4.4,noise=alls=6:allf=u")
npz=sys.argv[1]; L={k:v.astype(np.float32) for k,v in np.load(npz).items()}
print({k:(round(float(v.mean()),4),round(float(np.percentile(v[...,0],99.5)),3)) for k,v in L.items()})
for out,js in zip(sys.argv[2::2],sys.argv[3::2]):
    c=json.loads(js); g=c.pop("gains"); s=c.pop("signal",{}); e=c.pop("exposure",-1.5)
    ll.develop(L,g,e,out,s,**c)
    gr=out.replace(".png","_graded.png")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out,"-vf",GRADE,gr],check=True)
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",gr,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.uint8).reshape(-1,3).astype(float); l=a@[.2126,.7152,.0722]
    print(os.path.basename(out),"GRADED mean %.1f p90 %.0f p99 %.0f"%(l.mean(),np.percentile(l,90),np.percentile(l,99)))
