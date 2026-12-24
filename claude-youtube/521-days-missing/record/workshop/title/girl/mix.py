"""mix.py -- <layers.npz> <out stem> <jobs.json>: develop kept layers again, no render, graded like the plates."""
import bpy, sys, json, os, re, subprocess
R="/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path[:0]=[R+"/scenes/stages",R+"/scenes",R+"/tools","/home/user/cines-engine/claude-youtube/noir-kit"]
import numpy as np
import light_layers as ll
src=open(R+"/scenes/shoot.py").read(); m=re.search(r"GRADE = \((.*?)\)\nCOLD",src,re.S).group(1)
GRADE=eval("("+m+")")
a=sys.argv[sys.argv.index("--")+1:]
with np.load(a[0]) as z: L={n:z[n].astype(np.float32) for n in z.files}
jobs=json.load(open(a[2]))
for k,j in jobs.items():
    p=f"{a[1]}_{k}.png"
    kw={}
    if "glow" in j: kw["glow"]=[tuple(g) for g in j["glow"]]
    ll.develop(L,{n:(tuple(v) if isinstance(v,list) else v) for n,v in j["mix"].items()},j.get("exposure",-1.5),p,signal=j.get("signal"),**kw)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_graded.png")],check=True); os.remove(p)
