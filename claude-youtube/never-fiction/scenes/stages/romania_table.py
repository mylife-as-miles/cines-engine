"""romania_table: a family's front room in a small town in the south of Romania, Christmas, the last blue of the afternoon in the window. Five
places are laid. Four have been used: everybody has just got up. The fifth, across the table, has its napkin folded, its glass clean, its
own candle lit, and nobody has sat there.

Everything gold in the film is here. Cameras: wide, chair, window, door, candle. The flames, the steam and the snow move with the frame.
"""
import math
import os
import traceback

import bpy  # first
import numpy as np

import romania_table_food as food
import romania_table_kit as k
import romania_table_room as room
import romania_table_soft as soft
import romania_table_tree as tree
import romania_table_ware as ware
from romania_table_kit import M, CANDLE, GOLD, SNOW

HER = (-0.10, 0.205)                                               # the middle of her plate
CAMERAS = {
    "wide": dict(loc=(1.36, -2.02, 1.43), aim=(-0.20, 0.35, 0.83), lens=36, focus="her_mark", fstop=4.0, final_res=(1920, 1080)),
    "chair": dict(loc=(0.47, -0.52, 1.20), aim=(-0.10, 0.36, 0.815), lens=47, focus="her_plate", fstop=3.2, final_res=(1920, 1080)),
    "window": dict(loc=(0.16, -0.98, 1.06), aim=(-0.62, 1.20, 0.96), lens=42, focus="orange_top", fstop=3.5),
    "door": dict(loc=(2.52, 1.30, 1.55), aim=(-0.28, -0.06, 0.86), lens=38, focus="her_mark", fstop=4.5),
    "candle": dict(loc=(0.36, -0.13, 0.925), aim=(0.155, 0.25, 0.895), lens=70, focus="her_candle", fstop=3.2),
}
EXPOSURE = 0.0
FLAMES = {}


def light():
    """The last blue of the day outside, its shade coming in at the window; candles on the table; one lamp behind us; the fir's small lights."""
    w = room.WIN
    cx = (w["x0"] + w["x1"]) / 2
    k.light("sky", "AREA", (cx - 1.5, 9.0, 7.5), SNOW, 900.0, (cx - 0.5, 4.5, 0.0), shape="RECTANGLE", size=14.0, size_y=9.0)
    k.light("window_shade", "AREA", (cx, room.Y1 + 0.50, 1.42), SNOW, 15.0, (cx + 0.25, 0.0, 0.70), shape="RECTANGLE", size=1.10, size_y=1.15)
    wd = bpy.context.scene.world or bpy.data.worlds.new("dusk")
    bpy.context.scene.world = wd


def dusk():
    """What stands behind everything outside: the evening sky, still light at its foot."""
    m = bpy.data.materials.new("evening sky")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    _, _, z = k.xyz(nt, k.world_pos(nt))
    c = k.mix(nt, k.ramp(nt, z, 1.5, 9.0), (0.150, 0.270, 0.520), (0.040, 0.095, 0.270))
    c = k.mix(nt, k.ramp(nt, k.nz(nt, k.world_pos(nt), 0.16, 4, 0.55, stretch=(1, 1, 3)), 0.42, 0.66, 0.0, 0.55), c, (0.105, 0.160, 0.300))
    e = k.node(nt, "ShaderNodeEmission")
    k.put(nt, c, e.inputs["Color"])
    e.inputs["Strength"].default_value = 1.0
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    a = np.linspace(-1.25, 1.25, 40)
    V = np.concatenate([np.stack([-0.8 + 24 * np.sin(a), 2 + 22 * np.cos(a), np.full(40, z_)], 1) for z_ in (-1.0, 16.0)])
    o = k.mesh("sky_back", V, k.grid_faces(40, 2)[:, ::-1], m)
    o.visible_diffuse = o.visible_shadow = False


