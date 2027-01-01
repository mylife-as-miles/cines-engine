"""Stage: a student's room, lit by a television we never see. Its light moves over the wall; the picture is nobody's business.

The screen is six lamps in two rows (groups tv1 .. tv6, left to right, upper row second), so one render holds every programme:
any look of a shot is a colour for each of the six. With the set off a street lamp comes through the slatted blind (groups "street" and, what one sees between
the slats, "out") and the corridor's tube past the door (group "hall"); by day the blind is drawn up (groups "day" and, seen, "sky").

Cameras: wall (the light on a wall with a jacket on a hook: room for the chapter's name on its left), wall_day (the same wall by plain
daylight, the hooks empty), him
(from behind, half the height of the picture: see student_spot), chair (the same chair, empty, the set off), arm (the arm of the chair),
shelf (ordinary things), day (a mug, a duvet, a rucksack), wide, desk. him_size: `him` with a stand-in.
States beside a final, the same picture under nine different shots: _night _day _white _room _sea _black _lab _face _red, and _off.
student_spot: an empty on the seat of the chair; its -Y looks at the television.

    heavy <bpy python> -I scenes/shoot.py -- student_room wall,him out/stages/student_room/prev.png --res 960x540 --spp 24
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import hospital_bay_kit as kit  # noqa: E402
import hospital_bay_layers as ll  # noqa: E402
import hospital_bay_mats as mats  # noqa: E402
import hospital_bay_relight as rl  # noqa: E402
import setkit as sk  # noqa: E402
import student_room_cloth as cloth  # noqa: E402
import student_room_set as tvset  # noqa: E402
import student_room_things as things  # noqa: E402
from hospital_bay_kit import M, Mat, Noise, grid, holder, lathe, light, mesh, only, person, prism, rbox, round_rect, span, spot, sweep, tube  # noqa: E402

GRADE = ll.GRADE
EXPOSURE = -2.0
W, D, H = 3.05, 3.95, 2.42                                                          # the room: x 0 .. W, y 0 .. D
BEDC = (1.98, 1.20)                                                                 # middle of the bed, its head at +x against the right wall
POD = (0.82, 2.30)                                                                  # the shower pod by the door: its corner hides the television
CHAIR = dict(loc=(1.62, 2.40, 0.0), faces=(-0.79, 0.61))                             # the easy chair, and where it looks (the television)
TV = dict(loc=(0.33, 3.30, 0.98), aim=(2.30, 1.75, 0.90), w=0.96, h=0.54)


# ---------------------------------------------------------------- materials
def build_mats():
    wall_rgb = (0.600, 0.570, 0.500)                                                # the cream that every rented room has: it gives each light its own colour back
    mats.paint("lit wall", wall_rgb, "y", 0.17, tex=("bare", 11), rough=0.55, scuff=0.55)
    mats.paint("far wall", mats.k(wall_rgb, 0.96), "x", 0.52, tex=("wall", 11), rough=0.55, scuff=0.55)
    mats.paint("near wall", mats.k(wall_rgb, 0.92), "x", 0.72, tex=("wall", 11), scuff=0.5)
    mats.paint("ceiling", (0.62, 0.63, 0.62), "x", 0.30, tex=("wall", 11), scuff=0.0, clean=0.9)
    carpet()
    mats.enamel("skirting white", (0.52, 0.55, 0.54), 0.38, 0.4, dirt=0.5)
    mats.enamel("radiator", (0.56, 0.58, 0.56), 0.36, 0.3, dirt=0.4)
    laminate("desk top", (0.330, 0.210, 0.128))
    laminate("desk side", (0.245, 0.150, 0.088))
    mats.metal("chrome", (0.60, 0.62, 0.62), 0.16, dull=0.24)
    mats.metal("bed steel", (0.10, 0.12, 0.13), 0.38, dull=0.2)
    mats.cotton("fitted sheet", (0.560, 0.620, 0.640), 0.7, share=0.10)
    printed("duvet cover", (0.158, 0.064, 0.038), (0.400, 0.370, 0.320))
    mats.cotton("pillowcase", (0.560, 0.535, 0.480), 0.8)
    knit("hoodie cloth", (0.110, 0.045, 0.135))
    denim("jeans cloth", (0.026, 0.052, 0.112))
    mats.black()
    mats.plastic("laptop shell", (0.120, 0.130, 0.138), 0.34, 0.25, 900.0, dirt=0.35)
    mats.plastic("grey plastic", (0.235, 0.270, 0.268), 0.46, 0.3)
    mats.plastic("white plastic", (0.560, 0.585, 0.570), 0.36, 0.12, age=0.3)
    mats.plastic("chair shell", (0.055, 0.062, 0.070), 0.48, 0.4, 500.0, dirt=0.25)
    mats.screen_black()
    paper()
    for n, c in (("book a", (0.030, 0.080, 0.190)), ("book b", (0.240, 0.045, 0.040)), ("book c", (0.045, 0.160, 0.120)), ("book d", (0.330, 0.205, 0.070)), ("book e", (0.070, 0.050, 0.110)),
                 ("book f", (0.020, 0.024, 0.030)), ("book g", (0.130, 0.250, 0.330)), ("book h", (0.300, 0.120, 0.130)), ("note cover", (0.330, 0.035, 0.045))):
        cover(n, c)
    mug_glaze()
    mats.plastic("pen blue", (0.02, 0.05, 0.25), 0.3, 0.05)
    mats.plastic("cork", (0.20, 0.13, 0.075), 0.9, 0.9, 90.0, dirt=0.3, spec=0.1)
    mats.plastic("blu tack", (0.10, 0.22, 0.42), 0.8, 0.3)
    mats.plastic("tea", (0.055, 0.026, 0.010), 0.08, 0.0, dirt=0.0)
    mats.metal("copper", (0.40, 0.20, 0.11), 0.34)
    mats.lens_glass("jar glass", 0.05, 0.02)
    things.build_mats()
    mats.cotton("stand hoodie", (0.070, 0.082, 0.066), 1.5, 0.0)
    mats.cotton("stand jeans", (0.030, 0.045, 0.085), 0.8, 0.0)
    mats.plastic("stand hair", (0.018, 0.014, 0.011), 0.62, 0.9, 420.0, dirt=0.0)
    mats.plastic("stand skin", (0.420, 0.270, 0.200), 0.55, 0.15, 500.0, dirt=0.0)
    mats.plastic("dark plastic", (0.020, 0.023, 0.025), 0.5, 0.3)


def carpet():
    m = Mat("carpet", (0.055, 0.072, 0.086), 0.97, spec=0.1)
    p = m.world()
    a = m.noise(p, 1.4, 6.0, 0.64)
    f = m.noise(p, 420.0, 4.0, 0.75)
    loop = m.vor(p, 230.0)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), (0.040, 0.054, 0.066), (0.072, 0.092, 0.106))
    col = m.mix(m.mr(f, 0.40, 0.66, 0.0, 0.6), col, (0.120, 0.150, 0.165))
    col = m.mix(m.mr(loop, 0.15, 0.5, 0.0, 0.7), col, (0.016, 0.022, 0.028))
    m.set(base=col, sheen=0.25, sheen_rough=0.6)
    m.bump(m.add(m.mul(loop, -1.0), m.mul(f, 0.7), m.mul(m.noise(p, 9.0, 4.0, 0.6), 1.3)), 0.9, 0.0035)
    return m.cheap((0.06, 0.078, 0.092)).m


def laminate(name, rgb):
    """Cheap board with a printed oak grain, rings of old mugs, a dull way where arms rest."""
    m = Mat(name, rgb, 0.38)
    o = m.obj()
    g = m.noise(o, 3.0, 6.0, 0.64, map=(1.0, 16.0, 16.0), warp=0.5)
    col = m.mix(m.mr(g, 0.34, 0.68, 0.0, 1.0), mats.k(rgb, 0.80), mats.k(rgb, 1.16))
    fine = m.noise(o, 12.0, 4.0, 0.6, map=(1.0, 50.0, 50.0))
    col = m.mix(m.mr(fine, 0.56, 0.70, 0.0, 0.35), col, mats.k(rgb, 0.55))
    d = m.noise(o, 5.0, 6.0, 0.7)
    col = m.mix(m.mr(d, 0.50, 0.78, 0.0, 0.35), col, mats.k(rgb, 0.50))
    ring = 0.0
    x, y, _ = m.xyz(o)
    for cx, cy, r in ((0.24, 0.02, 0.041), (0.29, 0.07, 0.041), (-0.38, -0.12, 0.039)):
        dist = m.math("SQRT", m.add(m.math("POWER", m.sub(x, cx), 2.0), m.math("POWER", m.sub(y, cy), 2.0)))
        ring = m.hi(ring, m.band(dist, r, 0.0011, 0.0016))
    col = m.mix(m.mul(ring, m.mr(m.noise(o, 30.0, 3.0), 0.40, 0.62, 0.0, 0.6)), col, mats.k(rgb, 0.35))
    m.set(base=col, rough=m.add(0.30, m.mul(m.mr(d, 0.4, 0.75, 0.0, 1.0), 0.26), m.mul(fine, 0.06)))
    m.bump(m.add(fine, m.mul(g, 0.5)), 0.10, 0.0004)
    return m.m


def printed(name, ground, line):
    """A cheap duvet cover: a woven check, dull rust and dark blue with a pale thread, washed soft. UV in metres."""
    m = Mat(name, ground, 0.95)
    uv = m.uv()
    u, v, _ = m.xyz(uv)

    def stripe(c, pitch, wide, soft=0.0016, off=0.0):
        return m.band(m.mul(m.sub(m.fract(m.math("DIVIDE", m.add(c, off), pitch)), 0.5), pitch), 0.0, wide, soft)
    broad = m.mul(m.add(stripe(u, 0.155, 0.024), stripe(v, 0.155, 0.024)), 0.5)
    thin = m.hi(stripe(u, 0.155, 0.0024, off=0.0775), stripe(v, 0.155, 0.0024, off=0.0775))
    col = m.mix(m.mul(broad, 0.85), ground, (0.034, 0.044, 0.078))
    col = m.mix(m.mul(thin, 0.75), col, line)
    w = m.mul(m.add(m.noise(uv, 1.0, 2.0, 0.5, map=(300.0, 1500.0, 1.0)), m.noise(uv, 1.0, 2.0, 0.5, map=(1500.0, 300.0, 1.0))), 0.5)
    col = m.mix(m.mr(w, 0.40, 0.62, 0.0, 0.25), col, mats.k(ground, 2.4))
    col = m.mix(m.mr(m.noise(uv, 4.0, 5.0, 0.62), 0.4, 0.75, 0.0, 0.18), col, (0.27, 0.22, 0.20))
    m.set(base=col, sheen=0.20, sheen_rough=0.5)
    q = m.vadd(uv, m.noise(uv, 5.0, 3.0, 0.55, color=True), 0.05)
    e = m.mr(m.vor(q, 9.0, feature="DISTANCE_TO_EDGE"), 0.0, 0.17, 1.0, 0.0, soft=True)
    e2 = m.mr(m.vor(q, 22.0, feature="DISTANCE_TO_EDGE"), 0.0, 0.18, 1.0, 0.0, soft=True)
    n0 = m.bump(m.add(m.mul(e, 0.7), m.mul(e2, 0.35), m.mul(m.noise(q, 34.0, 4.0, 0.6), 0.35)), 0.42, 0.0042, last=False)
    m.bump(w, 0.22, 0.0005, normal=n0)
    return m.m


def knit(name, rgb):
    """Brushed sweatshirt cloth, pilled."""
    m = Mat(name, rgb, 0.96, spec=0.1)
    uv = m.uv()
    f = m.noise(uv, 900.0, 4.0, 0.74)
    a = m.noise(uv, 6.0, 5.0, 0.64)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), mats.k(rgb, 0.80), mats.k(rgb, 1.18))
    col = m.mix(m.mr(f, 0.42, 0.68, 0.0, 0.5), col, tuple(min(1, c * 1.9 + 0.012) for c in rgb))
    pill = m.mr(m.vor(uv, 160.0), 0.10, 0.20, 1.0, 0.0)
    pill = m.mul(pill, m.mr(m.noise(uv, 22.0, 3.0), 0.55, 0.66, 0.0, 1.0))
    m.set(base=m.mix(m.mul(pill, 0.5), col, mats.k(rgb, 1.7)), sheen=0.4, sheen_rough=0.45, sheen_tint=(0.9, 0.7, 1.0))
    rib = m.sin(m.mul(m.xyz(uv)[0], 2 * math.pi / 0.0021))
    n0 = m.bump(m.noise(uv, 30.0, 4.0, 0.6), 0.5, 0.0030, last=False)
    m.bump(m.add(m.mul(f, 0.8), m.mul(rib, 0.25), m.mul(pill, 1.2)), 0.55, 0.0008, normal=n0)
    return m.m


def denim(name, rgb):
    m = Mat(name, rgb, 0.90, spec=0.2)
    uv = m.uv()
    u, v, _ = m.xyz(uv)
    wash = m.noise(uv, 7.0, 6.0, 0.62)
    col = m.mix(m.mr(wash, 0.34, 0.72, 0.0, 1.0), mats.k(rgb, 0.72), mats.k(rgb, 1.9))
    tw = m.sin(m.mul(m.add(m.mul(u, 0.45), v), 2 * math.pi / 0.0017))
    slub = m.noise(uv, 1.0, 3.0, 0.62, map=(1300.0, 42.0, 1.0))
    col = m.mix(m.mul(m.mr(tw, -0.4, 0.8, 0.0, 1.0), m.mr(slub, 0.36, 0.64, 0.10, 0.60)), col, (0.150, 0.200, 0.265))
    m.set(base=col, sheen=0.1)
    n0 = m.bump(m.noise(uv, 26.0, 5.0, 0.62), 0.55, 0.0032, last=False)
    m.bump(m.add(tw, m.mul(slub, 0.6)), 0.35, 0.0005, normal=n0)
    return m.m


def paper():
    m = Mat("paper", (0.58, 0.595, 0.57), 0.9, spec=0.15)
    o = m.obj()
    m.set(base=m.mix(m.mr(m.noise(o, 30.0, 5.0, 0.66), 0.35, 0.7, 0.0, 0.5), (0.60, 0.61, 0.585), (0.52, 0.525, 0.48)))
    m.bump(m.noise(o, 700.0, 3.0, 0.6), 0.15, 0.0003)
    e = Mat("page edge", (0.50, 0.505, 0.46), 0.95, spec=0.1)
    o = e.obj()
    x, y, z = e.xyz(o)
    lay = e.noise(o, 1.0, 2.0, 0.6, map=(6.0, 6.0, 2600.0))
    lay2 = e.noise(o, 1.0, 2.0, 0.6, map=(2600.0, 6.0, 6.0))
    e.set(base=e.mix(e.mr(e.mul(e.add(lay, lay2), 0.5), 0.40, 0.60, 0.0, 1.0), (0.38, 0.385, 0.34), (0.56, 0.565, 0.52)))


def cover(name, rgb):
    """A book's cover or spine: card with a worn, whitening edge; no title, no name."""
    m = Mat(name, rgb, 0.46)
    o = m.obj()
    a = m.noise(o, 16.0, 6.0, 0.68)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), mats.k(rgb, 0.90), mats.k(rgb, 1.10))
    col = m.mix(m.mr(m.noise(o, 110.0, 5.0, 0.7), 0.60, 0.72, 0.0, 0.30), col, (0.48, 0.48, 0.45))
    m.set(base=col, rough=m.add(0.40, m.mul(m.sub(a, 0.5), 0.3)))
    m.bump(m.noise(o, 420.0, 3.0, 0.6), 0.12, 0.0004)
    return m.m


