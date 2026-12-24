import numpy as np, sys
from PIL import Image
# usage: shift.py prefix start end [x0 y0 x1 y1]
p,s,e=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
box=tuple(map(int,sys.argv[4:8])) if len(sys.argv)>4 else (0,0,1920,1080)
def load(n):
    a=np.asarray(Image.open(f'fbf/{p}_{n:04d}.jpg').convert('L').crop(box)).astype(float)
    a=a-a.mean(); 
    w=np.outer(np.hanning(a.shape[0]),np.hanning(a.shape[1]))
    return a*w
def pc(a,b):
    F=np.fft.fft2(a)*np.conj(np.fft.fft2(b)); F/=np.abs(F)+1e-9
    r=np.real(np.fft.ifft2(F)); i=np.unravel_index(np.argmax(r),r.shape)
    dy,dx=i
    # subpixel parabola
    def para(m1,c,p1): 
        d=(m1-2*c+p1); return 0 if d==0 else 0.5*(m1-p1)/d
    H,W=r.shape
    sy=para(r[(dy-1)%H,dx],r[dy,dx],r[(dy+1)%H,dx]); sx=para(r[dy,(dx-1)%W],r[dy,dx],r[dy,(dx+1)%W])
    dy=dy if dy<H/2 else dy-H; dx=dx if dx<W/2 else dx-W
    return dx+sx,dy+sy
prev=load(s); out=[]
for n in range(s+1,e+1):
    cur=load(n); dx,dy=pc(cur,prev); out.append(f"{n}:{dx:+.2f},{dy:+.2f}"); prev=cur
print(' '.join(out))
