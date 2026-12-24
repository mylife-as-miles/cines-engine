"""run my material, prop and mix code against a stub of bpy (no Blender): finds Python errors only"""
import sys, types, math
from unittest.mock import MagicMock
R="/home/user/cines-engine/claude-youtube/521-days-missing"
for p in (R+"/../noir-kit",R+"/scenes",R+"/scenes/stages"): sys.path.insert(0,p)
class V:
    def __init__(s,*a):
        a=a[0] if a else (0,0,0)
        s.v=[float(x) for x in a]; assert len(s.v) in (2,3,4),a
    x=property(lambda s:s.v[0],lambda s,q:s.v.__setitem__(0,q)); y=property(lambda s:s.v[1],lambda s,q:s.v.__setitem__(1,q)); z=property(lambda s:s.v[2],lambda s,q:s.v.__setitem__(2,q))
    def __iter__(s): return iter(s.v)
    def __getitem__(s,i): return s.v[i]
    def __len__(s): return len(s.v)
    def __add__(s,o): assert isinstance(o,V); return V([a+b for a,b in zip(s.v,o.v)])
    def __sub__(s,o): assert isinstance(o,V); return V([a-b for a,b in zip(s.v,o.v)])
    def __mul__(s,k): assert isinstance(k,(int,float)); return V([a*k for a in s.v])
    __rmul__=__mul__
    def __truediv__(s,k): return V([a/k for a in s.v])
    def __neg__(s): return V([-a for a in s.v])
    def __eq__(s,o): return isinstance(o,V) and s.v==o.v
    def dot(s,o): return sum(a*b for a,b in zip(s.v,o.v))
    def cross(s,o): a,b=s.v,o.v; return V((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
    @property
    def length(s): return math.sqrt(s.dot(s))
    def normalized(s): l=s.length; assert l>1e-9; return s/l
    def lerp(s,o,t): return s*(1-t)+o*t
    def to_track_quat(s,*a): return MagicMock()
    def copy(s): return V(s.v)
mu=types.ModuleType("mathutils"); mu.Vector=V; mu.Matrix=MagicMock(); mu.noise=MagicMock(); mu.bvhtree=MagicMock(); mu.Euler=mu.Quaternion=MagicMock()
sys.modules["mathutils"]=mu
for n in ("bpy","bmesh","mathutils.bvhtree","mathutils.noise","bpy_extras","bpy_extras.object_utils","setkit","props","people"): sys.modules[n]=MagicMock()
import girl_room as g, girl_room_color as gc, girl_room_v2 as v2, girl_room_set as st
import inspect
def chk(mod):
    sock=lambda *a,**k: MagicMock(name="sock")
    mod._out=sock
    def num(v): return isinstance(v,(int,float,MagicMock))
    def math_(nt,op,a,b=0.0,clamp=False):
        assert op in "ADD SUBTRACT MULTIPLY DIVIDE MODULO FLOOR FRACT LESS_THAN GREATER_THAN MAXIMUM MINIMUM POWER SINE COSINE ABSOLUTE SQRT".split(),op
        assert num(a) and num(b),(op,a,b); return MagicMock()
    def mix(nt,fac,a,b,blend="MIX",**k):
        assert num(fac),fac
        for v in (a,b): assert isinstance(v,(tuple,MagicMock,int,float)) and (not isinstance(v,tuple) or len(v)>=3),v
        return MagicMock()
    def mr(nt,src,a,b,c,d):
        assert isinstance(src,MagicMock) and all(isinstance(q,(int,float)) for q in (a,b,c,d)),(src,a,b,c,d); return MagicMock()
    mod._math,mod._mix,mod._maprange=math_,mix,mr
import girl_room_mats as mt, relay_void_set as rs
chk(mt); chk(rs); rs._set=lambda *a:None; rs._vmath=lambda *a,**k:MagicMock()
mt._xyz=rs._xyz=lambda *a:(MagicMock(),MagicMock(),MagicMock())
print("girl gains",{k:sorted(v) for k,v in g.MIX.items()})
class Socks(dict):
    pass
gc.paint(); v2.materials(); print("paint ok",len(gc.M))
if "Fac": gc.dress(); print("dress ok")
import relay_void as rv, relay_void_props as rp, relay_void_set as rs
rs.materials(); print("relay materials",sorted(rs.M))
rv._ENV_LIT
for c in rv.CAMERAS: rv.mix(c)
for f in rv.MIX: print(f, rv.air(rv.MIX[f]["air"],540).shape, rv.air(rv.MIX[f]["air"],540)[[0,-1],0].tolist())
rp.case("x",rs.M["case coral"]); rp.violet_silver(MagicMock(),MagicMock()); rp.handset_material(); print("relay ok")
