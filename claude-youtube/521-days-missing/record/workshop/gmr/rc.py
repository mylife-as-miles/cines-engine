"""Ray-cast preview (no render): direct light only, flat albedo per material, AgX through save_render.
usage: rc.py outdir cams [W] [--nocast] """
import sys, os, time, inspect, math
import numpy as np
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages"
sys.path[:0]=[R, R+"/..", R+"/../../../noir-kit"]
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import setkit as sk
sk.reset()
import gamer_room as g
import gamer_room_mats as mt
if "GMR_TURN" in os.environ: g.STAND_TURN=float(os.environ["GMR_TURN"])
if "GMR_CX" in os.environ: g.CAMERAS["parent"]["loc"]=(float(os.environ["GMR_CX"]),2.95,1.42)
argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
out=argv[0]; cams=argv[1].split(","); W=int(argv[2]) if len(argv)>2 and argv[2].isdigit() else 320
H=W*9//16
CR=(0,1,0,1)
if "--crop" in argv:
    i=argv.index("--crop"); CR=tuple(float(v) for v in argv[i+1:i+5])
    H=int(W*9/16*(CR[3]-CR[2])/(CR[1]-CR[0]))
ALB={}
def wrap(fn):
    sig=inspect.signature(fn)
    def f(*a,**k):
        b=sig.bind(*a,**k); b.apply_defaults()
        cols=[v for v in b.arguments.values() if isinstance(v,tuple) and len(v)==3 and all(isinstance(x,(int,float)) for x in v)]
        if cols:
            c=np.array(cols[0]); 
            if "light" in b.arguments: c=(np.array(b.arguments["light"])+np.array(b.arguments["dark"]))/2
            ALB[b.arguments["name"]]=(c, float(b.arguments.get("strength",0.0) or 0.0))
        return fn(*a,**k)
    return f
for n in ("wall_paint","enamel","oak_floor","metal","chrome","laminate_counter","wall_tile","plastic","powder","ceramic","paper","fabric","chair_wood","oak_top","phone_back","lit_face","glow","runner","veneer","canvas","shade_fabric","soft_picture","fruit_skin","striped_cloth","night_pane","strip_glow"):
    setattr(mt,n,wrap(getattr(mt,n)))
if "GMR_PATCH" in os.environ: exec(os.environ["GMR_PATCH"])
t0=time.time(); g.build(cast="--nocast" not in argv); print("build",time.time()-t0,flush=True)
sc=bpy.context.scene
STONE={"phone":(.012,)*3,"cardigan":(.014,.175,.216),"trouser":(.042,.093,.246),"hair":(.069,.042,.027),"shoe":(.527,.254,.102),"sock":(.79,.69,.55),"top":(.87,.74,.55),"skin":(.45,.27,.19),"body":(.45,.27,.19)}
def albedo(m):
    if m is None: return np.array([.3]*3),0.0
    n=m.name
    for k,v in ALB.items():
        if n==k: return v
    for k,v in STONE.items():
        if k in n.lower(): return np.array(v),0.0
    return np.array([.3]*3),0.0
