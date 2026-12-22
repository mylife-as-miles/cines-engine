"""The lake_town neighbourhood: a few quiet residential blocks of a small Utah town under the range (generic: no real
street, house, sign or number; no lake in any frame).

World: x east, y north, z up, metres; the walks and lawns stand at about z = 0, the streets 0.15 lower. The family house
(lake_town_house.py) faces south on the corner lot of the home block. The front street runs west along y = -17.2 toward
the canyon; a side street crosses it at x = -13.9. Blocks repeat every 105 m by 78 m out to the foot of the range.

build_near()  the home lot: drive, walks, lawn, beds, fence, kerbs, the streets beside it
build_town(reach)  the neighbours' houses, trees, poles and lamps on the blocks around, and the streets between
build_range()  the range and the canyon mouth, west of town (a height field worn by running water)
"""
import math

import bpy  # noqa: F401
import numpy as np

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt
from lake_town_geo import Buf, Frame

M = mt.M

BX, BY = 105.0, 78.0                     # block pitch
SX, SY = -13.9, -17.2                    # street centre lines (one of each)
HW = 4.0                                 # half width of a street, kerb to kerb
RK = 4.5                                 # kerb radius at the corners
WALK_P = ((9.35, -10.2), (9.25, -7.4), (5.5, -7.3), (5.5, -3.74))
WALK_W = 1.28


