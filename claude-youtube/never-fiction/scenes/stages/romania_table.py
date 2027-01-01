"""romania_table: a family's front room in a small town in the south of Romania, Christmas. The fir, the stove, a rug on the wall, a low window
on a yard under snow. Nobody is ever seen in this room.

The table stands there in two ways (a camera's `state`):
  family   the last blue of the afternoon. Laid for four, the chairs pushed in, candles lit, the hot dish under a cloth: nobody has come yet.
  two      evening. Laid for two, face to face, and nothing else that speaks of other people.
Later the same night one candle is left (the picture `wide_two_night`: the same render, other gains); its right half is calm, for the end cards.

Everything gold in the film is here. Cameras: window, wide (family); wide_two, place, candle, chair (two). Flames, steam and snow are drawn
into the light afterwards (romania_table_alive.py) and move.
"""
import math
import os
import sys
import traceback

import bpy  # first
import numpy as np

import romania_table_food as food
import romania_table_kit as k
import romania_table_layers as layers
import romania_table_room as room
import romania_table_shape as sh
import romania_table_soft as soft
import romania_table_tree as tree
import romania_table_ware as ware
from romania_table_kit import M, CANDLE, GOLD, SNOW

HER = (-0.10, 0.205)                                               # the middle of her plate
FACING = (-0.165, -0.325)                                          # the other of the two, across the table from hers
BLUE = {"window": (0.30, 0.33, 0.42), "snow": 0.50, "lamp": 1.25, "small": (1.9, 1.7, 1.5)}         # the balance the lead approved on look_wide.png and look_chair.png
EVENING = {"window": (0.25, 0.30, 0.42), "snow": 0.42, "small": (1.6, 1.45, 1.25), "lamp": 0.80, "candle_her": 0.75}
NIGHT = {"window": (0.13, 0.17, 0.27), "snow": 0.22, "steam": 0.0, "candle_a": 0.0, "lamp": 0.0, "stove": 0.25, "small": 0.8, "candle_her": 1.0}
BIG = (1280, 720)                                                  # delivered at 1920x1080 by romania_table_layers
CAMERAS = {
    "window": dict(loc=(0.16, -0.98, 1.06), aim=(-0.62, 1.20, 0.96), lens=42, focus="pane_mark", fstop=4.5, state="family", finals="blue_hour", gains=BLUE, final_res=BIG),
    "wide": dict(loc=(0.62, -1.95, 1.22), aim=(-0.19, 0.42, 0.872), lens=36, focus="her_mark", fstop=4.0, over=1.17, state="family", finals="blue_hour", gains=BLUE, final_res=BIG),      # over: as wide as the clip's way needs it and a little more
    "window_evening": dict(loc=(-0.08, -0.36, 1.14), aim=(-0.665, 1.20, 1.185), lens=42, focus="pane_mark", fstop=4.0, state="two", cam="window", finals="evening", gains=EVENING, final_res=BIG),
    "wide_two": dict(loc=(0.74, -2.78, 1.42), aim=(0.24, 0.35, 0.86), lens=33, focus="her_mark", fstop=4.0, state="two", hide=("wall_near", "cupboard", "lamp"), finals="evening", gains=EVENING, states={"night": NIGHT}, final_res=BIG),
    "place": dict(loc=(0.42, -0.98, 1.10), aim=(-0.215, -0.12, 0.835), lens=40, focus="his_plate", fstop=3.2, state="two", finals="evening", gains=EVENING, final_res=BIG),
    "candle": dict(loc=(-0.235, -0.755, 1.130), aim=(-0.222, 0.35, 0.938), lens=42, focus="candle_a_at", fstop=3.0, state="two", finals="evening", gains=EVENING,
                   shift={"candle_her stick_her": (-0.030, 0.036, 0.0)}, big={"candle_a": 1.52}, final_res=BIG),      # the flame lives: a tenth of the picture's height
    "chair": dict(gone=("loaf_", "sweet_loaf", "slice_"), loc=(0.300, -0.880, 1.100), aim=(-0.085, 0.420, 0.862), lens=45, focus="her_mark", fstop=3.2, over=1.13, state="two held", finals="evening", gains=EVENING, final_res=BIG),
}
# the same pictures in depth, far to near (romania_table_layers.render_planes): each plane by how its things' names begin
_lace, _front = ("lace", "curtain_"), ("front", "fir_ bauble foil_ sweet_thread star spray stool bucket pot cactus")      # the lace breathes; the fir and the cactus stand before it
_out, _room, _hers, _table = ("out", "yard fence tree neighbour chimney sky_back snow"), ("room", ""), ("chair", "chair_her cushion"), ("table", "table_")
THINGS = "her_ his_ p1_ p3_ p4_ sprig stick_ candle_ steam warm_bowl cover loaf_ sweet_loaf slice_ bread orange nut_bowl walnut crumbs"
CAMERAS["wide"].update(planes=(_out, _room, _lace, _front, ("chairs", "chair_her cushion chair_l chair_r"), _table, ("things", THINGS), ("near", "chair_nl")), back="near")
CAMERAS["wide_two"].update(planes=(_out, _room, _lace, _front, _hers, _table, ("candle", "candle_her stick_her"), ("things", THINGS), ("near", "chair_his")), back="near")
for _n in ("window", "window_evening"):
    CAMERAS[_n].update(planes=(_out, _room, _lace, _front, ("chairs", "chair_ cushion"), _table, ("things", THINGS)))