rng=np.random.default_rng(1)
for cam in cams:
    c=g.CAMERAS[cam]
    co=sk.camera(c["loc"],c["aim"],c["lens"],focus=c["focus"],fstop=c["fstop"]); co["stage_camera"]=cam
    g.apply_camera(cam); g.report_camera(cam,(1920,1080))
    dg=bpy.context.evaluated_depsgraph_get()
    V=[];F=[];FM=[];SM=[];off=0;mats=[];mi={};names=[];FO=[];shadow_off=set()
    for o in sc.objects:
        if o.hide_render or o.type not in ("MESH","CURVE","CURVES") or "haze" in o.name: continue
        ev=o.evaluated_get(dg)
        if o.type=="CURVES":
            d=ev.data; pts=np.empty(len(d.points)*3,np.float32); d.points.foreach_get("position",pts); pts=pts.reshape(-1,3)
            fl=np.array([(cc.first_point_index,cc.points_length) for cc in d.curves])
            M=np.array(o.matrix_world); pts=pts@M[:3,:3].T+M[:3,3]
            r=0.0009; vv=[];ff=[]
            for a,n in fl[::3]:
                p=pts[a:a+n:2]
                if len(p)<2: continue
                s=np.array([r,0,0]); k0=off+sum(len(x) for x in vv) if False else None
                vv.append(np.concatenate([p-s,p+s])); ff.append(len(p))
            base=off
            for n in ff:
                for i in range(n-1): F.append((base+i,base+i+1,base+n+i+1,base+n+i))
                base+=2*n
            nf=len(F)-len(FM)
            V.append(np.concatenate(vv)); off=base
            m=o.material_slots[0].material if o.material_slots else None
            key=("hair",o.name); 
            if key not in mi: mi[key]=len(mats); mats.append((np.array([.069,.042,.027]),0.0))
            FM+= [mi[key]]*nf; names.append(o.name); FO+=[len(names)-1]*nf
            continue
        me=ev.to_mesh()
        if me is None or not len(me.polygons): continue
        n=len(me.vertices); a=np.empty(n*3,np.float32); me.vertices.foreach_get("co",a); a=a.reshape(-1,3)
        M=np.array(o.matrix_world); a=a@M[:3,:3].T+M[:3,3]
        me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3)+off
        ix=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get("material_index",ix)
        ms=[s.material for s in o.material_slots] or [None]
        loc=[]
        for m in ms:
            key=m.name if m else None
            if key not in mi: mi[key]=len(mats); mats.append(albedo(m))
            loc.append(mi[key])
        names.append(o.name)
        vis=o.visible_camera
        F+=T.tolist(); FM+=[loc[min(i,len(loc)-1)] for i in ix]; FO+=[len(names)-1]*len(T)
        if not o.visible_shadow: shadow_off.add(len(names)-1)
        V.append(a); off+=n; ev.to_mesh_clear()
    V=np.concatenate(V); t=time.time()
    camhide=np.array([not bpy.data.objects[n].visible_camera for n in names])
    bv=BVHTree.FromPolygons(V.tolist(),F); print(cam,"tris",len(F),"bvh",round(time.time()-t,1),flush=True)
    FM=np.array(FM);FO=np.array(FO)
    # lights
    LS=[]
    for n,o in g.st.LIGHTS.items():
        if o.hide_render or o.data.energy<=0: continue
        if "GMR_ONLY" in os.environ and not n.startswith(os.environ["GMR_ONLY"]): continue
        rc=o.light_linking.receiver_collection
        inc=None
        if rc: inc={names.index(x.name) for x in rc.objects if x.name in names}
        LS.append((o,o.data,inc,np.array(o.data.color)*o.data.energy,np.array(o.matrix_world),n))
    scr=bpy.data.objects.get("screen_monitor")
    M=np.array(sc.camera.matrix_world); fr=[np.array(v) for v in sc.camera.data.view_frame(scene=sc)]
    sc.render.resolution_x,sc.render.resolution_y=1920,1080
    fr=[np.array(v) for v in sc.camera.data.view_frame(scene=sc)]
    tr,br,bl,tl=fr
    img=np.zeros((H,W,3),np.float32); idm=np.zeros((H,W),np.int32)-1; O=Vector(M[:3,3])
    t=time.time(); per={}
    for y in range(H):
        for x in range(W):
            u,v=CR[0]+(CR[1]-CR[0])*(x+.5)/W,CR[2]+(CR[3]-CR[2])*(y+.5)/H
            d=tl+(tr-tl)*u+(bl-tl)*v; d=M[:3,:3]@d; D=Vector(d).normalized()
            o0=O; 
            for _ in range(6):
                p,nn,fi,dist=bv.ray_cast(o0,D)
                if p is None or not camhide[FO[fi]]: break
                o0=p+D*1e-4
            if p is None: continue
            idm[y,x]=FO[fi]
            al,em=mats[FM[fi]]
            if em>0:
                img[y,x]=al*em; continue
            if nn.dot(D)>0: nn=-nn
            col=al*0.004; P=p+nn*4e-4
            for lo,ld,inc,E,LM,ln in LS:
                if inc is not None and FO[fi] not in inc: continue
                if ld.type=="AREA":
                    e=0.0; ns=3
                    A=ld.size*ld.size_y; ln_=Vector(-LM[:3,2])
                    for s in range(ns):
                        q=LM[:3,3]+LM[:3,0]*(rng.random()-.5)*ld.size+LM[:3,1]*(rng.random()-.5)*ld.size_y
                        L=Vector(q)-P; dd=L.length; L/=dd
                        cs=nn.dot(L); cl=-ln_.dot(L)
                        if cs<=0 or cl<=0: continue
                        h=bv.ray_cast(P,L,dd-1e-3)
                        if h[0] is not None and FO[h[2]] not in shadow_off: continue
                        k_=1.0
                        if ld.spread<3.1:
                            hs=ld.spread/2; th=math.tan(hs); k_=max(0.0,(th-math.sqrt(max(0,1-cl*cl))/cl)/(th-hs))
                        e+=k_*cs*cl/(dd*dd*math.pi)
                    e/=ns
                else:
                    e=0
                    L=Vector(LM[:3,3])-P; dd=L.length; L/=dd; cs=nn.dot(L)
                    if cs>0:
                        h=bv.ray_cast(P,L,dd-1e-3)
                        if h[0] is None or FO[h[2]] in shadow_off: e=cs/(4*math.pi*dd*dd)
                add=al*E*e/math.pi; col=col+add
            if scr is not None and not scr.hide_render:
                for s in range(3):
                    SM_=scr.matrix_world; q=SM_@Vector(((rng.random()-.5)*g.pr.SCREEN[0],(rng.random()-.5)*g.pr.SCREEN[1],0.002))
                    L=q-P; dd=L.length; L/=dd; cs=nn.dot(L); cl=-(SM_.to_3x3()@Vector((0,0,1))).normalized().dot(L)
                    if cs>0 and cl>0 and bv.ray_cast(P,L,dd-3e-3)[0] is None:
                        A=g.pr.SCREEN[0]*g.pr.SCREEN[1]; col=col+al*ALB["monitor_picture"][1]*A*cs*cl/(dd*dd)/math.pi/3
            img[y,x]=col
    print(cam,"shade",round(time.time()-t,1),flush=True)
    im=bpy.data.images.new(cam,W,H,float_buffer=True); im.colorspace_settings.name="Linear Rec.709"
    a=np.ones((H,W,4),np.float32); a[...,:3]=img[::-1]; im.pixels.foreach_set(a.ravel())
    sc.view_settings.view_transform="AgX"
    try: sc.view_settings.look="AgX - Base Contrast"
    except Exception: pass
    sc.view_settings.exposure=c.get("exposure",g.EXPOSURE); sc.render.image_settings.file_format="PNG"
    im.save_render(f"{out}/rc_{cam}.png",scene=sc)
    np.save(f"{out}/rc_{cam}_id.npy",idm); open(f"{out}/rc_{cam}_names.txt","w").write("\n".join(names))
    u,cnt=np.unique(idm,return_counts=True); k=np.argsort(-cnt)[:14]; print("  top:",[(names[u[i]] if u[i]>=0 else "-",round(cnt[i]/W/H*100,1)) for i in k],flush=True)
