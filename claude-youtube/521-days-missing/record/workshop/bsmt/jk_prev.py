"""The jacket without Blender: its grids as shaded points. jk_prev.py out.png [turn of the view, degrees]"""
import sys, types, math, numpy as np
from PIL import Image
S="$WORK/bsmt/"
for n in ("bpy","safe_room_mats"): sys.modules[n]=types.ModuleType(n)
m=types.ModuleType("mathutils"); m.Matrix=m.Vector=object; sys.modules["mathutils"]=m
sys.path.insert(0,S+"new"); sys.dont_write_bytecode=True
import safe_room_jacket as jk
J=-0.261
def up(P,k,close=False):
    from numpy import interp
    if close: P=np.concatenate([P,P[:,:1]],1)
    h,w=P.shape[:2]; a=np.linspace(0,h-1,(h-1)*k+1); b=np.linspace(0,w-1,(w-1)*k+1)
    i=np.minimum(a.astype(int),h-2); j=np.minimum(b.astype(int),w-2); f=(a-i)[:,None,None]; g=(b-j)[None,:,None]
    f=f*f*(3-2*f)*0+f; return (P[i][:,j]*(1-f)*(1-g)+P[i+1][:,j]*f*(1-g)+P[i][:,j+1]*(1-f)*g+P[i+1][:,j+1]*f*g)
parts=[]
(b,_),(h,_)=jk.body(J); parts+= [(b,(.62,.26,.42),False),(h,(.45,.2,.32),False)]
for sx,sd in ((-1,3),(1,8)):
    (p,_),(c,_)=jk.sleeve(J,sx,sd); parts+=[(p,(.62,.26,.42),True),(c,(.45,.2,.32),True)]
p,_=jk.hood(J); parts.append((p,(.66,.28,.45),False))
# the chair's back and seat as plain boxes
def box(x0,x1,y0,y1,z0,z1):
    out=[]
    for ax in range(3):
        for s in (0,1):
            u,v=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,60),indexing="ij"); q=np.zeros((60,60,3)); o=[i for i in range(3) if i!=ax]; lo=[x0,y0,z0]; hi=[x1,y1,z1]
            q[...,ax]=hi[ax] if s else lo[ax]; q[...,o[0]]=lo[o[0]]+u*(hi[o[0]]-lo[o[0]]); q[...,o[1]]=lo[o[1]]+v*(hi[o[1]]-lo[o[1]]); out.append(q)
    return out
for q in box(-.21,.21,-.205,.205,.432,.472)+box(-.19,.19,J-.0,J+.03,.61,.82): parts.append((q,(.3,.42,.40),False))
turn=float(sys.argv[2]) if len(sys.argv)>2 else None
E=np.array([1.46,-5.75,1.22]); C=np.array([-0.50,-1.74,0]); a=math.radians(24.0); d=E-C; eye=np.array([d[0]*math.cos(a)+d[1]*math.sin(a),-d[0]*math.sin(a)+d[1]*math.cos(a),d[2]])
if turn is not None: r=math.hypot(eye[0],eye[1]); eye=np.array([r*math.sin(math.radians(turn)),-r*math.cos(math.radians(turn)),eye[2]])
at=np.array([0,J,.58]); f=at-eye; D=np.linalg.norm(f); f/=D; R=np.cross(f,(0,0,1)); R/=np.linalg.norm(R); U=np.cross(R,f)
W,H=700,760; sc=W/0.86*D
img=np.zeros((H,W,3))+(.10,.14,.15); zb=np.full(H*W,1e9); L=np.array([.75,-.35,.55]); L/=np.linalg.norm(L); L2=np.array([-.8,-.1,.3]); L2/=np.linalg.norm(L2)
LW=lambda v:v
for P,col,cl in parts:
    k=6 if P.shape[0]>30 else 10
    Q=up(P,k,cl); du=np.gradient(Q,axis=0); dv=np.gradient(Q,axis=1); N=np.cross(du,dv); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-12)
    V=eye-Q; V/=np.linalg.norm(V,axis=2,keepdims=True); N=N*np.sign((N*V).sum(2,keepdims=True)); 
    s=.12+.75*np.maximum((N@L),0)+.28*np.maximum((N@L2),0)
    X=(Q-eye)@R; Y=(Q-eye)@U; Z=(Q-eye)@f; x=(W/2+X/Z*sc).ravel(); y=(H/2-Y/Z*sc).ravel(); z=Z.ravel(); c=(np.array(col)*s[...,None]).reshape(-1,3)
    for ox in (0,.5):
        xi=np.floor(x+ox).astype(int); yi=np.floor(y+ox).astype(int); ok=(xi>=0)&(xi<W)&(yi>=0)&(yi<H); id_=yi[ok]*W+xi[ok]; zz=z[ok]; o=np.argsort(-zz); id_=id_[o]; zz=zz[o]; cc=c[ok][o]
        w=zz<zb[id_]-1e-5; id_=id_[w]; zb[id_]=zz[w]; img.reshape(-1,3)[id_]=cc[w]
Image.fromarray(np.clip(img**(1/1.6)*255,0,255).astype(np.uint8)).save(sys.argv[1])
