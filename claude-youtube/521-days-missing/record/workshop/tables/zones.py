import sys; sys.path.insert(0,'$WORK/tables')
from col import *
import colorsys
a=np.load(sys.argv[1]); ev=float(sys.argv[2]); H,W,_=a.shape
for z in sys.argv[3:]:
    k,x0,y0,x1,y1=z.split(','); x0,x1=[int(float(v)/960*W) for v in (x0,x1)]; y0,y1=[int(float(v)/540*H) for v in (y0,y1)]
    b=a[y0:y1,x0:x1].reshape(-1,3); m=b.mean(0); md=np.median(b,0); c=look(m,ev); h,s,v=colorsys.rgb_to_hsv(*(c/255)); cm=look(md,ev); print(f'{k:12s} lin {m.round(3)} rgb {c.round().astype(int)} hue {h*360:.0f} sat {s:.2f} luma {luma(c):.0f} | median rgb {cm.round().astype(int)}')
