"""Cloth of the student's room, settled by Blender's solver and kept beside the renders: the duvet pushed back, the pillow against the
wall, a hooded top and jeans thrown over the chair, one sock.

    heavy <bpy python> -I scenes/stages/student_room_cloth.py      settles what is missing

Bed space: middle of the mattress top at 0, x along the bed (its head at +x), y across (the room at +y), z up.
Chair space: floor under the middle of the seat, the sitter looks to -y.
"""
import math
import os
import sys

if __name__ == "__main__":
    H_ = os.path.dirname(os.path.abspath(__file__))
    sys.path[:0] = [H_, os.path.join(H_, "..", "..", "..", "noir-kit")]

import bpy  # noqa: F401  (mathutils comes with it)
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from hospital_bay_cloth import simulate
from hospital_bay_kit import Noise, cache, quads, smooth

STAGE = "student_room"
BED = dict(L=1.90, W=0.90, top=0.0, thick=0.17, r=0.05)


def slab(L, W, t, r, n=10, corner=0.09):
    """A mattress as a closed skin with round edges: (V, F), its top at 0."""
    from hospital_bay_kit import round_rect
    ang = [(-math.pi / 2 * (1 - k / 5), -t + r) for k in range(6)] + [(math.pi / 2 * k / 6, -r) for k in range(7)]
    rings = []
    for q, z0 in ang:
        i = r - r * math.cos(q)
        rings.append([(x, y, z0 + r * math.sin(q)) for x, y in round_rect(L - 2 * i, W - 2 * i, min(corner, 0.45 * min(L, W)) - i * 0.5, n)])
    R = np.array(rings, np.float32)
    k, m, _ = R.shape
    F = [tuple(int(a) for a in f) for f in quads(k, m, wrap_u=True)] + [tuple(reversed(range(m))), tuple(range((k - 1) * m, k * m))]
    return R.reshape(-1, 3), F


def bag(w, h, cell, puff, N, k=6.0):
    """Two sheets sewn all round: (V, F, flat, uv, top mask)."""
    nx, ny = int(w / cell) + 1, int(h / cell) + 1
    u, v = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))
    b = puff * (np.clip(1 - (2 * u / w) ** 2, 0, 1) * np.clip(1 - (2 * v / h) ** 2, 0, 1)) ** 0.35
    top = np.stack([u, v, b * (1 + 0.35 * N.fbm(u * k, v * k)) + 0.0006], -1).reshape(-1, 3)
    edge = np.zeros((ny, nx), bool)
    edge[0], edge[-1], edge[:, 0], edge[:, -1] = True, True, True, True
    e = edge.ravel()
    idx = np.arange(nx * ny)
    idx[~e] = nx * ny + np.arange((~e).sum())
    low = top[~e].copy()
    low[:, 2] *= -1
    Q = quads(ny, nx)
    F = np.concatenate([Q, idx[Q][:, ::-1]])
    fl = np.stack([u.ravel(), v.ravel(), np.zeros(nx * ny)], 1)
    uv = fl[:, :2] + (w / 2, h / 2)
    return np.concatenate([top, low]), F, np.concatenate([fl, fl[~e]]), np.concatenate([uv, uv[~e]]), nx * ny


# ---------------------------------------------------------------- the duvet
def ridge(S, W, pts, high, wide, lean=0.0):
    """One soft fold along a curved way through the cloth: highest in its first half, running out at its end, steeper on one side."""
    K = np.array(pts, float)
    t = np.linspace(0, 1, 25)[:, None]
    C = (1 - t) ** 2 * K[0] + 2 * t * (1 - t) * K[1] + t ** 2 * K[2]
    best, side, along = np.full(S.shape, 9.0), np.zeros(S.shape), np.zeros(S.shape)
    for i in range(24):
        p, d = C[i], C[i + 1] - C[i]
        q = np.clip(((S - p[0]) * d[0] + (W - p[1]) * d[1]) / (d @ d), 0, 1)
        ex, ey = S - p[0] - q * d[0], W - p[1] - q * d[1]
        r = np.hypot(ex, ey)
        m = r < best
        best, side, along = np.where(m, r, best), np.where(m, np.sign(d[0] * ey - d[1] * ex), side), np.where(m, (i + q) / 24, along)
    w = wide * (0.75 + 0.7 * along) * (1 + lean * side)
    return high * np.exp(-(best / w) ** 2) * smooth(0.0, 0.16, along) * smooth(1.0, 0.45, along)


