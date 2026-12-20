import sys; sys.path.insert(0,'/dev/shm/mw/lib'); sys.path.insert(0,'/dev/shm/mw/fix_hole'); sys.path.insert(0,'/dev/shm/mw/fix_hole/dev')
import numpy as np, cv2, fix_hole
from common import fr
fs=[int(a) for a in sys.argv[1].split(',')]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); out=sys.argv[7]
rows=[]
for f in fs:
    im=fr(f); o=fix_hole.apply(f,im)
    t=np.hstack([im[y0:y1,x0:x1],o[y0:y1,x0:x1]])[:,:,::-1].copy()
    t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    cv2.putText(t,str(f),(5,22),cv2.FONT_HERSHEY_SIMPLEX,0.7,(255,255,255),2)
    rows.append(t)
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,90])
