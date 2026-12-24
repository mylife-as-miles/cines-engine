import sys; sys.path.insert(0,"/home/user/cines-engine/claude-youtube/521-days-missing/tools")
import footage as F, numpy as np
s=F.plan()["shots"][sys.argv[1]]; f=F.source_frames(s); first,Y,U,V=F.read(s,f[0],f[-1]); T=F.steady(s,first,Y,f)
r=[]
for k,i in enumerate(f):
    a,b,c,d=F.corners(T[i]@F.window(s,k)); r.append((a,b,c-a))
r=np.array(r); print("left",np.round(r[:,0]).astype(int).tolist()); print("top",np.round(r[:,1]).astype(int).tolist()); print("jerk",np.abs(np.diff(r[:,:2],2,axis=0)).max(1).round(1).tolist())
