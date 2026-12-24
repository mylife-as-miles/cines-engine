"""wire.py SHOT times cols: a 2D sketch of the layout (no shading), to place cameras without a render."""
import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, gl, shots_year as Y, json, cv2, math
sh=sys.argv[1]; T=[float(x) for x in sys.argv[2].split(",")]; W,H=640,360
g=gl.GL(64,36); g.w,g.h=W,H; n={s["id"]:s["frames"] for s in json.load(open('$WORK/year/work/design/edit/EDL_v2.json'))["shots"]}[sh]
f=Y.make(sh,g,n/24); rec={}
def draw(fbo,cam,t,jit,i,wave,look,sun,signs=(),**k): rec.update(cam=cam,wave=wave,look=look,sun=sun,signs=signs,k=k)
f.Y.draw=draw
class G: pass
def one(t):
    g.frame=lambda d,t_,s_: d(None,t_,(0,0)); f(t,1); c=rec["cam"]; M=c.mat(W/H); I=f.Y.inst; k=rec["k"]; im=np.zeros((H,W,3),np.uint8)
    lk=rec["look"]; hz=c.f[2]
    for y in range(H):
        d=c.f*c.lens+c.u*(1-2*(y+.5)/H); d/=np.linalg.norm(d); im[y]=(np.clip((lk[6:9] if d[2]<.12 else lk[3:6]) if d[2]>0 else np.array([.03,.07,.18]),0,1)**(1/2.2)*255)[::-1]
    P=[]
    def poly(pts,col,key):
        q=np.c_[pts,np.ones(len(pts))]@M.T
        if (q[:,3]<.05).any(): return
        s=np.c_[(q[:,0]/q[:,3]*.5+.5)*W,(.5-q[:,1]/q[:,3]*.5)*H]; P.append((q[:,3].mean(),s,col,key))
    for r in I:
        kk=r[15]; w=rec["wave"] if kk<520.5 or k.get("lastW",-1e4)<-999 else k["lastW"]
        if kk>w+k.get("lead",56): continue
        q=np.clip((w-kk)/k.get("span",26),0,1); e=q**3*(q*(q*6-15)+10); an=-math.pi*(1-e); C,A,TT,U=r[:3]+r[9:12]*k.get("rise",1.5)*math.sin(math.pi*q),r[3:6],r[6:9],r[9:12]; tt=TT*math.cos(an)+U*math.sin(an)
        poly(np.array([C+A*x+tt*y for x,y in ((-.5,-1),(.5,-1),(.5,1),(-.5,1))]),(np.clip(r[12:15],0,1) if q>.5 else np.array([.03,.03,.16]))**(1/2.2)*255,int(kk))
    for d in rec["signs"]:
        if d["p"]<=0: continue
        w=f.Y.words[d["w"]]["w"]; a=np.array([d["o"]+d["x"]*x*d["s"]*w+d["u"]*z*d["s"] for x,z in ((-.5,0),(.5,0),(.5,1),(-.5,1))]); poly(a,None,d)
    for z,s,col,key in sorted(P,key=lambda x:-x[0]):
        if col is not None: cv2.fillPoly(im,[s.astype(np.int32)],col[::-1].tolist()); cv2.polylines(im,[s.astype(np.int32)],True,(20,10,20),1)
        else: cv2.polylines(im,[s.astype(np.int32)],True,(220,240,255),2); q=s.mean(0); print(f"  t {t}: {key['w']} width {np.ptp(s[:,0])/W*100:.0f}% height {np.ptp(s[:,1])/H*100:.0f}% left {s[:,0].min()/W*100:.0f}% right {100-s[:,0].max()/W*100:.0f}%"); cv2.putText(im,key["w"],(int(q[0]-40),int(q[1]+6)),0,.7,(220,240,255),2)
        if key==521: cv2.polylines(im,[s.astype(np.int32)],True,(0,130,255),3)
    cv2.putText(im,f"{t}",(8,20),0,.6,(255,255,255),1); return im
A=[one(t) for t in T]; c=int(sys.argv[3])
while len(A)%c: A.append(A[0]*0)
cv2.imwrite(sys.argv[4],np.vstack([np.hstack(A[i:i+c]) for i in range(0,len(A),c)]))