# ---------------------------------------------------------------- the ground
def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def gz(x, y):
    """Lawn height on the home lot: level at the front walk, 0.10 up at the house, slightly uneven."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    k = smooth((y + 10.2) / 6.0)
    n = 0.018 * np.sin(x * 0.9 + 1.0) * np.sin(y * 1.1 + 0.4) + 0.012 * np.sin(x * 2.1 - y * 1.7)
    return 0.004 + 0.096 * k + n * smooth((y + 10.3) / 0.8)


def bez(P, t):
    P = np.asarray(P, float)
    t = np.asarray(t, float)[..., None]
    return (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]


_WALK = bez(WALK_P, np.linspace(0, 1, 90))


def walk_dist(x, y):
    return np.min(np.hypot(_WALK[:, 0] - x, _WALK[:, 1] - y))


def on_lawn(x, y):
    """True where the home lot grows grass (not on the drive, walk, beds or paving)."""
    if x < -8.42 or x > 87.0 or y < -13.04 or y > 40:
        return False
    e = 0.016 * math.sin(x * 9.0 + y * 7.0)
    if y < -11.60 + e:                                        # the planting strip
        return not (-7.35 < x < 0.45)
    if y < -10.20 - e:
        return False
    if -6.26 - e < x < -0.64 + e and y < 1.0:
        return False
    if walk_dist(x, y) < WALK_W / 2 + e:
        return False
    if y > -3.62 and -0.55 < x < 10.95:
        return False
    if -6.8 < x < 10.6 and y > -2.9:
        return False
    return True


def rrect(x0, x1, y0, y1, r, step=0.7):
    """A rounded rectangle as a closed list of points, counter-clockwise from its south side."""
    P = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        arc = [(cx + r * math.cos(math.radians(a0 + 90 * t)), cy + r * math.sin(math.radians(a0 + 90 * t))) for t in np.linspace(0, 1, 10)]
        if P:
            q, p = np.array(P[-1]), np.array(arc[0])
            n = max(1, int(np.linalg.norm(p - q) / step))
            P += [tuple(q + (p - q) * k / n) for k in range(1, n)]
        P += arc
    q, p = np.array(P[-1]), np.array(P[0])
    n = max(1, int(np.linalg.norm(p - q) / step))
    P += [tuple(q + (p - q) * k / n) for k in range(1, n)]
    return np.array(P)


def loop(name, x0, x1, y0, y1, rows, m, step=0.7, zfun=None):
    """A band round a block: rows [(inset, z), ...] of the same rounded rectangle, joined."""
    base = rrect(x0, x1, y0, y1, RK, step)
    t = np.roll(base, -1, 0) - np.roll(base, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)                       # into the block
    V = []
    for ins, z in rows:
        p = base + nrm * ins
        zz = np.full(len(p), z) if zfun is None else np.array([zfun(a[0], a[1], z) for a in p])
        V.append(np.column_stack([p, zz]))
    k = len(base)
    V = np.concatenate(V)
    F = []
    for r in range(len(rows) - 1):
        for i in range(k):
            j = (i + 1) % k
            F.append((r * k + i, r * k + j, (r + 1) * k + j, (r + 1) * k + i))
    return g.obj(name, g.fast_mesh(name, V, F, m, tone=np.full(len(V), 0.4), smooth=False))


def plate(name, x0, x1, y0, y1, z, m, step=40.0):
    P = rrect(x0, x1, y0, y1, RK, step)
    return g.obj(name, g.fast_mesh(name, np.column_stack([P, np.full(len(P), z)]), [tuple(range(len(P)))], m, uv=P))


def kerb_z(x, y, z):
    """The kerb dips where the drive meets the street."""
    if y < -12.0 and z > -0.13:
        k = float(smooth((abs(x + 3.45) - 3.25) / 0.7))
        return -0.115 + (z + 0.115) * k if z > -0.115 else z
    return z


def walk_slabs(buf, x0, x1, y0, y1, along="x", step=1.52, z=0.012):
    a0, a1 = (x0, x1) if along == "x" else (y0, y1)
    n = max(1, int(round((a1 - a0) / step)))
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n + 0.005, a0 + (a1 - a0) * (i + 1) / n - 0.005
        t = buf.rs.normal(0, 0.0022, 2)
        A, B = ((a, y0, -0.12), (b, y1, z + t[0])) if along == "x" else ((x0, a, -0.12), (x1, b, z + t[0]))
        buf.box(A, B, twist=(t[1] * 0.6, t[0] * 0.6, 0))


def build_near(lawn_reach=22.0):
    """The home block's paving, lawn and dressing (the parts that the porch and driveway cameras stand among)."""
    x0, x1, y0, y1 = SX + HW, SX + BX - HW, SY + HW, SY + BY - HW
    sl = Buf(51)
    walk_slabs(sl, -6.95 + 0.0, 0.05, -11.6, -10.2, step=1.75, z=0.012)
    walk_slabs(sl, 0.05, x1 - 1.6, -11.6, -10.2, z=0.012)
    walk_slabs(sl, x0 + 1.45, -6.95, -11.6, -10.2, z=0.012)
    walk_slabs(sl, x0 + 0.155, x0 + 1.45, -11.6, 40.0, along="y", z=0.012)
    # the front walk: slabs along a curve
    t = np.linspace(0, 1, 400)
    C = bez(WALK_P, t)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    n = int(round(s[-1] / 1.05))

    def at(d):
        p = np.array([np.interp(d, s, C[:, 0]), np.interp(d, s, C[:, 1])])
        q = np.array([np.interp(d + 0.02, s, C[:, 0]), np.interp(d + 0.02, s, C[:, 1])]) - np.array([np.interp(d - 0.02, s, C[:, 0]), np.interp(d - 0.02, s, C[:, 1])])
        q /= np.linalg.norm(q)
        return p, np.array([q[1], -q[0]])
    for i in range(n):
        d0, d1 = s[-1] * i / n + 0.006, s[-1] * (i + 1) / n - 0.006
        top, ring = [], []
        for d in np.linspace(d0, d1, 6):
            p, nr = at(d)
            ring.append((p - nr * WALK_W / 2, p + nr * WALK_W / 2))
        poly = [r[0] for r in ring] + [r[1] for r in ring[::-1]]
        lift = 0.022 + sl.rs.normal(0, 0.0025)
        V = [(p[0], p[1], float(gz(ring[2][0][0] * 0 + p[0], p[1])) * 0 + 0.004 + 0.096 * float(smooth((p[1] + 10.2) / 6.0)) + lift) for p in poly]
        k = len(V)
        V += [(a, b, c - 0.12) for a, b, c in V]
        sl.add(V, [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)])
    sl.obj("home_walks", M["walk"], bevel=0.007)
    # the drive: two lanes of slabs from the garage to the walk, then the apron to the gutter
    dr = Buf(52)
    ys = np.linspace(0.92, -10.2, 5)
    for i in range(4):
        for a, b in ((-6.2, -3.46), (-3.44, -0.7)):
            za, zb = 0.118 + (0.014 - 0.118) * i / 4, 0.118 + (0.014 - 0.118) * (i + 1) / 4
            j = dr.rs.normal(0, 0.0028)
            hi, lo = ys[i] - 0.006, ys[i + 1] + 0.006
            P = [(a, lo, zb - 0.14), (b, lo, zb - 0.14), (b, hi, za - 0.14), (a, hi, za - 0.14), (a, lo, zb + j), (b, lo, zb + j), (b, hi, za + j), (a, hi, za + j)]
            dr.add(P, g._BOX_F)
    for a, b, a2, b2 in ((-6.45, -3.46, -7.25, -3.46), (-3.44, -0.45, -3.44, 0.35)):
        P = [(a2, -13.22, -0.30), (b2, -13.22, -0.30), (b, -11.61, -0.12), (a, -11.61, -0.12), (a2, -13.22, -0.118), (b2, -13.22, -0.118), (b, -11.61, 0.012), (a, -11.61, 0.012)]
        dr.add(P, g._BOX_F)
    dr.obj("home_drive", M["drive"], bevel=0.008)
    # ---------------- soil, beds, edging
    for nm, a, b, c in (("w", x0 + 1.45, -6.2, -10.2), ("e", -0.7, 19.2, -10.2), ("n", -6.2, -0.7, 0.92)):      # none under the drive
        g.grid(f"home_lot_{nm}", a, b, c, 9.0, 0.3, lambda X, Y: gz(X, Y) - 0.012, M["soil"])
    bed = Buf(53)
    for a, b in ((-0.15, 4.16), (6.86, 10.62)):
        g.grid(f"bed{a}", a, b, -3.62, -2.78, 0.12,
               lambda X, Y: 0.115 + 0.025 * np.sin(X * 5.0) * np.sin(Y * 7.0) + 0.03 * np.sin(np.pi * (Y + 3.62) / 0.84), M["mulch"])
        x = a
        while x < b - 0.05:                                   # a soldier course of bricks along its edge
            bed.box((x, -3.72, 0.0), (x + 0.092, -3.62, 0.152 + bed.rs.normal(0, 0.004)), twist=(bed.rs.normal(0, 0.03), 0, bed.rs.normal(0, 0.04)))
            x += 0.104
    bed.obj("bed_edging", M["brick"], bevel=0.005)
    # ---------------- shrubs and perennials in the beds
    big = [g.shrub_mesh(f"shrub{k}", 0.42, 0.62, M["leaf_shrub"], 20 + k, n=3000, leaf=0.042, lumps=6) for k in range(2)]
    hyd = [g.shrub_mesh(f"bloom{k}", 0.44, 0.58, M["leaf_shrub"], 30 + k, n=1500, leaf=0.085, lumps=6, bloom=(M[("bloom_blue", "bloom_white")[k]], 19, 0.085)) for k in range(2)]
    for k, (x, y, me, s) in enumerate(((0.32, -3.16, big[0], 1.0), (1.22, -3.22, hyd[0], 0.95), (2.10, -3.18, big[1], 0.86), (2.98, -3.24, hyd[1], 0.90), (3.72, -3.22, big[0], 0.72),
                                       (7.22, -3.24, big[1], 0.70), (8.02, -3.20, hyd[0], 0.92), (8.92, -3.18, big[0], 0.95), (9.78, -3.22, hyd[1], 0.98), (10.45, -3.16, big[1], 0.80))):
        g.instance(f"bed_plant{k}", me, (x, y, 0.12), rot_z=k * 2.1, scale=s)
    for k, (x, y, s) in enumerate(((-7.35, -0.4, 1.25), (-7.45, 1.3, 1.45), (-7.4, 3.1, 1.3), (11.5, -0.5, 1.3), (11.6, 1.2, 1.5))):
        g.instance(f"side_plant{k}", big[k % 2], (x, y, 0.08), rot_z=k * 1.7, scale=s)
    # ---------------- the lawn: whole patches where there is only grass, single blades along every edge
    size = 0.7
    pats = [g.grass_mesh(f"lawn_patch{k}", 70 + k, size, 2300, (0.034, 0.088), M["blade"]) for k in range(5)]
    rs = np.random.RandomState(9)
    EV, k = [], 0
    for x in np.arange(-8.4, 19.0, size):
        for y in np.concatenate([np.arange(-13.04, -11.6, 0.72), np.arange(-10.2, 5.0, size)]):
            cx, cy = x + size / 2, y + size / 2
            if y > -3 and not (x > 10.6 or x < -6.6):
                continue
            c = [on_lawn(x + a * size, y + b * size) for a in (0, 0.25, 0.5, 0.75, 1) for b in (0, 0.25, 0.5, 0.75, 1)]
            if not any(c):
                continue
            if all(c):
                q = rs.randint(4)
                ob = g.put(bpy.data.objects.new(f"lawn{k}", pats[rs.randint(5)]))
                ob.rotation_euler = (0, 0, q * math.pi / 2)
                off = np.array([(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)][q]) * size
                ob.location = (cx + off[0], cy + off[1], float(gz(cx, cy)) - 0.012 if y > -10.3 else 0.0)
                ob.scale = (1, 1, rs.uniform(0.85, 1.2))
                k += 1
            else:
                p = np.column_stack([rs.uniform(x, x + size, 2300), rs.uniform(y, y + size, 2300)])
                EV.append(p[[on_lawn(a, b) for a, b in p]])
    P = np.concatenate(EV)
    blades("lawn_edges", P, rs)
    print(f"LAKE_TOWN lawn: {k} patches, {len(P)} edge blades", flush=True)
    # clover heads and a few blown leaves
    lit = []
    for _ in range(420):
        x, y = rs.uniform(-8, 14), rs.uniform(-12.9, -3.9)
        z = float(gz(x, y)) + 0.055 if on_lawn(x, y) else (0.03 + float(0.096 * smooth((y + 10.2) / 6.0)))
        if -6.4 < x < -0.5 and rs.uniform() < 0.6:
            continue
        lit.append((x, y, z))
    lit = np.array(lit)
    D = g._unit(np.column_stack([rs.normal(0, 1, len(lit)), rs.normal(0, 1, len(lit)), rs.uniform(0.0, 0.25, len(lit))]))
    g.obj("blown_leaves", g.leaves_obj("blown_leaves", lit, D, rs.uniform(0.045, 0.085, len(lit)), M["blade_dry"], 12, droop=0.05))
    # ---------------- a board fence from the house's east side
    fn = Buf(54)
    x = 10.75
    while x < 19.1:
        h = 1.78 + fn.rs.normal(0, 0.008)
        fn.box((x, 3.2, 0.10), (x + 0.138, 3.222, h), twist=(0, fn.rs.normal(0, 0.004), 0))
        x += 0.145
    for z in (0.45, 1.45):
        fn.box((10.75, 3.222, z), (19.1, 3.26, z + 0.09))
    y = 3.2
    while y > -9.0 and False:
        y -= 0.145
    x = 10.8
    while x < 19.2:
        fn.box((x, 3.222, 0.0), (x + 0.09, 3.312, 1.86))
        x += 2.4
    fn.obj("yard_fence", M["fence"], bevel=0.003)


