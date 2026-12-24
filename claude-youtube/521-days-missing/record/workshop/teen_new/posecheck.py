"""numbers only: apply a pose to the editor's export and print the joints. Nothing is rendered."""
import sys, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy
import beyond_rig as br
import assemble, poses
cid, pose, preset = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
holder, arm, meshes = br.load(os.path.join(assemble.OUT, "editor", f"{cid}-{preset}.glb"), cid)
body = bpy.data.objects[f"{cid}_Fitted_body"]
def show(tag):
    bpy.context.view_layer.update()
    print(tag, {b: [round(v, 3) for v in br.bone_head(arm, b)] for b in ("thigh_l", "calf_l", "foot_l", "ball_l", "foot_r", "ball_r", "calf_r", "upperarm_l", "lowerarm_l", "hand_l", "middle_01_l", "middle_03_l", "lowerarm_r", "hand_r", "middle_03_r", "head")})
show("BEFORE")
poses.apply(cid, pose, holder, arm, type("B", (), {"obj": body}), [])
show("AFTER ")
