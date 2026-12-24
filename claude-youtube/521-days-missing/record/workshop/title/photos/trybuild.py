import sys, importlib, time
P="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[P+"/../../noir-kit",P,P+"/stages"]
import bpy, setkit as sk
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
t=time.time(); sk.reset(); m=importlib.import_module(sys.argv[1]); m.build(cast=False)
print("BUILD", round(time.time()-t,1))
sc=bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1600,900
for n in sys.argv[2].split(","):
    c=m.CAMERAS[n]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"]); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if any(k in o.name for k in sys.argv[3].split(",")) and o.type in ("MESH","CURVE"):
            q=[world_to_camera_view(sc,cam,o.matrix_world@Vector(b)) for b in o.bound_box]
            print(n,o.name,"x %.2f..%.2f y %.2f..%.2f z %.2f"%(min(p.x for p in q),max(p.x for p in q),1-max(p.y for p in q),1-min(p.y for p in q),q[0].z))
if sys.argv[1]=="evidence_photos":
    c=m.CAMERAS["late"]
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"])
    m.move_lamp(c["lamp_to"]); bpy.context.view_layer.update()
    for n in ("lamp_foot","lamp_column","green_shade","late_box_lid","late_harmel_2"):
        o=bpy.data.objects[n]; q=[world_to_camera_view(sc,cam,o.matrix_world@Vector(b)) for b in o.bound_box]
        print("LAMP",n,"x %.2f..%.2f y %.2f..%.2f z %.2f"%(min(p.x for p in q),max(p.x for p in q),1-max(p.y for p in q),1-min(p.y for p in q),q[0].z))