def _duvet(seed, w, h, cell):
    """A single duvet in its cover, as it lies when somebody has got up: flat over the bed, drawn into soft folds from where he sat on
    it, its upper end thrown back so that the underside shows, one side hanging. Shaped, not settled: a solver crumples it like paper."""
    N = Noise(seed)
    nx, ny = int(w / cell) + 1, int(h / cell) + 1
    u, v = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny))
    s = u + w / 2
    f = np.zeros_like(u)
    for pts, hi, wi, le in (([(0.86, 0.10), (0.62, 0.02), (0.16, -0.16)], 0.046, 0.060, 0.25), ([(0.84, 0.16), (0.60, 0.25), (0.20, 0.22)], 0.038, 0.055, -0.2),
                            ([(0.88, 0.22), (0.74, 0.44), (0.42, 0.56)], 0.034, 0.050, 0.2), ([(0.92, 0.02), (0.86, -0.22), (0.60, -0.50)], 0.044, 0.058, -0.25),
                            ([(0.98, 0.02), (1.06, -0.20), (1.00, -0.56)], 0.036, 0.050, 0.25), ([(1.00, 0.14), (1.18, 0.20), (1.38, 0.10)], 0.030, 0.060, 0.1),
                            ([(0.10, -0.05), (0.26, 0.06), (0.52, 0.10)], 0.020, 0.050, 0.0), ([(0.30, -0.34), (0.52, -0.30), (0.74, -0.12)], 0.022, 0.045, 0.2),
                            ([(1.50, 0.30), (1.62, 0.05), (1.84, -0.12)], 0.030, 0.060, 0.2), ([(1.46, -0.20), (1.66, -0.30), (1.90, -0.50)], 0.026, 0.055, -0.2),
                            ([(0.94, 0.08), (0.90, 0.11), (0.84, 0.10)], -0.022, 0.120, 0.0)):
        f += ridge(s, v, pts, hi, wi, le)
    f += 0.010 * N.fbm(s * 2.3 + 3, v * 2.3, 3) + 0.0035 * N.fbm(s * 8 + 3 * f / 0.05, v * 8, 3)
    # along: to the turn, round it, and back over itself
    rf = 0.040
    turn = 1.375 + 0.20 * v / 0.67 + 0.030 * N.fbm(v * 2.6, v * 0 + 1.7, 2)
    d = s - turn
    q = np.clip(d / rf, 0, math.pi)
    back = smooth(0.0, math.pi * rf, d)
    x = -0.968 + np.where(d < 0, s, np.where(d < math.pi * rf, turn + rf * np.sin(q), turn - (d - math.pi * rf)))
    z = 0.027 + np.where(d < 0, 0.0, rf * (1 - np.cos(q)) + 0.006 * back)
    # across: over the mattress, round its edge, straight down
    y0, edge, r = v - 0.135, 0.425, 0.060 + 2 * rf * back
    o = np.abs(y0) - edge
    a = np.clip(o / r, 0, math.pi / 2)
    fall = np.maximum(o - r * math.pi / 2, 0)
    wave = np.sin(s * 2 * math.pi / 0.31 + 2.2 * N.fbm(s * 2, s * 0 + 4.0, 2))
    flat = np.cos(a)                                                                # 1 on the bed, 0 where it hangs
    y = np.sign(y0) * (np.minimum(np.abs(y0), edge) + np.where(o > 0, r * np.sin(a), 0.0) + np.sin(a) * (f * 0.8 + 0.022 * wave * smooth(0, 0.20, fall) + 0.05 * fall))
    z = z - np.where(o > 0, r * (1 - np.cos(a)), 0.0) - fall + flat * (f * (1 - 0.25 * back) + 0.55 * back * ridge(s, v, [(1.9, 0.5), (1.7, 0.2), (1.8, -0.5)], 0.020, 0.06))
    c, k = math.cos(math.radians(2.5)), math.sin(math.radians(2.5))
    P = np.stack([x * c - y * k, x * k + y * c, z], -1)
    return dict(P=P.astype(np.float32), u=u.astype(np.float32), v=v.astype(np.float32))


