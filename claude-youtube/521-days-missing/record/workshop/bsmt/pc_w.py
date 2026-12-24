"""three ways to weave it, shaded with numpy alone: 2560 px wide frame, near the phone"""
import sys, math, numpy as np
sys.path.insert(0,"$WORK/bsmt/new")
import basement_room_close as bc
from PIL import Image
p=bc.PITCH; T=bc._table; W=bc.waves
def twill(s,t,A,B,k,lo,over):
    i,j=np.floor(s),np.floor(t); fu,fv=s-i-.5,t-j-.5
    fl=lambda q:np.clip(over*q,-1,1)*(1.5-.5*np.clip(over*q,-1,1)**2)
    cw=np.sqrt(np.maximum(1-(fu/T(i,1,lo,lo+.08))**2,0)); cf=np.sqrt(np.maximum(1-(fv/T(j,2,lo,lo+.08))**2,0))
    zw=A*fl(np.cos(.5*math.pi*(t-1+i))+.0)+B*cw*T(i,3,.9,1.08); zf=A*fl(np.cos(.5*math.pi*(s-3+j)))+B*cf*T(j,4,.9,1.08)
    d=np.clip(.5+.5*(zw-zf)/k,0,1); z=zf+(zw-zf)*d+k*d*(1-d); top=zw>zf
    return z*p, top, np.where(top,T(i,5,0,1),T(j+2000,5,0,1)), np.where(top,fu,fv), np.where(top,t,s)
def stair(s,t,B):
    # the phone frame's own pattern as relief: ridges that run on from warp to weft like steps
    s2,t2=s+.5,t+.5; i,j=np.floor(s2+.5),np.floor(t2+.5); w=.5+.5*np.cos(2*math.pi*s2); f=.5+.5*np.cos(2*math.pi*t2); q=np.sin((s2+t2)*math.pi/2); D=np.clip((q+.35)/.7,0,1); D=D*D*(3-2*D)
    top=D>.5; z=(w**.8*D*T(i,3,.86,1.1)+f**.8*(1-D)*T(j,4,.86,1.1)+.10*np.sin(math.pi*D)*np.maximum(w,f))*B
    return z*p, top, np.where(top,T(i,5,0,1),T(j+2000,5,0,1)), np.where(top,s2-i,t2-j), np.where(top,t,s)
def patch(fn,w=420,h=300):
    Y,X=np.mgrid[0:h,0:w]; sc=.318/2560; pit=math.radians(37)
    def Hm(a,b):
        u,v=bc.to_weave(a,b); du=.00042*W(u,v,41,.05)+.00010*W(u*9,v,42,.03); dv=.00042*W(u,v,43,.05)+.00010*W(u,v*9,44,.03); u,v=u-du,v-dv; r=fn(u/p,v/p)
        z=r[0]+.00005*np.cos(2*math.pi*(r[4]/1.3+r[3]*1.6))*(1-(r[3]*1.8)**2)+.00006*W(a,b,61,.0012,14)+.00004*W(a,b,62,.0005,14); return z,r
    a=(X-w/2)*sc-.09; b0=-(Y-h/2)*sc/math.sin(pit)+.0; b=b0.copy()
    for _ in range(6): b=b0+Hm(a,b)[0]/math.tan(pit)*.9
    z,r=Hm(a,b); e=.00006; N=np.stack([-(Hm(a+e,b)[0]-z)/e,-(Hm(a,b+e)[0]-z)/e,np.ones_like(z)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    L=np.array([-.66*1.28,.75*1.28,.82]); L/=np.linalg.norm(L); vis=np.ones_like(z)
    for s in (.0002,.0004,.0007,.0011,.0016,.0022,.003): vis=np.minimum(vis,np.clip(1-(Hm(a+L[0]*s,b+L[1]*s)[0]-(z+L[2]*s))/(.0001+.12*s),0,1))
    zz=(z-z.min())/(np.percentile(z,99)-z.min()); al=np.array([.5,.262,.058])*(.72+.5*r[2])[...,None]; k=np.clip((.7-zz)/.55,0,1)*.40; al=al*(1-k)[...,None]+np.array([.21,.11,.024])*k[...,None]
    n=W(a,b,71,.0009,16)*.12+W(a,b,72,.0004,16)*.10; al=al*(1+n)[...,None]
    rad=al/math.pi*((np.clip(N@L,0,1)*vis*2.4)[...,None]*np.array([.84,.93,.86])+.22*(.3+.7*zz)[...,None]*np.array([.8,.85,.7]))
    return rad
fns=[("A",lambda s,t:twill(s,t,.24,.34,.10,.52,1.35)),("B",lambda s,t:twill(s,t,.15,.34,.16,.54,2.2)),("C",lambda s,t:stair(s,t,.42))]
o=np.concatenate([patch(f) for _,f in fns],1); v=(o*1.12*.66/(o*1.12*.66+.19))**(1/1.35)*1.04
Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)).save("w3.png")
