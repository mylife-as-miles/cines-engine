"""A light meter, not a render: for a coarse grid of pixels, what each lamp gives the point seen, times a table of mean paint
colours, one bounce. Run inside dry.py (single thread). Env: M_W (grid width), M_IND (bounce rays), M_ALB (python file with albedo())."""
import os, math, random, time, numpy as np
from mathutils import Vector
exec(open(os.environ['M_ALB']).read())                    # -> albedo(matname, point, uv?) , emission(matname, point), SKIP(obj)
W=int(os.environ.get('M_W','96')); H=W*9//16; IND=int(os.environ.get('M_IND','10')); T0=time.time()
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1600,900; bpy.context.view_layer.update()
cam=sc.camera; mw=cam.matrix_world.copy(); o0=mw.translation.copy(); fr=cam.data.view_frame(scene=sc)
x0,x1=min(k.x for k in fr),max(k.x for k in fr); y0,y1=min(k.y for k in fr),max(k.y for k in fr)
hid=[o for o in bpy.data.objects if o.type in ('MESH','CURVE') and (o.hide_render or GLASS(o) or not o.visible_camera)]
for o in hid: o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); rnd=random.Random(3)
_mi={}
def matof(ob,idx):
    k=ob.name
    if k not in _mi:
        me=ob.evaluated_get(dg).data
        if not hasattr(me,'polygons'): _mi[k]=(np.zeros(1,np.int32),[x.material.name if x.material else '?' for x in ob.material_slots] or ['?']); a,n=_mi[k]; return n[0]
        a=np.zeros(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',a); _mi[k]=(a,[s.material.name if s.material else '?' for s in ob.material_slots] or ['?'])
    a,n=_mi[k]; return n[min(int(a[idx]) if idx<len(a) else 0,len(n)-1)]
def first(o,d):
    h=sc.ray_cast(dg,o,d); 
    if not h[0]: return None
    n=h[2]; 
    if n.dot(d)>0: n=-n
    return h[1],n,matof(h[4],h[3]),h[4]
prim=[]
for j in range(H):
    for i in range(W):
        k=Vector((x0+(x1-x0)*(i+.5)/W,y1-(y1-y0)*(j+.5)/H,fr[0].z)); prim.append(first(o0,((mw@k)-o0).normalized()))
for o in hid: o.hide_viewport=False
hid2=[o for o in bpy.data.objects if o.type in ('MESH','CURVE') and (o.hide_render or GLASS(o) or not o.visible_shadow or not o.visible_diffuse)]
for o in hid2: o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); _mi.clear()
LI=[]
for o in bpy.data.objects:
    if o.type!='LIGHT' or o.hide_render or o.data.energy<=0 or not o.visible_diffuse: continue
    l=o.data; rc=o.light_linking.receiver_collection; inc=exc=None
    if rc:
        lk_={rc.objects[i].name:rc.collection_objects[i].light_linking.link_state for i in range(len(rc.objects))}
        inc={k for k,v in lk_.items() if v=='INCLUDE'} or None; exc={k for k,v in lk_.items() if v=='EXCLUDE'}
    bc=o.light_linking.blocker_collection; bx=None
    if bc: bx={bc.objects[i].name for i in range(len(bc.objects)) if bc.collection_objects[i].light_linking.link_state=='EXCLUDE'}
    R=o.matrix_world.to_3x3().normalized(); z=-(R@Vector((0,0,1)))
    LI.append(dict(n=o.name,t=l.type,e=l.energy,c=np.array(l.color),p=o.matrix_world.translation.copy(),z=z,x=R@Vector((1,0,0)),y=R@Vector((0,1,0)),inc=inc,exc=exc,bx=bx or (),l=l,
      sx=getattr(l,'size',0),sy=(l.size_y if l.type=='AREA' and l.shape in('RECTANGLE','ELLIPSE') else getattr(l,'size',0))))
print('lights',[(k['n'],k['t'],round(k['e'],1)) for k in LI])
def occluded(p,d,dist,bx=()):
    q=p+d*EPS; left=dist-2*EPS
    for _ in range(12):
        h=sc.ray_cast(dg,q,d,distance=left)
        if not h[0]: return False
        if h[4].name not in bx: return True
        s=(h[1]-q).length+EPS; q=q+d*s; left-=s
        if left<=0: return False
    return False
EPS=float(os.environ.get('M_EPS','1e-3'))
def direct(p,n,name,split=None):
    E=np.zeros(3)
    for k in LI:
        if k['inc'] and name not in k['inc']: continue
        if k['exc'] and name in k['exc']: continue
        if k['t']=='SUN':
            d=-k['z']; c=n.dot(d)
            if c<=0 or occluded(p,d,60.,k['bx']): continue
            e=k['e']*c
        else:
            q=k['p']
            if k['t']=='AREA': q=q+k['x']*k['sx']*(rnd.random()-.5)+k['y']*k['sy']*(rnd.random()-.5)
            d=q-p; r=d.length; d=d/r; c=n.dot(d)
            if c<=0: continue
            if k['t']=='AREA':
                ca=-d.dot(k['z'])
                if ca<=1e-3: continue
                h=k['l'].spread/2; w=1.0
                if h<1.57: 
                    w=max(math.tan(h)-math.sqrt(max(0.,1-ca*ca))/ca,0)/(math.tan(h)-h)
                e=k['e']/math.pi*w*ca*c/(r*r)
            else:
                e=k['e']/(4*math.pi*r*r)*c
                if k['t']=='SPOT':
                    ca=-d.dot(k['z']); ch=math.cos(k['l'].spot_size/2); t=min(max((ca-ch)/((1-ch)*max(k['l'].spot_blend,1e-3)),0),1); e*=t*t*(3-2*t)
            if e<1e-5 or occluded(p,d,r,k['bx']): continue
        E+=e*k['c']
        if split is not None: split[k['n']]=split.get(k['n'],0)+e
    return E
def cosdir(n):
    u=rnd.random(); a=2*math.pi*rnd.random(); s=math.sqrt(u); t=n.orthogonal().normalized(); b=n.cross(t); return (t*(s*math.cos(a))+b*(s*math.sin(a))+n*math.sqrt(1-u)).normalized()
out=np.zeros((H*W,3)); ALB=np.zeros((H*W,3)); SPL={}
for i,h in enumerate(prim):
    if h is None: continue
    p,n,mt_,ob=h; em=emission(mt_,p)
    if em is not None: out[i]=em; continue
    a=np.array(albedo(mt_,p)); ALB[i]=a; s={}
    E=direct(p,n,ob.name,s)
    for _ in range(IND):
        g=first(p+n*EPS,cosdir(n))
        if g is None: continue
        a2=np.array(albedo(g[2],g[0])); E+=math.pi*a2/math.pi*direct(g[0],g[1],g[3].name)*1.25/IND
    out[i]=a/math.pi*E
    zone=(i%W*4//W,i//W*3//H)
    for k,v in s.items(): SPL.setdefault(zone,{}).setdefault(k,[]).append(v)
np.save(os.environ.get('M_OUT','/tmp/none')+os.environ.get('M_SUF','')+'.npy',out.reshape(H,W,3)); print('meter %.0f s'%(time.time()-T0),W,H)
for z in sorted(SPL): print(z,{k:round(sum(v)/(W*H/12),2) for k,v in sorted(SPL[z].items(),key=lambda t:-sum(t[1]))[:6]})

for o in bpy.data.objects: o.hide_viewport=False
