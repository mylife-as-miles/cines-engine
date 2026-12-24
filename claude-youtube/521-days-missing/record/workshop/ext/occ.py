import sys; sys.dont_write_bytecode=True
R="/home/user/cines-engine/claude-youtube/"
ST=R+"521-days-missing/scenes"; sys.path[:0]=[ST+"/stages",ST,R+"noir-kit","$WORK/ext"]
import bpy, importlib, setkit as sk
from mathutils import Vector
from proj import P
name=sys.argv[-1]; sk.reset(); mod=importlib.import_module(name); mod.build(cast=False)
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1920,1080
if hasattr(mod.sk.render,"_orig"): pass
for n,c in mod.CAMERAS.items():
    if not n.endswith("_word"): continue
    for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
    cam=sk.camera(c["loc"],c["aim"],lens=c.get("lens",35),focus=None,fstop=4); cam["stage_camera"]=n; cam.data.shift_y=c.get("shift_y",0)
    mod.apply_camera(mod.which_camera()); bpy.context.view_layer.update()
    letters=[o for o in bpy.data.objects if o.name.startswith("word_") and o.type=="MESH" and not o.hide_render]
    print(n,"letters",len(letters)); dg=bpy.context.evaluated_depsgraph_get(); eye=cam.matrix_world.translation
    X,Y=[],[]; hit={}; tot=0;cr=0
    for o in letters:
        ps=[P(cam,o.matrix_world@v.co) for v in o.data.vertices]
        xs=[p[0] for p in ps]; ys=[p[1] for p in ps]; X+=xs;Y+=ys
        pc=[]
        for f in o.data.polygons:
            w=o.matrix_world@f.center
            if (o.matrix_world.to_3x3()@f.normal).dot(eye-w)<=0: continue
            d=(w-eye); ok,loc,_,_,ob,_=sc.ray_cast(dg,eye,d.normalized(),distance=d.length-0.004)
            tot+=1
            if ok and not ob.name.startswith("word_"): cr+=1; hit[ob.name]=hit.get(ob.name,0)+1
        print("  %s x %.1f-%.1f y %.1f-%.1f h %.1f"%(o.name,min(xs),max(xs),min(ys),max(ys),max(ys)-min(ys)))
    print(" WORD x %.1f-%.1f y %.1f-%.1f  covered %d/%d"%(min(X),max(X),min(Y),max(Y),cr,tot),hit)
