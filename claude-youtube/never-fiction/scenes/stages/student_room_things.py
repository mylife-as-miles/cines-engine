"""What the student's room is used with: an easy chair with arms, a slatted blind, a rucksack, small things for the shelf.
All made here, all plain: no title, no name, no brand."""
import math
import random

import numpy as np

import hospital_bay_mats as mats
import student_room_cloth as cloth
from hospital_bay_kit import M, Mat, Noise, grid, holder, lathe, loft, mesh, prism, rbox, round_rect, smooth, span, sweep, tube

RX = (math.pi / 2, 0, 0)


# ---------------------------------------------------------------- materials
def upholstery(name="chair cloth", rgb=(0.066, 0.060, 0.030)):
    """Hard-wearing woven cloth of a hall of residence: two yarns, rubbed pale where people sit and lean. UV in metres."""
    m = Mat(name, rgb, 0.95, spec=0.15)
    o = m.obj()
    x, y, z = m.xyz(o)
    a = m.noise(o, 5.0, 5.0, 0.64)
    yarn = m.mul(m.sin(m.mul(x, 2 * math.pi / 0.0036)), m.sin(m.mul(m.add(y, z), 2 * math.pi / 0.0036)))
    fleck = m.noise(o, 520.0, 3.0, 0.7)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), mats.k(rgb, 0.78), mats.k(rgb, 1.22))
    col = m.mix(m.mr(fleck, 0.52, 0.66, 0.0, 0.55), col, (0.200, 0.190, 0.095))
    col = m.mix(m.mr(yarn, -0.2, 0.6, 0.0, 0.35), col, mats.k(rgb, 0.45))
    rub = m.mul(m.mr(m.pointy(), 0.505, 0.55, 0.0, 1.0), m.mr(m.noise(o, 14.0, 5.0, 0.66), 0.36, 0.62, 0.0, 0.6))
    thin = m.mul(m.mr(y, -0.218, -0.272, 0.0, 1.0, soft=True), m.mr(m.noise(o, 11.0, 5.0, 0.68), 0.34, 0.62, 0.0, 1.0), 0.72)               # the front edge of the seat, under the knees
    m.set(base=m.mix(m.clip(m.add(rub, thin)), col, (0.215, 0.205, 0.140)), sheen=0.22, sheen_rough=0.5)
    n0 = m.bump(m.add(m.noise(o, 9.0, 4.0, 0.6), m.mul(a, 0.6)), 0.5, 0.0060, last=False)
    m.bump(m.add(yarn, m.mul(fleck, 0.8)), 0.45, 0.0007, normal=n0)
    return m.m


def wood(name, rgb, gloss=0.34, along="y", hands=None):
    """Stained timber under an old lacquer: long grain, pores, the lacquer worn through on the edges. hands: (y0, y1, z) where
    hands have rubbed it away, along y and above z in the thing's own space."""
    m = Mat(name, rgb, gloss)
    o = m.obj()
    s = {"x": (1.0, 15.0, 15.0), "y": (15.0, 1.0, 15.0), "z": (15.0, 15.0, 1.0)}[along]
    g = m.noise(o, 3.2, 6.0, 0.62, map=s, warp=0.6)
    fine = m.noise(o, 16.0, 4.0, 0.62, map=tuple(4.2 * q if q > 1 else q for q in s))
    col = m.mix(m.mr(g, 0.32, 0.70, 0.0, 1.0), mats.k(rgb, 0.60), mats.k(rgb, 1.45))
    col = m.mix(m.mr(fine, 0.58, 0.70, 0.0, 0.65), col, mats.k(rgb, 0.28))
    edge = m.mul(m.mr(m.pointy(), 0.51, 0.56, 0.0, 1.0), m.mr(m.noise(o, 40.0, 5.0, 0.7), 0.42, 0.62, 0.0, 0.8))
    col = m.mix(edge, col, mats.k(rgb, 2.1))
    d = m.noise(o, 8.0, 6.0, 0.7)
    if hands:
        _, y, z = m.xyz(o)
        bare = m.mul(m.mr(m.add(y, m.mul(m.sub(m.noise(o, 22.0, 4.0, 0.6), 0.5), 0.16)), hands[0], hands[1], 0.0, 1.0, soft=True), m.mr(z, hands[2] - 0.006, hands[2], 0.0, 1.0), m.mr(fine, 0.60, 0.72, 1.0, 0.45))
        col = m.mix(m.mul(bare, 0.85), col, (0.300, 0.205, 0.130))
        edge = m.clip(m.add(edge, bare))
    m.set(base=col, rough=m.add(gloss - 0.05, m.mul(m.mr(d, 0.4, 0.75, 0.0, 1.0), 0.24), m.mul(edge, 0.2)), coat=0.15, coat_rough=0.22)
    m.bump(m.add(fine, m.mul(g, 0.6)), 0.14, 0.0005)
    return m.m