CAMERAS["chair"].update(planes=(_out, _room, _lace, _front, _hers, _table, ("near", "his_glass_held warm_bowl cover steam loaf_ sweet_loaf slice_ nut_bowl walnut"), ("things", THINGS)), back="near")
CAMERAS["place"].update(planes=(_out, _room, _lace, _front, _hers, _table, ("things", THINGS), ("near", "chair_his")), back="near")
CAMERAS["candle"].update(planes=(_out, _room, _lace, _front, _hers, _table, ("things", THINGS.replace("stick_ candle_", "stick_her candle_her").replace("his_ ", "")), ("candle", "candle_a stick_a"), ("near", "his_")), back="candle near")
for _c in CAMERAS.values():                                        # the lamp of the burnt-down candle waits for its shot
    _c["gains"] = dict(_c["gains"], candle_her_3=0.0)
EXPOSURE = 0.0
FLAMES = {}
GROUPS = [("candle_her_light3", "candle_her_3"), ("candle_her_light2", "candle_her_2"), ("candle_a_light2", "candle_a_2"), ("candle_b_light2", "candle_b_2"), ("candle_her", "candle_her"), ("candle_a", "candle_a"), ("candle_b", "candle_b"), ("lamp", "lamp"), ("stove_side", "stove"), ("sky", "window"), ("window", "window"), ("far", "window"), ("neighbour", "window"), ("yard", "window")]


def light():
    """The last blue of the day outside, its shade coming in at the window; candles on the table; one lamp behind us; the fir's small lights."""
    w = room.WIN
    cx = (w["x0"] + w["x1"]) / 2
    k.light("sky", "AREA", (cx - 1.5, 9.0, 7.5), SNOW, 900.0, (cx - 0.5, 4.5, 0.0), shape="RECTANGLE", size=14.0, size_y=9.0)
    k.light("window_shade", "AREA", (cx, room.Y1 + 0.50, 1.42), SNOW, 15.0, (cx + 0.25, 0.0, 0.70), shape="RECTANGLE", size=1.10, size_y=1.15)
    o = k.light("stove_side", "AREA", (0.74, 0.98, 1.34), (1.0, 0.62, 0.30), 2.2, (0.35, -0.10, 0.80), shape="RECTANGLE", size=0.60, size_y=0.60)
    o.visible_glossy = False                                       # warm air and honey tiles: what the stove gives back
    k.empty("pane_mark", (cx, room.Y1 + 0.20, 1.35))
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


def steam(name, x, y, z, seed, high=0.30, wide=0.26, strength=0.020, light="candle_her"):
    """Warm air over a dish, drawn at the desk. Lit by the flame that stands behind it."""
    layers.moving("steam", name, at=(x, y, z), wide=wide, low=0.0, high=high, seed=seed, strength=strength, colour=(1.0, 0.80, 0.56), foot=0.42, light=light)


