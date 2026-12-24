import numpy as np
from PIL import Image
D='$WORK/tables/'
n=41
def _load(f): return np.asarray(Image.open(D+f).convert('RGB')).astype(float)[::-1].reshape(n,n,n,3)
RAW,GR=_load('agx.png'),_load('agx_graded.png')
def look(rgb,ev=0.,T=GR):
    x=np.asarray(rgb,float)*2.0**ev
    t=np.clip((np.log2(np.maximum(x,2.0**-13))+13)/18*(n-1),0,n-1.001)
    i=t.astype(int); f=t-i; out=0
    for k in range(8):
        b=np.array([(k>>2)&1,(k>>1)&1,k&1]); w=np.prod(np.where(b,f,1-f),-1)
        j=i+b; out=out+w[...,None]*T[j[...,0],j[...,1],j[...,2]]
    return out
def luma(c): return np.asarray(c)@[.2126,.7152,.0722]
_g=2.0**np.linspace(-13,5,400); _gl=luma(look(np.stack([_g]*3,-1),0,RAW))
def inv_grey(l8,ev=0.): return np.interp(l8,_gl,_g)*2.0**-ev
