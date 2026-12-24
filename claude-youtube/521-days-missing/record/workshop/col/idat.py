"""Which tile is drawn at places of the frame, set by set: idat.py STAGE CAM u x,y ..."""
import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam,u=sys.argv[1],sys.argv[2],float(sys.argv[3]); d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(next(q for q in [d/f"color_{cam}.png",d/f"c2_{cam}.png",d/f"c1_{cam}.png"] if q.exists()))),cv2.COLOR_BGR2RGB)
rgb=rgb if rgb.shape[0]==z.shape[0]//2 else cv2.resize(rgb,(z.shape[1]//2,z.shape[0]//2),interpolation=cv2.INTER_CUBIC)
dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,m,mv,back=b); s=D.seen; W,H=D.t["base"].size
D.close=lambda fb,R=4: None
keep=dict(D.v)
for only in keep:
    D.v={only:keep[only]}; D.frame(u)
    a=np.frombuffer(D.front.read(components=4),np.uint8).reshape(H,W,4)[::-1]; w=np.frombuffer(D.front.read(components=1,attachment=1,dtype="f4"),np.float32).reshape(H,W)[::-1]
    print(only,"tiles",keep[only][1],"covered",round(float((w>0).mean()),3),[(q,tuple(int(v) for v in a[int(float(q.split(",")[1])*2),int(float(q.split(",")[0])*2)]),round(float(w[int(float(q.split(",")[1])*2),int(float(q.split(",")[0])*2)]*D.px),1)) for q in sys.argv[4:] if w[int(float(q.split(",")[1])*2),int(float(q.split(",")[0])*2)]>0])
