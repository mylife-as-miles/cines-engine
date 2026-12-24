import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
from collections import Counter
import assemble as A, tailor as tl
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load("agent_b", "stand")
b = tl.Body(body_obj, arm)
j = b.j
m = tl.masks(b, wrist=0.0, torso_above=0.9, arms=True, neck_r=b.neck_radius() + 0.012)
sh = np.array(j["upperarm_l"])
near = np.linalg.norm(b.co - sh, axis=1) < 0.12
ex = near & ~m
print("near shoulder", near.sum(), "excluded", ex.sum())
dom = [b.weights[i][0][1] if b.weights[i] else "-" for i in np.where(ex)[0]]
print("excluded dominant", Counter(dom).most_common(10))
print("excluded regions", Counter(b.region[ex]).most_common())
h, r = tl.neck_dist(b, b.co[ex]); print("neck h range", h.min(), h.max(), "r", r.min(), r.max(), "neck radius", b.neck_radius())