def mug_glaze():
    m = Mat("mug glaze", (0.430, 0.500, 0.510), 0.16)
    o = m.obj()
    _, _, z = m.xyz(o)
    sp = m.mr(m.noise(o, 260.0, 3.0, 0.6), 0.66, 0.70, 0.0, 0.5)
    band = m.mr(m.add(z, m.mul(m.sub(m.noise(o, 20.0, 3.0), 0.5), 0.006)), 0.060, 0.063, 0.0, 1.0)
    col = m.mix(band, (0.440, 0.505, 0.510), (0.030, 0.105, 0.165))
    m.set(base=m.mix(sp, col, (0.06, 0.065, 0.06)), coat=0.6, coat_rough=0.05)
    m.bump(m.noise(o, 24.0, 3.0, 0.5), 0.15, 0.0010)


# ---------------------------------------------------------------- the room
def shell():
    mesh("carpet", [(0, -0.05, 0), (W, -0.05, 0), (W, D, 0), (0, D, 0)], [(0, 1, 2, 3)], M["carpet"], smooth=None)
    mesh("lit wall", [(W, D, 0), (W, -0.05, 0), (W, -0.05, H), (W, D, H)], [(0, 1, 2, 3)], M["lit wall"], smooth=None)
    mesh("left wall", [(0, -0.05, 0), (0, D, 0), (0, D, H), (0, -0.05, H)], [(0, 1, 2, 3)], M["lit wall"], smooth=None)
    near = mesh("near wall", [(W, -0.05, 0), (0, -0.05, 0), (0, -0.05, H), (W, -0.05, H)], [(0, 1, 2, 3)], M["near wall"], smooth=None)
    near.visible_camera = False                                                     # the lens stands outside, as on a stage: a small room has no room for it
    px, py = POD
    mesh("pod", [(px, -0.05, 0), (px, py, 0), (px, py, H), (px, -0.05, H), (0, py, 0), (0, py, H)], [(0, 1, 2, 3), (1, 4, 5, 2)], M["lit wall"], smooth=None)
    mesh("ceiling", [(0, -0.05, H), (0, D, H), (W, D, H), (W, -0.05, H)], [(0, 1, 2, 3)], M["ceiling"], smooth=None)
    # far wall with the window's opening
    x0, x1, z0, z1 = 1.13, 2.33, 1.02, 2.14
    V, F = [], []
    for a, b, c, d in ((0, x0, 0, H), (x1, W, 0, H), (x0, x1, 0, z0), (x0, x1, z1, H)):
        k = len(V)
        V += [(a, D, c), (b, D, c), (b, D, d), (a, D, d)]
        F.append((k, k + 1, k + 2, k + 3))
    for p, q, r, s in (((x0, D, z0), (x0, D + 0.16, z0), (x0, D + 0.16, z1), (x0, D, z1)), ((x1, D, z1), (x1, D + 0.16, z1), (x1, D + 0.16, z0), (x1, D, z0)), ((x0, D, z1), (x0, D + 0.16, z1), (x1, D + 0.16, z1), (x1, D, z1))):
        k = len(V)
        V += [p, q, r, s]
        F.append((k, k + 1, k + 2, k + 3))
    mesh("far wall", V, F, M["far wall"], smooth=None)
    span("window board", (x0 - 0.035, x1 + 0.035), (D - 0.040, D + 0.16), (z0 - 0.022, z0), M["skirting white"], 0.006, 3)
    for a, b, c, d in ((x0, x0 + 0.055, z0, z1), (x1 - 0.055, x1, z0, z1), (x0, x1, z0, z0 + 0.055), (x0, x1, z1 - 0.055, z1), (1.70, 1.76, z0, z1)):
        span("window frame", (a, b), (D + 0.095, D + 0.16), (c, d), M["white plastic"], 0.004, 2)
    y = D + 0.045
    only("blind_down", things.slats(x0, x1, y, z0, z1))
    only("blind_up", things.slats(x0, x1, y, z0, z1, up=True))
    # skirting all round, a radiator under the window's far half, sockets
    sec = [(0.0, 0.095), (0.004, 0.095), (0.0095, 0.088), (0.0145, 0.072), (0.0150, 0.0), (0.0, 0.0)]
    sweep("skirting", [(px, 0), (px, py), (0, py), (0, D), (W, D), (W, 0)], sec, M["skirting white"])
    from hospital_bay_set import socket
    M.setdefault("call red", mats.plastic("call red", (0.52, 0.040, 0.030), 0.35, 0.1))
    h = holder("lit wall things", (W, D, 0), -90)
    socket(h, D - 2.28, 0.34, "double")
    h2 = holder("far wall things", (0, D, 0))
    socket(h2, 2.60, 0.95, "double")
    # what years of posters left: blue putty, a nail
    rng = random.Random(6)
    for y_, z_ in ((2.02, 1.86), (2.44, 1.87), (2.03, 1.28), (1.52, 1.74), (1.53, 1.33)):
        b = lathe("putty", [(0, 0.0022), (0.004, 0.0018), (0.0065, 0.0006), (0.007, 0), (0, 0)], M["blu tack"], 9, loc=(W - 0.0002, y_ + rng.uniform(-.01, .01), z_), rot=(0, -math.pi / 2, rng.uniform(0, 3)))
        b.scale = (1.0, rng.uniform(0.6, 1.3), 1.0)
    tube("nail", [(W, 1.18, 1.93), (W - 0.016, 1.18, 1.934)], 0.0011, M["chrome"], seg=8)