def blades(name, P, rs, hgt=(0.034, 0.088), blade=0.0032, m=None):
    n = len(P)
    a = rs.uniform(0, 6.283, n)
    h = rs.uniform(*hgt, n)
    ln = rs.uniform(0.08, 0.6, n) * h
    dx, dy = np.cos(a), np.sin(a)
    px, py = -dy * blade, dx * blade
    x, y = P[:, 0], P[:, 1]
    z = np.where(y > -10.3, gz(x, y) - 0.012, 0.0)
    V = np.stack([np.stack([x - px, y - py, z], 1), np.stack([x + px, y + py, z], 1),
                  np.stack([x + dx * ln * 0.35 + px * 0.85, y + dy * ln * 0.35 + py * 0.85, z + h * 0.6], 1), np.stack([x + dx * ln * 0.35 - px * 0.85, y + dy * ln * 0.35 - py * 0.85, z + h * 0.6], 1),
                  np.stack([x + dx * ln + px * 0.15, y + dy * ln + py * 0.15, z + h], 1), np.stack([x + dx * ln - px * 0.15, y + dy * ln - py * 0.15, z + h], 1)], 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 6
    F = np.concatenate([b + np.array([[0, 1, 2, 3]]), b + np.array([[3, 2, 4, 5]])])
    me = g.fast_mesh(name, V, F, m or M["blade"], tone=np.repeat(rs.uniform(0, 1, n), 6))
    at = me.attributes.new("root", "FLOAT", "POINT")
    at.data.foreach_set("value", np.tile(np.array([1, 1, 0.35, 0.35, 0, 0], np.float32), n))
    return g.obj(name, me)


# ---------------------------------------------------------------- streets and blocks
def build_streets(i0, i1, j0, j1, river=None, bridges=(), far_step=40.0):
    """Blocks i (east) and j (north), 0,0 the home block: kerbs, gutters, walks, ground; the streets between them."""
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            if j == river:
                continue
            x0, x1 = SX + HW + i * BX, SX + (i + 1) * BX - HW
            y0, y1 = SY + HW + j * BY, SY + (j + 1) * BY - HW
            near = (i, j) in ((0, 0), (0, -1), (-1, 0), (-1, -1))
            st = 0.35 if (i, j) == (0, 0) else (0.8 if near else 6.0)
            zf = kerb_z if (i, j) == (0, 0) else None
            loop(f"kerb{i}_{j}", x0, x1, y0, y1, ((-0.45, -0.150), (-0.012, -0.150), (0.0, -0.140), (0.012, -0.012), (0.030, 0.0), (0.150, 0.004), (0.155, -0.05)),
                 M["kerb"], step=st, zfun=zf)
            plate(f"block{i}_{j}", x0 + 0.13, x1 - 0.13, y0 + 0.13, y1 - 0.13, -0.004 if near else -0.002, M["soil"] if near else M["field"], far_step)
            if (i, j) != (0, 0):
                # the walk round the block, one strip back from the kerb
                loop(f"walk{i}_{j}", x0, x1, y0, y1, ((1.55, 0.0), (1.56, 0.012), (2.95, 0.012), (2.96, 0.0)), M["kerb"], step=1.5 if near else 8.0)
    xw, xe = SX + i0 * BX - 4, SX + (i1 + 1) * BX + 4
    ys_, yn = SY + j0 * BY - 4, SY + (j1 + 1) * BY + 4
    v = np.linspace(-HW + 0.44, HW - 0.44, 9)
    for j in range(j0, j1 + 2):
        y = SY + j * BY
        near = j in (0, 1)
        xs = np.arange(xw, xe + 0.1, 3.0 if near else far_step)
        g.ribbon(f"street_ew{j}", [(float(a), y) for a in xs], v, lambda a, b: -0.148, M["asphalt"] if near else M["asphalt_far"], crown=0.075, hw=HW)
    for i in range(i0, i1 + 2):
        x = SX + i * BX
        near = i in (0,)
        parts = [(ys_, yn)] if river is None or i in bridges else [(ys_, SY + river * BY + HW), (SY + (river + 1) * BY - HW, yn)]
        for q, (ya, yb) in enumerate(parts):
            ys = np.append(np.arange(ya, yb - 1.0, 3.0 if near else far_step), yb)
            g.ribbon(f"street_ns{i}_{q}", [(x, float(b)) for b in ys], v, lambda a, b: -0.151, M["asphalt"] if near else M["asphalt_far"], crown=0.075, hw=HW)


# ---------------------------------------------------------------- the neighbours' houses
NM = ("nsiding", "ntrim", "nroof", "glass", "ndoor", "foundation", "window_dim", "gdoor", "floor", "nbrick")


def cottage(seed, detail=True, dim=False):
    """A generic house facing -y, its front wall on y = 0, centred on x = 0. -> dict(mesh, lamp, size)"""
    rs = np.random.RandomState(1000 + seed)
    b = Buf(seed)
    kind = seed % 5
    w = [11.0, 9.4, 12.5, 10.2, 8.8][kind]
    d = [8.2, 9.0, 8.0, 9.5, 10.5][kind]
    hgt = [2.85, 5.45, 2.8, 3.3, 2.9][kind]
    sl = [0.50, 0.55, 0.42, 0.72, 0.78][kind]
    ridge = ["x", "x", "x", "x", "y"][kind]
    F0 = 0.42
    ze = F0 + hgt
    x0, x1 = -w / 2, w / 2
    b.box((x0, 0.0, 0.3), (x1, d, ze), 0, tone=0.5)
    b.box((x0 - 0.03, -0.03, -0.2), (x1 + 0.03, d + 0.03, F0 - 0.05), 5, tone=0.5)

    def gable(x0, x1, y0, y1, ze, sl, ridge, ov=0.42, th=0.15):
        """gable walls and two roof slabs; returns the ridge height"""
        if ridge == "x":
            mid, half = (y0 + y1) / 2, (y1 - y0) / 2
            zr = ze + half * sl
            b.add([(x0, y0, ze), (x0, y1, ze), (x0, mid, zr), (x1, y0, ze), (x1, y1, ze), (x1, mid, zr)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3)], 0, 0.5)
            for sg in (-1, 1):
                lo = mid + sg * (half + ov)
                z = ze - ov * sl + 0.05
                P = [(x0 - ov * 0.8, lo, z), (x1 + ov * 0.8, lo, z), (x1 + ov * 0.8, mid, zr + 0.05), (x0 - ov * 0.8, mid, zr + 0.05)]
                b.add(P + [(a, c, e + th) for a, c, e in P], g._BOX_F, 2, 0.5)
                b.box((x0 - ov * 0.8, lo - 0.02, z - 0.10), (x1 + ov * 0.8, lo + 0.02, z + th - 0.01), 1)
            for xe in (x0 - ov * 0.8, x1 + ov * 0.8):
                for sg in (-1, 1):
                    b.beam((xe, mid + sg * (half + ov), ze - ov * sl + 0.06), (xe, mid, zr + 0.06), 0.045, 0.22, 1)
        else:
            mid, half = (x0 + x1) / 2, (x1 - x0) / 2
            zr = ze + half * sl
            b.add([(x0, y0, ze), (x1, y0, ze), (mid, y0, zr), (x0, y1, ze), (x1, y1, ze), (mid, y1, zr)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1)], 0, 0.5)
            for sg in (-1, 1):
                lo = mid + sg * (half + ov)
                z = ze - ov * sl + 0.05
                P = [(lo, y0 - ov * 0.8, z), (lo, y1 + ov * 0.8, z), (mid, y1 + ov * 0.8, zr + 0.05), (mid, y0 - ov * 0.8, zr + 0.05)]
                b.add(P + [(a, c, e + th) for a, c, e in P], g._BOX_F, 2, 0.5)
                b.box((lo - 0.02, y0 - ov * 0.8, z - 0.10), (lo + 0.02, y1 + ov * 0.8, z + th - 0.01), 1)
            for ye in (y0 - ov * 0.8, y1 + ov * 0.8):
                for sg in (-1, 1):
                    b.beam((mid + sg * (half + ov), ye, ze - ov * sl + 0.06), (mid, ye, zr + 0.06), 0.045, 0.22, 1)
        return zr

    def win(fr, u, z, ww, hh, lit=False):
        b.box((u - ww / 2, -0.03, z), (u + ww / 2, 0.006, z + hh), 6 if lit else 3, fr, 0.5)
        for A, B in (((u - ww / 2 - 0.10, 0, z - 0.02), (u - ww / 2, 0.045, z + hh)), ((u + ww / 2, 0, z - 0.02), (u + ww / 2 + 0.10, 0.045, z + hh)),
                     ((u - ww / 2 - 0.13, 0, z + hh), (u + ww / 2 + 0.13, 0.06, z + hh + 0.13)), ((u - ww / 2 - 0.13, 0, z - 0.08), (u + ww / 2 + 0.13, 0.09, z - 0.02)),
                     ((u - ww / 2, 0, z + hh * 0.5 - 0.025), (u + ww / 2, 0.022, z + hh * 0.5 + 0.025))):
            b.box(A, B, 1, fr)
        if ww > 1.2:
            b.box((u - 0.04, 0, z), (u + 0.04, 0.03, z + hh), 1, fr)
    FR = Frame((0, 0, 0), (1, 0, 0), (0, -1, 0))
    zr = gable(x0, x1, 0.0, d, ze, sl, ridge)
    # door, porch
    dx = x0 + w * [0.34, 0.5, 0.62, 0.3, 0.5][kind]
    b.box((dx - 0.46, -0.03, F0), (dx + 0.46, 0.012, F0 + 2.05), 4, FR, 0.5)
    for A, B in (((dx - 0.58, 0, F0), (dx - 0.46, 0.05, F0 + 2.05)), ((dx + 0.46, 0, F0), (dx + 0.58, 0.05, F0 + 2.05)), ((dx - 0.62, 0, F0 + 2.05), (dx + 0.62, 0.06, F0 + 2.2))):
        b.box(A, B, 1, FR)
    full = kind in (1, 3)
    pa, pb = (x0, x1) if full else (dx - 1.5, dx + 1.5)
    pd = 2.1 if full else 1.6
    b.box((pa, -pd, F0 - 0.16), (pb, 0, F0 - 0.02), 8, tone=0.5)
    b.box((pa, -pd - 0.02, F0 - 0.30), (pb, -pd + 0.02, F0 - 0.05), 1)
    b.box((pa + 0.1, -pd + 0.1, -0.1), (pb - 0.1, 0, F0 - 0.16), 5)
    n = 4 if full else 2
    for k in range(n):
        x = pa + 0.1 + (pb - pa - 0.2) * k / (n - 1)
        b.box((x - 0.075, -pd + 0.03, F0), (x + 0.075, -pd + 0.18, F0 + 2.32), 1)
    b.box((pa, -pd + 0.02, F0 + 2.32), (pb, -pd + 0.19, F0 + 2.54), 1)
    zt = min(ze + 0.15, F0 + 3.0) if hgt < 4 else F0 + 3.05
    P = [(pa - 0.25, -pd - 0.3, F0 + 2.50), (pb + 0.25, -pd - 0.3, F0 + 2.50), (pb + 0.25, 0.1, zt), (pa - 0.25, 0.1, zt)]
    b.add(P + [(p, q, z + 0.13) for p, q, z in P], g._BOX_F, 2, 0.5)
    b.box((pa - 0.25, -pd - 0.33, F0 + 2.44), (pb + 0.25, -pd - 0.29, F0 + 2.64), 1)
    for k in range(3):
        b.box((dx - 0.75, -pd - 0.3 * (k + 1), -0.1), (dx + 0.75, -pd - 0.3 * k, F0 - 0.02 - 0.13 * (k + 1)), 5)
    # windows
    lit = rs.randint(3) if dim else -1
    for k, u in enumerate((x0 + w * 0.13, x0 + w * 0.8, x0 + w * 0.66 if kind != 2 else x0 + w * 0.36)):
        if abs(u - dx) > 1.25:
            win(FR, u, F0 + 0.85, 1.5 if k == 1 else 0.95, 1.35, lit == k)
    if kind == 1:
        for k, u in enumerate((x0 + w * 0.16, x0 + w * 0.5, x0 + w * 0.84)):
            win(FR, u, F0 + 3.65, 0.95, 1.25, lit == 2 and k == 0)
    if kind == 4:
        win(FR, 0.0, F0 + 3.4, 1.0, 1.2)
    if kind == 3:                                             # a shed dormer
        zb = ze + 1.2 * sl
        b.box((-1.7, 1.2, zb - 0.3), (1.7, 4.4, zb + 1.35), 0, tone=0.5)
        P = [(-2.0, 0.85, zb + 1.30), (2.0, 0.85, zb + 1.30), (2.0, d / 2, zr + 0.1), (-2.0, d / 2, zr + 0.1)]
        b.add(P + [(p, q, z + 0.12) for p, q, z in P], g._BOX_F, 2, 0.5)
        f2 = Frame((0, 1.2, 0), (1, 0, 0), (0, -1, 0))
        win(f2, -0.8, zb + 0.15, 0.8, 0.95)
        win(f2, 0.8, zb + 0.15, 0.8, 0.95)
    for xw, sx in ((x1, 1), (x0, -1)):
        fr = Frame((xw, 0, 0), (0, 1, 0), (sx, 0, 0))
        for u in (d * 0.28, d * 0.7):
            win(fr, u, F0 + 0.9, 0.9, 1.25)
        for ye in (0.0, d):
            b.box((xw - 0.06 if sx < 0 else xw - 0.06, ye - 0.035, 0.3), (xw + 0.06, ye + 0.035, ze), 1)
    # a chimney or vents
    cx = x0 + w * 0.76
    if kind != 2:
        b.box((cx - 0.32, d * 0.62, ze), (cx + 0.32, d * 0.62 + 0.62, zr + 0.85), 9, tone=0.5)
        b.box((cx - 0.38, d * 0.62 - 0.06, zr + 0.85), (cx + 0.38, d * 0.62 + 0.68, zr + 0.95), 5)
    b.cyl((x0 + w * 0.3, d * 0.6, ze + 0.3), (x0 + w * 0.3, d * 0.6, zr + 0.35), 0.05, m=5, n=8)
    # a garage on one side
    side = [1, -1, 1, 0, -1][kind]
    gw = 0.0
    if side:
        gw = 5.9 if kind != 1 else 4.0
        a, c = (x1, x1 + gw) if side > 0 else (x0 - gw, x0)
        b.box((a, 0.8, -0.1), (c, 7.2, 2.75), 0, tone=0.5)
        gable(a, c, 0.8, 7.2, 2.75, 0.45, "y" if kind != 0 else "x")
        f2 = Frame((0, 0.8, 0), (1, 0, 0), (0, -1, 0))
        b.box((a + 0.5, -0.03, 0.02), (c - 0.5, 0.015, 2.2), 7, f2, 0.5)
        for r in range(1, 4):
            b.box((a + 0.5, 0.0, 0.55 * r - 0.012), (c - 0.5, 0.020, 0.55 * r + 0.012), 5, f2)
        for A, B in (((a + 0.38, 0, 0), (a + 0.5, 0.05, 2.2)), ((c - 0.5, 0, 0), (c - 0.38, 0.05, 2.2)), ((a + 0.34, 0, 2.2), (c - 0.34, 0.06, 2.36))):
            b.box(A, B, 1, f2)
    ob = b.obj(f"cottage{seed}", [M[f"{n_}{seed % 4}"] if n_ in ("nsiding", "nroof") else M[f"ndoor{seed % 3}"] if n_ == "ndoor" else M[n_] for n_ in NM])
    me = ob.data
    bpy.data.objects.remove(ob)
    return dict(mesh=me, lamp=(dx + 0.78, -0.16, F0 + 1.75), side=side, gw=gw, w=w, d=d, x0=x0, x1=x1)


