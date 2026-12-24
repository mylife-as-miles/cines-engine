"""lab.py WIDTH SPP TAG: one render of late_response with three suns in their own light groups, its outline, and several skies alone
-> $S/agents/sun/L/<tag>.npz (scene linear)"""
import importlib, math, os, sys, tempfile, time
S = "$WORK"
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
for p in (os.path.join(ST, "..", "..", "noir-kit"), ST, ST + "/stages", S + "/agents/sun/lab"):
    sys.path.insert(0, p)
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector
import setkit as sk
import light_layers as LL
import state_pictures as SP
W, SPP, TAG = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
MAIN = "nomain" not in sys.argv
sys.argv = ["shoot.py", "--", "desert_late", "late_response", "x.png"]
t0 = time.time()
sk.reset()
import desert_late as mod
assert "/agents/sun/lab/" in mod.__file__, mod.__file__
import skies
sc = bpy.context.scene
name = "late_response"
c = mod.CAMERAS[name]
if MAIN:
    mod.build()
sc.render.threads_mode, sc.render.threads = "FIXED", 4
cam = sk.camera(c["loc"], c["aim"], lens=c["lens"], focus=None, fstop=c["fstop"], clip_end=c["clip_end"])
cam["stage_camera"] = name
cam.data.shift_y = c["shift_y"]
print(f"build {time.time() - t0:.1f} s", flush=True)
res = (W, W * 9 // 16)
out = {}
def exr(path, spp, mode="RGB"):
    s = sc.render.image_settings
    s.file_format, s.color_mode, s.color_depth = "OPEN_EXR", mode, "16"
    sc.render.use_compositing = False
    sc.render.filepath = path
    sc.cycles.samples = spp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(path)
    img.colorspace_settings.name = "Non-Color"
    px = np.empty(res[0] * res[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(res[1], res[0], 4)[::-1].copy()
tmp = tempfile.mkdtemp(prefix="sunlab_")
if MAIN:
    road = mod.road
    for g, d in ():
        o = road.OBJ["sun"].copy()
        o.data = o.data.copy()
        sc.collection.objects.link(o)
        o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(mod.mt._toward(*d)))
        for k, v in dict(mod.DAY_LIGHT, angle=math.radians(mod.DAY_LIGHT["angle"])).items():
            setattr(o.data, k, v)
        o.hide_render = False
        LL.group(g, o)
    mod.apply(name)
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    mod.world(w)
    LL.group("sky")
    w.lightgroup = "sky"
    sc.world = w
    sc.camera.data.clip_start, sc.camera.data.clip_end = 0.05, 40000.0
    def once(path):
        SP.cycles(sc, SPP, res)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    t = time.time()
    out.update(LL.render_layers(once))
    print(f"main {time.time() - t:.1f} s", flush=True)
    # the outline of the land against the sky
    t = time.time()
    m = bpy.data.materials.new("flat")
    bpy.context.view_layer.material_override = m
    sc.render.film_transparent = True
    SP.cycles(sc, 8, res)
    sc.cycles.max_bounces = 0
    out["alpha"] = exr(tmp + "/a.exr", 12, "RGBA")[..., 3]
    sc.render.film_transparent = False
    print(f"alpha {time.time() - t:.1f} s", flush=True)
    np.savez(f"{S}/agents/sun/L/{TAG}.npz", **{k: v.astype(np.float16) for k, v in out.items()})
if MAIN:
    # the cars at the final's own size
    t = time.time()
    sc.render.film_transparent = False
    bpy.context.view_layer.material_override = None
    r = sc.render
    x0, x1, y0, y1 = 0.51, 0.71, 0.53, 0.73
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
    full = (1600, 900)
    size = (round(full[0] * x1) - round(full[0] * x0), round(full[1] * (1 - y0)) - round(full[1] * (1 - y1)))
    real = LL._exr_to_array
    LL._exr_to_array = lambda path, _: real(path, size)
    def once2(path):
        SP.cycles(sc, 42, full)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    crop = LL.render_layers(once2)
    LL._exr_to_array = real
    np.savez(f"{S}/agents/sun/L/{TAG}_crop.npz", **{k: v.astype(np.float16) for k, v in crop.items()})
    print(f"crop {size} {time.time() - t:.1f} s; total {time.time() - t0:.1f} s", flush=True)
    sys.exit(0)
# the skies alone
t = time.time()
for o in bpy.data.objects:
    if o.type != "CAMERA":
        o.hide_render = True
bpy.context.view_layer.material_override = None
sc.view_layers[0].use_pass_combined = True
SP.cycles(sc, 6, res)
sk_out = {}
lens = sc.camera.data.lens
for k, spec in skies.skies(mod).items():
    w = bpy.data.worlds.new("s " + k)
    mod.sky.build_world(w, spec, 1.6 * 36.0 / lens / 1920.0)
    sc.world = w
    sk_out[k] = exr(tmp + "/s.exr", 6)[..., :3]
np.savez(f"{S}/agents/sun/L/{TAG}_skies.npz", **{k: v.astype(np.float16) for k, v in sk_out.items()})
print(f"skies {len(sk_out)} in {time.time() - t:.1f} s; total {time.time() - t0:.1f} s", flush=True)