def shelf():
    """One board on two brackets; books without a word on them, leaning as they were left."""
    z, y0, y1, d = 1.50, 2.62, 3.62, 0.225
    span("shelf", (W - d, W), (y0, y1), (z - 0.022, z), M["desk side"], 0.002, 2)
    for y in (y0 + 0.16, y1 - 0.16):
        prism("bracket", [(0, 0), (0.17, 0), (0.17, -0.018), (0.02, -0.15), (0, -0.15)], 0.004, M["grey plastic"], 0.001, 1, loc=(W, y + 0.002, z - 0.022), rot=(math.pi / 2, 0, math.pi))
    rng = random.Random(21)
    y = y0 + 0.030
    names = ["book f", "book b", "book a", "book d", "book c", "book g", "book e", "book h", "book a"]
    for k, n in enumerate(names):
        t, h, dp = rng.uniform(0.016, 0.046), rng.uniform(0.185, 0.248), rng.uniform(0.125, 0.172)
        lean = 0.0
        if k in (6, 7):
            lean = math.radians((9, 13)[k - 6])
        elif k > 7:
            lean = math.radians(15.5)
        book(n, t, h, dp, (W - 0.030 - rng.uniform(0, 0.02), y, z), lean)
        y += t / math.cos(lean) + 0.0008 + (0.012 if k == 5 else 0)
    # two lying flat, a tin of pens, a deodorant-sized nothing
    for k, (n, t) in enumerate((("book g", 0.030), ("book b", 0.022))):
        o = holder("flat book", (W - 0.110, y1 - 0.155, z + sum((0.030, 0.022)[:k])), 90 + (4, -7)[k])
        flat_book(n, t, 0.205, 0.140, o)
    things.plant((W - 0.105, y1 - 0.405, z))
    things.headphones((W - 0.118, y1 - 0.155, z + 0.052), 62)
    things.jar((W - 0.095, y0 + 0.455, z))
    lathe("pen tin", [(0, 0), (0.036, 0), (0.037, 0.003), (0.037, 0.098), (0.0355, 0.099), (0.0350, 0.006), (0, 0.006)], M["bed steel"], 48, loc=(W - 0.10, y1 - 0.295, z))
    for k in range(5):
        a, r = 1.3 * k, 0.018
        tube("pen", [(W - 0.10 + r * math.cos(a), y1 - 0.295 + r * math.sin(a), z + 0.0064), (W - 0.10 + 1.7 * r * math.cos(a + 0.4), y1 - 0.295 + 1.7 * r * math.sin(a + 0.4), z + 0.135 + 0.010 * k)], 0.0038, M[("pen blue", "black plastic", "book b", "white plastic", "book c")[k]], seg=8)


