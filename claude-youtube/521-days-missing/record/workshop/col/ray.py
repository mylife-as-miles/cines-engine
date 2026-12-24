"""What stands in front of a camera: first hits on a small grid.  bpy -I ray.py -- STAGE CAM"""
import sys, os, collections
HERE="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"; sys.path[:0]=[HERE, HERE+"/stages", HERE+"/../../noir-kit"]
import bpy, importlib, setkit as sk
from mathutils import Vector
stage, cam = sys.argv[sys.argv.index("--")+1:][:2]
sk.reset(); m=importlib.import_module(stage); m.build(cast=False)
c=m.CAMERAS[cam]; loc=Vector(c["loc"]); aim=Vector(c["aim"]); f=(aim-loc).normalized(); r=f.cross(Vector((0,0,1))).normalized(); u=r.cross(f)
if hasattr(m,"set_state"):
    s=m.state_of(cam); m.set_state(*s)
dg=bpy.context.evaluated_depsgraph_get(); L=c["lens"]; sy=c.get("shift_y",0)
print("cam",loc[:],aim[:])
for y in (0.55,0.7,0.8,0.95):
    row=[]
    for x in (0.1,0.3,0.38,0.5,0.6,0.75):
        d=(f*L + r*(x-.5)*36 + u*((.5-y)*36*9/16+sy*36)).normalized(); o=loc.copy(); hits=[]
        for _ in range(4):
            ok,p,n,i,ob,mt=bpy.context.scene.ray_cast(dg,o,d)
            if not ok: break
            hits.append(f"{ob.name}@{(p-loc).length:.2f}"+("*" if ob.hide_render else "")); o=p+d*0.01
        row.append(" > ".join(hits[:3]))
    print("y",y); [print("   x",x,h) for x,h in zip((0.1,0.3,0.38,0.5,0.6,0.75),row)]
