import sys,math; sys.dont_write_bytecode=True
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
def setup(sk,c):
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=None,fstop=4); cam.data.shift_y=c.get("shift_y",0)
    bpy.context.scene.render.resolution_x,bpy.context.scene.render.resolution_y=1920,1080
    bpy.context.view_layer.update(); return cam
def P(cam,p):
    v=w2c(bpy.context.scene,cam,Vector(p)); return round(v.x*100,1),round((v.y)*100,1),round(v.z,2)
