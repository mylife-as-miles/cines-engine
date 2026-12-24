"""numpy sketch of the close frame: rays against the analytic cloth, the phone as a slab, AgX + the film's grade"""
import sys, math, subprocess, time, os
S="$WORK/bsmt/"; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/"
sys.path[:0]=[S,S+"new",R+"../../noir-kit",R+"stages"]
import bpy, numpy as np
import light_layers as ll
import basement_room_close as bc
from basement_room_mats import STRIPES, RED
GRADE=("curves=r='0/0.010 0.25/0.232 0.5/0.518 0.78/0.822 1/0.995':g='0/0.014 0.25/0.236 0.5/0.505 0.78/0.795 1/0.980':b='0/0.032 0.25/0.250 0.5/0.492 0.78/0.755 1/0.945',eq=saturation=1.16,format=rgb24,vignette=angle=PI/5.6,noise=alls=4:allf=u")
Z=.0935
def H(a,b,relief=True):
    e=bc.edge(a); a_,b_,z=bc.sheet(a,np.minimum(b,e))
    over=b>e
    if relief:
        u,v=bc.to_weave(a,b); du=.00042*bc.waves(u,v,41,.05); dv=.00042*bc.waves(u,v,43,.05); u,v=u-du,v-dv
        y=bc.yarns(u,v); z=z+y[0]; 
    else: y=None; u=v=None
    z=np.where(over,z-np.where(over,np.minimum((b-e)/.015,1)**2*.015+ (b>e+.015)*.08,0),z)
    return z,(u,v,y,over)
