import sys, json; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
from step_align import warpP, bg_mask, interior_for, P
A=json.load(open('dev/align.json'))
def dog(g,a,b): return np.abs(cv2.GaussianBlur(g,(0,0),a)-cv2.GaussianBlur(g,(0,0),b))
gp=cv2.cvtColor(np.clip(P,0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)
res={}
for f in DRAW[:-1]:
    a=A[str(f)]
    im=fr(f); I=interior_for(f,im); B=bg_mask(im,I)
    g=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY).astype(np.float32)
    w=warpP(gp,a['s'],a['tx'],a['ty'])
    ef=[dog(g,0.7,1.5)[B].mean(),dog(g,1.5,3)[B].mean()]
    best=None; tab=[]
    for sig in np.arange(0,10.01,0.25):
        wb=cv2.GaussianBlur(w,(0,0),sig) if sig>0 else w
        ep=[dog(wb,0.7,1.5)[B].mean(),dog(wb,1.5,3)[B].mean()]
        e=abs(np.log(ep[0]/ef[0]))+abs(np.log(ep[1]/ef[1]))
        tab.append((sig,ep))
        if best is None or e<best[0]: best=(e,sig,ep)
    res[f]=float(best[1])
    print(f,'frame dog %.2f %.2f'%tuple(ef),'plate0 %.2f %.2f'%tuple(tab[0][1]),'-> sigma %.2f (plate %.2f %.2f)'%(best[1],*best[2]),flush=True)
json.dump(res,open('dev/blur.json','w'))
