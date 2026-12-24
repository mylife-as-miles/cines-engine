import numpy as np, math
from PIL import Image
from wire import Cam, S
D=np.load(S+"bl.npz"); P,N,at=D["P"],D["N"],D["at"]
def shade(cam,lights,W=960,H=540):
    img=np.full((H*W,),.07); f,n=P,N; v=cam.C-f; n=np.where((n*v).sum(1,keepdims=True)<0,-n,n); q=cam.p(f)*[W,H]; d=(f-cam.C)@cam.f; s=np.full(len(f),.05)
    for L,w in lights:
        t=np.asarray(L)-f; r=np.linalg.norm(t,axis=1); u=t/r[:,None]; m=f.mean(0)-L; m/=np.linalg.norm(m); a=np.cross(m,(0,0,1)); a/=np.linalg.norm(a); b=np.cross(a,m)
        i=(((-t)@a/((-t)@m)+.6)/1.2*1200).astype(int).clip(0,1199); j=(((-t)@b/((-t)@m)+.6)/1.2*1200).astype(int).clip(0,1199); k=i*1200+j; zb=np.full(1440000,1e9); np.minimum.at(zb,k,r); s+=w*np.clip((n*u).sum(1),0,1)*(r<=zb[k]+.006)
    o=np.argsort(-d); xi,yi=q[o,0].astype(int),q[o,1].astype(int)
    for dx in (0,1):
        for dy in (0,1):
            i,j=xi+dx,yi+dy; g=(i>=0)&(i<W)&(j>=0)&(j<H); img[(j*W+i)[g]]=s[o][g]
    return Image.fromarray((np.clip(img.reshape(H,W),0,1)**.5*255).astype(np.uint8))
e=math.radians(68.43128); back=np.array([0,math.cos(e),math.sin(e)]); f=-back; up=np.array([0,0,1])-f[2]*f; up/=np.linalg.norm(up); a=math.atan(.06*20.25/50); C=at+[0,0,.0075]+back*1.062; A=C+(f*math.cos(a)+up*math.sin(a))
d=np.array([.66,-.75,0]); d/=np.linalg.norm(d); key=at+d*1.30+[0,0,.75]
im=Image.new("L",(1930,540)); im.paste(shade(Cam(C,A,50),[(key,.9)]),(0,0)); im.paste(shade(Cam((-.35,1.0,.85),(-2.5,-1.02,.06),75),[((-1.3,-2.9,3.0),.8),(np.array((-1.45,-1.9,1.9)),.25)]),(970,0)); im.save(S+"b.png")
