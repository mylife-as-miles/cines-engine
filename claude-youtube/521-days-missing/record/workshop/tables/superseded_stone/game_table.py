"""Stage: the game table (v2-05-08 ... v2-05-12). Ten heavy figures of old carved stone round a dark slab; a cold light stands in
the gap between the round stone in its middle and the ring of blocks. A black room, haze.

A picture of "a game where a crew tries to figure out who is secretly working against them", copied from no real game: the
plainest pawn there is, but as heavy as a statue: hewn, chipped, cracked, rubbed by fingers. No people, no words, no marks.
The look follows the table scenes of the film the author named as the model (statues at a table that glows from below, hard red
light from behind, haze, black): two strong colours to a picture, teal and one red, or teal and her one orange.

    slot 4   the false one: porphyry, the only red stone; the red lamp stands behind it and nobody else
    slot 6   hers: brown-grey, one rusty seam runs through it, a trace of the signal's orange
    slot 7   the other player's: cold blue-grey slate
    the rest: seven other stones, each with a dull colour of its own

Cameras (the beat)                                                          pictures from the one render
    round        05-08 the ring at the eye height of the figures             color_round.png (all lit), _s0 only the table's light,
                                                                             _s1 left, _s2 left and middle, _s3 all (= the plain one)
    shadow       05-09 the false one, the red lamp behind it, its shadow     color_shadow.png, _off (the red lamp out)
                 across the stone: not a pawn's
    top          05-10 the ring from above, in haze
    pair         05-11 hers near, the other player's far on the other side, dark between them
    two          05-12 the two side by side                                  color_two.png, _thread (the same as the camera two_thread)
    two_thread   the same picture with her thread lying between them, and its light

One render, several pictures that match to the pixel: every lamp and every glow is white and in a light group of its own
(light_layers.py); LOOKS gives each group its colour and strength for each picture. LAYERS_DIR=<dir> keeps the groups for a new
mix without a render; ONLY=main,s0 writes only those pictures.

    <bpy python> -I scenes/shoot.py -- game_table round,shadow,top,pair,two out/stages/game_table/color.png --res 1600x900 --spp 24 --deliver 1920x1080

Shapes: game_table_set.py; surfaces: game_table_mats.py. `cast` is ignored: nobody is here.
"""
import math
import os

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

import setkit as sk
import light_layers as LL
import state_pictures as SP
import game_table_mats as mt
import game_table_set as st

polar, H, RING_R = st.polar, st.H, st.RING_R
FALSE, HERS, FRIEND = 4, 6, 7

# the stones by slot: dark tone, light tone, thin veins, extra
STONES = {
    0: ((0.060, 0.068, 0.058), (0.150, 0.168, 0.142), (0.36, 0.38, 0.33), {}),                             # grey-green
    1: ((0.066, 0.060, 0.074), (0.160, 0.146, 0.176), (0.38, 0.36, 0.42), {}),                             # dull violet
    2: ((0.105, 0.102, 0.095), (0.255, 0.246, 0.228), (0.46, 0.45, 0.42), {}),                             # pale limestone
    3: ((0.058, 0.064, 0.046), (0.146, 0.158, 0.112), (0.36, 0.37, 0.29), {}),                             # olive
    4: ((0.085, 0.012, 0.012), (0.215, 0.030, 0.028), (0.42, 0.22, 0.20), dict(spots=0.75, spot=(0.40, 0.24, 0.22))),   # porphyry
    5: ((0.046, 0.062, 0.064), (0.112, 0.150, 0.154), (0.32, 0.38, 0.38), {}),                             # sea-grey
    6: ((0.070, 0.061, 0.053), (0.178, 0.155, 0.135), (0.42, 0.35, 0.28), dict(seam=((0.62, 0.20, 0.035), 0.85))),      # hers
    7: ((0.052, 0.068, 0.096), (0.126, 0.158, 0.212), (0.36, 0.41, 0.48), {}),                             # the other player's
    8: ((0.078, 0.060, 0.058), (0.188, 0.148, 0.142), (0.42, 0.36, 0.35), {}),                             # dull rose
    9: ((0.090, 0.083, 0.068), (0.218, 0.202, 0.164), (0.44, 0.42, 0.35), {}),                             # bone
}
TEAL, RED, KEY = (0.075, 0.66, 0.86), (1.0, 0.016, 0.030), (0.90, 0.96, 1.0)
S = {}


