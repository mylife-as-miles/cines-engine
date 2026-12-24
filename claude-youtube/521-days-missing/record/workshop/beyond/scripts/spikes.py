import sys, os
HERE="/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast"
sys.path.insert(0, HERE)
import bpy, numpy as np
import assemble as A
cid, pose = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load(cid, pose)
body, obs = A.dress(cid, body_obj, arm, seated=A.SPEC[cid]["poses"][pose]=="sitting")
lo, hi = body.co.min(0), body.co.max(0)
dg = bpy.context.evaluated_depsgraph_get()
for o in obs:
    me = o.data
    co = np.array([v.co for v in me.vertices]) @ np.array(o.matrix_world)[:3,:3].T + np.array(o.matrix_world)[:3,3]
    out = np.maximum(co - hi - 0.15, 0) + np.maximum(lo - 0.15 - co, 0)
    bad = (out.max(1) > 0).sum()
    nan = np.isnan(co).any(1).sum()
    ev = o.evaluated_get(dg).to_mesh()
    eco = np.array([v.co for v in ev.vertices]); o.evaluated_get(dg).to_mesh_clear()
    print("OBJ", o.name, len(co), "outside", bad, "nan", nan, "eval-range", np.round(eco.min(0),2), np.round(eco.max(0),2))
