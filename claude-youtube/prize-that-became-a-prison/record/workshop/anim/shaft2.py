import bpy, sys, time, fcntl
blend, out = sys.argv[-2], sys.argv[-1]
lock = open("/tmp/cines_render.lock", "w")
def run(tag, energy, peak):
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 480, 270
    sc.cycles.samples = 10
    sc.render.use_motion_blur = False
    bpy.data.lights["cell6_shaft"].energy = energy
    nt = bpy.data.materials["shaft_haze"].node_tree
    for n in nt.nodes:
        if n.type == "MAP_RANGE":
            n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = 0.45 * peak, 1.55 * peak
    sc.frame_set(30)
    sc.render.filepath = f"{out}_{tag}.png"
    fcntl.flock(lock, fcntl.LOCK_EX)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    fcntl.flock(lock, fcntl.LOCK_UN)
    print("PROF", tag, round(dt, 1), flush=True)
run("e12k_p015", 12000, 0.015)
run("e40k_p010", 40000, 0.010)
