"""A numpy picture of the letters on the wall (no render), several settings in one process. The camera, raised solids,
the stage's own area lights with soft shadows; the wall's levels are fitted to c3_wide; display through AgX and the
film's grade.   wsim2.py -- <runs.py>   runs.py: RUNS = [(out prefix, dict of settings), ...]"""
import sys, os, math, re, subprocess, time
R="/home/user/cines-engine/claude-youtube/521-days-missing/"
D="$WORK/callroom/dev"
sys.path[:0]=[D,R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np
import call_room_layers as ly, call_room_set as st, words
GRADE=eval("("+re.search(r"^GRADE = \((.*?)\)\n",open(R+"scenes/shoot.py").read(),re.S|re.M).group(1)+")")
exec(open(sys.argv[sys.argv.index("--")+1]).read())
DEF=dict(rows=("NOVEMBER 1,","2026"),s=.41,q=.775,tr=0.0,space=.25,lead=1.36,y0=-0.955,z0=2.47,gap=.12,depth=.16,
       key=dict(P=0,at=(1.025,-0.74,1.648),w=.95,h=.10,col=(1.0,.76,.50)),cream=(.84,.80,.70),shadow=0.0,scale=1,hall_shadow=True,shl=None,aim=None)
X0=st.R["x0"]; f0=28.5/36; az=math.radians(133.5); CAM=np.array((2.40,-2.58,1.14))
fw=np.array((math.cos(az),math.sin(az),0)); rt=np.array((math.sin(az),-math.cos(az),0)); up=np.array((0,0,1.))
cell=.002; Y0,Y1,Z0,Z1=-1.25,2.40,1.20,2.80; ny,nz=int((Y1-Y0)/cell),int((Z1-Z0)/cell)
LUM=np.array([.2126,.7152,.0722],np.float32); WALL=np.array((.036,.166,.200)); g=dict(room=18.0,hall=9.0,slash=.8,window=1.8,down=2.2)
cols=dict(room=(1,.82,.62),hall=st.WARM,window=st.COLD,slash=st.WARM)
def letters(C):
    s,q=C["s"],C["q"]; words.word.SPACE=C["space"]; mask=np.zeros((nz,ny),bool); z=C["z0"]; zc=Z0+(np.arange(nz)+.5)*cell
    for i,t in enumerate(C["rows"]):
        z=z-s if i==0 else z-s*C["lead"]
        for c,x in words.word.layout(t,C["tr"])[0]:
            cnt=np.zeros((nz,ny+1),np.int32)
            for k in words.word.GLYPHS[c][1]:
                P=np.array([(C["y0"]+(x+px)*s*q,z+pz*s) for px,pz in k]); Q=np.roll(P,-1,0)
                for (ya,za),(yb,zb) in zip(P,Q):
                    if za==zb: continue
                    r=np.nonzero((zc>=min(za,zb))&(zc<max(za,zb)))[0]
                    if len(r): np.add.at(cnt,(r,np.clip(np.ceil((ya+(zc[r]-za)*(yb-ya)/(zb-za)-Y0)/cell-.5).astype(int),0,ny)),1)
            mask|=(np.cumsum(cnt,1)[:,:ny]%2).astype(bool)
    return mask
def frame(at_,aim):
    d=np.array(aim,float)-np.array(at_,float); d/=np.linalg.norm(d); x=np.cross(d,(0,0,1.))
    x=np.array((1.,0,0)) if np.linalg.norm(x)<1e-6 else x/np.linalg.norm(x); return d,x,np.cross(x,d)
def png(p,W,H): return np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf",f"scale={W}:{H}:flags=bicubic","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(H,W,3).astype(np.float32)
class Sim:
    def __init__(o,sc):
        o.sc=sc; o.W,o.H=960*sc,540*sc; o.x1,o.y1=int(.45*o.W),int(.50*o.H)
        gx,gy=np.meshgrid(np.arange(o.x1)+.5,np.arange(o.y1)+.5); f=f0*o.W; o.gx=gx
        o.dirs=fw+((gx-o.W/2)/f)[...,None]*rt+((o.H/2-gy-.034*o.W)/f)[...,None]*up
        o.Pw=CAM+o.dirs*((X0-CAM[0])/o.dirs[...,0])[...,None]; o.onwall=(o.Pw[...,2]<2.95)&(o.Pw[...,1]<2.4); o.nw=np.zeros(o.Pw.shape); o.nw[...,0]=1
        o.mask=None; o.hb=o.ht=0; o.p0=o.parts(o.Pw,o.nw,False,True); o.base=png(R+"out/stages/call_room/color_wide.png",o.W,o.H)/255; o.fit()
    def inside(o,y,z):
        i=((y-Y0)/cell).astype(np.int32); k=((z-Z0)/cell).astype(np.int32); ok=(i>=0)&(i<ny)&(k>=0)&(k<nz); r=np.zeros(y.shape,bool); r[ok]=o.mask[k[ok],i[ok]]; return r
    def light(o,P,nrm,at_,aim,w,h,power,spread=180,n=(8,8),occl=True):
        d,x,y=frame(at_,aim); rng=np.random.default_rng(3); out=np.zeros(P.shape[:-1]); nu,nv=n; use=np.nonzero(o.onwall)
        p=P[use]; nn=nrm[use]; acc=np.zeros(len(p)); hp=p[:,0]-X0; t_=math.tan(math.radians(spread/2)); hs=math.radians(spread/2)
        for i in range(nu):
            for j in range(nv):
                ju,jv=rng.random(len(p)),rng.random(len(p)); v=np.array(at_)+(((i+ju)/nu-.5)*w)[:,None]*x+(((j+jv)/nv-.5)*h)[:,None]*y-p
                r2=(v*v).sum(-1); v/=np.sqrt(r2)[:,None]; cl=np.maximum(-(v@d),0); G=cl*np.maximum((v*nn).sum(-1),0)/r2
                if spread<180: ta=np.sqrt(np.maximum(1-cl*cl,0))/np.maximum(cl,1e-6); G*=np.maximum((t_-ta)/(t_-hs),0)
                if occl and o.mask is not None:
                    vx=np.maximum(v[:,0],1e-6); t0=(np.maximum(hp,o.hb)-hp)/vx; t1=(o.ht-hp)/vx; c=(G>0)&(t1>t0+1e-4); m=np.zeros(len(p),bool)
                    for k in range(7):
                        tt=t0[c]+(t1[c]-t0[c])*(k+.02)/6.05; m[c]|=o.inside(p[c,1]+v[c,1]*tt,p[c,2]+v[c,2]*tt)
                    G[m]=0
                acc+=G
        out[use]=acc; return out*power/math.pi/math.pi/(nu*nv)*(math.pi/4)
    def parts(o,P,nrm,occl,hall):
        R_=st.R; WN=st.WIN; p={}
        p["room"]=o.light(P,nrm,(.5,-.5,R_["h"]-.04),(.5,-.5,0),3.4,2.6,9*g["room"],n=(6,5),occl=occl)
        p["hall"]=o.light(P,nrm,(-.70,R_["y0"]+.06,1.45),(-.1,0,1.0),.16,1.0,5*g["hall"],150,n=(3,8),occl=occl and hall)
        p["slash"]=o.light(P,nrm,(-.70,R_["y0"]+.05,1.42),(X0,-.75,.98),.11,.70,3*g["slash"],9,n=(3,6),occl=occl and hall)
        p["window"]=0
        for k in range(2):
            a0=WN["x0"]+(WN["x1"]-WN["x0"])*k/2; b0=WN["x0"]+(WN["x1"]-WN["x0"])*(k+1)/2; m=(a0+b0)/2
            p["window"]=p["window"]+o.light(P,nrm,(m,R_["y1"]-.02,1.60),(m,R_["y1"]-3,1.10),b0-a0-.1,1.35,17*g["window"],165,n=(6,4),occl=occl)
        return p
    def fit(o):
        sc=o.sc; b1=png(R+"out/stages/call_room/color_wide.png",960,540)/255
        yy,xx=np.meshgrid(np.arange(12,o.y1//sc-6,8),np.arange(8,o.x1//sc-8,8),indexing="ij"); yy,xx=yy.ravel(),xx.ravel(); Q=o.Pw[yy*sc,xx*sc]; k=o.onwall[yy*sc,xx*sc]&(Q[:,1]<2.25)&(Q[:,2]<2.85); yy,xx=yy[k],xx[k]
        tgt=np.stack([b1[yy+i,xx+j] for i in (-1,0,1) for j in (-1,0,1)]).mean(0)
        A=[o.p0[n][yy*sc,xx*sc][:,None]*np.array(c)*WALL for n,c in cols.items()]+[np.tile(np.array(c)*.002,(len(yy),1)) for c in np.eye(3)]
        pred=lambda q: ly.view(sum(k_*a_ for k_,a_ in zip(q,A)).astype(np.float32)[None],-1.5)[0]
        q=np.array([1,1,.5,1,.5,.5,.5])
        for it in range(14):
            b0=pred(q); J=np.stack([(pred(q*np.where(np.arange(7)==i,1.08,1))-b0)/(q[i]*.08) for i in range(7)],-1); w=1/(tgt+.012)
            dq=np.linalg.lstsq(np.vstack([(J*w[...,None]).reshape(-1,7),np.diag(.6/np.maximum(q,.02))]),np.concatenate([((tgt-b0)*w).ravel(),np.zeros(7)]),rcond=None)[0]; q=np.maximum(q+.7*dq,.01)
        o.q=q; o.veil=q[4:]*.002; print("fit",q.round(2),"error %.3f of %.3f"%(np.abs(pred(q)-tgt).mean(),tgt.mean()),flush=True)
    def E(o,p): return sum(p[n][...,None]*np.array(c)*k for (n,c),k in zip(cols.items(),o.q))
    def disp(o,x):
        f=np.zeros((o.H,o.W,3),np.float32); f[:o.y1,:o.x1]=x; f=f+ly.bloom(f,((14,.05),(60,.04)))-f*.09; return ly.view(f,-1.5)
    def pad(o,m): return np.pad(m.astype(np.float32),((0,o.H-o.y1),(0,o.W-o.x1)))
    def run(o,out,C):
        t0=time.time(); o.mask=letters(C); s=C["s"]; o.hb,o.ht=C["gap"]*s,(C["gap"]+C["depth"])*s; sc,W,H,x1,y1=o.sc,o.W,o.H,o.x1,o.y1
        gz,gy=np.gradient(ly.blur(o.mask.astype(np.float32),3.0)); at=lambda h: CAM+o.dirs*((X0+h-CAM[0])/o.dirs[...,0])[...,None]
        hit=np.zeros(o.gx.shape,np.int8); P=o.Pw.copy(); nrm=o.nw.copy()
        for j in range(17):
            Q=at(o.ht+(o.hb-o.ht)*j/16); ins=o.inside(Q[...,1],Q[...,2])&(hit==0); hit[ins]=1 if j==0 else 2; P[ins]=Q[ins]
            if j:
                i=np.clip(((Q[...,1]-Y0)/cell).astype(int),0,ny-1); k=np.clip(((Q[...,2]-Z0)/cell).astype(int),0,nz-1); n=-np.stack([np.zeros(i.shape),gy[k,i],gz[k,i]],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; nrm[ins]=n[ins]
        P[hit==2]+=nrm[hit==2]*cell*2
        E1=o.E(o.parts(P,nrm,True,C["hall_shadow"])); K=C["key"]; aim=C["aim"] or (X0,.5,2.0); let=hit>0; keyE=np.zeros(hit.shape)
        if K["P"]: keyE=np.where(let,o.light(P,nrm,K["at"],aim,K["w"],K["h"],K["P"],n=(6,3)),0)
        F=np.ones(hit.shape)
        if C["shadow"]:
            L=C["shl"] or K; A=o.light(o.Pw,o.nw,L["at"],aim,L["w"],L["h"],100,n=(6,6)); B=o.light(o.Pw,o.nw,L["at"],aim,L["w"],L["h"],100,n=(6,6),occl=False); F=np.where(let,1,1-C["shadow"]*(1-A/np.maximum(B,1e-9)))
        wall0=o.E(o.p0)*WALL+o.veil; img=(E1*WALL)*F[...,None]+o.veil; img[let]=((E1+keyE[...,None]*np.array(K["col"]))*np.array(C["cream"])+o.veil)[let]
        d0,d1=o.disp(wall0),o.disp(img); m=o.pad(o.onwall)*np.clip((x1-np.arange(W))/(12*sc),0,1)
        w=o.base*(d1/np.maximum(d0,1e-3)); w=o.base*(1-m[...,None])+np.clip(w,0,1)*m[...,None]; lh=o.pad(let); cov=np.clip(ly.blur(lh,.7*sc),0,1)[...,None]; pic=w*(1-cov)+ly.blur((d1*lh[...,None]).astype(np.float32),.7*sc)
        ly.write_png(out+".png",np.clip(pic,0,1)); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",out+".png","-vf",GRADE,out+"_graded.png"],check=True)
        G=png(out+"_graded.png",W,H); l=G@LUM; fr=o.pad(hit==1)>0; er=fr.copy()
        for dx,dy in ((2,0),(-2,0),(0,2),(0,-2)): er&=np.roll(fr,(dy*sc,dx*sc),(0,1))
        xs=np.nonzero(er.any(0))[0]; ys_,xs_=np.nonzero(lh)
        print(out,"%.0f s | faces by column"%(time.time()-t0)," ".join("%d:%.0f"%(x*100/W,l[:,x][er[:,x]].mean()) for x in xs[::max(1,len(xs)//12)]),"| mean %.0f p5 %.0f p95 %.0f rgb %s | sides %.0f | box x %.1f..%.1f y %.1f..%.1f %%"%(l[er].mean(),np.percentile(l[er],5),np.percentile(l[er],95),G[er].mean(0).round(),l[o.pad(hit==2)>0].mean(),xs_.min()*100/W,xs_.max()*100/W,ys_.min()*100/H,ys_.max()*100/H),flush=True)
sims={}
for out,over in RUNS:
    C={**DEF,**over}; sims.setdefault(C["scale"],None); sims[C["scale"]]=sims[C["scale"]] or Sim(C["scale"]); sims[C["scale"]].run(out,C)
