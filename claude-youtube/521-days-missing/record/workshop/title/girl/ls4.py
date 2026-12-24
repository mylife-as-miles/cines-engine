import sys
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R+"/stages",R,R+"/../../noir-kit"]
import bpy, numpy as np, setkit as sk, importlib
from mathutils import Vector
sk.reset(); mod=importlib.import_module("safe_room"); 
import safe_room_window as w
w.build(cast=False)
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type!="MESH": continue
    P=np.array([o.matrix_world@Vector(v) for v in o.bound_box]); lo,hi=P.min(0),P.max(0)
    if hi[1]<-0.1 and lo[1]>-4.6 and hi[2]<1.2: print(o.name, lo.round(2), hi.round(2), [m.name for m in o.data.materials])
