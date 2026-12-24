"""rm2.py <layers dir> <width> <out prefix> <camera ...>: relay_void's cameras developed from kept layers with relay_void_mix as it is now (no Blender). DELIVER=1: scale up as shoot.py --deliver does.
   prints graded luma, and what the boxes given in BOX="x0,y0,x1,y1;..." (1920 px) hold"""
import sys,os,glob,math,subprocess,numpy as np
SP="$WORK"; R="/home/user/cines-engine/claude-youtube/521-days-missing"
sys.path.insert(0,SP+"/rvgr"); import dev
from PIL import Image
import relay_void_mix as mx
def cameras():
    s=open(R+"/scenes/stages/relay_void.py").read(); ns=dict(os=os,HERE=""); exec(s[s.index("SPACING = "):s.index("# what a frame's layers depend on")],ns); return ns["CAMERAS"]
CAM=cameras(); C={}
def load(d,frame,word,w):
    k=(frame,word)
    if k not in C:
        n=f"relay_void_{frame}{'_'+word if word else ''}_{w}_"; f=[p for p in glob.glob(f"{d}/{n}*.npz") if len(os.path.basename(p))==len(n)+14]; assert f,("no layers",n); C[k]=mx.kept(max(f,key=os.path.getmtime)); SM=float(os.environ.get('MISTBLUR','0')); C[k]['mist']=dev.ll.blur(C[k]['mist'],SM) if SM and 'mist' in C[k] else C[k].get('mist')
    return C[k]
def grade(p):
    g=p.replace(".png","_graded.png"); q=p
    if os.environ.get("DELIVER"):
        q=p.replace(".png","_big.png"); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf","scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0",q],check=True)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",q,"-vf",dev.GRADE,g],check=True)
    if q!=p: os.remove(q)
    return np.asarray(Image.open(g).convert("RGB")).astype(float)
def go(d,w,pre,cam):
    c=CAM[cam]; st=c["state"]; L=load(d,c["frame"],None,w); wd=None
    if c.get("word"): wd=st; W=load(d,c["frame"],wd,w); L=mx.stand(L,W)
    h=next(iter(L.values())).shape[0]; p=f"{pre}_{cam}.png"; mx.develop(L,c["frame"],st,wd,p,-1.5,mx.horizon(c,(int(w),h))); a=grade(p); l=a@[.2126,.7152,.0722]
    print("%-20s GRADED mean %.1f p90 %.0f p99 %.0f"%(cam,l.mean(),np.percentile(l,90),np.percentile(l,99)))
    for b in filter(None,os.environ.get("BOX","").split(";")):
        x0,y0,x1,y1=[int(float(v)*a.shape[1]/1920) for v in b.split(",")]; q=a[y0:y1,x0:x1].reshape(-1,3); print("    box",b,"rgb",q.mean(0).astype(int).tolist(),"luma %.0f"%(q.mean(0)@[.2126,.7152,.0722]))
    return a,L
if __name__=="__main__":
    d,w,pre=sys.argv[1:4]
    if os.environ.get("MEANS"):
        for f in sorted(glob.glob(f"{d}/relay_void_*_{w}_*.npz")): print(os.path.basename(f),{k:(round(float(v.mean()),4),round(float(np.percentile(v,99.5)),3)) for k,v in mx.kept(f).items()})
    for cam in sys.argv[4:]: go(d,w,pre,cam)
