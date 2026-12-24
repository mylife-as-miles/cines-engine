"""A rough software look at a stage without Cycles: camera rays, direct light with shadow rays, a flat dome, mean
pigments. For composition, shadows and exposure only.  sw.py -- stage W cam[,cam] out.npz"""
import sys, os, math, time; sys.dont_write_bytecode=True
R="/home/user/cines-engine/claude-youtube/"; ST=R+"521-days-missing/scenes"; H="$WORK/ext"
sys.path[:0]=[ST+"/stages",ST,R+"noir-kit",H]
import bpy, importlib, numpy as np, setkit as sk
from mathutils import Vector
import skyview as sv
from look import fwd
a=sys.argv[sys.argv.index("--")+1:]; stage,W0,specs=a[0],int(a[1]),a[2].split(",")
t0=time.time(); sk.reset(); mod=importlib.import_module(stage); mod.build(cast=False); print("built %.0f"%(time.time()-t0),flush=True)
sc=bpy.context.scene
ALB={"siding":(.70,.51,.19),"siding far":(.42,.2,.15),"siding far 2":(.62,.36,.27),"trim paint":(.78,.69,.50),"post paint":(.78,.69,.50),"door paint":(.37,.058,.026),
"door panel paint":(.34,.05,.023),"door far":(.1,.23,.25),"shingles":(.115,.062,.045),"concrete":(.34,.27,.19),"concrete far":(.36,.30,.22),"ground":(.30,.165,.095),"ridge flashing":(.47,.52,.56),"power line in the moon":(.42,.5,.62),"insulator":(.13,.3,.31),"stoop concrete":(.36,.3,.22),"corrugated":(.36,.115,.06),"car glass":(.02,.03,.045),"dirt":(.30,.165,.095),"gravel":(.36,.24,.17),"drive":(.32,.19,.12),
"asphalt":(.075,.066,.062),"pole wood":(.24,.17,.12),"post wood":(.25,.18,.125),"dry grass":(.46,.30,.10),"dry grass shade":(.32,.26,.09),"cheatgrass":(.44,.235,.095),"rabbitbrush":(.36,.30,.075),"sage sprigs":(.30,.35,.25),
"sage":(.13,.16,.105),"sage far":(.24,.27,.18),"rabbitbrush far":(.36,.27,.10),"juniper":(.05,.09,.04),"stones":(.35,.24,.17),"word paint":(.66,.61,.51),"word paint small":(.66,.61,.51),
"power line":(.03,.034,.046),"galvanised":(.40,.42,.43),"dark metal":(.062,.04,.03),"car paint dark":(.02,.062,.05),"dark pane":(.02,.03,.045),"dusty glass":(.03,.04,.05),"fence wire":(.46,.38,.30),"t-post steel":(.075,.12,.075)}
unk={}
def alb(m):
    n=m.name.split(".")[0] if m else "none"
    if n in ALB: return ALB[n]
    if n.startswith("hills"): return (.255,.125,.08)
    b=None
    if m and m.node_tree:
        for x in m.node_tree.nodes:
            if x.type=="BSDF_PRINCIPLED" and not x.inputs["Base Color"].is_linked: b=tuple(x.inputs["Base Color"].default_value[:3])
    unk[n]=b; return b or (.3,.25,.2)
def lights(dg):
    L=[]
    for o in sc.objects:
        if o.type!="LIGHT" or o.hide_render or (o.data.type=="AREA" and o.data.cycles.is_portal): continue
        d=o.data; q=o.matrix_world; z=(q.to_3x3()@Vector((0,0,-1))).normalized(); c=np.array(d.color[:])
        L.append((d.type,np.array(q.translation[:]),np.array(z[:]),c,d.energy,d,o.name,q.copy()))
    return L
out={}
GL=set()
def cast(dg,o,d,dist=1e6):
    """ray_cast that looks through clear panes"""
    for _ in range(6):
        h=sc.ray_cast(dg,o,d,distance=dist)
        if not h[0] or h[4].name not in GL: return h
        t=(h[1]-o).length+.0015; o=h[1]+d*.0015; dist=max(dist-t,1e-4)
    return h
for o_ in sc.objects:
    if o_.type=='MESH' and o_.data.materials and o_.data.materials[0] and 'basement glass' in o_.data.materials[0].name: GL.add(o_.name)
