import numpy as np, sys, math
def cam_proj(loc, aim, lens, W=1280, H=720):
    loc=np.array(loc,float); aim=np.array(aim,float)
    f=aim-loc; f/=np.linalg.norm(f)
    up=np.array([0,0,1.0]); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f)
    def P(p):
        d=np.array(p,float)-loc
        x,y,z=d@r,d@u,d@f
        sx=lens/36.0*W
        return (W/2 + sx*x/z, H/2 - sx*y/z, z)
    return P
pts = {
 "phone": (0,0,0.008), "phone_tip+": (0.06,0.04,0.008), "phone_tip-": (-0.06,-0.04,0.008),
 "pool1_near": None,
 "headset_top": (1.2,0,0.235), "headset_base": (1.2,0,0.0),
 "handset": (2.38,-0.035,0.03), "base": (2.45,0.19,0.058),
 "laptop_top": (3.63,0,0.235), "laptop_base": (3.63,0,0.0), "laptop_front": (3.45,0,0.02),
 "pool4_far": (3.63,0.5,0), "pool2_far": (1.2,0.5,0),
}
def run(loc, aim, lens):
    P=cam_proj(loc,aim,lens)
    cam=np.array(loc[:2])
    print("cam",loc,aim,lens)
    for i,x in enumerate([0,1.2,2.4,3.6]):
        c=np.array([x,0.]); t=(cam-c)/np.linalg.norm(cam-c)
        near=c+t*0.5; far=c-t*0.5
        side=np.array([-t[1],t[0]])
        l=c+side*0.5; rr=c-side*0.5
        pc=P((x,0,0)); pn=P((*near,0)); pf=P((*far,0)); pl=P((*l,0)); pr=P((*rr,0))
        print(f" pool{i+1} c=({pc[0]:.0f},{pc[1]:.0f}) d={pc[2]:.2f} near=({pn[0]:.0f},{pn[1]:.0f}) far=({pf[0]:.0f},{pf[1]:.0f}) L/R x=({pl[0]:.0f},{pr[0]:.0f})")
    for k,p in pts.items():
        if p is None: continue
        q=P(p); print(f"  {k}: ({q[0]:.0f},{q[1]:.0f})")
    # horizon
    q=P((loc[0]+1000*(aim[0]-loc[0]),loc[1]+1000*(aim[1]-loc[1]),loc[2])); print(f"  horizon y={q[1]:.0f}")
for spec in sys.argv[1:]:
    v=[float(s) for s in spec.split(",")]
    run(v[0:3],v[3:6],v[6])
