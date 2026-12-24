"""Prototype: repaint a smeared set as a drawn speed-line backdrop (anime pan-blur convention).
3 flat gloomy tones whose borders are streaked along the camera's motion, plus sparse ruled ink lines."""
import sys, numpy as np, cv2
def direction(gray):
    g=cv2.resize(gray,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype(np.float32)
    gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=5); gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=5)
    jxx,jyy,jxy=(gx*gx).mean(),(gy*gy).mean(),(gx*gy).mean()
    th=0.5*np.arctan2(2*jxy,jxx-jyy)          # dominant gradient angle
    coh=np.sqrt((jxx-jyy)**2+4*jxy**2)/(jxx+jyy+1e-6)
    return th+np.pi/2, coh                       # streaks run across the gradient
def streak(img, ang, L, step=2.0):
    H,W=img.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    dx,dy=np.cos(ang)*step,np.sin(ang)*step; acc=np.zeros_like(img,np.float32); n=0
    for k in range(-L,L+1):
        acc+=cv2.remap(img,xx+k*dx,yy+k*dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); n+=1
    return acc/n
def paint(rgb, keep=None, seed=7):
    rng=np.random.default_rng(seed); H,W=rgb.shape[:2]
    f=rgb.astype(np.float32)/255
    small=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA)
    for _ in range(3): small=cv2.bilateralFilter(small,9,0.12,9)
    base=cv2.resize(cv2.GaussianBlur(small,(0,0),3),(W,H),interpolation=cv2.INTER_LINEAR)
    lab=cv2.cvtColor(base,cv2.COLOR_RGB2LAB); L=lab[...,0]/100
    ang,coh=direction(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY))
    # streak the luminance field itself plus long-grain noise so tone borders become speed streaks
    noise=rng.random((H//2,W//2)).astype(np.float32); noise=cv2.resize(noise,(W,H),interpolation=cv2.INTER_NEAREST)
    grain=streak(noise,ang,40,3.0); grain=(grain-grain.mean())/(grain.std()+1e-6)
    Ls=streak(L.astype(np.float32),ang,25,4.0)
    t=Ls+0.035*grain
    q1,q2=np.percentile(t,[38,72])
    tone=(t>q1).astype(np.int32)+(t>q2)
    # gloomy palette from the frame's own mean colour per tone, desaturated and pushed toward navy dusk
    out=np.zeros_like(f); navy=np.array([.10,.11,.20],np.float32)
    for k,(lv,mix) in enumerate(((0.16,.55),(0.34,.40),(0.55,.30))):
        m=tone==k; c=base[m].mean(0) if m.any() else navy
        c=c/(c.mean()+1e-6)*lv; c=c*(1-mix)+navy/navy.mean()*lv*mix
        out[m]=np.clip(c,0,1)
    # soft edge between tones (one-pixel antialias), then ink speed lines
    out=cv2.GaussianBlur(out,(0,0),0.8)
    seeds=(rng.random((H,W))>0.9993).astype(np.float32)
    lines=streak(seeds,ang,90,3.0); lines=lines/lines.max()
    ink=np.clip((lines-0.10)*6,0,1)[...,None]*(tone[...,None]<2)
    out=out*(1-0.85*ink)+np.array([.05,.04,.08],np.float32)*0.85*ink
    out=(np.clip(out,0,1)*255+.5).astype(np.uint8)
    if keep is not None: out[keep]=rgb[keep]
    return out, np.degrees(ang), coh
if __name__=='__main__':
    for f in sys.argv[1:]:
        im=cv2.cvtColor(cv2.imread(f'/dev/shm/mw/test/f_{int(f):04d}.png'),cv2.COLOR_BGR2RGB)
        o,a,c=paint(im); print(f,'angle',round(a,1),'coherence',round(float(c),2))
        cv2.imwrite(f'/dev/shm/mw/main/speed/s_{f}.jpg',cv2.cvtColor(np.vstack([im,o]),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
