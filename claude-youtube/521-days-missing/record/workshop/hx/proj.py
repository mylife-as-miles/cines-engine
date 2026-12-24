import numpy as np, sys
def proj(loc, aim, lens, shift, p, W=1.0):
    loc,aim,p=map(lambda a: np.array(a,float),(loc,aim,p))
    f=aim-loc; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
    d=p-loc; z=d@f; x=(d@r)/z*lens/36; y=(d@u)/z*lens/36 - shift
    return round(0.5+x,2), round(0.5 - y*16/9,2)
pts={"house_l":(-6,20,0),"ridge_l":(-6.35,16,4.6),"door":(-2,12,1.5),"house_r":(6,12,0),"A":(-4.8,2.35,1),"B":(4.6,-1.6,1),"Bf":(7,-1,1),"pole":(21,5.4,10)}
for cam in [((-27,-4.4,1.55),(2,9,1.3),35,0.04),((-26,-5.8,1.25),(2,9,1.25),35,0.1),((-24,-5.8,1.25),(3,8,1.25),32,0.1)]:
    print(cam, {k:proj(*cam,v) for k,v in pts.items()})
