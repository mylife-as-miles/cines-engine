import sys, time, math
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
import bpy
import mannequin as mq
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
t0 = time.time()
mq.build("Dawn", mq.WOMAN, mq.Outfit(top=(0.14, 0.10, 0.07), coat=True), pose={"head_pitch": 0.3, "spine": 0.08}, location=(-1.2, 0, 0))
mq.build("Dawn2", mq.WOMAN, mq.Outfit(top=(0.22, 0.22, 0.24)), pose={"l_flex": 0.9, "l_elbow": 0.8, "r_flex": 0.1, "head_turn": 0.4}, location=(0, 0, 0))
mq.build("Officer", mq.MAN, mq.Outfit(top=(0.05, 0.07, 0.11), bottom=(0.04, 0.05, 0.08), cap=True), pose={"r_flex": 1.2, "r_abd": 0.2, "r_elbow": 0.1, "head_pitch": 0.1}, location=(1.2, 0, 0), facing=0.3)
print("build", round(time.time()-t0, 1), "s")
fl = bpy.data.meshes.new("floor"); fl.from_pydata([(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)], [], [(0,1,2,3)])
fo = bpy.data.objects.new("floor", fl); sc.collection.objects.link(fo)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.15
for loc, en in (((-2, -3, 4), 450), ((3, -1, 3), 120), ((0, 3, 3), 350)):
    l = bpy.data.lights.new("k", "AREA"); l.energy = en; l.size = 2
    lo = bpy.data.objects.new("k", l); lo.location = loc; sc.collection.objects.link(lo)
    lo.rotation_euler = (0, 0, 0); c = lo.constraints.new("TRACK_TO"); c.target = bpy.data.objects["Dawn2"]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (2.6, -4.6, 1.6); cam.rotation_euler = (math.radians(84), 0, math.radians(28)); cam.data.lens = 40
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.filepath = sys.argv[-1]
t0 = time.time(); bpy.ops.render.render(write_still=True); print("render", round(time.time()-t0, 1), "s")
