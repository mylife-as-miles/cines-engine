import numpy as np, sys, json
def cam(loc, aim, lens, W=1280, H=720):
    loc=np.array(loc,float); f=np.array(aim,float)-loc; f/=np.linalg.norm(f)
    r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f)
    fp=lens/36*W
    def P(p):
        d=np.array(p,float)-loc; z=d@f
        return (round(W/2+fp*(d@r)/z), round(H/2-fp*(d@u)/z))
    return P
def show(name, c, pts):
    P=cam(c["loc"],c["aim"],c["lens"])
    print("==",name, c)
    for k,p in pts.items():
        print(f"  {k:22s} {P(p)}")
