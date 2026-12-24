import sys; R="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0]=[R+"/../../noir-kit",R,"$WORK/bsmt/new",R+"/stages"]
import bpy, setkit as sk, math
from mathutils import Vector
sk.reset()
import basement_room as b
b.build(cast=True)
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1920,1080
for n in ("call","call_wide"):
    c=b.CAMERAS[n]; cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=c["focus"],fstop=c["fstop"]); cam["stage_camera"]=n; b.apply_camera(n); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); hits={}
    fr=[cam.matrix_world@v for v in cam.data.view_frame(scene=sc)]; tr,br,bl,tl=fr; o=cam.matrix_world.translation
    if n=="call":
        print([ (x.name,x.type) for x in b.G["teen"]])
        rows=[]
        for iy in range(300,360,3):
            row=""
            for ix in range(372,430,2):
                p=tl+(tr-tl)*(ix/960)+(bl-tl)*(iy/540); ok,loc,nn,idx,ob,_=sc.ray_cast(dg,o,(p-o).normalized())
                k=ob.name if ok else "-"
                if ok and k not in hits: hits[k]=chr(65+len(hits))
                row+=hits.get(k,".")
            rows.append(f"{iy} "+row)
        print(hits); print("\n".join(rows))
f=b.G["teen"]; 
import cast_link
for q in b.G["amber"]: print(q.name,tuple(round(v,3) for v in q.location),q["watts"])
