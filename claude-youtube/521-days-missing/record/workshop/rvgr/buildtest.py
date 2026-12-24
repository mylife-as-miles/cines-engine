# girl_room build only, with ray-cast checks (no render); holds the render lock
import sys, fcntl
sys.argv=sys.argv
exec(open(sys.argv[2]).read().split("bpy.ops.wm.read_factory")[0])
bpy.ops.wm.read_factory_settings(use_empty=True)
import setkit as sk, girl_room as g, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
g.build()
sc=bpy.context.scene
for n,c in g.CAMERAS.items():
    cam=bpy.data.cameras.new(n); ob=bpy.data.objects.new(n,cam); sc.collection.objects.link(ob); cam.lens=c["lens"]
    ob.location=c["loc"]; ob.rotation_euler=(Vector(c["aim"])-Vector(c["loc"])).to_track_quat("-Z","Y").to_euler(); ob["stage_camera"]=n
    sc.camera=ob; sc.render.resolution_x,sc.render.resolution_y=1920,1080
    g.apply_camera(n); dg=bpy.context.evaluated_depsgraph_get()
    fr=[ob.matrix_world@v for v in cam.view_frame(scene=sc)]; o=ob.matrix_world.translation
    W,H=60,24; code={}; rows=[]
    tl=fr[3]; tr=fr[0]; bl=fr[2]
    for j in range(H):
        r=""
        for i in range(W):
            p=tl+(tr-tl)*((i+.5)/W)+(bl-tl)*((j+.5)/H); d=(p-o).normalized(); q=o.copy()
            for _ in range(20):
                hit,loc,nr,ix,h,m=sc.ray_cast(dg,q,d)
                if hit and (h.name=="room_haze" or h.hide_render or "glass" in h.name): q=loc+d*1e-3; continue
                break
            k=h.name.split("_")[0]+("_"+h.name.split("_")[1][:5] if "_" in h.name else "") if hit else "void"
            if k not in code: code[k]=chr(65+len(code)) if len(code)<26 else chr(97+len(code)-26) if len(code)<52 else str((len(code)-52)%10)
            r+=code[k]
        rows.append(r)
    print("CAM",n); print("\n".join(rows)); print({v:k for k,v in code.items()})
