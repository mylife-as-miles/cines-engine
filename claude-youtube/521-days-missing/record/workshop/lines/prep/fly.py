# single pixels that stand out from all eight neighbours, in every still of 07-11
import glob,cv2,numpy as np
for f in sorted(glob.glob('out/gfx3/still_v2-07-11_*.png')):
    x=cv2.imread(f).astype(int).sum(-1)/3; k=np.ones((3,3),np.uint8); k[1,1]=0; m=cv2.dilate(x.astype(np.float32),k); d=x-m; ys,xs=np.nonzero(d>22); print(f.split('_')[-1],len(xs),[(int(a),int(b),int(d[b,a])) for a,b in list(zip(xs,ys))[:8]])
