import numpy as np, math
from PIL import Image, ImageDraw
exec(open('cam.py').read().split('TOP=0')[0])
W,H=2560,1440
d0=np.array([0,-0.438,0.752]); d0/=np.linalg.norm(d0)
res=[]
for turn in (-18,-15,-10):
  best=None
  for dist in np.arange(0.36,0.66,0.02):
    for ax in np.arange(-0.07,0.04,0.01):
      for ay in np.arange(-0.13,-0.02,0.01):
        A=np.array([ax,ay,0]); C=A+dist*d0
        p=mk(C,A,50); full=[p(q) for q in sheet(turn)]
        BR,BL=full[2],full[3]
        if not all((H-q[1])/H>=0.08 and q[0]/W>=0.03 and (W-q[0])/W>=0.03 for q in (BR,BL)): continue
        im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([tuple(q) for q in full],fill=1); f=np.asarray(im).mean()
        if best is None or f>best[0]: best=(round(f,3),round(dist,2),round(ax,3),round(ay,3),tuple(np.round(C,3)),[tuple(np.round(q)) for q in full])
  print(turn,best)
