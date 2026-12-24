"""Stage: inside the ship of Among Us, for the lines about the game (the author, 22 Dec 2026: "Why are you usin chess instead of among
us!?"). The game's own figures, built as real worn space suits and lit like the rest of the film: one visible light, deep shadow,
air. Hers is the orange one (the film's signal), the other player's the blue-green one, the false one is red. No names, no chat, no
words. The figures and the game belong to Innersloth; the film's description says that the video is not theirs.

Cameras (beat):
  corridor   05.04  "In October 2026, she was online playing Among Us": the orange one alone in a long dark passage, from behind
  meet       05.05a "It's a game where a crew tries to figure out": the crew round the table with the emergency button, over her
             shoulder. State _alarm: the red light behind them is full on
  suspect    05.05b "who's secretly working against them": the red one before a wall, its shadow an ordinary one.
             State _teeth: the shadow is another one, with an open mouth full of teeth
  talk       05.05c "To do that, players can talk to each other": three of them face each other in the dark; states _a, _b, _c: one
             visor after the other answers with a little light of its own
  close      05.05d "even if they've never met": the orange one's glass, and in it the other player
             State _alone (07.02 "How could they tell who was sending them?"): the same glass, and nobody to be seen in it
  two        05.06  "She met another young player in the game": the two face to face before the window
  window     01.03  "a conversation between two kids, in a game": the two from behind before the window and the stars

    python3 tools/room_queue.py add --env LAYERS_DIR=<dir> 1 ship meet out/stages/ship/color.png --res 1600x900 --spp 24 --noise-threshold 0.03 --deliver 1920x1080

Every light has its own light group (light_layers.py), so its colour and strength are set in MIX without another render, and the
states of one camera match to the pixel. Geometry: ship_set.py; surfaces: ship_mats.py.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "noir-kit"))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import setkit as sk  # noqa: E402
import light_layers as ll  # noqa: E402
import ship_mats as mt  # noqa: E402
import ship_set as st  # noqa: E402
import state_pictures as SP  # noqa: E402

EXPOSURE = 0.0
ORANGE, CYAN, RED = (0.62, 0.140, 0.012), (0.026, 0.40, 0.47), (0.47, 0.012, 0.013)
WHITE, BLACK, BROWN = (0.45, 0.46, 0.47), (0.030, 0.032, 0.036), (0.15, 0.070, 0.030)
GREEN, PURPLE, BLUE = (0.020, 0.135, 0.045), (0.120, 0.034, 0.235), (0.020, 0.055, 0.36)

CAMERAS = {
    "corridor": dict(loc=(0.42, -3.35, 0.80), aim=(-0.06, 2.2, 0.86), lens=32, focus="focus", fstop=2.8, beat="05.04"),
    "meet": dict(loc=(0.42, -2.75, 1.36), aim=(0.10, 0.10, 0.66), lens=35, focus="focus", fstop=1.6, beat="05.05a"),
    "suspect": dict(loc=(0.22, -2.85, 0.80), aim=(0.24, 0.0, 0.84), lens=36, focus="focus", fstop=2.8, beat="05.05b"),
    "talk": dict(loc=(-0.10, -2.75, 1.02), aim=(0.16, 0.2, 0.76), lens=40, focus="focus", fstop=1.8, beat="05.05c"),
    "close": dict(loc=(0.50, -1.12, 0.88), aim=(-0.10, 0.0, 0.80), lens=60, focus="focus", fstop=2.8, beat="05.05d"),
    "two": dict(loc=(0.0, -3.05, 0.92), aim=(0.0, 0.0, 0.80), lens=42, focus="focus", fstop=2.8, beat="05.06"),
    "window": dict(loc=(0.0, -4.3, 1.02), aim=(0.0, 0.0, 1.00), lens=36, focus="focus", fstop=4.0, beat="01.03"),
}


def g(rgb, k):
    return tuple(c * k for c in rgb)


ICE, TEAL, DEEP = (0.62, 0.92, 1.0), (0.16, 0.80, 0.92), (0.20, 0.46, 0.95)
ALARM, SIGNAL, STEEL = (1.0, 0.035, 0.020), (1.0, 0.30, 0.03), (0.70, 0.86, 1.0)
# camera -> (gains of its own picture, {state: gains}); a light group that is not named is off
MIX = {
    "corridor": (dict(door=g(TEAL, 1.0), lamp=g(ICE, 1.0), back=g(ICE, 1.0), alarm=g(ALARM, 0.25)), {}),
    "meet": (dict(ring=g(TEAL, 10.0), spill=g(ICE, 0.40), button=g(ALARM, 9.0), wall=g(ALARM, 0.16), edge=g(ICE, 2.6), streak=g(ICE, 1.1)),
             {"alarm": dict(ring=g(TEAL, 5.0), spill=g(ICE, 0.18), button=g(ALARM, 40.0), wall=g(ALARM, 0.60), edge=g(ICE, 1.8), streak=g(ICE, 0.6))}),
    "suspect": (dict(key=g(ICE, 0.20), fill=g(TEAL, 0.6), edge=g(ALARM, 0.25)),
                {"teeth": dict(teeth=g(ICE, 0.20), fill=g(TEAL, 0.4), edge=g(ALARM, 0.6))}),
    "talk": (dict(ring=g(TEAL, 0.55), edge=g(ICE, 0.9), wall=g(ALARM, 0.12)), {}),
    "close": (dict(key=g(ICE, 0.7), other=g(ICE, 2.6), back=g(ICE, 1.6), wall=g(ALARM, 1.3), edge=g(ICE, 1.0)),
              {"alone": dict(key=g(ICE, 0.7), wall=g(ALARM, 0.5), edge=g(ICE, 1.0))}),
    "two": (dict(stars=(24, 27, 30), planet=(1.6, 2.9, 4.2), key=(0.40, 0.70, 1.0), room=g(STEEL, 1.1)), {}),
    "window": (dict(stars=(24, 27, 30), planet=(1.6, 2.9, 4.2), key=(0.40, 0.70, 1.0), room=g(STEEL, 1.1)), {}),
}
for _s in "abc":
    MIX["talk"][1][_s] = dict(MIX["talk"][0], **{f"say_{_s}": g(ICE, 1.0)})
M = {}


def asked():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return (a[1].split(",") if len(a) > 1 else [os.environ.get("SHIP_CAM", "meet")])


def lamp(group, kind, loc, aim, watt, name=None, mirror=False, **kw):
    d = bpy.data.lights.new(name or f"{group}_{kind.lower()}", kind)
    d.energy = watt
    for k, v in kw.items():
        if k in d.bl_rna.properties.keys():
            setattr(d, k, v)
    o = bpy.data.objects.new(d.name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    o.visible_glossy = kind != "AREA" or mirror                                # a helper lamp is never seen in a visor
    ll.group(group, o)
    return o


def shine(group, name, strength, **kw):
    """An emitting surface that already stands in the set."""
    o = bpy.data.objects[name]
    ll.group(group, o)
    return o


def focus(at):
    o = bpy.data.objects.new("focus", None)
    bpy.context.scene.collection.objects.link(o)
    o.location = at


def materials():
    M.update(visor=mt.visor(), rubber=mt.rubber(), dark=mt.rubber("dark well", (0.006, 0.006, 0.007)),
             table=mt.metal("table steel", (0.110, 0.125, 0.135), 3.0, wear=0.5, gloss=0.34), steel=mt.metal("bolts", (0.14, 0.145, 0.15), 8.0, gloss=0.36),
             wall=mt.metal("wall", (0.060, 0.074, 0.084), 5.0, wear=0.6, gloss=0.46), wall2=mt.metal("plates", (0.082, 0.098, 0.108), 6.0, wear=0.6, gloss=0.42),
             rib=mt.metal("ribs", (0.040, 0.046, 0.052), 7.0, wear=0.8, gloss=0.40), pipe=mt.metal("pipes", (0.055, 0.060, 0.066), 9.0, wear=0.6, gloss=0.36),
             floor=mt.metal("floor", (0.052, 0.058, 0.064), 4.0, wear=0.7, tile=0.62, gloss=0.30, grid=(0.31, 0.11)),
             hazard=mt.hazard(), button=mt.button(), cover=mt.cover(), ring=mt.glow("ring light", 1.0, 0.45, mirrored=0.02), bglow=mt.glow("button light", 1.0, 0.3))


def haze(density, box, at):
    o = sk.box("air", box, at, mt.air("air", density))
    o.display_type = "WIRE"
    return o


def crew(name, rgb, a, r, seed, look=(0.0, 0.0), **kw):
    t = math.radians(a)
    return st.crewmate(name, rgb, (r * math.cos(t), r * math.sin(t)), look, seed, mats=M, **kw)


def set_meet():
    st.floor(M)
    st.round_wall(M, 4.6, -15, 195, 12)
    st.table(M)
    r = 1.34
    crew("orange", ORANGE, -106, 1.36, 1, look=(0.15, 0.2), lean=2)
    crew("white", WHITE, 158, r, 2, look=(0.1, -0.1), lean=1)
    crew("cyan", CYAN, 118, r + 0.04, 3, look=(0, -0.3), lean=3)
    crew("red", RED, 80, r, 4, look=(0.0, -0.4), lean=2)
    crew("green", GREEN, 42, r + 0.03, 5, look=(-0.1, -0.2), lean=1)
    crew("black", BLACK, 4, r + 0.02, 6, look=(0, 0.1), lean=2)
    crew("purple", PURPLE, 196, r + 0.02, 7, look=(0.2, 0), lean=1)
    crew("brown", BROWN, -30, r + 0.10, 8, look=(-0.1, 0.1), lean=1)
    shine("ring", "ring_light", 1)
    shine("button", "button_glow", 1)
    for k in range(3):                                                     # what the ring throws up at the crew, from the table's hollow
        a = math.radians(60 + 120 * k)
        lamp("spill", "AREA", (0.30 * math.cos(a), 0.30 * math.sin(a), 0.66), (1.9 * math.cos(a), 1.9 * math.sin(a), 1.0), 9.0, shape="DISK", size=0.30, spread=math.radians(150))
    for a in (45, 90, 135):
        m = math.radians(a)
        lamp("wall", "AREA", (2.6 * math.cos(m), 2.6 * math.sin(m), 0.10), (4.6 * math.cos(m), 4.6 * math.sin(m), 1.3), 90.0, shape="RECTANGLE", size=1.4, size_y=0.12)
    lamp("edge", "AREA", (-1.9, -1.9, 2.5), (-0.4, -1.3, 0.8), 34.0, shape="RECTANGLE", size=1.2, size_y=0.2)
    lamp("streak", "AREA", (-1.7, -2.4, 2.75), (0, 1.0, 0.8), 14.0, mirror=True, shape="RECTANGLE", size=1.7, size_y=0.5)
    focus((-0.35, 1.18, 0.85))
    haze(0.016, (9.2, 9.2, 3.2), (0, 0, 1.55))


def set_corridor():
    st.corridor(M, y0=-4.35)
    st.crewmate("orange", ORANGE, (-0.10, 0.0), (0.05, 5.0), 1, mats=M, lean=1.5)
    sk.box("door_light", (1.25, 0.02, 1.62), (0, 11.6, 0.83), mt.glow("door light", 1.0, 0.25))
    ll.group("door", bpy.data.objects["door_light"])
    lamp("door", "AREA", (0, 11.4, 0.9), (0, 0, 0.7), 260.0, shape="RECTANGLE", size=1.2, size_y=1.5)
    for y in (4.5, 8.2):
        lamp("lamp", "AREA", (0.0, y, 2.05), (0, y, 0), 14.0, shape="RECTANGLE", size=0.7, size_y=0.12)
    lamp("back", "AREA", (0.0, -0.9, 2.08), (-0.08, 0.05, 0.5), 14.0, shape="RECTANGLE", size=0.8, size_y=0.14)
    lamp("alarm", "POINT", (1.0, 3.2, 1.75), None, 10.0, shadow_soft_size=0.04)
    focus((-0.10, -0.2, 0.75))
    haze(0.040, (2.6, 17.5, 2.3), (0, 4.4, 1.14))


def set_suspect():
    st.floor(M)
    w = 1.35
    for k in range(-4, 5):
        x = k * 0.95
        sk.box(f"sp{k}", (0.95, 0.06, 3.2), (x, w + 0.06, 1.6), M["wall"])
        sk.box(f"spl{k}", (0.90, 0.05, 2.5), (x, w + 0.03, 1.45), M["wall2"], bevel=0.014)
    sk.box("srail", (9, 0.10, 0.14), (0, w - 0.02, 0.07), M["rib"], bevel=0.015)
    c = st.crewmate("red", RED, (-0.56, 0.12), (-0.10, -2.6), 4, mats=M)
    src = Vector((-1.72, -1.05, 0.34))
    key = lamp("key", "SPOT", src, (0.45, 1.3, 1.05), 900.0, spot_size=math.radians(104), spot_blend=0.6, shadow_soft_size=0.030)
    bad = lamp("teeth", "SPOT", src, (0.45, 1.3, 1.05), 900.0, name="teeth_spot", spot_size=math.radians(104), spot_blend=0.6, shadow_soft_size=0.020)
    card = st.monster(s=1.08)
    d = Vector((c["root"].location.x, c["root"].location.y, 0)) - Vector((src.x, src.y, 0))
    card.location = (c["root"].location.x, c["root"].location.y, 0.0)
    card.rotation_euler = (math.pi / 2, 0, math.atan2(d.y, d.x) - math.pi / 2)
    card.visible_camera = card.visible_glossy = card.visible_diffuse = False
    good, evil = bpy.data.collections.new("its own shadow"), bpy.data.collections.new("the other shadow")
    for o in c["all"]:
        good.objects.link(o)
    evil.objects.link(card)
    key.light_linking.blocker_collection, bad.light_linking.blocker_collection = good, evil
    lamp("fill", "AREA", (2.4, -1.6, 1.9), (-0.2, 0, 0.6), 9.0, shape="DISK", size=0.8)
    lamp("edge", "AREA", (-1.9, 1.0, 1.7), (-0.6, 0.1, 0.8), 30.0, shape="RECTANGLE", size=0.3, size_y=1.4)
    focus((-0.52, -0.15, 0.80))
    haze(0.008, (9, 5.4, 3.2), (0, -1.35, 1.55))


def set_talk():
    st.floor(M)
    st.round_wall(M, 3.6, 0, 180)
    r = 1.02
    a = crew("cyan", CYAN, 112, r, 3, look=(-0.35, -1.1), lean=2)
    b = crew("white", WHITE, 62, r + 0.05, 2, look=(-0.45, -1.1), lean=1)
    c = crew("green", GREEN, 14, r + 0.06, 5, look=(-0.7, -0.75), lean=2)
    crew("orange", ORANGE, -128, r + 0.10, 1, look=(0.5, 0.8), lean=1.5)
    ob = st.ring("floor_ring", 0.42, 0.50, 0.004, M["ring"])
    ll.group("ring", ob)
    lamp("ring", "AREA", (0, 0, 0.03), (0, 0, 2), 26.0, shape="DISK", size=0.9)
    for n, w in zip("abc", (a, b, c)):
        root = w["root"]
        f = Vector((math.sin(root.rotation_euler.z), -math.cos(root.rotation_euler.z), 0))
        p = root.location + f * 0.62 + Vector((0, 0, st.EYE + 0.05))
        lamp(f"say_{n}", "AREA", p, root.location + Vector((0, 0, st.EYE)), 3.2, shape="RECTANGLE", size=0.26, size_y=0.10)
    lamp("edge", "AREA", (-2.0, 0.3, 2.5), (-0.2, -0.6, 0.8), 34.0, shape="RECTANGLE", size=0.8, size_y=0.2)
    for q in (55, 100, 145):
        m = math.radians(q)
        lamp("wall", "AREA", (2.3 * math.cos(m), 2.3 * math.sin(m), 0.10), (3.6 * math.cos(m), 3.6 * math.sin(m), 1.4), 50.0, shape="RECTANGLE", size=1.3, size_y=0.12)
    focus((0.10, 0.62, 0.82))
    haze(0.012, (9, 9, 3.2), (0, 0, 1.55))


def set_close():
    st.floor(M)
    st.round_wall(M, 3.6, 0, 360)
    st.crewmate("orange", ORANGE, (0.0, 0.30), (0.30, -2.2), 1, mats=M, voxel=0.007)
    st.crewmate("cyan", CYAN, (-0.47, -0.98), (0.0, 0.3), 3, mats=M)
    lamp("other", "AREA", (0.42, -0.20, 1.55), (-0.47, -0.98, 0.70), 9.0, shape="DISK", size=0.25)
    lamp("back", "AREA", (-1.6, -1.9, 1.9), (-0.47, -0.98, 0.8), 14.0, shape="DISK", size=0.3)
    for q in (225, 265, 305):                                              # the red wall behind the camera, for the glass to mirror
        m = math.radians(q)
        lamp("wall", "AREA", (2.3 * math.cos(m), 2.3 * math.sin(m), 0.10), (3.6 * math.cos(m), 3.6 * math.sin(m), 1.4), 60.0, shape="RECTANGLE", size=1.3, size_y=0.12)
    lamp("key", "AREA", (1.35, -0.70, 1.75), (0.0, 0.2, 0.75), 12.0, shape="RECTANGLE", size=0.5, size_y=0.12)
    lamp("edge", "AREA", (0.9, 1.35, 1.5), (0.1, 0.3, 0.9), 26.0, shape="RECTANGLE", size=0.2, size_y=1.0)
    focus((0.03, 0.0, 0.80))
    haze(0.006, (7, 7, 3.2), (0, 0, 1.55))


def sky(top=0.10, z=0.92):
    """The stars, and the edge of a world with its sun just behind it: `top` = the slope at which its limb stands over the eye."""
    s = sk.box("sky", (680, 0.1, 400), (0, 240, 20), mt.stars())
    ll.group("stars", s)
    r, d = 60.0, 110.0
    p = sk.sphere("planet", r, (4.0, d, z + top * d - r), mt.planet(sun=(0.16, 0.90, 0.42)), segs=256)
    p.data.shade_smooth()
    ll.group("planet", p)


def set_window(face=False):
    st.window_wall(M, y=0.95)
    st.floor(M)
    sky(0.10 if face else 0.085, 0.92 if face else 1.02)
    if face:
        st.crewmate("orange", ORANGE, (-0.53, 0.0), (0.6, -0.10), 1, mats=M, lean=1.5)
        st.crewmate("cyan", CYAN, (0.55, 0.02), (-0.6, -0.12), 3, mats=M, lean=1.5)
        lamp("room", "AREA", (-1.9, -2.9, 2.3), (0, 0, 0.6), 22.0, shape="DISK", size=0.8)
    else:
        st.crewmate("orange", ORANGE, (-0.44, 0.0), (-0.25, 6.0), 1, mats=M, lean=1)
        st.crewmate("cyan", CYAN, (0.42, 0.06), (0.10, 6.0), 3, mats=M, lean=1)
        lamp("room", "AREA", (1.6, -3.0, 2.6), (0, 0, 0.6), 16.0, shape="DISK", size=1.0)
    lamp("key", "AREA", (0.4, 5.6, 2.0), (0, 0, 0.8), 620.0, shape="RECTANGLE", size=3.2, size_y=0.5)
    focus((0.0, 0.0 if not face else -0.15, 0.80))
    haze(0.006, (11, 6.5, 3.0), (0, -2.35, 1.5))


SETS = {"meet": set_meet, "corridor": set_corridor, "suspect": set_suspect, "talk": set_talk, "close": set_close,
        "two": lambda: set_window(True), "window": set_window}


def world(w):
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (0, 0, 0, 1), 0.0


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    n = bpy.context.scene.camera["stage_camera"]
    main, states = MIX[n]
    clip = (0.05, 300.0)
    SP.shoot(out, int(samples * 4), res, exposure, world, states, main, keep=f"ship_{n}_{res[0]}", clip=clip, cold_bloom=((6, 0.06), (30, 0.06), (120, 0.05)))


def build(cast=True):
    names = asked()
    if len(names) > 1:
        raise ValueError("ship: one camera at a time (each has a set of its own)")
    materials()
    SETS[names[0]]()
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
