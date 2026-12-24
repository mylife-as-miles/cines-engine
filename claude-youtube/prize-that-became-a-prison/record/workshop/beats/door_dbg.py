import bpy, sys
from mathutils import Vector, Matrix
bpy.ops.wm.open_mainfile(filepath="/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/anim_beats/blend/B7_door.blend")
sc = bpy.context.scene
for f in (1, 128):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    piv = bpy.data.objects["B7 hinge pivot"]
    print("FRAME", f, "pivot rot", tuple(round(v, 4) for v in piv.rotation_euler), "world", [tuple(round(x, 3) for x in r) for r in piv.matrix_world])
    leaf = bpy.data.objects["B7 leaf"]
    print(" leaf world t", tuple(round(v, 3) for v in leaf.matrix_world.translation), "rot z", round(leaf.matrix_world.to_euler().z, 4))
    L = bpy.data.objects["door_rake"]
    print(" rake", tuple(round(v, 3) for v in L.location), L.data.energy, L.hide_render)
    base = Vector((1.59, 7.6, 0))
    lights = [L] + [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith(("fit4", "door_hinge"))]
    for LL in lights:
        for ly in (-0.3, 0.0, 0.3):
            tgt = base + Vector((-0.300, -ly, 1.3))
            p = LL.matrix_world.translation.copy()
            hits = []
            for _ in range(8):
                d = tgt - p
                if d.length < 1e-4:
                    break
                hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, p, d.normalized(), distance=d.length + 0.003)
                if not hit:
                    break
                hits.append(f"{ob.name}@{(loc - LL.matrix_world.translation).length:.3f}")
                p = loc + d.normalized() * 0.0005
            print(f"  {LL.name} -> leaf y {ly} (dist {(tgt - LL.matrix_world.translation).length:.3f}): {hits}")
    cam = sc.camera
    for ly in (-0.3, 0.0, 0.3):
        tgt = base + Vector((-0.302, -ly, 1.3))
        d = tgt - cam.matrix_world.translation
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, cam.matrix_world.translation, d.normalized(), distance=d.length + 0.05)
        print(f"  cam ray y {ly}: hit {ob.name if ob else None} normal {tuple(round(v, 2) for v in nrm) if hit else None}")
