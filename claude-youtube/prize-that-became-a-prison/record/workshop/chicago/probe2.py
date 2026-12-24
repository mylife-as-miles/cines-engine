import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
h = props.load("dawn-suitcase", size=0.66, axis="z", loc=(0, 0, 0))
bpy.context.view_layer.update()
o = [o for o in h.children_recursive if o.type == "MESH"][0]
pts = [o.matrix_world @ v.co for v in o.data.vertices]
for z0 in [0.46 + 0.02 * i for i in range(11)]:
    band = [p for p in pts if z0 <= p.z < z0 + 0.02]
    if not band: continue
    xs = sorted(p.x for p in band)
    # clusters in x
    cl = []; s = xs[0]; prev = xs[0]
    for x in xs[1:]:
        if x - prev > 0.015: cl.append((s, prev)); s = x
        prev = x
    cl.append((s, prev))
    ys = [p.y for p in band]
    print(f"z {z0:.2f}: n {len(band)} x-clusters {[(round(a,3), round(b,3)) for a,b in cl]} y {min(ys):+.3f}..{max(ys):+.3f}")
# what is above 0.535 with x < -0.06 vs others
sel = [p for p in pts if p.z > 0.535 and p.x < -0.06]
oth = [p for p in pts if p.z > 0.535 and p.x >= -0.06]
print("sel", len(sel), "z", min(p.z for p in sel), max(p.z for p in sel), "y", min(p.y for p in sel), max(p.y for p in sel))
print("oth", len(oth), oth and (min(p.z for p in oth), max(p.z for p in oth), min(p.x for p in oth), max(p.x for p in oth), min(p.y for p in oth), max(p.y for p in oth)))
