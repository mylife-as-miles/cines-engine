import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
med=np.load('dev/med.npy')
Z=zone()
ex=np.load('dev/excl3.npz')
order=[2185,2183,2187,2181,2179,2177,2175,2189]
n=len(order)
G=np.zeros((n,1080,1920,3),np.float32)
for i,f in enumerate(order): G[i]=cv2.GaussianBlur(fr(f).astype(np.float32),(0,0),2.0)
M=np.stack([ex[str(f)]>0 for f in order])
Gm=G.copy(); Gm[M]=np.nan
cm=np.nanmedian(Gm,axis=0)   # consensus of clean samples
nclean=(~M).sum(0)
src=np.zeros((1080,1920),np.int16)
for i,f in enumerate(order):
    agree=(~M[i])&(np.abs(G[i]-cm).sum(2)<45)&(nclean>=2)
    single=(~M[i])&(nclean==1)
    ok=(agree|single)&(src==0)
    src[ok]=f
del G,Gm
acc=np.zeros((1080,1920,3),np.float32); wsum=np.zeros((1080,1920),np.float32)
for f in order:
    w=cv2.GaussianBlur((src==f).astype(np.float32),(0,0),1.5)
    acc+=fr(f).astype(np.float32)*w[...,None]; wsum+=w
plate=np.where(wsum[...,None]>1e-3,acc/np.maximum(wsum,1e-3)[...,None],0)
np.save('dev/plate4.npy',plate.astype(np.float32)); np.save('dev/src4.npy',src)
v=plate.copy(); v[src==0]=v[src==0]*0.5+np.array([0,255,0])*0.5
cv2.imwrite('dev/plate4.jpg',v[150:950,400:1500].astype(np.uint8)[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,92])
