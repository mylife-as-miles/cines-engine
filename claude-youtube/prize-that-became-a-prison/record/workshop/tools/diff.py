import sys
from PIL import Image
import numpy as np
D='$WORK/rev5/all/f_%04d.jpg'
box=tuple(int(v) for v in sys.argv[1].split(',')); a0=int(sys.argv[2]); a1=int(sys.argv[3])
prev=None; out=[]
for f in range(a0,a1):
    a=np.asarray(Image.open(D%(f+1)).crop(box).convert('L')).astype(float)
    if prev is not None: out.append('%d:%.0f/%.1f'%(f,a.mean(),np.abs(a-prev).mean()))
    prev=a
for i in range(0,len(out),8): print('  '.join(out[i:i+8]))
