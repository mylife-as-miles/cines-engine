import sys,math; sys.dont_write_bytecode=True
R="/home/user/cines-engine/claude-youtube/"
ST=R+"521-days-missing/scenes"; sys.path[:0]=[ST+"/stages",ST,R+"noir-kit","$WORK/ext"]
import bpy, importlib, setkit as sk
from mathutils import Vector
from proj import P
sk.reset(); mod=importlib.import_module("desert_road"); mod.build(cast=False)
sc=bpy.context.scene; sc.render.resolution_x,sc.render.resolution_y=1920,1080
c=mod.CAMERAS["stop_word"]
for o in [o for o in bpy.data.objects if o.type=="CAMERA"]: bpy.data.objects.remove(o)
cam=sk.camera(c["loc"],c["aim"],lens=c["lens"],focus=None); cam["stage_camera"]="stop_word"; cam.data.shift_y=c.get("shift_y",0)
mod.apply_camera(mod.which_camera()); bpy.context.view_layer.update()
L=[o for o in bpy.data.objects if o.name.startswith("word_") and o.type=="MESH" and not o.hide_render]
X,Y=[],[]
for o in L:
    ps=[P(cam,o.matrix_world@v.co) for v in o.data.vertices]; xs=[p[0] for p in ps]; ys=[p[1] for p in ps]; X+=xs;Y+=ys
    print(o.name,"x %.1f-%.1f y %.1f-%.1f h %.1f z %.2f"%(min(xs),max(xs),min(ys),max(ys),max(ys)-min(ys),o.location.z))
print("WORD x %.1f-%.1f y %.1f-%.1f"%(min(X),max(X),min(Y),max(Y)), "cam", c["loc"])
dg=bpy.context.evaluated_depsgraph_get(); n=0; seen={}
for i in dg.object_instances:
    ob=i.object
    if ob.type!="MESH": continue
    t=i.matrix_world.translation
    if i.is_instance:
        if not(496<t.y<510 and -12<t.x<4): continue
    bb=[i.matrix_world@Vector(b) for b in ob.bound_box]
    if min(b.y for b in bb)>509 or max(b.y for b in bb)<496.3: continue
    pp=[P(cam,b) for b in bb]; pp=[p for p in pp if p[2]>.05]
    if not pp: continue
    x0,x1=min(p[0] for p in pp),max(p[0] for p in pp); y0,y1=min(p[1] for p in pp),max(p[1] for p in pp)
    if x1<min(X) or x0>max(X) or y1<min(Y) or y0>max(Y): continue
    if ob.name.startswith("word_"): continue
    print("NEAR",ob.name,i.is_instance,[round(v,2) for v in t],"x %.0f-%.0f y %.0f-%.0f z %.1f"%(x0,x1,y0,y1,min(p[2] for p in pp))); n+=1
    if n>40: break
for nm,o in mod.V.items(): print(nm, getattr(o,"name",type(o)))
