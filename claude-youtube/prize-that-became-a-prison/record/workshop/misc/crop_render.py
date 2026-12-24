import bpy, sys
a = sys.argv[sys.argv.index("--")+1:]
blend, frame, out, res, spp = a[0], int(a[1]), a[2], a[3], int(a[4])
border = [float(v) for v in a[5].split(",")] if len(a) > 5 else None
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in res.split("x"))
sc.cycles.samples = spp
sc.frame_set(frame)
if border:
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = border
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
