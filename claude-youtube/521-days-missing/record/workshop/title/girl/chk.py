"""chk.py -- <stage> <cam> : build only, then where she stands in the frame (no render)."""
import sys, os, importlib, time
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (os.path.join(R,"..","..","noir-kit"), R, os.path.join(R,"stages")): sys.path.insert(0,p)
import bpy
import setkit as sk
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as see
a=sys.argv[sys.argv.index("--")+1:]
sk.reset(); t=time.time()
mod=importlib.import_module(a[0]); mod.build(cast=True); print("built in", round(time.time()-t,1))
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1920,1080
c=mod.CAMERAS[a[1]]
f=c.get("focus"); cam=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=f if f in bpy.data.objects else None,fstop=c.get("fstop",4.0)); cam["stage_camera"]=a[1]
if hasattr(mod,"apply_camera"): mod.apply_camera(c.get("plate",a[1]))
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def box(name,obs):
    q=[]
    for o in obs:
        e=o.evaluated_get(dg)
        if o.type=="MESH": P=[e.matrix_world@v.co for v in list(e.data.vertices)[::37]]
        elif o.type=="CURVES": P=[e.matrix_world@p.position for p in list(e.data.points)[::997]]
        else: continue
        q+=[see(sc,cam,p) for p in P]
    if q:
        x=[p.x for p in q]; y=[1-p.y for p in q]; z=[p.z for p in q]
        print(f"{name:22s} x {min(x):.3f}..{max(x):.3f}  y {min(y):.3f}..{max(y):.3f}  z {min(z):.2f}..{max(z):.2f}")
who=None
if a[0]=="girl_room":
    import girl_room_her as gh; who=gh.G.get("who"); q=gh.G.get("quilt"); box("quilt",[q])
    for n in ("night_pillow0","night_pillow1","headboard","lamp_shade","chair_toprail","night_jumper","win_l","win_r"):
        o=bpy.data.objects.get(n)
        if o: box(n,[o])
elif a[0]=="safe_room":
    import safe_room_window as sw; who=sw.G["who"]
    for n in ("win_l","win_r","win_t","sill","day_curtain_l","day_curtain_r"): box(n,[bpy.data.objects[n]])
elif a[0]=="basement_room": who=mod.G["who"]
if who:
    for k in ("hair","hoodie","trousers","shoes","phone"): box("her "+k,[o for o in who.objects if k in o.name and o.type in("MESH","CURVES")])
bpy.ops.wm.save_as_mainfile(filepath=a[2]) if len(a)>2 else None
