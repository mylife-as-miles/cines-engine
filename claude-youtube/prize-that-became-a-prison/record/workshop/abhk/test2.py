import sys, fcntl, time
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/scenes/anim_tests")
import common as C
import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="out/ab_hk/blend/AB_HK.blend", load_ui=False)
sc = bpy.context.scene
d = bpy.data.objects["Dawn"]; rig = bpy.data.objects[d["rig"]]
F = int(sys.argv[-1])
sc.frame_set(F)
hip = rig.matrix_world @ rig.pose.bones["torso"].head
cam = sc.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
loc = Vector((3.75, hip.y - 3.7, 0.62)); aim = Vector((5.0, hip.y + 8.0, 0.78))
m = C.aim_matrix(loc, aim); cam.matrix_world = m
cam.data.shift_y = 0.09
cam.data.dof.focus_distance = (Vector((5.45, hip.y, 1.15)) - loc).length
rain = bpy.data.objects["rain"]
a = rain.data.attributes["radius"]; vals = [0.0]*len(a.data); a.data.foreach_get("value", vals)
a.data.foreach_set("value", [v*2.2 for v in vals])
nt = bpy.data.materials["rain water"].node_tree
mix = next(n for n in nt.nodes if n.type == "MIX_SHADER"); mix.inputs[0].default_value = 0.45
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.cycles.samples = 24; sc.cycles.use_denoising = False
sc.render.threads_mode = "FIXED"; sc.render.threads = 4
sc.render.filepath = f"{sys.argv[-2]}"
lock = open("/tmp/cines_render.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
t = time.time(); bpy.ops.render.render(write_still=True); print("T", time.time() - t)
