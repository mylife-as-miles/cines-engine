import bpy, sys, time
blend, frames = sys.argv[-2], [int(v) for v in sys.argv[-1].split(",")]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 480, 270
sc.cycles.samples = 1
for persist in (True, False):
    sc.render.use_persistent_data = persist
    for f in frames:
        w0, c0 = time.time(), time.process_time()
        sc.frame_set(f)
        sc.render.filepath = "$WORK/beats/pc.png"
        bpy.ops.render.render(write_still=True)
        print(f"PCOST persist {persist} frame {f}: wall {time.time() - w0:.1f} s cpu {time.process_time() - c0:.1f} s", flush=True)