def lamp_spot(name, p, rot, power, near=True):
    """A neighbour's porch lamp: a small cold globe; near ones light their porch, far ones only show."""
    c, s = math.cos(rot), math.sin(rot)

    def W(q):
        return (p[0] + q[0] * c - q[1] * s, p[1] + q[0] * s + q[1] * c, q[2])
    return W


# ---------------------------------------------------------------- poles, lamps, wires
def pole(name, x, y, h, m=None):
    b = Buf()
    b.cyl((x, y, -0.6), (x, y, h), 0.145, 0.105, n=14)
    b.beam((x - 1.15, y, h - 0.42), (x + 1.15, y, h - 0.42), 0.09, 0.11)
    b.beam((x - 0.55, y + 0.06, h - 0.45), (x, y + 0.06, h - 0.95), 0.03, 0.03)
    b.beam((x + 0.55, y + 0.06, h - 0.45), (x, y + 0.06, h - 0.95), 0.03, 0.03)
    b.obj(name, M["pole"], smooth=True)
    pts = []
    for dx in (-1.05, 0.0, 1.05):
        z = h - 0.36 if dx else h
        g.tube(f"{name}_ins{dx}", (x + dx, y, z), (x + dx, y, z + 0.17), 0.045, M["insulator"], verts=10, r2=0.03)
        pts.append((x + dx, y, z + 0.18))
    pts.append((x, y - 0.14, h - 2.0))
    return pts