def book(n, t, h, d, at, lean):
    """Standing on the shelf, its spine to the room: covers, a round back, pages a little short of them."""
    o = holder("book", at)
    o.rotation_euler.x = -lean
    ol = [(0.0, 0.0), (d, 0.0), (d, 0.0022), (0.006, 0.0022), (0.006, t - 0.0022), (d, t - 0.0022), (d, t), (0.0, t)] + [(-0.0045 * math.sin(math.pi * q), t * (1 - q)) for q in (0.2, 0.4, 0.6, 0.8)]
    b = prism("book cover", [(-x, y) for x, y in ol][::-1], h, M[n], 0.0006, 1, parent=o)
    b.rotation_euler.z = math.pi                                                    # the spine looks to -x
    b.location = (-d, t, 0)
    rbox("book pages", (d - 0.010, t - 0.0044, h - 0.008), (-(d - 0.010) / 2 - 0.001, t / 2, h / 2), M["page edge"], 0, parent=o)


def flat_book(n, t, a, b, o):
    """Lying down: a along x, b along y, its spine at -y."""
    span("flat cover", (-a / 2, a / 2), (-b / 2, b / 2), (0.0, 0.0024), M[n], 0.0006, 1, o)
    span("flat cover", (-a / 2, a / 2), (-b / 2, b / 2), (t - 0.0024, t), M[n], 0.0006, 1, o)
    span("flat spine", (-a / 2, a / 2), (-b / 2 - 0.0015, -b / 2 + 0.003), (0.0, t), M[n], 0.0014, 2, o)
    span("flat pages", (-a / 2 + 0.004, a / 2 - 0.004), (-b / 2 + 0.002, b / 2 - 0.005), (0.0024, t - 0.0024), M["page edge"], 0, parent=o)


