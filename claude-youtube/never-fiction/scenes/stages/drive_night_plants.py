"""Winter planting for drive_night: bare trees grown branch by branch, clipped hedges and shrubs leaf by leaf, frosted
grass as hair, weeds in the joints."""
import math

import bpy
import numpy as np

import drive_night_geo as g
import drive_night_mats as mt
from drive_night_geo import Noise, Parts
from drive_night_street import ground

N = Noise(77)


# ---------------------------------------------------------------- bare trees
def _grow(rs, p, d, L, r, level, out, spec):
    """One branch as points with radii, then its children. spec[level] = (children, angle, length ratio, wander, lift)."""
    n = max(4, int(L / (0.16 if level < 2 else 0.055)) + 2)
    n = min(n, 30)
    pts, rad = [p], [r]
    st = L / (n - 1)
    kids, ang, ratio, wander, lift = spec[level]
    for i in range(1, n):
        d = d + rs.normal(0, wander, 3) * (1.0 if level else 0.6) + np.array((0, 0, lift)) * st
        d /= np.linalg.norm(d)
        p = p + d * st
        pts.append(p)
        rad.append(r * (1 - 0.72 * (i / (n - 1)) ** 1.1))
    pts, rad = np.array(pts), np.array(rad)
    out.append((pts, np.maximum(rad, 0.0011), level))
    if level + 1 >= len(spec):
        return
    a0 = rs.uniform(0, 2 * math.pi)
    for k in range(kids):
        t = (0.30 if level == 0 else 0.18) + (0.97 - (0.30 if level == 0 else 0.18)) * ((k + rs.uniform(0.1, 0.9)) / kids)
        j = min(int(t * (n - 1)), n - 2)
        q = pts[j] + (pts[j + 1] - pts[j]) * (t * (n - 1) - j)
        ax = pts[min(j + 1, n - 1)] - pts[j]
        ax /= np.linalg.norm(ax)
        a = a0 + k * 2.399963 + rs.normal(0, 0.3)
        s = np.cross(ax, (0.3, 0.1, 1.0) if abs(ax[2]) < 0.95 else (1.0, 0, 0))
        s /= np.linalg.norm(s)
        b = np.cross(ax, s)
        th = math.radians(ang) * rs.uniform(0.72, 1.25) * (1.15 - 0.45 * t)
        nd = ax * math.cos(th) + (s * math.cos(a) + b * math.sin(a)) * math.sin(th)
        ln = L * ratio * rs.uniform(0.62, 1.15) * (1.18 - 0.66 * t)
        _grow(rs, q, nd, ln, rad[j] * (0.50 if level == 0 else 0.60) * rs.uniform(0.8, 1.05), level + 1, out, spec)


BIRCH = [(17, 52, 0.40, 0.020, 0.10), (11, 44, 0.46, 0.055, 0.16), (8, 40, 0.46, 0.085, -0.10), (4, 36, 0.52, 0.10, -0.35), (0, 0, 0, 0.11, -0.5)]
CHERRY = [(9, 50, 0.72, 0.030, 0.06), (9, 46, 0.52, 0.065, 0.22), (8, 44, 0.48, 0.085, 0.20), (5, 42, 0.46, 0.10, 0.15), (0, 0, 0, 0.11, 0.1)]


def tree(name, x, y, h=6.2, r=0.085, seed=1, spec=CHERRY, lean=(0.04, 0.02), z=None, twigs=True):
    """A bare tree: limbs as tubes, twigs as hair, frost on their upper sides."""
    rs = np.random.RandomState(seed)
    out = []
    z = float(ground(x, y)) - 0.05 if z is None else z
    _grow(rs, np.array((0.0, 0.0, 0.0)), np.array((lean[0], lean[1], 1.0)), h * 0.78, r, 0, out, spec if twigs else spec[:-1])
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 1.0, 2, True
    sz, P, Rr, tn = [], [], [], []
    for pts, rad, lv in out:
        if lv <= 2 and rad[0] > 0.0035:
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            co = np.ones((len(pts), 4))
            co[:, :3] = pts
            sp.points.foreach_set("co", co.ravel())
            sp.points.foreach_set("radius", rad.astype(float))
        else:
            sz.append(len(pts))
            P.append(pts)
            Rr.append(rad)
            tn.append(rs.uniform())
    o = g.link(bpy.data.objects.new(name, cu))
    o.data.materials.append(mt.bark())
    o.location = (x, y, z)
    hh = g.hair(name + "_twigs", sz, np.concatenate(P), np.concatenate(Rr), mt.twig(), tn)
    hh.location = (x, y, z)
    return o, hh


