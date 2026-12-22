"""Stage: the film's own invented game world, for the lines that tell what kind of game the two of them met in. A night freighter
between the stars, and its crew: people in heavy work suits with a caged ship's lamp where the head would be. A lamp is a voice: it
burns up when its bearer speaks, and one that works against the others goes dark. Design, ship and crew are the film's own; nothing
here shows a figure, a place or a thing out of a real game. All lamps burn pale gold, except hers (the film's signal orange) and the
other player's (ice blue).

Cameras (beat):
  corridor   05.04  "she was online": the orange lamp from behind, walking down a long dark passage
  meet       05.05a "a crew tries to figure out": the crew round the plotting table, over her shoulder. States _a, _b, _c: another
             lamp burns up each time
  suspect    05.05b "who's secretly working against them": three of them in a row. State _dark: the middle lamp is out
  talk       05.05c "players can talk to each other": three lamps in the dark answer each other; states _a, _b, _c
  close      05.05d "even if they've never met": her lamp, close; far behind it in the dark a blue one. State _alone: only hers
  two        05.06  "She met another young player in the game": the two face to face before the window
  window     01.03  "a conversation between two kids": the two from behind, small, before the window

    python3 tools/room_queue.py add --env LAYERS_DIR=<dir> 1 lantern meet out/stages/lantern/color.png --res 1600x900 --spp 12 --noise-threshold 0.03 --deliver 1920x1080

Every light has its own light group (light_layers.py): colour and strength are set in MIX without another render, and the states of one
camera match to the pixel. Geometry: lantern_set.py; surfaces: lantern_mats.py.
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
import lantern_mats as mt  # noqa: E402
import lantern_set as st  # noqa: E402
import state_pictures as SP  # noqa: E402

EXPOSURE = 0.0
CAMERAS = {
    "corridor": dict(loc=(0.62, -4.10, 1.42), aim=(-0.10, 2.4, 1.36), lens=32, focus="focus", fstop=2.8, beat="05.04"),
    "meet": dict(loc=(0.30, -3.30, 2.02), aim=(0.08, 0.30, 1.22), lens=32, focus="focus", fstop=2.0, beat="05.05a"),
    "suspect": dict(loc=(0.10, -3.10, 1.62), aim=(0.0, 0.3, 1.52), lens=45, focus="focus", fstop=2.0, beat="05.05b"),
    "talk": dict(loc=(-0.10, -3.60, 1.62), aim=(0.10, 0.2, 1.46), lens=40, focus="focus", fstop=2.0, beat="05.05c"),
    "close": dict(loc=(0.92, -1.42, 1.72), aim=(-0.24, 0.10, 1.74), lens=70, focus="focus", fstop=5.0, beat="05.05d"),
    "two": dict(loc=(0.0, -4.40, 1.50), aim=(0.0, 0.0, 1.36), lens=40, focus="focus", fstop=2.8, beat="05.06"),
    "window": dict(loc=(0.0, -7.6, 1.62), aim=(0.0, 0.0, 1.62), lens=36, focus="focus", fstop=4.0, beat="01.03"),
}


def g(rgb, k):
    return tuple(c * k for c in rgb)


SIGNAL, ICE, GOLD = (1.0, 0.30, 0.03), (0.30, 0.66, 1.0), (1.0, 0.66, 0.32)
TEAL, STEEL = (0.10, 0.52, 0.66), (0.42, 0.68, 0.92)
# camera -> (gains of its own picture, {state: gains}); a light group that is not named is off
MIX = {
    "corridor": (dict(l_her=g(SIGNAL, 1.0), door=g(TEAL, 1.0), lamp=g(TEAL, 0.8)), {}),
    "meet": (dict(l_her=g(SIGNAL, 1.45), edge=g(TEAL, 3.2), **{f"l_{k}": g(GOLD, 0.88) for k in "abcdef"}), {}),
    "suspect": (dict(edge=g(TEAL, 2.0), low=g(TEAL, 1.45), **{f"l_{k}": g(GOLD, 1.2) for k in "abc"}), {}),
    "talk": (dict(l_her=g(SIGNAL, 1.0), edge=g(TEAL, 5.4), **{f"l_{k}": g(GOLD, 0.8) for k in "abc"}), {}),
    "close": (dict(l_her=g(SIGNAL, 1.0), l_ice=g(ICE, 1.0), edge=g(TEAL, 2.0)), {"alone": dict(l_her=g(SIGNAL, 1.0), edge=g(TEAL, 2.0))}),
    "two": (dict(l_her=g(SIGNAL, 1.0), l_ice=g(ICE, 1.0), stars=(24, 27, 30), planet=(1.0, 2.3, 3.4), key=(0.40, 0.70, 1.0)), {}),
    "window": (dict(l_her=g(SIGNAL, 1.3), l_ice=g(ICE, 1.3), stars=(17, 19, 21), planet=(1.15, 2.65, 3.9), key=(0.84, 1.47, 2.1)), {}),
}
for _s in "abc":
    MIX["meet"][1][_s] = dict(MIX["meet"][0], **{f"l_{_s}": g(GOLD, 4.5)})
    MIX["talk"][1][_s] = dict(MIX["talk"][0], **{f"l_{_s}": g(GOLD, 4.0)})
MIX["suspect"][1]["dark"] = {k: v for k, v in MIX["suspect"][0].items() if k != "l_b"}
M = {}


def asked():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return a[1].split(",") if len(a) > 1 else [os.environ.get("LANTERN_CAM", "two")]


def lamp(group, kind, loc, aim, watt, **kw):
    d = bpy.data.lights.new(f"{group}_{kind.lower()}", kind)
    d.energy = watt
    for k, v in kw.items():
        setattr(d, k, v)
    o = bpy.data.objects.new(d.name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if aim is not None:
        o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = o.visible_glossy = False                                # a helper lamp is never seen, not in glass either
    ll.group(group, o)
    return o


def focus(at):
    o = bpy.data.objects.new("focus", None)
    bpy.context.scene.collection.objects.link(o)
    o.location = at


def materials():
    mid = (0.0, 0.0, st.LAMP_Z - st.NECK)
    M.update(canvas=mt.canvas("canvas", (0.026, 0.052, 0.062), 3.0), canvas2=mt.canvas("canvas two", (0.050, 0.046, 0.034), 5.0),
             leather=mt.leather("harness", (0.120, 0.052, 0.020), 2.0), leather_dark=mt.leather("boots", (0.040, 0.024, 0.015), 4.0),
             rubber=mt.rubber(), hose=mt.rubber("hose", (0.020, 0.019, 0.018)), glass=mt.fluted(), frost=mt.frost("frost", 1.35, 48.0, mid, high=0.062),
             core=mt.glow("filament", 4.0), brass=mt.metal("brass", (0.150, 0.092, 0.036), 2.0, bare=(0.34, 0.22, 0.10), wear=0.7, gloss=0.36),
             dark_steel=mt.metal("dark steel", (0.030, 0.034, 0.038), 8.0, gloss=0.40), box=mt.metal("case paint", (0.070, 0.050, 0.030), 5.5, wear=0.8, gloss=0.44),
             table=mt.metal("table steel", (0.085, 0.098, 0.105), 3.0, wear=0.6, gloss=0.32), steel=mt.metal("bolts", (0.14, 0.145, 0.15), 8.0, gloss=0.36),
             wall=mt.metal("wall", (0.050, 0.066, 0.074), 5.0, wear=0.7, gloss=0.46), wall2=mt.metal("plates", (0.070, 0.088, 0.096), 6.0, wear=0.7, gloss=0.42),
             rib=mt.metal("ribs", (0.036, 0.042, 0.047), 7.0, wear=0.8, gloss=0.40), pipe=mt.metal("pipes", (0.055, 0.055, 0.054), 9.0, wear=0.7, gloss=0.36),
             floor=mt.metal("floor", (0.046, 0.053, 0.058), 4.0, wear=0.7, tile=0.80, gloss=0.28, grid=(0.31, 0.11)), pane=mt.rubber("chart glass", (0.004, 0.006, 0.007)))


def haze(density, box, at):
    o = sk.box("air", box, at, mt.air("air", density))
    o.display_type = "WIRE"


def set_corridor():
    st.corridor(M, w=2.9, h=2.85, y0=-5.4, y1=17.0, step=1.7)
    st.figure(M, "her", (-0.22, 0.0), (0.0, 9.0), "walk", 1, lean=5, light=7.0)
    sk.box("door_light", (1.35, 0.02, 2.15), (0, 15.2, 1.10), mt.glow("door light", 1.0, 0.35))
    ll.group("door", bpy.data.objects["door_light"])
    lamp("door", "AREA", (0, 15.0, 1.2), (0, 0, 1.0), 420.0, shape="RECTANGLE", size=1.3, size_y=2.0)
    for y in (5.6, 10.6):
        lamp("lamp", "AREA", (0.0, y, 2.7), (0, y, 0), 18.0, shape="RECTANGLE", size=0.7, size_y=0.12)
    focus((-0.2, 0.0, 1.70))
    haze(0.022, (3.3, 23.5, 3.0), (0, 5.9, 1.48))


def set_meet():
    st.floor(M)
    st.round_wall(M, 5.2, -15, 195, 12, height=3.6)
    st.plot_table(M)
    F = lambda n, x, y, look, pose, seed, **k: st.figure(M, n, (x, y), look, pose, seed, suit="canvas" if seed % 2 else "canvas2", light=3.0, **k)
    F("her", -0.62, -1.18, (0.10, 1.0), "stand", 1, lean=7)
    F("a", -1.72, 0.10, (0.6, 0.05), "table", 2, lean=12)
    F("b", -0.78, 1.02, (-0.10, -1.2), "table", 3, lean=12)
    F("c", 0.18, 1.10, (0.0, -1.2), "stand", 4, lean=5)
    F("d", 1.06, 1.00, (0.10, -1.0), "table", 6, lean=13)
    F("e", 1.86, 0.02, (0.0, -0.1), "stand", 5, lean=6)
    F("f", 1.30, -1.30, (0.0, 0.8), "stand", 7, lean=6)
    lamp("edge", "AREA", (-3.0, 3.0, 3.3), (0, 0.4, 1.2), 60.0, shape="RECTANGLE", size=2.0, size_y=0.3)
    lamp("edge", "AREA", (3.0, 3.2, 3.3), (0, 0.4, 1.2), 40.0, shape="RECTANGLE", size=2.0, size_y=0.3)
    focus((0.0, 1.0, 1.70))
    haze(0.006, (10.4, 10.4, 3.5), (0, 0, 1.76))


def set_suspect():
    st.floor(M)
    st.round_wall(M, 4.6, 0, 180, 12, height=3.6)
    F = lambda n, x, y, look, pose, seed, **k: st.figure(M, n, (x, y), look, pose, seed, suit="canvas" if seed % 2 else "canvas2", light=3.0, **k)
    F("a", -0.92, 0.10, (-0.2, -3.0), "stand", 2, lean=4, tilt=(2, 3))
    F("b", 0.02, 0.62, (0.05, -3.0), "stand", 3, lean=5)
    F("c", 0.96, 0.05, (0.3, -3.0), "stand", 4, lean=4, tilt=(2, -3))
    lamp("edge", "AREA", (0.0, 3.4, 3.2), (0, 0.6, 1.3), 60.0, shape="RECTANGLE", size=2.6, size_y=0.3)
    lamp("low", "AREA", (-3.4, -1.2, 0.5), (0.2, 0.3, 1.1), 46.0, shape="RECTANGLE", size=0.4, size_y=1.6)
    focus((0.02, 0.45, 1.75))
    haze(0.008, (9.2, 9.0, 3.5), (0, -0.2, 1.76))


def set_talk():
    st.floor(M)
    st.round_wall(M, 4.8, 0, 180, 12, height=3.6)
    F = lambda n, x, y, look, pose, seed, **k: st.figure(M, n, (x, y), look, pose, seed, suit="canvas" if seed % 2 else "canvas2", light=3.0, **k)
    F("a", -1.02, 0.70, (0.1, -0.6), "speak", 2, lean=4)
    F("b", 0.22, 1.25, (0.0, -0.8), "stand", 3, lean=5)
    F("c", 1.26, 0.40, (-0.2, -0.5), "speak", 6, lean=5)
    F("her", -0.72, -1.30, (0.4, 1.0), "stand", 1, lean=5)
    lamp("edge", "AREA", (-2.6, 2.6, 3.2), (0, 0.2, 1.3), 60.0, shape="RECTANGLE", size=1.6, size_y=0.3)
    focus((0.1, 0.80, 1.75))
    haze(0.008, (9.6, 9.4, 3.5), (0, -0.2, 1.76))


def set_close():
    st.floor(M, 40.0)
    st.figure(M, "her", (0.18, 0.0), (-1.4, 1.2), "stand", 1, lean=4, voxel=0.008, light=2.4, spine=False)      # seen from behind: the plate would cut the flame in two
    st.figure(M, "ice", (-5.05, 5.35), (0.2, 0.0), "stand", 3, lean=4, light=6.0)
    for k in range(5):
        for s in (-1, 1):
            a = Vector((-0.94, 1.0, 0)).normalized()
            q = a * (2.6 + 2.6 * k) + Vector((a.y, -a.x, 0)) * s * 2.2
            sk.box(f"frame{k}{s}", (0.22, 0.34, 3.6), (q.x, q.y, 1.8), M["rib"], bevel=0.03, rot=(0, 0, math.atan2(a.y, a.x)))
    lamp("edge", "AREA", (-1.4, 1.6, 2.6), (0.18, 0, 1.4), 14.0, shape="RECTANGLE", size=0.5, size_y=0.2)
    focus((0.16, -0.12, 1.77))
    haze(0.010, (16, 16, 3.5), (-3.0, 4.0, 1.76))


def sky(top, z):
    """The stars, and the edge of a world with its sun just behind it: `top` = the slope at which its limb stands over the eye."""
    s = sk.box("sky", (680, 0.1, 400), (0, 240, 20), mt.stars())
    ll.group("stars", s)
    r, d = 60.0, 110.0
    p = sk.sphere("planet", r, (9.0, d, z + top * d - r), mt.planet(sun=(0.16, 0.90, 0.42)), segs=256)
    p.data.shade_smooth()
    ll.group("planet", p)


def set_window(face=False):
    st.window_wall(M, w=7.4, h=2.7, sill=0.55, y=1.5, r=0.55, wide=15.0, high=4.4)
    st.floor(M, 20.0)
    sky(0.06 if face else 0.05, 1.5)
    if face:
        st.figure(M, "her", (-0.74, 0.0), (0.7, -0.12), "speak", 1, lean=4, light=3.0)
        st.figure(M, "ice", (0.76, 0.03), (-0.7, -0.12), "stand", 3, lean=4, light=3.0)
    else:
        st.figure(M, "her", (-0.66, 0.0), (-0.45, 9.0), "stand", 1, lean=3, light=3.0)
        st.figure(M, "ice", (0.62, 0.06), (0.30, 9.0), "stand", 3, lean=3, light=3.0)
    lamp("key", "AREA", (0.4, 7.6, 2.6), (0, 0, 1.2), 760.0, shape="RECTANGLE", size=4.2, size_y=0.6)
    focus((0.0, 0.0, 1.6))
    haze(0.006, (15, 10.5, 4.4), (0, -3.85, 2.2))                               # it ends 10 cm before the wall: on the same plane the wall would not be seen


SETS = {"corridor": set_corridor, "meet": set_meet, "suspect": set_suspect, "talk": set_talk, "close": set_close, "two": lambda: set_window(True), "window": set_window}


def world(w):
    b = w.node_tree.nodes["Background"].inputs
    b[0].default_value, b[1].default_value = (0, 0, 0, 1), 0.0


def render(out, samples=24, res=(1600, 900), exposure=0.0, world_=0.0, noise_threshold=0.03, **_):
    n = bpy.context.scene.camera["stage_camera"]
    main, states = MIX[n]
    SP.shoot(out, int(samples * 4), res, exposure, world, states, main, keep=f"lantern_{n}_{res[0]}", clip=(0.05, 300.0), cold_bloom=((6, 0.07), (30, 0.07), (120, 0.06)))


def build(cast=True):
    names = asked()
    if len(names) > 1:
        raise ValueError("lantern: one camera at a time (each has a set of its own)")
    materials()
    SETS[names[0]]()
    sk.render = render


def frame_metadata(cam, scene, res):
    return None
