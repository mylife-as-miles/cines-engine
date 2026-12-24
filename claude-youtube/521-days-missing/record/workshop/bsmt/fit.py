# solve the phone camera so the display's four corners match canyon_river.water_close's (its corners.json)
import json, numpy as np, math
from wire import basis
J=json.load(open("/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/canyon_river/final_water_close.corners.json"))
Q=np.array([J["corners"][k] for k in("top_left","top_right","bottom_right","bottom_left")])/[1280,720]
W,L=.069,.149
def corners(yaw): 
    c,s=math.cos(yaw),math.sin(yaw); R=np.array([[c,-s],[s,c]])
    return np.c_[(R@np.array([(-W/2,L/2),(W/2,L/2),(W/2,-L/2),(-W/2,-L/2)]).T).T,np.zeros(4)]
def proj(C,A,X,lens=50):
    f,r,u=basis(np.array(C),A); d=X-C; z=d@f
    return np.stack([.5+(d@r)/z*lens/36,.5-(d@u)/z*lens/20.25],1)
def rig(p):  # dist, elev, yaw ; camera on the +Y side of the phone, looking toward -Y
    D,el,yaw=p; C=np.array([0,math.cos(el),math.sin(el)])*D
    f=-C/D; up=np.array([0,0,1.])-f[2]*f; up/=np.linalg.norm(up)
    a=math.atan((.56-.5)*20.25/50); A=C+(math.cos(a)*f+math.sin(a)*up)*D
    return C,A,yaw
def err(p,c0):
    C,A,y=rig(p); P=proj(C,A,corners(y)); return ((P-P.mean(0)-(Q-c0))*[1920,1080]).ravel()
c0=Q.mean(0)
best=None
for y0 in np.radians([0,90,180,270]):
    p=np.array([1.0,math.radians(68),y0])
    for _ in range(60):
        e=err(p,c0); Jm=np.stack([(err(p+np.eye(3)[i]*1e-5,c0)-e)/1e-5 for i in range(3)],1)
        p=p-np.clip(np.linalg.lstsq(Jm,e,rcond=None)[0],-.2,.2)
    r=np.abs(err(p,c0)).max(); 
    if best is None or r<best[0]: best=(r,p)
r,p=best; C,A,y=rig(p); P=proj(C,A,corners(y))
print("max corner error px@1920",r,"D,el,yaw",p[0],math.degrees(p[1]),math.degrees(p[2])%360); print("C",C,"A",A); print((P*[1920,1080]).round(1)); print((Q*[1920,1080]).round(1)); print("centre",proj(C,A,np.zeros((1,3))))