def finer(P, k):
    """A cubic B-spline through the rows of an array of points, k steps between two of them: softens as it fills in."""
    n = len(P)
    p = np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1], 2 * P[-1:] - P[-2:-1]])
    t = np.arange((n - 1) * k + 1) / k
    i = np.minimum(t.astype(int), n - 1)
    f = (t - i).reshape(-1, *([1] * (P.ndim - 1)))
    w = ((1 - f) ** 3 / 6, (3 * f ** 3 - 6 * f ** 2 + 4) / 6, (-3 * f ** 3 + 3 * f ** 2 + 3 * f + 1) / 6, f ** 3 / 6)
    return sum(a * p[i + j] for j, a in enumerate(w))


def filled(P, u, v, t=0.021, seed=2, fine=3):
    """Put the filling into a settled sheet: an upper and a lower skin, thin at the seam, lumpy where it has moved about: (V, F, uv)."""
    N = Noise(seed)
    ny, nx, _ = P.shape
    w, h = u[0, -1] - u[0, 0], v[-1, 0] - v[0, 0]
    a, b = np.linspace(0, 1, (nx - 1) * fine + 1), np.linspace(0, 1, (ny - 1) * fine + 1)
    Q = np.moveaxis(finer(np.moveaxis(finer(P, fine), 1, 0), fine), 1, 0)
    A, B = np.meshgrid(a, b)
    U, W = A * w, B * h
    n = np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    e = np.minimum(np.minimum(U, w - U), np.minimum(W, h - W))                        # distance from the seam
    puff = np.sqrt(np.clip(1 - np.clip(1 - e / 0.075, 0, 1) ** 2, 0, 1))
    pucker = 0.0045 * np.exp(-e / 0.030) * np.sin((U + W) * 2 * math.pi / 0.034 + 5 * N.fbm(U * 9, W * 9))  # the seam gathers the cloth
    out = []
    for s in (1, -1):
        lump = 1 + 0.34 * N.fbm(U * 5 + 3 * s, W * 5, 4) + 0.16 * N.fbm(U * 14, W * 14 + s, 3)
        crease = 0.0042 * N.fbm(U * 21 + 6 * N.fbm(U * 4, W * 4), W * 21 + s, 4)
        out.append(Q + n * (s * (t * puff * lump + puff * crease) + pucker)[..., None])
    m = Q.shape[0] * Q.shape[1]
    rim = (e < 1e-6).ravel()
    idx = np.arange(m)
    idx[~rim] = m + np.arange((~rim).sum())
    F1 = quads(Q.shape[0], Q.shape[1])
    V = np.concatenate([out[0].reshape(-1, 3), out[1].reshape(-1, 3)[~rim]])
    uv = np.stack([U, W], -1).reshape(-1, 2)
    return V, np.concatenate([F1, idx[F1][:, ::-1]]), np.concatenate([uv, uv[~rim] + (0.37, 0.21)])


def duvet(seed=5, w=1.95, h=1.34, cell=0.022):
    r = cache(STAGE, "duvet", _duvet, seed, w, h, cell)
    V, F, uv = filled(r["P"].astype(float), r["u"].astype(float), r["v"].astype(float), t=0.019, fine=2)
    return dict(V=V, F=F, uv=uv)


