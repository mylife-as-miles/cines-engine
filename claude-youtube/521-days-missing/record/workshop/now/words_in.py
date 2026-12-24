"""Do the standing words stay inside the frame while the camera moves? words_in.py EDL.json [SHOT 'JSON move'] ..."""
import sys,json,cv2,numpy as np
from pathlib import Path
R=Path("/home/user/cines-engine/claude-youtube/521-days-missing"); sys.path.insert(0,str(R/"tools")); import dolly
edl=json.load(open(R/sys.argv[1])); ask=dict(zip(sys.argv[2::2],sys.argv[3::2]))
for e in edl["shots"]:
    s=e["source"]
    if ask and e["id"] not in ask: continue
    if "cam" not in s or "reveal" not in s: continue
    a,b=[cv2.imread(str(R/p)).astype(np.float32) for p in (s["image"],s["reveal"]["image"])]
    d=np.abs(cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA)-cv2.resize(b,(960,540),interpolation=cv2.INTER_AREA)).max(-1); bright=cv2.resize(b,(960,540),interpolation=cv2.INTER_AREA).max(-1)
    m=(d>60)&(bright>120); m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    y,x=np.nonzero(m)
    if len(x)<40: print(e["id"],"no letters found (a change of light)"); continue
    f=R/s["depth"]; cam=f.name.removesuffix(".depth.json"); z,meta=dolly.load(f.parent,cam)
    wf=R/s["reveal"]["image"]; w2=wf.parent/f"{wf.stem.removeprefix('color_')}.depth.json"; z2=dolly.load(w2.parent,w2.name.removesuffix('.depth.json'))[0] if w2.exists() else z
    mv=json.loads(ask[e["id"]]) if ask else s["cam"]
    D=dolly.Dolly.__new__(dolly.Dolly); SS=dolly.SS; D.h,D.w=z.shape[0]//SS,z.shape[1]//SS; D.f=meta["lens_mm"]/meta["sensor_mm"]*D.w*SS; D.move=mv; W=dolly.inv(z)
    if mv.get("wall"): W=np.maximum(W,np.float32(1/mv["wall"]))
    hx,hy=mv.get("hold",[.5,.5]); yy,xx=int(hy*(z.shape[0]-1)),int(hx*(z.shape[1]-1)); D.zp=float(mv.get("depth") or 1/np.median(W[yy-8:yy+9,xx-8:xx+9]))
    D.pivot=np.array([(xx+.5-D.w*SS/2)/D.f,(yy+.5-D.h*SS/2)/D.f,1.])*D.zp; D.zoom=D.cover(W)
    xy=np.stack([x*2+1,y*2+1],1).astype(float); zz=z2[(xy[:,1]*SS).astype(int).clip(0,z.shape[0]-1),(xy[:,0]*SS).astype(int).clip(0,z.shape[1]-1)]; ok=(zz>0)&(zz<1e5); xy,zz=xy[ok],zz[ok]
    n=e["frames"]; t0=min(p["t0"] for p in s["reveal"]["parts"])*24/max(1,n-1); out=[]
    for u in (t0,(1+t0)/2,1.0):
        p=D.points(u,xy,zz)/[D.w,D.h]; out.append("x %.3f-%.3f y %.3f-%.3f"%(p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max()))
    print(e["id"],s["image"].split("/")[-2]+"/"+cam,{k:v for k,v in mv.items() if k in("arc","rise","dolly","zoom","truck")},"zoom %.3f"%D.zoom); [print("     ",o) for o in out]