def again(pair, name, x, y, turn, k=1.0, z=None):
    """The same tree standing elsewhere, turned and scaled."""
    for o in pair:
        c = g.link(bpy.data.objects.new(name, o.data))
        c.location = (x, y, (float(ground(x, y)) - 0.05) if z is None else z)
        c.rotation_euler = (0, 0, turn)
        c.scale = (k, k, k * 1.04)


# ---------------------------------------------------------------- leaves in volume: hedges, shrubs
def _leaf_cloud(P, Nn, size, rs, flop=0.75):
    """Folded leaves at points, loosely facing out along Nn: vertices, quads, edge mask, random numbers."""
    n = len(P)
    t = rs.normal(0, 1, (n, 3))
    t -= (t * Nn).sum(1, keepdims=True) * Nn
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    nn = Nn + rs.normal(0, flop, (n, 3))
    nn -= (nn * t).sum(1, keepdims=True) * t
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
    b = np.cross(nn, t)
    L = (size * rs.uniform(0.65, 1.35, n))[:, None]
    W = L * rs.uniform(0.40, 0.56, n)[:, None]
    f = rs.uniform(0.10, 0.45, n)[:, None] * W
    c = rs.uniform(-0.25, 0.10, n)[:, None] * L
    a = [P, P + t * L * 0.5 + nn * c * 0.3, P + t * L + nn * c]
    V = np.stack([a[0], P + t * L * 0.28 + b * W * 0.8 + nn * f, P + t * L * 0.68 + b * W * 0.75 + nn * f + nn * c * 0.5, a[2],
                  P + t * L * 0.68 - b * W * 0.75 + nn * f + nn * c * 0.5, P + t * L * 0.28 - b * W * 0.8 + nn * f, a[1]], 1)
    Q = np.array([(0, 1, 2, 6), (6, 2, 3, 3), (0, 6, 4, 5), (6, 3, 4, 4)])
    T = np.array([(0, 1, 6), (1, 2, 6), (2, 3, 6), (6, 3, 4), (6, 4, 5), (0, 6, 5)])
    F = (T[None] + (np.arange(n) * 7)[:, None, None]).reshape(-1, 3)
    E = np.tile((0.6, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0), n)
    return V.reshape(-1, 3), F, E, np.repeat(rs.uniform(0, 1, (n, 4)), 7, 0)


