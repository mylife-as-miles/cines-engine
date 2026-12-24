import bpy, sys, time
blend, out, frame = sys.argv[-3], sys.argv[-2], int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 640, 360
sc.cycles.samples = 32
sc.cycles.use_animated_seed = False
sc.frame_set(frame)
for mode in ("haze", "nohaze"):
    if mode == "nohaze":
        for o in bpy.data.objects:
            if o.type == "MESH" and o.material_slots and all(s.material and s.material.use_nodes and
                    any(n.type == "OUTPUT_MATERIAL" and n.inputs["Volume"].is_linked and not n.inputs["Surface"].is_linked
                        for n in s.material.node_tree.nodes) for s in o.material_slots):
                o.hide_render = True
                print("HIDE", o.name)
    sc.render.filepath = f"{out}_{mode}.png"
    t0, c0 = time.time(), time.process_time()
    bpy.ops.render.render(write_still=True)
    print(f"HAZEAB {mode}: wall {time.time() - t0:.1f} s cpu {time.process_time() - c0:.1f} s", flush=True)
