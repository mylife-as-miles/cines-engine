import bpy, sys, time, fcntl
from mathutils import Vector
blend, out = sys.argv[-2], sys.argv[-1]
lock = open("/tmp/cines_render.lock", "w")
def run(tag, fn):
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 480, 270
    sc.cycles.samples = 8
    for n in ("corridor_dust", "shaft_dust"): bpy.data.objects[n].hide_render = True
    sc.render.use_motion_blur = False
    fn(sc)
    sc.frame_set(30)
    sc.render.filepath = f"{out}_{tag}.png"
    fcntl.flock(lock, fcntl.LOCK_EX)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    fcntl.flock(lock, fcntl.LOCK_UN)
    print("PROF", tag, round(dt, 1), flush=True)
def strong(sc):
    bpy.data.lights["cell6_shaft"].energy = 3000
def outside(sc):
    o = bpy.data.objects["cell6_shaft"]; o.location = (1.2, -0.42, 1.55)
    o.rotation_euler = (Vector((-1.0, -0.3, 0.6)) - o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.data.lights["cell6_shaft"].energy = 600
    bpy.data.lights["cell6_shaft"].spot_size = 0.6
for tag, fn in (("strong", strong), ("outside", outside)):
    run(tag, fn)