def place_setting(at, turn, on, hers=False, seed=1, glass=(0.148, 0.150), wine=0.0, name=None):
    """A clean place as somebody sits at it: plate, fork left, knife and spoon right, glass at the knife's tip. `hers`: the good napkin on the
    plate, and everything as straight as a hand can lay it; the others were put down quickly. `turn`: the way the sitter looks (0 = +y)."""
    rng = np.random.default_rng(seed)
    a = math.radians(turn)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    at = np.array(at)
    q = lambda x, y: at + R @ np.array((x, y))
    j = (lambda s: 0.0) if hers else (lambda s: float(rng.normal(0, s)))
    n = name or ("her" if hers else f"p{seed}")
    z = on(*at) + 0.0008
    ware.plate(n + "_plate", *at, z, "plate", turn=turn if hers else rng.uniform(0, 360))
    x, y = q(-0.156 + j(0.004), -0.012 + j(0.006))
    if hers:
        soft.folded_napkin(n + "_napkin", (*at, z + 0.0074), turn + 2.0)
        ware.fork(n + "_fork", x, y, on(x, y) + 0.0008, turn + 0.8)
    else:
        t = turn + 90 + j(4.0)
        soft.folded_napkin(n + "_napkin", (x, y, on(x, y) + 0.0004), t, 0.165, 0.058, m="napkin plain")
        ware.fork(n + "_fork", x, y, on(x, y) + 0.0088, turn + j(5.0))
    x, y = q(0.150 + j(0.004), -0.010 + j(0.006))
    ware.knife(n + "_knife", x, y, on(x, y) + 0.0008, turn - 0.6 + j(3.5))
    x, y = q(0.181 + j(0.004), -0.012 + j(0.006))
    ware.spoon(n + "_spoon", x, y, on(x, y) + 0.0008, turn - 1.0 + j(3.5))
    if glass:
        x, y = q(glass[0] + j(0.006), glass[1] + j(0.006))
        ware.stem_glass(n + "_glass", x, y, on(x, y) + 0.0006, wine)
    return z


