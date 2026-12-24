"""airtest.py STAGE CAM 'JSON air' frame,frame OUT.jpg : still frames of moving air on a finished picture (the shot's own camera from moves.json)"""
import sys,json,time,numpy as np,cv2
from pathlib import Path
R=Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0,str(R/"tools")); import air
st,cam,a,fr,out=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]),[int(x) for x in sys.argv[4].split(",")],sys.argv[5]
W,H=1920,1080; im=cv2.cvtColor(cv2.imread(str(R/f"out/stages/{st}/color_{cam}_graded.png")),cv2.COLOR_BGR2RGB); im=cv2.resize(im,(W,H)); src={"air":a,"depth":f"out/stages/{st}/{cam}.depth.json"}
import dolly; p=R/src["depth"]; z,meta=dolly.load(p.parent,cam) if p.exists() else (None,None); A=air.Air(a,W,H,None if z is None else z[::2,::2],meta,None,1.0,60); F=[]
for i in fr:
    t=time.time(); o=A.lay(im.astype(np.float32)/255,i); F.append((o*255).clip(0,255).astype(np.uint8)[...,::-1]); print(i,round(time.time()-t,2),"s",flush=True)
k=lambda f: cv2.resize(f,(960,540),interpolation=cv2.INTER_AREA)
crop=F[0][420:960,640:1600]
cv2.imwrite(out,np.vstack([np.hstack([k(f) for f in F[:2]]),np.hstack([crop,k(F[-1])])]),[1,90])
