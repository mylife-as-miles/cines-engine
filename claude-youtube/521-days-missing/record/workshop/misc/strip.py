import json, sys, subprocess, urllib.parse as up
from PIL import Image, ImageDraw
SP='$WORK'
name, mode, hash_, t0, t1, step, crop, bg = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), [int(v) for v in sys.argv[7].split(',')], (sys.argv[8] if len(sys.argv) > 8 else None)
ts=[]; t=t0
while t <= t1 + 1e-9: ts.append(round(t,4)); t += step
J=[dict(out=f"{SP}/tstrip/{name}_{i:03d}.jpg", mode=mode, t=t, hash=hash_, bg=bg) for i,t in enumerate(ts)]
json.dump(J, open(f"{SP}/tstrip/jobs.json","w"))
subprocess.run(['nice','-n','10','node',f'{SP}/type_stills.js','tools/type.html',f'{SP}/tstrip/jobs.json'],check=True,stdout=subprocess.DEVNULL)
x0,y0,x1,y1=crop; w=x1-x0; h=y1-y0; cols=min(8,len(J)); rows=(len(J)+cols-1)//cols
S=Image.new('RGB',(w*cols,(h+18)*rows),(20,20,24)); D=ImageDraw.Draw(S)
for i,j in enumerate(J):
    im=Image.open(j['out']).crop(crop); S.paste(im,((i%cols)*w,(i//cols)*(h+18))); D.text(((i%cols)*w+4,(i//cols)*(h+18)+h+3),f"{j['t']:.3f}",fill=(200,200,200))
S.save(f"{SP}/strip_{name}.jpg",quality=88)
import glob,os
for f in glob.glob(f"{SP}/tstrip/{name}_*.jpg"): os.remove(f)
print(f"{SP}/strip_{name}.jpg", S.size)
