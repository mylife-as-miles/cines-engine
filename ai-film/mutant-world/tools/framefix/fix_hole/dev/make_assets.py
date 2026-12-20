import sys, json, os; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
os.chdir('/dev/shm/mw/fix_hole')
import numpy as np, cv2
from common import fr
import gapfix
KEYS=[2175,2176,2177,2178,2179,2181,2183,2185,2187,2189,2191,2193,2195]
HOLD={2180:2179,2182:2181,2184:2183,2186:2185,2188:2187,2190:2189,2192:2191,2194:2193,2196:2195}
idx={}
for f in KEYS:
    d=np.load(f'dev/keys/{f}.npz')
    A=d['alpha'].astype(np.float32)/255; F=d['fill'].astype(np.float32)
    if f in (2175,2176,2177,2178):
        im=fr(f); gout,ga,_=gapfix.fix(f,im)
        ga=np.asarray(ga,np.float32)
        # gap fill colour where ga>0: recover sky colour from out=p*(1-a)+sky*a
        assert (A[ga>0.002]<0.002).all(), 'gap and hole overlap'
        gsky=np.where(ga[...,None]>1e-3,(gout-im*(1-ga[...,None]))/np.maximum(ga,1e-3)[...,None],0)
        F=np.where(ga[...,None]>1e-3,gsky,F); A=np.maximum(A,ga)
    A8=np.clip(np.round(A*255),0,255).astype(np.uint8)
    ys,xs=np.nonzero(A8)
    x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    F8=np.clip(np.round(F),0,255).astype(np.uint8)
    F8[A8==0]=0
    rgba=np.dstack([F8[y0:y1,x0:x1][:,:,::-1],A8[y0:y1,x0:x1]])
    name=f'patch_{f}.png'
    cv2.imwrite('assets/'+name,rgba,[cv2.IMWRITE_PNG_COMPRESSION,9])
    idx[str(f)]=dict(file=name,x=int(x0),y=int(y0))
    print(f,'bbox',x0,y0,x1,y1,'px',int((A8>0).sum()),flush=True)
for h,k in HOLD.items(): idx[str(h)]=dict(idx[str(k)])
json.dump(dict(sorted(idx.items())),open('assets/index.json','w'),indent=1)
