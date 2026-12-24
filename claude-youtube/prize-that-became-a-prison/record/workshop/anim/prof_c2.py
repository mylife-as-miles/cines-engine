import bpy, sys, time, fcntl
blend, out = sys.argv[-2], sys.argv[-1]
lock = open("/tmp/cines_render.lock", "w")
def run(tag, fn):
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 640, 360
    sc.cycles.samples = 12
    fn(sc)
    sc.frame_set(58)
    sc.render.filepath = f"{out}_{tag}.png"
    fcntl.flock(lock, fcntl.LOCK_EX)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    fcntl.flock(lock, fcntl.LOCK_UN)
    print("PROF", tag, round(dt, 1), flush=True)
def dustnoblur(sc):
    bpy.data.objects["corridor_dust"].cycles.use_motion_blur = False
def step5(sc):
    dustnoblur(sc); sc.cycles.volume_step_rate = 5.0
def bare(sc):
    sc.render.use_motion_blur = False
    bpy.data.objects["corridor_dust"].hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith("haze") or o.name == "room_haze": o.hide_render = True
for tag, fn in (("dustnoblur", dustnoblur), ("step5", step5), ("bare", bare)):
    run(tag, fn)
