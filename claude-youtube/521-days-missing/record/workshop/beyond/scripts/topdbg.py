import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
import assemble as A, tailor as tl
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load("parent", "stand")
b = tl.Body(body_obj, arm)
j = b.j
hem_z = float(j["pelvis"].z - 0.05)
m = tl.masks(b, neck_up=0.005, wrist=0.0, torso_above=hem_z, arms=True)
back = (b.co[:,1] > 0.05)
def zhist(sel, label):
    h, e = np.histogram(b.co[sel, 2], bins=np.arange(0.8, 1.2, 0.04)); print(label, dict(zip(np.round(e[:-1],2), h)))
zhist(m & back & (np.abs(b.co[:,0]) < 0.08), "mask back-centre")
zhist(back & (np.abs(b.co[:,0]) < 0.08), "body back-centre")
s = tl.from_body(b, m)
print("after from_body", s.co[:,2].min())
tl.keep_components(s)
print("after keep", s.co[:,2].min(), len(s.co))
loops = s.loops(); print("loops", [(len(l), round(float(s.co[l][:,2].mean()),3)) for l in loops])
tl.snap_boundary(s, b, neck_up=0.005, wrist=0.0, z_bottom=hem_z)
print("after snap", s.co[:,2].min())
bc = s.co[(s.co[:,1] > 0.05) & (np.abs(s.co[:,0]) < 0.08)]
print("shell back-centre z", np.histogram(bc[:,2], bins=np.arange(0.8,1.2,0.04))[0])
tl.fit(s, b, 0.004, rounds=3)
bc = s.co[(s.co[:,1] > 0.05) & (np.abs(s.co[:,0]) < 0.08)]
print("after fit back-centre z", np.histogram(bc[:,2], bins=np.arange(0.8,1.2,0.04))[0])
