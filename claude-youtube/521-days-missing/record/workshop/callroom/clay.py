"""Point-splat clay view of the stage's cameras (numpy, no render)."""
import sys, os, math, subprocess, time
R="/home/user/cines-engine/claude-youtube/521-days-missing/"
sys.path[:0]=[R+"../noir-kit",R+"scenes",R+"scenes/stages"]
import bpy, numpy as np
import setkit as sk
sk.reset()
t=time.time()
import call_room as cr
cr.build(True)
print("built",round(time.time()-t,1))
dg=bpy.context.evaluated_depsgraph_get()
rng=np.random.default_rng(1)
Ps,Ns,Cs=[],[],[]
SKIP={"night","room_haze","block_a","block_b"}
for o in bpy.context.scene.objects:
    if o.type not in("MESH","CURVE") or o.name in SKIP or "hair" in o.name and o.type!="MESH": continue
    ev=o.evaluated_get(dg)
    try: me=ev.to_mesh()
    except Exception: continue
    if me is None or not len(me.polygons): continue
    me.calc_loop_triangles()
    n=len(me.loop_triangles)
    T=np.empty(n*3,np.int32); me.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3)
    V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)
    M=np.array(ev.matrix_world); V=V@M[:3,:3].T+M[:3,3]
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]
    N=np.cross(b-a,c-a); A=np.linalg.norm(N,axis=1)/2; tot=A.sum()
    big=o.name.startswith(("wall","floor","ceil"))
    k=int(min(max(tot*(25000 if big else 160000),400),500000))
    if tot<=0: continue
    i=rng.choice(n,k,p=A/tot); u=rng.random((k,2)); f=u.sum(1)>1; u[f]=1-u[f]
    P=a[i]+(b[i]-a[i])*u[:,:1]+(c[i]-a[i])*u[:,1:]
    Ps.append(P.astype(np.float32)); Ns.append((N[i]/(2*A[i][:,None]+1e-12)).astype(np.float32))
    n0=o.name
    col=(1,.75,.45) if n0=="screen_laptop" else (1,.6,.1) if n0=="spk_lamp" else (.95,.95,1) if "Fitted_body" in n0 else (.55,.6,.75) if n0.startswith("agent_a") else (.55,.75,.6) if n0.startswith("agent_b") else (.8,.6,.6) if n0.startswith("agent_c") else (.35,.35,.4) if big else (.5,.55,.6) if n0.startswith("blind") else (.4,.33,.28) if n0.startswith("table") else (.3,.3,.33) if n0.startswith("chair") else (.6,.6,.6)
    Cs.append(np.tile(np.array(col,np.float32),(k,1)))
    ev.to_mesh_clear()
P=np.concatenate(Ps);N=np.concatenate(Ns);C=np.concatenate(Cs)
print("points",len(P),round(time.time()-t,1))
W,H=960,540
out=sys.argv[sys.argv.index("--")+1]
names=sys.argv[sys.argv.index("--")+2].split(",")
def view(n,c):
    loc=np.array(c["loc"]);d=np.array(c["aim"])-loc;d/=np.linalg.norm(d)
    r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d)
    Q=P-loc;z=Q@d;ok=z>.08
    x=(Q@r)[ok]/z[ok];y=(Q@u)[ok]/z[ok];zz=z[ok]
    k=W*c["lens"]/36
    px=W/2+x*k-c.get("shift_x",0)*W;py=H/2-(y*k-c.get("shift_y",0)*W)
    lam=np.abs(((-Q[ok]/np.linalg.norm(Q[ok],axis=1)[:,None])*N[ok]).sum(1))
    col=C[ok]*(.25+.75*lam)[:,None]
    img=np.full((H,W,3),.05,np.float32);zb=np.full(H*W,1e9,np.float32)
    for dx in (0,1):
        for dy in (0,1):
            ix=(px+dx).astype(int);iy=(py+dy).astype(int)
            g=(ix>=0)&(ix<W)&(iy>=0)&(iy<H)
            idx=iy[g]*W+ix[g];zg=zz[g];o=np.argsort(-zg)
            idx=idx[o];zg=zg[o]
            cur=np.full(H*W,1e9,np.float32);cur[idx]=zg
            buf=np.zeros((H*W,3),np.float32);buf[idx]=col[g][o]
            m=cur<zb-0.0;flat=img.reshape(-1,3);flat[m]=buf[m];zb[m]=cur[m]
    data=(np.clip(img,0,1)**.7*255).astype(np.uint8).tobytes()
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-i","-",f"{out}_{n}.png"],input=data,check=True)
if os.environ.get("CAMS"):
    exec(open(os.environ["CAMS"]).read())
for n in names: view(n,cr.CAMERAS[n])
#np.savez(out+"_pts.npz",P=P,N=N,C=C)
print("done",round(time.time()-t,1))
