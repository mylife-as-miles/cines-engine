import sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy, numpy as np
import assemble as A, beyond_rig as br
cid, pose = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, body_obj = A.load(cid, pose)
def rep(tag):
    for n in ("Teeth", "Left_eye", "Right_eye", "Individual_brow_hairs", "Articulated_lashes", "Baked_hair_cards"):
        o = bpy.data.objects.get(f"{cid}_{n}")
        if not o: continue
        P = np.array([p[:] for p in br.eval_points(o)])
        print(tag, n, "centre", P.mean(0).round(3), "parent", o.parent_type, o.parent_bone, [m.type for m in o.modifiers], "vgroups", len(o.vertex_groups))
    print(tag, "head joint", np.round(br.bone_head(arm, "head"), 3))
rep("BIND")
import poses
M = (arm.matrix_world @ arm.pose.bones["head"].matrix).to_3x3()
poses.head_look(arm, __import__("mathutils").Vector((0, -1, -0.45)), 1.0)
rep("TURNED")
