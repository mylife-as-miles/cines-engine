import bpy, sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes")
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cast_link
bpy.ops.wm.read_factory_settings(use_empty=True)
who = cast_link.place("teen", "sit_floor")
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
def pts(o):
    e=o.evaluated_get(dg); n=len(e.data.vertices) if o.type=="MESH" else len(e.data.points)
    p=np.empty(n*3,np.float32); e.data.attributes["position"].data.foreach_get("vector",p)
    M=np.array(e.matrix_world); return p.reshape(-1,3)@M[:3,:3].T+M[:3,3]
trees={}
for o in who.objects:
    if o.type!="MESH" or o in who.phones: continue
    if any(k in o.name for k in ("eye","Teeth","lash","brow")): continue
    e=o.evaluated_get(dg); P=pts(o)
    trees[o.name]=BVHTree.FromPolygons([tuple(v) for v in P],[tuple(p.vertices) for p in e.data.polygons])
hair=pts([o for o in who.objects if o.type=="CURVES"][0])
c,n,(w,l)=who.screen_world()
print("screen",c,n,w,l)
ph=who.phones[0]
bb=[ph.matrix_world@Vector(b) for b in ph.bound_box]
R=ph.matrix_world.to_3x3()
ax=[(R@Vector(a)).normalized() for a in ((1,0,0),(0,1,0),(0,0,1))]
print("axes",[tuple(round(v,2) for v in a) for a in ax], "dims", ph.dimensions)
sz=list(ph.dimensions); L=ax[int(np.argmax(sz))]; Sh=L.cross(n).normalized()
print("long axis",tuple(round(v,3) for v in L),"short",tuple(round(v,3) for v in Sh))
grid=[c+n*0.003+Sh*(u*w*0.45)+L*(v*l*0.45) for u in np.linspace(-1,1,5) for v in np.linspace(-1,1,9)]
# hair as a voxel set
vox=set(map(tuple,np.floor(hair[::3]/0.008).astype(int)))
def hair_block(a,b):
    d=b-a; m=int(d.length/0.006); hits=0
    for k in range(1,m):
        q=a+d*(k/m)
        if tuple(int(math.floor(v/0.008)) for v in q) in vox: hits+=1
    return hits
body=[o for o in who.objects if o.name=="teen_Fitted_body"][0]
B=pts(body)
f=np.array([0,-1,0.0])
head=B[(B[:,2]>0.55)]
hc=head.mean(0)
fr=B[(B[:,2]>0.52)&(B[:,1]<hc[1]-0.03)]             # the front of the head: brow, nose, mouth, chin
fr=fr[::max(1,len(fr)//150)]
print("self-check, seen from 0.25 m along the normal:", sum(1 for g in grid if not any(t.ray_cast(g,n,0.12)[0] is not None for t in trees.values())), "of", len(grid))
print("head centre",hc,"front pts",len(fr))
res=[]
for yaw in range(110,255,8):
  for el in range(15,80,7):
    for dist in (0.75,):
      a=math.radians(yaw); e=math.radians(el)
      cam=Vector(c)+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist
      off=math.degrees(Vector((0,-1,0)).angle(Vector((cam.x,cam.y,0)).normalized()))
      if off<100: continue
      vis=0
      for g in grid:
        d=cam-g; D=d.length
        hit=any(t.ray_cast(g,d.normalized(),D)[0] is not None for t in trees.values())
        if hit: continue
        if hair_block(g,cam)>0: continue
        vis+=1
      ang=math.degrees(n.angle(cam-Vector(c)))
      if vis<8: continue
      face=0
      for q in fr:
        q=Vector(q); d=cam-q
        if any(t.ray_cast(q+d.normalized()*0.004,d.normalized(),d.length)[0] is not None for t in trees.values()): continue
        if hair_block(q+d.normalized()*0.01,cam)>1: continue
        face+=1
      res.append((vis/len(grid),ang,yaw,el,round(off),face,tuple(round(v,3) for v in cam)))
res.sort(key=lambda r:(-r[0],r[1]))
for r in res[:60]: print("vis %.2f ang %.0f yaw %d el %d off %d face %d cam %s"%r)
