"""pvset.py -- <stage> <cam> <out.png> <w>: the built set in plain shapes, by casting rays (no render, no lock). TWEAK as in shoot_held."""
import sys, os, importlib, math
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R+"/stages",R,R+"/../../noir-kit"]
import bpy, numpy as np, setkit as sk
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; stage,cam,out,W=a[0],a[1],a[2],int(a[3]); H=W*9//16
sk.reset(); mod=importlib.import_module(stage); exec(os.environ.get("TWEAK","")); mod.build(cast=True)
c=mod.CAMERAS[cam]; sc=bpy.context.scene
for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
f0=c.get("focus"); camo=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=f0 if f0 in bpy.data.objects else None,fstop=c.get("fstop",4)); camo["stage_camera"]=cam
if hasattr(mod,"apply_camera"):
    try: mod.apply_camera(cam)
    except Exception as e: print("apply",e)
for o in bpy.data.objects:                                        # rays see what is shown in the viewport
    if o.hide_render or not getattr(o,"visible_camera",True): o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
C=Vector(c["loc"]); A=Vector(c["aim"]); l=c.get("lens",35); f=(A-C).normalized(); r=f.cross(Vector((0,0,1))).normalized(); u=r.cross(f)
cols={}
def colour(o,i):
    k=(o.name,i)
    if k not in cols:
        v=(0.5,0.5,0.5)
        try:
            m=o.data.materials[i] if o.data.materials else None
            if m is not None:
                v=tuple(m.diffuse_color[:3])
                for n in (m.node_tree.nodes if m.node_tree else []):
                    if n.type=="BSDF_PRINCIPLED" and not n.inputs["Base Color"].links: v=tuple(n.inputs["Base Color"].default_value[:3])
                if v==(0.8,0.8,0.8) or v[0]==v[1]==v[2]:
                    h=abs(hash(o.name.split(".")[0]))%1000/1000; v=(0.35+0.3*h,0.45,0.65-0.3*h)
        except Exception: pass
        cols[k]=v
    return cols[k]
img=np.zeros((H,W,3),np.float32); dep=np.full((H,W),1e9,np.float32); L=Vector((-0.5,-0.4,0.75)).normalized()
BX=[float(v) for v in os.environ.get("BOX","0,1,0,1").split(",")]
for j in range(int(BX[2]*H),int(BX[3]*H)):
    for i in range(int(BX[0]*W),int(BX[1]*W)):
        d=(f+r*((i+.5)/W-.5)*36/l-u*((j+.5)/H-.5)*36*H/W/l).normalized(); ok,p,n,fi,o,_=sc.ray_cast(dg,C,d)
        if not ok: continue
        mi=0
        try: mi=o.data.polygons[fi].material_index if o.type=="MESH" and not o.modifiers else 0
        except Exception: pass
        s=0.35+0.45*abs(n.dot(d))+0.25*max(0,n.dot(L) if n.dot(d)<0 else -n.dot(L)); img[j,i]=[max(0,v)**(1/2.2)*255*s for v in colour(o,mi)]; dep[j,i]=(p-C).dot(f)
for h in [o for o in bpy.data.objects if o.type=="CURVES" and not o.hide_render]:
    e=h.evaluated_get(dg); n=len(e.data.points); P=np.empty(n*3,np.float32); e.data.attributes["position"].data.foreach_get("vector",P); M=np.array(e.matrix_world); P=P.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    q=(P-np.array(C))@np.array([list(r),list(u),list(f)]).T; z=q[:,2]; X=((q[:,0]/z*l/36+.5)*W); Y=((.5-q[:,1]/z*l/36*W/H)*H); i,j=X.astype(int),Y.astype(int); g=(z>0)&(i>=0)&(i<W)&(j>=0)&(j<H); i,j,z=i[g],j[g],z[g]; v=z<dep[j,i]; img[j[v],i[v]]=(45,30,22)
im=bpy.data.images.new("o",W,H); px=np.ones((H,W,4),np.float32); px[...,:3]=(img[::-1].clip(0,255)/255); im.pixels.foreach_set(px.ravel()); im.filepath_raw=os.path.abspath(out); im.file_format="PNG"; im.save(); print("preview",out)
