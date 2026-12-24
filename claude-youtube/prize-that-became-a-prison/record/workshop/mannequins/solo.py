import sys, math, bpy, mathutils
src, out = sys.argv[sys.argv.index("--") + 1:]
if src.endswith(".blend"):
    bpy.ops.wm.open_mainfile(filepath=src)
    for o in list(bpy.data.objects):
        if o.name.startswith("WGT") or o.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.data.objects:
        if o.type == "MESH":
            print("MODS", o.name, [(m.name, m.type, m.object.name if getattr(m, "object", None) else None, m.show_viewport, m.show_render) for m in o.modifiers])
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get()]
grey = bpy.data.materials.new("matte"); grey.use_nodes = True
b = grey.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.55, 0.55, 0.56, 1); b.inputs["Roughness"].default_value = 0.55
for o in meshes: o.data.materials.clear(); o.data.materials.append(grey)
fl = bpy.data.meshes.new("floor"); fl.from_pydata([(-80,-80,-0.001),(80,-80,-0.001),(80,80,-0.001),(-80,80,-0.001)], [], [(0,1,2,3)])
fo = bpy.data.objects.new("floor", fl); sc.collection.objects.link(fo)
# frame the camera to whatever size the figure really renders at
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.evaluated_get(dg).bound_box]
lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
h = hi.z - lo.z; c = (lo + hi) / 2; print("EVAL BOX", [round(v, 2) for v in lo], [round(v, 2) for v in hi])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.1
for loc, en in (((-0.6, -1.2, 1.4), 900), ((0.8, -0.6, 0.8), 260), ((0, 1.0, 1.2), 600)):
    l = bpy.data.lights.new("k", "AREA"); l.energy = en * h * h / 3; l.size = h
    lo_ = bpy.data.objects.new("k", l); lo_.location = c + mathutils.Vector(loc) * h; sc.collection.objects.link(lo_)
    cc = lo_.constraints.new("TRACK_TO"); cc.target = fo
for i, ang in enumerate((0, 35)):
    cam = bpy.data.objects.new(f"cam{i}", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    d = h * 2.3; r = math.radians(ang)
    cam.location = (c.x + d * math.sin(r), c.y - d * math.cos(r), lo.z + h * 0.55); cam.data.lens = 50
    cam.rotation_euler = (math.radians(90), 0, r)
    sc.render.engine = "CYCLES"; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = 520, 720
    sc.view_settings.view_transform = "AgX"; sc.render.filepath = out.replace(".png", f"_{i}.png"); bpy.ops.render.render(write_still=True)
print("done")
