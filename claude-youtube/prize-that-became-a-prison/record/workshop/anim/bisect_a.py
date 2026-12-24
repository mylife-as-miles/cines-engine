import bpy, time, sys
keep = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath="out/anim_tests/blend/A_typing.blend", load_ui=False, use_scripts=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 480, 270
sc.cycles.samples = 1
sc.frame_start, sc.frame_end = 57, 59
sc.render.filepath = sys.argv[-2]
cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
rig = bpy.data.objects["Dawn"]["rig"]
for idb in list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.lights) + list(bpy.data.cameras):
    if idb in cams or (isinstance(idb, bpy.types.Camera)): continue
    if keep == "rig" and idb.name == rig: continue
    if keep == "keys" and idb.name.startswith("key "): continue
    if keep == "all": continue
    if getattr(idb, "animation_data", None): idb.animation_data_clear()
if len(sys.argv) > 4 and sys.argv[-3] == "hide":
    d = bpy.data.objects["Dawn"]
    for o in d.children_recursive:
        if o.type == "MESH" and any(t in o.name for t in ("_hair", "_bun", "_eye", "_shoes")):
            o.hide_render = True
            print("hidden", o.name, [m.type for m in o.modifiers])
st = {}
def pre(scene, *a): st["t"] = time.time(); st["c"] = time.process_time()
def post(scene, *a): print("BA", keep, scene.frame_current, round(time.time() - st["t"], 1), round(time.process_time() - st["c"], 1), flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
bpy.ops.render.render(animation=True)
