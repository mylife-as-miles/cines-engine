# per pixel: what is hit, where, with which normal (480x270) for the game-table cameras
import numpy as np
from mathutils import Vector
OUT='$WORK/tables/geo_%s.npz'
def shoot(name):
    sc=bpy.context.scene; c=m.CAMERAS[name]
    for o in [o for o in bpy.data.objects if o.type=='CAMERA']: bpy.data.objects.remove(o)
    cam=sk.camera(c['loc'],c['aim'],lens=c.get('lens',35),focus=c.get('focus'),fstop=c.get('fstop',4.0)); cam['stage_camera']=name
    for o in bpy.data.objects: o.hide_viewport=False
    m.apply_camera(name)
    lamp={o.name for o in m.S['lamp_mesh']} if not c.get('lamp_seen',True) else set()
    for g,obs in m.G.items():
        for o in obs:
            if o.hide_render or o.name in lamp or o.name=='lamp_haze': o.hide_viewport=True
    sc.render.resolution_x,sc.render.resolution_y=960,540; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    mw=sc.camera.matrix_world.copy(); o0=mw.translation.copy(); fr=sc.camera.data.view_frame(scene=sc)
    x0,x1=min(k.x for k in fr),max(k.x for k in fr); y0,y1=min(k.y for k in fr),max(k.y for k in fr)
    W,H=480,270; P=np.zeros((H,W,3)); N=np.zeros((H,W,3)); ID=np.zeros((H,W),int); names=['']
    for j in range(H):
        for i in range(W):
            k=Vector((x0+(x1-x0)*(i+.5)/W,y1-(y1-y0)*(j+.5)/H,fr[0].z)); h=sc.ray_cast(dg,o0,((mw@k)-o0).normalized())
            if h[0]:
                n=h[4].name
                if n not in names: names.append(n)
                ID[j,i]=names.index(n); P[j,i]=h[1]; N[j,i]=h[2]
    np.savez(OUT%name,P=P,N=N,ID=ID,cam=np.array(o0),names=np.array(names))
    print(name,names)
for n in ('shadow','top','two'): shoot(n)
