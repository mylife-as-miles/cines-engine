import sys; sys.path.insert(0,"$WORK/bsmt/")
from pig import *
z=lambda a:np.zeros_like(a)
h,w,P=grid(-2.9,3.0,-2.1,3.0,1000,lambda a,b:np.stack([a,b,z(a)],1)); c=ev(mt.floor_concrete,P); png("pg_floor.png",c,h,w)
h,w,P=grid(-2.9,-1.9,-1.45,-0.75,800,lambda a,b:np.stack([a,b,z(a)],1)); c=ev(mt.floor_concrete,P); print("near phone",c.mean(0)); png("pg_near.png",c,h,w)
