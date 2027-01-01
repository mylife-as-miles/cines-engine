"""Stage: a self-storage corridor at night. Identical plain roller doors, a concrete floor, and lamps that wake only when somebody walks.

Every tube is a light group of its own (t1 nearest .. t8), so one render gives the whole walk: the lamps lighting one after the
other, or going out again. The cool light is a loading door's window at the far end.

Cameras: wide (low, close to the doors, the corridor running away; somebody far down it), door (one door coming down: door is shut,
door_up is the same picture with it open; lockers_door.py makes the clip from the two), lock (the only padlock). Place: student_spot,
far down the corridor in front of his open door, his back to us, a tenth of the picture's height in `wide`. We don't see him walk: the
lamps wake one after the other, away from us, as if somebody were passing under them, and the last one finds him standing there
(hospital_bay_relight.py, program wake). him_size: `wide` with a stand-in.

    heavy <bpy python> -I scenes/shoot.py -- lockers wide out/stages/lockers/prev_wide.png --res 960x540 --spp 24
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
import setkit as sk  # noqa: E402
from hospital_bay_kit import M, Mat, dup, holder, lathe, light, loft, mesh, only, person, prism, quads, rbox, round_rect, span, spot, sweep, tube  # noqa: E402

GRADE = ll.GRADE
EXPOSURE = -2.0
HALF, Y0, Y1, DOOR, PITCH, TOP, H = 0.80, -2.6, 27.4, 0.98, 1.24, 2.12, 2.52, 
ROOF = 3.35
TUBES = [0.9 + 3.35 * k for k in range(8)]
N_DOORS = int((Y1 - Y0) / PITCH)
MOVES, UP = (1, 5), 1.38                                                            # the door that comes down: right wall, sixth from the near end; how far up it starts
HIS, OPEN = (0.22, 13.80), (1, 13)                                                  # where he stands, by the fifth lamp, and his door before him, open
WHITE = (0.93, 1.00, 0.95)                                                          # nearly white, so that doors, posts and floor keep three colours


# ---------------------------------------------------------------- materials
def tex(kind, seed):
    p = os.path.join(kit.OUT, "lockers", "tex", f"{kind}_{seed}.png")
    if not os.path.exists(p):
        import subprocess
        os.makedirs(os.path.dirname(p), exist_ok=True)
        subprocess.run([mats.GFXPY, "-I", os.path.join(HERE, "lockers_tex.py"), kind, p, str(seed)], check=True)
    return kit.picture(f"{kind}_{seed}", p)


def concrete_floor():
    """Power-floated, sealed, years of wheels: cloudy, green-grey, still glossy down the middle, dusty along the doors."""
    base = (0.205, 0.196, 0.180)
    m = Mat("concrete floor", base, 0.5)
    p = m.world()
    x, y, _ = m.xyz(p)
    uv = m.comb(m.mr(x, -1.2, 1.2, 0, 1), m.fract(m.math("DIVIDE", m.add(y, 2.6), 12.0)), 0)
    dark, gloss, crack = m.xyz(m.image(tex("concrete", 4), uv, extend="REPEAT"))
    c1 = m.noise(p, 1.3, 7.0, 0.62, warp=0.6)
    c2 = m.noise(p, 6.5, 6.0, 0.66, warp=0.3)
    col = m.ramp(c1, [(0.28, (0.126, 0.121, 0.112)), (0.48, base), (0.66, (0.276, 0.264, 0.242)), (0.80, (0.194, 0.186, 0.170))])
    col = m.mix(m.mr(c2, 0.40, 0.72, 0.0, 0.50), col, (0.116, 0.111, 0.103))
    fleck = m.vor(p, 210.0)
    col = m.mix(m.mr(fleck, 0.10, 0.20, 0.40, 0.0), col, (0.30, 0.32, 0.30))
    col = m.mix(m.mr(m.noise(p, 90.0, 4.0, 0.7), 0.56, 0.72, 0.0, 0.45), col, (0.065, 0.075, 0.072))
    dark = m.clip(m.mul(dark, 1.3))
    col = m.mix(m.mul(dark, 0.86), col, (0.014, 0.016, 0.016))
    col = m.mix(m.mul(crack, 0.85), col, (0.020, 0.022, 0.021))
    j = m.abs(m.sub(m.fract(m.math("DIVIDE", m.add(y, 2.6 - 1.35 + 3.0), 3.0)), 0.0))
    j = m.lo(j, m.inv(j))
    cut = m.mr(m.mul(j, 3.0), 0.0022, 0.0030, 1.0, 0.0)
    col = m.mix(m.mul(cut, 0.9), col, (0.016, 0.018, 0.017))
    gloss = m.mul(gloss, m.mr(c2, 0.3, 0.7, 1.0, 0.72))
    rough = m.add(m.lerp(gloss, 0.56, 0.155), m.mul(dark, 0.14), m.mul(m.sub(m.noise(p, 30.0, 5.0, 0.7), 0.5), 0.16))
    m.set(base=col, rough=m.clip(rough, 0.11, 0.9), spec=0.5)
    n1 = m.bump(m.add(m.noise(p, 1.6, 3.0, 0.5), m.mul(m.noise(p, 9.0, 4.0, 0.6), 0.10)), 1.0, 0.0028, last=False)
    m.bump(m.add(m.mul(m.noise(p, 170.0, 4.0, 0.66), 0.5), m.mul(crack, -2.2), m.mul(cut, -2.5), m.mul(m.mr(fleck, 0.08, 0.16, -0.5, 0.0), 1.0)), 0.30, 0.0009, normal=n1)
    return m.cheap((0.205, 0.196, 0.180)).m


def door_paint(name="locker door", rgb=(0.021, 0.108, 0.158)):
    """Powder-coated sheet steel, petrol. Each door takes its own quarter of the wear picture; the sheet is never flat."""
    m = Mat(name, rgb, 0.40)
    uv = m.uv()
    dirt, scr, dent = m.xyz(m.image(tex("doors", 6), uv))
    p = m.world()
    o = m.obj()
    a = m.noise(p, 2.1, 5.0, 0.62)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), tuple(c * 0.86 for c in rgb), tuple(c * 1.14 for c in rgb))
    col = m.mix(m.mul(m.sub(m.rnd(), 0.5), 0.30), col, (0.030, 0.128, 0.200))
    fade = m.mr(m.noise(p, 5.0, 6.0, 0.68), 0.44, 0.74, 0.0, 0.26)
    col = m.mix(fade, col, (0.078, 0.178, 0.220))
    dirt = m.clip(m.mul(dirt, 1.35))
    col = m.mix(m.mul(dirt, 0.80), col, (0.016, 0.020, 0.019))
    col = m.mix(m.mul(scr, 0.85), col, (0.33, 0.37, 0.355))
    m.set(base=col, rough=m.clip(m.add(0.36, m.mul(m.sub(a, 0.5), 0.14), m.mul(fade, 0.5), m.mul(dirt, 0.22)), 0.2, 0.85), metal=m.mul(scr, 0.5), spec=0.5)
    sheet = m.add(m.mul(m.noise(o, 1.9, 1.5, 0.45, map=(1, 1, 0.7)), 1.0), m.mul(m.sub(dent, 0.5), 2.6))
    n1 = m.bump(sheet, 1.0, 0.0062, last=False)
    m.bump(m.add(m.noise(p, 620.0, 2.0, 0.5), m.mul(scr, -0.8)), 0.13, 0.0004, normal=n1)
    return m.cheap(tuple(c * 1.1 for c in rgb)).m


def steel(name, rgb=(0.470, 0.452, 0.415), rough=0.42, wobble=0.004):
    """White-grey coated steel between and above the doors, grimy at the foot and along its edges."""
    m = Mat(name, rgb, rough)
    p = m.world()
    _, _, z = m.xyz(p)
    a = m.noise(p, 1.6, 6.0, 0.64)
    col = m.mix(m.mr(a, 0.3, 0.72, 0.0, 1.0), tuple(c * 0.86 for c in rgb), tuple(c * 1.08 for c in rgb))
    low = m.mul(m.mr(z, 0.0, 0.5, 1.0, 0.0, soft=True), m.mr(m.noise(p, 9.0, 6.0, 0.68), 0.36, 0.70, 0.0, 1.0))
    col = m.mix(m.mul(low, 0.55), col, (0.098, 0.093, 0.084))
    sm = m.mr(m.noise(p, 20.0, 6.0, 0.72, map=(1, 1, 0.35)), 0.60, 0.76, 0.0, 0.5)
    col = m.mix(sm, col, tuple(c * 0.55 for c in rgb))
    col = m.mix(m.mr(m.ao(0.05, 3), 0.3, 0.9, 0.45, 0.0), col, tuple(c * 0.3 for c in rgb))
    m.set(base=col, rough=m.add(rough, m.mul(m.sub(a, 0.5), 0.2), m.mul(low, 0.2)))
    n1 = m.bump(m.noise(p, 2.3, 2.0, 0.5), 0.9, wobble, last=False)
    m.bump(m.noise(p, 600.0, 2.0, 0.5), 0.10, 0.0004, normal=n1)
    return m.cheap(tuple(c * 0.95 for c in rgb)).m


def galvanised(name="galvanised", rough=0.36):
    """Hot-dip zinc: flakes at their own angles, dulled white."""
    m = Mat(name, (0.46, 0.49, 0.49), rough, 1.0)
    p = m.world()
    c = m.vor(m.vadd(p, m.noise(p, 30.0, 3.0, 0.6, color=True), 0.012), 62.0, out="Color")
    r, g, b = m.xyz(c)
    dull = m.mr(m.noise(p, 7.0, 6.0, 0.68), 0.38, 0.70, 0.0, 1.0)
    col = m.mix(r, (0.38, 0.39, 0.40), (0.60, 0.61, 0.61))
    m.set(base=m.mix(m.mul(dull, 0.45), col, (0.27, 0.29, 0.285)), rough=m.add(rough - 0.06, m.mul(g, 0.16), m.mul(dull, 0.22)))
    return m.m


def build_mats():
    concrete_floor()
    door_paint()
    steel("partition steel")
    steel("header steel", (0.445, 0.430, 0.396), 0.46, 0.006)
    galvanised()
    galvanised("galvanised bright", 0.26)
    mats.metal("padlock steel", (0.44, 0.46, 0.46), 0.30, 0.10, dull=0.3)
    mats.metal("shackle", (0.64, 0.66, 0.66), 0.13, dull=0.2)
    mats.metal("keyway", (0.30, 0.31, 0.31), 0.35)
    mats.black()
    mats.rubber()
    mats.enamel("white enamel", (0.580, 0.590, 0.570), 0.36, 0.3)
    mats.plastic("grey plastic", (0.235, 0.270, 0.268), 0.46, 0.3)
    mats.plastic("white plastic", (0.565, 0.600, 0.545), 0.36, 0.12, age=0.4)
    mats.plastic("number plate", (0.46, 0.51, 0.49), 0.36, 0.08, dirt=0.25)
    mats.plastic("roof steel", (0.060, 0.078, 0.080), 0.6, 0.2, 60.0, dirt=0.5)
    mats.enamel("extinguisher red", (0.360, 0.022, 0.018), 0.26, 0.3)
    mats.dead_cover("cover off y", along="y")


# ---------------------------------------------------------------- the corridor
def ribs(x0, x1, pitch=0.185, deep=0.026, flat=0.55):
    """Plan outline of a profiled sheet from x0 to x1: [(x, d)]."""
    P, x = [], x0
    while x < x1 - 1e-6:
        for f, d in ((0.0, 0.0), (flat * 0.5, 0.0), (flat * 0.5 + 0.11, deep), (1.0 - 0.11 - flat * 0.5 + 0.10, deep), (1.0 - flat * 0.5 + 0.10, 0.0)):
            q = x + pitch * min(f, 1.0)
            if q <= x1:
                P.append((q, d))
        x += pitch
    P.append((x1, 0.0))
    return P


def unit(h, k, side, locked):
    """One door in its frame: x along the corridor from 0, the face at y 0, the corridor at -y."""
    o = holder("unit", (PITCH * k, 0, 0), 0, h)
    a = (PITCH - DOOR) / 2
    rng = random.Random(100 * (side > 0) + k)
    # frame: a folded channel each side and over the top
    for x0, x1 in ((a - 0.045, a + 0.002), (a + DOOR - 0.002, a + DOOR + 0.045)):
        span("jamb", (x0, x1), (-0.012, 0.05), (0.0, TOP + 0.045), M["galvanised"], 0.0025, 2, o)
    span("head", (a - 0.045, a + DOOR + 0.045), (-0.0125, 0.05), (TOP, TOP + 0.046), M["galvanised"], 0.0025, 2, o)
    for x0, x1 in ((0.0, a - 0.045), (a + DOOR + 0.045, PITCH)):
        span("pilaster", (x0, x1), (-0.002, 0.03), (0.0, H), M["partition steel"], 0.0015, 2, o)
    for x in (a - 0.012, a + DOOR - 0.030):                                         # the guides the curtain runs in
        sec = [(0.0, 0.006), (0.0, -0.0175), (0.042, -0.0175), (0.042, -0.0140), (0.0035, -0.0140), (0.0035, 0.006)]
        if x > a:
            sec = [(0.042 - u, v) for u, v in sec][::-1]
        o_ = loft("guide", [[(x + u, v, z) for u, v in sec] for z in (0.0, TOP + 0.03)], M["galvanised"], parent=o, smooth=20, caps=True)
        del o_
        for z in np.arange(0.12, TOP, 0.47):
            lathe("guide screw", [(0, 0.0030), (0.0035, 0.0026), (0.0060, 0.0010), (0.0062, 0), (0, 0)], M["galvanised bright"], 12, parent=o, loc=(x + 0.024 if x < a else x + 0.018, -0.0175, float(z)), rot=(math.pi / 2, 0, 0))
    px = a + DOOR + (PITCH - DOOR) / 2                                              # a blank plate on the steel between the doors
    if k < 22:
        pl = prism("plate", round_rect(0.078, 0.052, 0.004, 4), 0.0014, M["number plate"], 0.0004, 1, parent=o, loc=(px, -0.002, 1.58), rot=(math.pi / 2, 0, 0))
        pl.rotation_euler.y = math.radians(rng.gauss(0, 0.5))
        for dx in (-0.032, 0.032):
            lathe("rivet", [(0, 0.0032), (0.0022, 0.0026), (0.0034, 0.0012), (0.0034, 0), (0, 0)], M["galvanised bright"], 12, parent=o, loc=(px + dx, -0.0023, 1.58), rot=(math.pi / 2, 0, 0))
    q = rng.randrange(4) if not locked else 1
    w = DOOR - 0.006
    if (side, k_of(k, side)) == MOVES:
        only("down", curtain(o, a + 0.003, w, 2, 0.0, False))
        only("up", curtain(o, a + 0.003, w, 2, UP, False))
        inside(o, a)
        return o
    if (side, k_of(k, side)) == OPEN:
        curtain(o, a + 0.003, w, q, 1.86, False)
        inside(o, a)
        return o
    curtain(o, a + 0.003, w, q, 0.004 * (rng.random() < 0.3), locked)
    return o


def k_of(k, side):
    """The same number for doors that face each other, counted from the near end."""
    return k if side < 0 else N_DOORS - 1 - k


RIB = 0.0762
SLAT = ((0.00, 0.0), (0.10, -0.0012), (0.20, -0.0098), (0.28, -0.0118), (0.45, -0.0122), (0.62, -0.0118), (0.70, -0.0098), (0.80, -0.0012), (0.90, 0.0))
SHEETS = {}


def curtain(o, x, w, q, z0, locked):
    """A roller door hanging with its foot at z0: one sheet of steel in pressed ribs, a bar with a rubber seal and a handle below."""
    d = holder("leaf", (x, 0.010, z0), 0, o)
    n = int((TOP + 0.02 - 0.060 - z0) / RIB) + 1
    key = (q, n, round(z0, 2) > 0.1)
    if key not in SHEETS:
        xs = np.linspace(0, w, 11)
        rows = [(0.060 + RIB * (i + f), y) for i in range(n) for f, y in SLAT if 0.060 + RIB * (i + f) < TOP + 0.02 - (z0 if z0 > 0.1 else 0)]
        R = np.random.RandomState(40 + q)
        bow = np.interp(xs, np.linspace(0, w, 5), R.normal(0, 0.0016, 5)) + 0.0035 * np.sin(math.pi * xs / w)
        P = np.array([[(u, y - b * (0.6 + 0.4 * math.sin(z * 2.1 + q)), z) for u, b in zip(xs, bow)] for z, y in rows])
        uv = np.array([[((q + min(max(u / w, 0.002), 0.998)) / 4, z / 2.1) for u in xs] for z, y in rows])
        SHEETS[key] = mesh("curtain", P.reshape(-1, 3), quads(len(rows), len(xs)), M["locker door"], smooth=32, uv=uv.reshape(-1, 2), parent=d)
    else:
        dup(SHEETS[key], parent=d)
    span("seal", (0.004, w - 0.004), (-0.007, 0.007), (0.0, 0.016), M["tyre rubber"], 0.004, 2, parent=d)
    bar = [(-0.006, 0.012), (-0.016, 0.014), (-0.017, 0.026), (-0.0125, 0.030), (-0.0125, 0.058), (-0.016, 0.061), (-0.016, 0.070), (-0.004, 0.071), (0.008, 0.071), (0.008, 0.012)]
    loft("foot bar", [[(u, y, z) for y, z in bar] for u in (0.002, w - 0.002)], M["galvanised bright"], parent=d, smooth=20, caps=True)
    m = w / 2 + 0.03
    tube("foot handle", [(m - 0.062, -0.012, 0.044), (m - 0.062, -0.050, 0.046), (m + 0.062, -0.050, 0.046), (m + 0.062, -0.012, 0.044)], 0.0052, M["galvanised bright"], bend=0.014, parent=d, seg=12)
    if z0 < 0.1:
        h = holder("bolt place", (0, -0.0118, 0), 0, d)
        bolt(h, w, locked)
    return d


def inside(o, a):
    """Behind the one door that moves: a bare steel box, nothing in it."""
    x0, x1, y1 = a - 0.10, a + DOOR + 0.10, 1.60
    for name, pts in (("box side", [(x0, 0.05, 0), (x0, y1, 0), (x0, y1, H), (x0, 0.05, H)]), ("box side", [(x1, 0.05, 0), (x1, 0.05, H), (x1, y1, H), (x1, y1, 0)]), ("box back", [(x0, y1, 0), (x1, y1, 0), (x1, y1, H), (x0, y1, H)])):
        A, B, C, D = (np.array(v, float) for v in pts)
        L = np.linalg.norm(B - A) if name == "box back" else None
        if name == "box back":                                                      # profiled sheet across the back
            prof = ribs(0, L, 0.20, 0.022)
            mesh(name, [(x0 + u, y1 - v, z) for z in (0.0, H) for u, v in prof], quads(2, len(prof)), M["partition steel"], smooth=20, parent=o)
        else:
            mesh(name, pts, [(0, 1, 2, 3)], M["partition steel"], smooth=None, parent=o)
    mesh("box floor", [(x0, -0.02, 0.0), (x1, -0.02, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)], [(0, 1, 2, 3)], M["concrete floor"], smooth=None, parent=o)


def bolt(d, w, locked):
    """A slide bolt: two keeps on the door, one on the frame, the bar with its eye. The padlock goes through the eye and the hasp."""
    z, x1 = 1.02, w
    b = holder("bolt", (x1 - 0.105, 0, z), 0, d)
    g = M["galvanised bright"]
    rbox("bolt plate", (0.165, 0.0025, 0.066), (-0.010, -0.0012, 0), g, 0.0008, 1, parent=b)
    for x in (-0.085, 0.010, 0.058):
        for dz in (-0.024, 0.024):
            lathe("bolt head", [(0, 0.0045), (0.003, 0.0042), (0.0055, 0.0022), (0.0060, 0), (0, 0)], g, 14, parent=b, loc=(x, -0.0024, dz), rot=(math.pi / 2, 0, 0))
    slide = 0.052
    for x in (-0.062, 0.036):
        ring = [(-0.0165, 0.0), (-0.0165, -0.0150)] + [(-0.0115 * math.cos(q) * 1.0, -0.0150 - 0.0085 * math.sin(q)) for q in np.linspace(0.2, math.pi - 0.2, 8)] + [(0.0165, -0.0150), (0.0165, 0.0), (0.0135, 0.0), (0.0135, -0.0140)] + \
               [(0.0090 * math.cos(q), -0.0140 - 0.0072 * math.sin(q)) for q in np.linspace(0.2, math.pi - 0.2, 8)] + [(-0.0135, -0.0140), (-0.0135, 0.0)]
        loft("keep", [[(x + s * 0.008, yy - 0.0025, zz) for zz, yy in ring] for s in (-1, 1)], g, parent=b, smooth=30)
    tube("bar", [(-0.100 + slide, -0.0145, 0), (0.072 + slide, -0.0145, 0)], 0.0072, M["shackle"], parent=b, seg=18)
    # the eye, a flat tongue welded to the bar; the staple it drops over
    tg = prism("tongue", [(-0.013, -0.058), (-0.008, -0.064), (0.008, -0.064), (0.013, -0.058), (0.013, 0.0), (-0.013, 0.0)], 0.0040, g, 0.0008, 1, parent=b, loc=(-0.012, -0.0165, 0.0), rot=(math.pi / 2, 0, 0))
    del tg
    st = tube("staple", [(-0.012, -0.002, -0.034), (-0.012, -0.030, -0.034), (-0.012, -0.030, -0.056), (-0.012, -0.002, -0.056)], 0.0036, g, bend=0.008, parent=b, seg=12)
    del st
    # a bent pull handle below
    tube("pull handle", [(-0.030, -0.001, -0.155), (-0.030, -0.040, -0.155), (-0.030, -0.040, -0.275), (-0.030, -0.001, -0.275)], 0.0058, g, bend=0.014, parent=b, seg=14)
    for zz in (-0.155, -0.275):
        lathe("handle foot", [(0, 0.003), (0.012, 0.0026), (0.0135, 0.0010), (0.0135, 0), (0, 0)], g, 20, parent=b, loc=(-0.030, 0, zz), rot=(math.pi / 2, 0, 0))
    if locked:
        padlock(b, (-0.012, -0.0270, -0.045))


def padlock(p, at):
    """Laminated steel, twelve plates between two covers, on five rivets; a hardened shackle. No name, no number."""
    k = holder("padlock", at, 0, p)
    k.rotation_euler = (math.radians(3), math.radians(-5), math.radians(7))
    W, D, n, t = 0.0445, 0.0215, 13, 0.0026
    zt = -0.0135
    for j in range(n):
        s = 1.0 if j not in (0, n - 1) else 1.02
        rng = random.Random(j)
        pl = prism("lamina", round_rect(W * s, D * s, 0.0052, 7), t - 0.00035, M["padlock steel"], 0.00042, 2, parent=k, loc=(rng.gauss(0, 0.00012), rng.gauss(0, 0.00012), zt - t * (j + 1)))
        del pl
    for x in (-0.0155, 0.0, 0.0155):
        for y in (-0.0062, 0.0062):
            if x == 0.0 and y < 0:
                continue
            for z, s in ((zt, 1), (zt - t * n, -1)):
                lathe("rivet", [(0, 0.0011 * s), (0.0014, 0.0009 * s), (0.0021, 0.0002 * s), (0.0021, 0), (0, 0)], M["shackle"], 16, parent=k, loc=(x, y, z))
    r = 0.0037
    up = [(-0.0132, 0, zt - 0.004), (-0.0132, 0, zt + 0.0120)] + [(-0.0132 * math.cos(q), 0, zt + 0.0120 + 0.0150 * math.sin(q)) for q in np.linspace(0.15, math.pi - 0.15, 17)] + [(0.0132, 0, zt + 0.0120), (0.0132, 0, zt - 0.004)]
    tube("shackle", up, r, M["shackle"], parent=k, seg=24)
    for x in (-0.0132, 0.0132):
        lathe("shackle bore", [(0, 0.0003), (0.0050, 0.0003), (0.0053, 0), (0, 0)], M["black plastic"], 24, parent=k, loc=(x, 0, zt))
    lathe("key barrel", [(0, -0.0012), (0.0058, -0.0012), (0.0066, -0.0004), (0.0066, 0.0), (0, 0)], M["keyway"], 32, parent=k, loc=(0.0, -0.0008, zt - t * n))
    return k


def shell():
    mesh("floor", [(-HALF - 0.1, Y0, 0), (HALF + 0.1, Y0, 0), (HALF + 0.1, Y1, 0), (-HALF - 0.1, Y1, 0)], [(0, 1, 2, 3)], M["concrete floor"], smooth=None)
    n = int((Y1 - Y0) / PITCH)
    for side in (-1, 1):
        # -1: the left wall, +x along +y; 1: the right wall, seen from the corridor, runs the other way
        h = holder("wall", (side * HALF, Y0 if side < 0 else Y0 + n * PITCH, 0), 90 if side < 0 else -90)
        for k in range(n):
            y = Y0 + PITCH * (k + 0.5) if side < 0 else Y0 + PITCH * (n - k - 0.5)
            unit(h, k, side, locked=side > 0 and abs(y - (Y0 + PITCH * 4.5)) < 0.1)
        L = n * PITCH
        prof = ribs(0, L)
        P = np.array([[(x, -0.004 - d, z) for x, d in prof] for z in (TOP + 0.05, H - 0.02)])
        mesh("header", P.reshape(-1, 3), quads(2, len(prof)), M["header steel"], smooth=20, parent=h)
        for z0, z1, y0 in ((TOP + 0.042, TOP + 0.060, -0.034), (H - 0.030, H + 0.010, -0.036)):
            span("header trim", (0, L), (y0, 0.02), (z0, z1), M["galvanised"], 0.002, 2, h)
        sec = [(0.0, 0.0), (0.0045, 0.0), (0.0045, 0.148), (0.0, 0.152)]                # a steel kick rail on the pilasters' feet
        for k in range(n + 1):
            x0, x1 = PITCH * k - (PITCH - DOOR) / 2 + 0.046, PITCH * k + (PITCH - DOOR) / 2 - 0.046
            sweep("kick", [(max(0, x0), 0), (min(L, x1), 0)], [(d + 0.002, z) for d, z in sec], M["galvanised"], parent=h)
        # wire mesh over the units, seen from below as a veil
        mesh("void", [(0, 0.0, H), (L, 0.0, H), (L, 1.2, H), (0, 1.2, H)], [(0, 1, 2, 3)], M["roof steel"], smooth=None, parent=h)
    # the roof: dark sheeting on purlins, far enough up to be guessed
    prof = ribs(Y0, Y1, 0.25, 0.045)
    P = np.array([[(x, y, ROOF + d) for y, d in prof] for x in (-2.2, 2.2)])
    mesh("roof", P.reshape(-1, 3), quads(2, len(prof)), M["roof steel"], smooth=20)
    for k in range(12):
        y = Y0 + 1.1 + 2.6 * k
        span("purlin", (-2.2, 2.2), (y - 0.035, y + 0.035), (ROOF - 0.15, ROOF - 0.005), M["galvanised"], 0.004, 2)
    for s in (-1, 1):
        mesh("upper wall", [(s * 2.2, Y0, H), (s * 2.2, Y1, H), (s * 2.2, Y1, ROOF), (s * 2.2, Y0, ROOF)], [(0, 1, 2, 3)], M["roof steel"], smooth=None)
    tray = []
    for x in (-0.46, -0.30):
        tray.append(span("tray side", (x - 0.001, x + 0.001), (Y0, Y1), (2.86, 2.91), M["galvanised"], 0))
    span("tray bed", (-0.46, -0.30), (Y0, Y1), (2.858, 2.860), M["galvanised"], 0)
    rng = np.random.RandomState(5)
    for k in range(5):
        x = -0.435 + 0.026 * k
        pts = [(x + 0.008 * rng.normal(), y, 2.868 + 0.004 * rng.rand()) for y in np.arange(Y0, Y1, 1.1)]
        tube("cable", pts, 0.0062, M["black plastic" if k % 2 else "grey plastic"], seg=8)
    # the far end: a loading door with wired panes and the yard's light behind it
    span("end wall", (-2.2, 2.2), (Y1, Y1 + 0.1), (0, ROOF), M["partition steel"], 0)
    for s in (-1, 1):
        x0, x1 = (s * 0.02, s * 0.74) if s > 0 else (-0.74, -0.02)
        for a, b, c, d in ((x0, x1, 0.01, 1.05), (x0, x1, 1.92, 2.10), (x0, x0 + 0.14, 1.05, 1.92), (x1 - 0.14, x1, 1.05, 1.92)):
            span("end door", (a, b), (Y1 - 0.045, Y1 - 0.002), (c, d), M["locker door"], 0)
    span("back wall", (-2.2, 2.2), (Y0 - 0.1, Y0), (0, ROOF), M["partition steel"], 0)


def extinguisher(x, y, side):
    """On its bracket on the steel between two doors: red, a black valve and hose, no label. The only red thing here."""
    h = holder("extinguisher", (x, y, 0.62), 90 if side < 0 else -90)
    r_ = 0.072
    lathe("bottle", [(0, 0.0), (r_ * 0.80, 0.0), (r_ * 0.98, 0.012), (r_, 0.030), (r_, 0.395), (r_ * 0.94, 0.430), (r_ * 0.72, 0.458), (r_ * 0.36, 0.474), (0.020, 0.480), (0.020, 0.496), (0, 0.496)], M["extinguisher red"], 56, parent=h, loc=(0, -0.092, 0), smooth=50)
    lathe("foot ring", [(r_ * 0.86, -0.008), (r_ * 1.02, -0.008), (r_ * 1.02, 0.018), (r_ * 0.86, 0.018)], M["black plastic"], 48, parent=h, loc=(0, -0.092, 0))
    lathe("valve", [(0, 0.494), (0.019, 0.494), (0.021, 0.500), (0.021, 0.528), (0.014, 0.536), (0, 0.536)], M["shackle"], 28, parent=h, loc=(0, -0.092, 0))
    for z, a in ((0.540, 4), (0.566, 13)):
        o = rbox("lever", (0.022, 0.118, 0.006), (0, -0.118, z), M["black plastic"], 0.002, 2, parent=h)
        o.rotation_euler.x = math.radians(a)
    tube("hose", [(0.018, -0.092, 0.512), (0.055, -0.092, 0.520), (0.090, -0.095, 0.470), (0.093, -0.100, 0.300), (0.088, -0.105, 0.110)], 0.0085, M["black plastic"], bend=0.03, parent=h, seg=12)
    lathe("nozzle", [(0, 0), (0.017, 0), (0.015, 0.060), (0.009, 0.075), (0, 0.075)], M["black plastic"], 24, parent=h, loc=(0.088, -0.105, 0.040))
    for z in (0.10, 0.36):
        tube("strap", [(-r_ - 0.004, -0.030, z), (-r_ - 0.004, -0.092, z), (-0.052, -0.146, z), (0, -0.168, z), (0.052, -0.146, z), (r_ + 0.004, -0.092, z), (r_ + 0.004, -0.030, z)], 0.0022, M["galvanised bright"], bend=0.02, parent=h, seg=8)
    span("bracket", (-0.030, 0.030), (-0.022, -0.002), (0.02, 0.46), M["galvanised"], 0.002, 2, h)


def batten(k, y):
    """A bare-looking fitting on two wires: white spine, ribbed cover, its own group; a motion sensor on the first and every second."""
    name = f"t{k}"
    h = holder("lamp " + name, (0.06, y, 2.74))
    h.rotation_euler = (0, math.radians((0.8, -0.6, 0.3, -1.1, 0.5, 0.2, -0.4, 0.6)[k - 1]), math.radians((0.3, -0.2, 0.4, 0.1, -0.5, 0.2, 0.3, -0.1)[k - 1]))
    L, w = 1.52, 0.118
    span("spine", (-w / 2, w / 2), (-L / 2, L / 2), (-0.030, 0.022), M["white enamel"], 0.004, 2, h)
    c = [(w / 2 * 0.90 * math.cos(q), -0.030 - 0.050 * math.sin(q) ** 0.8) for q in np.linspace(0.0, math.pi, 15)]
    P = np.array([[(a, yy, b) for a, b in c] for yy in np.linspace(-L / 2 + 0.03, L / 2 - 0.03, 9)])
    m = mats.lit_tube(name + " cover", WHITE, 290.0, L / 2 - 0.03, "y", 0.34, end=0.13, dirt=0.5, ribs=0.010, seen=0.09)
    cov = mesh(name, P.reshape(-1, 3), quads(9, len(c))[:, ::-1], m, smooth=60, parent=h)
    for s in (-1, 1):
        pts = [(-w / 2, 0.022), (-w / 2, -0.030)] + [(w / 2 * 0.95 * math.cos(q), -0.030 - 0.053 * math.sin(q) ** 0.8) for q in np.linspace(math.pi, 0, 13)] + [(w / 2, -0.030), (w / 2, 0.022)]
        prism("lamp end", pts, 0.032, M["grey plastic"], 0.003, 2, parent=h, rot=(math.pi / 2, 0, 0), loc=(0, s * (L / 2 - 0.014) + 0.016, 0))
        tube("wire", [(0, s * 0.52, 0.02), (0, s * 0.52, ROOF - 2.74 - 0.02)], 0.0016, M["galvanised"], parent=h, seg=6)
    lathe("sensor", [(0, -0.034), (0.010, -0.0335), (0.021, -0.028), (0.027, -0.018), (0.028, -0.008), (0.034, -0.006), (0.035, 0.0), (0, 0)], M["white plastic"], 32, parent=h, loc=(0, -L / 2 - 0.075, -0.008))
    rbox("sensor box", (0.070, 0.085, 0.030), (0, -L / 2 - 0.058, 0.006), M["white plastic"], 0.005, 2, parent=h)
    ll.group(name, cov)


def lamps():
    for k, y in enumerate(TUBES, 1):
        batten(k, y)
    extinguisher(-HALF, Y0 + PITCH * 7, -1)
    yard = light("yard", "AREA", (0, Y1 + 0.9, 1.55), 150.0, (0.13, 0.42, 0.62), (1.5, 1.0), aim=(0, 14.0, 0.0))
    spill = light("office", "AREA", (-0.3, Y0 + 0.12, 2.2), 20.0, (0.10, 0.40, 0.54), (1.0, 0.7), aim=(0.1, 4.0, 0.4))
    pane = rbox("yard glow", (1.5, 0.01, 1.1), (0, Y1 + 0.02, 1.48), None, 0)
    m = Mat("yard pane")
    e = m.n("ShaderNodeEmission")
    _, _, z = m.xyz(m.obj())
    x, _, _ = m.xyz(m.obj())
    wire = m.hi(m.band(m.fract(m.mul(x, 78.0)), 0.5, 0.05, 0.04), m.band(m.fract(m.mul(z, 78.0)), 0.5, 0.05, 0.04))
    m.put(e.inputs["Color"], (0.15, 0.46, 0.66))
    m.put(e.inputs["Strength"], m.mul(m.mr(z, -0.5, 0.5, 1.4, 4.6), m.mr(wire, 0, 1, 1.0, 0.45)))
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    pane.data.materials.clear()
    pane.data.materials.append(m.m)
    ll.group("yard", yard, pane)
    ll.group("cool", spill)


def lit(n, last=1.0):
    """Gains with the first n tubes on."""
    return {f"t{k}": (1.0 if k < n else last if k == n else 0.0) for k in range(1, 9)}


def look(c):
    for o in bpy.data.objects:
        if o.get("only"):
            o.hide_render = o["only"] not in c.get("show", ("down",))


STATES = {**{f"s{n}": lit(n) for n in range(1, 8)}, "out": lit(0)}
Y_LOCK = Y0 + PITCH * 4.5
Y_DOOR = Y0 + PITCH * (MOVES[1] + 0.5)
WIDE = dict(loc=(-0.50, 0.62, 1.08), aim=(1.444, 10.62, 1.04), lens=32, focus="student_spot", fstop=5.0, shift=(0.0, 0.01))
DOOR_CAM = dict(loc=(-0.72, Y_DOOR - 0.98, 0.60), aim=(0.80, Y_DOOR + 0.12, 0.60), lens=29, shift=(0.0, -0.075), focus="door mark", fstop=4.0, exposure=-1.7, gains=lit(4), skip=("t6", "t7", "t8"))
CAMERAS = {
    "wide": dict(WIDE, gains=dict(lit(8), yard=0.12), states=STATES, show=("down", "student")),
    "door": dict(DOOR_CAM),
    "door_up": dict(DOOR_CAM, show=("up",)),
    "lock": dict(loc=(0.34, 2.72, 1.10), aim=(0.772, 3.40, 0.955), lens=70, focus="padlock", fstop=3.2, gains=lit(2), states=STATES),
}
CAMERAS["him_size"] = dict(CAMERAS["wide"], show=("down", "figure"))
for c_ in CAMERAS.values():
    c_["before"] = look


def stand_in(x, y):
    """Somebody standing with the back to us, only as big as he will be."""
    h = holder("stand in", (x, y, 0), -30)
    for z0, z1, w, d in ((0.0, 0.86, 0.30, 0.20), (0.84, 1.50, 0.44, 0.24)):
        rbox("body", (w, d, z1 - z0), (0, 0, (z0 + z1) / 2), M["grey plastic"], 0.08, 4, parent=h)
    lathe("head", [(0, -0.12), (0.06, -0.10), (0.085, -0.03), (0.088, 0.03), (0.07, 0.09), (0.03, 0.118), (0, 0.12)], M["black plastic"], 24, parent=h, loc=(0, 0, 1.66), smooth=60)
    return h


def build(cast=True):
    build_mats()
    shell()
    lamps()
    spot("student_spot", (*HIS, 0.0), (0.50, 0.87))                                 # away from us, turned a little to his door
    holder("door mark", (HALF, Y_DOOR - 0.1, 0.5))
    only("figure", stand_in(*HIS))
    person("student", "stand", "student_spot", CAMERAS)
    sk.render = ll.renderer(CAMERAS, EXPOSURE, GRADE)
