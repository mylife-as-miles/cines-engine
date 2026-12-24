"""Where a phone can rest against her raised legs so that a camera behind and above her shoulder reads its face, with no part of a face in view. Numbers only."""
import bpy, sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cast_link
bpy.ops.wm.read_factory_settings(use_empty=True); who=cast_link.place("teen","sit_floor"); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def pts(o):
    e=o.evaluated_get(dg); n=len(e.data.vertices) if o.type=="MESH" else len(e.data.points)
    p=np.empty(n*3,np.float32); e.data.attributes["position"].data.foreach_get("vector",p); M=np.array(e.matrix_world); return p.reshape(-1,3)@M[:3,:3].T+M[:3,3]
T={}
for o in who.objects:
    if o.type!="MESH" or o in who.phones or any(k in o.name for k in ("eye","Teeth","lash","brow")): continue
    T[o.name]=BVHTree.FromPolygons([tuple(v) for v in pts(o)],[tuple(p.vertices) for p in o.evaluated_get(dg).data.polygons])
hair=pts([o for o in who.objects if o.type=="CURVES"][0]); vox=set(map(tuple,np.floor(hair[::2]/0.008).astype(int)))
def hb(a,b):
    d=b-a; m=int(d.length/0.006); return sum(1 for k in range(1,m) if tuple(int(math.floor(v/0.008)) for v in (a+d*(k/m))) in vox)
B=pts([o for o in who.objects if o.name=="teen_Fitted_body"][0]); hd=B[B[:,2]>0.52]; hc=hd.mean(0); fr=hd[hd[:,1]<hc[1]-0.03]; fr=fr[::max(1,len(fr)//120)]

hand=B[(B[:,2]<0.5)&(B[:,2]>0.30)&(B[:,1]<-0.02)]
F=Vector((0,-1,0)); res=[]
trees=list(T.values())
def blocked(a,b):
    d=b-a; L=d.length; dn=d/L
    return any(t.ray_cast(a,dn,L)[0] is not None for t in trees)
cams=[]
C0=Vector((0.03,-0.30,0.44))
for yaw in range(188,244,8):
    for el in (32,40,48,56,64):
        a,e=math.radians(yaw),math.radians(el); cam=C0+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*0.80
        off=math.degrees(F.angle(Vector((cam.x,cam.y,0)).normalized()))
        if off<100: continue
        face=0
        for q in fr:
            q=Vector(q); dn=(cam-q).normalized(); a0=q+dn*0.004
            if blocked(a0,cam) or hb(q+dn*0.01,cam)>1: continue
            face+=1
        cams.append((face,yaw,el,off,cam))
print("cameras with no point of a face:",sum(1 for c in cams if c[0]==0),"of",len(cams)); 
for px in (0.0,0.03,0.06):
  for py in (-0.27,-0.30,-0.33):
    for pz in (0.43,0.46,0.49):
      c=Vector((px,py,pz))
      for N in (Vector((0.10,0.65,0.75)),Vector((-0.10,0.72,0.69)),Vector((0.0,0.80,0.60)),Vector((0.1,0.5,0.86))):
        N.normalize(); up=(F+N*(-F.dot(N))).normalized(); rt=up.cross(N)
        P=(hand-np.array(c)); u=P@np.array(rt); v=P@np.array(up); w=P@np.array(N)
        cut=int(((abs(u)<0.036)&(abs(v)<0.074)&(w>-0.008)&(w<0.0)).sum())          # points of a hand inside the slab
        kn=0
        grid=[c+N*0.002+rt*(i*0.036*0.92)+up*(j*0.074*0.95) for i in np.linspace(-1,1,5) for j in np.linspace(-1,1,9)]
        for face,yaw,el,off,cam in cams:
            if face>0: continue
            ang=math.degrees(N.angle(cam-c))
            if ang>48: continue
            vis=[not blocked(g,cam) and hb(g,cam)==0 for g in grid]
            res.append((sum(vis)/45,cut,ang,(px,py,pz),tuple(round(x,2) for x in N),yaw,el,round(off),tuple(round(x,3) for x in cam)))
res.sort(key=lambda r:(-(r[0]-0.0008*r[1]-0.004*r[2])))
for r in res[:28]: print("vis %.2f inside %d angle %.0f at %s N %s yaw %d el %d off %d cam %s"%r)