def _sheet(seed, L, W, cell):
    """A fitted sheet: tight over the edges, pulled into creases where people sit."""
    N = Noise(seed)
    nx, ny = int(L / cell) + 1, int(W / cell) + 1
    u, v = np.meshgrid(np.linspace(-L / 2, L / 2, nx), np.linspace(-W / 2, W / 2, ny))
    hl, hw, r = BED["L"] / 2, BED["W"] / 2, BED["r"]
    k = 0.965
    U, V = u * k, v * k

    def wrap(a, h):
        o = np.maximum(np.abs(a) - (h - r), 0)
        q = np.minimum(o / r, math.pi / 2)
        drop = r * (1 - np.cos(q)) + np.maximum(o - r * math.pi / 2, 0)
        return np.sign(a) * (np.minimum(np.abs(a), h - r) + r * np.sin(q)), drop
    X, d1 = wrap(U, hl)
    Y, d2 = wrap(V, hw)
    P = np.stack([X * 1.006, Y * 1.012, 0.012 - np.maximum(d1, d2) + 0.006 * N.fbm(u * 6, v * 6)], -1)
    rest = np.stack([u, v, np.zeros_like(u)], -1)
    pins, end = {}, P.copy()
    rim = np.zeros_like(u, bool)
    rim[0], rim[-1], rim[:, 0], rim[:, -1] = True, True, True, True
    for j, i in zip(*np.nonzero(rim)):
        pins[int(j * nx + i)] = 0.9

    def grab(cu, cv, rr, mv):
        w = smooth(rr, rr * 0.4, np.hypot(u - cu, v - cv))
        for j, i in zip(*np.nonzero(w > 0.05)):
            pins[int(j * nx + i)] = max(float(w[j, i]), pins.get(int(j * nx + i), 0.0))
        end[...] = end + w[..., None] * np.array(mv)
    grab(-0.16, 0.30, 0.10, (0.055, -0.060, 0.004))
    grab(0.10, 0.34, 0.08, (-0.045, -0.040, 0.004))
    grab(-0.52, 0.12, 0.09, (0.060, 0.030, 0.004))
    grab(-0.02, 0.05, 0.09, (-0.02, 0.060, 0.004))
    V1 = simulate(P.reshape(-1, 3), quads(ny, nx), frames=46, pins=pins, end=end.reshape(-1, 3), move=(2, 16), release=26, rest=rest.reshape(-1, 3),
                  colliders=[slab(BED["L"], BED["W"], BED["thick"], BED["r"])], mass=0.10, tension=14.0, shear=4.0, bend=0.06, damping=5.0, air=2.0, quality=8, dist=0.003, self_dist=0.0026,
                  friction=30.0)
    return dict(P=V1.reshape(ny, nx, 3).astype(np.float32), uv=np.stack([u + L / 2, v + W / 2], -1).astype(np.float32))


def sheet(seed=8, L=2.10, W=1.10, cell=0.0135):
    return cache(STAGE, "sheet", _sheet, seed, L, W, cell)


# ---------------------------------------------------------------- clothes: two layers cut from one outline, sewn where a tailor would
def cut(outline, sewn, cell, seed=0):
    """outline: closed [(x, y)]; sewn(mid x, mid y) -> True where front and back are joined. Returns (V, F, uv, n front)."""
    P = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, round(L / cell))
        P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
    nb = len(P)
    B = np.array(P)
    rng = np.random.RandomState(seed)
    xs = np.arange(B[:, 0].min(), B[:, 0].max(), cell)
    ys = np.arange(B[:, 1].min(), B[:, 1].max(), cell * 0.87)
    G = np.array([(x + (cell / 2 if j % 2 else 0) + rng.uniform(-1, 1) * cell * 0.08, y + rng.uniform(-1, 1) * cell * 0.08) for j, y in enumerate(ys) for x in xs])
    x, y = G[:, 0:1], G[:, 1:2]
    x0, y0, x1, y1 = B[:, 0], B[:, 1], np.roll(B[:, 0], -1), np.roll(B[:, 1], -1)
    cross = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / np.where(np.abs(y1 - y0) < 1e-12, 1e-12, y1 - y0) + x0)
    G = G[(cross.sum(1) % 2 == 1) & (np.min(np.hypot(x - x0, y - y0), 1) > cell * 0.6)]
    A = np.concatenate([B, G])
    out = delaunay_2d_cdt([Vector(p) for p in A], [(i, (i + 1) % nb) for i in range(nb)], [list(range(nb))], 1, 1e-6)
    V2, F2 = np.array([tuple(v) for v in out[0]]), np.array([tuple(f) for f in out[2]])
    nv = len(V2)
    area = (V2[F2[:, 1], 0] - V2[F2[:, 0], 0]) * (V2[F2[:, 2], 1] - V2[F2[:, 0], 1]) - (V2[F2[:, 2], 0] - V2[F2[:, 0], 0]) * (V2[F2[:, 1], 1] - V2[F2[:, 0], 1])
    F2[area < 0] = F2[area < 0][:, ::-1]
    e = {}
    for f in F2:
        for i in range(3):
            q = tuple(sorted((int(f[i]), int(f[(i + 1) % 3]))))
            e[q] = e.get(q, 0) + 1
    join = set()
    for (i, j), c in e.items():
        if c == 1 and sewn((V2[i, 0] + V2[j, 0]) / 2, (V2[i, 1] + V2[j, 1]) / 2):
            join |= {i, j}
    back = np.zeros(nv, int)
    extra, k = [], nv
    for i in range(nv):
        if i in join:
            back[i] = i
        else:
            back[i], k = k, k + 1
            extra.append(V2[i])
    extra = np.array(extra)
    V = np.concatenate([np.c_[V2, np.full(nv, 0.004)], np.c_[extra, np.full(len(extra), -0.004)]])
    for i in join:
        V[i, 2] = 0.0
    F = np.concatenate([F2, back[F2][:, ::-1]])
    return V, F, V[:, :2].copy(), nv


