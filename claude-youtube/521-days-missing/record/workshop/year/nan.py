import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, gl, shots_year as Y
W,H=960,540; g=gl.GL(W,H)
D={"v2-04-03":124,"v2-08-05":111,"v2-04-01":55,"v2-04-04":49}
for s in sys.argv[2:]:
    f=Y.make(s,g,D[s]/24); bad=[]
    for n in range(0,D[s],int(sys.argv[1])):
        a=f(n/24,1 if s!="v2-04-03" or n>42 else 2)["hdr"]; m=~np.isfinite(a).all(-1)
        if m.any(): y,x=np.nonzero(m); bad.append((n,int(m.sum()),int(x[0]),int(y[0])))
    print(s,"frames with non-finite pixels:",bad,flush=True)