def street_lamp(name, x, y, aim, h=7.6, power=2900.0):
    """A plain galvanised standard with a flat LED head over the street."""
    b = Buf()
    b.cyl((x, y, -0.2), (x, y, 0.35), 0.13, 0.12, n=18)
    b.cyl((x, y, 0.3), (x, y, h - 0.5), 0.078, 0.052, n=16)
    b.obj(f"{name}_mast", M["galv"], smooth=True)
    d = np.array((*aim, 0.0))
    d /= np.linalg.norm(d)
    top = np.array((x, y, h - 0.55))
    arm = [top + d * 1.55 * t + np.array((0, 0, 0.62 * math.sin(t * math.pi / 2))) for t in np.linspace(0, 1, 12)]
    g.curve(f"{name}_arm", arm, 0.032, M["galv"])
    e = arm[-1]
    ang = math.atan2(d[1], d[0])
    head = sk.box(f"{name}_head", (0.62, 0.26, 0.085), tuple(e + d * 0.25), M["lamp_body"], bevel=0.03, rot=(0, 0, ang))
    lens = sk.box(f"{name}_lens", (0.42, 0.19, 0.012), tuple(e + d * 0.29 - np.array((0, 0, 0.046))), M["lens"], rot=(0, 0, ang))
    p = tuple(e + d * 0.29 - np.array((0, 0, 0.09)))
    g.light(f"{name}_light", "SPOT", p, power, mt.STREET, "street", size=0.12, spot=152, blend=0.55, falloff=14.0)
    g.halo(f"{name}_halo", p, 0.62, M["halo"])
    return p


# ---------------------------------------------------------------- trees
def tree_kit(kind="all"):
    """Meshes shared by every tree in town."""
    T = []
    for k, (h, sp, kids, tw) in enumerate(((9.0, 0.40, (10, 8, 7), 46), (11.5, 0.36, (12, 8, 7), 46), (7.0, 0.44, (9, 7, 7), 44))):
        T.append((h,) + g.tree_meshes(f"tree{k}", 300 + k, height=h, spread=sp, trunk=0.019 * h, m_wood=M["bark"], m_leaf=M["leaf"], leaf=0.125, per_twig=tw, kids=kids))
    S = []
    for k, h in enumerate((9.0, 12.5)):
        S.append((h,) + g.spruce_mesh(f"spruce{k}", 400 + k, h, M["bark"], M["needle"]))
    return T, S


def plant(name, t, x, y, s=1.0, r=0.0, z=0.0):
    g.instance(f"{name}_w", t[1], (x, y, z - 0.05), rot_z=r, scale=s)
    g.instance(f"{name}_l", t[2], (x, y, z - 0.05), rot_z=r, scale=s)