def _jacket(seed, cell):
    """A plain zipped work jacket on a hook: cut with its arms down, hung by the loop inside its collar, its shoulders falling in, its back
    against the wall. x across, y 0 the wall (the room is at -y), z up; the hook is at the origin."""
    N = Noise(seed)
    R = [(0.074, 0.032), (0.088, -0.012), (0.222, -0.070), (0.298, -0.200), (0.336, -0.430), (0.344, -0.640), (0.256, -0.648), (0.240, -0.440), (0.221, -0.240), (0.204, -0.450), (0.214, -0.730)]
    ol = (R + [(-x, y) for x, y in reversed(R)])[::-1]
    V, F, uv, n = cut(ol, lambda x, y: not ((y > 0.025 and abs(x) < 0.073) or (y < -0.632 and abs(x) > 0.258) or (y < -0.722 and abs(x) < 0.211)), cell, seed)
    x, z, t = V[:, 0], V[:, 1], V[:, 2]
    w = 0.006 * np.stack([N.fbm(x * 6, z * 6), 2.0 * N.fbm(x * 5 + 5, z * 3), N.fbm(x * 6, z * 6 + 9)], 1)
    P = np.stack([x, -0.060 - 1.6 * t, z - 0.018], 1) + w
    loop = {int(i): 1.0 for i in np.nonzero((np.abs(x) < 0.024) & (z > 0.008) & (t < 0.0))[0]}
    wall = ([(-0.8, 0.0, -1.2), (0.8, 0.0, -1.2), (0.8, 0.0, 0.5), (-0.8, 0.0, 0.5)], [(0, 1, 2, 3)])
    rest = np.stack([x, -1.2 * t, z], 1)
    V1 = simulate(P, F, frames=110, pins=loop, rest=rest, colliders=[wall], mass=0.10, tension=45.0, shear=14.0, bend=1.1, damping=7.0, bend_damp=0.8, air=2.2, quality=10, dist=0.005, self_dist=0.0042,
                  friction=8.0, self_friction=8.0)
    return dict(V=V1.astype(np.float32), F=F.astype(np.int32), uv=uv.astype(np.float32))


def jacket(seed=4, cell=0.0135):
    return cache(STAGE, "jacket", _jacket, seed, cell)


def chair_solids():
    """What the clothes fall over: the seat, the back and a strip of floor, as closed boxes with a little roundness."""
    V, F = slab(0.42, 0.042, 0.34, 0.019, 6, 0.019)                                        # the back's top edge, round
    V = np.array(V)
    lean = math.radians(-9)
    c, s = math.cos(lean), math.sin(lean)
    V = np.stack([V[:, 0], V[:, 1] * c - V[:, 2] * s + 0.215 + 0.055, V[:, 1] * s + V[:, 2] * c + 0.86], 1)
    seat, sf = slab(0.43, 0.41, 0.05, 0.02, 6)
    seat = np.array(seat) + (0, 0, 0.47)
    fl = ([(-1, -1, 0.0), (1, -1, 0.0), (1, 1, 0.0), (-1, 1, 0.0)], [(0, 1, 2, 3)])
    return [(V, F), (seat, sf), fl]


