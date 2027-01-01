"""The hedge of the far pavement: clipped privet, still green in December, a worn place at its foot where a dog could get through.

Every leaf is a leaf. A patch of hedge (42 x 42 cm, some 90 shoots) is made in a dozen ways and set side by side, turned and mirrored;
round the gap the shoots are grown for that place alone. Behind it bare trees, roofs, the gable of the next terrace: what a camera
sees over a hedge, by night and by day.

Wind is not rendered: hedge_wind (pavement_wind.py) moves the leaves of a finished picture; for that each shoot carries how it
hangs: attribute "sway" (x, y: which way, z: how far its tip goes), and "tone", a number of its own for each leaf.
"""
import math
import random

import bpy
import numpy as np

from hospital_bay_kit import M, Mat, Noise, dup, grid, light, mesh, only, quads, rbox, span
from hospital_bay_layers import group

XH, Y0, Y1, TOP, DEEP = 7.72, -9.0, 18.6, 1.72, 0.84                                # its face, its ends, its height over the pavement, its depth
GAP = dict(y=12.75, half=0.27, high=0.50)                                            # the worn place at the foot
PATCH = 0.42


# ---------------------------------------------------------------- many thin sticks, many leaves, each in one mesh
def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def sticks(P, R, k=4):
    """P (n, s, 3) ways, R (n, s) radii -> V, F of n closed sticks with k sides."""
    n, s, _ = P.shape
    T = unit(np.gradient(P, axis=1))
    ref = np.where(np.abs(T[:, :1, 2:]) < 0.8, np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]))
    A = unit(np.cross(T, np.broadcast_to(ref, T.shape)))
    B = np.cross(T, A)
    q = np.arange(k) * 2 * math.pi / k
    V = P[:, :, None] + R[:, :, None, None] * (A[:, :, None] * np.cos(q)[None, None, :, None] + B[:, :, None] * np.sin(q)[None, None, :, None])
    f = quads(s, k, wrap_u=True)
    F = (f[None] + (np.arange(n) * s * k)[:, None, None]).reshape(-1, 4)
    return V.reshape(-1, 3), F


US = np.array([0.0, 0.22, 0.48, 0.74, 1.0])
WS = np.array([0.10, 0.82, 1.0, 0.72, 0.04])


def leaves(at, along, face, L, W, droop):
    """at (n, 3) where each is held, along (n, 3) the way it points, face (n, 3) its upper side. -> V, F (8 quads each)"""
    n = len(at)
    along = unit(along)
    side = unit(np.cross(along, face))
    up = np.cross(side, along)
    u, v = np.meshgrid(US, np.array([-1.0, 0.0, 1.0]), indexing="ij")
    w = WS[:, None] * v
    a = u[None] * L[:, None, None]
    b = w[None] * W[:, None, None] / 2
    c = np.abs(w)[None] * W[:, None, None] * 0.17 - droop[:, None, None] * L[:, None, None] * u[None] ** 2
    V = at[:, None, None] + a[..., None] * along[:, None, None] + b[..., None] * side[:, None, None] + c[..., None] * up[:, None, None]
    F = (quads(5, 3)[None] + (np.arange(n) * 15)[:, None, None]).reshape(-1, 4)
    return V.reshape(-1, 3), F


