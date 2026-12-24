"""No render: the principled hair lobes (Chiang) evaluated on the strands the camera sees, for one light, in both shots."""
import sys, math, numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0]=[R, R+"/..", R+"/../../../noir-kit"]
import bpy, setkit as sk
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import gc, resource
S_="$WORK/gmr/"
sk.reset()
import gamer_room as g, gamer_room_set as st
g.build(cast=True)

def strands(o):
    dg=bpy.context.evaluated_depsgraph_get(); d=o.evaluated_get(dg).data
    P=np.empty(len(d.points)*3,np.float32); d.points.foreach_get("position",P); P=P.reshape(-1,3)
    M=np.array(o.matrix_world,np.float32); P=P@M[:3,:3].T+M[:3,3]
    off=np.empty(len(d.curves)+1,np.int32); d.curve_offset_data.foreach_get("value",off)
    end=np.zeros(len(P),bool); end[off[1:]-1]=True
    i=np.where(~end)[0]; T=P[i+1]-P[i]; L=np.linalg.norm(T,axis=1); k=L>1e-6
    return ((P[i]+P[i+1])/2)[k], (T[k]/L[k][:,None])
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

KEEP=("h_lamp","h_console","k_upper","k_lightrail","k_ud")
for z,obs in list(st.ZONES.items()):                                        # the rooms are not needed here: give the memory back
    keep=[o for o in obs if o.name.startswith(KEEP)]
    for o in obs:
        if o not in keep and o.type!="LIGHT": bpy.data.objects.remove(o)
    st.ZONES[z]=keep
bpy.data.orphans_purge(do_recursive=True); gc.collect()
NOSH={"h_lamp","h_top","t_a","t_b","t_c","t_d"}
hc=(.146,-.106,1.042)
for n,p in dict(t_a=(.15,-1.25,1.15),t_b=(.15,-1.25,.80),t_c=(.15,-1.10,1.60),t_d=(-.45,-1.25,.95),t_e=(.30,.90,2.0),t_f=(.55,1.3,1.10)).items():
    st.area(n,p,(.3,.3),1.0,st.GOLD,120,aim=hc); g.WATTS["parent_call"][n]=1.0
def bvh(objs):
    dg=bpy.context.evaluated_depsgraph_get(); out=[]
    for o in objs:
        if o.type not in ("MESH","CURVE") or not o.visible_shadow or any(k in o.name.lower() for k in ("haze","pane","brow","lash")): continue
        ev=o.evaluated_get(dg); me=ev.to_mesh()
        if me is None or not len(me.polygons): continue
        a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",a); M=np.array(o.matrix_world,np.float32); V=a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        out.append(BVHTree.FromPolygons(V.tolist(),[tuple(p.vertices) for p in me.polygons])); ev.to_mesh_clear()
    return out
def blocked(ts,p,w,d):
    return any(t.ray_cast(p,w,d)[0] is not None for t in ts)
def place(cam):
    for n,v in g.WATTS[cam].items(): pass
rng=np.random.default_rng(3)
for cam,key in (("parent","stand"),("parent_call","call")):
    c=g.CAMERAS[cam]; folk=g._CAST[key]["objects"]; o=[o for o in folk if o.type=="CURVES"][0]; P,T=strands(o)
    eye,aim=np.array(c["loc"],float),np.array(c["aim"],float); x,y,z=zbuf(P,eye,aim,None)
    fx=c["lens"]/36*960; px=(480+x*fx).astype(int); py=(270-y*fx).astype(int)
    B=3; idx=(py//B)*400+(px//B); zmin=np.full(400*200,1e9); np.minimum.at(zmin,idx,z); vis=np.where(z<zmin[idx]+.004)[0]
    if len(vis)>5000: vis=rng.choice(vis,5000,replace=False)
    room,man=bvh(st.ZONES[c["zone"]]),bvh([q for q in folk if q.type=="MESH"]); Pv,Tv=P[vis],T[vis]; wo=eye-Pv; wo/=np.linalg.norm(wo,axis=1)[:,None]
    n=np.zeros(200*400); np.add.at(n,idx[vis],1); res={}
    for ln,li in st.LIGHTS.items():
        if ln not in g.WATTS[cam] and ln.rstrip("0123456789") not in g.WATTS[cam]: continue
        rc=li.light_linking.receiver_collection
        if rc and o.name not in [q.name for q in rc.objects]: continue
        d=li.data; M=np.array(li.matrix_world); col=np.array(d.color); smp=[]
        if d.type=="POINT": smp=[(M[:3,3],None)]
        else:
            sx,sy=d.size,(d.size_y if d.shape in ("RECTANGLE","ELLIPSE") else d.size); nx,ny=(max(1,min(5,round(q/.25))) for q in (sx,sy))
            smp=[(M[:3,3]+M[:3,0]*((i+.5)/nx-.5)*sx+M[:3,1]*((j+.5)/ny-.5)*sy,-M[:3,2]) for i in range(nx) for j in range(ny)]
        own=np.ones(len(Pv))
        if ln not in NOSH:                                                   # the hair's own shade, once per light
            L=M[:3,3]; lx,ly,lz=zbuf(P,L,P.mean(0),None); dm=lz.mean(); q=np.clip((ly*dm/.0026).astype(int)+400,0,799)*800+np.clip((lx*dm/.0026).astype(int)+400,0,799); lm=np.full(800*800,1e9); np.minimum.at(lm,q,lz)
            own=np.exp(-(lz-lm[q])[vis]/.006)
        tot=np.zeros((len(Pv),3))
        for L,ax in smp:
            wi=L-Pv; D=np.linalg.norm(wi,axis=1); wi=wi/D[:,None]
            if ax is None: E=1/(4*np.pi*D**2)
            else:
                cl=np.maximum(-(wi*(ax/np.linalg.norm(ax))).sum(1),0); E=cl/(np.pi*D**2)/len(smp); a=d.spread/2
                if d.spread<3.14: E=E*np.maximum((math.tan(a)-np.sqrt(1-cl**2)/np.maximum(cl,1e-4))/(math.tan(a)-a),0)
            sh=own.copy()
            for i in np.where((E*own)>1e-5)[0]:
                p,w=Vector(Pv[i]+wi[i]*.004),Vector(wi[i])
                if blocked(room,p,w,D[i]-.06 if ln!="h_lamp" else D[i]-.01) or (ln not in NOSH and blocked(man,p,w,D[i]-.02)): sh[i]=0.
            tot+=hair(Tv,wi,wo)*(E*sh)[:,None]
        im=np.zeros((200*400,3)); np.add.at(im,idx[vis],tot*col*2**-1.2); res[ln]=(im/np.maximum(n,1)[:,None]).reshape(200,400,3)      # per watt, exposure in
    np.savez(S_+f"hc_{cam}.npz",n=n.reshape(200,400),**res); print("RESULT",cam,{k:round(float(q[...,0][n.reshape(200,400)>0].mean()*1000),3) for k,q in res.items()},"mean red per watt x1000",flush=True)
print("RESULT peak memory MB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