# ---------------------------------------------------------------- the range
def _perlin(X, Y, seed):
    """Gradient noise and its derivatives (value, d/dx, d/dy)."""
    rs = np.random.RandomState(seed)
    ang = rs.uniform(0, 2 * math.pi, 65536).astype(np.float32)
    xi, yi = np.floor(X).astype(np.int64), np.floor(Y).astype(np.int64)
    fx, fy = (X - xi).astype(np.float32), (Y - yi).astype(np.float32)

    def h(a, b):
        q = ang[((a * 73856093) ^ (b * 19349663) ^ (seed * 83492791)) & 65535]
        return np.cos(q), np.sin(q)
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    du, dv = 30 * fx * fx * (fx * (fx - 2) + 1), 30 * fy * fy * (fy * (fy - 2) + 1)
    ga, gb, gc, gd = h(xi, yi), h(xi + 1, yi), h(xi, yi + 1), h(xi + 1, yi + 1)
    va, vb = ga[0] * fx + ga[1] * fy, gb[0] * (fx - 1) + gb[1] * fy
    vc, vd = gc[0] * fx + gc[1] * (fy - 1), gd[0] * (fx - 1) + gd[1] * (fy - 1)
    k = va - vb - vc + vd
    n = va + u * (vb - va) + v * (vc - va) + u * v * k
    dx = ga[0] + u * (gb[0] - ga[0]) + v * (gc[0] - ga[0]) + u * v * (ga[0] - gb[0] - gc[0] + gd[0]) + du * (vb - va + v * k)
    dy = ga[1] + u * (gb[1] - ga[1]) + v * (gc[1] - ga[1]) + u * v * (ga[1] - gb[1] - gc[1] + gd[1]) + dv * (vc - va + u * k)
    return n, dx, dy


def canyon_y(x):
    """The canyon's centre line: it leaves the town straight and winds as it climbs west."""
    t = np.maximum(-np.asarray(x, float) - 900.0, 0.0)
    return -30.0 + 190.0 * np.sin(t / 620.0) * smooth(t / 700.0) + 110.0 * np.sin(t / 270.0 + 1.0) * smooth(t / 1200.0)


def range_height(X, Y):
    t = np.maximum(-X - 900.0 - 130.0 * np.sin(Y / 610.0 + 0.6) - 70.0 * np.sin(Y / 230.0), 0.0)
    env = 1080.0 * smooth(t / 5200.0) ** 0.80 + 0.030 * t
    env = env * (1.0 + 0.16 * np.sin(Y / 1500.0 + 0.8) + 0.09 * np.sin(Y / 720.0 + 2.0))
    # ridged noise damped by its own slope: crests, worn flanks, spurs running down to the valley
    h, dxs, dys, amp, frq = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X), 1.0, 1 / 2100.0
    wx, _, _ = _perlin(X / 2600.0, Y / 2600.0, 11)
    wy, _, _ = _perlin(X / 2600.0 + 40, Y / 2600.0 + 9, 12)
    U, W = X * 0.72 + 380.0 * wx, Y + 380.0 * wy            # stretched along x: the spurs run out toward the town
    for o in range(8):
        n, dx, dy = _perlin(U * frq + 17.3 * o, W * frq - 5.1 * o, 20 + o)
        q = np.sqrt(n * n + 0.05 ** 2)
        r = 1.0 - 2.0 * q
        dxs, dys = dxs - 2.0 * n / q * dx * amp, dys - 2.0 * n / q * dy * amp
        h += amp * r / (1.0 + 0.22 * (dxs * dxs + dys * dys))
        amp *= 0.46
        frq *= 2.03
    h = (h - h.min()) / (h.max() - h.min())
    body = env * (0.50 + 0.80 * h) + 70.0 * (h - 0.4) * smooth(t / 300.0)
    # the canyon: a floor climbing gently, steep sides that open at the mouth
    d = np.abs(Y - canyon_y(X))
    floor = 0.030 * t + 2.0 + 620.0 * smooth((t - 3600.0) / 3600.0)      # the head of the canyon closes the view
    wide = 46.0 + 150.0 * np.exp(-t / 420.0)
    n2, _, _ = _perlin(X / 310.0, Y / 310.0, 40)
    side = floor + np.maximum(d - wide, 0.0) * (0.60 + 0.22 * n2) + 26.0 * np.maximum(n2, 0) * smooth((d - wide) / 200.0)
    k = 38.0
    m = np.minimum(body, side)
    body = m - k * np.log(np.exp(-(body - m) / k) + np.exp(-(side - m) / k)) + k * math.log(2.0) * np.exp(-np.abs(body - side) / k)
    return np.where(t > 0, np.maximum(body, 0.0) * smooth(t / 160.0), 0.0)


def wear(H, cell, drops=90000, rounds=9, steps=64, seed=3):
    """Rain: many drops at once run downhill, cut where they speed up and drop their load where they slow."""
    rs = np.random.RandomState(seed)
    ny, nx = H.shape
    H = H.astype(np.float64) / cell
    size = nx * ny
    for r in range(rounds):
        px, py = rs.uniform(1, nx - 3, drops), rs.uniform(1, ny - 3, drops)
        dx, dy, vel, water, sed = np.zeros(drops), np.zeros(drops), np.ones(drops), np.ones(drops), np.zeros(drops)
        for s in range(steps):
            ix, iy = px.astype(int), py.astype(int)
            fx, fy = px - ix, py - iy
            i0 = iy * nx + ix
            hf = H.ravel()
            a, b, c, d = hf[i0], hf[i0 + 1], hf[i0 + nx], hf[i0 + nx + 1]
            gx = (b - a) * (1 - fy) + (d - c) * fy
            gy = (c - a) * (1 - fx) + (d - b) * fx
            h0 = a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy
            dx, dy = dx * 0.35 - gx * 0.65, dy * 0.35 - gy * 0.65
            l = np.hypot(dx, dy) + 1e-9
            dx, dy = dx / l, dy / l
            qx, qy = np.clip(px + dx, 1, nx - 3), np.clip(py + dy, 1, ny - 3)
            jx, jy = qx.astype(int), qy.astype(int)
            ex, ey = qx - jx, qy - jy
            j0 = jy * nx + jx
            h1 = hf[j0] * (1 - ex) * (1 - ey) + hf[j0 + 1] * ex * (1 - ey) + hf[j0 + nx] * (1 - ex) * ey + hf[j0 + nx + 1] * ex * ey
            dh = h1 - h0
            cap = np.maximum(-dh, 0.004) * vel * water * 5.0
            dep = np.where(dh > 0, np.minimum(dh, sed), np.where(sed > cap, (sed - cap) * 0.25, -np.minimum((cap - sed) * 0.28, np.maximum(-dh, 0) * 0.9)))
            sed = sed - dep
            dep = dep * 0.12
            dH = np.zeros(size)
            for w, off in (((1 - fx) * (1 - fy), 0), (fx * (1 - fy), 1), ((1 - fx) * fy, nx), (fx * fy, nx + 1)):
                dH += np.bincount(i0 + off, weights=dep * w, minlength=size)[:size]
            H += np.clip(dH, -0.012, 0.010).reshape(ny, nx)
            vel = np.sqrt(np.maximum(vel * vel - dh * 4.0, 0.0)).clip(0, 6)
            water *= 0.985
            px, py = qx, qy
    return H * cell