print('panes',sorted(GL)[:6],flush=True)
for sp in specs:
    q_=sp.split("@"); n=q_[0]; W=int(q_[1]) if len(q_)>1 else W0; Hh=W*9//16
    reg=[float(v) for v in q_[2].split(":")] if len(q_)>2 else [0,1,0,1]
    I0,I1,J0,J1=int(reg[0]*W),int(reg[1]*W),int(reg[2]*Hh),int(reg[3]*Hh)
    c=mod.CAMERAS[n]; t1=time.time()
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=None); cam["stage_camera"]=n; cam.data.shift_y=c.get("shift_y",0)
    mod.apply_camera(mod.which_camera())
    for o in sc.objects:
        o.hide_viewport=o.hide_render or "halo" in o.name
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); LL=lights(dg)
    D=sv.rays(c["loc"],c["aim"],c["lens"],c.get("shift_y",0),W); D=D*1.0
    shot,tm=mod.STATE["shot"],mod.STATE["time"]
    spec=mod.mt.SKY["road_far"] if (tm=="night" and shot=="road_far") else mod.mt.SKY[tm]
    img=sv.draw(spec,D,2.2*36/c["lens"]/W/1.6)
    dome=spec["dome"]; up,hz,gr=[np.array(x) for x in dome]
    eye=Vector(c["loc"]); depth=np.full((Hh,W),1e9); rng=np.random.RandomState(0)
    ids=np.zeros((Hh,W),np.uint8)
    for j in range(J0,J1):
        for i in range(I0,I1):
            d=Vector(D[j,i]); ok,loc,nrm,idx,ob,_=cast(dg,eye,d)
            if not ok: continue
            if "halo" in ob.name: continue
            me=ob.data; m=None
            if ob.type=="MESH":
                if len(me.materials): m=me.materials[min(me.polygons[idx].material_index,len(me.materials)-1) if (len(me.materials)>1 and idx<len(me.polygons)) else 0]
            elif ob.material_slots: m=ob.material_slots[0].material
            mn=m.name if m else ""
            em=None
            if m and m.node_tree:
                e=[x for x in m.node_tree.nodes if x.type=="EMISSION"]
                if e and "lens" in mn or "screen" in mn: em=np.array(e[0].inputs[0].default_value[:3])*e[0].inputs[1].default_value if e else None
            depth[j,i]=(loc-eye).length
            if em is not None: img[j,i]=em; continue
            if nrm.dot(d)>0: nrm=-nrm
            ids[j,i]=1 if ob.name.startswith('word_') else 2 if 'wall_' in ob.name or 'gable' in ob.name else 3 if ob.name.startswith(('ground','verge','shoulder')) else 4 if 'road' in ob.name else 5
            blade=any(k in mn for k in ("grass","brush","sprig")) and "far" not in mn
            A=np.array(alb(m)); N=np.array(nrm[:]); P=np.array(loc[:]); o=loc+nrm*.004
            nz=N[2]; amb=(up*(.5+.5*nz)+hz*.35*(1-abs(nz))+gr*(.5-.5*nz))*math.pi*.8
            E=amb.copy()
            for (ty,lp,lz,lc,en,ld,ln,q) in LL:
                if ty=="SUN": v=-lz; dist=None; I=en
                else:
                    p=lp
                    if ty=="AREA": p=np.array((q@Vector(((rng.rand()-.5)*ld.size,(rng.rand()-.5)*ld.size_y,0)))[:])
                    v=p-P; r=np.linalg.norm(v); v=v/r; dist=r
                    if ty=="AREA": I=en/math.pi*max(0,-v@lz)/r**2
                    else: I=en/(4*math.pi)/r**2
                    if ty=="SPOT":
                        cs=-v@lz; ch=math.cos(ld.spot_size/2)
                        if cs<=ch: continue
                        b=(1-ch)*ld.spot_blend; t=min(1,(cs-ch)/max(b,1e-6)); I*=t*t*(3-2*t)
                if I<1e-4: continue
                cs=N@v
                if blade: cs=max(cs,0)*.75+.30*abs(cs)+.12
                if cs<=0: continue
                h=cast(dg,o,Vector(v),(dist-.02) if dist else 1e6)
                if h[0] and h[4].visible_shadow:
                    if not blade or (h[1]-o).length>.03: continue
                E=E+lc*I*cs
            img[j,i]=A*E/math.pi
    for o in sc.objects:
        if "halo" not in o.name or o.hide_render: continue
        ce=np.array(o.matrix_world.translation[:]); nv=np.array((o.matrix_world.to_3x3()@Vector((0,0,1)))[:]); nv/=np.linalg.norm(nv); rad=o.scale[0]
        den=D@nv; den=np.where(np.abs(den)<1e-6,1e-6,den); tt=((ce-np.array(c["loc"]))@nv)/den; hit=np.array(c["loc"])+D*tt[...,None]; r=np.linalg.norm(hit-ce,axis=-1)/rad; f=np.clip(1-r,0,1)
        k=(.3*f**2.6+.7*f**14)*1.1*(tt>0)*(tt<depth+1); img=np.nan_to_num(img+np.nan_to_num(k)[...,None]*np.array(mod.mt.LAMP))
    lm=fwd(np.clip(img,0,40))@np.array([.2126,.7152,.0722])
    for k,nm in ((1,'word'),(2,'walls'),(3,'ground'),(4,'road')):
        q=lm[ids==k]
        if q.size: print('   ',nm,'luma mean %.0f p10 %.0f p90 %.0f'%(q.mean(),np.percentile(q,10),np.percentile(q,90)))
    out[n]=img[J0:J1,I0:I1]; np.savez(H+'/sw_'+n+('_crop' if len(q_)>2 else '')+'.npz',**{n:out[n]}); print(n,"%.0f s"%(time.time()-t1),flush=True)
print("unknown materials",unk)
