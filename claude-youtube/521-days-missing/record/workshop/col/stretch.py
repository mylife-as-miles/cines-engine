import sys,json,cv2,numpy as np
from pathlib import Path
R="/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path.insert(0,R+"tools"); import dolly
st,cam,u=sys.argv[1],sys.argv[2],float(sys.argv[3]); d=Path(R+f"out/stages/{st}"); mv=json.load(open(R+"design/edit/moves.json"))[f"{st}/{cam}"]
z,m=dolly.load(d,cam); b=dolly.back(d,cam,z,mv); rgb=cv2.cvtColor(cv2.imread(str(next(q for q in [d/f"color_{cam}.png",d/f"c2_{cam}.png",d/f"c1_{cam}.png"] if q.exists()))),cv2.COLOR_BGR2RGB)
rgb=rgb if rgb.shape[0]==z.shape[0]//2 else cv2.resize(rgb,(z.shape[1]//2,z.shape[0]//2),interpolation=cv2.INTER_CUBIC)
keep={}; old=dolly.singles
def spy(*a): r=old(*a); keep[len(keep)]=r; return r
dolly.singles=spy; dolly.Dolly.KEEP=True; D=dolly.Dolly(rgb,z,m,mv,back=b); s=D.seen
for i,t in list(keep.items())[-2:]:
    c=[D.points(u,np.stack([(t[:,0]+kx)/2,(t[:,1]+ky)/2],1),1/np.maximum(t[:,3+k],1e-6)) for k,(kx,ky) in enumerate(((0,0),(1,0),(0,1),(1,1)))]
    wd=np.max([np.abs(c[1]-c[0]).max(1),np.abs(c[2]-c[0]).max(1),np.abs(c[3]-c[1]).max(1)],0); n=np.nonzero(wd>4)[0]
    print(["edge","over"][i-len(keep)+2],len(t),"stretched:",len(n)); 
    for j in n[np.argsort(-wd[n])][:12]: print("  sample",t[j,:2].astype(int),"w*px",(t[j,3:]*D.px).round(1),"to",c[0][j].round(1),c[1][j].round(1),c[2][j].round(1))
    if len(sys.argv)>4 and i==len(keep)-1:
        x0,y0,x1,y1=map(int,sys.argv[4].split(",")); k=np.nonzero((t[:,0]>=x0)&(t[:,0]<x1)&(t[:,1]>=y0)&(t[:,1]<y1)&(wd>1.5))[0]
        for j in k[:16]: print("  near",t[j,:2].astype(int),"w*px",(t[j,3:]*D.px).round(2),"width",wd[j].round(1),"from",c[0][j].round(1),"wf",round(float(s["wf"][int(t[j,1]),int(t[j,0])]*D.px),2),"wo",[round(float(s["wo"][int(t[j,1])+a,int(t[j,0])+b2]*D.px),1) for a,b2 in ((0,0),(0,-1),(0,1),(-1,0),(1,0))])
