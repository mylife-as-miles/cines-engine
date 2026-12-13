import sys, numpy as np
sys.path.insert(0, sys.path[0])
from common import *
from scipy.ndimage import binary_fill_holes, binary_closing, shift as ndshift, label
D=sys.argv[1]; src=sys.argv[2]; S2=97
A=np.load(f'{D}/A_all.npy',mmap_mode='r+'); FG=np.load(f'{D}/FG_all.npy',mmap_mode='r+')
mf=np.load(f'{D}/mf7.npy'); yy,xx=np.mgrid[0:H,0:W]
STN=(mf>0.3)&(xx>=345)&(xx<=952)
v=read_video(src)
def sil(t):
    a=(A[t-S2]>128)&~((xx>=1330)&(yy>=270)&(yy<=355))
    a=np.pad(a,1,mode='edge'); a=binary_fill_holes(binary_closing(a,structure=np.ones((15,15))))[1:-1,1:-1]
    lab,n=label(a)
    if not n: return a
    sz=np.bincount(lab.ravel()); sz[0]=0
    return lab==np.argmax(sz)
def front(t):
    s=sil(t); cols=np.nonzero(s.any(0))[0]; return cols.max()
fr={t:front(t) for t in range(110,134)}
print({t:int(fr[t]) for t in range(110,134,3)})
orig={t:sil(t) for t in range(112,132)}
for t in range(116,127):
    best=orig[t].copy(); est=np.zeros_like(best)
    for d in (-3,3):
        u=t+d; dx=fr[t]-fr[u]
        est|=ndshift(orig[u].astype(np.uint8),(0,dx),order=0,mode='constant',cval=0).astype(bool)
    s=orig[t]; has=s.any(0); top=np.where(has,np.argmax(s,axis=0),H)
    est&=(yy>=top[None,:])&(xx<=fr[t])
    extra=est&STN&~(A[t-S2]>128)
    n=extra.sum()
    if n:
        e=gaussian_filter(extra.astype(np.float32),1.5)
        a=A[t-S2].astype(np.float32)/255; anew=np.maximum(a,e)
        F=v[t].astype(np.float32); fg=FG[t-S2].astype(np.float32)
        # where the new opacity comes from the fill, the frame itself is the ship
        fgn=fg+(anew-a)[...,None]*F
        A[t-S2]=np.round(anew*255); FG[t-S2]=np.clip(fgn,0,255).round()
    print(t,'extra px',int(n))
A.flush(); FG.flush()
