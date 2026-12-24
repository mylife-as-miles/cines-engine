"""Mix saved layers again without a render: mix.py -- <npz> <out.png> <exposure> name=gain ... [s:name=gain ...]  (writes the graded picture)"""
import sys, re, subprocess
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np, call_room_layers as ly
a=sys.argv[sys.argv.index("--")+1:]; z=np.load(a[0]); L={k:z[k].astype(np.float32) for k in z.files}
g={},{}
for q in a[3:]:
    k,v=q.split("="); s=k.startswith("s:"); v=[float(x) for x in v.split(",")]; g[s][k[2:] if s else k]=v[0] if len(v)==1 else tuple(v)
raw=a[1].replace(".png","_raw.png"); ly.develop(L,g[0],float(a[2]),raw,signal=g[1])
GRADE=eval("("+re.search(r"^GRADE = \((.*?)\)\n",open(R+"scenes/shoot.py").read(),re.S|re.M).group(1)+")")
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",raw,"-vf",GRADE,a[1]],check=True)
h,w=next(iter(L.values())).shape[:2]
l=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",a[1],"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(h,w,3)@np.array([.2126,.7152,.0722])
print("GRADED mean %.1f p50 %.0f p90 %.0f p99 %.0f"%(l.mean(),*np.percentile(l,[50,90,99])))
