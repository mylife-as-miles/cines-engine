import sys, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_tests")
import common as C
import bpy, time
from mathutils import Matrix, Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1], load_ui=False)
import shot_b_walk as B
d = bpy.data.objects["Dawn"]; rig = bpy.data.objects[d["rig"]]; pb = rig.pose.bones
d.location = (B.PATH_X, B.hip_y(0.0), 0.0); d.rotation_euler = (0, 0, math.pi)
bpy.context.view_layer.update()
for b in pb: b.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()
def show(tag):
    for n in ("torso", "thigh_ik.L", "foot_ik.L", "MCH-shin_ik.L", "DEF-foot.L", "DEF-thigh.L"):
        print(tag, n, tuple(round(v, 3) for v in rig.matrix_world @ pb[n].head))
show("rest")
inv = rig.matrix_world.inverted()
hip_rest = (rig.matrix_world @ rig.data.bones["torso"].matrix_local).translation.copy()
tor = pb["torso"]
tor.matrix = Matrix.Translation(inv.to_3x3() @ (Vector((B.PATH_X, B.hip_y(0.0) + 0.1, 0.80)) - hip_rest)) @ tor.matrix
bpy.context.view_layer.update()
show("torso")
F = Matrix.Translation((0, 0.3, 0)) @ (rig.matrix_world @ rig.data.bones["foot_ik.L"].matrix_local)
pb["foot_ik.L"].matrix = inv @ F
t = time.time(); bpy.context.view_layer.update(); print("upd", time.time() - t)
show("foot")
