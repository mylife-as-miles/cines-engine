import numpy as np
S="$WORK/bsmt/"
D=np.load(S+"bl.npz"); P,N=D["P"],D["N"]; step=.0026
from wire import Cam
from PIL import Image
def shade(cam,L,name,W=960,H=540):
    img=np.full((H,W),.10); zb=np.full((H,W),1e9)
    f=P.reshape(-1,3); n=N.reshape(-1,3); v=cam.C-f; n=np.where((n*v).sum(1,keepdims=True)<0,-n,n)
    q=cam.p(f)*[W,H]; d=(f-cam.C)@cam.f; s=np.clip(n@L,0,1)*.9+.08
    o=np.argsort(-d); xi,yi=q[o,0],q[o,1]; r=max(1,int(np.ceil(step*cam.l/36*W/np.median(d)/2)))
    for dx in range(-r,r+1):
        for dy in range(-r,r+1):
            i,j=(xi+dx).astype(int),(yi+dy).astype(int); k=(i>=0)&(i<W)&(j>=0)&(j<H); img[j[k],i[k]]=s[o][k]
    Image.fromarray((np.clip(img,0,1)**.45*255).astype(np.uint8)).save(S+name)
Lr=np.array([.66,-.75,.5]); shade(Cam(D["ploc"],D["paim"],50),Lr/np.linalg.norm(Lr),"b_phone.png")
Lw=np.array([.8,-.9,1.7]); shade(Cam(D["wloc"],(-2.5,-1.0,.05),80),Lw/np.linalg.norm(Lw),"b_wall.png")
im=Image.new("L",(1930,540)); im.paste(Image.open(S+"b_phone.png"),(0,0)); im.paste(Image.open(S+"b_wall.png"),(970,0)); im.save(S+"b.png")
