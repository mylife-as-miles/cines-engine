import sys, math, bpy, mathutils
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/noir-kit")
a = sys.argv[sys.argv.index("--") + 1:]
blend, lowglb, out = a
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith("WGT") or o.name in ("metarig.001", "rig") or o.type in ("CAMERA", "LIGHT"):
        bpy.data.objects.remove(o, do_unlink=True)
rig = bpy.data.objects["rig.001"]; body = bpy.data.objects["lowman_shoes"]
def height(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs for c in o.evaluated_get(dg).bound_box]
    return min(p.z for p in pts), max(p.z for p in pts)
z0, z1 = height([body]); s = 1.75 / (z1 - z0)
rig.scale = [v * s for v in rig.scale]; rig.location = (-1.2, 0, 0)
bpy.context.view_layer.update(); z0, _ = height([body]); rig.location.z -= z0
# the low-poly male
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=lowglb)
new = [o for o in bpy.data.objects if o not in before]
root = [o for o in new if o.parent is None]
meshes = [o for o in new if o.type == "MESH"]
z0, z1 = height(meshes); s2 = 1.75 / (z1 - z0)
for r in root: r.scale = [v * s2 for v in r.scale]; r.location = (1.2, 0, 0)
bpy.context.view_layer.update(); z0, _ = height(meshes)
for r in root: r.location.z -= z0
# our procedural woman for comparison
import mannequin as mq
mq.build("Ours", mq.WOMAN, mq.Outfit(top=(0.55, 0.55, 0.56), bottom=(0.55, 0.55, 0.56), shoes=(0.5, 0.5, 0.5)), location=(0.0, 0, 0))
grey = bpy.data.materials.new("matte"); grey.use_nodes = True
b = grey.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.55, 0.55, 0.56, 1); b.inputs["Roughness"].default_value = 0.55
for o in [body] + meshes:
    o.data.materials.clear(); o.data.materials.append(grey)
fl = bpy.data.meshes.new("floor"); fl.from_pydata([(-8,-8,0),(8,-8,0),(8,8,0),(-8,8,0)], [], [(0,1,2,3)])
fo = bpy.data.objects.new("floor", fl); sc.collection.objects.link(fo)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.08
for loc, en in (((-3, -4, 5), 900), ((4, -2, 3), 250), ((0, 4, 4), 600)):
    l = bpy.data.lights.new("k", "AREA"); l.energy = en; l.size = 3
    lo = bpy.data.objects.new("k", l); lo.location = loc; sc.collection.objects.link(lo)
    c = lo.constraints.new("TRACK_TO"); c.target = fo
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0.0, -6.0, 1.1); cam.rotation_euler = (math.radians(88), 0, 0); cam.data.lens = 40
for tag, objs in (("structure", [body]), ("lowpoly", meshes)): print("HEIGHT", tag, [round(v, 2) for v in height(objs)])
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
sc.render.resolution_x, sc.render.resolution_y = 1400, 640
sc.view_settings.view_transform = "AgX"
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("done")
