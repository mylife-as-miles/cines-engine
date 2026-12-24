import sys,numpy as np; sys.path.insert(0,sys.path[0]); from look import fwd
from PIL import Image
z=np.load(sys.argv[1]); o=sys.argv[2]
for n in z.files:
    im=fwd(np.clip(z[n],0,40)); h,w=im.shape[:2]
    yy,xx=np.mgrid[0:h,0:w]; r=np.hypot((xx-w/2),(yy-h/2))/np.hypot(w/2,h/2); v=np.cos(r*np.pi/5.6)**4; im=im*(v[...,None] if len(sys.argv)<4 else 1)
    l=im@np.array([.2126,.7152,.0722]); print(n,"mean %.0f p90 %.0f p99 %.0f"%(l.mean(),np.percentile(l,90),np.percentile(l,99)))
    Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((960,960*h//w),Image.LANCZOS).save(f"{o}_{n}.png")
