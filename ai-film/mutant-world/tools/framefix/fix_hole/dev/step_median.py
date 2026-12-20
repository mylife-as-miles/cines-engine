import sys; sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2
from common import *
S=[2175,2177,2179,2181,2183,2185,2187]
stack=np.stack([fr(f) for f in S])
ints=np.stack([hole_interior(fr(f)) for f in S])
# median over frames where pixel is interior
st=stack.astype(np.float32); st[ints==0]=np.nan
med=np.nanmedian(st,axis=0)
valid=~np.isnan(med[...,0])
med[~valid]=0
np.save('dev/med.npy',med.astype(np.float32)); np.save('dev/medvalid.npy',valid)
cv2.imwrite('dev/med.jpg',cv2.resize(med[100:1000,350:1450].astype(np.uint8)[:,:,::-1],None,fx=0.8,fy=0.8,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,90])
