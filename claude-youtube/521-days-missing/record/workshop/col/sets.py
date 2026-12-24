"""sets.py STAGE CAM u x,y,size : the frame at u with single layers switched off"""
import sys,json,cv2,numpy as np
sys.path.insert(0,"tools"); import dolly
from pathlib import Path
S="$WORK/col/"
st,cam=sys.argv[1:3]; u=float(sys.argv[3]); x,y,n=map(int,sys.argv[4].split(","))
mv=json.load(open("design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(Path("out/stages")/st,cam); rgb=cv2.cvtColor(cv2.imread(f"out/stages/{st}/color_{cam}_graded.png"),cv2.COLOR_BGR2RGB)
d=dolly.Dolly(rgb,z,m,mv); keep=dict(d.v); out=[]
def shot(v,close=True):
    d.v=v; c=d.close
    if not close: d.close=lambda fb: None
    a=d.frame(u); d.close=c
    return cv2.resize(cv2.cvtColor(a[y:y+n,x:x+n],cv2.COLOR_RGB2BGR),(480,480),interpolation=cv2.INTER_NEAREST)
out=[shot(keep),shot(keep,False)]+[shot({k:v for k,v in keep.items() if k!=q}) for q in keep]
print(["all","no close"]+["no "+q for q in keep])
while len(out)%4: out.append(np.zeros_like(out[0]))
cv2.imwrite(S+"crop.jpg",np.vstack([np.hstack(out[i:i+4]) for i in range(0,len(out),4)]),[1,93])
