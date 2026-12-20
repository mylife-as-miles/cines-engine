import sys, json, os; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
from step_align import warpP, bg_mask, interior_for
P=np.load('dev/plate_full.npy')
A=json.load(open('dev/align.json'))
SIG={2175:0,2176:0,2177:0,2178:0,2179:0,2181:0,2183:0,2185:0,2187:1.2,2189:1.8,2191:2.4,2193:3.0,2195:3.5}
KEYS=[2175,2177,2179,2181,2183,2185,2187,2189,2191,2193]
HOLD={2176:2175,2178:2177,2180:2179,2182:2181,2184:2183,2186:2185,2188:2187,2190:2189,2192:2191,2194:2193}
MANUAL={2177:[("ell",646,405,14,7,-15)],2178:[("ell",646,405,14,7,-15)]}
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
def cc_filter(m,amin):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
    keep=np.zeros(n,bool); keep[1:]=st[1:,cv2.CC_STAT_AREA]>=amin
    return keep[lab]
def reconstruct(seed,mask):
    # components of mask touching seed
    n,lab=cv2.connectedComponents(mask.astype(np.uint8),connectivity=8)
    hit=np.unique(lab[seed&mask]); keep=np.zeros(n,bool); keep[hit]=True; keep[0]=False
    return keep[lab]
def plate_for(f, a, sig):
    w=warpP(P,a['s'],a['tx'],a['ty'])
    if sig>0: w=cv2.GaussianBlur(w,(0,0),sig)
    return w
def color_match(im,w,B):
    out=w.copy(); x=w[B]; y=im[B].astype(np.float32)
    for c in range(3):
        xc,yc=x[:,c],y[:,c]
        # robust: two passes
        g,o=np.polyfit(xc,yc,1)
        r=np.abs(yc-(g*xc+o)); keep=r<np.percentile(r,70)
        g,o=np.polyfit(xc[keep],yc[keep],1)
        out[...,c]=w[...,c]*g+o
    return out