def frame(W,HH,win,lights,amb,disp,card=0.,gain=1.,wool=(.5,.262,.058)):
    eye,f,r,u=None,None,None,None
    loc,aim=bc.camera((0,0,Z)); eye=np.array([-loc[0],-loc[1],loc[2]]); aim=np.array([-aim[0],-aim[1],aim[2]]); f=(aim-eye)/np.linalg.norm(aim-eye); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    x0,y0,x1,y1=win; X,Y=np.meshgrid((np.arange(x0,x1)+.5)/W,(np.arange(y0,y1)+.5)/HH); d=f[None,None]*bc.LENS+r*((X-.5)*36)[...,None]-u*((Y-.5)*20.25)[...,None]; d/=np.linalg.norm(d,axis=-1,keepdims=True)
    z=np.full(X.shape,bc.WOOL_Z-.0004)
    for k in range(5): t=(z-eye[2])/d[...,2]; a,b=eye[0]+d[...,0]*t,eye[1]+d[...,1]*t; z=.5*z+.5*H(a,b)[0] if k>1 else H(a,b,False)[0]
    t=(z-eye[2])/d[...,2]; a,b=eye[0]+d[...,0]*t,eye[1]+d[...,1]*t; z,(uu,vv,y,over)=H(a,b)
    e=.00012; na=(H(a+e,b)[0]-H(a-e,b)[0])/(2*e); nb=(H(a,b+e)[0]-H(a,b-e)[0])/(2*e); N=np.stack([-na,-nb,np.ones_like(na)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    P=np.stack([a,b,z],-1); hgt=np.clip(1+y[0]/(2*bc.RISE+bc.ROUND),0,1); dye=bc._table(y[2],5,0,1)
    end=bc.END+(np.floor(vv/bc.PITCH)+.5)*bc.PITCH; red=np.max([np.abs(end-at)<h for at,h in STRIPES],0)*np.where(y[1],.62,.97)
    c=np.array(wool); al=c*(.80+.36*dye)[...,None]; k=np.clip((.75-hgt)/.6,0,1)*.42; al=al*(1-k)[...,None]+c*.42*k[...,None]; al*=1.06
    al=al*(1-red[...,None])+al*np.array([q/w for q,w in zip(RED,wool)])*red[...,None]
    out=np.zeros(P.shape); ao=.35+.65*hgt
    for L in lights:
        if L["kind"]=="amb": out+=np.array(L["rgb"])*L["E"]*ao[...,None]; continue
        v=np.array(L["at"])-P if "at" in L else np.broadcast_to(np.array(L["dir"],float),P.shape); dist=np.linalg.norm(v,axis=-1); l=v/dist[...,None]
        E=L["W"]/(4*math.pi*dist**2) if "at" in L else np.full(dist.shape,L["E"])
        if "axis" in L: ca=-(l@(np.array(L["axis"])/np.linalg.norm(L["axis"]))); E=E*np.clip((ca-math.cos(L["cone"]))/((1-math.cos(L["cone"]))*L["blend"]),0,1)**1.0
        vis=np.ones(dist.shape)
        for s in (.0003,.0006,.001,.0016,.0024,.0034,.005): zz=H(a+l[...,0]*s,b+l[...,1]*s)[0]; vis=np.minimum(vis,np.clip(1-(zz-(z+l[...,2]*s))/(.00018+.10*s),0,1))
        # the phone's own shadow
        for s in (.002,.005,.009,.014,.02): q=P+l*s; vis=np.minimum(vis,np.clip(bc.phone_distance(q[...,0],q[...,1])/.0012+.5+np.clip((q[...,2]-.0934)/.0015,0,1),0,1))
        out+=(np.clip((N*l).sum(-1),0,1)*E*vis)[...,None]*np.array(L["rgb"])
    rad=out*al/math.pi*gain
    fl=np.array([.10,.135,.125])*amb["floor"]/math.pi; rad=np.where(over[...,None]&(z<.06)[...,None],fl,rad)
    # the phone: glass, display, side
    tg=(Z-eye[2])/d[...,2]; ga,gb=eye[0]+d[...,0]*tg,eye[1]+d[...,1]*tg; dg=bc.phone_distance(ga,gb); h=math.radians(bc.HEAD); px,py=ga*math.cos(h)+gb*math.sin(h),-ga*math.sin(h)+gb*math.cos(h)
    rr=.0095; q=np.hypot(np.maximum(np.abs(px)-.0375+rr,0),np.maximum(np.abs(py)-.0775+rr,0))-rr; glass=q<0
    side=np.zeros(q.shape,bool)
    for zz in np.linspace(.0862,.0933,7): t2=(zz-eye[2])/d[...,2]; sa,sb=eye[0]+d[...,0]*t2,eye[1]+d[...,1]*t2; sx,sy=sa*math.cos(h)+sb*math.sin(h),-sa*math.sin(h)+sb*math.cos(h); side|=(np.hypot(np.maximum(np.abs(sx)-.0375+rr,0),np.maximum(np.abs(sy)-.0775+rr,0))-rr)<0
    rad=np.where((side&~glass)[...,None],np.array([.035,.036,.034]),rad)
    q2=np.hypot(np.maximum(np.abs(px)-.0345+.0068,0),np.maximum(np.abs(py)-.0745+.0068,0))-.0068; g=np.array([.004,.006,.0065])+card*np.array([.36,.61,.66])*np.clip(1-np.abs(px*.9+py*.25+.006)/.02,0,1)[...,None]*np.clip((py+.01)/.03,0,1)[...,None]
    rad=np.where(glass[...,None],g+np.where((q2<0)[...,None],disp,0.),rad)
    return rad.astype(np.float32)
def save(rad,name,grade=True,ex=-.6):
    ll.write_png(S+name,ll.view(rad,ex))
    if grade: subprocess.run(["ffmpeg","-loglevel","error","-y","-i",S+name,"-vf",GRADE,S+name.replace(".png","_g.png")],check=True)
def strips(W,HH,win,*a,rows=60,**k):
    """frame() a few rows at a time: a tenth of the memory"""
    x0,y0,x1,y1=win; return np.concatenate([frame(W,HH,(x0,y,x1,min(y+rows,y1)),*a,**k) for y in range(y0,y1,rows)],0)
