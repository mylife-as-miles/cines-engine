import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy, collections
import setkit as sk, props
sk.reset()
b = props.load("bunk-bed", size=1.95, axis="long", loc=(0, 0, 0))
bpy.context.view_layer.update()
bp = []
for o in b.children_recursive:
    if o.type == "MESH":
        bp += [o.matrix_world @ v.co for v in o.data.vertices]
for zlo, zhi in ((0.3, 0.42), (0.42, 0.56), (1.3, 1.42), (1.42, 1.56), (1.56, 1.8)):
    sel = [p for p in bp if zlo <= p.z < zhi]
    inner = [p for p in sel if abs(p.x) < 0.7 and abs(p.y) < 0.35]
    print(f"z {zlo}-{zhi}: {len(sel)} verts, interior {len(inner)}, interior z max {max([p.z for p in inner], default=0):.3f}",
          "y range", round(min(p.y for p in sel), 3), round(max(p.y for p in sel), 3))
# top surface height map over the interior
g = collections.defaultdict(float)
for p in bp:
    if 1.0 < p.z < 1.7:
        k = (round(p.x / 0.25) * 0.25, round(p.y / 0.15) * 0.15)
        g[k] = max(g[k], p.z)
for k in sorted(g):
    print("top", k, round(g[k], 3))