def masks_for(f, im, Pf, I):
    Lb,ab,bb=labsplit(cv2.GaussianBlur(im,(0,0),1.0))
    oilabs=(bb<8)&(Lb<50)
    ol,_,_=oil_local(im)
    Iclose=cv2.morphologyEx(I,cv2.MORPH_CLOSE,k(25))>0
    oil_any=cc_filter(oilabs|ol,15)
    # allowed region: interior, plus oil pixels that touch the rim inside the hole's overall shape
    allowed=(I>0)|(Iclose&(cv2.dilate(oil_any.astype(np.uint8),k(7))>0))
    Ic=cv2.erode(I,k(5))>0
    D=np.abs(cv2.GaussianBlur(im.astype(np.float32),(0,0),1.5)-cv2.GaussianBlur(Pf,(0,0),1.5)).sum(2)
    cand=(D>38)&Ic
    Ie=cv2.erode(I,k(15))>0
    seeds=(oil_any|(sky_dark(im)&Ie))&allowed
    seeds=cc_filter(seeds,15)
    Z=zone()>0
    seeds=seeds|(Z&(I>0))
    L=reconstruct(seeds,cand|seeds)
    L=L|cv2.dilate(seeds.astype(np.uint8),k(2)).astype(bool)
    # small dark specks left inside/next to removed oil: include them
    near=cv2.dilate(L.astype(np.uint8),k(20))>0
    Iall=(I>0)|(Iclose&~(cv2.dilate(rim_mask(im).astype(np.uint8)&(cv2.erode(Iclose.astype(np.uint8),k(8))==0),k(1))>0))
    dark=(Lb<45)&Iall&near&(D>38)
    n,lab,st,_=cv2.connectedComponentsWithStats(dark.astype(np.uint8),connectivity=8)
    small=np.zeros(n,bool); small[1:]=st[1:,cv2.CC_STAT_AREA]<600
    L=L|small[lab]
    L=cv2.morphologyEx(L.astype(np.uint8),cv2.MORPH_CLOSE,k(4))
    cnts,_=cv2.findContours(L,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    Lf=np.zeros_like(L); cv2.drawContours(Lf,cnts,-1,1,-1)
    L=cv2.dilate(Lf,k(5))
    allowed=allowed|(Iall&(cv2.dilate(small[lab].astype(np.uint8),k(3))>0))
    L=(L>0)&allowed
    return L.astype(np.uint8), D, cand, seeds, allowed
def residual_fill(im,Pc,L,I):
    ring=(cv2.dilate(L,k(14))>0)&(cv2.dilate(L,k(3))==0)&(cv2.erode(I,k(2))>0)
    r=(im.astype(np.float32)-Pc)*ring[...,None]
    rw=ring.astype(np.float32)
    out=np.zeros_like(Pc)
    n1=cv2.GaussianBlur(r,(0,0),10); d1=cv2.GaussianBlur(rw,(0,0),10)
    n2=cv2.GaussianBlur(r,(0,0),35); d2=cv2.GaussianBlur(rw,(0,0),35)
    c1=n1/np.maximum(d1,1e-4)[...,None]; c2=n2/np.maximum(d2,1e-5)[...,None]
    a=np.clip(d1/0.08,0,1)[...,None]
    corr=c1*a+c2*(1-a)
    corr=np.clip(corr,-40,40)
    return Pc+corr
def build_key(f):
    im=fr(f)
    I=interior_for(f,im)
    a=A[str(f)]; sig=SIG[f]
    Pf=plate_for(f,a,sig)
    B=bg_mask(im,I)
    Pc=color_match(im,Pf,B)
    L,D,cand,seeds,allowed=masks_for(f,im,Pc,I)
    if f in MANUAL:
        Mm=np.zeros(L.shape,np.uint8)
        for sh in MANUAL[f]:
            if sh[0]=='ell': cv2.ellipse(Mm,(sh[1],sh[2]),(sh[3],sh[4]),sh[5],0,360,1,-1)
        L=L|(Mm>0); allowed=allowed|(Mm>0)
    fill=residual_fill(im,Pc,L,I)
    alpha=cv2.GaussianBlur(L.astype(np.float32),(0,0),2.0)
    # keep alpha inside the (slightly dilated) interior, never on strong rim
    rim=rim_mask(im)
    alpha=alpha*(cv2.GaussianBlur((cv2.dilate(allowed.astype(np.uint8),k(1))>0).astype(np.float32),(0,0),1.0))
    return dict(I=I,L=L,alpha=np.clip(alpha,0,1),fill=np.clip(fill,0,255),D=D,cand=cand,seeds=seeds)
if __name__=='__main__':
    os.makedirs('dev/keys',exist_ok=True)
    for f in [int(x) for x in sys.argv[1:]] or KEYS:
        r=build_key(f)
        np.savez_compressed(f'dev/keys/{f}.npz',alpha=(r['alpha']*255).round().astype(np.uint8),fill=r['fill'].round().astype(np.uint8),L=r['L'])
        im=fr(f)
        out=(im*(1-r['alpha'][...,None])+r['fill']*r['alpha'][...,None]).round().astype(np.uint8)
        x0,y0,x1,y1=380,120,1440,1000
        ov=im.copy(); ov[r['L']>0]=(ov[r['L']>0]*0.4+np.array([0,255,0])*0.6).astype(np.uint8)
        ov[r['seeds']]=(255,0,255)
        t=[cv2.resize(z[y0:y1,x0:x1],(636,528),interpolation=cv2.INTER_AREA) for z in (im,ov,out)]
        s=np.hstack(t)[:,:,::-1].copy(); cv2.putText(s,str(f),(5,25),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,255,255),2)
        cv2.imwrite(f'dev/keys/diag_{f}.jpg',s,[cv2.IMWRITE_JPEG_QUALITY,88])
        cv2.imwrite(f'dev/keys/out_{f}.jpg',np.hstack([im[y0:y1,x0:x1],out[y0:y1,x0:x1]])[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
        print(f,'done',flush=True)
