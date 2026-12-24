import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import numpy as np
import setkit as sk
import props
sk.reset()
h = props.load("xray-scanner", size=1.45, axis="z", sat=1.0)
bpy.context.view_layer.update()
o = [o for o in bpy.data.objects if o.type == "MESH"][0]
mw = np.array(o.matrix_world)
co = np.array([v.co[:] for v in o.data.vertices]) @ mw[:3, :3].T + mw[:3, 3]
no = np.array([v.normal[:] for v in o.data.vertices]) @ mw[:3, :3].T
no /= np.linalg.norm(no, axis=1, keepdims=True)
m = (co[:, 0] > 0.27) & (co[:, 2] > 0.86)
q, n = co[m], no[m]
c = q.mean(0)
u, s, vt = np.linalg.svd(q - c)
print("monitor centre", c.round(3), "plane normal", vt[2].round(3), "extent sv", s.round(3))
print("mean normal of points with normal.x>0.3", n[n[:, 0] > 0.3].mean(0).round(3), (n[:, 0] > 0.3).sum())
# the screen side: points whose normal is aligned with the plane normal, either sign
for sgn in (1, -1):
    k = (n @ (sgn * vt[2])) > 0.8
    print("side", sgn, k.sum(), "centre", q[k].mean(0).round(3) if k.any() else None)
# belt: points with x in (0.3, 1.0) -> top height histogram
b = (co[:, 0] > 0.35) & (co[:, 0] < 1.0)
q = co[b]
print("belt region z max", q[:, 2].max().round(3), "y", q[:, 1].min().round(3), q[:, 1].max().round(3))
hist, edges = np.histogram(q[:, 2], bins=20)
for hh, e in zip(hist, edges):
    print(f"  z {e:.3f}: {hh}")
# tunnel: points on +X face plane x in 0.15..0.25, find the opening (absence of points) z,y
f = (co[:, 0] > 0.15) & (co[:, 0] < 0.26)
q = co[f]
print("tunnel face pts", f.sum())
for zb in np.arange(0.4, 1.45, 0.05)[::-1]:
    row = ""
    for yb in np.arange(-0.6, 0.6, 0.04):
        k = (q[:, 2] >= zb) & (q[:, 2] < zb + 0.05) & (q[:, 1] >= yb) & (q[:, 1] < yb + 0.04)
        row += "#" if k.sum() > 2 else ("." if k.any() else " ")
    print(f"  z{zb:.2f} {row}")
# feet / base on the floor
fl = co[:, 2] < 0.02
print("floor contact pts", fl.sum(), co[fl][:, 0].min().round(3), co[fl][:, 0].max().round(3))
