import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
import assemble as A, tailor as tl
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load("parent", "stand")
b = tl.Body(body_obj, arm)
print("J", {k: round(float(b.j[k].z),3) for k in ("pelvis","spine_01","spine_02","spine_03","thigh_l","neck_01")}, "crotch", round(b.crotch_z,3))
# region composition of a horizontal band at several z near the back
for z in np.arange(0.80, 1.10, 0.03):
    sel = np.abs(b.co[:,2]-z) < 0.01
    u, c = np.unique(b.region[sel], return_counts=True)
    print("Z", round(z,2), dict(zip(u, c)))
