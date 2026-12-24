import numpy as np, sys, math
from PIL import Image, ImageDraw
S="$WORK/bsmt/"
T=dict(np.load(S+"teen_pts.npz"))
def basis(C,A):
    f=np.array(A,float)-C; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); return f,r,np.cross(r,f)
class Cam:
    def __init__(s,loc,aim,lens,sx=0,sy=0): s.C=np.array(loc,float); s.f,s.r,s.u=basis(s.C,aim); s.l=lens; s.sx,s.sy=sx,sy
    def p(s,X):
        d=np.atleast_2d(np.asarray(X,float))-s.C; z=d@s.f; z=np.where(z<.02,np.nan,z)
        return np.stack([.5-s.sx+(d@s.r)/z*s.l/36,.5+s.sy*16/9-(d@s.u)/z*s.l/20.25],1)
def rotz(P,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a); return P@np.array([[c,s,0],[-s,c,0],[0,0,1]])
def draw(cam,segs,teen=None,name="w.png",W=960,H=540):
    im=Image.new("RGB",(W,H),(18,20,24)); d=ImageDraw.Draw(im)
    for a,b,col in segs:
        L=np.linspace(0,1,24)[:,None]; P=cam.p(np.array(a)*(1-L)+np.array(b)*L)*[W,H]
        for i in range(23):
            if not np.isnan(P[i:i+2]).any(): d.line([tuple(P[i]),tuple(P[i+1])],fill=col)
    box=None
    if teen:
        loc,turn=teen
        for k,c in (("trousers",(90,110,140)),("shoes",(150,150,90)),("hoodie",(170,180,200)),("body",(230,120,120)),("hair",(230,170,60)),("phone",(255,60,60))):
            for n,P in T.items():
                if k in n:
                    q=cam.p(rotz(P,turn)+np.array(loc))
                    pb=[np.nanmin(q[:,0]),np.nanmin(q[:,1]),np.nanmax(q[:,0]),np.nanmax(q[:,1])]
                    box=pb if box is None else [min(box[0],pb[0]),min(box[1],pb[1]),max(box[2],pb[2]),max(box[3],pb[3])]
                    for x,y in (q*[W,H])[::3]:
                        if 0<=x<W and 0<=y<H: im.putpixel((int(x),int(y)),c)
    for x in (.252,.748): d.line([(x*W,0),(x*W,H)],fill=(120,40,120))
    im.save(S+name); return box
def rect(P): return [(P[i],P[(i+1)%len(P)]) for i in range(len(P))]
def boxsegs(x0,x1,y0,y1,z0,z1,col):
    V=[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
    return [(V[a],V[b],col) for a,b in((0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7))]
