import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import assemble as A, tailor as tl
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load("parent", "stand")
b = tl.Body(body_obj, arm)
j = b.j
hem_z = float(j["pelvis"].z - 0.05)
m = tl.masks(b, neck_up=0.005, wrist=0.0, torso_above=hem_z, arms=True)
def probe(s, label):
    bvh = BVHTree.FromPolygons([Vector(p) for p in s.co], s.faces)
    out = []
    for z in np.arange(0.86, 1.06, 0.02):
        o = Vector((b.mid_x, 1.0, z)); d = Vector((0, -1, 0))
        hs = bvh.ray_cast(o, d, 2.0); hb = b.bvh.ray_cast(o, d, 2.0)
        out.append("%.2f:%s" % (z, "G" if hs[0] is not None and (hb[0] is None or hs[2] < hb[2]) else ("g" if hs[0] is not None else "-")))
    print(label, " ".join(out))
s = tl.from_body(b, m); probe(s, "from_body")
tl.keep_components(s); probe(s, "keep")
tl.snap_boundary(s, b, neck_up=0.005, wrist=0.0, z_bottom=hem_z); probe(s, "snap")
vn = s.normals(); s.co += vn * 0.004; probe(s, "offset")
s.push_out(b, 0.004); probe(s, "push")
for r in range(3):
    s.relax(8, 0.5, boundary_lam=0.0); probe(s, f"relax{r}")
    s.push_out(b, 0.004); probe(s, f"push{r}")
