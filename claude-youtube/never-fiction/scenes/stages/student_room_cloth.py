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

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from hospital_bay_cloth import simulate
from hospital_bay_kit import Noise, cache, quads, smooth

STAGE = "student_room"
BED = dict(L=1.90, W=0.90, top=0.0, thick=0.17, r=0.05)


def slab(L, W, t, r, n=10):
    """A mattress as a closed skin with round edges: (V, F), top at 0."""
    from hospital_bay_kit import round_rect
    rings = []
    for q in np.linspace(0, math.pi / 2, 6):
        k = r * (1 - math.sin(q))
        rings.append([(x, y, -t + r * (1 - math.cos(q)) * 1.0 if False else -t + r - r * math.sin(q) * 1.0 + 0.0) for x, y in round_rect(L - 2 * r * (1 - math.cos(q)) if False else L - 2 * (r - r * math.cos(math.pi / 2 - q)), W - 2 * (r - r * math.cos(math.pi / 2 - q)), 0.09, n)])
    rings = rings[::-1]
    up = []
    for q in np.linspace(0, math.pi / 2, 7):
        i = r - r * math.cos(q)
        up.append([(x, y, -r + r * math.sin(q)) for x, y in round_rect(L - 2 * i, W - 2 * i, 0.09, n)])
    R = np.array(rings + up, np.float32)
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
def _duvet(seed, w, h, cell, press):
    """A single duvet in its cover, thrown back towards the head and the wall: somebody was sitting here."""
    N = Noise(seed)
    V, F, flat, uv, n = bag(w, h, cell, 0.030, N)
    # laid askew over the head half of the bed, its foot corner turned back
    a = math.radians(-9)
    c, s = math.cos(a), math.sin(a)
    x, y, z = V[:, 0] * 0.90, V[:, 1] * 0.90, V[:, 2]
    P = np.stack([x * c - y * s + 0.30, x * s + y * c - 0.10, z + 0.10 + 0.05 * N.fbm(x * 2.5 + 4, y * 2.5)], 1)
    fold = smooth(-0.30, -0.62, P[:, 0] + 0.55 * P[:, 1])                            # the corner by the sitter's place goes up and over
    P[:, 2] += 0.16 * np.sin(np.pi * np.clip(fold, 0, 1)) + 0.05 * fold
    P[:, 0] += fold * 0.34
    P[:, 1] -= fold * 0.10
    pins, end = {}, P.copy()

    def grab(cu, cv, r, mv):
        d = np.hypot(flat[:, 0] - cu, flat[:, 1] - cv)
        wgt = smooth(r, r * 0.4, d)
        for i in np.nonzero(wgt > 0.05)[0]:
            pins[int(i)] = max(float(wgt[i]), pins.get(int(i), 0.0))
        end[:] = end + wgt[:, None] * np.array(mv)
    grab(-0.45, 0.42, 0.16, (0.34, -0.22, 0.10))
    grab(0.05, 0.50, 0.13, (0.10, -0.24, 0.07))
    grab(0.55, -0.20, 0.13, (-0.14, 0.09, 0.04))
    mv, mf = slab(BED["L"], BED["W"], BED["thick"], BED["r"])
    wall = [(-1.3, -0.49, -0.6), (1.3, -0.49, -0.6), (1.3, -0.49, 1.0), (-1.3, -0.49, 1.0)]
    fl = [(-2, -2, -0.48), (2, -2, -0.48), (2, 2, -0.48), (-2, 2, -0.48)]
    V1 = simulate(P, F, frames=64, pins=pins, end=end, move=(3, 20), release=25, rest=flat, colliders=[(mv, mf), (fl, [(0, 1, 2, 3)])], mass=0.0022, tension=7.0, shear=2.4, bend=0.045,
                  damping=2.5, bend_damp=0.15, air=1.2, quality=8, dist=0.006, self_dist=0.005, friction=20.0, self_friction=10.0, pressure=press)
    del wall
    return dict(V=V1.astype(np.float32), F=F.astype(np.int32), uv=uv.astype(np.float32))


def duvet(seed=5, w=1.92, h=1.32, cell=0.022, press=24.0):
    return cache(STAGE, "duvet", _duvet, seed, w, h, cell, press)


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


def chair_solids():
    """What the clothes fall over: the seat, the back and a strip of floor, as closed boxes with a little roundness."""
    def box(x0, x1, y0, y1, z0, z1):
        V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        return V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    V, F = slab(0.42, 0.042, 0.34, 0.019, 6)                                        # the back's top edge, round
    V = np.array(V)
    lean = math.radians(-9)
    c, s = math.cos(lean), math.sin(lean)
    V = np.stack([V[:, 0], V[:, 1] * c - V[:, 2] * s + 0.215 + 0.055, V[:, 1] * s + V[:, 2] * c + 0.86], 1)
    seat, sf = slab(0.43, 0.41, 0.05, 0.02, 6)
    seat = np.array(seat) + (0, 0, 0.47)
    fl = ([(-1, -1, 0.0), (1, -1, 0.0), (1, 1, 0.0), (-1, 1, 0.0)], [(0, 1, 2, 3)])
    del box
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
