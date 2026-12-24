import sys,math; sys.dont_write_bytecode=True
R="/home/user/cines-engine/claude-youtube/"
sys.path[:0]=[R+"noir-kit",R+"521-days-missing/scenes/stages","$WORK/ext"]
import bpy, setkit as sk, numpy as np
from proj import *
import house_exterior_word as wd, house_exterior_set as st, desert_road_set as ds
sk.reset()
print({w:round(wd.layout(w)[1],2) for w in ("ONTARIO, OREGON","THE ARTICLES","OCTOBER 2026")})
def box(cam,parts):
    xs,ys=[],[]
    bpy.context.view_layer.update()
    out=[]
    for o in parts:
        pp=[P(cam,o.matrix_world@v.co) for v in o.data.vertices]
        x=[p[0] for p in pp]; y=[p[1] for p in pp]; xs+=x; ys+=y; out.append((round(min(x),1),round(max(x),1),round(min(y),1),round(max(y),1)))
    print("  x %.1f..%.1f  y %.1f..%.1f"%(min(xs),max(xs),min(ys),max(ys))," first",out[0]," last",out[-1]," min letter h",sorted(round(o[3]-o[2],1) for o in out)[:4])
def go(cfg,tests,g):
    cam=setup(sk,cfg)
    for t in tests:
        parts=wd.build("w",*t,g); wd.show(parts,True)
        W=wd.layout(t[0])[1]*t[1]; a=math.radians(t[3]); e=[(t[2][0]+s*W/2*math.cos(a),t[2][1]+s*W/2*math.sin(a)) for s in (-1,1)]
        print(t,"W %.2f"%W,"ends",[(round(x,2),round(y,2)) for x,y in e]); box(cam,parts)
        for o in parts: bpy.data.objects.remove(o)
which=sys.argv[-1]
if "stop" in which:
    z=float(ds.terrain_z(-5.3,496))
    go(dict(loc=(-5.3,496,z+1.55),aim=(-5.3+100*math.sin(math.radians(8)),496+100*math.cos(math.radians(8)),z+1.55),lens=40,shift_y=-.09),
      [("ONTARIO, OREGON",.46,(-3.15,507.2),-6),("ONTARIO, OREGON",.47,(-3.2,507.0),-12),("ONTARIO, OREGON",.50,(-2.9,507.5),-14)],
      lambda x,y: max(float(ds.terrain_z(x,y)), float(ds.road_z(x)) if abs(x)<=ds.ROAD_HW else -9))
if "wide" in which:
    import house_exterior_mats as mt; mt.materials(); st.ground()
    go(dict(loc=(-20.5,-12.2,1.1),aim=(1.9,7.75,1.1),lens=24,shift_y=.12),
      [("THE ARTICLES",.52,(-16.35,-7.6),-44),("THE ARTICLES",.52,(-16.35,-7.6),-38),("THE ARTICLES",.54,(-16.6,-7.4),-40),("THE ARTICLES",.54,(-16.6,-7.7),-36)],st.gzf)
if "window" in which:
    go(dict(loc=(3.6,9.55,.2),aim=(2.95,12,.2),lens=50,shift_y=.143),
      [("OCTOBER 2026",.105,(3.0,11.93),0),("OCTOBER 2026",.11,(3.0,11.93),0)],lambda x,y:.515)
