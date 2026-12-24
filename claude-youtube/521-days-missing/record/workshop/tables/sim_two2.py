from sim import *
from PIL import ImageFilter
lin=np.load(S+'two_lin.npy')
rows=open(S+'two_mask.txt').read().split('\n'); mk=np.array([[c=='1' for c in r] for r in rows]).astype(np.uint8)*255
mk=np.asarray(Image.fromarray(mk).resize((960,540),Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))).astype(float)/255
cam=np.array([-.393,-.644,.84]); D=np.array([.497,.855,-.148]); D/=np.linalg.norm(D)
r=np.cross(D,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,D)
yy,xx=np.mgrid[0:540,0:960]; k=36/60
ray=D+((xx+.5)/960-.5)[...,None]*k*r-((yy+.5)-270)[...,None]/960*k*u
d=np.array([D[0],D[1],0]); d/=np.linalg.norm(d); t=2.9/(ray@d); p=cam+ray*t[...,None]
at=np.array([cam[0],cam[1],0])+d*2.9
print('wall z in frame',p[0,480,2].round(2),p[165,480,2].round(2),'x',((p[80]-at)@r)[[0,-1]].round(2))
rad=np.zeros(p.shape)
for x,z,rgb,w in ((-.27,.80,(.26,.44,1.),140.),(.66,.82,(.28,.86,1.),74.)):
    T=at+r*x+np.array([0,0,z]); L=T-d*1.25+r*np.copysign(.35,x)+np.array([0,0,1.05]); ax=T-L; ax/=np.linalg.norm(ax)
    q=L-p; R=np.linalg.norm(q,axis=-1); l=q/R[...,None]; ca=-(l@ax); ch=np.cos(np.radians(33)); tt=np.clip((ca-ch)/(1-ch),0,1); s=tt*tt*(3-2*tt)
    rad+=(w*s/(4*np.pi*R*R)*np.clip(-(l@d),0,1))[...,None]*np.array(rgb)*np.array([.055,.115,.130])/np.pi
ev=2**-.85
f=2**.65
a=show(lin*f+mk[...,None]*rad*ev,S+'sim_d.png')
print('bg colour row 60',a[60,::160].astype(int).tolist())
