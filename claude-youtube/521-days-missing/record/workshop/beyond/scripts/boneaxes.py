import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/cast")
import bpy
import beyond_rig as br
bpy.ops.wm.read_factory_settings(use_empty=True)
h, arm, meshes = br.load("/home/user/BeyondEngine/Projects/521-cast/editor/mother-relaxed.glb", "x")
pairs = [("upperarm_l","lowerarm_l"),("lowerarm_l","hand_l"),("hand_l","middle_01_l"),("index_01_l","index_02_l"),("index_02_l","index_03_l"),("thumb_01_l","thumb_02_l"),("thigh_l","calf_l"),("calf_l","foot_l"),("spine_03","spine_04"),("neck_01","head"),("upperarm_r","lowerarm_r")]
for a, b in pairs:
    pa = arm.pose.bones[a]
    y = (arm.matrix_world.to_3x3() @ pa.matrix.to_3x3() @ __import__("mathutils").Vector((0,1,0))).normalized()
    d = (br.bone_head(arm, b) - br.bone_head(arm, a)).normalized()
    print("AXIS", a, "angle(boneY, child) = %.1f" % math.degrees(y.angle(d)), "child dir", [round(v,2) for v in d])
print("CHILDREN", {b.name: [c.name for c in b.children][:4] for b in arm.pose.bones if b.name in ("hand_l","lowerarm_l","upperarm_l")})
