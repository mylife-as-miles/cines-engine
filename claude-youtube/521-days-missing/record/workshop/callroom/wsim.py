"""A numpy picture of the letters on the wall (no render): camera, raised solids, the stage's own area lights with soft
shadows, one bounce guessed as a constant. Display through Blender's AgX and the film's grade, laid into c3_wide.
wsim.py -- <out prefix> <settings.py>"""
import sys, os, math, re, subprocess, time
R="/home/user/cines-engine/claude-youtube/521-days-missing/"
D="$WORK/callroom/dev"
sys.path[:0]=[D,R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np
import call_room_layers as ly, call_room_set as st, words
GRADE=eval("("+re.search(r"^GRADE = \((.*?)\)\n",open(R+"scenes/shoot.py").read(),re.S|re.M).group(1)+")")
a=sys.argv[sys.argv.index("--")+1:]
C=dict(rows=("NOVEMBER 1,","2026"),s=.41,q=.82,tr=0.0,space=.17,lead=1.36,y0=-0.95,z0=2.47,gap=.12,depth=.16,
       key=dict(P=0,at=(1.025,-0.74,1.648),w=.95,h=.10,col=(1.0,.76,.50)),cream=(.84,.80,.70),amb=(0.0,0.0,0.0),shadow=0.0,scale=1)
exec(open(a[1]).read())
s,q=C["s"],C["q"]; words.word.SPACE=C["space"]
X0=st.R["x0"]; f0=28.5/36; az=math.radians(133.5); CAM=np.array((2.40,-2.58,1.14))
fw=np.array((math.cos(az),math.sin(az),0)); rt=np.array((math.sin(az),-math.cos(az),0)); up=np.array((0,0,1.))
# ---- the letters as a mask on the wall plane (y, z), 2 mm cells
cell=.002; Y0,Y1,Z0,Z1=-1.25,2.40,1.20,2.80; ny,nz=int((Y1-Y0)/cell),int((Z1-Z0)/cell)
mask=np.zeros((nz,ny),bool)
def fill(polys):
    global mask
    cnt=np.zeros((nz,ny+1),np.int32)
    zc=Z0+(np.arange(nz)+.5)*cell
    for P in polys:
        P=np.array(P); Q=np.roll(P,-1,0)
        for (ya,za),(yb,zb) in zip(P,Q):
            if za==zb: continue
            lo,hi=min(za,zb),max(za,zb); k=np.nonzero((zc>=lo)&(zc<hi))[0]
            if not len(k): continue
            y=ya+(zc[k]-za)*(yb-ya)/(zb-za); i=np.clip(np.ceil((y-Y0)/cell-.5).astype(int),0,ny); np.add.at(cnt,(k,i),1)
    mask|=(np.cumsum(cnt,1)[:,:ny]%2).astype(bool)
z=C["z0"]
for i,t in enumerate(C["rows"]):
    z=z-s if i==0 else z-s*C["lead"]
    L,w=words.word.layout(t,C["tr"])
    for c,x in L: fill([[(C["y0"]+(x+px)*s*q,z+pz*s) for px,pz in k] for k in words.word.GLYPHS[c][1]])
mf=mask.astype(np.float32); bl=ly.blur(mf,3.0); gz,gy=np.gradient(bl)
hb,ht=C["gap"]*s,(C["gap"]+C["depth"])*s
def inside(y,z):
    i=((y-Y0)/cell).astype(np.int32); k=((z-Z0)/cell).astype(np.int32)
    ok=(i>=0)&(i<ny)&(k>=0)&(k<nz); r=np.zeros(y.shape,bool); r[ok]=mask[k[ok],i[ok]]; return r
# ---- the camera's pixels over the region, at 960x540 x scale
sc=C["scale"]; W,H=960*sc,540*sc; x1,y1=int(.45*W),int(.50*H)
gx,gyy=np.meshgrid(np.arange(x1)+.5,np.arange(y1)+.5); f=f0*W
dirs=fw+((gx-W/2)/f)[...,None]*rt+((H/2-gyy-.034*W)/f)[...,None]*up
def at(x): t=(X0+x-CAM[0])/dirs[...,0]; return t
tw=at(0.0); Pw=CAM+dirs*tw[...,None]
onwall=(Pw[...,2]<2.95)&(Pw[...,1]<2.4)
N=16; hit=np.zeros(gx.shape,np.int8); P=Pw.copy(); nrm=np.zeros(P.shape); nrm[...,0]=1
for j in range(N+1):                                            # from the front plane back to the back plane
    h=ht+(hb-ht)*j/N; Q=CAM+dirs*at(h)[...,None]; ins=inside(Q[...,1],Q[...,2])&(hit==0)
    if j==0: hit[ins]=1; P[ins]=Q[ins]
    else:
        hit[ins]=2; P[ins]=Q[ins]
        i=np.clip(((Q[...,1]-Y0)/cell).astype(int),0,ny-1); k=np.clip(((Q[...,2]-Z0)/cell).astype(int),0,nz-1)
        n=-np.stack([np.zeros(gx.shape),gy[k,i],gz[k,i]],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; nrm[ins]=n[ins]
P[hit==2]+=nrm[hit==2]*cell*2
# ---- the lights
def frame(at_,aim):
    d=np.array(aim,float)-np.array(at_,float); d/=np.linalg.norm(d)
    x=np.cross(d,(0,0,1.)); x=np.array((1.,0,0)) if np.linalg.norm(x)<1e-6 else x/np.linalg.norm(x); return d,x,np.cross(x,d)
def light(P,nrm,at_,aim,w,h,power,spread=180,n=(8,8),occl=True):
    """Irradiance / pi of a Cycles area light on points P, with the letters' shadow."""
    d,x,y=frame(at_,aim); rng=np.random.default_rng(3); out=np.zeros(P.shape[:-1]); nu,nv=n
    for i in range(nu):
        for j in range(nv):
            ju,jv=rng.random(P.shape[:-1]),rng.random(P.shape[:-1])
            Q=np.array(at_)+(((i+ju)/nu-.5)*w)[...,None]*x+(((j+jv)/nv-.5)*h)[...,None]*y
            v=Q-P; r2=(v*v).sum(-1); v/=np.sqrt(r2)[...,None]; cl=np.maximum(-(v@d),0); cs=np.maximum((v*nrm).sum(-1),0)
            g=cl*cs/r2
            if spread<180:
                t=math.tan(math.radians(spread/2)); hs=math.radians(spread/2)
                ta=np.sqrt(np.maximum(1-cl*cl,0))/np.maximum(cl,1e-6); g=g*np.maximum((t-ta)/(t-hs),0)
            if occl:
                ok=(g>0)&onwall
                p=P[ok]; vv=v[ok]; h0=np.maximum(p[:,0]-X0,hb); m=np.zeros(len(p),bool); tt0=(h0-(p[:,0]-X0))/np.maximum(vv[:,0],1e-6); tt1=(ht-(p[:,0]-X0))/np.maximum(vv[:,0],1e-6)
                for k in range(7):
                    tt=tt0+(tt1-tt0)*(k+.02)/6.05; m|=inside(p[:,1]+vv[:,1]*tt,p[:,2]+vv[:,2]*tt)&(tt1>tt0+1e-4)
                g2=g[ok]; g2[m]=0; g[ok]=g2
            out+=g
    return out*power/math.pi/math.pi/(nu*nv)*(math.pi/4)
R_=st.R; WN=st.WIN; g=dict(room=18.0,hall=9.0,slash=.8,window=1.8,down=2.2)
T=time.time()
def total(P,nrm,occl):
    E=np.zeros(P.shape); part={}
    def put(n,e,c): part[n]=part.get(n,0)+e; E.__iadd__(e[...,None]*np.array(c))
    put("room",light(P,nrm,(.5,-.5,R_["h"]-.04),(.5,-.5,0),3.4,2.6,9*g["room"],occl=occl,n=(9,8)),(1,.82,.62))
    put("hall",light(P,nrm,(-.70,R_["y0"]+.06,1.45),(-.1,0,1.0),.16,1.0,5*g["hall"],150,n=(3,10),occl=occl and C.get("hall_shadow",True)),st.WARM)
    put("slash",light(P,nrm,(-.70,R_["y0"]+.05,1.42),(R_["x0"],-.75,.98),.11,.70,3*g["slash"],9,n=(3,8),occl=occl),st.WARM)
    for k in range(2):
        a0=WN["x0"]+(WN["x1"]-WN["x0"])*k/2; b0=WN["x0"]+(WN["x1"]-WN["x0"])*(k+1)/2; m=(a0+b0)/2
        put("window",light(P,nrm,(m,R_["y1"]-.02,1.60),(m,R_["y1"]-3,1.10),b0-a0-.1,1.35,17*g["window"],165,n=(8,5),occl=occl),st.COLD)
    p_=st.PEND; mx=(p_["x0"]+p_["x1"])/2
    put("down",light(P,nrm,(mx,p_["y"],p_["z"]-.002),(mx,p_["y"],0),p_["x1"]-p_["x0"]-.02,p_["w"]-.012,30*g["down"],n=(8,2),occl=occl),st.WARM)
    return E,part
wallcol=np.array((.036,.166,.200)); cream=np.array(C["cream"])
nw=np.zeros(P.shape); nw[...,0]=1
E0,p0=total(Pw,nw,False); E1,p1=total(P,nrm,True)
K=C["key"]; keyE=np.zeros(gx.shape); shad=np.ones(gx.shape)
if K["P"]:
    aim=(X0,.5,2.0); lit=hit>0
    keyE=light(P,nrm,K["at"],aim,K["w"],K["h"],K["P"],n=(8,3)); keyE[~lit]=0
    if C["shadow"]:
        SL=C.get("shl",K); A=light(Pw,nw,SL["at"],aim,SL["w"],SL["h"],100,n=(6,6)); B=light(Pw,nw,SL["at"],aim,SL["w"],SL["h"],100,n=(6,6),occl=False)
        shad=np.where(lit,1,1-C["shadow"]*(1-A/np.maximum(B,1e-9)))
print("lights",round(time.time()-T,1),"s; bare wall E by light at mid zone:",{k:round(float(v[y1//3,x1//2]),4) for k,v in p0.items()})
amb=np.array(C["amb"])
base1=np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",R+"out/stages/call_room/c3_wide.png","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(540,960,3).astype(np.float32)/255
yy,xx=np.meshgrid(np.arange(12,y1//sc-6,8),np.arange(8,x1//sc-8,8),indexing="ij"); yy,xx=yy.ravel(),xx.ravel(); keep=onwall[yy*sc,xx*sc]&(Pw[yy*sc,xx*sc,1]<2.25)&(Pw[yy*sc,xx*sc,2]<2.85); yy,xx=yy[keep],xx[keep]
tgt=np.stack([base1[yy+i,xx+j] for i in (-1,0,1) for j in (-1,0,1)]).mean(0)
cols=dict(room=(1,.82,.62),hall=st.WARM,window=st.COLD,slash=st.WARM); A=[p0[n][yy*sc,xx*sc][:,None]*np.array(c) for n,c in cols.items()]+[np.tile(np.array(c_),(len(yy),1)) for c_ in ((.02,0,0),(0,.02,0),(0,0,.02))]
def pred(g): return ly.view((sum(k*a_ for k,a_ in zip(g[:4],A[:4]))*wallcol+sum(k*a_ for k,a_ in zip(g[4:],A[4:]))*.1).astype(np.float32)[None],-1.5)[0]
gg=np.array([1,1,.5,1,.5,.5,.5]); fl=.012
for it in range(14):
    b0=pred(gg); J=np.stack([(pred(gg*np.where(np.arange(7)==i,1.08,1))-b0)/(gg[i]*.08) for i in range(7)],-1); w_=1/(tgt+fl)
    r_=((tgt-b0)*w_).ravel(); JJ=(J*w_[...,None]).reshape(-1,7); reg=np.diag(.6/np.maximum(gg,.02)); dg=np.linalg.lstsq(np.vstack([JJ,reg]),np.concatenate([r_,np.zeros(7)]),rcond=None)[0]; gg=np.maximum(gg+.7*dg,.01)
b0=pred(gg); print("fit: arrives on the wall:",{n:round(float(k),2) for n,k in zip(list(cols)+["veil r","veil g","veil b"],gg)}," error %.3f"%np.abs((b0-tgt)).mean(), "of", tgt.mean().round(3))
veil=gg[4:]*.002
def regain(p): return sum(p[n][...,None]*np.array(c)*k for (n,c),k in zip(cols.items(),gg))+p["down"][...,None]*np.array(st.WARM)
E0,E1=regain(p0),regain(p1)
wall0=E0*wallcol+veil; img=E1*wallcol*shad[...,None]+veil; let=(E1+keyE[...,None]*np.array(K["col"]))*cream+veil
img[hit>0]=let[hit>0]
# ---- into the picture: only the change is laid over c3_wide
def png(p,w=960,h=540): return np.frombuffer(subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-vf",f"scale={W}:{H}:flags=bicubic","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(H,W,3).astype(np.float32)
base=png(R+"out/stages/call_room/c3_wide.png")/255
def disp(x):
    full=np.zeros((H,W,3),np.float32); full[:y1,:x1]=x; full=full+ly.bloom(full,((14,.05),(60,.04)))-full*.09; return ly.view(full,-1.5)
d0,d1=disp(wall0),disp(img); np.save("wsim_d0.npy",d0)
out=base.copy(); m=np.zeros((H,W)); m[:y1,:x1]=onwall
wx=np.clip((x1-np.arange(W))/(12*sc),0,1); m*=wx
ratio=np.where(hit>0,0,1)                                        # wall: scale what is there; letters: as computed
full_hit=np.zeros((H,W)); full_hit[:y1,:x1]=(hit>0); full_hit=np.clip(ly.blur(full_hit.astype(np.float32),.55*sc),0,1)[...,None]
w=out*(d1/np.maximum(d0,1e-3)); w=out*(1-m[...,None])+np.clip(w,0,1)*m[...,None]
letters=np.zeros((H,W,3),np.float32); letters[:y1,:x1]=d1[:y1,:x1]; letters=ly.blur(letters*(full_hit>0),.0)
soft=ly.blur((d1*(np.pad((hit>0).astype(np.float32),((0,H-y1),(0,W-x1)))[...,None])).astype(np.float32),.8*sc)
out=w*(1-full_hit)+soft
ly.write_png(a[0]+".png",np.clip(out,0,1)); subprocess.run(["ffmpeg","-loglevel","error","-y","-i",a[0]+".png","-vf",GRADE,a[0]+"_graded.png"],check=True)
G=png(a[0]+"_graded.png"); l=G@np.array([.2126,.7152,.0722],np.float32)
front=np.zeros((H,W),bool); front[:y1,:x1]=hit==1; er=front.copy()
for dx,dy in ((2,0),(-2,0),(0,2),(0,-2)): er&=np.roll(front,(dy*sc,dx*sc),(0,1))
xs=np.nonzero(er.any(0))[0]; print("faces graded luma by column:"," ".join("%d:%.0f"%(x*100/W,l[:,x][er[:,x]].mean()) for x in xs[::max(1,len(xs)//14)]))
print("faces luma mean %.0f p5 %.0f p95 %.0f; rgb %s"%(l[er].mean(),np.percentile(l[er],5),np.percentile(l[er],95),G[er].mean(0).round()))
wl=np.zeros((H,W),bool); wl[:y1,:x1]=(hit==0)&onwall; print("bare wall sim/base display ratio (want 1): %.2f"%(d0[:y1,:x1][onwall].mean()/base[:y1,:x1][onwall].mean()), "side luma %.0f"%l[np.pad(hit==2,((0,H-y1),(0,W-x1)))].mean())
ys,xs=np.nonzero(np.pad(hit>0,((0,H-y1),(0,W-x1)))); print("letters' box: x %.1f..%.1f%% y %.1f..%.1f%%"%(xs.min()*100/W,xs.max()*100/W,ys.min()*100/H,ys.max()*100/H))