def canvas(name, rgb):
    """Coated nylon of a rucksack: fine ripstop squares, soft dents, dull with use."""
    m = Mat(name, rgb, 0.58, spec=0.4)
    o = m.obj()
    x, y, z = m.xyz(o)
    sq = m.hi(m.band(m.fract(m.mul(m.add(x, y), 1 / 0.006)), 0.5, 0.04, 0.05), m.band(m.fract(m.mul(z, 1 / 0.006)), 0.5, 0.04, 0.05))
    a = m.noise(o, 9.0, 6.0, 0.64)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), mats.k(rgb, 0.76), mats.k(rgb, 1.26))
    col = m.mix(m.mul(sq, 0.35), col, mats.k(rgb, 1.7))
    col = m.mix(m.mr(m.noise(o, 26.0, 5.0, 0.7), 0.56, 0.74, 0.0, 0.35), col, (0.16, 0.17, 0.16))
    m.set(base=col)
    n0 = m.bump(m.add(m.noise(o, 12.0, 4.0, 0.58), m.mul(m.noise(o, 30.0, 4.0, 0.6), 0.35)), 0.75, 0.0100, last=False)
    m.bump(m.add(sq, m.noise(o, 1400.0, 2.0, 0.6)), 0.20, 0.0003, normal=n0)
    return m.m


def drill(name, rgb):
    """Cotton drill of a work jacket, washed pale on its edges: a zip under a placket, two flapped pockets, double seams. UV in metres, 0 the hook."""
    m = Mat(name, rgb, 0.92, spec=0.15)
    uv = m.uv()
    u, v, _ = m.xyz(uv)
    a = m.noise(uv, 7.0, 6.0, 0.64)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), mats.k(rgb, 0.78), mats.k(rgb, 1.30))
    au = m.math("ABSOLUTE", u)
    low, flap = m.mr(v, -0.716, -0.712, 1.0, 0.0), m.mul(m.band(au, 0.118, 0.066, 0.001), m.band(v, -0.455, 0.022, 0.001))
    pocket = m.mul(m.band(au, 0.118, 0.063, 0.001), m.band(v, -0.535, 0.075, 0.001))
    lines = m.hi(m.hi(m.band(au, 0.026, 0.0006, 0.0010), m.band(v, -0.706, 0.0006, 0.0010)), m.hi(m.band(v, -0.006, 0.0007, 0.0010), m.mul(m.band(au, 0.026, 0.0200, 0.001), m.band(v, -0.24, 0.0007, 0.0010))))
    tw = m.sin(m.mul(m.add(m.mul(u, 0.7), v), 2 * math.pi / 0.0019))
    col = m.mix(m.mul(m.mr(tw, -0.2, 0.9, 0.0, 1.0), 0.30), col, mats.k(rgb, 1.7))
    col = m.mix(m.mul(lines, 0.55), col, mats.k(rgb, 0.45))
    col = m.mix(m.band(au, 0.0, 0.0022, 0.0006), col, (0.30, 0.31, 0.30))                # the zip's teeth
    col = m.mix(m.mr(v, -0.010, -0.006, 0.0, 1.0), col, (0.085, 0.052, 0.034))           # a corduroy collar
    m.set(base=col, sheen=0.15, sheen_rough=0.5)
    n0 = m.bump(m.add(m.mul(m.noise(uv, 16.0, 5.0, 0.6), 0.9), m.add(m.mul(flap, 0.9), m.add(m.mul(pocket, 0.5), m.mul(m.band(au, 0.0, 0.024, 0.001), 0.6)))), 0.55, 0.0036, last=False)
    m.bump(m.add(m.mul(tw, 0.5), m.mul(lines, -2.0)), 0.35, 0.0006, normal=n0)
    del low
    return m.m


