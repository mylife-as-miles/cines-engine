import numpy as np
from PIL import Image
R='/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/frames/raw/'
def L(p):
    a=np.asarray(Image.open(p).convert('RGB')).astype(float)
    return 0.2126*a[...,0]+0.7152*a[...,1]+0.0722*a[...,2]
m=L(R+'inspection_room/match.png'); v=L(R+'void_stage/bags.png')
def grad(x):
    gx=np.zeros_like(x); gy=np.zeros_like(x)
    gx[:,1:-1]=x[:,2:]-x[:,:-2]; gy[1:-1]=x[2:]-x[:-2]; return np.hypot(gx,gy)
gm,gv=grad(m),grad(v)
def pc(a,b):
    a=a-a.mean(); b=b-b.mean()
    h=1.0
    A=np.fft.fft2(a*h); B=np.fft.fft2(b*h)
    Rr=A*np.conj(B); Rr/=np.abs(Rr)+1e-9
    r=np.real(np.fft.ifft2(Rr)); iy,ix=np.unravel_index(np.argmax(r),r.shape)
    if iy>a.shape[0]//2: iy-=a.shape[0]
    if ix>a.shape[1]//2: ix-=a.shape[1]
    return (ix,iy), r.max()
for nm,(x0,x1,y0,y1) in {'suitcase':(400,600,200,510),'duffel':(590,970,360,540),'handle':(440,530,205,260)}.items():
    print(nm, pc(gm[y0:y1,x0:x1], gv[y0:y1,x0:x1]))
print('raw case pocket match/void', np.median(m[320:440,470:580]), np.median(v[320:440,470:580]))