def rgb(c, k):
    return tuple(k * v for v in c)


# ---------------------------------------------------------------- places

def look(r, az, z, yaw, pitch, lens, **kw):
    """A camera at a place round the table; yaw: degrees to the left of the line to the table's middle."""
    p, a, b = polar(r, az, z), math.radians(az + 180.0 + yaw), math.radians(pitch)
    return dict(loc=p, aim=(p[0] + math.cos(a) * math.cos(b), p[1] + math.sin(a) * math.cos(b), p[2] - math.sin(b)), lens=lens, **kw)


def slot(i):
    return polar(RING_R, 36.0 * i)


def between(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


MID = between(slot(HERS), slot(FRIEND), 0.5)
_two = dict(loc=(MID[0] + polar(1.24, 247)[0], MID[1] + polar(1.24, 247)[1], 0.170), aim=(MID[0], MID[1], 0.178), lens=43, fstop=5.6)
CAMERAS = {
    "round": look(0.735, 306.0, 0.315, 31.0, 6.0, 23, fstop=4.0),
    "shadow": look(0.34, 296.0, 0.215, 18.0, 4.0, 30, fstop=5.6),
    "top": dict(loc=polar(0.80, 300.0, 2.25), aim=(0.0, 0.0, 0.0), lens=30, fstop=8.0),
    "pair": dict(loc=polar(1.36, 201.0, 0.235), aim=polar(0.25, 60.0, 0.17), lens=34, fstop=4.0),
    "two": dict(_two),
    "two_thread": dict(_two),
}
FOCUS = {"round": (*slot(5)[:2], 0.24), "shadow": (*slot(FALSE)[:2], 0.22), "top": (0, 0, 0.15), "pair": (*slot(HERS)[:2], 0.24),
         "two": (*MID[:2], 0.2), "two_thread": (*MID[:2], 0.2)}
for _n, _c in CAMERAS.items():
    _c.update(focus=f"focus_{_n}", exposure=0.0, clip_end=40.0)


# ---------------------------------------------------------------- lamps

def link_set(name, entries):
    c = bpy.data.collections.new(name)
    for ob, state in entries:
        c.objects.link(ob)
        c.collection_objects[len(c.collection_objects) - 1].light_linking.link_state = state
    return c


def lamp(name, group, cams, kind, loc, watts, aim=None, size=0.03, angle=40.0, soft=0.6, on="surfaces"):
    """A white lamp that belongs to one light group and to some cameras. on: 'surfaces', 'air' or 'both'."""
    li = bpy.data.lights.new(name, kind)
    li.energy = watts
    if kind == "SPOT":
        li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(angle), soft, size
    elif kind == "POINT":
        li.shadow_soft_size = size
    else:
        li.shape, li.size = "DISK", size
        li.spread = math.radians(angle)
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    if on == "surfaces":
        ob.visible_volume_scatter = False
    elif on == "air":
        ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = False
    ob["for"] = list(cams)
    ob.lightgroup = group
    ob["group"] = group
    S["lamps"].append(ob)
    return ob


def table_light():
    """The cold light out of the gap. What it does to stone comes from a ring of soft lamps just over it, the glow in the air from
    one wide disc; what the camera sees of it are the gap itself, thin shells over it and the light in the middle stone."""
    every = tuple(CAMERAS)
    n = 14
    for k in range(n):
        lamp(f"gap_{k}", "table", every, "POINT", polar(0.478, 360.0 * k / n + 5.0, 0.050), 1.0, size=0.035)
    lamp("gap_air", "haze", every, "AREA", (0, 0, 0.02), 10.0, aim=(0, 0, 1), size=0.92, angle=180.0, on="air")
    seen = [st.ring_strip("gap_line", st.R_DISC - 0.004, st.R_IN + 0.004, -0.020, mt.light_line("gap light", 2.2))]
    for k, (r, h, s) in enumerate(((0.481, 0.62, 0.30), (0.430, 0.50, 0.075), (0.360, 0.42, 0.045))):
        seen.append(st.curtain(f"curtain_{k}", r, h, mt.curtain(f"standing light {k}", s, 3.0 + 7.0 * k)))
    for ob in seen:
        ob.visible_shadow = False
        ob.lightgroup = "glow"
    S["seen"] = seen


def key(cam, group, i, at, watts, angle, size=0.035, height=0.20):
    """One figure's own lamp: `at` = azimuth, distance and height from the figure."""
    p = slot(i) if not isinstance(i, tuple) else i
    q = polar(at[1], at[0])
    lamp(f"{cam}_{group}_{i if not isinstance(i, tuple) else 'x'}_{len(S['lamps'])}", group, (cam,) if isinstance(cam, str) else cam, "SPOT",
         (p[0] + q[0], p[1] + q[1], at[2]), watts, aim=(p[0], p[1], height), size=size, angle=angle, soft=0.85)


def false_shadow(light, foot, kind):
    """A card at the false one's place that only its red lamp sees, so the shadow on the stone is not a pawn's."""
    d = Vector((foot[0] - light[0], foot[1] - light[1], 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    body = [(0.0, z, r) for r, z in st.OUTLINE[1:]]
    strips = [body]
    if kind == "point":
        strips.append([(0.0, 0.655, 0.150), (0.0, 0.72, 0.120), (0.004, 0.86, 0.098), (0.012, 1.10, 0.076), (0.026, 1.36, 0.046), (0.046, 1.62, 0.004)])
    elif kind == "horns":
        strips.append([(0.0, 0.66 + 0.02 * k, math.sqrt(max(0.178 ** 2 - (0.66 + 0.02 * k - 0.822) ** 2, 1e-5))) for k in range(18)])
        for sg in (-1, 1):
            strips.append([(sg * (0.10 + 0.21 * math.sin(1.9 * t)), 0.90 + 0.62 * t ** 1.15, 0.066 * (1 - t) ** 0.8 + 0.002) for t in np.linspace(0, 1, 16)])
    elif kind == "hand":
        strips.append([(0.0, 0.62, 0.13), (0.0, 0.74, 0.10), (0.0, 0.86, 0.15), (0.0, 0.98, 0.17)])
        for a, ln, w, x in ((-0.62, 0.50, 0.040, -0.13), (-0.24, 0.72, 0.043, -0.065), (0.04, 0.78, 0.043, 0.02), (0.33, 0.66, 0.040, 0.10), (0.95, 0.42, 0.042, 0.13)):
            strips.append([(x + ln * t * math.sin(a * (0.55 + 0.45 * t)), 0.93 + ln * t * math.cos(a * (0.55 + 0.45 * t)), w * (1 - 0.92 * t ** 1.6)) for t in np.linspace(0, 1, 14)])
    co, quads = [], []
    for s in strips:
        first = len(co)
        for c, z, w in s:
            for sg in (-1, 1):
                v = side * ((c + sg * w) * H)
                co.append((foot[0] + v.x, foot[1] + v.y, z * H))
        quads += [(first + 2 * k, first + 2 * k + 1, first + 2 * k + 3, first + 2 * k + 2) for k in range(len(s) - 1)]
    ob = st._mesh("false_shadow", co, quads, np.zeros((0, 3)), mt.nothing(), {})
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = ob.visible_volume_scatter = False
    return ob


def lamps():
    S["lamps"] = []
    table_light()
    # round: three groups, from the near left to the far right; each figure has its own lamp, high on the camera's right
    for g, who in (("left", (8, 7)), ("middle", (6, 5)), ("right", (4, 3, 2))):
        for i in who:
            key("round", g, i, (36.0, 1.05, 1.45), 26.0, 21.0)
    at = polar(2.35, 151.0, 0.62)
    lamp("round_red", "red", ("round",), "SPOT", at, 120.0, aim=(0, 0, 0.25), size=0.05, angle=52.0, soft=0.7)
    lamp("round_red_air", "redair", ("round",), "SPOT", at, 120.0, aim=(0, 0, 0.25), size=0.05, angle=52.0, soft=0.7, on="air")
    # shadow: the red lamp behind the false one, high enough for a shadow a metre long
    p = slot(FALSE)
    q = polar(2.05, 154.0)
    at = (p[0] + q[0], p[1] + q[1], 1.16)
    S["card"] = false_shadow(at, p, os.environ.get("GT_SHADOW", "point"))
    f = S["figures"][FALSE]
    a = lamp("shadow_red", "red", ("shadow",), "SPOT", at, 150.0, aim=(0.1, -0.05, 0.0), size=0.022, angle=58.0, soft=0.5)
    a.light_linking.receiver_collection = link_set("all but the false one", [(f, "EXCLUDE")])
    a.light_linking.blocker_collection = link_set("the card, not the false one", [(f, "EXCLUDE")])
    b = lamp("shadow_red_on", "red", ("shadow",), "SPOT", at, 150.0, aim=(p[0], p[1], 0.2), size=0.022, angle=30.0, soft=0.5)
    b.light_linking.receiver_collection = link_set("the false one", [(f, "INCLUDE")])
    b.light_linking.blocker_collection = link_set("not the card", [(S["card"], "EXCLUDE")])
    c = lamp("shadow_red_air", "redair", ("shadow",), "SPOT", at, 150.0, aim=(p[0], p[1], 0.3), size=0.03, angle=58.0, soft=0.6, on="air")
    c.light_linking.blocker_collection = b.light_linking.blocker_collection
    key("shadow", "fill", FALSE, (330.0, 1.2, 0.95), 12.0, 40.0, size=0.12)
    # two / two_thread: each lit from the other's side
    two = ("two", "two_thread")
    key(two, "key", HERS, (296.0, 1.00, 1.10), 24.0, 24.0)
    key(two, "key", FRIEND, (186.0, 1.00, 1.10), 24.0, 24.0)
    # pair: one lamp each, nothing between
    key("pair", "key", HERS, (120.0, 0.95, 1.25), 26.0, 20.0)
    key("pair", "key", FAR, (150.0, 0.95, 1.25), 30.0, 20.0)
    # top: a weak lamp from one side, so that the figures stand up from the slab
    lamp("top_key", "key", ("top",), "SPOT", polar(2.3, 80.0, 1.9), 160.0, aim=(0, 0, 0), size=0.10, angle=62.0, soft=0.8)
    lamp("top_red", "red", ("top",), "SPOT", polar(2.2, 146.0, 0.75), 60.0, aim=(*slot(FALSE)[:2], 0.15), size=0.03, angle=17.0, soft=0.8)
    lamp("top_red_air", "redair", ("top",), "SPOT", polar(2.2, 146.0, 0.75), 60.0, aim=(*slot(FALSE)[:2], 0.15), size=0.03, angle=17.0, soft=0.8, on="air")


FAR = polar(RING_R, 24.0)                                    # pair: where the other player's stands then


def thread_path(n=120):
    """From foot to foot over the stone, in one slack bow towards the camera."""
    a, b = Vector(slot(HERS)), Vector(slot(FRIEND))
    t = (b - a).normalized()
    out = Vector((MID[0], MID[1], 0)).normalized()
    r = 0.246 * H
    p, q = a + (t * 0.86 + out * 0.51) * r, b + (-t * 0.90 + out * 0.44) * r
    pts = []
    for k in range(n):
        s = k / (n - 1)
        bow = 0.070 * math.sin(math.pi * s) ** 1.2 + 0.014 * math.sin(2 * math.pi * s + 0.6)
        v = p.lerp(q, s) + out * bow
        pts.append((v.x, v.y, 0.0032 + 0.0012 * math.sin(9.0 * s)))
    return pts


def thread():
    path = thread_path()
    ob = st.tube("thread", path, 0.0021, mt.filament("her thread", 6.0, 1.2))
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = ob.visible_volume_scatter = False
    ob.lightgroup = "thread"
    S["thread"] = ob
    for k in range(4, len(path), 9):
        x, y, z = path[k]
        lamp(f"thread_{k}", "thread", ("two", "two_thread"), "POINT", (x, y, z + 0.011), 0.055, size=0.004)


# ---------------------------------------------------------------- what each picture is mixed from

def looks():
    glow = dict(table=rgb(TEAL, 1.0), haze=rgb(TEAL, 1.0), glow=rgb(TEAL, 1.0))
    red = dict(red=rgb(RED, 1.0), redair=rgb(RED, 1.0))
    k = rgb(KEY, 1.0)
    return {
        "round": dict(main={**glow, "left": k, "middle": k, "right": k, **red},
                      states={"s0": glow, "s1": {**glow, "left": k}, "s2": {**glow, "left": k, "middle": k},
                              "s3": {**glow, "left": k, "middle": k, "right": k, **red}}),
        "shadow": dict(main={**glow, "fill": k, **red}, states={"off": {**glow, "fill": k}}),
        "top": dict(main={**glow, "key": k, **red}, states={}),
        "pair": dict(main={**glow, "key": k}, states={}),
        "two": dict(main={**glow, "key": k}, states={"thread": {**glow, "key": k, "signal": 1.0}}),
        "two_thread": dict(main={**glow, "key": k, "signal": 1.0}, states={}),
    }


HIDE = {"pair": tuple(i for i in range(10) if i not in (HERS, FRIEND))}
BLOOM = ((9, 0.05), (38, 0.05), (130, 0.05))


def arrange(cam):
    """The set as this camera needs it: who stands where, which lamps are there."""
    for i, ob in S["figures"].items():
        ob.hide_render = i in HIDE.get(cam, ())
        ob.location[:2] = (FAR if cam == "pair" and i == FRIEND else slot(i))[:2]
    used = {"glow"}
    for ob in S["lamps"]:
        ob.hide_render = cam not in ob["for"]
        if not ob.hide_render:
            used.add(ob["group"])
    S["thread"].hide_render = not cam.startswith("two")
    S["card"].hide_render = cam != "shadow"
    vl = bpy.context.view_layer
    for g in [g.name for g in vl.lightgroups]:
        vl.lightgroups.remove(vl.lightgroups[g])
    for g in sorted(used):
        vl.lightgroups.add(name=g)


def mix(out, layers, cam, exposure, finish=True):
    look_ = looks()[cam]
    only = [s for s in os.environ.get("ONLY", "").split(",") if s]
    for suffix, gains in (("main", look_["main"]), *look_["states"].items()):
        if only and suffix not in only:
            continue
        path = out if suffix == "main" else out.replace(".png", f"_{suffix}.png")
        g = dict(gains)
        sig = g.pop("signal", None)
        LL.develop(layers, g, exposure, path, signal={"thread": sig} if sig else None, cold_bloom=BLOOM)
        if finish and suffix != "main":
            SP.finish(path)


def render(out, samples=24, res=(1600, 900), exposure=0.0, world=0.0, noise_threshold=0.03, **_):
    sc = bpy.context.scene
    cam = sc.camera["stage_camera"]
    arrange(cam)
    w = bpy.data.worlds.new("black room")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    sc.world = w
    sc.camera.data.clip_start = 0.01

    def once(path):
        SP.cycles(sc, int(samples * float(os.environ.get("GT_SPP", 2.5))), res)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    mix(out, LL.render_layers(once, keep=cam), cam, exposure)


def build(cast=True):
    S.clear()
    S["figures"] = {i: st.figure(f"figure_{i}", slot(i), 31 * i + 5, mt.stone(f"stone {i}", d, l, v, 1.0 + i, **kw), turn=47.0 * i)
                    for i, (d, l, v, kw) in STONES.items()}
    stone = mt.slab()
    S["blocks"] = [st.block(i, stone) for i in range(10)]
    S["disc"] = st.disc(mt.slab("middle stone", (0.026, 0.030, 0.033), (0.070, 0.077, 0.082), 11.0, glow=(0.55, 0.10, 0.12, 0.47)))
    S["disc"].lightgroup = "glow"
    S["air"] = st.box("air", (-3.6, -3.6, -0.6), (3.6, 3.6, 3.2), mt.air("haze", 0.16))
    lamps()
    thread()
    for n, p in FOCUS.items():
        o = bpy.data.objects.new(f"focus_{n}", None)
        bpy.context.scene.collection.objects.link(o)
        o.location = p
    sk.render = render


def frame_metadata(cam, scene, res):
    """Where things stand in the frame (pixels of the delivered picture, from the top left)."""
    bpy.context.view_layer.update()
    w, h = res

    def px(p):
        v = world_to_camera_view(scene, scene.camera, Vector(p))
        return [round(v.x * w, 1), round((1 - v.y) * h, 1)]
    out = {"camera": cam, "resolution": list(res), "origin": "top-left pixel edge", "figures": {}}
    for i, ob in S["figures"].items():
        if not ob.hide_render:
            x, y = ob.location[:2]
            out["figures"][str(i)] = {"foot": px((x, y, 0.0)), "head": px((x, y, st.HEAD_C * H))}
    if cam.startswith("two"):
        out["thread_px"] = [px(p) for p in thread_path(41)]
    return out