def slat():
    """A painted aluminium slat with a season's dust on it; a little light comes through nowhere."""
    m = Mat("blind slat", (0.420, 0.470, 0.480), 0.42)
    o = m.obj()
    a = m.noise(o, 3.0, 5.0, 0.64)
    f = m.noise(o, 90.0, 4.0, 0.7)
    col = m.mix(m.mr(a, 0.3, 0.7, 0.0, 1.0), (0.370, 0.420, 0.430), (0.470, 0.515, 0.520))
    col = m.mix(m.mr(f, 0.50, 0.72, 0.0, 0.4), col, (0.230, 0.245, 0.235))
    m.set(base=col, rough=m.add(0.36, m.mul(f, 0.2)))
    return m.m


def build_mats():
    upholstery()
    wood("chair wood", (0.150, 0.082, 0.046))
    wood("chair arm wood", (0.150, 0.082, 0.046), hands=(-0.06, -0.24, 0.022))
    canvas("rucksack cloth", (0.030, 0.085, 0.075))
    canvas("rucksack dark", (0.016, 0.020, 0.024))
    slat()
    drill("jacket drill", (0.118, 0.130, 0.098))
    mats.plastic("zip", (0.045, 0.050, 0.055), 0.35, 0.6, 1500.0, dirt=0.1)
    mats.plastic("strap", (0.022, 0.026, 0.030), 0.75, 0.8, 900.0, dirt=0.2)
    mats.plastic("leaf", (0.045, 0.145, 0.050), 0.40, 0.25, 260.0, dirt=0.15, through=0.15)
    mats.plastic("pot", (0.300, 0.330, 0.345), 0.55, 0.3, 300.0, dirt=0.3)
    mats.plastic("soil", (0.030, 0.021, 0.015), 0.95, 1.0, 130.0, dirt=0.0, spec=0.1)
    mats.plastic("foam black", (0.014, 0.015, 0.017), 0.85, 0.8, 420.0, dirt=0.1, spec=0.2)
    mats.plastic("jar lid", (0.060, 0.170, 0.260), 0.32, 0.1, dirt=0.2)
    mats.plastic("candle", (0.420, 0.470, 0.450), 0.5, 0.1, through=0.2, dirt=0.1)


# ---------------------------------------------------------------- the easy chair
CHAIR = dict(seat=0.405, arm=0.585, half=0.335)                                     # heights of the sat-in cushion and of the arms; half its width


def cushion(name, L, W, t, r, parent, loc, rot, dent=(), seed=1, seam=True):
    """A foam cushion in its cover: crowned, tired where people sit, piped along both edges. L across, W along y."""
    N = Noise(seed)
    n = 40
    ring = np.array(round_rect(1.0, 1.0, 0.16, 9))
    ks = np.concatenate([np.linspace(0.02, 0.90, 16), np.linspace(0.93, 1.0, 5)])

    def top(x, y, up):
        """Height of a face over the seam plane: crowned in the middle, thin at the piping."""
        e = np.clip(1 - (2 * np.abs(x) / L) ** 6, 0, 1) ** 0.5 * np.clip(1 - (2 * np.abs(y) / W) ** 6, 0, 1) ** 0.5
        h = (t / 2) * (0.52 + 0.48 * e)
        if up:
            for dx, dy, sx, sy, k in dent:
                h = h - k * np.exp(-((x - dx) / sx) ** 2 - ((y - dy) / sy) ** 2)
            h = h + 0.0045 * N.fbm(x * 9 + 3, y * 9, 4) + 0.0022 * N.fbm(x * 30, y * 30 + 7, 3)
        else:
            h = -h
        return h
    rings = []
    for up in (False, True):
        for k in (ks if not up else ks[::-1]):
            x, y = ring[:, 0] * k * L, ring[:, 1] * k * W
            rings.append([(float(a), float(b), float(c)) for a, b, c in zip(x, y, top(x, y, up))])
        if not up:                                                                  # the border between the two seams, a little full
            for q in (0.25, 0.5, 0.75):
                x, y = ring[:, 0] * L, ring[:, 1] * W
                f = 1 + 0.012 * math.sin(math.pi * q)
                rings.append([(float(a) * f, float(b) * f, float(c0 + (c1 - c0) * q)) for a, b, c0, c1 in zip(x, y, top(x, y, False), top(x, y, True))])
    o = loft(name, rings, M["chair cloth"], parent=parent, loc=loc, rot=rot, smooth=70)
    if seam:
        for up in (False, True):
            x, y = ring[:, 0] * L * 1.002, ring[:, 1] * W * 1.002
            tube(name + " piping", [(float(a), float(b), float(c)) for a, b, c in zip(x, y, top(x, y, up))], 0.0036, M["chair cloth"], closed=True, seg=8, parent=parent, loc=loc, rot=rot)
    del n
    return o


