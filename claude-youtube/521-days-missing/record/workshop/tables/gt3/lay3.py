"""Quick layout of the new table: silhouettes of the figures, slab circles. No Blender."""
import numpy as np, sys, json, math
from PIL import Image, ImageDraw
H=0.40; RR=0.72; RS=0.99; RD=0.49
PROF=[(0.0,0.0),(0.246,0.0),(0.252,0.010),(0.252,0.058),(0.240,0.072),(0.222,0.078),(0.212,0.105),(0.192,0.20),(0.172,0.31),(0.153,0.42),(0.138,0.52),(0.131,0.590),(0.150,0.602),(0.160,0.615),(0.161,0.640),(0.150,0.655),(0.118,0.664),(0.112,0.684)]
HC,HR=0.822,0.178
def prof():
    p=list(PROF)
    f0=math.asin((0.684-HC)/HR)
    for i in range(0,17):
        f=f0+(math.pi/2-f0)*i/16; p.append((HR*math.cos(f),HC+HR*math.sin(f)))
    return np.array(p)*H
P=prof()
def polar(r,d,z=0): a=math.radians(d); return np.array([r*math.cos(a),r*math.sin(a),z])
def basis(loc,aim):
    f=np.array(aim)-np.array(loc); f=f/np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); return r,u,f
def draw(path,loc,aim,lens,figs,W=960,Hh=540,extra=(),shift=(0,0)):
    r,u,f=basis(loc,aim); s=lens/36*W; loc=np.array(loc,float)
    def pr(q):
        d=np.asarray(q,float)-loc; z=d@f
        return np.stack([W/2+s*(d@r)/np.maximum(z,1e-3)-shift[0]*W, Hh/2-s*(d@u)/np.maximum(z,1e-3)+shift[1]*W],-1),z
    im=Image.new('RGB',(W,Hh),(10,12,16)); dr=ImageDraw.Draw(im,'RGBA')
    t=np.radians(np.arange(0,361,1.0))
    for R,c in((RS,(60,66,72)),(RD,(20,120,130))):
        q=np.stack([R*np.cos(t),R*np.sin(t),0*t],-1); p,z=pr(q); ok=z>0.05
        pts=[tuple(x) for x,o in zip(p,ok) if o]
        if len(pts)>2: dr.polygon(pts,fill=(*c,255))
    L=[]
    for n,(xy,col,h) in figs.items():
        q=np.array([xy[0],xy[1],0.0]); d=q-loc; dist=d@f
        L.append((dist,n,q,col,h))
    out={}
    for dist,n,q,col,h in sorted(L,key=lambda a:-a[0]):
        if dist<0.05: continue
        side=np.cross(q-loc,[0,0,1]); side/=np.linalg.norm(side)
        k=h/H
        a=[q+side*rr*k+np.array([0,0,zz*k]) for rr,zz in P]; b=[q-side*rr*k+np.array([0,0,zz*k]) for rr,zz in P[::-1]]
        p,z=pr(np.array(a+b)); dr.polygon([tuple(x) for x in p],fill=(*col,235),outline=(0,0,0,255))
        dr.text(tuple(p[len(P)-1]),str(n),fill=(255,255,255))
        out[n]=(round(dist,2),[int(p[:,0].min()),int(p[:,1].min()),int(p[:,0].max()),int(p[:,1].max())])
    for seg in extra:
        p,z=pr(np.array(seg)); dr.line([tuple(x) for x in p],fill=(255,120,20,255),width=3)
    im.save(path); return out
COL={i:(96,100,106) for i in range(10)}; COL.update({4:(170,30,30),6:(150,100,60),7:(80,105,150)})
def ring(hide=(),move={}): return {i:((move[i] if i in move else polar(RR,36*i)[:2]),COL[i],H) for i in range(10) if i not in hide}
