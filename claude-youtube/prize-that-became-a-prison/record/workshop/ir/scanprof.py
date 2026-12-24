import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import props
h = props.load("xray-scanner", size=1.45, axis="z", loc=(0, 0, 0), turn_deg=0, sat=0.4)
h.scale.y *= -1
bpy.context.view_layer.update()
pts = []
for o in h.children_recursive:
    if o.type == "MESH":
        for v in o.data.vertices:
            pts.append(o.matrix_world @ v.co)
import collections
bins = collections.defaultdict(lambda: [-1, 9, -9])
for p in pts:
    b = round(p.x / 0.1) * 0.1
    e = bins[round(b, 1)]
    e[0] = max(e[0], p.z); e[1] = min(e[1], p.y); e[2] = max(e[2], p.y)
for k in sorted(bins):
    print(f"x {k:+.1f}  zmax {bins[k][0]:.2f}  y {bins[k][1]:+.2f}..{bins[k][2]:+.2f}")
