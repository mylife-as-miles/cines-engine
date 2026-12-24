"""What back() keeps of the second renders: python bk.py STAGE CAM x,y,size [n] -> crop.jpg (picture | kept second render | from which one)"""
import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam=sys.argv[1:3]; d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); bp,bz,bs=dolly.back(d,cam,z,mv); print("kept",round(float((bs>0).mean()),3),np.unique(bs)[:5])
rgb=cv2.cvtColor(cv2.imread(str(d/f"color_{cam}.png")),cv2.COLOR_BGR2RGB); out=[]
for a in sys.argv[3:]:
    x,y,n=[int(v) for v in a.split(",")]; q=np.s_[y-n:y+n,x-n:x+n]; Q=np.s_[2*(y-n):2*(y+n),2*(x-n):2*(x+n)]
    k=(bs[Q][::2,::2]>0)[...,None]; tag=np.zeros(k.shape[:2]+(3,),np.uint8); b=bs[Q][::2,::2]
    for i,v in enumerate(sorted(set(np.unique(bs))-{0.0})): tag[np.abs(b-v)<1e-6]=((255,120,40),(60,200,90),(80,120,255))[i%3]
    zz=np.clip(255*(1/np.maximum(z[Q][::2,::2],1e-3))*2.5,0,255).astype(np.uint8)
    out.append(np.hstack([cv2.resize(i,(620,620),interpolation=cv2.INTER_NEAREST) for i in (rgb[q],np.where(k,bp[q],0).astype(np.uint8),tag)]))
    print("depth in the middle",z[2*y,2*x],"behind",bz[2*y,2*x],"start",bs[2*y,2*x])
cv2.imwrite("$WORK/col/crop.jpg",cv2.cvtColor(np.vstack(out),cv2.COLOR_RGB2BGR),[1,90])
