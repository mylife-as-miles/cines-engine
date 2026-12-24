"""No render: the principled hair lobes (Chiang) evaluated on the strands the camera sees, for one light, in both shots."""
import sys, math, numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0]=[R, R+"/..", R+"/../../../noir-kit"]
import bpy, setkit as sk
from mathutils import Vector
sk.reset()
import gamer_room as g, gamer_room_set as st
g.build(cast=True)
def strands(o):
    dg=bpy.context.evaluated_depsgraph_get(); d=o.evaluated_get(dg).data
    P=np.empty(len(d.points)*3,np.float32); d.points.foreach_get("position",P); P=P.reshape(-1,3)
    M=np.array(o.matrix_world); P=P@M[:3,:3].T+M[:3,3]
    f=np.array([c.first_point_index for c in d.curves]); n=np.array([c.points_length for c in d.curves])
    end=np.zeros(len(P),bool); end[f+n-1]=True
    i=np.where(~end)[0]; A,B=P[i],P[i+1]; T=B-A; L=np.linalg.norm(T,axis=1); k=L>1e-6
    return np.concatenate([(A+(B-A)*t)[k] for t in (.25,.75)]), np.concatenate([(T/np.maximum(L,1e-9)[:,None])[k]]*2)
def zbuf(P,eye,aim,res):
    """pixel index and depth from a pinhole at eye"""
    f=(aim-eye)/np.linalg.norm(aim-eye); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); q=P-eye; z=q@f
    return q@r/z, q@u/z, np.linalg.norm(q,axis=1)
def I0log(x):
    x=np.maximum(x,1e-6); return np.where(x>12, x+.5*(-np.log(2*np.pi)+1/x*0.25-np.log(x)), np.log(np.i0(np.minimum(x,12))))
def Mp(si,ci,so,co,v):
    iv=1/v; return np.exp(np.clip(I0log(ci*co*iv)-si*so*iv-iv+.6931+math.log(.5*iv),-60,20)) if v<=.1 else np.exp(-si*so*iv)*np.exp(I0log(ci*co*iv))/(math.sinh(iv)*2*v)
def Np(phi,p,s,go,gt):
    x=phi-(2*p*gt-2*go+p*np.pi); x=(x+np.pi)%(2*np.pi)-np.pi
    c=lambda a:1/(1+np.exp(-a/s)); e=np.exp(-np.abs(x)/s); return e/(s*(1+e)**2)/(c(np.pi)-c(-np.pi))
def fres(c,eta):
    c=np.clip(np.abs(c),0,1); G=eta*eta-1+c*c; s=np.sqrt(np.maximum(G,0)); A=(s-c)/(s+c); B=(c*(s+c)-1)/(c*(s-c)+1); return .5*A*A*(1+B*B)
RU,RV,ETA,ALP=.24,.45,1.55,-.035
v=(.726*RU+.812*RU**2+3.7*RU**20)**2; s=(.265*RV+1.194*RV**2+5.372*RV**22)*math.sqrt(math.pi/8)
fac=((((0.245*RV+5.574)*RV-10.73)*RV+2.532)*RV-0.215)*RV+5.969
SIG=(np.log(np.array([.039,.027,.019]))/fac)**2
def hair(T,wi,wo):
    si=np.clip((T*wi).sum(1),-1,1); so=np.clip((T*wo).sum(1),-1,1); ci,co=np.sqrt(1-si*si),np.sqrt(1-so*so)
    a=np.cross(T,[0.,0.,1.]); a/=np.maximum(np.linalg.norm(a,axis=1),1e-6)[:,None]; b=np.cross(T,a)
    phi=np.arctan2((wi*b).sum(1),(wi*a).sum(1))-np.arctan2((wo*b).sum(1),(wo*a).sum(1))
    al=lambda k,sg:(so*math.cos(k*ALP)+sg*co*math.sin(k*ALP), np.abs(co*math.cos(k*ALP)-sg*so*math.sin(k*ALP)))
    F=np.zeros((len(T),3)); H=np.linspace(-.92,.92,12)
    M0=Mp(si,ci,*al(2,-1),v); M1=Mp(si,ci,*al(1,1),.25*v); M2=Mp(si,ci,*al(4,1),4*v); M3=Mp(si,ci,so,co,4*v)
    ct=np.sqrt(1-(so/ETA)**2)
    for h in H:
        go=math.asin(h); sgt=np.clip(h*co/np.sqrt(ETA**2-so*so),-1,1); gt=np.arcsin(sgt)
        TT=np.exp(-SIG[None]*(2*np.sqrt(1-sgt**2)/ct)[:,None]); f=fres(co*math.sqrt(1-h*h),ETA)[:,None]
        A1=(1-f)**2*TT; A2=A1*TT*f; A3=A2*TT*f/(1-TT*f)
        F+=f*(M0*Np(phi,0,s,go,gt))[:,None]+A1*(M1*Np(phi,1,s,go,gt))[:,None]+A2*(M2*Np(phi,2,s,go,gt))[:,None]+A3*(M3/(2*np.pi))[:,None]
    return F/len(H)
out={}
for cam,key,light in (("parent","stand","h_hair"),("parent_call","call","k_hair")):
    c=g.CAMERAS[cam]; co=sk.camera(c["loc"],c["aim"],c["lens"],focus=c["focus"],fstop=c["fstop"]); co["stage_camera"]=cam; g.apply_camera(cam)
    o=[o for o in g._CAST[key]["objects"] if o.type=="CURVES"][0]; P,T=strands(o)
    eye,aim=np.array(c["loc"],float),np.array(c["aim"],float); x,y,z=zbuf(P,eye,aim,None)
    W=960; fx=c["lens"]/36*W; px=(W/2+x*fx).astype(int); py=(270-y*fx).astype(int)
    B=3; idx=(py//B)*400+(px//B); zmin=np.full(400*200,1e9); np.minimum.at(zmin,idx,z); vis=z<zmin[idx]+.004
    li=st.LIGHTS[light]; L=np.array(li.location); mx=P.mean(0)
    lx,ly,lz=zbuf(P,L,mx,None); li_i=((ly-ly.min())/.0022).astype(int)*2000+((lx-lx.min())/.0022).astype(int); lm=np.full(li_i.max()+1,1e9); np.minimum.at(lm,li_i,lz)
    shade=np.exp(-(lz-lm[li_i])/.006)
    Pv,Tv=P[vis],T[vis]; wi=L-Pv; d=np.linalg.norm(wi,axis=1); wi/=d[:,None]; wo=eye-Pv; wo/=np.linalg.norm(wo,axis=1)[:,None]
    F=hair(Tv,wi,wo)*(shade[vis]/d**2)[:,None]*np.array(st.GOLD)
    img=np.zeros((200*400,3)); n=np.zeros(200*400); np.add.at(img,idx[vis],F); np.add.at(n,idx[vis],1); img=(img/np.maximum(n,1)[:,None]).reshape(200,400,3); n=n.reshape(200,400)
    ys,xs=np.where(n>0); print(cam,"visible strands",vis.sum(),"head px x",xs.min()*B,xs.max()*B,"y",ys.min()*B,ys.max()*B,"light dist",d.mean().round(3))
    np.savez(f"$WORK/gmr/hb_{cam}.npz",img=img,n=n)
