import sys, bpy, mathutils
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
b = bpy.data.objects["lowman_shoes"]; r = bpy.data.objects["rig.001"]
print("body parent", b.parent.name if b.parent else None, b.parent_type, "body scale", tuple(round(v,3) for v in b.scale), "matrix scale", tuple(round(v,3) for v in b.matrix_world.to_scale()))
for m in b.modifiers: print("  mod", m.name, m.type, getattr(m, "object", None) and m.object.name)
dg = bpy.context.evaluated_depsgraph_get(); e = b.evaluated_get(dg)
pts = [b.matrix_world @ mathutils.Vector(c) for c in e.bound_box]; print("eval z", round(min(p.z for p in pts),2), round(max(p.z for p in pts),2))
r.scale = (1, 1, 1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = b.evaluated_get(dg)
pts = [b.matrix_world @ mathutils.Vector(c) for c in e.bound_box]; print("rig scale 1 -> eval z", round(min(p.z for p in pts),2), round(max(p.z for p in pts),2))
print("pose of rig: ", r.pose is not None, "IK_FK props:", {k: r.pose.bones[k].get("IK_FK") for k in ("upper_arm_parent.L", "thigh_parent.L") if k in r.pose.bones})
