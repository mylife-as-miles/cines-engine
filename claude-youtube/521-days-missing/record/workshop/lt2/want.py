"""want.py ev '#hex' ... : which linear scene colour gives this graded sRGB at this exposure?"""
import os, sys
sys.path.insert(0, os.environ["S"])
import numpy as np, lutq
from rose import grade
ev=float(sys.argv[1]); rs=np.random.RandomState(1)
for t in sys.argv[2:]:
    T=np.array([int(t.lstrip("#")[i:i+2],16) for i in (0,2,4)],float)
    c=np.log2(np.array([(T/255)**2.2*1.2])+1e-3); best=(1e9,None); s=1.6
    for k in range(7):
        X=(best[1] if best[1] is not None else c[0])+rs.normal(0,s,(260,3)); X=np.clip(X,-8.5,4.5)
        A=grade([lutq.fwd(2.0**x,ev) for x in X]); e=np.abs(A-T).max(1); i=int(e.argmin())
        if e[i]<best[0]: best=(e[i],X[i],A[i])
        s*=0.55
    print(t,T.astype(int),"<-",tuple(round(float(v),4) for v in 2.0**best[1]),"gives",best[2].astype(int),"off",int(best[0]),flush=True)