def _hoodie(seed, cell):
    """A hooded top hung over the chair's back by its middle, one sleeve inside, the hood flopped forward."""
    N = Noise(seed)
    right = [(0.085, 0.300), (0.170, 0.285), (0.245, 0.262), (0.50, -0.030), (0.63, -0.185), (0.545, -0.255), (0.42, -0.130), (0.285, 0.020), (0.285, -0.390)]
    hood = [(-0.085, 0.300), (-0.130, 0.420), (-0.120, 0.560), (-0.02, 0.610), (0.09, 0.585), (0.135, 0.470), (0.120, 0.360)]
    ol = [(-x, y) for x, y in reversed(right)][:-1] + hood + right
    ol = ol[::-1]
    V, F, uv, n = cut(ol, lambda x, y: y > -0.385 and not (abs(x) > 0.53 and y < -0.17 and abs(abs(x) - 0.585) < 0.045), cell, seed)
    P = V.copy()
    k = 0.93
    x, y, t = V[:, 0] * k, (V[:, 1] - 0.02) * k, V[:, 2]
    a = math.radians(7)
    x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
    ridge_y, ridge_z = 0.272, 0.885                                                  # astride the back: the upper half to the seat side
    w = np.abs(y)
    P[:, 0] = x + 0.02
    P[:, 1] = ridge_y - np.sign(y) * (0.030 + 0.16 * np.minimum(w, 0.12) + 0.06 * w) - t * np.sign(y)
    P[:, 2] = ridge_z + 0.02 - np.maximum(w - 0.02, 0) * 0.94 + t
    P += 0.010 * np.stack([N.fbm(x * 7, y * 7), N.fbm(x * 7 + 5, y * 7), N.fbm(x * 7, y * 7 + 9)], 1)
    rest = np.c_[V[:, :2], V[:, 2] * 0.5]
    V1 = simulate(P, F, frames=70, rest=rest, colliders=chair_solids(), mass=0.055, tension=12.0, shear=4.0, bend=0.28, damping=4.0, bend_damp=0.5, air=1.8, quality=9, dist=0.005, self_dist=0.0042,
                  friction=26.0, self_friction=14.0)
    return dict(V=V1.astype(np.float32), F=F.astype(np.int32), uv=uv.astype(np.float32))


def hoodie(seed=3, cell=0.0135):
    return cache(STAGE, "hoodie", _hoodie, seed, cell)


def _jeans(seed, cell):
    """Jeans dropped on the seat, their legs over its front edge to the floor."""
    N = Noise(seed)
    leg = [(0.205, 0.30), (0.235, 0.10), (0.205, -0.35), (0.190, -0.76), (0.035, -0.76), (0.030, -0.30), (0.0, 0.055)]
    ol = leg + [(-x, y) for x, y in reversed(leg)][1:]
    V, F, uv, n = cut(ol[::-1], lambda x, y: y < 0.295 and y > -0.755, cell, seed)
    k = 0.94
    a = math.radians(-14)
    x0, y0 = V[:, 0] * k, V[:, 1] * k
    x, y = x0 * math.cos(a) - y0 * math.sin(a), x0 * math.sin(a) + y0 * math.cos(a)
    d = np.maximum(-(y + 0.10), 0)                                                  # beyond the front edge it hangs
    P = np.stack([x + 0.03, np.maximum(y, -0.10) * 0.88 - 0.075 - 0.26 * d, 0.515 + V[:, 2] - 0.93 * d + 0.02 * N.fbm(x * 6, y * 6)], 1)
    rest = np.c_[V[:, :2], V[:, 2] * 0.5]
    V1 = simulate(P, F, frames=70, rest=rest, colliders=chair_solids(), mass=0.075, tension=16.0, shear=6.0, bend=0.9, damping=5.0, bend_damp=0.8, air=1.6, quality=9, dist=0.005, self_dist=0.0042,
                  friction=26.0, self_friction=14.0)
    return dict(V=V1.astype(np.float32), F=F.astype(np.int32), uv=uv.astype(np.float32))


def jeans(seed=6, cell=0.0135):
    return cache(STAGE, "jeans", _jeans, seed, cell)


if __name__ == "__main__":
    import time
    import setkit as sk
    sk.reset()
    every = ("sheet", "duvet", "hoodie", "jeans")
    for n_ in [a for a in sys.argv[1:] if a in every] or every:
        t0 = time.time()
        r_ = globals()[n_]()
        P_ = r_.get("P", r_.get("V")).reshape(-1, 3)
        print(f"CLOTH {n_} {time.time() - t0:.0f} s, {len(P_)} points, box {P_.min(0).round(3)} .. {P_.max(0).round(3)}, bad {int((~np.isfinite(P_)).sum())}", flush=True)
