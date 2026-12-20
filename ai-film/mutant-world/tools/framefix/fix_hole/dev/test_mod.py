import sys; sys.path.insert(0,'/dev/shm/mw/lib'); sys.path.insert(0,'/dev/shm/mw/fix_hole'); sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np
import frames, subs
import importlib
import fix_hole
from common import fr
print('FRAMES',fix_hole.FRAMES)
V=frames.read(2172,29,threads=2)
for i,f in enumerate(range(2172,2201)):
    rgb=V[i]
    same_cache=np.array_equal(rgb,fr(f)) if f<=2225 else None
    out=fix_hole.apply(f,rgb)
    out2=fix_hole.apply(f,rgb.copy())
    det=np.array_equal(out,out2)
    if f not in fix_hole.FRAMES:
        print(f,'outside: identical',out is rgb or np.array_equal(out,rgb),'cache==read',same_cache); continue
    d=np.abs(out.astype(int)-rgb.astype(int)).sum(2)
    m=subs.mask(rgb) if frames.in_subtitle(f) else None
    subchg=int((d[m>0.5]>0).sum()) if m is not None else -1
    ys,xs=np.nonzero(d)
    print(f,'changed px',int((d>0).sum()),'bbox',(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None,'sub-text px changed',subchg,'in_sub',frames.in_subtitle(f),'det',det,'cache==read',same_cache)
