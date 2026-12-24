import sys, importlib
R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R+"/stages",R,R+"/../../noir-kit"]
sys.argv=[sys.argv[0],"--","girl_room","goodnight"]
import bpy, numpy as np, setkit as sk
from mathutils import Vector
sk.reset(); mod=importlib.import_module("girl_room"); mod.build(cast=True)
c=mod.CAMERAS["goodnight"]; cam=sk.camera(c["loc"],c["aim"],lens=35,fstop=3.2); cam["stage_camera"]="goodnight"; mod.apply_camera("goodnight")
for o in bpy.data.objects:
    if o.hide_render: o.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
C=Vector(c["loc"]); f=(Vector(c["aim"])-C).normalized(); r=f.cross(Vector((0,0,1))).normalized(); u=r.cross(f)
for X,Y in ((915,780),(930,800),(1080,850),(1150,848),(1235,805),(1225,825),(1000,845)):
    d=(f+r*((X/1920)-.5)*36/35-u*((Y/1080)-.5)*36*9/16/35).normalized(); p=C
    line=[]
    for _ in range(4):
        ok,p,n,i,o,_m=sc.ray_cast(dg,p+d*0.0005,d)
        if not ok: break
        line.append(f"{o.name} {tuple(round(v,3) for v in p)}")
    print(X,Y,line)
