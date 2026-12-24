import sys, time
S="/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
D="$WORK/cast"
sys.path.insert(0, S); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit"); sys.path.insert(0, D)
import bpy, setkit as sk
from mathutils import Vector
sk.reset()
import people, probe
a = sys.argv[sys.argv.index("--")+1:]
tag, poses = a[0], a[1].split(",")
X = {"stand": 0.0, "sit_floor": 1.6, "sit_edge": 3.2}
for p in poses:
    h = people.teen(f"T_{p}", pose=p, seat_z=0.45)
    h.location.x = X[p]
bpy.context.view_layer.update()
tint = {"_body": 0.85, "_hood": 0.6, "_hoodie": 0.5, "casualsuit02": 0.32, "shoes": 0.3}
for p in poses:
    x = X[p]
    hd = bpy.data.objects[f"T_{p}_hood"]
    dg = bpy.context.evaluated_depsgraph_get()
    ev = hd.evaluated_get(dg); me = ev.to_mesh()
    c = sum((ev.matrix_world @ v.co for v in me.vertices), Vector()) / len(me.vertices)
    ev.to_mesh_clear()
    objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(f"T_{p}")]
    body_c = Vector((x, -0.05, 1.0 if p == "stand" else 0.5))
    for view, off, aim, lens in (("hb", (0.15, 0.75, 0.25), c, 60), ("hs", (-0.8, -0.05, 0.0), c, 60),
                                 ("hq", (-0.55, 0.55, 0.15), c, 60), ("full", (0.4, 2.3, 0.55), body_c, 45)):
        probe.shade(dict(loc=tuple((aim if view != "full" else body_c) + Vector(off)), aim=tuple(aim), lens=lens),
                    f"{D}/{tag}_{p}_{view}.png", res=(320, 320), tint=tint, objs=objs)
