"""steps.py SHOT: how far (in 1080p pixels) tiles on screen move between two neighbouring moments of one frame. Large = visible stepping."""
import sys; sys.path.insert(0,'$WORK/year/work/gfx3')
import numpy as np, gl, shots_year as Y, json, math
sh=sys.argv[1]; W,H=1920,1080
g=gl.GL(64,36); g.w,g.h=W,H; n={s["id"]:s["frames"] for s in json.load(open('$WORK/year/work/design/edit/EDL_v2.json'))["shots"]}[sh]
f=Y.make(sh,g,n/24); rec={}; cnt=[0]
f.Y.draw=lambda fbo,cam,t,jit,i,wave,look,sun,signs=(),**k: rec.update(cam=cam,wave=wave,signs=signs,k=k)
def pts(t):
    def fr(d,t_,s_): cnt[0]=s_ if isinstance(s_,int) else 0; d(None,t,(0,0))
    g.frame=fr; f(t0,4); c=rec["cam"]; M=c.mat(W/H); I=f.Y.inst.copy(); k=rec["k"]; kk=I[:,15]
    w=np.where((kk<520.5)|(k.get("lastW",-1e4)<-999),rec["wave"],k.get("lastW",0)); vis=kk<=w+k.get("lead",56)
    q=np.clip((w-kk)/k.get("span",26),0,1)[:,None]; C=I[:,:3]+I[:,9:12]*k.get("rise",1.5)*np.sin(np.pi*q)
    e=q**3*(q*(q*6-15)+10); an=-math.pi*(1-e); tt=I[:,6:9]*np.cos(an)+I[:,9:12]*np.sin(an); P=np.concatenate([C+I[:,3:6]*x+tt*y for x,y in ((-.5,-1),(.5,1))])
    h=np.c_[P,np.ones(len(P))]@M.T; ok=np.r_[vis,vis]&(h[:,3]>.05); s=np.c_[(h[:,0]/h[:,3]*.5+.5)*W,(.5-h[:,1]/h[:,3]*.5)*H]; return s,ok
out=[]
for i in range(n):
    t0=i/24; a,oa=pts(t0); m=cnt[0]; b,ob=pts(t0+1/48); on=oa&ob&(a[:,0]>0)&(a[:,0]<W)&(a[:,1]>0)&(a[:,1]<H)
    d=np.hypot(*(b-a).T)[on]; out.append((i,m,np.percentile(d,50) if on.any() else 0,np.percentile(d,95) if on.any() else 0))
for i,m,p5,p9 in out:
    if p9/max(m,1)>3.0 or i%12==0: print(f"{sh} frame {i:3d} t {i/24:.2f}: {m:2d} moments, moves {p5:5.0f} px (half of the tiles) {p9:5.0f} px (fastest) in the shutter = {p5/m:4.1f} / {p9/m:4.1f} px a step")
