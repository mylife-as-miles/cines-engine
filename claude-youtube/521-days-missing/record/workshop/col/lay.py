"""What the camera tool has at single places: python lay.py STAGE CAM x,y x,y ..."""
import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam=sys.argv[1:3]; d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(d/f"color_{cam}.png")),cv2.COLOR_BGR2RGB)
dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,m,mv,back=b); q=D.seen; print("px",round(D.px,1),"layers",len(q["layers"]))
for a in sys.argv[3:]:
    x,y=[2*int(v) for v in a.split(",")]
    print(a,"own",round(1/q["W"][y,x],2),"second",round(float(b[1][y,x]),2),"start",round(float(b[2][y,x]),2),[(round(1/max(float(l[0][y,x]),1e-6),2) if l[0][y,x]>0 else None,int(l[2][y,x]),round(float(l[3][y,x]),1)) for l in q["layers"]])
