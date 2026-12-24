"""pv.py <pose> <out.png> <w> cam|aim|lens [cam|aim|lens ...]: shapes only, by casting rays (no render). From behind only."""
import bpy, sys, math, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import numpy as np
from mathutils import Vector
import cast_link
pose,out,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); H=W*9//16
bpy.ops.wm.read_factory_settings(use_empty=True); who=cast_link.place("teen",pose)
bpy.ops.mesh.primitive_plane_add(size=8)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
h=[o for o in who.objects if o.type=="CURVES"][0]; e=h.evaluated_get(dg); n=len(e.data.points); P=np.empty(n*3,np.float32); e.data.attributes["position"].data.foreach_get("vector",P); M=np.array(e.matrix_world); P=P.reshape(-1,3)@M[:3,:3].T+M[:3,3]
col={"hoodie":(150,90,120),"trousers":(90,120,170),"shoes":(210,205,195),"body":(225,170,140),"phone":(255,255,60),"scalp":(60,40,30)}
c0,nn=Vector((0,0,1)),Vector((0,0,1))
if os.environ.get("PHONE"):
    from mathutils import Matrix
    a,b=os.environ["PHONE"].split("|"); c0=Vector([float(v) for v in a.split(",")]); nn=Vector([float(v) for v in b.split(",")]).normalized()
    F=Vector((0,-1,0)); up=(F-nn*F.dot(nn)).normalized(); rt=up.cross(nn); ph=who.phones[0]; cn=c0-nn*0.004
    m=Matrix((rt,nn,up)).transposed().to_4x4(); m.translation=cn
    q=ph.matrix_world.inverted(); mid=sum((ph.matrix_world@Vector(v) for v in ph.bound_box),Vector())/8
    loc=sum((Vector(v) for v in ph.bound_box),Vector())/8; sc_=ph.matrix_world.to_scale()
    ph.parent=None; ph.matrix_world=m@Matrix.Diagonal((*sc_,1))@Matrix.Translation(-loc); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    print("phone dims",ph.dimensions,"at",tuple(round(v,3) for v in ph.matrix_world@loc))
sheets=[]
for job in sys.argv[4:]:
    a,b,l=job.split("|"); C=Vector([float(v) for v in a.split(",")]); A=Vector([float(v) for v in b.split(",")]); l=float(l)
    off=cast_link.check_teen(who,C)
    f=(A-C).normalized(); r=f.cross(Vector((0,0,1))).normalized(); u=r.cross(f)
    img=np.zeros((H,W,3),np.float32); dep=np.full((H,W),1e9,np.float32)
    for j in range(H):
        for i in range(W):
            d=(f+r*((i+.5)/W-.5)*36/l-u*((j+.5)/H-.5)*36*H/W/l); dn=d.normalized()
            ok,p,nr,_,o,_=sc.ray_cast(dg,C,dn)
            if not ok: continue
            k=next((v for q,v in col.items() if q in o.name),(120,120,115)); s=0.35+0.65*abs(nr.dot(dn))
            if "phone" in o.name and nr.dot(nn)>0.8: k=(255,60,255)
            img[j,i]=[v*s for v in k]; dep[j,i]=(p-C).dot(f)
    R=np.array([list(r),list(u),list(f)]); q=(P-np.array(C))@R.T; z=q[:,2]; m=z>0.02; X=((q[m,0]/z[m]*l/36+.5)*W); Y=((.5-q[m,1]/z[m]*l/36*W/H)*H); z=z[m]
    i,j=X.astype(int),Y.astype(int); g=(i>=0)&(i<W)&(j>=0)&(j<H); i,j,z=i[g],j[g],z[g]; o=np.argsort(-z); i,j,z=i[o],j[o],z[o]; v=z<dep[j,i]
    img[j[v],i[v]]=(35,24,18)
    sheets.append(img); print(job,"off",round(off),"screen angle",round(math.degrees(nn.angle(C-c0))),"screen px",int((np.abs(img-0)[...,0]>200).sum() if False else ((img[...,2]>80)&(img[...,1]<80)&(img[...,0]>80)).sum()))
a=np.concatenate(sheets,0).clip(0,255).astype(np.uint8)
im=bpy.data.images.new("o",a.shape[1],a.shape[0]); px=np.ones((a.shape[0],a.shape[1],4),np.float32); px[...,:3]=(a[::-1]/255.0); im.pixels.foreach_set(px.ravel()); im.filepath_raw=out; im.file_format="PNG"; im.save()
