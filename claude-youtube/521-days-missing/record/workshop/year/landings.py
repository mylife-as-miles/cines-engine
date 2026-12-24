"""landings.py SHOT: from the code of the shot, every tile that finishes its turn while it is on screen: when, where, how large (share of the frame), how far from the lens."""
import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, gl, shots_year as Y, json, datetime
def load(sh):
    g=gl.GL(64,36); g.w,g.h=1920,1080; n={s["id"]:s["frames"] for s in json.load(open('/home/user/cines-engine/claude-youtube/521-days-missing/design/edit/EDL_v2.json'))["shots"]}[sh]
    f=Y.make(sh,g,n/24); rec={}; f.Y.draw=lambda fbo,cam,t,jit,i,wave,look,sun,signs=(),**k: rec.update(cam=cam,wave=wave,signs=signs,k=k,inst=f.Y.inst.copy())
    def at(t): g.frame=lambda d,t_,s_: d(None,t,(0,0)); f(t,1); return dict(rec)
    return n/24,at,g
def tiles(sh):
    dur,at,g=load(sh); T=np.arange(0,dur,1/480); st=[at(t) for t in T]; K=st[0]["inst"][:,15]; out=[]
    prog=[]
    for r in st:
        k=r["k"]; last=k.get("lastW",-1e4); wv=np.where((K>520.5)&(last>-999),last,np.where(K>k.get("stop",1e6),-1e4,r["wave"])); prog.append((wv-K)/k.get("span",26))
    P=np.array(prog)
    for j,k in enumerate(K):
        q=P[:,j]; i=np.flatnonzero((q[1:]>=1)&(q[:-1]<1))
        if not len(i): continue
        i=i[0]+1; t=T[i-1]+(1-q[i-1])/(q[i]-q[i-1])/480; r=st[i]; I=r["inst"][j]; M=r["cam"].mat(16/9); C=I[:3]+I[9:12]*.13; v=[np.r_[C+I[3:6]*x+I[6:9]*y,1]@M.T for x,y in ((-.5,-1),(.5,-1),(.5,1),(-.5,1),(0,0))]
        if min(a[3] for a in v)<.05: continue
        s=np.array([[a[0]/a[3]*.5+.5,.5-a[1]/a[3]*.5] for a in v]); X=np.clip(s[:4],0,1); area=.5*abs(sum(X[a,0]*X[(a+1)%4,1]-X[(a+1)%4,0]*X[a,1] for a in range(4))); c=s[4]
        if not (0<=c[0]<=1 and 0<=c[1]<=1) and area<.002: continue
        out.append((t,int(k),c[0],c[1],area,float(np.linalg.norm(C-r["cam"].eye))))
    return dur,sorted(out),st,T
if __name__=="__main__":
    for sh in sys.argv[1:]:
        dur,L,st,T=tiles(sh); D0=datetime.date(2025,5,29); name=lambda k:(D0+datetime.timedelta(days=k)).strftime("%d %b %Y"); t=np.array([a[0] for a in L])
        print(f"== {sh} ({dur:.3f} s): {len(L)} tiles land on screen, first {t.min():.3f}, last {t.max():.3f}"); print("   per tenth of a second:",' '.join(f"{a:.1f}:{int(((t>=a)&(t<a+.1)).sum())}" for a in np.arange(0,dur,.1)))
        print("   largest:"); [print(f"      {a[0]:.3f} s  day {a[1]:3d} ({name(a[1])})  x {a[2]:.2f} y {a[3]:.2f}  {a[4]*100:5.2f} % of the frame, {a[5]:.1f} units from the lens") for a in sorted(L,key=lambda a:-a[4])[:9]]
        print("   last ones:"); [print(f"      {a[0]:.3f} s  day {a[1]:3d} ({name(a[1])})  x {a[2]:.2f} y {a[3]:.2f}  {a[4]*100:5.2f} %") for a in L[-6:]]
