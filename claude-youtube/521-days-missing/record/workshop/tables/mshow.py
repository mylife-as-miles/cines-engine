import sys; sys.path.insert(0,'$WORK/tables')
from sim import *
from PIL import ImageFilter
f,ev,o=sys.argv[1],float(sys.argv[2]),sys.argv[3]
a=np.load(f); print('linear mean',a.mean((0,1)).round(3)); b=np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.float32)).resize((960,540),Image.BICUBIC)) for c in range(3)],-1)
show(np.maximum(b,1e-4)*2**ev,o)
