"""Primary rays only: what a camera frames, flat paint times a little shape. Env: VIEWS (json [[name,loc,aim,lens],...]), V_W, V_OUT."""
import os, json, math, time, numpy as np
from mathutils import Vector
exec(open(os.environ['M_ALB']).read())
W=int(os.environ.get('V_W','480')); H=W*9//16; sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type in('MESH','CURVE') and (o.hide_render or GLASS(o) or not o.visible_camera): o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); _mi={}
def matof(ob,idx):
    k=ob.name
    if k not in _mi:
        me=ob.evaluated_get(dg).data
        if not hasattr(me,'polygons'): _mi[k]=(np.zeros(1,np.int32),[x.material.name if x.material else '?' for x in ob.material_slots] or ['?']); return _mi[k][1][0]
        a=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',a); _mi[k]=(a,[s.material.name if s.material else '?' for s in ob.material_slots] or ['?'])
    a,n=_mi[k]; return n[min(int(a[idx]) if idx<len(a) else 0,len(n)-1)]
L1=Vector((.55,-.45,.70)).normalized()
for name,loc,aim,lens in json.loads(os.environ['VIEWS']):
    t0=time.time(); o=Vector(loc); q=(Vector(aim)-o).to_track_quat('-Z','Y').to_matrix(); s=36/lens; out=np.zeros((H,W,3))
    for j in range(H):
        for i in range(W):
            d=(q@Vector((((i+.5)/W-.5)*s,(.5-(j+.5)/H)*s*9/16,-1))).normalized(); h=sc.ray_cast(dg,o,d)
            if not h[0]: continue
            mt_=matof(h[4],h[3]); em=emission(mt_,h[1])
            if em is not None: out[j,i]=np.minimum(em*.4,1.2); continue
            n=h[2]; n=-n if n.dot(d)>0 else n
            out[j,i]=np.array(albedo(mt_,h[1]))*(.35+.65*max(0,n.dot(L1)))*(1.0)
    np.save(os.environ['V_OUT']+f'_{name}.npy',out); print('VIEW',name,'%.0f s'%(time.time()-t0))
for o in bpy.data.objects: o.hide_viewport=False
