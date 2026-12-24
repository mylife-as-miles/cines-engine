import sys, os, time
S = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes"
sys.path.insert(0, os.path.join(S, "..", "..", "noir-kit"))
sys.path.insert(0, S)
sys.path.insert(0, os.path.join(S, "stages"))
import bpy
from mathutils import Vector
import setkit as sk
cast = "--cast" in sys.argv
t0 = time.time()
sk.reset()
import home
home.build(cast=cast)
print("BUILD ok", round(time.time() - t0, 1), "s; objects", len(bpy.data.objects))
for n in ("fx_kitchen",):
    print(n, tuple(round(v, 3) for v in bpy.data.objects[n].location))
lap = bpy.data.objects["laptop"]
print("laptop", tuple(round(v, 3) for v in lap.location))
if cast:
    rig = bpy.data.objects["Dawn_rig"]
    pb = rig.pose.bones
    for b in ("head", "neck", "chest", "upper_arm_fk.L", "upper_arm_fk.R", "hand_fk.L", "hand_fk.R", "shin_fk.L", "foot_fk.L"):
        if b in pb:
            print(b, tuple(round(v, 3) for v in rig.matrix_world @ pb[b].head), tuple(round(v, 3) for v in rig.matrix_world @ pb[b].tail))
    # body extents
    pts = home.body_points(bpy.data.objects["Dawn"])
    print("Dawn bbox", [round(min(p[i] for p in pts), 3) for i in range(3)], [round(max(p[i] for p in pts), 3) for i in range(3)])
    # interpenetration: body points below the table top inside the table radius near top height
    kt = home.KT
    hits = [p for p in pts if (p.x - kt[0]) ** 2 + (p.y - kt[1]) ** 2 < 0.446 ** 2 and 0.70 < p.z < home.K_TOP]
    print("points inside table top slab", len(hits), [tuple(round(v, 3) for v in p) for p in hits[:5]])
    # hands vs laptop top
    lp = [p for p in pts if abs(p.x - lap.location.x) < 0.156 and abs(p.y - lap.location.y) < 0.109 and p.z < home.K_TOP + 0.0175]
    print("points inside laptop", len(lp))
if cast:
    dg = bpy.context.evaluated_depsgraph_get()
    h = bpy.data.objects["Dawn"]
    for o in [h] + list(h.children_recursive):
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
        zs = [(mw @ v.co) for v in me.vertices]
        if zs:
            lo = min(zs, key=lambda p: p.z)
            print("LOW", o.name, tuple(round(v, 3) for v in lo), "n", len(zs))
        ev.to_mesh_clear()
    print("hits min z", min((p.z for p in hits), default=None), "lap min z", min((p.z for p in lp), default=None))
