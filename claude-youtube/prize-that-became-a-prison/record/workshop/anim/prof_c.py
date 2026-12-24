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
def homog(sc):
    for o in bpy.data.objects:
        if o.name.startswith("haze") and o.active_material and any(n.type == "TEX_NOISE" for n in o.active_material.node_tree.nodes):
            nt = o.active_material.node_tree
            pv = next(n for n in nt.nodes if n.type == "PRINCIPLED_VOLUME")
            for l in list(pv.inputs["Density"].links): nt.links.remove(l)
            pv.inputs["Density"].default_value = 0.0042
def nodust(sc):
    bpy.data.objects["corridor_dust"].hide_render = True
def noblur(sc):
    sc.render.use_motion_blur = False
def novol(sc):
    for o in bpy.data.objects:
        if o.name.startswith("haze") or o.name == "room_haze": o.hide_render = True
for tag, fn in (("homog", homog), ("nodust", nodust), ("noblur", noblur), ("novol", novol)):
    run(tag, fn)
