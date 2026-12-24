"""one.py <what> <layers> <out.png> <frame,frame..>: only some frames of a clip, by swapping the writer."""
import sys, types, runpy, numpy as np, cv2, subprocess
P="/home/user/cines-engine/claude-youtube/521-days-missing/tools/photo_clips.py"
what,layers,out,fr=sys.argv[1:5]; n=sys.argv[5] if len(sys.argv)>5 else None
fr=[int(v) for v in fr.split(",")]
sys.path.insert(0,P.rsplit("/",1)[0]); import photo_clips as pc
g=pc.__dict__
W,H=1920,1080; got=[]
N=int(n or {"p1":120,"p3":72,"p4":78,"s1":84,"s2":96}[what])
class R:                                   # stands for range(n) in the clip loops: only the asked frames
    pass
real=range
g["range"]=lambda *a: (f for f in fr) if a==(N,) else real(*a)
class C:
    def add(self,d): got.append(d.copy())
g["clip"]=C()
a=types.SimpleNamespace(layers=layers,frames=N,fast=False,news="$WORK/footage/in2/d.mp4")
g[what](a,g["Curve"](layers+"/agx.npz"))
ims=[]
for d in got:
    raw=subprocess.run(["ffmpeg","-v","error","-f","rawvideo","-pix_fmt","rgb48le","-s","1920x1080","-i","-","-vf",g["grade"](),"-f","rawvideo","-pix_fmt","rgb24","-"],input=(np.clip(d,0,1)*65535+.5).astype("<u2").tobytes(),capture_output=True,check=True).stdout
    ims.append(np.frombuffer(raw,np.uint8).reshape(H,W,3)[...,::-1])
c=int(sys.argv[6]) if len(sys.argv)>6 else 1
rows=[np.hstack(ims[i:i+c]) for i in real(0,len(ims),c)]
cv2.imwrite(out,np.vstack(rows))
