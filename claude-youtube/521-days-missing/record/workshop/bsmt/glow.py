"""The light the lit phone adds to the wool, by distance from the phone's outline (cm): (state - dark) in the plates' own 2.2 light, as the graphic uses it."""
import sys, json, numpy as np; from PIL import Image
R="/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/basement_room/"
def plane(j,W,H,z=-.009):
    """per pixel: the point on the wool's plane in the display's own space"""
    f=j["lens_mm"]/j["sensor_mm"]*W; s=W/j["resolution"][0]; c={k:(v[0]*s,v[1]*s) for k,v in j["corners"].items()}; zz=j["depth_m"]
    P={k:np.array([(c[k][0]-W/2)/f*zz[k],(H/2-c[k][1])/f*zz[k],-zz[k]]) for k in c}; O=sum(P.values())/4; X=(P["top_right"]+P["bottom_right"]-P["top_left"]-P["bottom_left"])/2; Y=(P["top_left"]+P["top_right"]-P["bottom_left"]-P["bottom_right"])/2
    hs=(np.linalg.norm(X)/2,np.linalg.norm(Y)/2); X/=np.linalg.norm(X); Y=Y-X*(Y@X); Y/=np.linalg.norm(Y); M=np.stack([X,Y,np.cross(X,Y)],1); eye=-M.T@O
    x,y=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5); d=np.stack([(x-W/2)/f,(H/2-y)/f,-np.ones_like(x)],-1)@M; t=(z-eye[2])/d[...,2]; p=eye+d*t[...,None]; return p,hs
def report(a,b,j,name):
    A,B=(np.asarray(Image.open(v).convert("RGB")).astype(float)/255 for v in (a,b)); H,W=A.shape[:2]; p,hs=plane(j,W,H); q=np.abs(p[...,:2])-np.array(hs)-.0032+.011; d=np.hypot(np.maximum(q[...,0],0),np.maximum(q[...,1],0))+np.minimum(q.max(-1),0)-.011
    L=np.array([.2126,.7152,.0722]); l=(B**2.2-A**2.2); print(name,"dark wool / added light (rgb) / lit wool sRGB, by cm from the phone")
    for lo,hi in ((.3,.8),(1,2),(2,3),(3,4),(5,6),(7,8),(10,11),(13,14),(17,18),(22,23)):
        m=(d*100>lo)&(d*100<hi)
        if m.sum()>60: print("  %4.1f-%4.1f  %s   %s  %s  luma %3.0f -> %3.0f"%(lo,hi,(A[m]**2.2).mean(0).round(3),l[m].mean(0).round(3),(B[m].mean(0)*255).round(),(A[m]@L).mean()*255,(B[m]@L).mean()*255))
if __name__=="__main__":
    for s in ("signal","on"): report(R+"color_phone_dark_graded.png",R+f"color_phone_{s}_graded.png",json.load(open(R+"color_phone_dark.corners.json")),"phone_"+s)
