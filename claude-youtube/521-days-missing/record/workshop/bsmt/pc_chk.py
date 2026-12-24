"""build the stage without the figure, switch to the close cameras, measure; with names and a size after it: render small tests"""
import sys, time, os, subprocess, resource; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; S="$WORK/bsmt/"
sys.path[:0]=[R+"/../../noir-kit",R,S+"new",R+"/stages"]
import bpy, numpy as np, setkit as sk
sk.reset(); t=time.time(); import basement_room as b, basement_room_close as cl, basement_room_set as st
assert b.__file__.startswith(S) and cl.__file__.startswith(S), (b.__file__,cl.__file__)
b.build(cast=False); print("build %.1f s"%(time.time()-t)); mem=lambda:resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6; print("GB",mem()); sc=bpy.context.scene
def use(n,res):
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    c=b.CAMERAS[n]; cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); cam["stage_camera"]=n; sc.render.resolution_x,sc.render.resolution_y=res; return c
def state(): return {o.name:(o.hide_render,round(o.data.energy,3) if o.type=="LIGHT" else None,tuple(round(x,4) for x in o.matrix_world.translation),round(o.rotation_euler.z,4)) for o in bpy.data.objects if o.type!="CAMERA" and o.name!="aim" and not o.name.startswith(("aim.","close","wool_close"))}
use("phone_dark",(1920,1080)); b.apply_camera("phone_dark"); bpy.context.view_layer.update(); before=state(); m0=b.frame_metadata("phone_dark",sc,(1920,1080))["corners"]
t=time.time()
for n in ("phone_close_dark","phone_close_on","phone_close_signal"):
    use(n,(2560,1440)); b.apply_camera(n); bpy.context.view_layer.update(); m=b.frame_metadata(n,sc,(2560,1440)); print(n,"%.1f s"%(time.time()-t),m["corners"],"centre",m["screen_centre"],"state",m["state"],m["in_frame"])
    xs=[p[0]/2560 for p in m["corners"].values()]; ys=[p[1]/1440 for p in m["corners"].values()]; print("   display %.3f of the width, x %.3f-%.3f y %.3f-%.3f, middle %.3f %.3f"%(max(xs)-min(xs),min(xs),max(xs),min(ys),max(ys),(max(xs)+min(xs))/2,(max(ys)+min(ys))/2))
print("GB",mem()); me=cl.OBJ["cloth"].data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",V); V=V.reshape(-1,3); print("wool",len(V),"points",len(me.polygons),"quads; fibres",len(cl.OBJ["fibres"].data.curves),"z",V[:,2].min(),V[:,2].max())
at=st.blanket_world(*st.PHONE_LOCAL); a,bb=at.x-V[:,0],at.y-V[:,1]; d=cl.phone_distance(a,bb); print("wool top under the phone %.4f, within 30 mm %.4f, to 100 mm %.4f; phone underside %.4f glass %.4f"%(V[d<0,2].max(),V[(d>0)&(d<.03),2].max(),V[(d>0)&(d<.1),2].max(),st.DISPLAY_Z-.0081,st.DISPLAY_Z))
from bpy_extras.object_utils import world_to_camera_view as w2c; from mathutils import Vector
top={}
for i in range(0,len(V),7):
    if bb[i]>.15: q=w2c(sc,sc.camera,Vector(V[i])); k=round(q.x*10); top[k]=max(top.get(k,0),q.y)
print("fold's line, from the top of the frame:",{k/10:round(1-v,3) for k,v in sorted(top.items()) if 0<=k<=10})
lo=[w2c(sc,sc.camera,Vector(V[i])) for i in range(0,len(V),11)]; X=np.array([(p.x,p.y) for p in lo]); print("sheet covers x %.2f-%.2f y %.2f-%.2f"%(X[:,0].min(),X[:,0].max(),X[:,1].min(),X[:,1].max()), "holes in frame corners:", [bool((np.hypot(X[:,0]-cx,X[:,1]-cy)<.02).any()) for cx,cy in ((0,0),(1,0),(.5,0),(0,.85),(1,.85))])
use("phone_dark",(1920,1080)); b.apply_camera("phone_dark"); bpy.context.view_layer.update(); after=state(); print("phone_dark unchanged after it:",before==after, b.frame_metadata("phone_dark",sc,(1920,1080))["corners"]==m0, [ (k,before[k],after.get(k)) for k in before if before[k]!=after.get(k)][:4])
if len(sys.argv)>1:
    exec(open(S+"grade.py").read()); sc.render.threads_mode="FIXED"; sc.render.threads=3; spp=int(sys.argv[2])
    for j in sys.argv[1].split(","):
        n,how=j.split(":"); c=use(n,(2560,1440)); p=S+f"t_{n}_{how}.png"; t=time.time(); st8=c["state"]
        if not globals().get("lean"):                     # (the test only: what this camera never sees goes out of memory)
            b.apply_camera(n); lean=True
            for o in [o for o in bpy.data.objects if o.hide_render and o.type in ("MESH","CURVES")]: bpy.data.objects.remove(o,do_unlink=True)
            bpy.ops.outliner.orphans_purge(do_recursive=True)
        w_,rgb_=b.SPILL.get(st8,(0.,(1,1,1))); b.mt.M["phone screen"].node_tree.nodes["screen_strength"].outputs[0].default_value=b.SCREEN_ON if w_ else 0.
        for o,k_ in ((b.G["halo"],1.),(st.OBJ["phone_light"],.25)): o.data.energy,o.data.color,o.hide_render=k_*w_,rgb_,w_<=0
        if how=="full": w,h=640,360; sc.render.use_border=False
        else: w,h=2560,1440; x,y=(float(v) for v in how[4:].split("_")); sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=x,x+.25,1-y-.25,1-y
        real,b.apply_camera=b.apply_camera,lambda n:None
        try: sk.render(p,spp,(w,h),exposure=c["exposure"])
        finally: b.apply_camera=real
        subprocess.run(["ffmpeg","-loglevel","error","-y","-i",p,"-vf",GRADE,p.replace(".png","_g.png")],check=True); print(j,"rendered %.0f s"%(time.time()-t),"GB",mem(),flush=True)
