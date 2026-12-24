import sys; S="$WORK/bsmt/"; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/"
sys.path[:0]=[S,R+"stages"]
import bpy, numpy as np, math, subprocess
from cam import Cam, rotz
import light_layers as ll
src=open(R+"shoot.py").read(); i=src.index("\nGRADE = ("); exec(src[i:src.index(")\n",i)+2]); GR=GRADE.split(",vignette")[0]
D=np.load(S+"teen_pts2.npz"); TURN=-46.
T=D["T"]; P=rotz(D["P"],TURN).astype(np.float32); N=rotz(D["N"],TURN).astype(np.float32)
c=rotz(D["c"][None],TURN)[0]; t_=math.radians(TURN); f=np.array([math.sin(t_),-math.cos(t_),0]); right=np.array([f[1],-f[0],0]); up=np.array([0,0,1.])
srgb=lambda h: tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5))
ALB={0:(.2,.2,.2),1:(.035,.018,.010),2:srgb('#7d3f63'),3:srgb('#33507e'),4:srgb('#d9d3c7'),5:(.45,.27,.19),6:(.01,.01,.01)}
A=np.array([ALB[k] for k in range(7)],np.float32)[T]
def vis(L,res=500):
    d=P-L; r=np.linalg.norm(d,axis=1); u=np.arctan2(d[:,1],d[:,0]); v=np.arcsin(np.clip(d[:,2]/r,-1,1)); m=P.mean(0)-L; u0=math.atan2(m[1],m[0]); u=(u-u0+np.pi)%(2*np.pi)-np.pi
    def nrm(a): lo,hi=np.percentile(a,.01),np.percentile(a,99.99); return np.clip((a-lo)/(hi-lo+1e-9)*(res-1),0,res-1).astype(int)
    k=nrm(v)*res+nrm(u); zb=np.full(res*res,1e9,np.float32); np.minimum.at(zb,k,r.astype(np.float32)); return r<=zb[k]+.02
def point(L,W,rgb,on=None):
    L=np.asarray(L,float); d=L-P; r2=(d*d).sum(1); nl=np.einsum("ij,ij->i",N,d/np.sqrt(r2)[:,None]); nl=np.where(T==1,.35+.5*np.abs(nl),np.clip(nl,0,1)); e=W/(4*math.pi**2)*nl/r2*vis(L)
    if on: e=e*np.isin(T,on)
    return e[:,None]*np.array(rgb)
C=lambda az,d,h:(math.sin(math.radians(az))*d,-math.cos(math.radians(az))*d,h)
call=Cam(C(164,4.4,.95),(-0.42,-0.2,.93),35)
MO=(.54,.84,.94);GL=(.47,.82,.92);BK=(.9,.92,1.)
def splat(lights,name,crop=(340,295,530,485),zoom=3,expo=-.75,cam=call):
    E=sum(point(*l) for l in lights)+np.array([.008,.0125,.013]); rad=E*A
    q=cam.p(P)*[960*zoom,540*zoom]; z=(P-cam.C)@cam.f; x0,y0,x1,y1=[int(v*zoom) for v in crop]; W,H=x1-x0,y1-y0; bi=np.einsum("ij,ij->i",N,cam.C-P)<0; keep=~bi|(T==1)
    im=np.tile(np.array([.012,.034,.038]),(W*H,1)); o=np.argsort(-z[keep]); X=q[keep][o]; R_=rad[keep][o]; KK=[];RR=[];OO=[]
    for dx in range(3):
        for dy in range(3):
            i=X[:,0].astype(int)-x0+dx; j=X[:,1].astype(int)-y0+dy; g=(i>=0)&(j>=0)&(i<W)&(j<H); KK.append((j*W+i)[g]); RR.append(R_[g]); OO.append(np.nonzero(g)[0])
    K=np.concatenate(KK);Q=np.concatenate(RR);O=np.argsort(np.concatenate(OO),kind="stable"); im[K[O]]=Q[O]
    ll.write_png(S+name,ll.view(im.reshape(H,W,3).astype(np.float32),expo))
def sheet(names,out):
    n=len(names); a=[x for m in names for x in ("-i",S+m)]
    subprocess.run(["ffmpeg","-loglevel","error","-y",*a,"-filter_complex","".join(f"[{i}]" for i in range(n))+f"hstack={n},{GR}",S+out],check=True)
