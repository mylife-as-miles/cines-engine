"""safe_room, camera window: the morning after, the film's last picture, and the answer to girl_room's goodnight: the same girl before a
window, her back to us. There it was night, she sat and a phone lit her; here it is day, she has got up from a clean white bed and stands at the glass, her
hands are empty, and the light comes from outside: the first sun over the linen, a curtain and the floor, an open sky over far dry hills. Nobody
else, no name, no letters, no place anybody could know; the one bright picture at the end.

The bed is the night picture's (safe_room_set.bed), with the hollow where she sat. The figure is cast_link's ("teen", "stand"),
never re-posed, seen from behind (checked in build()); no pane gives her back. (Until 23 Dec she sat on the bed in the cellar's pose.) A small set of its own, built only when this camera is asked for.
Every light is in its own light group, balanced in MIX without another render."""
import math
import os

import bpy  # first
import numpy as np
from mathutils import Matrix, Vector

import girl_room_her as gh
import girl_room_v2 as v2
import light_layers as ll
import room_layers as rl
import safe_room_mats as mt
import safe_room_set as st
import setkit as sk
from basement_room_set import bx, tube

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = rl.mark(HERE, ("safe_room_window.py", "safe_room_set.py", "safe_room_mats.py", "room_layers.py", "girl_room_v2.py"))
X0, X1, Y0, TOP = -3.6, 2.7, -8.0, 3.05                            # inner faces; the window's wall stands at y = 0
WIN = (-0.95, 1.15, 0.34, 2.66)
BED_AT = (-0.40, -1.50)                                            # how far the night picture's bed is moved
HER, TURN = (0.82, -0.58, 0.0), 174.0                              # beside the bed's head, an arm's length from the glass
CLOTHES = {"top": "#dfe3e4", "trousers": "#8c93a3", "shoes": "#efece4"}
SUN = (14.0, 20.0)                                                 # its light travels this far to the right of straight at us, and falls this steeply
EXPOSURE = 0.0
CAMERA = dict(loc=(-0.12, -4.75, 1.16), aim=(0.42, 0.0, 1.29), lens=32, focus="focus_window", fstop=5.6,
              exposure=EXPOSURE, beat="the last picture: the morning")
MIX = {"sun": (13.0, 8.0, 4.0), "sky": (2.2, 2.4, 2.85), "view": 1.5, "room": (7.6, 6.9, 6.6)}
G = {}


def _light(name, kind, loc, watts, aim, **kw):
    li = bpy.data.lights.new(name, kind)
    li.color, li.energy = (1.0, 1.0, 1.0), watts
    for k, v in kw.items():
        setattr(li, k, v)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = ob.visible_glossy = False
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector(aim).normalized().to_track_quat("-Z", "Y")
    return ob


def shell():
    x0, x1, z0, z1 = WIN
    w, t = mt.M["wall"], 0.30
    bx("floor", X0 - 0.2, X1 + 0.2, Y0, t, -0.1, 0.0, mt.M["lino"])
    bx("ceiling", X0 - 0.2, X1 + 0.2, Y0, t, TOP, TOP + 0.1, mt.M["ceiling"])
    for nm, a, b, lo, hi in (("l", X0 - 0.2, x0, 0, TOP), ("r", x1, X1 + 0.2, 0, TOP), ("u", x0, x1, 0, z0), ("o", x0, x1, z1, TOP)):
        bx(f"wall_far_{nm}", a, b, 0.0, t, lo, hi, w)
    bx("wall_left", X0 - 0.2, X0, Y0, 0.0, 0, TOP, w)
    bx("wall_right", X1, X1 + 0.2, Y0, 0.0, 0, TOP, w)
    bx("wall_near", X0, X1, Y0 - 0.2, Y0, 0, TOP, w)
    for nm, a, b in (("a", X0, x0 - 0.02), ("b", x1 + 0.02, X1)):
        bx("cove_" + nm, a, b, -0.014, 0.0, 0.0, 0.10, mt.M["cove"], bevel=0.004)
    bx("cove_u", x0 - 0.02, x1 + 0.02, -0.014, 0.0, 0.0, 0.10, mt.M["cove"], bevel=0.004)
    bx("cove_right", X1 - 0.014, X1, Y0, 0.0, 0.0, 0.10, mt.M["cove"], bevel=0.004)
    bx("rail_right", X1 - 0.030, X1, Y0, -0.02, 0.86, 0.99, mt.M["rail wood"], bevel=0.008)
    for nm, a, b in (("rail_a", X0, x0 - 0.42), ("rail_b", x1 + 0.42, X1)):
        bx(nm, a, b, -0.030, 0.0, 0.86, 0.99, mt.M["rail wood"], bevel=0.008)