def bed():
    x, y = BEDC
    top = 0.50
    o = holder("bed", (x, y, top))
    V, F = cloth.slab(cloth.BED["L"], cloth.BED["W"], cloth.BED["thick"], cloth.BED["r"])
    mesh("mattress", V, F, M["fitted sheet"], smooth=70, parent=o)
    c = cloth.sheet()
    P = c["P"].astype(float) + (0, 0, 0.002)
    for k, half in ((0, cloth.BED["L"] / 2 + 0.006), (1, cloth.BED["W"] / 2 + 0.006)):   # a corner that worked loose is tucked in again
        over = np.maximum(np.abs(P[..., k]) - half, 0)
        P[..., k] = np.sign(P[..., k]) * (np.minimum(np.abs(P[..., k]), half) + 0.014 * (1 - np.exp(-over / 0.03)))
    edge = np.maximum(np.maximum(np.abs(P[..., 0]) - cloth.BED["L"] / 2 + 0.06, np.abs(P[..., 1]) - cloth.BED["W"] / 2 + 0.06), 0) / 0.06
    P[..., 2] = np.where(P[..., 2] > 0.010, 0.010 + (P[..., 2] - 0.010) * np.clip(1 - edge, 0, 1), P[..., 2])
    under = np.clip((0.40 - P[..., 0]) / 0.10, 0, 1)                                  # where the duvet lies on it, it is pressed flat
    P[..., 2] = np.where(P[..., 2] > 0.003, 0.003 + (P[..., 2] - 0.003) * (1 - under), P[..., 2])
    grid("fitted", P, M["fitted sheet"], uv=c["uv"], parent=o, sub=1)
    d = cloth.duvet()
    mesh("duvet", d["V"], d["F"].astype(int), M["duvet cover"], smooth=179, uv=d["uv"], parent=o)
    import hospital_bay_cloth as hc
    p = hc.pillow()
    for k, (px, py, pz, rx, ry, rz) in enumerate(((0.70, 0.02, 0.045, 0, -5, 86), )):
        h = holder("pillow place", (px, py, pz), 0, o)
        h.rotation_euler = (math.radians(rx), math.radians(ry), math.radians(rz))
        w = mesh("pillow", p["V"].astype(float), p["F"].astype(int), M["pillowcase"], smooth=179, uv=p["uv"], parent=h)
        w.modifiers.new("sub", "SUBSURF").render_levels = 1
    L, W_ = cloth.BED["L"] / 2 + 0.02, cloth.BED["W"] / 2 + 0.015
    for s in (-1, 1):
        rbox("side rail", (2 * L, 0.024, 0.090), (0, s * W_, -0.205), M["bed steel"], 0.006, 2, parent=o)
    for s, hh in ((1, 0.40), (-1, 0.10)):
        for t in (-1, 1):
            tube("bed post", [(s * L, t * W_, -top), (s * L, t * W_, hh)], 0.018, M["bed steel"], parent=o, seg=16)
            lathe("post cap", [(0, 0.010), (0.010, 0.009), (0.019, 0.002), (0.019, -0.006), (0, -0.006)], M["black plastic"], 20, parent=o, loc=(s * L, t * W_, hh))
        for z in ((hh - 0.03, 0.10, 0.20) if s > 0 else (hh - 0.03,)):
            tube("bed bar", [(s * L, -W_, z), (s * L, W_, z)], 0.012, M["bed steel"], parent=o, seg=12)


