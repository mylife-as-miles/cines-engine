"""edge.py STAGE CAM x,y,size : what the camera tool makes of one spot (picture pixels): picture, cover, rim, depth, alpha inside, alpha outside"""
import sys,json,cv2,numpy as np
sys.path.insert(0,"tools"); import dolly
from pathlib import Path
S="$WORK/col/"
st,cam=sys.argv[1:3]; x,y,n=map(int,sys.argv[3].split(","))
mv=json.load(open("design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(Path("out/stages")/st,cam); rgb=cv2.cvtColor(cv2.imread(f"out/stages/{st}/color_{cam}_graded.png"),cv2.COLOR_BGR2RGB)
src=open("tools/dolly.py").read().replace("s.seen = dict(W=W,","s.seen = dict(fi=fi, fo=fo, inn=inn, out=out, alpha=alpha, band=band, near=near, fr=fr, some=some, W=W,")
open(S+"dolly_x.py","w").write(src); sys.path.insert(0,S); import dolly_x; Dolly=dolly_x.Dolly; Dolly.KEEP=True
d=Dolly(rgb,z,m,mv); v=d.seen; q=np.s_[y*2:(y+n)*2,x*2:(x+n)*2]
def g(a,lo=0,hi=1):
    a=np.clip((a[q].astype(np.float32)-lo)/(hi-lo),0,1)*255; return cv2.cvtColor(cv2.resize(a.astype(np.uint8),(480,480),interpolation=cv2.INTER_NEAREST),cv2.COLOR_GRAY2BGR)
W=v["W"]; r=np.zeros_like(W) if d.rim is None else d.rim; c=np.zeros_like(W) if d.cov is None else d.cov
pic=cv2.resize(cv2.cvtColor(rgb[y:y+n,x:x+n],cv2.COLOR_RGB2BGR),(480,480),interpolation=cv2.INTER_NEAREST)
bs=cv2.resize(cv2.cvtColor(np.clip(v["base"][q],0,255).astype(np.uint8),cv2.COLOR_RGB2BGR),(480,480),interpolation=cv2.INTER_NEAREST)
lo,hi=float(W[q].min()),float(W[q].max())
cv2.imwrite(S+"crop.jpg",np.vstack([np.hstack([pic,g(c),g(r),g(W,lo,hi)]),np.hstack([bs,g(np.where(v["inn"],v["alpha"],1)),g(np.where(v["out"],v["fo"],0)),g((v["near"]>0)*.5+(v["fr"]>0)*1.)])]),[1,93])
