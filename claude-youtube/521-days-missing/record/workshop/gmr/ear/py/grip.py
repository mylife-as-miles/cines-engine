"""The standing figure alone before a plain wall: the raised hand from several sides.
   grip.py OUT VARIANT "az,el,dist,lens;..." [nohair] [WxH] [spp]       az 0 = from behind her, 90 = from her right side"""
import sys, time, math, importlib, resource
R = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
sys.path[:0] = [R + "/../../noir-kit", R, R + "/stages", "$WORK/gmr/ear/py"]
import bpy, setkit as sk, cast_link
from mathutils import Vector
out, variant, views = sys.argv[1:4]; rest = sys.argv[4:]
size = next((tuple(int(v) for v in a.split("x")) for a in rest if "x" in a and a[0].isdigit()), (480, 270))
spp = next((int(a) for a in rest if a.isdigit()), 10)
sk.reset(); t = time.time()
who = cast_link.place("parent", "stand", turn_deg=-8.0)
if variant != "asis":
    mod = importlib.import_module("pose"); mod.apply(who, variant)
if "nohair" in rest:
    for o in who.objects:
        if "hair" in o.name: o.hide_render = True
aim = Vector((-0.10, -0.05, 1.545))
for a in rest:
    if a.startswith("aim="): aim = Vector([float(v) for v in a[4:].split(",")])
def area(loc, at, size, w, rgb):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = w, size, rgb
    o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.6, 0.8, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
cy = sc.cycles; sc.render.engine = "CYCLES"; cy.device = "CPU"; cy.samples = spp; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 3; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05
sc.render.threads_mode, sc.render.threads = "FIXED", 3
sc.render.resolution_x, sc.render.resolution_y = size; sc.view_settings.view_transform = "AgX"; sc.render.use_persistent_data = True
print("ready %.1f s" % (time.time() - t), flush=True)
lights = []
for i, v in enumerate(views.split(";")):
    az, el, dist, lens = (float(x) for x in v.split(","))
    a, e = math.radians(az), math.radians(el)
    d = Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    for o in lights: bpy.data.objects.remove(o)
    side = Vector((-d.y, d.x, 0)).normalized()                       # to the picture's right
    lights = [area(aim + (d * .5 + side * 1.0 + Vector((0, 0, .35))).normalized() * 1.2, aim, .35, 14, (1, .86, .7)), area(aim + (d * .4 - side * 1.0 + Vector((0, 0, .1))).normalized() * 1.2, aim, .6, 5, (.6, .75, 1))]
    for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
    cam = sk.camera(tuple(aim + d * dist), tuple(aim), lens=lens, focus=None, fstop=16.0); cam.data.clip_start = .01; cam.data.dof.use_dof = False
    sc.render.filepath = f"{out}_{i}.png"; sc.render.image_settings.file_format = "PNG"; t = time.time(); bpy.ops.render.render(write_still=True)
    print("VIEW", i, v, "%.1f s" % (time.time() - t), "GB %.2f" % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6), flush=True)