def desk():
    """Under the window: a board, a drawer unit, and what is on it tonight."""
    x0, x1, y0, y1, z = 1.02, 2.44, 3.36, D - 0.004, 0.735
    top = rbox("desk top", (x1 - x0, y1 - y0, 0.026), ((x0 + x1) / 2, (y0 + y1) / 2, z - 0.013), M["desk top"], 0.0025, 2)
    del top
    span("desk side", (x0 + 0.01, x0 + 0.030), (y0 + 0.03, y1 - 0.02), (0.0, z - 0.026), M["desk side"], 0.0015, 2)
    span("desk unit", (x1 - 0.42, x1 - 0.01), (y0 + 0.035, y1 - 0.02), (0.05, z - 0.030), M["desk side"], 0.0015, 2)
    for a, b in ((0.055, 0.345), (0.350, 0.520), (0.525, z - 0.034)):
        span("drawer", (x1 - 0.418, x1 - 0.012), (y0 + 0.018, y0 + 0.036), (a, b), M["desk top"], 0.0015, 2)
        tube("drawer pull", [(x1 - 0.275, y0 + 0.018, b - 0.045), (x1 - 0.275, y0 - 0.008, b - 0.045), (x1 - 0.155, y0 - 0.008, b - 0.045), (x1 - 0.155, y0 + 0.018, b - 0.045)], 0.0045, M["chrome"], bend=0.010, seg=10)
    # the laptop, shut
    o = holder("laptop", (1.44, 3.60, z), -7)
    w, d = 0.322, 0.222
    base = prism("laptop base", round_rect(w, d, 0.013, 7), 0.0095, M["laptop shell"], 0.0022, 3, parent=o, loc=(0, 0, 0.0022))
    lid = prism("laptop lid", round_rect(w, d - 0.003, 0.013, 7), 0.0062, M["laptop shell"], 0.0022, 3, parent=o, loc=(0, -0.0006, 0.0125))
    del base, lid
    rbox("laptop hinge", (w * 0.72, 0.006, 0.008), (0, d / 2 - 0.0005, 0.0110), M["black plastic"], 0.002, 2, parent=o)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox("laptop foot", (0.022, 0.008, 0.0026), (sx * 0.13, sy * 0.09, 0.0012), M["black plastic"], 0.001, 2, parent=o)
    rbox("laptop port", (0.0008, 0.012, 0.0038), (-w / 2 - 0.0001, 0.065, 0.0070), M["black plastic"], 0, parent=o)
    tube("charger", [(1.285, 3.672, z + 0.007), (1.24, 3.69, z + 0.005), (1.16, 3.80, z + 0.003), (1.20, 3.90, z + 0.003), (1.50, 3.915, z + 0.003), (1.90, 3.90, z + 0.003), (2.36, 3.925, z + 0.003), (2.50, 3.93, z + 0.02), (2.60, 3.925, 0.93)], 0.0021, M["black plastic"], bend=0.05, seg=8)
    # the notebook, shut on its pen; one page has come loose
    n = holder("notebook", (1.845, 3.545, z), 11)
    flat_book("note cover", 0.0135, 0.148, 0.210, n)
    n.rotation_euler.z = math.radians(11)
    tube("notebook band", [(0.060, -0.1055, 0.0142), (0.060, 0.1055, 0.0142)], 0.0012, M["black plastic"], parent=n, seg=6)
    pen = holder("pen", (1.975, 3.500, z + 0.0052), 64)
    tube("pen body", [(-0.066, 0, 0), (0.052, 0, 0), (0.060, 0, 0), (0.070, 0, 0)], [0.0048, 0.0048, 0.0036, 0.0009], M["pen blue"], parent=pen, seg=12)
    rbox("pen clip", (0.040, 0.0026, 0.0012), (-0.040, 0, 0.0056), M["chrome"], 0.0004, 1, parent=pen)
    s = np.zeros((14, 10, 3))
    N = Noise(3)
    for i in range(14):
        for j in range(10):
            a, b = i / 13 - 0.5, j / 9 - 0.5
            s[i, j] = (b * 0.148, a * 0.210, 0.0008 + 0.007 * max(0, b + a * 0.6 - 0.25) ** 1.2 * 4 + 0.0012 * (1 + N.fbm(a * 3, b * 3)))
    o = holder("loose page", (2.030, 3.660, z), -24)
    grid("page", s, M["paper"], thick=0.00018, parent=o)
    # the mug, half full and cold
    only("desk_mug", things.mug((1.655, 3.795, z), 215))
    for k, (bn, t, r) in enumerate((("book c", 0.034, 5), ("book f", 0.021, -3), ("book d", 0.027, 9))):
        o = holder("pile", (2.235, 3.800, z + (0, 0.034, 0.055)[k]), 180 + r)
        flat_book(bn, t, 0.235 - 0.012 * k, 0.165 - 0.006 * k, o)
    tube("headphone", [(2.16, 3.74, z + 0.090), (2.19, 3.72, z + 0.085), (2.26, 3.74, z + 0.086), (2.29, 3.80, z + 0.085), (2.24, 3.86, z + 0.086), (2.17, 3.83, z + 0.087), (2.16, 3.77, z + 0.089), (2.10, 3.70, z + 0.088), (2.075, 3.66, z + 0.050), (2.085, 3.60, z + 0.002), (2.16, 3.50, z + 0.002)], 0.0011, M["white plastic"], bend=0.015, seg=6)


