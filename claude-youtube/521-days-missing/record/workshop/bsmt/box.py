exec(open("$WORK/bsmt/chk_cast.py").read().split("print(\"build\"")[0].rstrip().rstrip(";"))
import numpy as np
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
c=b.CAMERAS["call"]; cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); sc=bpy.context.scene
sc.render.resolution_x,sc.render.resolution_y=960,540; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for o in b.G["teen"]:
    r=[]
    for src in (o, o.evaluated_get(dg)):
        d=src.data
        if o.type=="MESH": P=[v.co for v in d.vertices]
        elif o.type=="CURVES": P=[p.position for p in d.points]
        else: continue
        if not len(P): r.append("empty"); continue
        W=[src.matrix_world@Vector(p) for p in P[::41]]; q=[w2c(sc,sc.camera,p) for p in W]
        r.append("z %.3f..%.3f img y %.3f..%.3f"%(min(p.z for p in W),max(p.z for p in W),1-max(p.y for p in q),1-min(p.y for p in q)))
    print("BOX",o.name,o.type,"hide",o.hide_render,r)