def hedge(name, a, b, width, h, count, size=0.030, kind="privet", seed=3, rough=0.05):
    """A clipped hedge from a to b: a dark heart and a skin of leaves, its top and faces not quite true."""
    rs = np.random.RandomState(seed)
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    t = (b - a) / L
    n = np.array((-t[1], t[0]))
    area = np.array((L * h, L * h, L * width, width * h, width * h))
    pick = rs.choice(5, count, p=area / area.sum())
    u, v, dpt = rs.uniform(0, 1, count), rs.uniform(0, 1, count), np.abs(rs.normal(0, 0.045, count))
    al = np.where(pick == 3, 0.0, np.where(pick == 4, L, u * L))
    ac = np.where(pick == 0, width / 2, np.where(pick == 1, -width / 2, (v if True else v) * width - width / 2))
    zz = np.where(pick == 2, h, v * h)
    ac = np.where(pick >= 3, (u - 0.5) * width, ac)
    Nl = np.zeros((count, 3))
    Nl[pick == 0] = (0, 1, 0); Nl[pick == 1] = (0, -1, 0); Nl[pick == 2] = (0, 0, 1); Nl[pick == 3] = (-1, 0, 0); Nl[pick == 4] = (1, 0, 0)
    bulge = rough * 2.4 * (N.fbm(al * 1.1 + 5, zz * 1.3 + ac * 2, 3) - 0.5) + rs.normal(0, rough * 0.25, count)
    Lc = np.stack([al, ac, zz], 1) + Nl * (bulge - dpt)[:, None]
    M = np.stack([np.array((*t, 0)), np.array((*n, 0)), g.UP], 1)
    gz = ground(a[0] + t[0] * al, a[1] + t[1] * al)
    P = Lc @ M.T + np.stack([np.full(count, a[0]), np.full(count, a[1]), gz], 1)
    V, F, E, R = _leaf_cloud(P, (Nl + (0, 0, 0.35)) @ M.T, size, rs)
    g.obj(name, g.mesh(name, V, None, F, mats=mt.leaf(kind), attrs={"edge": E, "rnd": R}, shade=True))
    B = Parts(seed)
    w = 0.07
    z = float(ground(*a))
    B.boxes([((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + (h - w) / 2)], [(L / 2 - w, width / 2 - w, (h - w) / 2)], 0, 0.04, R=M)
    B.obj(name + "_heart", mt.dark(0.004))


def shrub(name, x, y, rx, ry, h, count, size=0.035, kind="laurel", seed=5):
    """A rounded shrub, looser than a hedge."""
    rs = np.random.RandomState(seed)
    d = rs.normal(0, 1, (count, 3))
    d[:, 2] = np.abs(d[:, 2]) * 0.9 - 0.15
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    lump = 1 + 0.42 * (N.fbm(d[:, 0] * 2.2 + seed, d[:, 1] * 2.2 + d[:, 2] * 1.7, 3) - 0.5) - np.abs(rs.normal(0, 0.10, count))
    z = float(ground(x, y))
    P = d * lump[:, None] * (rx, ry, h * 0.58) + (x, y, z + h * 0.42)
    k = P[:, 2] > z + 0.02
    V, F, E, R = _leaf_cloud(P[k], d[k], size, rs, 0.9)
    g.obj(name, g.mesh(name, V, None, F, mats=mt.leaf(kind), attrs={"edge": E, "rnd": R}, shade=True))
    a, b = np.linspace(0, 2 * math.pi, 20, endpoint=False), np.linspace(-0.3, math.pi / 2, 9)
    A, Bb = np.meshgrid(a, b, indexing="ij")
    V = np.stack([x + rx * 0.74 * np.cos(A) * np.cos(Bb), y + ry * 0.74 * np.sin(A) * np.cos(Bb), z + h * 0.42 + h * 0.42 * np.sin(Bb)], -1).reshape(-1, 3)
    g.obj(name + "_heart", g.mesh(name, V, g.grid_quads(20, 9, True), mats=mt.dark(0.004), shade=True))


# ---------------------------------------------------------------- grass
def grass(name, spots, h=0.055, seed=2, tall=0.0):
    """Blades as hair. spots: points (n, 2). tall: share of long straw."""
    rs = np.random.RandomState(seed)
    P2 = np.asarray(spots, float)
    n = len(P2)
    z = ground(P2[:, 0], P2[:, 1]) - 0.012 + 0.035 * (_street_noise(P2) - 0.5)
    hh = h * rs.lognormal(0, 0.35, n) * (0.7 + 0.7 * N.fbm(P2[:, 0] * 1.3, P2[:, 1] * 1.3, 3))
    hh = np.where(rs.uniform(0, 1, n) < tall, hh * rs.uniform(1.8, 3.4, n), hh)
    a = rs.uniform(0, 2 * math.pi, n)
    bend = rs.uniform(0.15, 0.95, n)
    d = np.stack([np.cos(a), np.sin(a)], 1)
    k = np.linspace(0, 1, 5)
    V = np.zeros((n, 5, 3))
    for i, t in enumerate(k):
        out = hh * bend * t ** 1.9
        V[:, i, :2] = P2 + d * out[:, None]
        V[:, i, 2] = z + hh * (t - 0.28 * bend * t ** 2.4)
    R = np.array((0.0011, 0.0011, 0.00095, 0.0007, 0.0002))[None] * rs.uniform(0.75, 1.5, (n, 1))
    return g.hair(name, np.full(n, 5), V.reshape(-1, 3), R.ravel(), mt.grass(), rs.uniform(0, 1, n))


def _street_noise(P2):
    from drive_night_street import N1
    return N1.fbm(P2[:, 0] * 1.1, P2[:, 1] * 1.1, 4)


def scatter(x0, x1, y0, y1, per_m2, seed=1, inside=None):
    rs = np.random.RandomState(seed)
    n = int((x1 - x0) * (y1 - y0) * per_m2)
    P = np.stack([rs.uniform(x0, x1, n), rs.uniform(y0, y1, n)], 1)
    k = N.fbm(P[:, 0] * 0.9, P[:, 1] * 0.9, 3) + rs.uniform(-0.25, 0.25, n) > 0.34
    P = P[k]
    return P if inside is None else P[inside(P[:, 0], P[:, 1])]


def tufts(places, seed=9):
    """Small clumps where a mower or a boot never comes: [(x, y, radius, blades), ...] as one point list."""
    rs = np.random.RandomState(seed)
    return np.concatenate([rs.normal((x, y), r, (n, 2)) for x, y, r, n in places])