def slump(H, cell, limit=0.92, n=60):
    """Scree: where a slope is steeper than `limit` the upper cell gives to the lower one."""
    for _ in range(n):
        D = np.zeros_like(H)
        for ax in (0, 1):
            d = np.diff(H, axis=ax)
            m = np.sign(d) * np.maximum(np.abs(d) - limit * cell, 0.0) * 0.22
            lo = [slice(None)] * 2
            hi = [slice(None)] * 2
            lo[ax], hi[ax] = slice(0, -1), slice(1, None)
            D[tuple(lo)] += m
            D[tuple(hi)] -= m
        H = H + D
    return H


def _blur(H, k):
    for ax in (0, 1):
        c = np.cumsum(np.pad(H, [(k + 1, k) if a == ax else (0, 0) for a in (0, 1)], mode="edge"), axis=ax)
        n = H.shape[ax]
        a = np.take(c, np.arange(2 * k + 1, 2 * k + 1 + n), axis=ax)
        b = np.take(c, np.arange(0, n), axis=ax)
        H = (a - b) / (2 * k + 1)
    return H


def _worn(X, Y, cell, erode):
    H = range_height(X, Y)
    if erode:
        H = slump(wear(slump(H, cell), cell), cell, 1.0, 20)
    return np.maximum(H, 0.0)


def _cached(key, funcs, make):
    """Keep a slow height field beside the stage's renders (out/ is not in git); rebuilt when its code changes."""
    import hashlib
    import inspect
    import os
    h = hashlib.sha1((key + "".join(inspect.getsource(f) for f in funcs)).encode()).hexdigest()[:12]
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "stages", "lake_town")
    p = os.path.join(d, f"cache_range_{h}.npz")
    if os.path.exists(p):
        return np.load(p)["H"].astype(np.float64)
    H = make()
    os.makedirs(d, exist_ok=True)
    np.savez_compressed(p, H=H.astype(np.float32))
    return H


def build_range(cell=15.0, y_half=4800.0, x_far=-8900.0, erode=True):
    xs = np.arange(-820.0, x_far, -cell)
    ys = np.arange(-y_half, y_half, cell)
    X, Y = np.meshgrid(xs, ys)
    H = _cached(f"range {cell} {y_half} {x_far} {erode}", (range_height, canyon_y, _perlin, wear, slump), lambda: _worn(X, Y, cell, erode))
    B = _blur(_blur(H, 5), 5)
    hol = np.clip((B - H) / 16.0, -1.5, 1.5) * smooth(B / 40.0)
    fade = smooth((-X - 830.0) / 160.0)
    H = 0.82 * H * fade - 0.35 * (1 - fade)
    nx = len(xs)
    I, J = np.meshgrid(np.arange(nx - 1), np.arange(len(ys) - 1))
    a = (J * nx + I).ravel()
    F = np.stack([a, a + nx, a + nx + 1, a + 1], 1)
    V = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
    me = g.fast_mesh("range", V, F, M["range"], smooth=True)
    at = me.attributes.new("hollow", "FLOAT", "POINT")
    at.data.foreach_set("value", hol.ravel().astype(np.float32))
    print(f"LAKE_TOWN range: {len(V)} points, top {H.max():.0f} m", flush=True)
    return g.obj("range", me)


# ---------------------------------------------------------------- the blocks around
def near_z(x, y):
    """The ground of a block's lawn (flat), used for everything that stands on it."""
    return 0.0


HOMES = [   # x, y of the front wall's middle, turn (0 faces south, pi north), design, porch lamp on (night street)
    (27.6, 0.4, 0, 1, 1), (47.0, -0.6, 0, 3, 1), (66.0, 0.2, 0, 4, 0), (82.0, 0.0, 0, 6, 1),
    (3.0, -35.2, 1, 2, 0), (23.5, -34.4, 1, 0, 1), (43.0, -35.0, 1, 8, 0), (61.5, -34.6, 1, 4, 1), (79.5, -35.0, 1, 6, 0),
    (2.5, 46.0, 1, 5, 0), (23.0, 45.0, 1, 3, 0), (43.0, 46.0, 1, 7, 0), (62.0, 45.5, 1, 1, 0),
    (-30.5, 0.2, 0, 3, 1), (-49.5, -0.4, 0, 0, 1), (-68.5, 0.3, 0, 6, 0), (-86.5, 0.0, 0, 4, 1), (-103.5, 0.2, 0, 8, 1),
    (-30.0, -34.8, 1, 5, 1), (-49.0, -35.2, 1, 1, 0), (-68.0, -34.6, 1, 7, 1), (-87.0, -35.0, 1, 3, 1), (-104.0, -35.0, 1, 4, 0),
    (-31.0, 45.5, 1, 2, 0), (-50.0, 46.0, 1, 0, 0), (-69.0, 45.0, 1, 8, 0), (-88.0, 46.0, 1, 5, 0)]
HOMES += [(x - BX, y, r, (k * 3 + 1) % 9, (k * 5) % 3 != 0) for k, (x, y, r) in enumerate(
    [(-30.0, 0.2, 0), (-50.0, -0.4, 0), (-69.0, 0.3, 0), (-88.0, 0.0, 0), (-30.0, -34.8, 1), (-50.0, -35.2, 1), (-69.0, -34.6, 1), (-88.0, -35.0, 1),
     (-135.0, 0.2, 0), (-157.0, -0.4, 0), (-180.0, 0.3, 0), (-135.0, -34.8, 1), (-157.0, -35.2, 1), (-180.0, -34.6, 1)])]