def table_things(on, flat):
    """What the family has put on the table: little, and all of it for later."""
    o = lambda x, y, up=0.0006: on(x, y) + up
    place_setting(HER, 180, on, hers=True, seed=5)
    k.empty("her_mark", (HER[0], 0.72, 0.80))

    def others():
        place_setting((-0.285, -0.320), 0, on, seed=1, glass=(0.050, 0.168))
        for i, (x, y, t, L) in enumerate(((0.668, 0.296, -14, 0.175), (0.690, 0.262, -52, 0.120))):      # fir from the tree's foot, laid by the candle
            V, F, tone, wood = tree.twig_geo(61 + i, L, 3)
            for g, q in ((k.mesh("sprig", V, F, M["needle"], False, tone=tone), 0), (k.mesh("sprig_wood", *wood, M["fir wood"]), 0)):
                g.location, g.rotation_euler = (x, y, o(x, y) + 0.0105 + 0.004 * i), (math.radians(4), math.radians(-3), math.radians(t))
        place_setting((-0.585, -0.030), -90, on, seed=3)
        place_setting((0.690, -0.055), 90, on, seed=4, glass=None)
        ware.tumbler("p4_glass", 0.582, -0.238, o(0.582, -0.238))
        z = o(0.590, 0.288)
        ware.candle("candle_b", 0.590, 0.288, ware.stick("stick_b", 0.590, 0.288, z, 0.128), h=0.105, seed=12, watts=3.0, size=0.95, lean=(-0.06, 0.02))
    k.only("family", others)
    k.only("two", lambda: place_setting(FACING, 0, on, hers=True, seed=3, glass=None, name="his"))
    k.only("two -held", lambda: ware.stem_glass("his_glass", FACING[0] + 0.148, FACING[1] + 0.150, o(FACING[0] + 0.148, FACING[1] + 0.150), 0.0))
    k.only("held", lambda: ware.stem_glass("his_glass_held", -0.233, -0.150, o(-0.233, -0.150), 0.0))      # the picture of the other chair looks past it, not through it
    # light
    z = o(-0.400, 0.075)
    FLAMES["a"] = ware.candle("candle_a", -0.400, 0.075, ware.stick("stick_a", -0.400, 0.075, z, 0.150), h=0.165, seed=11, watts=3.2, size=1.0, lean=(0.05, -0.03), run=(-139.0, 0.056))
    k.empty("candle_a_at", FLAMES["a"])
    z = o(0.158, 0.262)
    FLAMES["her"] = ware.candle("candle_her", 0.158, 0.262, ware.saucer_stick("stick_her", 0.158, 0.262, z, 200), h=0.098, r=0.0118, seed=13, watts=3.2, size=1.05, lean=(0.03, -0.05), low=0.045)
    k.empty("her_candle", FLAMES["her"])
    # the hot dish, under its cloth
    x, y = 0.402, 0.118
    z = o(x, y)
    ware.bowl("warm_bowl", x, y, z, 0.122, 0.068)
    soft.covered("cover", x, y, z, r=0.122, h=0.068, heap=0.032, turn=78.0)
    steam("steam", x, y, z + 0.085, 3)
    # the sweet loaf on its board, two slices cut so that the swirl shows
    x, y = 0.385, -0.250
    z = o(x, y)
    a = math.radians(37)                                           # its cut face looks to the candles
    k.block("loaf_board", (0.290, 0.172, 0.017), (x, y, z + 0.0085), M["board"], 0.006, rot=(0, 0, a))
    h = k.empty("loaf_at", (x - 0.028 * math.cos(a), y - 0.028 * math.sin(a), z + 0.0172), -53)
    food.sweet_loaf("sweet_loaf", h, 0.165)
    h = k.empty("loaf_slice_a", (x - 0.118 * math.cos(a) + 0.012, y - 0.118 * math.sin(a) + 0.020, z + 0.0178), 101)
    h.rotation_euler = (math.radians(-79), 0, math.radians(-62))
    food.slice_("slice_a", sh.loaf_outline(140), 0.016, 0.15, 0.14, "sweet cut", "sweet crust", h, seed=3)
    # the end of the house loaf, standing on its cut face to stay fresh
    x, y = -0.610, 0.262
    h = k.empty("bread_at", (x, y, o(x, y)), 62)
    food.bread_half("bread", h)
    # oranges in a country bowl, walnuts in a small one
    z = o(-0.435, 0.245)
    ware.bowl("orange_bowl", -0.435, 0.245, z, 0.120, 0.046, turn=40)
    for i, (x, y, zz, r) in enumerate(((-0.046, -0.022, 0.046, 0.0365), (0.036, -0.036, 0.047, 0.0385), (0.030, 0.044, 0.046, 0.0360), (-0.040, 0.050, 0.046, 0.0375), (-0.003, 0.006, 0.101, 0.0370))):
        food.orange(f"orange_{i}" if i < 4 else "orange_top", (-0.435 + x, 0.245 + y, z + zz), r, tuple(np.random.default_rng(i).uniform(-1.2, 1.2, 3)), seed=i)
    x, y = 0.128, -0.022
    z = o(x, y)
    ware.bowl("nut_bowl", x, y, z, 0.072, 0.040, turn=80)
    food.walnuts([(x + 0.040 * math.cos(a), y + 0.040 * math.sin(a), z + 0.030) for a in np.linspace(0, 5.4, 6)] + [(x, y - 0.001, z + 0.028), (x - 0.015, y + 0.005, z + 0.052), (x + 0.017, y - 0.009, z + 0.053)])
    # two walnuts that rolled away
    k.only("family", lambda: food.walnuts([(0.235, 0.055, o(0.235, 0.055) + 0.0165), (0.168, -0.118, o(0.168, -0.118) + 0.0165)], seed=9))
    k.only("two -held", lambda: food.walnuts([(0.168, -0.118, o(0.168, -0.118) + 0.0165)], seed=10))      # in the soft pictures of the evening one alone by the empty place could be taken for a stain
    food.crumbs([(-0.520, 0.190, o(-0.52, 0.19), 0.05, 30)])
    food.crumbs([(0.318, -0.262, z + 0.0172, 0.042, 60), (0.205, -0.330, o(0.205, -0.33), 0.04, 12)], seed=12)