def shoots(rng, root, way, length, clip=None):
    """Privet: leaves in pairs, each pair across the last. root, way (n, 3), length (n,). -> a mesh's V, F, material index, tone, sway."""
    n = len(root)
    way = unit(way)
    s = np.linspace(0, 1, 6)
    bend = unit(rng.normal(0, 1, (n, 3)) + np.array([0, 0, 0.9])) * (length * rng.uniform(0.02, 0.22, n))[:, None]
    axis = lambda t: root[:, None] + way[:, None] * (length[:, None] * t)[..., None] + bend[:, None] * (t ** 2)[..., None]      # noqa: E731
    P = axis(np.broadcast_to(s, (n, 6)))
    V1, F1 = sticks(P, (0.00155 - 0.0010 * s)[None] * np.ones((n, 1)), 3)
    pairs = 9
    t = np.linspace(0.20, 1.0, pairs)[None] + rng.normal(0, 0.012, (n, pairs))
    at = axis(t)
    T = unit(way[:, None] + 2 * bend[:, None] * t[..., None] / np.maximum(length, 1e-3)[:, None, None])
    ref = unit(np.cross(T, unit(rng.normal(0, 1, (n, 1, 3)))))
    oth = np.cross(T, ref)
    A, D, N, LL, S = [], [], [], [], []
    for sd in (-1, 1):
        q = np.where(np.arange(pairs) % 2 == 0, 0.0, math.pi / 2)[None] + rng.normal(0, 0.25, (n, pairs))
        rad = sd * (ref * np.cos(q)[..., None] + oth * np.sin(q)[..., None])
        young = np.linspace(0.0, 1.0, pairs)[None] ** 3                              # the top pairs stand up and are smaller
        d = unit(rad * (1.0 - 0.45 * young[..., None]) + T * (0.35 + 0.75 * young[..., None]) + np.array([0, 0, 0.10]) + rng.normal(0, 0.16, (n, pairs, 3)))
        A.append(at), D.append(d), N.append(unit(T + 0.35 * np.array([0, 0, 1.0]) + rng.normal(0, 0.18, (n, pairs, 3))))
        LL.append(rng.uniform(0.027, 0.044, (n, pairs)) * (1 - 0.35 * young))
        S.append(t)
    A, D, N, LL, S = (np.concatenate(x, 1) for x in (A, D, N, LL, S))
    own = np.broadcast_to(np.arange(n)[:, None], LL.shape)
    keep = rng.random(LL.shape) > 0.07                                              # some have dropped
    if clip is not None:
        keep &= clip(A)
    A, D, N, LL, S, own = A[keep], D[keep], N[keep], LL[keep], S[keep], own[keep]
    V2, F2 = leaves(A, D, N, LL, LL * rng.uniform(0.36, 0.48, len(LL)), rng.uniform(0.02, 0.22, len(LL)))
    tone = np.concatenate([np.repeat(rng.random(n), 18), np.repeat(rng.random(len(LL)), 15)])
    hang = unit(np.cross(way, np.array([0.0, 0.0, 1.0])) + rng.normal(0, 0.5, (n, 3)))
    amp = 0.010 + 0.10 * length
    sway1 = np.stack([np.repeat(hang[:, 0], 18), np.repeat(hang[:, 1], 18), (amp[:, None] * s[None] ** 1.5).repeat(3, 1).ravel()], -1)
    sway2 = np.repeat(np.stack([hang[own, 0], hang[own, 1], amp[own] * S ** 1.5], -1), 15, 0)
    return (np.concatenate([V1, V2]), np.concatenate([F1, F2 + len(V1)]), np.concatenate([np.ones(len(F1), int), np.zeros(len(F2), int)]), tone,
            np.concatenate([sway1, sway2]))


def patch(seed):
    """One piece of clipped hedge in its own space: x along, y up, z out towards us; the shears' plane is z = 0."""
    rng = np.random.default_rng(seed)
    n = 116
    root = np.stack([rng.uniform(-PATCH / 2 - 0.02, PATCH / 2 + 0.02, n), rng.uniform(-PATCH / 2 - 0.06, PATCH / 2 - 0.02, n), rng.uniform(-0.20, -0.045, n)], -1)
    way = np.stack([rng.normal(0, 0.30, n), rng.normal(0.46, 0.28, n), np.ones(n)], -1)
    length = np.abs(root[:, 2]) / unit(way)[:, 2] + rng.normal(0, 0.014, n)
    wild = rng.random(n) < 0.10                                                     # grown out since the last time it was cut
    length = np.clip(length + wild * rng.uniform(0.02, 0.085, n), 0.05, 0.34)
    return shoots(rng, root, way, length)


def place(V, o, ex, ey, ez):
    return o + V[:, :1] * ex + V[:, 1:2] * ey + V[:, 2:] * ez


