# Stage 2: copies of the ship behind the original, then encode frames.
import sys, json, subprocess, numpy as np
sys.path.insert(0, sys.path[0])
from common import *
from scipy.ndimage import label, binary_dilation, binary_closing, binary_fill_holes, binary_erosion
from scipy.spatial import ConvexHull
from PIL import ImageDraw
D=sys.argv[1]; src=sys.argv[2]; out=sys.argv[3]; copies=json.loads(sys.argv[4]); preview=sys.argv[5] if len(sys.argv)>5 else ''
S2=97
A=np.load(f'{D}/A_all.npy',mmap_mode='r'); FG=np.load(f'{D}/FG_all.npy',mmap_mode='r'); BG=np.load(f'{D}/BG_all.npy',mmap_mode='r')
N=S2+len(A)
yy,xx=np.mgrid[0:H,0:W]
excl=((xx>=1335)&(yy>=275)&(yy<=350))|((xx>=980)&(xx<=1130)&(yy<292))
SRC0=108
shipm={}
for k in range(SRC0,N):
    ex=excl if not (125<=k<=172) else ((xx>=1335)&(yy>=275)&(yy<=350))
    a=(A[k-S2]>100)&~ex
    lab,n=label(a)
    if not n: continue
    sz=np.bincount(lab.ravel()); sz[0]=0
    if k>211:   # tiny late ship: the component nearest its last position
        cy,cx=np.nonzero(a)
        d=np.hypot(cx-1100,cy-300); 
        if d.min()>45: continue
        j=lab[cy[np.argmin(d)],cx[np.argmin(d)]]
    else: j=np.argmax(sz)
    shipm[k]=binary_dilation(lab==j,iterations=6)&~ex
def scaled(k,s,ox,oy):
    m=shipm[k].astype(np.float32)
    a=(A[k-S2].astype(np.float32)/255)*m
    f=FG[k-S2].astype(np.float32)*m[...,None]
    w,h=int(round(W*s)),int(round(H*s))
    fa=np.dstack([f,a*255]).astype(np.float32)
    # resize premultiplied colour and alpha together (antialiased)
    chans=[np.array(Image.fromarray(fa[...,c]).resize((w,h),Image.BOX)) for c in range(4)]
    small=np.dstack(chans)
    canvas=np.zeros((H,W,4),np.float32)
    x0,y0=int(round(ox)),int(round(oy))
    xs0,ys0=max(0,-x0),max(0,-y0); xd0,yd0=max(0,x0),max(0,y0)
    cw=min(w-xs0,W-xd0); ch=min(h-ys0,H-yd0)
    if cw>0 and ch>0: canvas[yd0:yd0+ch,xd0:xd0+cw]=small[ys0:ys0+ch,xs0:xs0+cw]
    return canvas[...,:3],canvas[...,3:]/255
order=sorted(copies,key=lambda c:c['s'])
r=10; DISK=((np.arange(-r,r+1)[:,None]**2+np.arange(-r,r+1)[None,:]**2)<=r*r)
def silhouette(t):
    a=A[t-S2]>128
    Kp=np.pad(a,1,mode='edge'); Kp=binary_closing(Kp,structure=DISK); Kp=binary_fill_holes(Kp)[1:-1,1:-1]
    lab,n=label(Kp)
    out=np.zeros((H,W),np.float32)
    if not n: return out[...,None]
    sz=np.bincount(lab.ravel()); sz[0]=0; j=np.argmax(sz)
    main=lab==j
    near=binary_dilation(main[::4,::4],iterations=15).repeat(4,0).repeat(4,1)[:H,:W]
    hit=np.unique(lab[near&(lab>0)]); parts=np.isin(lab,[q for q in hit if sz[q]>=1200])|main
    fg=FG[t-S2].astype(np.int16)
    warm=(fg[...,0]-fg[...,2]>80)&(fg.mean(2)>140)
    core=parts&~binary_dilation(warm,iterations=4)
    ys_,xs_=np.nonzero(core[::2,::2])
    sil=parts.copy()
    if len(xs_)>50:
        pts=np.c_[xs_*2,ys_*2]; hu=ConvexHull(pts)
        im=Image.new('L',(W,H),0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts[hu.vertices]],fill=255)
        hull=np.array(im)>127
        has=core.any(0); top=np.where(has,np.argmax(core,axis=0),H)
        hull&=(np.arange(H)[:,None]>=top[None,:]-2)
        sil|=binary_erosion(hull,iterations=2)
    return gaussian_filter(sil.astype(np.float32),1.5)[...,None]
v=read_video(src)
enc=None
if out!='-':
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-',
        '-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
prev={}
for t in range(len(v)):
    if t<S2: fr=v[t]
    else:
        comp=BG[t-S2].astype(np.float32)
        Sil=silhouette(t)
        for c in order:
            k=t-c['tau']
            if k in shipm:
                f,a=scaled(k,c['s'],c['ox'],c['oy'])
                f=f*(1-Sil); a=a*(1-Sil)
                comp=f+(1-a)*comp
        a=A[t-S2].astype(np.float32)[...,None]/255
        comp=FG[t-S2].astype(np.float32)+(1-a)*comp
        comp=Sil*v[t].astype(np.float32)+(1-Sil)*comp
        fr=np.clip(comp,0,255).round().astype(np.uint8)
    if enc: enc.stdin.write(fr.tobytes())
    if preview and t in (110,125,140,150,158,166,175,185,200,215,228,240): prev[t]=fr
if enc: enc.stdin.close(); enc.wait()
if preview:
    ks=sorted(prev); Sh=Image.new('RGB',(735*2,315*((len(ks)+1)//2)))
    for i,k in enumerate(ks): Sh.paste(Image.fromarray(prev[k]).resize((735,315)),((i%2)*735,(i//2)*315))
    Sh.save(preview,quality=90)
print('done')