def chairs():
    """Pushed in and straight: people are expected. Hers has the cushion."""
    soft.cushion(ware.chair("chair_her", (HER[0], 0.640), 180))
    k.only("family", lambda: (ware.chair("chair_l", (-1.090, -0.090), -80), ware.chair("chair_nl", (-0.325, -0.900), 10), ware.chair("chair_r", (1.215, 0.030), 101)))
    k.only("two", lambda: ware.chair("chair_his", (FACING[0], -0.752), 0))


def finish():
    """Render settings that belong to this place: no fireflies from the glass, light through lace, a breath of glow round the flames."""
    sc = bpy.context.scene
    c = sc.cycles
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 4.0, 0.0
    c.transparent_max_bounces, c.max_bounces, c.transmission_bounces = 24, 12, 12
    c.diffuse_bounces, c.glossy_bounces = 4, 4
    k.glow_round_lights()


def no_fire_in_the_yard():
    """The lamp behind us must not be mirrored in the window: there it reads as a fire in the yard."""
    c = bpy.data.collections.new("not mirrored here")
    for o in bpy.data.objects:
        if o.name.startswith("pane_"):
            c.objects.link(o)
    for q in c.collection_objects:
        q.light_linking.link_state = "EXCLUDE"
    for n in ("lamp_light", "lamp_shade", "lamp_bulb"):
        bpy.data.objects[n].light_linking.receiver_collection = c
    if "stove_side" in bpy.data.objects and "stove_towel" in bpy.data.objects:       # so near, it cut the hanging towel with a torn, glaring edge
        c = bpy.data.collections.new("not lit from the side")
        c.objects.link(bpy.data.objects["stove_towel"])
        for q in c.collection_objects:
            q.light_linking.link_state = "EXCLUDE"
        bpy.data.objects["stove_side"].light_linking.receiver_collection = c


def by_lamp():
    """Every lamp a light group: each candle, the lamp behind us, the window; `small` is the fir's bulbs and the stove's embers."""
    layers.group_all(GROUPS, "small")
    layers.install(CAMERAS, None, EXPOSURE)
    k.by_camera(CAMERAS, lambda n, c: None)


def build(cast=True):
    part = os.environ.get("RT_PART", "")
    for q in (ware, room, food, tree, soft):
        q.materials()
    if part:
        return bench(part)
    here = {}

    def cloth_and_things():
        on, flat, _ = ware.table_cloth()
        table_things(on, flat)

    def far_side():
        soft.stool(-1.70, 1.26)
        soft.bucket(-1.70, 1.26, 0.40)
        tree.dressed((-1.70, 1.26, 0.52), 1.16, 20)

    def near_side():
        here["cupboard"] = soft.cupboard()
        o = soft.lamp(-1.52, -2.06, here["cupboard"], 265.0)
        o.data.color = (1.0 * GOLD[0], 0.80 * GOLD[1], 0.62 * GOLD[2])
    for f in (room.shell, room.window, room.curtain, room.yard, dusk, room.stove, room.wall_rug, room.doorway, lambda: soft.draught_roll(room.Y1 + 0.115, room.WIN["z0"] + 0.004), lambda: soft.cactus(-1.08, room.Y1 + 0.060, room.WIN["z0"] + 0.004),
              ware.table, cloth_and_things, chairs, far_side, near_side, light, no_fire_in_the_yard, finish, by_lamp):
        try:
            f()
        except Exception:                                          # a preview with one thing missing says more than none; a final must show no BROKEN line
            print("BROKEN", getattr(f, "__name__", f), flush=True)
            traceback.print_exc(file=sys.stdout)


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
    ware.bowl("warm_bowl", 0, 0, 0, 0.140, 0.072)
    soft.covered("cover", 0, 0, 0)
    place_setting((0.34, -0.10), 0, lambda x, y: 0.0, seed=2, wine=0.3)
    return dict(a=_cam((0.05, -0.80, 0.48), (0.06, 0.0, 0.05), 50))


def _ware():
    place_setting((0, 0), 0, lambda x, y: 0.0, hers=True, seed=5)
    ware.spectacles("reading_glasses", 0.20, -0.16, 0.0006, 24)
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
