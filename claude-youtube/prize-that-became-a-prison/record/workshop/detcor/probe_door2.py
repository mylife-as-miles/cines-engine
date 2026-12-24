import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import setkit as sk, props
sk.reset()
h = props.load("cell-door", size=2.1, axis="z", loc=(0, 0, 0))
bpy.context.view_layer.update()
ob = [o for o in h.children_recursive if o.type == "MESH"][0]
mw = ob.matrix_world
pts = [mw @ v.co for v in ob.data.vertices]
# profile along y at z=1.3 (between features) and z=1.7 (hinge)
for zz in (0.6, 1.25, 1.7, 1.72, 0.35, 1.02):
    row = [p for p in pts if abs(p.z - zz) < 0.02 and p.x > 0.2]
    ys = {}
    for p in row:
        k = round(p.y, 2)
        ys[k] = max(ys.get(k, 0), p.x)
    print("z", zz, " ".join(f"{k}:{v:.3f}" for k, v in sorted(ys.items()) if k < -0.25 or k > 0.3))
# hinge-side clusters in detail
for p0 in sorted([p for p in pts if p.x > 0.31 and p.y < -0.3], key=lambda p: p.z)[::25]:
    print("h", round(p0.x,3), round(p0.y,3), round(p0.z,3))
