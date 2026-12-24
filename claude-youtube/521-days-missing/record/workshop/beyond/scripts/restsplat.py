import sys, bpy
sys.argv_orig = list(sys.argv)
argv = sys.argv[sys.argv.index("--") + 1:]
blend = argv[0]
bpy.ops.wm.open_mainfile(filepath=blend)
arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
hb = arm.matrix_world @ arm.pose.bones["head"].head
print("HEAD", tuple(round(c, 3) for c in hb))
bpy.ops.wm.save_as_mainfile(filepath=argv[1])
