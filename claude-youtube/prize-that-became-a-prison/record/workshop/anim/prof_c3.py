import bpy, sys, time, fcntl, os
blend, out = sys.argv[-2], sys.argv[-1]
lock = open("/tmp/cines_render.lock", "w")
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 640, 360
bpy.data.objects["corridor_dust"].cycles.use_motion_blur = False
for f, spp in ((58, 1), (58, 12), (59, 1), (59, 12), (60, 12)):
    sc.cycles.samples = spp
    t = time.time(); sc.frame_set(f); tf = time.time() - t
    sc.render.filepath = f"{out}_{f}_{spp}.png"
    fcntl.flock(lock, fcntl.LOCK_EX)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    fcntl.flock(lock, fcntl.LOCK_UN)
    print("PROF", f, spp, "frame_set", round(tf, 2), "render", round(dt, 1), "load", os.getloadavg()[0], flush=True)
