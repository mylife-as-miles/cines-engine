"""The frame as it is, and with every layer behind painted in its own colour (red, green, blue, pink = the second renders, over = yellow):
python tint.py STAGE CAM u x,y,size ... -> crop.jpg"""
import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam,u=sys.argv[1],sys.argv[2],float(sys.argv[3]); d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(next(q for q in [d/f"color_{cam}.png",d/f"c2_{cam}.png",d/f"c1_{cam}.png"] if q.exists()))),cv2.COLOR_BGR2RGB)
rgb=rgb if rgb.shape[0]==z.shape[0]//2 else cv2.resize(rgb,(z.shape[1]//2,z.shape[0]//2),interpolation=cv2.INTER_CUBIC); D=dolly.Dolly(rgb,z,m,mv,back=b); fr=[D.frame(u).copy()]; print(D.info)
n=sum(k.startswith("back") for k in D.t); size=D.t["base"].size
for i in range(n):
    c=(255,0,255) if i==n-1 and b is not None else ((255,0,0),(0,255,0),(0,120,255),(0,255,255))[i]
    D.t[f"back{i}"]=D.c.texture(size,4,np.full((size[1],size[0],4),c+(255,),np.uint8).tobytes())
import os
if os.environ.get("EDGES"):                                  # the soft edges too: edge = white, over = yellow
    for k,c in (("edge",(255,255,255)),("over",(255,230,0))): D.t[k]=D.c.texture(size,4,np.full((size[1],size[0],4),c+(255,),np.uint8).tobytes())
fr.append(D.frame(u).copy()); out=[]
for a in sys.argv[4:]:
    x,y,n=[int(v) for v in a.split(",")]; out.append(np.hstack([cv2.resize(f[y-n:y+n,x-n:x+n],(900,900),interpolation=cv2.INTER_NEAREST) for f in fr]))
cv2.imwrite("$WORK/col/crop.jpg",cv2.cvtColor(np.vstack(out),cv2.COLOR_RGB2BGR),[1,92])
