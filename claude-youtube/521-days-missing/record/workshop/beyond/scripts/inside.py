import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
from mathutils import Vector
import assemble as A
cid, pose = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load(cid, pose)
body, obs = A.dress(cid, body_obj, arm, seated=A.SPEC[cid]["poses"][pose]=="sitting")
dg = bpy.context.evaluated_depsgraph_get()
for o in obs:
    ev = o.evaluated_get(dg); me = ev.to_mesh()
    co = np.array([o.matrix_world @ v.co for v in me.vertices]); ev.to_mesh_clear()
    raw = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    sd = []
    for p in raw:
        loc, n, _, _ = body.bvh.find_nearest(Vector(p))
        sd.append((Vector(p) - loc).dot(n))
    sd = np.array(sd)
    print("OBJ", o.name, "raw signed dist min %.4f  p5 %.4f  n<0: %d / %d" % (sd.min(), np.percentile(sd, 5), (sd < 0).sum(), len(sd)),
          "eval-vs-raw max shift %.4f" % (np.abs(co[:len(raw)] - raw).max() if len(co) >= len(raw) else -1))
