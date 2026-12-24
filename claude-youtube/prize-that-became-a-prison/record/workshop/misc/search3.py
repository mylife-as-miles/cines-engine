import numpy as np, math
from PIL import Image, ImageDraw
exec(open('cam.py').read().split('TOP=0')[0])
W,H=2560,1440
d0=np.array([0,-0.438,0.752]); d0/=np.linalg.norm(d0)
turn=-18
for dist in (0.40,0.42,0.44,0.46):
  best=None
  for ax in np.arange(-0.07,0.04,0.005):
    for ay in np.arange(-0.13,-0.02,0.005):
        A=np.array([ax,ay,0]); C=A+dist*d0
        p=mk(C,A,50); full=[p(q) for q in sheet(turn)]
        BR,BL=full[2],full[3]
        m=min(min((H-q[1])/H for q in (BR,BL)), min(q[0]/W for q in (BR,BL))*8/5, min((W-q[0])/W for q in (BR,BL))*8/5)
        if m<0.08: continue
        im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([tuple(q) for q in full],fill=1); f=np.asarray(im).mean()
        if best is None or f>best[0]: best=(round(f,3),round(ax,3),round(ay,3),tuple(np.round(C,3)),[tuple(np.round(q)) for q in full])
  print(dist,best)
# px per mm at sheet centre for best dist .42