# ---------------------------------------------------------------- the whole hedge
def surface(y, z, N):
    """How far the face stands proud of its plane: shears follow a hand, not a rule."""
    return 0.042 * N.fbm(np.asarray(y) * 0.55 + 3.1, np.asarray(z) * 0.8, 3) + 0.018 * N.fbm(np.asarray(y) * 2.1, np.asarray(z) * 2.3 + 7, 2)


def hedge(zh):
    from mathutils import Matrix
    N = Noise(31)
    rng = np.random.default_rng(8)
    kinds = []
    for k in range(12):
        V, F, idx, tone, sway = patch(100 + k)
        o = mesh(f"hedge patch {k}", V, F, [M["privet"], M["privet stem"]], smooth=60, idx=idx, attrs=dict(tone=tone, sway=sway))
        o.location = (0, 0, -20)
        kinds.append(o)
    roots = []

    def put(o_, ex, ey, ez, s=1.0):
        """One patch: a place, and its three axes."""
        k = int(rng.integers(12))
        o = dup(kinds[k], name="hedge")
        if rng.random() < 0.5:
            ex = -ex
        a = rng.normal(0, 0.06)
        ex, ey = ex * math.cos(a) + ey * math.sin(a), ey * math.cos(a) - ex * math.sin(a)
        m = Matrix.Identity(4)
        for c, v in enumerate((ex * s, ey * s, ez * s, o_)):
            for r in range(3):
                m[r][c] = float(v[r])
        o.matrix_world = m
        roots.append(o)
    Xf, Yf, Zf = np.array([-1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    ys = np.arange(Y0, Y1 + 0.01, 0.375)
    for y in ys:
        for j, z in enumerate((0.33, 0.70, 1.07, 1.44)):
            y_, z_ = y + rng.normal(0, 0.03) + 0.19 * (j % 2), z + rng.normal(0, 0.025)
            if abs(y_ - GAP["y"]) < 0.86:
                continue
            lean = math.radians(rng.normal(2 - 9 * (j == 3), 4))                      # the top row leans back: the edge is round
            ez = Xf * math.cos(lean) + Zf * (math.sin(lean) + 0.30 * (j == 3))
            ez /= np.linalg.norm(ez)
            ey = unit(Zf - ez * ez[2])
            put(np.array([XH - float(surface(y_, z_, N)) + 0.05 * (j == 3) + 0.03 * (j == 0), y_, zh + z_]), np.cross(ey, ez), ey, ez, rng.uniform(0.96, 1.10))
        for j, x in enumerate((0.20, 0.56)):                                         # its top, a little higher in the middle
            y_ = y + rng.normal(0, 0.04) + 0.16 * (j % 2)
            ez = unit(Zf + Xf * (0.30 - 0.45 * j) + Yf * rng.normal(0, 0.06))
            ey = unit(Xf * -1.0 - ez * (Xf * -1.0 @ ez))
            put(np.array([XH + x, y_, zh + TOP + 0.03 * j + 0.055 * float(N.fbm(np.array(y_ * 0.6), np.array(5.0 + x), 3))]), np.cross(ey, ez), ey, ez, rng.uniform(1.0, 1.14))
    for z in (0.33, 0.70, 1.07, 1.44):                                                # its end
        for x in (0.20, 0.56):
            put(np.array([XH + x, Y1 + 0.16, zh + z + rng.normal(0, 0.03)]), Xf, Zf, Yf, 1.05)
    roots += gap(zh, N, rng)
    roots += inside(zh, rng)
    return roots


def gap(zh, N, rng):
    """The metre and a half round the worn place: grown for it, no shoot in the hole, those at its rim bent in."""
    gy, gw, gh = GAP["y"], GAP["half"], GAP["high"]
    n = 1900
    y, z = rng.uniform(gy - 0.98, gy + 0.98, n), rng.uniform(0.10, TOP - 0.02, n)
    d = rng.uniform(0.045, 0.20, n)
    hole = lambda y_, z_, k=1.0: (np.abs((y_ - gy) / (gw * k)) ** 2.4 + np.maximum(z_, 0) ** 2.4 / (gh * k) ** 2.4) ** (1 / 2.4)      # noqa: E731
    e = hole(y, z)
    ok = e > 1.02
    y, z, d, e = y[ok], z[ok], d[ok], e[ok]
    n = len(y)
    rim = np.clip(1.5 - e, 0, 0.5)[:, None] * 2
    root = np.stack([XH - surface(y, z, N) + d, y, zh + z], -1)
    way = np.stack([-np.ones(n), rng.normal(0, 0.30, n), rng.normal(0.44, 0.28, n)], -1)
    way = way * (1 - 0.35 * rim) + rim * np.stack([-0.2 * np.ones(n), (gy - y) * 1.5, -0.45 * np.ones(n)], -1)
    length = np.clip(d / np.maximum(-unit(way)[:, 0], 0.5) + rng.normal(0, 0.014, n) + (rng.random(n) < 0.12) * rng.uniform(0.02, 0.09, n), 0.05, 0.30)
    clip = lambda A: hole(A[..., 1], A[..., 2] - zh, 0.80) > 1.0                       # noqa: E731
    V, F, idx, tone, sway = shoots(rng, root, way, length, clip)
    return [mesh("hedge at the gap", V, F, [M["privet"], M["privet stem"]], smooth=60, idx=idx, attrs=dict(tone=tone, sway=sway))]


def inside(zh, rng):
    """What is behind the leaves: bare stems up from the ground, old wood, and the dark."""
    out = []
    n = int((Y1 - Y0) / 0.075)
    y = np.linspace(Y0, Y1, n) + rng.normal(0, 0.03, n)
    y = y[(np.abs(y - GAP["y"]) > GAP["half"] * 0.82) | (rng.random(n) < 0.12)]
    n = len(y)
    s = np.linspace(0, 1, 7)
    x = XH + rng.uniform(0.10, 0.52, n)
    P = np.zeros((n, 7, 3))
    P[..., 0] = x[:, None] + np.cumsum(rng.normal(0, 0.018, (n, 7)), 1) - 0.05 * s
    P[..., 1] = y[:, None] + np.cumsum(rng.normal(0, 0.022, (n, 7)), 1)
    P[..., 2] = zh - 0.02 + s * rng.uniform(0.55, 0.95, n)[:, None]
    R = rng.uniform(0.0055, 0.0135, n)[:, None] * (1.15 - 0.55 * s)
    V, F = sticks(P, R, 7)
    out.append(mesh("hedge stems", V, F, M["privet wood"], smooth=60))
    m = n * 3                                                                       # side wood: thin, all ways
    k = rng.integers(0, n, m)
    j = rng.integers(2, 6, m)
    a = P[k, j]
    d = unit(np.stack([rng.normal(-0.25, 0.7, m), rng.normal(0, 0.9, m), rng.uniform(0.1, 1.0, m)], -1)) * rng.uniform(0.15, 0.42, m)[:, None]
    Q = a[:, None] + d[:, None] * np.linspace(0, 1, 4)[None, :, None] + np.cumsum(rng.normal(0, 0.006, (m, 4, 3)), 1)
    V, F = sticks(Q, rng.uniform(0.0018, 0.0042, m)[:, None] * np.linspace(1.1, 0.5, 4), 4)
    out.append(mesh("hedge wood", V, F, M["privet wood"], smooth=60))
    g0, g1 = GAP["y"] - GAP["half"] - 0.05, GAP["y"] + GAP["half"] + 0.05
    for a_, b_, z0 in ((Y0, g0, 0.24), (g1, Y1 + 0.10, 0.24), (g0, g1, GAP["high"] + 0.08)):
        out.append(span("hedge dark", (XH + 0.215, XH + DEEP - 0.10), (a_, b_), (zh + z0, zh + TOP - 0.17), M["hedge dark"], 0))
    return out


# ---------------------------------------------------------------- trees in winter
def tree(name, at, high, seed, m):
    """Bare: a trunk, limbs, branches, twigs, each level thinner and more of them. One mesh."""
    rng = np.random.default_rng(seed)
    P = np.zeros((1, 9, 3))
    s = np.linspace(0, 1, 9)
    P[0, :, 2] = s * high * 0.62
    P[0, :, :2] = np.cumsum(rng.normal(0, high * 0.008, (9, 2)), 0)
    r0 = high * 0.0155
    lev = [(P, (r0 * (1.15 - 0.72 * s))[None], 9)]
    for n_kids, frac, lo, rise, wob, k in ((9, 0.50, 0.34, 0.95, 0.050, 7), (8, 0.46, 0.22, 0.55, 0.060, 5), (7, 0.44, 0.15, 0.30, 0.070, 4), (5, 0.50, 0.10, 0.15, 0.080, 3)):
        Pp, Rp, _ = lev[-1]
        n, sp, _ = Pp.shape
        L = np.linalg.norm(np.diff(Pp, axis=1), axis=2).sum(1)
        own = np.repeat(np.arange(n), n_kids)
        t = (np.tile((np.arange(n_kids) + 0.5) / n_kids, n) * (1 - lo) + lo + rng.normal(0, 0.03, n * n_kids)).clip(lo, 0.995) * (sp - 1)
        i = np.minimum(t.astype(int), sp - 2)
        f = (t - i)[:, None]
        a = Pp[own, i] * (1 - f) + Pp[own, i + 1] * f
        T = unit(Pp[own, i + 1] - Pp[own, i])
        side = unit(np.cross(T, unit(rng.normal(0, 1, (len(own), 3)))))
        d = unit(side * 1.0 + T * rng.uniform(0.35, 0.95, len(own))[:, None] + np.array([0, 0, 1.0]) * rise * rng.uniform(0.3, 1.0, len(own))[:, None])
        Lk = L[own] * frac * (1.18 - 0.62 * t / (sp - 1)) * rng.uniform(0.7, 1.15, len(own))
        u = np.linspace(0, 1, 6)
        Q = a[:, None] + d[:, None] * (Lk[:, None] * u)[..., None] + np.cumsum(rng.normal(0, 1, (len(own), 6, 3)), 1) * (Lk * wob)[:, None, None] * u[None, :, None]
        Q[..., 2] += 0.16 * Lk[:, None] * u ** 2
        rk = np.minimum((Rp[own, i] * (1 - f[:, 0]) + Rp[own, i + 1] * f[:, 0]) * 0.62, Lk * 0.030)
        lev.append((Q, np.maximum(rk[:, None] * (1.0 - 0.72 * u), 0.0016), k))
    V, F, at_ = [], [], 0
    for P, R, k in lev:
        v, f = sticks(P, R, k)
        V.append(v), F.append(f + at_)
        at_ += len(v)
    return mesh(name, np.concatenate(V) + np.asarray(at, float), np.concatenate(F), m, smooth=60)


# ---------------------------------------------------------------- what stands round it
def gable(x, side, y, zh, eaves, run=4.1, pitch=37.0):
    """The blind end of the next terrace, looking at us over the hedge."""
    ridge = zh + eaves + 0.05 + (run + 0.17) * math.tan(math.radians(pitch))
    xr, x2 = x - side * run, x - side * 2 * run
    V = [(x, y, -0.1), (x2, y, -0.1), (x2, y, zh + eaves + 0.02), (xr, y, ridge - 0.06), (x, y, zh + eaves + 0.02)]
    out = [mesh("gable", V, [(0, 1, 2, 3, 4) if side < 0 else (4, 3, 2, 1, 0)], M["coursed brick"], smooth=None)]
    for a, b in ((V[4], V[3]), (V[2], V[3])):
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        a = a - d * 0.045
        P = np.array([a + (0, -0.035, 0.05), b + (0, -0.035, 0.05), b + (0, -0.035, -0.13), a + (0, -0.035, -0.13), a + (0, 0.03, 0.05), b + (0, 0.03, 0.05), b + (0, 0.03, -0.13), a + (0, 0.03, -0.13)])
        out.append(mesh("bargeboard", P, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], M["door white"], smooth=None))
    return out


def verge(zh, rng_seed=5):
    """A strip of earth under the hedge behind a stone edging, and what has fallen on it."""
    rng = np.random.default_rng(rng_seed)
    N = Noise(77)
    y, x = np.meshgrid(np.arange(Y0 - 0.5, Y1 + 0.6, 0.06), np.linspace(XH - 0.13, XH + 1.3, 22), indexing="ij")
    worn = np.exp(-((y - GAP["y"]) / 0.24) ** 2)
    z = zh + 0.022 + 0.022 * N.fbm(x * 3.1, y * 3.1, 4) + 0.03 * np.clip((x - XH) / 0.3, 0, 1) * (1 - 0.9 * worn) - 0.022 * worn
    out = [mesh("verge", np.stack([x, y, z], -1).reshape(-1, 3), quads(*x.shape), M["earth"], smooth=179)]
    yy = Y0
    r = random.Random(3)
    while yy < Y1 + 0.4:
        L = r.uniform(0.86, 0.94)
        o = rbox("edging", (0.050, L - 0.006, 0.16), (XH - 0.155 + r.gauss(0, 0.004), yy + L / 2, zh - 0.045 + r.gauss(0, 0.004)), M["edging"], 0.006, 2)
        o.rotation_euler = (r.gauss(0, 0.006), r.gauss(0, 0.02), r.gauss(0, 0.006))
        out.append(o)
        yy += L
    n = 1500                                                                        # privet leaves, brown and green, most of them under the hedge
    y = rng.uniform(Y0, Y1, n)
    near = rng.random(n) < 0.72
    x = np.where(near, XH + rng.normal(0.02, 0.09, n), XH - 0.15 - rng.exponential(0.22, n))
    x = np.maximum(x, 6.05)
    gz = np.where(x > XH - 0.13, zh + 0.032, zh - 0.022 * (7.7 - x) + 0.004)
    at = np.stack([x, y, gz + rng.uniform(0, 0.006, n)], -1)
    a = rng.uniform(0, 6.283, n)
    L = rng.uniform(0.026, 0.050, n)
    V, F = leaves(at, np.stack([np.cos(a), np.sin(a), rng.normal(0.05, 0.16, n)], -1), np.stack([rng.normal(0, 0.25, n), rng.normal(0, 0.25, n), np.ones(n)], -1), L, L * rng.uniform(0.42, 0.66, n), rng.uniform(-0.25, 0.25, n))
    out.append(mesh("fallen leaves", V, F, M["fallen"], smooth=60, attrs=dict(tone=np.repeat(rng.random(n), 15))))
    return out


def mats():
    # privet: a dark shining leaf, paler below, a few gone yellow; light comes through it
    m = Mat("privet", (0.045, 0.095, 0.026), 0.34)
    tone, own = m.attr("tone"), m.rnd()
    a = m.ramp(tone, [(0.0, (0.022, 0.056, 0.018)), (0.45, (0.038, 0.088, 0.024)), (0.82, (0.064, 0.130, 0.030)), (0.935, (0.095, 0.150, 0.030)), (0.965, (0.230, 0.215, 0.040)), (0.985, (0.150, 0.085, 0.030))], "LINEAR")
    a = m.mix(m.mr(own, 0.0, 1.0, 0.0, 0.35), a, (0.030, 0.082, 0.032))
    back = m.n("ShaderNodeNewGeometry").outputs["Backfacing"]
    col = m.mix(m.mul(back, 0.75), a, (0.105, 0.155, 0.075))
    m.set(base=col, rough=m.lerp(back, 0.30, 0.55), coat=m.mul(m.inv(back), 0.35), coat_rough=0.16)
    m.bump(m.noise(m.obj(), 260.0, 2.0, 0.5), 0.25, 0.0006)
    t, mx = m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
    m.put(t.inputs["Color"], m.mix(0.6, a, (0.130, 0.240, 0.030)))
    mx.inputs[0].default_value = 0.30
    m.nt.links.new(m.b.outputs[0], mx.inputs[1])
    m.nt.links.new(t.outputs[0], mx.inputs[2])
    m.surface(mx.outputs[0])
    Mat("privet stem", (0.070, 0.085, 0.038), 0.6)
    w = Mat("privet wood", (0.105, 0.098, 0.078), 0.85)
    p = w.world()
    w.set(base=w.mix(w.mr(w.noise(p, 60.0, 4.0, 0.65), 0.35, 0.68, 0.0, 1.0), (0.060, 0.056, 0.046), (0.150, 0.145, 0.118)))
    Mat("hedge dark", (0.006, 0.009, 0.005), 0.95, spec=0.05)
    b = Mat("bark", (0.055, 0.056, 0.048), 0.9)
    p = b.world()
    b.set(base=b.mix(b.mr(b.noise(p, 14.0, 5.0, 0.66), 0.36, 0.66, 0.0, 1.0), (0.036, 0.036, 0.032), (0.078, 0.088, 0.066)))
    b.bump(b.noise(b.move(p, (1, 1, 0.25)), 60.0, 4.0, 0.7), 0.7, 0.006)
    e = Mat("earth", (0.050, 0.044, 0.036), 0.92)
    p = e.world()
    moss = e.mr(e.noise(p, 3.4, 5.0, 0.66), 0.50, 0.64, 0.0, 0.85)
    e.set(base=e.mix(moss, e.mix(e.mr(e.noise(p, 40.0, 5.0, 0.7), 0.35, 0.7, 0.0, 1.0), (0.030, 0.026, 0.022), (0.082, 0.072, 0.058)), (0.040, 0.066, 0.022)), coat=0.15, coat_rough=0.3)
    e.bump(e.add(e.noise(p, 90.0, 5.0, 0.72), e.mul(e.noise(p, 22.0, 3.0), 1.4)), 0.9, 0.008)
    g = Mat("edging", (0.300, 0.310, 0.280), 0.88)
    p = g.world()
    g.set(base=g.mix(g.mr(g.noise(p, 7.0, 5.0, 0.66), 0.36, 0.66, 0.0, 1.0), (0.130, 0.145, 0.110), (0.330, 0.335, 0.305)))
    g.bump(g.noise(p, 180.0, 4.0, 0.7), 0.8, 0.002)
    f = Mat("fallen", (0.110, 0.070, 0.035), 0.5)
    f.set(base=f.ramp(f.attr("tone"), [(0.0, (0.050, 0.034, 0.022)), (0.4, (0.120, 0.066, 0.030)), (0.7, (0.170, 0.120, 0.045)), (0.85, (0.060, 0.082, 0.026)), (1.0, (0.190, 0.160, 0.060))]), coat=0.5, coat_rough=0.15)


def build(zh, eaves, xr):
    """zh: the pavement's height at the back. Builds hedge, verge, trees, the blind end of the terrace, roofs far behind."""
    mats()
    hedge(zh)
    verge(zh)
    mesh("field", [(XH + 1.2, -40, zh), (60, -40, zh + 0.1), (60, 60, zh + 0.1), (XH + 1.2, 60, zh)], [(0, 1, 2, 3)], M["earth"], smooth=None)
    for k, (x, y, h, s) in enumerate(((12.6, 15.8, 9.5, 2), (17.5, 9.5, 11.5, 5), (11.9, 4.2, 8.0, 9), (21.0, 20.5, 12.5, 12), (24.0, 2.0, 11.0, 14), (15.2, -6.5, 9.0, 21))):
        tree(f"tree {k}", (x, y, zh - 0.1), h, s, M["bark"])
    gable(xr, -1, Y1 + 0.95, zh, eaves)


if __name__ == "__main__":
    for k in range(3):
        V, F, idx, tone, sway = patch(100 + k)
        print("PATCH", k, len(V), "points", len(F), "faces", V.min(0).round(3), V.max(0).round(3))
