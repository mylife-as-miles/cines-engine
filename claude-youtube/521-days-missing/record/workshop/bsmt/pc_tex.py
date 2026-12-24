"""The close wool's surface, tried in numpy alone at the final's scale (2560 wide): twist, fibres and nap over the modelled yarns."""
import sys, types, math, time, subprocess
S="$WORK/bsmt/"; sys.modules["bpy"]=types.ModuleType("bpy"); ll=types.ModuleType("light_layers"); sys.modules["light_layers"]=ll
import numpy as np; from PIL import Image
def agx(rgb,ex):
    M=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]); c=np.clip(rgb*2**ex,1e-10,None)@M.T
    x=np.clip((np.log2(c)+12.47393)/16.5,0,1); x=15.5*x**6-40.14*x**5+31.96*x**4-6.868*x**3+.4298*x**2+.1191*x-.00232; return np.clip(x@np.linalg.inv(M).T,0,1)
ll.view=lambda r,ex:agx(r,ex); ll.write_png=lambda p,a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(p)
src=open(S+"pc_sk.py").read()
src=src.replace("al=al*(1-red[...,None])","al,N=SURF(a,b,uu,vv,y,al,hgt,N,c,dye)\n    al=al*(1-red[...,None])")
exec(compile(src,"pc_sk","exec"))
PERM=np.random.RandomState(1).permutation(4096).astype(np.int32); GR=np.random.RandomState(2).normal(size=(4096,3)); GR/=np.linalg.norm(GR,axis=1,keepdims=True)
def perlin(p):
    i=np.floor(p).astype(np.int64); f=p-i; w=f*f*f*(f*(f*6-15)+10); out=0.
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=PERM[(PERM[(PERM[(i[...,0]+dx)&4095]+i[...,1]+dy)&4095]+i[...,2]+dz)&4095]; g=GR[h]; q=(f-np.array([dx,dy,dz])); out=out+(g*q).sum(-1)*(w[...,0] if dx else 1-w[...,0])*(w[...,1] if dy else 1-w[...,1])*(w[...,2] if dz else 1-w[...,2])
    return out*1.5
def noise(x,y,z,scale,detail=2.,rough=.5):
    """as Blender's noise texture (Fac, normalised)"""
    p=np.stack([np.broadcast_to(v,x.shape) for v in (x,y,z)],-1)*scale; s=amp=0.; a=1.
    for o in range(int(detail)+1): s=s+a*perlin(p*2.**o+o*17.3); amp+=a; a*=rough
    return np.clip(.5+.5*s/amp,0,1)
mr=lambda x,a,b,c,d:c+(d-c)*np.clip((x-a)/(b-a),0,1)
mix=lambda k,A,B:A*(1-k)[...,None]+B*k[...,None]
def old(a,b,u,v,y,al,hgt,N,c,dye):
    nr=bc._table(y[2],6,0.,9.); ac,ln=y[3],y[4]; e=bc.END+v
    tw=noise(ac+.30*ln,.24*ln,nr,4.2,4,.66); nap=noise(u+.9,e,0*u,900.,5,.75); fl=noise(u+.9,.22*e,0*u,1500.,2,.6)
    col=mix(dye*1.,c*.80,c*1.16); col=mix(mr(hgt,.58,.86,.60,0.),col,c*.42); col=mix(mr(tw,.28,.47,.46,0.),col,c*.50); col=mix(mr(tw,.50,.72,0.,.50),col,c*1.45); col=mix(mr(nap,.35,.68,0.,.32),col,c*1.42); col=mix(mr(fl,.62,.72,0.,.45),col,c*.34); return col,N
def bumped(h,a,b,N,k):
    e=.00006; ha,hb=(h(a+e,b)-h(a-e,b))/(2*e),(h(a,b+e)-h(a,b-e))/(2*e); g=np.stack([ha,hb,0*ha],-1); g-=N*(N*g).sum(-1,keepdims=True); M=N-k*g; return M/np.linalg.norm(M,axis=-1,keepdims=True)
def place(a,b):
    u,v=bc.to_weave(a,b); du=.00042*bc.waves(u,v,41,.05); dv=.00042*bc.waves(u,v,43,.05); u,v=u-du,v-dv; return u,v,bc.yarns(u,v)
if __name__=="__main__":
    k=np.array([-.846,.961,.82]); aim=np.array([-.03,-.02,.05]); L=[dict(kind="p",at=k,W=170,rgb=(.84,.93,.86),axis=aim-k,cone=math.radians(16.5),blend=.85),dict(kind="amb",E=.10,rgb=(.8,.8,.55))]; hal=dict(kind="p",at=np.array([0,0,Z+.055]),W=.85,rgb=(1.,.3,.03))
    def go(name,surf,on=True,win=(1660,930,1980,1110),ss=3):
        global SURF; SURF=surf; t=time.time(); w=tuple(v*ss for v in win); r=strips(2560*ss,1440*ss,w,L+([hal] if on else []),dict(floor=1.),1.5 if on else 0.,rows=180,gain=1.12); h_,w_=r.shape[:2]; r=r.reshape(h_//ss,ss,w_//ss,ss,3).mean((1,3)); save(r,name,grade=False); Image.open(S+name).resize((960,540),Image.LANCZOS).save(S+name); print(name,"%.0f s"%(time.time()-t),flush=True)
    go("s0.png",old)
