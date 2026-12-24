import sys
P = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, P); sys.path.insert(0, P + "/stages")
import bpy
from mathutils import Vector
import setkit as sk
sk.reset()
import inspection_room as ir
d = ir.dawn()
body = bpy.data.objects[d["body"]]
me = body.data
print("mats", [m.name for m in me.materials])
bi = [m.name for m in me.materials].index("blouse_Dawn")
bf = [p for p in me.polygons if p.material_index == bi]
zs = [p.center.z for p in bf]; xs = [p.center.x for p in bf]; ys = [p.center.y for p in bf]
print("blouse faces", len(bf), "z", round(min(zs), 3), round(max(zs), 3), "x", round(min(xs), 3), round(max(xs), 3), "y", round(min(ys), 3), round(max(ys), 3))
# visible (not masked) faces that are stone and in the torso front: count via evaluated mesh material indices
bpy.context.view_layer.update()
ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
vis = [p for p in ev.polygons if 1.0 < p.center.z < 1.42 and p.center.y < -0.02 and abs(p.center.x) < 0.16]
from collections import Counter
print("visible torso-front faces by material", Counter(ev.materials[p.material_index].name for p in vis))
import collections
grid = collections.Counter()
for p in vis:
    if ev.materials[p.material_index].name == "stone_Dawn":
        grid[(round(p.center.z, 1), round(abs(p.center.x), 2) >= 0.12)] += 1
print("stone visible by (z, |x|>=0.12):", sorted(grid.items()))
