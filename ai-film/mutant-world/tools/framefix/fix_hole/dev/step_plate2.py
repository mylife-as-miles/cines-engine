import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
med=np.load('dev/med.npy'); valid=np.load('dev/medvalid.npy')
Z=zone()
order=[2183,2185,2181,2187,2179,2177,2175]
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
gmed=cv2.GaussianBlur(med,(0,0),1.5)
plate=med.copy(); cnt=np.zeros(Z.shape,np.float32)
src=np.full(Z.shape,-1,np.int16)
for f in order[::-1]:
    im=fr(f); I=hole_interior(im)
    Ie=cv2.erode(I,k(6))
    d=np.abs(cv2.GaussianBlur(im.astype(np.float32),(0,0),1.5)-gmed).sum(2)
    ol,_,_=oil_local(im)
    E=(oil_lab(im)|ol|sky_dark(im)|(d>60)|(Z>0)|(Ie==0)).astype(np.uint8)
    E=cv2.morphologyEx(E,cv2.MORPH_OPEN,k(1))
    E=cv2.dilate(E,k(7))
    w=cv2.GaussianBlur((1-E).astype(np.float32),(0,0),3)*(1-cv2.dilate(E,k(2)))
    w=np.clip(w*1.5,0,1)
    plate=plate*(1-w[...,None])+im.astype(np.float32)*w[...,None]
    cnt+=(w>0.5)
    src[w>0.5]=f-2170
np.save('dev/plate2.npy',plate.astype(np.float32)); np.save('dev/cnt2.npy',cnt)
v=plate.copy(); v[cnt==0]=v[cnt==0]*0.5+np.array([0,255,0])*0.5
crop=v[150:950,400:1500].astype(np.uint8)[:,:,::-1].copy()
for x in range(0,1100,50): crop[:,x]=(crop[:,x]*0.6).astype(np.uint8)
for y in range(0,800,50): crop[y,:]=(crop[y,:]*0.6).astype(np.uint8)
cv2.imwrite('dev/plate2.jpg',crop,[cv2.IMWRITE_JPEG_QUALITY,92])
