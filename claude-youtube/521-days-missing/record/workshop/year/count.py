import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import gl, shots_year as Y, numpy as np
g=gl.GL(64,36); rec=[]; g.frame=lambda draw,t,sub: rec.append(sub) or np.zeros((4,4,3))
for s,n in (("v2-04-03",124),("v2-04-01",55),("v2-04-04",49),("v2-08-05",111)):
    f=Y.make(s,g,n/24); rec.clear(); [f(i/24,4) for i in range(n)]
    print(s,n,"frames, moments in all",sum(rec),"average %.1f"%(sum(rec)/n)," steps:",[(k,rec.count(k)) for k in sorted(set(rec),reverse=True)])
