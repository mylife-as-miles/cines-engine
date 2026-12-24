import numpy as np, os
from itertools import product
Z=np.load(os.environ["S"]+"/lut.npz"); ax=Z["ax"]; P=Z["p"]; la=np.log2(np.maximum(ax,2**-9.4))
def fwd(c,ev=0):
    c=np.asarray(c,float)*2**ev; x=np.interp(np.log2(np.maximum(c,2**-9.4)),la,np.arange(len(la)))
    i=np.minimum(x.astype(int),len(la)-2); f=x-i; o=0
    for d in product((0,1),repeat=3): o=o+np.prod([f[k] if d[k] else 1-f[k] for k in range(3)])*P[i[0]+d[0],i[1]+d[1],i[2]+d[2]]
    return o
def inv(h,ev=0):
    t=np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
    from random import Random
    rs=np.random.RandomState(0); best=(1e9,None); x=np.array([-2.,-2.,-2.])
    s=3.0
    for k in range(4000):
        y=x+rs.normal(0,s,3) if best[1] is not None else x
        y=np.clip(y,-9,4.4); e=np.abs(fwd(2.0**y)-t).max()
        if e<best[0]: best=(e,y); x=y
        s=max(0.02,s*0.9985)
    return tuple(round(float(v),3) for v in 2.0**best[1]/2**ev), round(best[0],1)