def window():
    x0, x1, z0, z1 = WIN
    p, y, f = mt.M["window paint"], 0.17, 0.058
    a, b = x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3
    for nm, u, v, lo, hi in (("b", x0, x1, z0, z0 + f), ("t", x0, x1, z1 - f, z1), ("l", x0, x0 + f, z0, z1), ("r", x1 - f, x1, z0, z1),
                             ("m1", a - 0.026, a + 0.026, z0 + 0.05, z1 - 0.05), ("m2", b - 0.026, b + 0.026, z0 + 0.05, z1 - 0.05)):
        bx(f"win_{nm}", u, v, y - 0.032, y + 0.032, lo, hi, p, bevel=0.006)
    bx("win_fan", x0 + f, x1 - f, y - 0.026, y + 0.026, z1 - 0.56, z1 - 0.512, p, bevel=0.005)
    bx("sill", x0 - 0.05, x1 + 0.05, -0.085, 0.15, z0 - 0.036, z0, p, bevel=0.008)
    g = bx("win_pane", x0 + f, x1 - f, y - 0.002, y + 0.002, z0 + f, z1 - f, mt.M["window pane"])
    g.visible_shadow = g.visible_diffuse = False


def drape(name, xa, xb, seed, m, folds):
    """A curtain drawn aside: `folds` pleats between xa and xb, gathered at the hooks, opening as they fall, its hem just off the floor."""
    r = np.random.RandomState(seed)
    ph = r.uniform(0, 6.28, 8)
    n, k = folds * 26 + 1, 58
    s, z = np.linspace(0, 1, n), np.linspace(0, 1, k)
    top, hem = TOP - 0.13, 0.045
    P, UV = [], []
    for v in z:                                                    # 0 at the hem, 1 at the hooks
        fall = 1 - v
        t = 2 * math.pi * folds * (s + 0.035 * np.sin(6.0 * s + ph[0]) + 0.012 * fall * np.sin(9.0 * s + 2.2 * fall + ph[1]))
        amp = (0.030 + 0.030 * fall ** 0.7) * (1 + 0.30 * np.sin(7.0 * s + ph[2]))
        y = -0.105 + amp * (np.sin(t) + 0.20 * np.sin(2 * t + ph[3]) + 0.10 * fall * np.sin(3 * t + ph[4])) + 0.012 * fall * np.sin(3.0 * s + ph[5])
        wide = 1.0 + 0.10 * fall ** 1.3
        x = (xa + xb) / 2 + (s - 0.5) * (xb - xa) * wide + 0.35 * amp * np.sin(2 * t + 0.6) + 0.010 * fall * np.sin(2.6 * fall + ph[6])
        P.append(np.stack([x, np.minimum(y, -0.012), np.full(n, hem + v * (top - hem)) + 0.006 * fall * np.sin(5 * s + ph[7])], 1))
        UV.append(np.stack([s * (xb - xa) * 2.4, np.full(n, v * (top - hem))], 1))
    return st.grid(name, np.array(P), np.array(UV), m, sub=1)


def curtains():
    m = mt.cloth("day curtain", (0.74, 0.665, 0.52), pitch=0.0012, sheen=0.15, var=0.05, bump=0.25, through=0.50)
    x0, x1, _, _ = WIN
    drape("day_curtain_l", x0 - 0.46, x0 + 0.10, 5, m, 7)
    drape("day_curtain_r", x1 - 0.20, x1 + 0.44, 9, m, 8)
    tube("day_rod", (x0 - 0.62, -0.105, TOP - 0.105), (x1 + 0.60, -0.105, TOP - 0.105), 0.013, mt.M["alu"], verts=20)


