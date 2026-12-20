import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
med=np.load('dev/med.npy'); valid=np.load('dev/medvalid.npy')
Z=zone()
order=[2183,2185,2181,2187,2179,2177,2175]   # highest priority first
k=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
gmed=cv2.GaussianBlur(med,(0,0),1.5)
plate=med.copy(); cover=valid.astype(np.float32)*(1-Z)
layers={}
for f in order[::-1]:
    im=fr(f); I=hole_interior(im)
    Ie=cv2.erode(I,k(6))
    d=np.abs(cv2.GaussianBlur(im.astype(np.float32),(0,0),1.5)-gmed).sum(2)
    E=(oil_lab(im)|(d>45)|(Z>0)|(Ie==0)).astype(np.uint8)
    E=cv2.morphologyEx(E,cv2.MORPH_OPEN,k(1))
    E=cv2.dilate(E,k(6))
    w=cv2.GaussianBlur((1-E).astype(np.float32),(0,0),3)*(1-cv2.dilate(E,k(2)))
    w=np.clip(w*1.5,0,1)
    plate=plate*(1-w[...,None])+im.astype(np.float32)*w[...,None]
    cover=np.maximum(cover,w)
    layers[f]=w
np.save('dev/plate1.npy',plate.astype(np.float32)); np.save('dev/cover1.npy',cover)
v=plate.copy(); v[Z>0]=v[Z>0]*0.3+np.array([0,255,0])*0.7
cv2.imwrite('dev/plate1.jpg',v[150:950,400:1500].astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
# which source per pixel visual
