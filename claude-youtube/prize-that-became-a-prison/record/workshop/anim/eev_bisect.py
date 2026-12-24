import bpy, sys
mode = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=sys.argv[-2], load_ui=False, use_scripts=True)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 2
sc.render.resolution_x, sc.render.resolution_y = 160, 90
if "noblur" in mode: sc.render.use_motion_blur = False
if "nodawn" in mode:
    for o in bpy.data.objects["Dawn"].children_recursive: o.hide_render = True
if "novol" in mode:
    for o in bpy.data.objects:
        if o.type == "MESH" and o.active_material and o.active_material.node_tree and not o.active_material.node_tree.nodes.get("Material Output").inputs["Surface"].is_linked: o.hide_render = True
if "nolinks" in mode:
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            o.light_linking.receiver_collection = None; o.light_linking.blocker_collection = None
if "nohair" in mode:
    for o in bpy.data.objects["Dawn"].children_recursive:
        if o.name.endswith(("_hair", "_bun")): o.hide_render = True
if "objblur" in mode:
    for o in bpy.data.objects["Dawn"].children_recursive:
        if o.name.endswith(("_hair",)):
            print("props", [p for p in dir(o) if "blur" in p.lower()], [p for p in dir(o.cycles) if "blur" in p.lower()])
            o.cycles.use_motion_blur = False
if "noshrink" in mode:
    for o in bpy.data.objects["Dawn"].children_recursive:
        for m in getattr(o, "modifiers", []):
            if m.type == "SHRINKWRAP": m.show_render = False; print("off", o.name, m.name)
if "bakehair" in mode:
    sc.frame_set(58)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.data.objects["Dawn"].children_recursive):
        if o.type == "MESH" and o.name.endswith(("_hair", "_bun")) and len(o.modifiers):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear(); o.data = me
if "nodof" in mode:
    sc.camera.data.dof.use_dof = False
sc.frame_set(58); sc.render.filepath = sys.argv[-2] + "." + mode + ".png"
bpy.ops.render.render(write_still=True); print("RENDERED OK", mode)
