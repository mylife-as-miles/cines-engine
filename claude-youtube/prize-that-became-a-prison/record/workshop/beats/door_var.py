import bpy, sys
out = sys.argv[-1]
mode = sys.argv[-2]
bpy.ops.wm.open_mainfile(filepath=sys.argv[-3])
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 320, 180
sc.cycles.samples = 16
if mode == "nopersist":
    sc.render.use_persistent_data = False
if mode == "noblur":
    sc.render.use_motion_blur = False
for f in [int(v) for v in sys.argv[-4].split(",")]:
    sc.frame_set(f)
    sc.render.filepath = f"{out}_{mode}_{f}.png"
    bpy.ops.render.render(write_still=True)
