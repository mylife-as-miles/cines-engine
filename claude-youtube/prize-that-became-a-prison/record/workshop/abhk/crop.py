import sys, fcntl, time
import bpy
blend, out, frame = sys.argv[-3], sys.argv[-2], int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.render.use_border = True; sc.render.use_crop_to_border = True
sc.render.border_min_x, sc.render.border_max_x = 0.50, 0.80
sc.render.border_min_y, sc.render.border_max_y = 0.25, 0.62
sc.render.threads_mode, sc.render.threads = "FIXED", 4
sc.frame_set(frame)
dg = bpy.context.evaluated_depsgraph_get()
r = bpy.data.objects["rain"].evaluated_get(dg)
print("RAIN verts", len(r.data.vertices))
sc.render.filepath = out
lock = open("/tmp/cines_render.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
t = time.time(); bpy.ops.render.render(write_still=True); print("CROP T", round(time.time() - t, 1), "spp", sc.cycles.samples)
