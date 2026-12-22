"""What the hair in a finished picture is made of, as a layer that is laid over it.

    <bpy python> -I scenes/hair_layer.py -- STAGE CAM [--out PATH.png] [--spp 96] [--res 1920x1080] [--lamp x,y,z]

Strands are far thinner than a pixel and nearly of one colour, so any render of them, denoised or not, is a smooth sheet. This
renders no light at all, only three facts about the strands of the same head before the same camera (nothing bounces: seconds):
    red    how much of the pixel is hair
    green  the tone of the lock a strand belongs to, times red
    blue   the sheen a lamp over the camera's shoulder draws across the strands, times red: it runs along them and breaks from
           lock to lock, as on real hair. --lamp: its direction for the camera (right, up, back)
Writes out/stages/STAGE/CAM.hair.png (16 bit); a "hair" entry in design/edit/touch.json lays it in (tools/touch.py).
"""
import importlib, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "stages"), HERE, os.path.join(HERE, "..", "..", "noir-kit")]
import bpy  # noqa: E402
import setkit as sk  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
stage, name = a[:2]; out = os.path.abspath(opt("--out", os.path.join(HERE, "..", "out", "stages", stage, f"{name}.hair.png")))
W, H = (int(v) for v in opt("--res", "1920x1080").split("x")); lamp = Vector([float(v) for v in opt("--lamp", "-.45,.75,.55").split(",")]); t0 = time.time()
sk.reset(); mod = importlib.import_module(stage); mod.build(cast=True)
c = mod.CAMERAS[name]
for o in [o for o in bpy.data.objects if o.type == "CAMERA"]: bpy.data.objects.remove(o)
focus = c.get("focus"); focus = focus if focus and focus in bpy.data.objects else None
cam = sk.camera(c["loc"], c["aim"], lens=c.get("lens", 35), focus=focus, fstop=c.get("fstop", 4.0), **({"clip_end": c["clip_end"]} if "clip_end" in c else {}))
cam["stage_camera"] = name


class View:
    """bpy as the stages see it, with this file's own render call in it."""
    def __init__(self, inner, **own): self.__dict__.update(own, _inner=inner)
    def __getattr__(self, k): return getattr(self._inner, k)


def strands():
    """Red, green and blue as above, as one material over everything."""
    m = bpy.data.materials.new("hair layer"); nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new

    def do(kind, op, *v):
        n = N(kind); n.operation = op
        for k, x in enumerate(v):
            if hasattr(x, "links"): L(x, n.inputs[k])
            else: n.inputs[k].default_value = x
        return n.outputs["Value" if kind == "ShaderNodeMath" or op == "DOT_PRODUCT" else "Vector"]
    math_, vec = (lambda op, *v: do("ShaderNodeMath", op, *v)), (lambda op, *v: do("ShaderNodeVectorMath", op, *v))
    hair, info, geo = N("ShaderNodeObjectInfo").outputs["Object Index"], N("ShaderNodeHairInfo"), N("ShaderNodeNewGeometry")
    lock = N("ShaderNodeAttribute"); lock.attribute_name = "lock"; lock = lock.outputs["Fac"]
    tone = math_("ADD", math_("MULTIPLY", lock, .75), math_("MULTIPLY", info.outputs["Random"], .25))
    half = vec("NORMALIZE", vec("ADD", tuple((cam.matrix_world.to_quaternion() @ lamp).normalized()), geo.outputs["Incoming"]))
    along = math_("ADD", vec("DOT_PRODUCT", geo.outputs["Tangent"], half), math_("MULTIPLY", math_("SUBTRACT", lock, .5), .34))
    sheen = math_("POWER", math_("SQRT", math_("MAXIMUM", math_("SUBTRACT", 1.0, math_("MULTIPLY", along, along)), 0.0)), 60.0)
    rgb, e, o = N("ShaderNodeCombineColor"), N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    L(hair, rgb.inputs[0]); L(math_("MULTIPLY", hair, tone), rgb.inputs[1]); L(math_("MULTIPLY", hair, sheen), rgb.inputs[2])
    L(rgb.outputs[0], e.inputs["Color"]); L(e.outputs[0], o.inputs["Surface"]); return m


def press(*args, **kw):
    """The stage's render call: everything is as for the picture (camera, blur, who is there); only the light is not."""
    sc = bpy.context.scene; r, cy = sc.render, sc.cycles; seen, box = [], []
    bpy.context.view_layer.update()
    for ob in bpy.data.objects:
        ob.pass_index = int(ob.type == "CURVES" and "lock" in ob.data.attributes)
        if ob.pass_index and not ob.hide_render:
            seen.append(ob.name); box += [world_to_camera_view(sc, cam, ob.matrix_world @ Vector(p)) for p in ob.bound_box]
    if not seen: print(f"HAIR {stage}/{name}: no strands in this picture", flush=True); os._exit(0)
    r.use_border, r.use_crop_to_border = True, False
    lo, hi = [min(p[i] for p in box) - .03 for i in (0, 1)], [max(p[i] for p in box) + .03 for i in (0, 1)]
    r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = max(lo[0], 0), max(lo[1], 0), min(hi[0], 1), min(hi[1], 1)
    layer = bpy.context.view_layer; layer.material_override = strands(); sc.world = None; r.use_compositing = r.use_sequencer = False
    for g in [g.name for g in layer.lightgroups]: layer.lightgroups.remove(layer.lightgroups[g])      # one picture for each lamp is gigabytes
    for l in bpy.data.lights: l.energy = 0
    cy.samples, cy.use_adaptive_sampling, cy.use_denoising, cy.max_bounces = int(opt("--spp", 96)), False, False, 0
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = "Raw", "None", 0
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth, r.filepath = "PNG", "RGB", "16", out
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"HAIR {stage}/{name} {seen}: {time.time() - t:.0f} s of {time.time() - t0:.0f} s -> {out}", flush=True); os._exit(0)


view = View(bpy, ops=View(bpy.ops, render=View(bpy.ops.render, render=press)))
for m in list(sys.modules.values()):
    if getattr(m, "bpy", None) is bpy and (m is sk or (getattr(m, "__file__", None) or "").startswith(os.path.join(HERE, "stages"))): m.bpy = view
sk.render(out, 16, (W, H), exposure=0.0)
