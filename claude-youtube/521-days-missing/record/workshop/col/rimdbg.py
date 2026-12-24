import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam=sys.argv[1:3]; d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(next(q for q in [d/f"color_{cam}.png",d/f"c2_{cam}.png",d/f"c1_{cam}.png"] if q.exists()))),cv2.COLOR_BGR2RGB)
rgb=rgb if rgb.shape[0]==z.shape[0]//2 else cv2.resize(rgb,(z.shape[1]//2,z.shape[0]//2),interpolation=cv2.INTER_CUBIC)
dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,m,mv,back=b); s=D.seen; W=s["W"]; y=int(sys.argv[3])
e=np.nonzero(np.abs(np.diff(W[y]))*D.px>3)[0]; print("edges at",e[:8],"px",D.px)
L=s["layers"]
for x0 in e[1:2]:
    for x in range(x0-4,x0+6): print(x,"W*px %.2f"%(W[y,x]*D.px),"base",s["base"][y,x].round().astype(int),"col",s["col"][y,x].round().astype(int),"cut",int(s["ch"][y,x]) if x<W.shape[1]-1 else "","layers",[(int(l[2][y,x]),"%.2f"%(l[0][y,x]*D.px),l[1][y,x].round().astype(int).tolist()) for l in L[-1:]])
