import numpy as np, math
from PIL import Image, ImageDraw
exec(open('cam.py').read().split('TOP=0')[0])
W,H=2560,1440
def evalcam(C,A,lens,turn):
    p=mk(C,A,lens)
    full=[p(q) for q in sheet(turn)]
    im=Image.new('L',(W,H)); ImageDraw.Draw(im).polygon([tuple(q) for q in full],fill=1); a=np.asarray(im)
    BR,BL=full[2],full[3]
    return a.mean(), full
best=[]
d0=np.array([0,-0.438,0.752]); d0/=np.linalg.norm(d0)
for turn in (-18,):
  for dist in np.arange(0.40,0.62,0.02):
    for ax in np.arange(-0.06,0.03,0.01):
      for ay in np.arange(-0.12,-0.03,0.01):
        A=np.array([ax,ay,0]); C=A+dist*d0
        fill,full=evalcam(C,A,50,turn)
        BR,BL=full[2],full[3]
        ok_foot = all(3*0+ (H-q[1])/H>=0.08 and q[0]/W>=0.03 and (W-q[0])/W>=0.03 for q in (BR,BL))
        if ok_foot and fill>=0.65:
            best.append((fill,dist,ax,ay,[tuple(np.round(q)) for q in full]))
best.sort(reverse=True)
for b in best[:8]: print(b)
print(len(best))