def easy_chair(loc, rz):
    """Low, two loose cushions in a bent timber frame with flat arms. Faces -y in its own space; floor at 0."""
    p = holder("easy chair", loc, rz)
    w = CHAIR["half"]
    wd = M["chair wood"]
    for s in (-1, 1):
        x = s * (w - 0.022)
        arm = [(-0.0345, -0.330), (0.0345, -0.330)]
        ol = [(-0.033, -0.34), (0.033, -0.34), (0.0345, -0.20), (0.0330, 0.05), (0.0270, 0.30), (-0.0270, 0.30), (-0.0330, 0.05), (-0.0345, -0.20)]
        a = prism("chair arm", [(px, py) for px, py in ol], 0.026, M["chair arm wood"], 0.008, 4, parent=p, loc=(x, 0.0, CHAIR["arm"] - 0.026))
        a.rotation_euler.x = math.radians(-1.6)
        del arm
        for y0, y1, z1, dy in ((-0.285, -0.245, CHAIR["arm"] - 0.018, -0.030), (0.215, 0.255, CHAIR["arm"] - 0.022, 0.085)):      # front leg, back leg
            V = []
            for z, y_, t in ((0.0, dy, 0.80), (0.30, dy * 0.35, 1.0), (z1, 0.0, 0.95)):
                V.append([(x + a_ * 0.0130, (y0 + y1) / 2 + y_ + b_ * 0.0215 * t, z) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            o = loft("chair leg", V, wd, parent=p, smooth=30)
            from hospital_bay_kit import bevel
            bevel(o, 0.004, 3)
        rbox("chair side rail", (0.022, 0.52, 0.055), (x, -0.010, 0.300), wd, 0.005, 3, rot=(math.radians(-7), 0, 0), parent=p)
    for y, z, h in ((-0.275, 0.318, 0.060), (0.235, 0.262, 0.050)):
        rbox("chair cross rail", (2 * w - 0.06, 0.022, h), (0, y, z), wd, 0.005, 3, parent=p)
    a = math.radians(-7)
    cushion("seat cushion", 0.560, 0.560, 0.125, 0.04, p, (0, -0.030, CHAIR["seat"] - 0.055), (a, 0, 0), dent=((0.0, 0.03, 0.15, 0.16, 0.034), (-0.10, -0.13, 0.09, 0.12, 0.006), (0.10, -0.13, 0.09, 0.12, 0.006)), seed=4)
    b = math.radians(90 - 17)
    cushion("back cushion", 0.560, 0.520, 0.115, 0.04, p, (0, 0.290, 0.655), (b, 0, 0), dent=((0.0, -0.06, 0.16, 0.14, 0.016), (0.02, 0.15, 0.10, 0.07, 0.010)), seed=9)
    # the frame of the back, seen from behind: two stiles, a top and a low rail, webbing between
    for s in (-1, 1):
        V = [[(s * 0.262 + a_ * 0.013, yy + b_ * 0.019, zz) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, zz in ((0.275, 0.300), (0.318, 0.50), (0.390, 0.72), (0.452, 0.905))]
        bevel(loft("back stile", V, wd, parent=p, smooth=30), 0.005, 3)
    for yy, zz, h in ((0.448, 0.885, 0.050), (0.315, 0.455, 0.040)):
        rbox("back rail", (0.53, 0.020, h), (0, yy, zz), wd, 0.006, 3, rot=(math.radians(-17), 0, 0), parent=p)
    for k in range(4):
        z = 0.53 + 0.085 * k
        y = np.interp(z, (0.50, 0.72, 0.905), (0.318, 0.390, 0.452)) + 0.012
        rbox("webbing", (0.52, 0.0022, 0.050), (0, y, z), M["strap"], 0, rot=(math.radians(-17), 0, 0), parent=p)
    return p


# ---------------------------------------------------------------- the blind
def slats(x0, x1, y, z0, z1, tilt=22.0, wide=0.050, pitch=0.044, up=False, seed=3):
    """A venetian blind. tilt: degrees the room-side edge stands up (street light from above still comes between). up: drawn up, its
    slats lie in a stack under the head box."""
    p = holder("blind", (0, 0, 0))
    rng = np.random.RandomState(seed)
    L = x1 - x0 - 0.016
    cx = (x0 + x1) / 2
    rbox("blind box", (x1 - x0 - 0.008, 0.052, 0.040), (cx, y, z1 - 0.022), M["white plastic"], 0.003, 2, parent=p)
    top, low = z1 - 0.062, z0 + 0.030
    k = int((top - low) / pitch)
    V, F = [], []
    nx, nw = 26, 7
    for i in range(k + 1):
        if up:
            z, t = top - 0.0055 * i, rng.normal(0, 1.2)
        else:
            z, t = top - pitch * i, tilt + rng.normal(0, 1.1)
        kink = rng.rand() < 0.16 and not up
        at, size = rng.uniform(-0.45, 0.45), rng.uniform(5, 16)
        bow = rng.normal(0, 0.0012)
        for a in np.linspace(-0.5, 0.5, nx):
            tt = math.radians(t + (size * math.exp(-((a - at) / 0.035) ** 2) if kink else 0))
            for b in np.linspace(-0.5, 0.5, nw):
                c = 0.0038 * (1 - (2 * b) ** 2)                                     # each slat is a shallow channel
                yy, zz = b * wide, c
                # b = -0.5 is the edge in the room
                V.append((cx + a * L, y + yy * math.cos(tt) + zz * math.sin(tt), z - yy * math.sin(tt) + zz * math.cos(tt) - 0.0016 * (1 - (2 * a) ** 2) + bow))
        q = i * nx * nw
        F += [(q + r * nw + c, q + r * nw + c + 1, q + (r + 1) * nw + c + 1, q + (r + 1) * nw + c) for r in range(nx - 1) for c in range(nw - 1)]
    mesh("slats", V, F, M["blind slat"], smooth=60, parent=p)
    end = top - (0.0055 if up else pitch) * k - (0.016 if up else 0.030)
    rbox("blind foot", (L, 0.050, 0.016), (cx, y, end), M["white plastic"], 0.004, 2, parent=p)
    for u in (-0.40, 0.0, 0.40):
        for s in (-1, 1):
            tube("ladder", [(cx + u * L, y + s * wide * 0.5 * (math.cos(math.radians(tilt)) if not up else 1.0), top + 0.02), (cx + u * L, y + s * wide * 0.5 * (math.cos(math.radians(tilt)) if not up else 1.0), end)], 0.0008, M["white plastic"], seg=5, parent=p)
    tube("blind wand", [(x0 + 0.075, y - 0.030, z1 - 0.045), (x0 + 0.078, y - 0.034, z1 - 0.62)], 0.0035, M["clear rod"] if "clear rod" in M else M["white plastic"], seg=8, parent=p)
    z = z1 - (0.55 if not up else 0.80)
    tube("blind cord", [(x1 - 0.085, y - 0.028, z1 - 0.045), (x1 - 0.083, y - 0.033, z + 0.06)], 0.0009, M["white plastic"], seg=5, parent=p)
    lathe("blind tassel", [(0, 0), (0.006, 0.001), (0.0068, 0.018), (0.0030, 0.040), (0, 0.041)], M["white plastic"], 14, loc=(x1 - 0.083, y - 0.033, z + 0.022), parent=p)
    return p


# ---------------------------------------------------------------- the rucksack
def hooks(at, pitch=0.20):
    """A painted board with two steel hooks on the wall at x = at[0]; the jacket hangs on the first. Returns the jacket."""
    h = holder("coat hooks", at, -90)                                                # its x runs along the wall, to the right as one looks at it
    span("hook board", (-0.125, pitch + 0.125), (-0.018, 0.0), (-0.052, 0.040), M["skirting white"], 0.004, 3, h)
    for x in (0.0, pitch):
        rbox("hook plate", (0.020, 0.003, 0.054), (x, -0.0195, -0.008), M["bed steel"], 0.001, 2, parent=h)
        tube("hook", [(x, -0.020, -0.018), (x, -0.050, -0.030), (x, -0.066, -0.020), (x, -0.070, 0.006)], 0.0042, M["bed steel"], bend=0.014, parent=h, seg=12)
        tube("hook", [(x, -0.020, 0.004), (x, -0.058, 0.014), (x, -0.078, 0.032)], 0.0040, M["bed steel"], bend=0.016, parent=h, seg=12)
        for y, z in ((-0.070, 0.008), (-0.079, 0.034)):
            lathe("hook ball", [(0, -0.0070), (0.0045, -0.0055), (0.0070, 0.0), (0.0045, 0.0055), (0, 0.0070)], M["bed steel"], 18, parent=h, loc=(x, y, z))
        for z in (-0.028, 0.014):
            lathe("hook screw", [(0, 0.0012), (0.0026, 0.0010), (0.0032, 0), (0, 0)], M["chrome"], 12, parent=h, loc=(x, -0.021, z), rot=(math.pi / 2, 0, 0))
    import student_room_cloth as cloth
    g = cloth.jacket()
    o = mesh("jacket", g["V"].astype(float), g["F"].astype(int), M["jacket drill"], smooth=179, uv=g["uv"], parent=h)
    o.location = (0.0, -0.006, 0.012)
    o.modifiers.new("sub", "SUBSURF").render_levels = 1
    md = o.modifiers.new("thick", "SOLIDIFY")
    md.thickness, md.offset = 0.0018, 0.0
    return o


def rucksack(loc, rz, lean=10.0):
    """A plain day sack standing on its base, half full, one strap fallen forward. Its front looks to -y."""
    p = holder("rucksack", loc, rz)
    q = holder("rucksack lean", (0, 0, 0), 0, p)
    q.rotation_euler.x = math.radians(-lean)
    N = Noise(17)

    def sack(name, W, D, H, m, loc_, seed, n=72, rows=46, soft=1.0):
        rings = []
        for z in np.linspace(0, 1, rows):
            r = math.sin(math.pi * min(1.0, 0.5 + 0.5 * min(1.0, z / 0.10))) if z < 0 else 1.0
            a = 1.0 - 0.10 * (1 - min(1, z / 0.08)) ** 2 - 0.55 * max(0.0, (z - 0.80) / 0.20) ** 2.6         # a round head
            b = 1.0 - 0.14 * (1 - min(1, z / 0.08)) ** 2 - 0.62 * max(0.0, (z - 0.74) / 0.26) ** 2.2
            del r
            pts = []
            for x, y in round_rect(W * a, D * b, 0.42 * D * b, max(2, n // 4 - 1)):
                e = N.fbm(x * 7 + seed, z * 3.4 + y * 5, 4)
                sag = 0.016 * soft * math.sin(math.pi * z) * (1 if y < 0 else 0.2)
                pts.append((x * (1 + 0.05 * soft * e), y * (1 + 0.10 * soft * e) - sag - 0.055 * soft * max(0.0, z - 0.72), z * H - 0.012 * soft * (x / (W / 2)) ** 2 * max(0.0, z - 0.6)))
            rings.append(pts)
        return loft(name, rings, m, parent=q, loc=loc_, smooth=70)
    sack("sack", 0.295, 0.170, 0.455, M["rucksack cloth"], (0, 0, 0.004), 3)
    sack("pocket", 0.245, 0.085, 0.245, M["rucksack cloth"], (0, -0.088, 0.018), 9, soft=0.8)
    for sx in (-1, 1):
        sack("side pocket", 0.045, 0.115, 0.165, M["rucksack dark"], (sx * 0.146, 0.004, 0.012), 15 + sx, n=40, rows=24, soft=0.5)
    # zips: a dark tape with a raised line of teeth over the head of the sack and of the pocket
    for W, H, y0, top, r in ((0.262, 0.455, -0.060, 0.385, 0.0036), (0.206, 0.245, -0.128, 0.205, 0.0030)):
        pts = []
        for t in np.linspace(-1, 1, 23):
            a = t * math.pi / 2
            pts.append((W / 2 * math.sin(a) * 1.00, y0 - 0.006 * math.cos(a) - (0.012 if H > 0.3 else 0.004) * math.cos(a), top - 0.11 * (H / 0.455) * (1 - math.cos(a))))
        tube("zip", pts, r, M["zip"], seg=8, parent=q)
        x, y, z = pts[16]
        rbox("zip pull", (0.006, 0.0025, 0.030), (x, y - 0.006, z - 0.018), M["strap"], 0.001, 1, rot=(0.1, 0.25, 0), parent=q)
    # the handle, and two straps: one behind, one lying over the side
    tube("handle", [(-0.030, 0.070, 0.430), (-0.026, 0.078, 0.478), (0.0, 0.082, 0.492), (0.026, 0.078, 0.478), (0.030, 0.070, 0.430)], 0.0065, M["strap"], bend=0.02, seg=10, parent=q)
    for path in ([(0.085, 0.085, 0.420), (0.110, 0.125, 0.395), (0.155, 0.120, 0.28), (0.190, 0.060, 0.14), (0.205, -0.030, 0.045), (0.190, -0.105, 0.012), (0.130, -0.150, 0.008), (0.085, -0.165, 0.007)],
                 [(-0.085, 0.085, 0.420), (-0.105, 0.120, 0.390), (-0.120, 0.135, 0.24), (-0.110, 0.120, 0.10), (-0.100, 0.090, 0.03)]):
        from hospital_bay_kit import fillet
        P = fillet([np.array(a, float) for a in path], 0.05, 6)
        sec = [(-0.024, -0.004), (0.024, -0.004), (0.026, 0.0), (0.024, 0.004), (-0.024, 0.004), (-0.026, 0.0)]
        rings = []
        P = np.array(P)
        for i in range(len(P)):
            tg = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            tg /= np.linalg.norm(tg)
            side = np.cross(tg, (0.25, 0.9, 0.35))
            side /= np.linalg.norm(side)
            nn = np.cross(side, tg)
            w = 1.0 if i < len(P) * 0.62 else 0.52
            rings.append([tuple(P[i] + side * (a * w) + nn * b) for a, b in sec])
        loft("strap", rings, M["strap"], parent=q, smooth=40)
    return p


# ---------------------------------------------------------------- small things for the shelf
def mug(loc, rz=0.0, tea=True):
    g = holder("mug", loc, rz)
    lathe("mug", [(0, 0.0045), (0.026, 0.0040), (0.0295, 0.0), (0.0325, 0.0), (0.0360, 0.006), (0.0405, 0.020), (0.0415, 0.060), (0.0412, 0.0930), (0.0402, 0.0955), (0.0388, 0.0945), (0.0378, 0.0900), (0.0375, 0.060), (0.0362, 0.022), (0.031, 0.009), (0, 0.0075)], M["mug glaze"], 64, parent=g, smooth=60)
    if tea:
        lathe("tea", [(0, 0.0510), (0.0372, 0.0512), (0.0376, 0.0520)], M["tea"], 48, parent=g, smooth=80)
    tube("mug handle", [(0.0395, 0, 0.078), (0.062, 0, 0.080), (0.0735, 0, 0.060), (0.0700, 0, 0.036), (0.0400, 0, 0.022)], 0.0055, M["mug glaze"], bend=0.018, parent=g, seg=14)
    return g


def plant(loc, seed=5):
    """A small succulent in a plain pot."""
    p = holder("plant", loc)
    lathe("pot", [(0, 0), (0.030, 0), (0.033, 0.003), (0.041, 0.066), (0.0435, 0.067), (0.0440, 0.078), (0.0405, 0.079), (0.0390, 0.066), (0, 0.062)], M["pot"], 48, parent=p, smooth=40)
    lathe("earth", [(0, 0.071), (0.020, 0.069), (0.0392, 0.066)], M["soil"], 32, parent=p, smooth=60)
    rng = random.Random(seed)
    for ring, (n, L, up) in enumerate(((9, 0.062, 28), (8, 0.060, 48), (6, 0.052, 66), (4, 0.040, 80))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * ring) / n + rng.uniform(-.12, .12)
            e = math.radians(up + rng.uniform(-6, 6))
            l_ = L * rng.uniform(0.85, 1.12)
            rings = []
            for t in np.linspace(0, 1, 11):
                w = 0.0092 * (math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.8) * (1 - 0.35 * t) + 0.0004
                h = w * 0.42
                ee = e - 0.35 * t
                d, z = 0.006 + l_ * t * math.cos(ee), 0.068 + l_ * t * math.sin(ee)
                rings.append([(d - h * math.sin(ee) * math.sin(q), w * math.cos(q), z + h * math.cos(ee) * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 10, endpoint=False)])
            o = loft("leaf", rings, M["leaf"], parent=p, smooth=80)
            o.rotation_euler.z = a
    return p


def headphones(loc, rz=0.0):
    """Over-ear headphones lying on their side: band, two padded cups."""
    p = holder("headphones", loc, rz)
    for s in (-1, 1):
        c = holder("cup", (s * 0.071, 0.0, 0.0225), 0, p)
        c.rotation_euler = (math.radians(4 * s), math.radians(7 * s), 0)
        lathe("cup shell", [(0, 0.020), (0.022, 0.0195), (0.034, 0.014), (0.0385, 0.005), (0.0385, -0.003), (0, -0.003)], M["black plastic"], 44, parent=c, smooth=50)
        lathe("cup pad", [(0.016, -0.006), (0.022, -0.004), (0.036, -0.0035), (0.0405, -0.010), (0.0395, -0.018), (0.032, -0.0215), (0.023, -0.019), (0.018, -0.012), (0.016, -0.006)], M["foam black"], 44, parent=c, smooth=70)
        tube("yoke", [(s * 0.000, 0.040, 0.0225), (s * 0.006, 0.062, 0.0225), (s * 0.002, 0.082, 0.021)], 0.0042, M["chrome"], parent=p, loc=(s * 0.071, 0, 0), seg=10)
    pts = [(0.073 * math.cos(a), 0.080 + 0.088 * math.sin(a), 0.0205) for a in np.linspace(0, math.pi, 25)]
    from hospital_bay_kit import frames
    sec = [(-0.0035, -0.0125), (0.0035, -0.0125), (0.0050, 0.0), (0.0035, 0.0125), (-0.0035, 0.0125), (-0.0050, 0.0)]
    rings = []
    for x, y, z in pts:
        r = np.array([x, y - 0.080, 0.0])
        r /= np.linalg.norm(r)
        rings.append([(x + r[0] * a, y + r[1] * a, z + b) for a, b in sec])
    loft("band", rings, M["foam black"], parent=p, smooth=50)
    del frames
    return p


def jar(loc):
    """A screw-top jar with coins and keys' worth of nothing in it."""
    p = holder("jar", loc)
    lathe("jar glass", [(0, 0.0), (0.030, 0.0), (0.034, 0.004), (0.0345, 0.078), (0.029, 0.088), (0.029, 0.098), (0.0268, 0.098), (0.0268, 0.088), (0.0320, 0.077), (0.0315, 0.006), (0, 0.005)], M["jar glass"], 56, parent=p, smooth=50)
    lathe("jar lid", [(0, 0.1018), (0.026, 0.1018), (0.0312, 0.0993), (0.0318, 0.0885), (0.0300, 0.0885), (0.0300, 0.0974), (0, 0.0981)], M["jar lid"], 56, parent=p, smooth=35)
    rng = random.Random(8)
    for k in range(34):
        c = lathe("coin", [(0, 0), (0.0100, 0), (0.0105, 0.0006), (0.0100, 0.0014), (0, 0.0014)], M["chrome"] if k % 3 else M["copper"], 20, parent=p, smooth=30)
        r, a = 0.019 * math.sqrt(rng.random()), rng.uniform(0, 6.28)
        c.location = (r * math.cos(a), r * math.sin(a), 0.0062 + 0.0011 * k)
        c.rotation_euler = (rng.uniform(-.35, .35), rng.uniform(-.35, .35), 0)
    return p


__all__ = ["build_mats", "easy_chair", "slats", "rucksack", "mug", "plant", "headphones", "jar", "CHAIR", "wood", "upholstery", "canvas"]
del grid, smooth, sweep, cloth
