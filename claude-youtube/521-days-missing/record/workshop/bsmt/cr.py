import numpy as np, math
from cam import Cam
C=lambda az,d,h:(math.sin(math.radians(az))*d,-math.cos(math.radians(az))*d,h)
cams={"call":Cam(C(164,4.4,.95),(-0.42,-0.2,.93),35),"wide":Cam(C(165,5.5,.45),(-0.55,-.2,.80),27)}
def box(cx,cy,t,sx=.44,sy=.32,sz=.25):
    t=math.radians(t); return np.array([(cx+a*sx/2*math.cos(t)-b*sy/2*math.sin(t),cy+a*sx/2*math.sin(t)+b*sy/2*math.cos(t),z*sz) for a in(-1,1) for b in (-1,1) for z in (0,1)])
f=np.array((math.sin(math.radians(-46)),-math.cos(math.radians(-46))))
for at in ((-.93,-1.10,38),(-1.2,-.95,38),(-1.25,-.75,30),(-1.35,-.72,28),(-1.45,-.75,26),(-1.4,-.9,30)):
    s=f"{at}"
    d=math.hypot(at[0],at[1]); ang=math.degrees(math.acos((at[0]*f[0]+at[1]*f[1])/d))
    for n,c in cams.items():
        q=c.p(box(*at)); s+=f"  {n} x {q[:,0].min():.3f}-{q[:,0].max():.3f} y {q[:,1].min():.3f}-{q[:,1].max():.3f}"
    print(s,"dist %.2f off front %.0f"%(d,ang))
# shaft in the image at heights: bar of the moon's prism
a,e=math.radians(30),math.radians(38)
for z in (0,.12,.25,.5):
    for n,c in cams.items():
        o=[]
        for x,h in ((-1.95,1.8),(-1.15,1.8),(-1.15,2.28),(-1.95,2.28)):
            d=(h-z)/math.tan(e); o.append((x+d*math.sin(a),-2.15+d*math.cos(a),z))
        q=c.p(np.array(o)); print(z,n,"shaft x %.3f-%.3f y %.3f-%.3f"%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()))