def chair():
    """A plain desk chair pulled out from the desk, tonight's clothes over it. Faces -y in its own space."""
    p = holder("chair", (2.60, 2.80, 0), -72)
    V, F = cloth.slab(0.43, 0.41, 0.035, 0.016)
    mesh("chair seat", np.array(V) + (0, 0, 0.47), F, M["chair shell"], smooth=70, parent=p)
    V, F = cloth.slab(0.41, 0.022, 0.30, 0.0105, 10, 0.0105)
    lean = math.radians(-9)
    V = np.array(V)
    c, s = math.cos(lean), math.sin(lean)
    mesh("chair back", np.stack([V[:, 0], V[:, 1] * c - V[:, 2] * s + 0.270, V[:, 1] * s + V[:, 2] * c + 0.858], 1), F, M["chair shell"], smooth=70, parent=p)
    for sx in (-1, 1):
        tube("chair leg", [(sx * 0.195, -0.205, 0.0), (sx * 0.190, -0.180, 0.435), (sx * 0.188, 0.165, 0.435), (sx * 0.186, 0.222, 0.52), (sx * 0.180, 0.268, 0.80)], 0.0115, M["bed steel"], bend=0.04, parent=p, seg=14)
        tube("chair leg", [(sx * 0.188, 0.120, 0.432), (sx * 0.200, 0.235, 0.0)], 0.0115, M["bed steel"], parent=p, seg=14)
    for n, m in (("jeans", "jeans cloth"), ("hoodie", "hoodie cloth")):
        g = getattr(cloth, n)()
        o = mesh(n, g["V"].astype(float), g["F"].astype(int), M[m], smooth=179, uv=g["uv"], parent=p)
        o.modifiers.new("sub", "SUBSURF").render_levels = 1
        md = o.modifiers.new("thick", "SOLIDIFY")
        md.thickness, md.offset = 0.0016, 0.0


def lamps():
    """The screen: six plain lamps, unseen; the yard behind the blind."""
    from mathutils import Vector
    o, aim = Vector(TV["loc"]), Vector(TV["aim"])
    f = (aim - o).normalized()
    r = Vector((-f.y, f.x, 0)).normalized()                                         # to the watcher's right, seen from the bed
    r = -r
    u = Vector((0, 0, 1))
    w, h = TV["w"] / 3, TV["h"] / 2
    for j in range(2):
        for i in range(3):
            c = o + r * ((i - 1) * w) + u * ((j - 0.5) * h)
            n = f"tv{j * 3 + i + 1}"
            li = light(n, "AREA", tuple(c), 13.0, (1, 1, 1), (w, h), aim=tuple(c + f), spread=170, seen=False)
            li.visible_glossy = True
            ll.group(n, li)
    # outside: the teal of a town's night sky in the yard, and one street lamp far off, small and white, through the slats
    yard = light("yard", "AREA", (1.73, D + 1.10, 1.75), 18.0, (0.30, 0.50, 0.74), (2.2, 1.6), aim=(1.73, D, 1.45))
    lamp = light("street lamp", "SUN", (-6.0, D + 9.0, 5.0), 3.8, (0.85, 0.95, 1.00), aim=(-6.0 + 0.56, D + 9.0 - 0.80, 5.0 - 0.215))
    lamp.data.angle = math.radians(0.42)
    hall = light("door ajar", "AREA", (0.93, 0.02, 1.02), 28.0, (0.88, 1.00, 0.90), (0.10, 1.95), aim=(1.95, 2.60, 0.80), spread=130)     # the corridor's tube past a door that never shuts
    from hospital_bay_kit import Mat as Mt
    from teaching_lab import image
    for name, tag, k, grp in (("night outside", "blind_down", 1.0, "out"), ("day outside", "blind_up", 3.6, "sky")):
        m = Mt(name)
        e = m.n("ShaderNodeEmission")
        if grp == "out":
            x0, x1, y, z0, z1 = -2.5, 6.0, D + 2.6, -1.0, 5.0
            m.put(e.inputs["Color"], m.mix(m.mr(m.xyz(m.world())[2], 0.9, 2.4, 0.0, 1.0, soft=True), (0.018, 0.034, 0.064), (0.050, 0.084, 0.138)))
        else:                                                                       # by day the other houses of the same university, seen from one floor up
            x0, x1, y, z0, z1 = -38.0, 52.0, D + 30.0, -3.1, 13.8
            g = m.n("ShaderNodeGamma")
            m.put(g.inputs["Color"], m.image(image("outside_wide"), m.uv(), color=True))
            g.inputs["Gamma"].default_value = 2.2
            m.put(e.inputs["Color"], g.outputs[0])
        m.put(e.inputs["Strength"], k)
        m.surface(e.outputs[0])
        m.m.cycles.emission_sampling = "NONE"
        o = mesh(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], m.m, smooth=None, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        o.visible_shadow = False
        only(tag, o)
        ll.group(grp, o)
        if grp == "sky":                                                            # seen from low down the picture of the houses ends too early: its own sky goes on
            o = mesh("day sky above", [(x0, y, z1 - 0.01), (x1, y, z1 - 0.01), (x1, y, z1 + 45), (x0, y, z1 + 45)], [(0, 1, 2, 3)], m.m, smooth=None, uv=[(0, 0.985), (1, 0.985), (1, 0.995), (0, 0.995)])
            o.visible_shadow = False
            only(tag, o)
            ll.group(grp, o)
    ll.group("street", yard, lamp)
    ll.group("hall", hall)
    # by day an overcast sky fills the window; a pale wall across the yard gives some of it back from below
    day = light("day sky", "AREA", (1.73, D + 0.62, 2.10), 600.0, (0.92, 0.96, 1.00), (1.9, 1.3), aim=(1.73, D - 0.6, 1.05))
    low = light("day yard", "AREA", (1.73, D + 0.50, 0.90), 95.0, (0.96, 0.97, 0.94), (1.6, 0.6), aim=(1.73, D - 0.5, 1.9))
    ll.group("day", day, low)


