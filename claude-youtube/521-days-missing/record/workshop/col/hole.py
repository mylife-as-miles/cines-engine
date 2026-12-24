"""Where a second render exists but is not used: python hole.py STAGE CAM x0,y0,x1,y1 -> crop.jpg, and values at some of those places"""
import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam=sys.argv[1:3]; d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(d/f"color_{cam}.png")),cv2.COLOR_BGR2RGB)
dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,m,mv,back=b); q=D.seen; x0,y0,x1,y1=[2*int(v) for v in sys.argv[3].split(",")]; Q=np.s_[y0:y1,x0:x1]
bs=b[2]; L=q["layers"]; W=q["W"]; no=(bs>0)&(W*bs>1)&(L[-1][2]==0); print("unused share here",round(float(no[Q].mean()),3))
tag=np.zeros((y1-y0,x1-x0,3),np.uint8); tag[L[-1][2][Q]>0]=(255,0,255); tag[no[Q]]=(255,255,0); tag[(W*bs<=1)[Q]]=(40,40,40)
g=cv2.resize(rgb,(rgb.shape[1]*2,rgb.shape[0]*2))[Q]
cv2.imwrite("$WORK/col/crop.jpg",cv2.cvtColor(np.hstack([g,tag]),cv2.COLOR_RGB2BGR),[1,92])
ys,xs=np.nonzero(no[Q]); k=np.linspace(0,len(ys)-1,12).astype(int) if len(ys) else []
for i in k:
    y,x=ys[i]+y0,xs[i]+x0
    print((x/2,y/2),"own",round(1/W[y,x],2),"second",round(float(b[1][y,x]),2),"start",round(float(bs[y,x]),2),[(round(1/max(float(l[0][y,x]),1e-6),2) if l[0][y,x]>0 else None,int(l[2][y,x]),round(float(l[3][y,x]),1)) for l in L])
