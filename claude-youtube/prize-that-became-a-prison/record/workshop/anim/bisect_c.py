import bpy, time, sys
keep = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath="$WORK/anim/c_static.blend", load_ui=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 480, 270
sc.cycles.samples = 1
sc.frame_start, sc.frame_end = 57, 59
sc.render.filepath = sys.argv[-2]
cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
def keepit(idb):
    n = idb.name
    if keep == "haze": return isinstance(idb, bpy.types.Material) and ("haze" in n)
    if keep == "door": return n in ("vd_leaf", "vd_leak") or (isinstance(idb, bpy.types.Light) and n == "vd_leak")
    return False
for idb in list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.lights):
    if idb in cams or keepit(idb): continue
    if getattr(idb, "animation_data", None): idb.animation_data_clear()
    nt = getattr(idb, "node_tree", None)
    if nt is not None and nt.animation_data: nt.animation_data_clear()
for o in bpy.data.objects:
    if o.name.endswith("_dust") and keep != "dust": o.hide_render = True
st = {}
def pre(scene, *a): st["t"] = time.time(); st["c"] = time.process_time()
def post(scene, *a): print("BI", keep, scene.frame_current, round(time.time() - st["t"], 1), round(time.process_time() - st["c"], 1), flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
bpy.ops.render.render(animation=True)