def easy_chair():
    """Where he sits. The seat is marked; a stand-in shows the size."""
    import hospital_bay_props as hp
    (x, y, _), f = CHAIR["loc"], CHAIR["faces"]
    things.easy_chair((x, y, 0), math.degrees(math.atan2(f[0], -f[1])))
    seat = (x - 0.075 * f[0], y - 0.075 * f[1], things.CHAIR["seat"] - 0.005)
    spot("student_spot", seat, f)
    holder("chair shadow", (W - 0.02, 1.90, 0.9))
    only("figure", hp.figure(dict(loc=seat, faces=f), phone=False))
    # a mug on the arm nearer to us, by day a rucksack on the bed where the cover is turned back
    left = (-f[1], f[0])                                                            # the sitter's left hand
    w = things.CHAIR["half"] - 0.022
    only("mug", things.mug((x + left[0] * w + 0.10 * f[0], y + left[1] * w + 0.10 * f[1], things.CHAIR["arm"] + 0.0037), 130))
    holder("arm_focus", (x + left[0] * w, y + left[1] * w, things.CHAIR["arm"]))
    only("rucksack", things.rucksack((BEDC[0] + 0.28, BEDC[1] + 0.22, 0.512), -24))


def build(cast=True):
    build_mats()
    shell()
    run = sys.argv[sys.argv.index("--") + 1:][1:2] if "--" in sys.argv else []
    if not (run and all("corner" in CAMERAS.get(n, ()) for n in run[0].split(","))):  # the corner with the set needs nothing of the rest
        only("jacket", things.hooks((W, 0.665, 1.865)))
        shelf()
        bed()
        desk()
        chair()
    easy_chair()
    lamps()
    tvset.build()
    person("student", "armchair", "student_spot", CAMERAS)
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE)


def things_for(c):
    """Before a camera's render: what it shows of the things that are not always there."""
    show = c.get("show", ("blind_down", "desk_mug"))
    for o in bpy.data.objects:
        if o.get("only"):
            o.hide_render = o["only"] not in show
    tvset.arrange(c)


NIGHT = dict(street=1.0, out=1.0, hall=0.25, day=0.0, sky=0.0, back=1.0)
OFF = dict({f"tv{k}": 0.0 for k in range(1, 7)}, street=2.2, out=1.5, hall=0.8, day=0.0, sky=0.0)
DAY = dict({f"tv{k}": 0.0 for k in range(1, 7)}, street=0.0, out=0.0, hall=0.0, day=1.0, sky=1.0)
STATES = dict({k: rl.tv_tiles(k) for k in rl.LOOKS}, off=OFF)
UP = ("blind_up", "mug", "rucksack", "desk_mug")


def tv(look):
    return dict(NIGHT, **rl.tv_tiles(look))


BACK = dict(loc=(2.15, -0.65, 1.12), aim=(1.46, 3.00, 1.12), lens=37, focus="student_spot", fstop=3.2, shift=(0.0, -0.060), before=things_for)
WALL = dict(loc=(1.18, 0.62, 1.55), aim=(W, 1.08, 1.56), lens=35, focus=None, fstop=5.6, before=things_for)
def seen(look):
    return rl.screen([0.2], [look], [])[0]


# the set from behind: its back in the near left, the wall beyond, and on it the shadow of the chair that is empty tonight
TVWALL = dict(loc=(-0.25, 2.40, 0.70), aim=(3.05, 2.982, 0.70), lens=30, focus="chair shadow", fstop=4.0, before=things_for,
              corner=dict(tv=(0.60, 3.02, 0.60), to=-9.0, chair=(1.47, 2.66), chair_to=(0.60, 3.02), spread=110))
NEARBY = (("set ", "stand "), ("chair ", "seat cushion", "back cushion", "back stile", "back rail", "webbing"))
CAMERAS = {
    "wall": dict(TVWALL, gains=dict(NIGHT, **seen("sea:0.1:0.3")).__or__(dict(street=0.0, out=0.0, hall=0.3, back=0.6)), states=STATES, show=("blind_down", "set"), near=NEARBY),
    "wall_day": dict(TVWALL, gains=dict(DAY, day=(1.7, 1.86, 2.12), sky=1.3), show=("blind_up", "set"), near=NEARBY),       # the same corner by winter daylight, the set dark
    "him": dict(BACK, exposure=-1.6, gains=tv("sea"), states=STATES, show=("blind_down", "desk_mug", "student")),
    "chair": dict(BACK, gains=OFF),
    "arm": dict(loc=(1.27, 1.22, 1.00), aim=(1.46, 2.25, 0.62), lens=45, focus="arm_focus", fstop=2.8, exposure=-1.1, gains=tv("sea"), states=STATES, show=("blind_down", "desk_mug", "student"), before=things_for),
    "shelf": dict(loc=(1.72, 2.38, 1.62), aim=(W - 0.10, 3.16, 1.60), lens=42, focus="pot", fstop=2.8, exposure=-2.3, gains=dict(NIGHT, **seen("sea:0.1:0.3")).__or__(dict(street=0.35, hall=0.10)), states=STATES, before=things_for),
    "day": dict(loc=(1.02, -0.70, 1.34), aim=(2.20, 2.40, 0.86), lens=30, focus="rucksack", fstop=4.0, gains=DAY, show=UP, before=things_for),
    "wide": dict(loc=(1.00, -1.00, 1.30), aim=(2.53, 2.43, 0.97), lens=32, focus="duvet", fstop=4.0, gains=tv("sea"), states=STATES, before=things_for),
    "desk": dict(loc=(1.02, 2.72, 1.19), aim=(1.72, 3.66, 0.735), lens=42, focus="notebook", fstop=3.2, gains=tv("sea"), states=STATES, before=things_for),
}
CAMERAS["him_size"] = dict(CAMERAS["him"], show=("blind_down", "desk_mug", "figure"))
for c_ in CAMERAS.values():                                                          # lamps that are dark in a picture cost it no time
    c_["skip"] = tuple(f"tv{k}" for k in range(1, 7)) + ("street", "out", "hall", "back") if c_["gains"].get("day") else ("day", "sky") + (("street", "out") if "corner" in c_ else ("back",))
