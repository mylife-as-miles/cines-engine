import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, numpy as np
import props
bpy.ops.wm.read_factory_settings(use_empty=True)
h = props.load("handbag-tote", size=0.35, axis="long")
o = [c for c in h.children_recursive if c.type == "MESH"][0]
nt = o.material_slots[0].material.node_tree
img = next(n.image for n in nt.nodes if n.type == "TEX_IMAGE" and n.label == "BASE COLOR")
W, H = img.size
a = np.empty(W * H * 4, np.float32)
img.pixels.foreach_get(a)
a = a.reshape(H, W, 4)
cu, cv = 0.1210, 0.0600
px, py = int(cu * W), int(cv * H)
r = 160
blk = a[py - r:py + r, px - r:px + r, :3]
med = np.median(blk.reshape(-1, 3), axis=0)
diff = np.abs(blk - med).sum(axis=2)
print("centre px", px, py, "median", med)
ys, xs = np.nonzero(diff > 0.12)
print("anomalous px", len(xs))
if len(xs):
    print("bbox x", xs.min() + px - r, xs.max() + px - r, "y", ys.min() + py - r, ys.max() + py - r)
    # cluster near centre
    d = np.hypot(xs - r, ys - r)
    sel = d < 80
    print("near bbox x", xs[sel].min() + px - r, xs[sel].max() + px - r, "y", ys[sel].min() + py - r, ys[sel].max() + py - r, "n", sel.sum())
    print("colour of anomaly", blk[ys[sel], xs[sel]].mean(axis=0))
# print a coarse map of diff
step = 16
for yy in range(0, 2 * r, step)[::-1]:
    print("".join("#" if diff[yy:yy + step, xx:xx + step].max() > 0.12 else ("+" if diff[yy:yy + step, xx:xx + step].max() > 0.06 else ".") for xx in range(0, 2 * r, step)))
