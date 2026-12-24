import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2]); cid = sys.argv[-1]
arm = bpy.data.objects[f"{cid}_rig"]
for n in ("pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "head", "clavicle_l", "clavicle_r"):
    b = arm.data.bones[n]; p = arm.matrix_world @ b.head_local
    print(cid, n, tuple(round(c, 3) for c in p))
