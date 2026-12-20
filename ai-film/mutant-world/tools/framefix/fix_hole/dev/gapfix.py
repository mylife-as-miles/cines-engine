import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
from gap import gap_mask, nconv, k
def replace_gap(im,G,sky):
    p=im.astype(np.float32)
    G=cv2.morphologyEx(G.astype(np.uint8),cv2.MORPH_CLOSE,k(3))
    Gs=cv2.GaussianBlur(G.astype(np.float32),(0,0),4.0)>0.5
    al=cv2.GaussianBlur(Gs.astype(np.float32),(0,0),1.2)
    al=np.clip((al-0.15)/0.7,0,1)
    out=p*(1-al[...,None])+sky*al[...,None]
    return np.clip(out,0,255), al
def remove_specks(im,R,sky):
    p=im.astype(np.float32)
    a=cv2.GaussianBlur((cv2.dilate(R.astype(np.uint8),k(2))>0).astype(np.float32),(0,0),1.5)
    return np.clip(p*(1-a[...,None])+sky*a[...,None],0,255), a
def sky_model():
    acc=[];W=[]
    im=fr(2177); G=gap_mask(im); L,a,b=labsplit(im)
    Gi=cv2.erode(G.astype(np.uint8),k(4))>0
    Ls,_=nconv(L,Gi,12)
    clean=Gi&(L>Ls-6)
    clean=cv2.erode(clean.astype(np.uint8),k(2))>0
    s1,d1=nconv(im,clean,30); s2,d2=nconv(im,clean,90)
    w=np.clip(d1/0.15,0,1)[...,None]
    return s1*w+s2*(1-w)
ZONES=[[[150,0],[240,0],[240,70],[150,70]],[[320,10],[400,10],[412,125],[345,125]],[[385,140],[432,140],[432,200],[385,200]]]
def remnants(im,G):
    L,a,b=labsplit(im)
    Gi=cv2.erode(G.astype(np.uint8),k(4))>0
    med=np.median(L[Gi])
    Ls,_=nconv(L,Gi&(L>med-15),16)
    zn=np.zeros(G.shape,np.uint8)
    for zp in ZONES: cv2.fillPoly(zn,[np.array(zp,np.int32)],1)
    R=(G&(L<Ls-12)&(b<16)&(cv2.erode(G.astype(np.uint8),k(3))>0))|(G&(L<Ls-15)&(b<6))
    R&=zn>0
    n,lab,st,_=cv2.connectedComponentsWithStats(R.astype(np.uint8),connectivity=8)
    keep=np.zeros(n,bool); keep[1:]=st[1:,4]>=6; R=keep[lab]
    R=cv2.dilate(R.astype(np.uint8),k(2))>0
    R&=cv2.dilate(G.astype(np.uint8),k(1))>0
    return R
def local_sky(im,G,R):
    clean=cv2.erode((G&~(cv2.dilate(R.astype(np.uint8),k(3))>0)).astype(np.uint8),k(2))>0
    s1,d1=nconv(im,clean,6); s2,d2=nconv(im,clean,20)
    w=np.clip(d1/0.3,0,1)[...,None]
    return s1*w+s2*(1-w)
SKY=None
def fix(f,im):
    global SKY
    G=gap_mask(im)
    if f in (2175,2176):
        if SKY is None: SKY=sky_model()
        out,a=replace_gap(im,G,SKY)
        return out,a,G
    if f not in (2177,2178): return im.astype(np.float32),np.zeros(G.shape,np.float32),np.zeros(G.shape,bool)
    R=remnants(im,G)
    if R.sum()==0: return im.astype(np.float32),np.zeros(G.shape,np.float32),R
    out,a=remove_specks(im,R,local_sky(im,G,R))
    return out,a,R
if __name__=='__main__':
    rows=[]
    for f in [int(x) for x in sys.argv[1:]]:
        im=fr(f); out,a,R=fix(f,im)
        print(f,'changed px',int((np.abs(out-im).sum(2)>3).sum()))
        c=np.hstack([im[0:250,100:480],out[0:250,100:480]]).astype(np.uint8)[:,:,::-1]
        rows.append(cv2.resize(c,None,fx=1.2,fy=1.2,interpolation=cv2.INTER_CUBIC))
    cv2.imwrite('dev/v.jpg',np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
def zoom(f,x0,y0,x1,y1,sc,path):
    im=fr(f); out,a,R=fix(f,im)
    c=np.hstack([im[y0:y1,x0:x1],out[y0:y1,x0:x1]]).astype(np.uint8)[:,:,::-1]
    cv2.imwrite(path,cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST),[cv2.IMWRITE_JPEG_QUALITY,90])
