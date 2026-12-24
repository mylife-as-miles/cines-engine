import numpy as np, math, sys
from PIL import Image, ImageDraw
from wire import Cam, rotz, boxsegs, S
D=np.load(S+"teen_pts2.npz"); TURN=-46.0
T=D["T"]; P=rotz(D["P"],TURN).astype(np.float32); N=rotz(D["N"],TURN).astype(np.float32)
c=rotz(D["c"][None],TURN)[0]; n=rotz(D["n"][None],TURN)[0]; t_=math.radians(TURN); FR=np.array([math.sin(t_),-math.cos(t_),0]); LEFT=np.array([-FR[1],FR[0],0])
ALB={0:(.2,.2,.2),1:(.10,.10,.10),2:(.17,.17,.175),3:(.12,.12,.125),4:(.12,.12,.12),5:(.2,.2,.2),6:(.01,.01,.01)}
A=np.array([ALB[k] for k in range(7)],np.float32)[T]
def vis(L,res=500):
    d=P-L; r=np.linalg.norm(d,axis=1); u=np.arctan2(d[:,1],d[:,0]); v=np.arcsin(np.clip(d[:,2]/r,-1,1))
    m=(P.mean(0)-L); u0=math.atan2(m[1],m[0]); u=(u-u0+np.pi)%(2*np.pi)-np.pi
    def nrm(a): lo,hi=np.percentile(a,.01),np.percentile(a,99.99); return np.clip((a-lo)/(hi-lo+1e-9)*(res-1),0,res-1).astype(int)
    k=nrm(v)*res+nrm(u); zb=np.full(res*res,1e9,np.float32); np.minimum.at(zb,k,r.astype(np.float32)); return r<=zb[k]+.02
def point(L,W,rgb):
    L=np.asarray(L,float); d=L-P; r2=(d*d).sum(1); nl=np.einsum("ij,ij->i",N,d/np.sqrt(r2)[:,None]); nl=np.where(T==1,.35+.5*np.abs(nl),np.clip(nl,0,1))
    return (W/(4*math.pi**2)*nl/r2*vis(L))[:,None]*np.array(rgb)
def run(lights,cam,crop,name,zoom=4,expo=-.75):
    E=sum(point(*l) for l in lights)+np.array([.010,.0125,.016])*1.2
    rad=(E*A*2**expo)*1.0; q=cam.p(P)*[960*zoom,540*zoom]; z=(P-cam.C)@cam.f; x0,y0,x1,y1=[int(v*zoom) for v in crop]; W,H=x1-x0,y1-y0
    x=q[:,0].astype(int)-x0; y=q[:,1].astype(int)-y0; ok=(x>=0)&(y>=0)&(x<W)&(y<H); im=np.tile(np.array([.022,.029,.038]),(W*H,1))
    k=(y*W+x)[ok]; o=np.argsort(-z[ok]); im[k[o]]=rad[ok][o]; v=np.clip(im.reshape(H,W,3),1e-6,None)
    lum=(v@[.21,.72,.07])[:,:,None]; v=v+np.clip(lum-.15,0,None)*.25; out=np.clip(1.02*(v/(v+.16))**.82,0,1)*235
    Image.fromarray(out.astype(np.uint8)).save(S+name)
C=lambda az,d,h:(math.sin(math.radians(az))*d,-math.cos(math.radians(az))*d,h)
call=Cam(C(164,4.4,.95),(-0.42,-0.2,.93),35); wide=Cam(C(165,5.5,.45),(-0.55,-.2,.80),27)
cold=(.62,.78,1.); am=(1.,.19,0.); up=np.array([0,0,1.])
if __name__=="__main__":
    for nm,cm in (("call",call),("wide",wide)):
        q=cm.p(P); print(nm,"x %.3f-%.3f y %.3f-%.3f h %.3f"%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),np.ptp(q[:,1])))
    print("c",c,"n",n,"front",FR,"left",LEFT)
    rim=((-2.3,-1.3,2.2),260,cold); glow=((-1.45,-2.0,1.96),230*4,cold); fill=((2.0,2.6,2.2),60,cold)
    scr=(c+n*.02,2.4,am); a1=(c+FR*.10+up*.08,3,am); a2=(c+FR*.28+LEFT*.24+up*.10,3,am)
    names="abcde"
    for nm,L in zip(names,([rim],[glow],[scr,a1],[a2],[rim,glow,fill,scr,a1,a2])): run(L,call,(320,290,500,490),f"s_{nm}.png")
    ims=[Image.open(S+f"s_{k}.png") for k in names]; w,h=ims[0].size; o=Image.new("RGB",(w*3+20,h*2+10)); [o.paste(i,((j%3)*(w+10),(j//3)*(h+10))) for j,i in enumerate(ims)]; o.save(S+"sh.png")
