import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
from collections import Counter
import assemble as A, tailor as tl
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load("parent", "stand")
b = tl.Body(body_obj, arm)
j = b.j
nz = j["neck_01"].z
m = tl.masks(b, neck_up=0.005, wrist=0.0, torso_above=0.86, arms=True)
sel = (b.co[:,2] > nz - 0.08) & (b.co[:,2] < nz + 0.02) & (np.abs(b.co[:,0] - b.mid_x) > 0.05) & (np.abs(b.co[:,0] - b.mid_x) < 0.16)
dom = [b.weights[i][0][1] if b.weights[i] else "-" for i in np.where(sel)[0]]
print("neck z", round(nz,3), "spine_05", [round(x,3) for x in j["spine_05"]], "neck_01", [round(x,3) for x in j["neck_01"]])
print("dominant", Counter(dom).most_common(8))
print("in mask", Counter([ (d, bool(m[i])) for d, i in zip(dom, np.where(sel)[0])]).most_common(12))
