import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam,y,x0,x1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(next(q for q in [d/f"color_{cam}.png",d/f"c2_{cam}.png",d/f"c1_{cam}.png"] if q.exists()))),cv2.COLOR_BGR2RGB)
rgb=rgb if rgb.shape[0]==z.shape[0]//2 else cv2.resize(rgb,(z.shape[1]//2,z.shape[0]//2),interpolation=cv2.INTER_CUBIC)
dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,m,mv,back=b); s=D.seen; px=D.px; print("px",px,D.info)
for x in range(x0,x1,int(sys.argv[6]) if len(sys.argv)>6 else 1):
    print(x,"W*px %7.2f"%(s["W"][y,x]*px),"cut",int(s["ch"][y,x]),"away %.1f sig %.2f fi %.2f fo %.2f wf*px %7.2f wo*px %7.2f a %.2f"%tuple(float(v) for v in (s["away"][y,x],s["sig"][y,x],s["fi"][y,x],s["fo"][y,x],s["wf"][y,x]*px,s["wo"][y,x]*px,s["alpha"][y,x])),"base",s["base"][y,x].round().astype(int),"Ff",s["Ff"][y,x].round().astype(int),"col",s["col"][y,x].round().astype(int))