def build_homes(designs, kit):
    """The neighbours, their drives, porch lamps (their own collection), street trees and yard trees."""
    T, S = kit
    rs = np.random.RandomState(77)
    pave = Buf(61)
    for k, (x, y, r, seed, on) in enumerate(HOMES):
        D = designs[seed]
        rot = math.pi if r else 0.0
        with g.into("homes"):
            ob = g.instance(f"home{k}", D["mesh"], (x, y, 0.02), rot_z=rot)
        c, s = math.cos(rot), math.sin(rot)

        def W(p):
            return (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, p[2] + 0.02)
        # the drive or a front walk down to the pavement
        far = 10.3 if not r else 11.2
        if D["side"]:
            a, b = (D["x1"] + 0.6, D["x1"] + D["gw"] - 0.6) if D["side"] > 0 else (D["x0"] - D["gw"] + 0.6, D["x0"] - 0.6)
            n = 5
            for i in range(n):
                y0, y1 = 0.7 - (0.7 + far + 2.9) * i / n, 0.7 - (0.7 + far + 2.9) * (i + 1) / n
                P = [W((q[0], q[1], q[2])) for q in ((a, y1 + 0.01, -0.1), (b, y1 + 0.01, -0.1), (b, y0 - 0.01, -0.1), (a, y0 - 0.01, -0.1),
                                                     (a, y1 + 0.01, 0.0), (b, y1 + 0.01, 0.0), (b, y0 - 0.01, 0.0), (a, y0 - 0.01, 0.0))]
                pave.add(P, g._BOX_F)
        lx = D["lamp"][0] - 0.78
        for i in range(8):
            y0, y1 = -2.6 - (far - 2.6) * i / 8, -2.6 - (far - 2.6) * (i + 1) / 8
            P = [W(q) for q in ((lx - 0.55, y1 + 0.01, -0.1), (lx + 0.55, y1 + 0.01, -0.1), (lx + 0.55, y0 - 0.01, -0.1), (lx - 0.55, y0 - 0.01, -0.1),
                                (lx - 0.55, y1 + 0.01, 0.0), (lx + 0.55, y1 + 0.01, 0.0), (lx + 0.55, y0 - 0.01, 0.0), (lx - 0.55, y0 - 0.01, 0.0))]
            pave.add(P, g._BOX_F)
        if on:
            with g.into("home_lamps"):
                p = W(D["lamp"])
                gl = sk.sphere(f"home_lamp{k}", 0.075, p, M["porch_glass"], segs=16)
                gl.visible_shadow = False
                q = W((D["lamp"][0], D["lamp"][1] - 0.12, D["lamp"][2]))
                d = math.hypot(p[0] - 46, p[1] + 18)
                if d < 175:
                    g.light(f"home_light{k}", "POINT", q, 78.0, mt.PORCH, "homes", size=0.06, falloff=1.2)
                g.halo(f"home_halo{k}", q, 0.45, M["halo_porch"])
    with g.into("homes"):
        pave.obj("home_paving", M["kerb"])
    # trees: along the planting strips, and in the yards
    with g.into("trees"):
        k = 0
        for x, y, t, sc in ((21.0, -12.4, 0, 0.9), (37.5, -12.3, 1, 0.78), (56.5, -12.45, 2, 1.05), (74.0, -12.4, 0, 0.95),
                            (13.0, -22.1, 2, 0.95), (-6.5, -22.0, 0, 0.85), (71.0, -22.0, 0, 0.8),
                            (-24.0, -12.4, 0, 0.92), (-41.0, -12.3, 2, 1.1), (-58.0, -12.4, 1, 0.8), (-77.0, -12.4, 0, 1.0), (-96.0, -12.4, 2, 1.1),
                            (-27.0, -22.0, 2, 1.0), (-46.0, -22.0, 0, 0.9), (-66.0, -22.1, 1, 0.75), (-85.0, -22.0, 2, 1.05),
                            (-130.0, -12.4, 0, 1.0), (-150.0, -12.4, 1, 0.9), (-175.0, -12.4, 2, 1.1), (-140.0, -22.0, 1, 0.85), (-165.0, -22.0, 0, 1.0),
                            (-21.8, 12.0, 1, 0.75), (-21.9, 30.0, 0, 0.9), (-5.9 - 3.4, 26.0, 2, 1.0)):
            plant(f"tree{k}", T[t], x, y, sc, rs.uniform(0, 6.28))
            k += 1
        for x, y, t, sc in ((16.6, 9.5, 1, 0.92), (21.5, 17.0, 0, 1.15), (6.0, 24.0, 1, 1.05), (-3.0, 27.0, 0, 1.1), (33.0, 16.0, 2, 1.3), (52.0, 15.0, 1, 1.0),
                            (72.0, 14.0, 0, 1.1), (12.0, 33.0, 2, 1.2), (30.0, 30.0, 0, 1.2), (49.0, 31.0, 1, 1.0), (-40.0, 14.0, 1, 1.0), (-59.0, 13.0, 0, 1.2),
                            (-78.0, 15.0, 2, 1.4), (-95.0, 13.0, 1, 1.1), (-25.0, 17.0, 2, 1.3), (-36.0, 28.0, 0, 1.2), (-60.0, 30.0, 1, 1.1), (-14.0 - 12, 38.0, 2, 1.2),
                            (13.0, -48.0, 1, 1.1), (33.0, -47.0, 0, 1.2), (52.0, -49.0, 2, 1.4), (-10.0 - 14, -47.0, 0, 1.2), (-40.0, -48.0, 1, 1.1), (-60.0, -47.0, 2, 1.4), (-80.0, -49.0, 0, 1.2)):
            plant(f"tree{k}", T[t], x, y, sc, rs.uniform(0, 6.28))
            k += 1
        for x, y, t, sc in ((-9.6, 13.5, 0, 0.95), (-26.5, 9.0, 1, 0.9), (37.0, 6.0, 1, 0.82), (57.0, 9.0, 0, 1.05), (92.0, 5.0, 1, 1.0), (-58.5, 5.0, 1, 1.0), (-96.0, 3.0, 0, 1.0),
                            (-78.0, -41.0, 1, 1.05), (-39.0, -40.0, 0, 1.0), (33.5, -39.0, 0, 1.0), (-128.0, 6.0, 1, 1.1), (-170.0, 5.0, 0, 1.2), (-150.0, -42.0, 1, 1.1)):
            plant(f"spruce{k}", S[t], x, y, sc, rs.uniform(0, 6.28))
            k += 1


def build_poles():
    """Wooden poles along the south strip with their wires, one lamp standard at the corner and more down the street."""
    with g.into("poles"):
        prev = None
        for k, x in enumerate((-24.5, -62.0, -101.0, -142.0, -183.0)):
            pts = pole(f"pole{k}", x, -21.95, 9.4)
            rot = [(x, -21.95 + (p[0] - x), p[2]) for p in pts]          # the arms stand across the street line
            for ob in list(bpy.data.objects):
                if ob.name.startswith(f"pole{k}") and "wire" not in ob.name and not ob.get("turned"):
                    ob["turned"] = True
                    me = ob.data
                    for v in me.vertices:
                        a, b = v.co.x - x, v.co.y + 21.95
                        v.co.x, v.co.y = x - b, -21.95 + a
            if prev is not None:
                for q, (a, b) in enumerate(zip(prev, rot)):
                    g.curve(f"wire{k}_{q}", g.span(a, b, 0.75 if q < 3 else 1.0), 0.009 if q < 3 else 0.016, M["wire"], res=1)
            prev = rot
    with g.into("lamps"):
        for k, (x, y, d, h) in enumerate(((-9.05, -12.3, (-0.55, -0.83), 7.4), (12.6, -12.35, (0, -1), 7.4), (-60.0 - 6, -12.35, (0, -1), 7.4),
                                          (-109.5 - 9, -22.0, (0, 1), 7.4), (-160.0, -12.35, (0, -1), 7.4))):
            street_lamp(f"slamp{k}", x, y, d, h)


def parked(cars):
    """Cars at the kerbs of the front street and in drives, dark, lamps off (positions on the parking side)."""
    with g.into("parked"):
        for nm, kind, paint, x, y, hd, z in (("pk1", "sedan", "car_paint_a", 24.6, -14.55, 180.6, -0.12), ("pk2", "hatch", "car_paint_d", -4.5, -14.5, 179.4, -0.12),
                                             ("pk3", "suv", "car_paint_c", -24.8, -14.6, 180.4, -0.12), ("pk4", "sedan", "car_paint_b", -44.0, -14.5, 180.0, -0.12),
                                             ("pk5", "hatch", "car_paint_c", -33.0, -19.9, 0.3, -0.12), ("pk6", "sedan", "car_paint_d", -73.0, -14.6, 180.0, -0.12),
                                             ("pk7", "suv", "car_paint_a", 12.0, -19.9, -0.4, -0.12)):
            h = cars.vehicle(nm, kind, M[paint])
            cars.place(h, x, y, hd, lambda a, b, zz=z: zz)
