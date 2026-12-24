import sys, math, bpy
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages")
bpy.ops.wm.read_factory_settings(use_empty=True)
import words
sc = bpy.context.scene
def plane(n, v, rgb, rough=.6):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)]); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o)
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; me.materials.append(m)
plane("floor", [(-9, -9, 0), (9, -9, 0), (9, 3, 0), (-9, 3, 0)], (.05, .07, .12), .12)
plane("wall", [(-9, 3, 0), (9, 3, 0), (9, 3, 6), (-9, 3, 6)], (.03, .16, .17))
a = words.standing("t", [("GOODNIGHT", .8, 0.), ("MAY 29, 2025", .3, .75), ("UTAH", .3, 1.25)], (0, 1.2), 0, lambda x, y: 0., align="l")
b = words.wall("w", [("NOVEMBER 10, 2026", .34), ("Indicted on one count: transportation", .17, .40), ("of a minor with intent to engage in", .17), ("criminal sexual activity", .17)], (-4.0, 3, 4.3), (1, 0, 0), (0, 0, 1), depth=.16)
words.show(a, True); words.show(b, True)
def lamp(n, loc, e, col, size):
    l = bpy.data.lights.new(n, "AREA"); l.energy, l.color, l.size = e, col, size; o = bpy.data.objects.new(n, l); o.location = loc; sc.collection.objects.link(o); return o
k = lamp("k", (4.5, -1.5, 5), 420, (1, .8, .52), .5); k.rotation_euler = (math.radians(42), 0, math.radians(52))
f = lamp("f", (-6, -4, 5), 260, (.35, .55, 1), 3); f.rotation_euler = (math.radians(50), 0, math.radians(-45))
c = bpy.data.cameras.new("c"); c.lens = 30; o = bpy.data.objects.new("c", c); o.location = (0, -7.2, 1.9); o.rotation_euler = (math.radians(91), 0, 0); sc.collection.objects.link(o); sc.camera = o
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .03, .07, 1)
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.view_settings.view_transform = "AgX"
sc.render.filepath = sys.argv[-1]; bpy.ops.render.render(write_still=True)
