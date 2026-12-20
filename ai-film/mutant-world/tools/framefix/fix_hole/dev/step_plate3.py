import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
med=np.load('dev/med.npy'); valid=np.load('dev/medvalid.npy')
Z=zone()
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
gmed=cv2.GaussianBlur(med,(0,0),1.5)
ZE=cv2.dilate(Z,k(90))
def darkthin(im):
    L,a,b=labsplit(cv2.GaussianBlur(im,(0,0),1.0))
    x8=np.clip(L*2.5,0,255).astype(np.uint8)
    s=cv2.resize(x8,None,fx=0.5,fy=0.5,interpolation=cv2.INTER_AREA)
    s=cv2.resize(cv2.medianBlur(s,21),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR).astype(np.float32)/2.5
    return (L-s)<-9
def cc_filter(m,amin):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
    keep=np.zeros(n,bool); keep[1:]=st[1:,cv2.CC_STAT_AREA]>=amin
    return keep[lab]
masks={}
order=[2185,2183,2187,2181,2179,2177,2175,2189]
for f in order:
    im=fr(f); I=hole_interior(im)
    ol,_,_=oil_local(im)
    d=np.abs(cv2.GaussianBlur(im.astype(np.float32),(0,0),1.5)-gmed).sum(2)
    sky=np.zeros_like(Z,bool); sky[:505]=True
    E=oil_lab(im)|ol|sky_dark(im)|(darkthin(im)&sky)|((d>70)&(ZE==0))
    E=cc_filter(E,40)
    E=cv2.morphologyEx(E.astype(np.uint8),cv2.MORPH_CLOSE,k(5))
    E=cv2.dilate(E,k(8))
    E=E|(Z>0)|(cv2.erode(I,k(5))==0)
    masks[f]=E.astype(np.uint8)
np.savez_compressed('dev/excl3.npz',**{str(f):m for f,m in masks.items()})
plate=np.zeros((1080,1920,3),np.float32); filled=np.zeros((1080,1920),np.float32); src=np.zeros((1080,1920),np.int16)
for f in order:
    ok=(masks[f]==0)&(filled<0.5)
    src[ok]=f
    filled[ok]=1
sel=src.copy()
# soft seams: per-source weights blurred slightly
acc=np.zeros_like(plate); wsum=np.zeros((1080,1920),np.float32)
for f in order:
    w=cv2.GaussianBlur((sel==f).astype(np.float32),(0,0),1.5)
    acc+=fr(f).astype(np.float32)*w[...,None]; wsum+=w
plate=np.where(wsum[...,None]>1e-3,acc/np.maximum(wsum,1e-3)[...,None],med)
np.save('dev/plate3.npy',plate.astype(np.float32)); np.save('dev/src3.npy',src)
v=plate.copy(); v[src==0]=v[src==0]*0.5+np.array([0,255,0])*0.5
cv2.imwrite('dev/plate3.jpg',v[150:950,400:1500].astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
pal=np.array([[0,0,0]]+[[int(c) for c in np.random.RandomState(i).randint(60,255,3)] for i in range(1,len(order)+1)],np.uint8)
idx=np.zeros_like(src,np.int32)
for i,f in enumerate(order): idx[src==f]=i+1
sv=pal[idx]
for i,f in enumerate(order): cv2.putText(sv,str(f),(420,180+30*i),cv2.FONT_HERSHEY_SIMPLEX,0.8,[int(c) for c in pal[i+1]],2)
cv2.imwrite('dev/src3.jpg',cv2.resize(sv[150:950,400:1500],None,fx=0.6,fy=0.6,interpolation=cv2.INTER_NEAREST),[cv2.IMWRITE_JPEG_QUALITY,85])
