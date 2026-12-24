import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
import assemble as A, preview as pv
a = sys.argv[sys.argv.index("--")+1:]
cid, pose, out = a[:3]; names = a[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load(cid, pose)
body, obs = A.dress(cid, body_obj, arm, seated=A.SPEC[cid]["poses"][pose]=="sitting")
objs = [body_obj] + [o for o in obs if any(o.name.endswith(n) for n in names)]
cols = {o.name: c for o, c in zip(objs, [(0.85,0.7,0.62),(0.3,0.5,0.9),(0.9,0.4,0.3),(0.4,0.9,0.4),(0.9,0.9,0.3)])}
for yaw in (0, 180, 90):
    pv.splat(objs, f"{out}-y{yaw}.png", yaw=yaw, colors=cols)
