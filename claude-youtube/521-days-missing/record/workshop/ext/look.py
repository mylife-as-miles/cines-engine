"""fwd(rgb linear, exposure) -> graded 8-bit; inv(target) -> scene linear at exposure 0"""
import numpy as np, os, sys, json
H=os.path.dirname(os.path.abspath(__file__))
z=np.load(H+"/lut.npz"); ax=z["ax"]; O=z["o"].astype(np.float32)
def idx(v):
    v=np.maximum(np.asarray(v,np.float32),0)
    return np.where(v<ax[1], v/ax[1], 1+(np.log2(np.maximum(v,ax[1]))+11)/(15.5)*(len(ax)-2))
def fwd(rgb,e=0.0):
    a=np.asarray(rgb,np.float32)*2.0**e
    f=np.clip(idx(a),0,len(ax)-1.001); i=f.astype(int); t=f-i
    out=0
    for d in range(8):
        k=[(d>>c)&1 for c in range(3)]
        w=1.0
        for c in range(3): w=w*(t[...,c] if k[c] else 1-t[...,c])
        out=out+w[...,None]*O[i[...,0]+k[0],i[...,1]+k[1],i[...,2]+k[2]]
    return out
def inv(t,reg=0.02):
    d=((O-np.array(t,np.float32))**2).sum(-1)
    k=np.unravel_index(np.argmin(d),d.shape); best=ax[list(k)]; bd=d[k]
    rng=np.random.default_rng(1); s=0.3
    for _ in range(40):
        c=best*2**rng.normal(0,s,(2000,3)); dd=((fwd(c)-np.array(t))**2).sum(-1); j=dd.argmin()
        if dd[j]<bd: best,bd=c[j],dd[j]
        s*=0.88
    return best,bd**.5
if __name__=="__main__":
    for a in sys.argv[1:]:
        h=a.lstrip("#"); t=[int(h[i:i+2],16) for i in (0,2,4)]
        b,e=inv(t); print(f"#{h} luma {np.dot(t,[.2126,.7152,.0722]):.0f} -> ({b[0]:.4f}, {b[1]:.4f}, {b[2]:.4f}) err {e:.1f}")
