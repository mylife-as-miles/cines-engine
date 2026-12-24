"""Developing kept light layers outside Blender (its AgX from lut.npy)."""
import numpy as np, subprocess, sys
from PIL import Image
S="$WORK/bsmt/"
sys.path[:0]=[S,"/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"]
from grade import GRADE
import basement_room_lit as lit
L=np.load(S+"lut.npy")
def view(lin,exposure=0.0):
    n=L.shape[0]; x=np.clip((np.log2(np.maximum(lin*2.0**exposure,2.0**-13))+13)/20*(n-1),0,n-1.0001); i=x.astype(int); f=x-i; out=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2]); out=out+w[...,None]*L[i[...,0]+a,i[...,1]+b,i[...,2]+c]
    return out
def blur3(a,s): return np.stack([lit.blur(a[...,k],s) for k in range(a.shape[-1])],-1)
def bloom(a,terms):
    k=a.shape[0]/1080; return sum(w*(blur3(a,s*k) if a.ndim==3 else lit.blur(a,s*k)) for s,w in terms)
def save(d,p):
    r=(np.random.default_rng(7).random((*d.shape[:2],1))-.5); Image.fromarray(np.clip(np.round(d*255+r),0,255).astype(np.uint8)).save(p)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_g.png")],check=True); g=np.asarray(Image.open(p.replace(".png","_g.png")).convert("RGB")).astype(float); l=g@[.2126,.7152,.0722]
    print(p.split("/")[-1],"graded mean %.1f p50 %.0f p90 %.0f p99 %.0f"%(l.mean(),*np.percentile(l,(50,90,99))))
if __name__=="__main__":
    z=np.load(S+"lut_test.npz"); e=np.abs(view(z["t"].astype(float))-z["d"]); print("table against Blender: worst %.4f, mean %.5f (of 1)"%(e.max(),e.mean()))