def outside():
    """Sky and far dry hills, painted soft on a wide sheet that gives its own light; the light that comes in is the lamps'."""
    v2.view("safe morning", sky=((1.30, 0.98, 0.66), (1.18, 1.02, 0.84), (0.86, 0.92, 0.98), (0.56, 0.74, 0.98), (0.36, 0.56, 0.92)), cloud=(1.45, 1.20, 0.96),
            far=(0.46, 0.40, 0.44), near=(0.47, 0.335, 0.225), trees=(0.24, 0.185, 0.105), mist=(0.92, 0.74, 0.52), ground=(0.60, 0.45, 0.255), shrubs=(0.27, 0.22, 0.12))
    import girl_room_mats as gm
    me = bpy.data.meshes.new("morning")
    me.from_pydata([(-60, 38, -9), (70, 38, -9), (70, 38, 40), (-60, 38, 40)], [], [(0, 1, 2, 3)])
    me.materials.append(gm.M["safe morning"])
    o = bpy.data.objects.new("morning", me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = o.visible_diffuse = False
    G["view"] = o


def lights():
    x0, x1, z0, z1 = WIN
    az, el = (math.radians(v) for v in SUN)
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el)))
    G["sun"] = _light("sun", "SUN", (0, 4, 4), 3.0, d, angle=math.radians(1.1))
    G["sky"] = _light("sky", "AREA", ((x0 + x1) / 2, 0.36, (z0 + z1) / 2 + 0.1), 60.0, (0.0, -1.0, -0.12), shape="RECTANGLE", size=x1 - x0, size_y=z1 - z0)
    G["room"] = _light("room", "AREA", (-0.6, -6.4, 2.9), 26.0, (0.05, 0.62, -0.78), shape="RECTANGLE", size=4.6, size_y=2.6)


def bed():
    """The night picture's bed, its head under the window."""
    had = set(bpy.data.objects)
    st.bed()
    bpy.context.view_layer.update()                                # (without it the places of things just made are not known yet)
    for o in [o for o in bpy.data.objects if o not in had]:
        o.hide_render = o.name.startswith("guard")                 # no rail by day
        if o.parent is None:
            o.matrix_world = Matrix.Translation((*BED_AT, -0.06 if o.name.startswith("mattress") else 0.0)) @ o.matrix_world    # (it came through the sheet's hollow)


def matte_hair(who):
    """Her hair without its gloss, in this picture only. Against the window the strands' shine picks up the glare of the white hood they lie
    on and draws a white band across the nape, so the long hair reads as a short cut over a bow (checked 23 Dec 2026: with the same strands
    matte it is one fall of dark hair from her head to her shoulder blades). The strands themselves are the ones every other picture has."""
    m = bpy.data.materials.new("morning hair")
    m.use_nodes = True
    k = m.node_tree.nodes["Principled BSDF"].inputs
    k["Base Color"].default_value, k["Roughness"].default_value, k["Specular IOR Level"].default_value = (0.022, 0.013, 0.009, 1.0), 1.0, 0.0
    for o in (o for o in who.objects if o.type == "CURVES" or "scalp" in o.name):
        o.data.materials.clear()
        o.data.materials.append(m)


def her():
    import cast_link
    sheet = cast_link._sheet()
    spec = sheet.SPEC["teen"]
    keep = spec["color"]
    spec["color"] = dict(keep, **CLOTHES)
    try:
        who = cast_link.place("teen", "stand", loc=HER, turn_deg=TURN)
    finally:
        spec["color"] = keep
    for o in who.objects:
        o.visible_glossy = False
        if o in who.phones or any(w in o.name.lower() for w in ("teeth", "eye", "lash", "brow")):
            o.hide_render = True                                   # (nothing of a face is even loaded; her hands are empty)
    off = cast_link.check_teen(who, CAMERA["loc"])
    if off < 140:
        raise ValueError(f"the camera is only {off:.0f} degrees off her front")
    # She stands against the light: the lamps pass her hair by, and it is seen by what the room throws back.
    gh.apart(who, [G["room"], G["sun"], G["sky"], G["view"]])
    gh.shade(who)
    matte_hair(who)
    print(f"SAFE the morning: the camera {off:.0f} degrees off her front", flush=True)
    G["who"] = who


def render(out, samples, res, exposure, noise_threshold=0.03):
    sc = bpy.context.scene
    sc.cycles.seed, sc.cycles.use_animated_seed, sc.cycles.sample_clamp_indirect = 7, False, 6.0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.transparent_max_bounces = 16
    sc.camera.data.clip_end = 200.0
    rl.groups(dict(sun=[G["sun"]], sky=[G["sky"]], view=[G["view"]], room=[G["room"]]))
    lay = rl.layers("safe_room_window", CODE, samples, res, exposure, noise_threshold, bounces=8)
    d = ll.view(rl.mix(lay, MIX, air=((8, 0.05), (34, 0.05), (130, 0.05))), exposure)
    ll.write_png(out, d)
    rl.report(out, d)
    return d


def build(cast=True):
    mt.build()
    mt.wall("wall", upper=(0.60, 0.545, 0.43), lower=(0.150, 0.275, 0.265))
    shell()
    window()
    curtains()
    outside()
    lights()
    e = bpy.data.objects.new("focus_window", None)
    bpy.context.scene.collection.objects.link(e)
    e.location = (HER[0], HER[1], HER[2] + 1.25)
    bed()
    if cast:
        her()
    sk.render = render