def drifting(nt, v, speed, start=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    """The vector v carried along by `speed` units every ten seconds of film (24 frames each), for ever."""
    mp = k.node(nt, "ShaderNodeMapping")
    nt.links.new(v, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = scale
    for f in (1, 241):
        mp.inputs["Location"].default_value = [q + d * (f - 1) / 240 for q, d in zip(start, speed)]
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
    act = nt.animation_data.action
    for c in (act.fcurves if hasattr(act, "fcurves") else [c for la in act.layers for s in la.strips for b in s.channelbags for c in b.fcurves]):
        c.extrapolation = "LINEAR"
        for q in c.keyframe_points:
            q.interpolation = "LINEAR"
    return mp.outputs[0]


def steam(x, y, z, seed, size=0.16, strength=0.10):
    """Warm air above the hot dish: two or three thin veils that turn slowly. They move with the frame."""
    m = bpy.data.materials.new(f"steam {seed}")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    uv = k.uvs(nt)
    u, v, _ = k.xyz(nt, uv)
    warp = k.nz(nt, drifting(nt, uv, (0.0, -2.2, 1.3), (seed * 3.1, 0.0, seed)), 2.2, 2)
    p = k.vec(nt, k.add(nt, u, k.mul(nt, k.sub(nt, warp, 0.5), 0.9)), k.mul(nt, v, 0.55), float(seed))
    n = k.nz(nt, drifting(nt, p, (0.0, -1.6, 0.9)), 4.2, 4, 0.55)
    edge = k.mul(nt, k.ramp(nt, k.math_(nt, "ABSOLUTE", k.sub(nt, u, 0.5)), 0.46, 0.10, soft=True), k.mul(nt, k.ramp(nt, v, 0.0, 0.16, soft=True), k.ramp(nt, v, 1.0, 0.30, soft=True)))
    a = k.mul(nt, k.mul(nt, k.ramp(nt, n, 0.46, 0.74, soft=True), edge), strength)
    d, t, tr, mx, s2 = (k.node(nt, q) for q in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    d.inputs[0].default_value = t.inputs[0].default_value = (0.95, 0.95, 0.95, 1)
    s2.inputs[0].default_value = 0.5
    nt.links.new(d.outputs[0], s2.inputs[1])
    nt.links.new(t.outputs[0], s2.inputs[2])
    k.put(nt, a, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(s2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    nu, nv = 14, 22
    U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    an = seed * 1.1 + 0.9 * W
    r = size * (0.55 + 0.25 * W) * (U - 0.5) * 2
    V = np.stack([x + r * np.cos(an) + 0.03 * np.sin(4 * W + seed), y + r * np.sin(an) + 0.02 * np.cos(3 * W + seed), z + W * size * 2.6], -1).reshape(-1, 3)
    o = k.mesh("steam", V, k.grid_faces(nu, nv), m, uv=np.stack([U, W], -1).reshape(-1, 2))
    o.visible_shadow = o.visible_diffuse = False
    k.subdiv(o)


def place_setting(at, turn, on, used=True, seed=1, glass=True, wine=0.4):
    """A place as somebody sits at it: plate, fork left, knife right, glass at the knife's tip. `turn`: the way the sitter looks (0 = +y)."""
    rng = np.random.default_rng(seed)
    a = math.radians(turn)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    at = np.array(at)
    q = lambda x, y: at + R @ np.array((x, y))
    z = on(*at) + 0.0008
    if used:
        ware.plate(f"plate_{seed}", *at, z, "plate used", turn=turn + rng.uniform(-60, 60))
        x, y = q(-0.018, -0.005)
        ware.fork(f"fork_{seed}", x, y, z + 0.0118, turn + rng.uniform(20, 50), tilt=-5.0)
        x, y = q(0.030, -0.010)
        ware.knife(f"knife_{seed}", x, y, z + 0.0125, turn + rng.uniform(-38, -18))
    else:
        o = ware.plate("her_plate", *at, z, "plate", turn=turn)
        x, y = q(-0.152, -0.012)
        ware.fork("her_fork", x, y, on(x, y) + 0.0008, turn + 0.8)
        x, y = q(0.150, -0.010)
        ware.knife("her_knife", x, y, on(x, y) + 0.0008, turn - 0.6)
        x, y = q(0.181, -0.012)
        ware.spoon("her_spoon", x, y, on(x, y) + 0.0008, turn - 1.0)
    if glass:
        x, y = q(0.148, 0.150)
        ware.stem_glass(f"glass_{seed}" if used else "her_glass", x, y, on(x, y) + 0.0006, wine)
    return z


def table_things(on, flat):
    """What the family has put on the table, and what an hour of eating has done to it."""
    o = lambda x, y, up=0.0006: on(x, y) + up
    hz = place_setting(HER, 180, on, used=False, seed=5, wine=0.0)
    soft.folded_napkin("her_napkin", (HER[0], HER[1], hz + 0.0074), 180 + 2.0)
    k.empty("her_mark", (HER[0], 0.72, 0.80))
    # the four who have got up
    place_setting((-0.345, -0.335), 0, on, seed=1, wine=0.30)
    place_setting((0.455, -0.340), 0, on, seed=2, wine=0.62)
    place_setting((-0.575, -0.055), -90, on, seed=3, wine=0.12)
    place_setting((0.670, -0.050), 90, on, seed=4, glass=False)
    ware.tumbler("glass_4", 0.525, 0.090, o(0.525, 0.090), 0.45)
    # light
    z = o(-0.415, 0.050)
    FLAMES["a"] = ware.candle("candle_a", -0.415, 0.050, ware.stick("stick_a", -0.415, 0.050, z, 0.150), h=0.165, seed=11, watts=1.5, size=1.06, lean=(0.05, -0.03))
    z = o(0.655, 0.240)
    FLAMES["b"] = ware.candle("candle_b", 0.655, 0.240, ware.stick("stick_b", 0.655, 0.240, z, 0.128), h=0.105, seed=12, watts=1.4, size=0.98, lean=(-0.06, 0.02))
    z = o(0.170, 0.245)
    FLAMES["her"] = ware.candle("candle_her", 0.170, 0.245, ware.saucer_stick("stick_her", 0.170, 0.245, z, 200), h=0.098, r=0.0118, seed=13, watts=1.5, size=1.10, lean=(0.03, -0.05))
    k.empty("her_candle", FLAMES["her"])
    # the hot dish
    z = o(0.335, -0.085)
    food.dish_of_rolls(0.335, -0.085, z, lambda n, x, y, z_, r, h: ware.bowl(n, x, y, z_, 0.140, 0.072))
    for i in range(3):
        steam(0.335 + 0.03 * (i - 1), -0.085 + 0.012 * i, z + 0.115, 11 + i)
    ware.spoon("serving_spoon", 0.405, -0.150, z + 0.106, -38, tilt=-26, size=1.35)
    # polenta on its board, a wedge gone
    z = o(0.430, 0.235)
    b = k.mesh("polenta_board", *k.lathe_geo([(0.0, 0.0), (0.118, 0.0), (0.122, 0.004), (0.122, 0.013), (0.119, 0.017), (0.0, 0.017)], 72), M["board"])
    b.location = (0.430, 0.235, z)
    food.polenta_cake(0.430, 0.235, z + 0.017, gap=(3.6, 4.55))
    # sour cream
    z = o(0.205, 0.095)
    ware.bowl("cream_bowl", 0.205, 0.095, z, 0.054, 0.042, "plain white")
    food.blob("cream", (0.205, 0.095, z + 0.0185), 0.041, "cream", 3, 0.16, 0.42)
    ware.spoon("cream_spoon", 0.222, 0.060, z + 0.044, 14, tilt=-34, size=0.82)
    # the sweet loaf on a board with two slices cut, in front of everything
    z = o(-0.205, -0.140)
    b = k.block("loaf_board", (0.335, 0.158, 0.017), (-0.205, -0.140, z + 0.0085), M["board"], 0.006, rot=(0, 0, math.radians(5)))
    h = k.empty("loaf_at", (-0.172, -0.112, z + 0.0172), 100)
    food.sweet_loaf("sweet_loaf", h, 0.190)
    import romania_table_shape as sh
    h = k.empty("loaf_slice_a", (-0.050, -0.176, z + 0.0178), 101, tilt=(0, 0))
    h.rotation_euler = (math.radians(-79), 0, math.radians(108))
    food.slice_("slice_a", sh.loaf_outline(140), 0.016, 0.15, 0.14, "sweet cut", "sweet crust", h, seed=3)
    # bread: half the round loaf and its slices, where the two at the front could both reach
    z = o(0.060, -0.305)
    k.block("bread_board", (0.330, 0.190, 0.019), (0.060, -0.305, z + 0.0095), M["board"], 0.007, rot=(0, 0, math.radians(-4)))
    h = k.empty("bread_at", (0.010, -0.275, z + 0.019), 62)
    food.bread_half("bread", h)
    for i, (x, y, yaw, lie, t) in enumerate(((0.116, -0.318, 70, -74, 0.014), (0.150, -0.322, 64, -66, 0.013))):
        h = k.empty(f"bread_slice_at{i}", (x, y, z + 0.0195), yaw)
        h.rotation_euler = (math.radians(lie), 0, math.radians(yaw + 90))
        food.slice_(f"bread_slice{i}", sh.bread_outline(132) * 0.97, t, 0.26, 0.13, "bread cut", "crust", h, seed=6 + i)
    ware.knife("bread_knife", 0.050, -0.398, o(0.05, -0.398), -84)
    # oranges on a country plate, walnuts in a small bowl
    z = o(-0.435, 0.235)
    ware.bowl("orange_bowl", -0.435, 0.235, z, 0.120, 0.046, turn=40)
    for i, (x, y, zz, r) in enumerate(((-0.046, -0.022, 0.046, 0.0365), (0.036, -0.036, 0.047, 0.0385), (0.030, 0.044, 0.046, 0.0360), (-0.040, 0.050, 0.046, 0.0375), (-0.003, 0.006, 0.101, 0.0370))):
        q = food.orange(f"orange_{i}" if i < 4 else "orange_top", (-0.435 + x, 0.235 + y, z + zz), r, tuple(np.random.default_rng(i).uniform(-1.2, 1.2, 3)), seed=i)
    z = o(0.095, -0.035)
    ware.bowl("nut_bowl", 0.095, -0.035, z, 0.072, 0.040, turn=80)
    food.walnuts([(0.095 + 0.040 * math.cos(a), -0.035 + 0.040 * math.sin(a), z + 0.030) for a in np.linspace(0, 5.4, 6)] + [(0.095, -0.036, z + 0.028), (0.080, -0.030, z + 0.052), (0.112, -0.044, z + 0.053)])
    # somebody's orange, half eaten; its peel; shells
    z = o(-0.655, -0.205)
    for i in range(4):
        food.segment(f"segment_{i}", (-0.580 + 0.016 * i, -0.085 + 0.011 * i, on(-0.575, -0.055) + 0.022), (math.pi / 2 - 0.35, 0.25 * i, 0.5 + 0.4 * i))
    for i, (x, y, rot, s) in enumerate(((-0.655, -0.175, (0.2, 0.1, 0.4), 1.0), (-0.690, 0.070, (2.9, 0.1, 1.4), 0.9), (-0.655, 0.100, (-0.15, 0.2, 2.2), 0.7))):
        food.peel_piece(f"peel_{i}", (x, y, o(x, y) + (0.0 if abs(rot[0]) < 1 else 0.012)), rot, s, seed=i + 2, curl=0.9)
    rng = np.random.default_rng(8)
    for i, (x, y, kn) in enumerate(((0.300, -0.395, False), (0.322, -0.425, False), (0.276, -0.430, True), (0.610, -0.400, False), (-0.215, -0.420, False), (-0.190, -0.395, True))):
        food.half_shell(f"shell_{i}", (x, y, o(x, y) + 0.0148), (rng.normal(math.pi / 2, 0.2), 0, rng.uniform(0, 6.28)), seed=1 + i % 3, kernel=kn)
    food.walnuts([(-0.140, -0.445, o(-0.14, -0.445) + 0.0165), (0.262, 0.020, o(0.262, 0.02) + 0.0165)], seed=9)
    ware.bottle("wine_bottle", -0.655, 0.245, o(-0.655, 0.245), 0.42)
    c = k.mesh("cork", *k.lathe_geo([(0.0, -0.019), (0.0095, -0.019), (0.0108, -0.017), (0.0112, 0.014), (0.0102, 0.0185), (0.0, 0.019)], 24), M["cork"])
    c.location, c.rotation_euler = (-0.590, 0.330, o(-0.59, 0.33) + 0.0110), (math.pi / 2, 0, 0.7)
    # napkins as they were dropped
    soft.dropped_napkin("napkin_r", (0.300, -0.315, o(0.30, -0.315)), 30, 2)
    soft.dropped_napkin("napkin_l", (-0.545, -0.330, o(-0.545, -0.33)), 120, 4, tight=0.46)
    # bread is never cut without crumbs
    food.crumbs([(0.060, -0.395, o(0.06, -0.395), 0.09, 120), (0.455, -0.450, o(0.45, -0.45), 0.10, 46), (-0.345, -0.450, o(-0.34, -0.45), 0.09, 40), (0.10, -0.31, o(0.06, -0.305) + 0.019, 0.07, 90), (-0.67, -0.05, o(-0.68, -0.05), 0.05, 24), (-0.05, -0.24, o(-0.05, -0.24), 0.05, 30)])
    food.crumbs([(-0.10, -0.175, o(-0.205, -0.14) + 0.0172, 0.045, 110), (-0.02, -0.215, o(-0.02, -0.215), 0.04, 30)], seed=12, m="crumb dark")


def chairs():
    hers = ware.chair("chair_her", (HER[0], 0.640), 180)
    soft.cushion(hers)
    at = {"nl": ((-0.43, -0.900), 14), "nr": ((0.60, -1.000), -24), "l": ((-1.090, -0.130), -78), "r": ((1.215, 0.030), 101)}
    for n, (p, t) in at.items():
        ware.chair("chair_" + n, p, t)
    p, t = at["nr"]
    o, P, nu, nv = soft.over_chair("shawl", p, t, 0.62, 1.05, "shawl", slip=0.04, front=0.38, seed=3, step=0.015, skew=0.10, mass=0.45, bend=1.2, t=0.0042)
    soft.fringe(P, nu, nv, "shawl")
    p, t = at["l"]
    soft.over_chair("apron", p, t, 0.50, 0.70, "apron", slip=-0.05, front=0.45, seed=5, skew=-0.12, mass=0.2, bend=0.3)


def finish():
    """Render settings that belong to this place: no fireflies from the glass, light through lace, a breath of glow round the flames."""
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 4.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 24, 8, 8
    c.diffuse_bounces, c.glossy_bounces = 4, 4


def build(cast=True):
    part = os.environ.get("RT_PART", "")
    for q in (ware, room, food, tree, soft):
        q.materials()
    if part:
        return bench(part)
    room.shell()
    room.window()
    room.curtain()
    room.yard()
    dusk()
    room.stove()
    room.wall_rug()
    room.doorway()
    soft.draught_roll(room.Y1 + 0.115, room.WIN["z0"] + 0.004)
    soft.cactus(-1.08, room.Y1 + 0.060, room.WIN["z0"] + 0.004)
    ware.table()
    on, flat, _ = ware.table_cloth(spots())
    table_things(on, flat)
    chairs()
    soft.stool(-1.70, 1.26)
    soft.bucket(-1.70, 1.26, 0.40)
    tree.dressed((-1.70, 1.26, 0.52), 1.16, 20)
    h = soft.cupboard()
    soft.lamp(-1.52, -2.06, h)
    light()
    finish()


def spots():
    W, H = 2.16, 1.42
    c = lambda x, y: (x - 0.04 - 0.009 + W / 2, y + 0.06 + 0.007 + H / 2)
    return [(*c(0.575, -0.205), 0.033, "ring"), (*c(-0.245, -0.245), 0.011, "wine"), (*c(-0.232, -0.262), 0.0035, "wine"), (*c(0.44, -0.17), 0.007, "drop"), (*c(0.47, -0.155), 0.003, "drop"), (*c(0.50, -0.19), 0.0045, "drop")]


# ---------------------------------------------------------------- the bench: props under plain light, to look at their making
def bench(part):
    """RT_PART=ware+food (or all): every group on its own floor, six metres apart; cameras ware_a, food_a, ..."""
    CAMERAS.clear()
    for i, n in enumerate(BENCH if part == "all" else part.split("+")):
        was = set(bpy.data.objects)
        k.span("bench", (-1.5, 1.5), (-3, 3), (-0.05, 0.0), M["cupboard"], 0)
        big = n in ("chair", "fir", "stove")
        k.light("bench_key", "AREA", (-1.6, -1.8, 2.0) if big else (-0.8, -0.9, 1.3), GOLD, 60.0 if big else 12.0, (0, 0, 0.05), size=0.25)
        k.light("bench_fill", "AREA", (1.4, 1.4, 1.6) if big else (1.2, 0.9, 1.0), (0.5, 0.7, 1.0), 45.0 if big else 9.0, (0, 0, 0.05), size=0.8)
        try:
            views = BENCH[n]()
        except Exception:                                          # one broken prop must not cost the others their turn
            traceback.print_exc()
            continue
        for c, d in views.items():
            CAMERAS[f"{n}_{c}"] = dict(d, loc=(d["loc"][0] + 6 * i, *d["loc"][1:]), aim=(d["aim"][0] + 6 * i, *d["aim"][1:]), focus=None)
        bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - was:
            if o.parent is None:
                o.location.x += 6 * i
    finish()


def _cam(loc, aim, lens=60, f=8.0):
    return dict(loc=loc, aim=aim, lens=lens, fstop=f)


def _food():
    b = k.empty("b", (0, 0, 0), 20)
    food.sweet_loaf("sweet_loaf", b)
    b = k.empty("b", (0.24, 0.02, 0), 30)
    food.bread_half("bread", b)
    food.orange("orange", (-0.17, -0.02, 0.0355))
    for i in range(3):
        food.segment(f"s{i}", (-0.20 + 0.03 * i, -0.11, 0.012), (math.pi / 2, 0, 0.5 * i))
    food.peel_piece("peel", (-0.27, -0.08, 0.0), (0.2, 0.1, 0.3))
    food.walnuts([(-0.10, -0.12, 0.0165), (-0.06, -0.13, 0.0165)])
    food.half_shell("h", (0.0, -0.13, 0.0148), (math.pi / 2, 0, 1.0), kernel=True)
    food.half_shell("h", (0.05, -0.14, 0.0148), (math.pi / 2, 0, 0.3), seed=2)
    return dict(a=_cam((0.02, -0.72, 0.36), (0.02, -0.01, 0.045), 55), b=_cam((-0.16, -0.42, 0.18), (-0.15, -0.06, 0.025), 70))


def _dish():
    food.dish_of_rolls(0, 0, 0, lambda n, x, y, z_, r, h: ware.bowl(n, x, y, z_, 0.140, 0.072))
    food.polenta_cake(0.28, 0.06, 0.0, gap=(3.6, 4.55))
    ware.bowl("cream_bowl", -0.22, 0.02, 0, 0.054, 0.042, "plain white")
    food.blob("cream", (-0.22, 0.02, 0.0185), 0.041, "cream", 3, 0.16, 0.42)
    food.crumbs([(0, -0.2, 0, 0.05, 60)])
    return dict(a=_cam((0.0, -0.66, 0.42), (0.02, 0.0, 0.04), 55))


def _ware():
    place_setting((0, 0), 0, lambda x, y: 0.0, used=False, seed=5, wine=0.0)
    soft.folded_napkin("her_napkin", (0, 0, 0.0082), 2.0)
    FLAMES["her"] = ware.candle("candle_her", -0.24, 0.10, ware.saucer_stick("stick_her", -0.24, 0.10, 0.0, 200), h=0.098, r=0.0118, seed=13, watts=1.0, size=1.1)
    ware.candle("candle_a", 0.30, 0.16, ware.stick("stick_a", 0.30, 0.16, 0, 0.15), h=0.12, seed=11, watts=1.0)
    ware.bottle("bottle", -0.33, 0.28, 0, 0.5)
    ware.stem_glass("glass", 0.24, 0.02, 0, 0.5)
    ware.tumbler("tumbler", -0.10, 0.24, 0, 0.5)
    return dict(a=_cam((0.05, -0.85, 0.50), (-0.02, 0.06, 0.06), 50), b=_cam((-0.18, -0.30, 0.16), (-0.24, 0.10, 0.10), 85, 5.6))


def _chair():
    soft.cushion(ware.chair("chair", (0, 0), 180))
    return dict(a=_cam((0.9, -1.9, 1.35), (0, 0, 0.55), 50))


def _fir():
    tree.dressed((0, 0, 0.1), 1.16, 20)
    return dict(a=_cam((0.3, -2.6, 0.95), (0, 0, 0.66), 60), b=_cam((0.15, -0.95, 0.62), (0.05, 0, 0.55), 70))


def _sill():
    soft.cactus(0, 0, 0)
    soft.draught_roll(0.12, 0.0, -0.4, 0.4)
    soft.dropped_napkin("napkin_r", (0.26, -0.10, 0), 30, 2)
    return dict(a=_cam((0.05, -0.75, 0.34), (0.05, 0, 0.07), 50))


BENCH = {"ware": _ware, "food": _food, "dish": _dish, "chair": _chair, "fir": _fir, "sill": _sill}
