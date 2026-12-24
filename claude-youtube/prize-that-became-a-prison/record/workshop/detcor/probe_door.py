import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
from mathutils import Vector
import setkit as sk, props
sk.reset()
h = props.load("cell-door", size=2.1, axis="z", loc=(0, 0, 0), sat=0.5, val=0.82, rough_add=0.1)
bpy.context.view_layer.update()
ob = [o for o in h.children_recursive if o.type == "MESH"][0]
mw = ob.matrix_world
pts = [mw @ v.co for v in ob.data.vertices]
print("door bbox", [round(min(p[i] for p in pts),3) for i in range(3)], [round(max(p[i] for p in pts),3) for i in range(3)])
# proud vertices (x > 0.31) outside the window area
proud = [p for p in pts if p.x > 0.315 and not (abs(p.y) < 0.33 and 1.12 < p.z < 1.88)]
import collections
grid = collections.Counter((round(p.y, 1), round(p.z, 1)) for p in proud)
for k, v in sorted(grid.items()):
    print("proud", k, v, round(max(p.x for p in proud if (round(p.y,1), round(p.z,1)) == k), 3))
b = props.load("bunk-bed", size=1.95, axis="long", loc=(0, 0, 0))
bpy.context.view_layer.update()
bp = []
for o in b.children_recursive:
    if o.type == "MESH":
        bp += [o.matrix_world @ v.co for v in o.data.vertices]
print("bunk bbox", [round(min(p[i] for p in bp),3) for i in range(3)], [round(max(p[i] for p in bp),3) for i in range(3)])
zh = collections.Counter(round(p.z, 2) for p in bp)
for z in sorted(zh):
    if zh[z] > 40:
        print("bunk z", z, zh[z])
