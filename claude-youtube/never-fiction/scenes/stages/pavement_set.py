"""The street: two rows of brick terraces, a wet road between them, closed shops across its far end. Nobody's street: no name, no number.

Metres. The camera looks along +y. Kerb face of the near pavement at x = 0 (the road is x 0 .. 5.8, its gutters at z = 0), house
fronts at x = -1.9 (looking to +x) and at x = 7.7 (looking to -x), y -9 .. 48; the shops stand at y = 58 and look back at us.
Every brick of the near houses is a brick: laid in Flemish bond, a little askew, with worn edges, in its mortar.
"""
import math
import random

import bpy
import numpy as np

import pavement_hedge as hedge
from hospital_bay_kit import M, Mat, Noise, dup, grid, holder, lathe, light, loft, mesh, prism, quads, rbox, round_rect, span, tube
from hospital_bay_layers import group
from pavement_mats import LAMP, lit_cloth

ROAD, XL, XR, ZK, FALL = 5.8, -1.9, 7.7, 0.118, 0.022
Y0, UNIT, N_LEFT, YS = -9.0, 4.5, 13, 58.0
LAMPS = {"lamp far": (-0.62, 27.0, 1, 2600.0), "lamp end": (8.4, 52.4, -1, 2800.0), "lamp near": (6.35, -6.5, -1, 3600.0), "lamp hedge": (6.22, 15.4, -1, 2600.0)}      # post, side of its arm, watts
ZH = ZK + FALL * 1.9                                                                # the ground at the house wall
COURSE = 0.075


def ground(x, y):
    """Height of the road at a place."""
    return 0.070 * (1 - ((np.clip(x, 0, ROAD) - ROAD / 2) / (ROAD / 2)) ** 2)


# ---------------------------------------------------------------- bricks, flags: many small stones in one mesh
def tiles(name, B, m, frame, near=True, flip=False, r=0.0035, deep=0.011, seed=0, tilt=0.006, parent=None, edge=1, wear=1.0):
    """B: rows (u0, u1, v0, v1, out, tone, kind, age). frame(u, v, d) -> world. near: worn round edges, else plain.
    edge: points along a side between its corners (a flag needs more than a brick, or one chip opens the whole joint); wear: of chips."""
    B = np.asarray(B, float)
    if not len(B):
        return None
    rng = np.random.RandomState(seed)
    n = len(B)
    u0, u1, v0, v1, out, tone, kind, age = B.T
    w, h = u1 - u0, v1 - v0
    tu, tv = rng.normal(0, tilt, n), rng.normal(0, tilt, n)
    if near:
        c = np.minimum(r * 1.5, 0.22 * np.minimum(w, h))
        q = np.linspace(0, 1, edge + 2)
        lx, ly = [c + (w - 2 * c) * t for t in q], [c + (h - 2 * c) * t for t in q]
        px = np.stack(lx + [w] * len(q) + lx[::-1] + [0 * w] * len(q), 1)
        py = np.stack([0 * h] * len(q) + ly + [h] * len(q) + ly[::-1], 1)
        a_, o_ = [0.5] + [0.0] * edge + [-0.5], [1.0] * len(q)
        ix, iy = np.array(a_ + [-v for v in o_] + a_[::-1] + o_), np.array(o_ + a_ + [-v for v in o_] + a_[::-1])
        k = 4 * len(q)
        chip = np.minimum(rng.exponential(0.42, (n, k)), 2.6) * wear
        nz = rng.normal(0, 1, (n, k, 3))
        rings = [(px, py, np.full((n, k), -deep)),
                 (px + ix * 0.0004 + nz[..., 0] * 0.00035, py + iy * 0.0004 + nz[..., 1] * 0.00035, np.full((n, k), -r * 0.75) - chip * r * 0.25),
                 (px + ix * r * (0.75 + chip), py + iy * r * (0.75 + chip), nz[..., 2] * 0.0003)]
    else:
        k = 4
        px, py = np.stack([0 * w, w, w, 0 * w], 1), np.stack([0 * h, 0 * h, h, h], 1)
        rings = [(px, py, np.full((n, k), -deep)), (px, py, np.zeros((n, k)))]
    P = np.stack([np.stack(q, -1) for q in rings], 1)                               # n, rings, k, (x, y, d)
    R = P.shape[1]
    mid = np.stack([w / 2, h / 2, np.zeros(n)], -1)[:, None]
    P = np.concatenate([P.reshape(n, R * k, 3), mid], 1)
    d = P[..., 2] + out[:, None] + tu[:, None] * (P[..., 0] - w[:, None] / 2) + tv[:, None] * (P[..., 1] - h[:, None] / 2)
    X, Y, Z = frame(P[..., 0] + u0[:, None], P[..., 1] + v0[:, None], d)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    f = []
    for a in range(R - 1):
        for i in range(k):
            j = (i + 1) % k
            f += [(a * k + i, a * k + j, (a + 1) * k + j), (a * k + i, (a + 1) * k + j, (a + 1) * k + i)]
    f += [((R - 1) * k + i, (R - 1) * k + (i + 1) % k, R * k) for i in range(k)]
    f = np.array(f)
    if flip:
        f = f[:, ::-1]
    F = (f[None] + (np.arange(n) * (R * k + 1))[:, None, None]).reshape(-1, 3)
    per = R * k + 1
    return mesh(name, V, F, m, smooth=30.0, attrs=dict(tone=np.repeat(tone, per), kind=np.repeat(kind, per), age=np.repeat(age, per)), parent=parent)


def lay(a, b, zc, holes):
    """What is left of one course between a and b when the openings are taken out."""
    segs = [(a, b)]
    for h0, h1, z0, z1 in holes:
        if z0 < zc < z1:
            new = []
            for p, q in segs:
                if h1 <= p or h0 >= q:
                    new.append((p, q))
                    continue
                if h0 - p > 0.01:
                    new.append((p, h0))
                if q - h1 > 0.01:
                    new.append((h1, q))
            segs = new
    return segs


def bond(p, q, off):
    """Flemish: a stretcher, a header, a stretcher ... cut to fit, no slivers."""
    P, out = 0.3375, []
    at = p - ((p - off) % P)
    while at < q:
        for L in (0.215, 0.1025):
            s, e = max(at, p), min(at + L, q)
            if e - s > 0.034:
                out.append([s, e])
            elif e > s and out and s - out[-1][1] < 0.02:
                out[-1][1] = e
            at += L + 0.010
    return out


# ---------------------------------------------------------------- what is in a house front
DOOR, WIN, UP1, UP2 = (0.42, 1.36, 0.0, 2.475), (2.02, 3.62, 0.825, 2.325), (2.20, 3.44, 3.525, 4.950), (0.44, 1.34, 3.525, 4.950)
EAVES = 5.55


def openings(y, flip):
    out = []
    for a, b, c, d in (DOOR, WIN, UP1, UP2):
        if flip:
            a, b = UNIT - b, UNIT - a
        out.append((y + a, y + b, c, d))
    return out


def row(name, x, side, y0, n, near, seed, painted=(), rendered=()):
    """A row of n houses from y0. side: +1 looks to +x, -1 to -x. near(house) -> real bricks with worn edges."""
    rng = random.Random(seed)
    frame = (lambda u, v, d: (x + side * d, u, v))
    fl = side < 0
    bands = {True: [], False: []}
    V, F, RV, RF = [], [], [], []

    def quad(A, Q, pts):
        k = len(A)
        A += pts
        Q.append((k, k + 1, k + 2, k + 3) if not fl else (k + 3, k + 2, k + 1, k))
    for i in range(n):
        a, b = y0 + i * UNIT, y0 + (i + 1) * UNIT
        ops = openings(a, i % 2 == 1)
        cut = []
        for k, (p, q, c, d) in enumerate(ops):
            cut.append((p, q, c, d))
            cut.append((p - 0.115, q + 0.115, d, d + 0.225))                         # lintel
            if k:
                cut.append((p - 0.075, q + 0.075, c - 0.150, c))                     # sill
        age = rng.uniform(0.35, 1.0)
        kind0 = 2 if i in painted else 0
        k = 0
        for c in range(-2, int(EAVES / COURSE) + 1):
            zc = c * COURSE
            blue = c < 4 or c in (39, 40)
            out = 0.0
            if c < 4:
                out = 0.022
            elif c == 4:
                out = 0.011
            elif c in (39, 40):
                out = 0.014
            top = int(EAVES / COURSE) - c
            if top < 4:
                out = 0.020 * (4 - top)
            if i in rendered and not blue and top >= 4:
                continue
            for p, q in lay(a, b, zc + 0.03, cut):
                for j, (s, e) in enumerate(bond(p, q, a + (0.16875 if c % 2 else 0.0))):
                    o = out
                    if top == 4 and j % 2:
                        o += 0.030                                                  # a dentil course under the eaves
                    bands[bool(near(i))].append((s, e, zc + ZH, zc + 0.065 + ZH, o + rng.gauss(0, 0.0009), rng.random(), 1 if blue else kind0, age))
                    k += 1
        # the mortar behind, or the render in front
        us = sorted({a, b} | {q for h in ops for q in h[:2]})
        zs = sorted({-0.16, EAVES} | {q for h in ops for q in h[2:]})
        for p, q in zip(us, us[1:]):
            for c, d in zip(zs, zs[1:]):
                if any(h[0] < (p + q) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in ops):
                    continue
                e = -0.0052
                quad(V, F, [(x + side * e, p, c + ZH), (x + side * e, q, c + ZH), (x + side * e, q, d + ZH), (x + side * e, p, d + ZH)])
                if i in rendered and d > 0.3:
                    c0 = max(c, 0.35)
                    quad(RV, RF, [(x + side * 0.012, p, c0 + ZH), (x + side * 0.012, q, c0 + ZH), (x + side * 0.012, q, d + ZH), (x + side * 0.012, p, d + ZH)])
        for k, h in enumerate(ops):                                                 # the returns of each opening
            p, q, c, d = h
            c0, d0 = c + ZH, d + ZH
            i0, i1 = x, x - side * 0.13
            for A in ([(i0, p, c0), (i1, p, c0), (i1, p, d0), (i0, p, d0)], [(i1, q, c0), (i0, q, c0), (i0, q, d0), (i1, q, d0)], [(i0, p, d0), (i1, p, d0), (i1, q, d0), (i0, q, d0)], [(i1, p, c0), (i0, p, c0), (i0, q, c0), (i1, q, c0)]):
                quad(V, F, A)
            part = holder(f"{name} {i} opening", (x, (p + q) / 2, ZH), 90 if side > 0 else -90)
            fine = bool(near(i))
            if k == 0:
                door(part, q - p, d, rng, fine)
            else:
                window(part, q - p, c, d, rng, fine, up=k > 1, lit=LIT.get((name, i, k)))
    for nr, B in bands.items():
        if B:
            tiles(f"{name} bricks {'near' if nr else 'far'}", B, M["brick"], frame, nr, fl, seed=seed)
    mesh(f"{name} mortar", V, F, M["mortar"], smooth=None)
    if RV:
        mesh(f"{name} render", RV, RF, M["render"], smooth=None)
    roof(name, x, side, y0, n, seed)


LIT = {("left", 4, 2): ((0.42, 0.66, 1.00), 1.5), ("left", 6, 1): ((0.96, 1.00, 0.90), 1.1), ("right", 1, 3): ((0.66, 0.58, 1.00), 0.8)}      # who is still awake: (row, house, opening)


def window(h, w, z0, z1, rng, fine, up=False, lit=None):
    """A plastic window in an old hole: frame, one or two lights that open, curtains somebody has drawn. The street is at -y.
    lit: (colour, strength) of a lamp left on behind the curtain."""
    seg = 2 if fine else 1
    r = 0.004 if fine else 0.0
    f, a, b = M["upvc"], 0.066, 0.128
    t = 0.058
    for x in (-w / 2 + t / 2, w / 2 - t / 2):
        span("win jamb", (x - t / 2, x + t / 2), (a, b), (z0, z1), f, r, seg, h)
    for z in (z0 + t / 2, z1 - t / 2):
        span("win head", (-w / 2, w / 2), (a, b), (z - t / 2, z + t / 2), f, r, seg, h)
    mid = 0.0 if w < 1.0 else w * rng.choice((-0.16, 0.0, 0.16))
    tr = z1 - 0.36 if rng.random() < 0.7 else None
    if w >= 1.0:
        span("win mullion", (mid - 0.030, mid + 0.030), (a, b), (z0, z1), f, r, seg, h)
    lights = [(-w / 2 + t, mid - 0.030 if w >= 1.0 else w / 2 - t), (mid + 0.030, w / 2 - t)][:2 if w >= 1.0 else 1]
    if tr:
        span("win transom", (-w / 2, w / 2), (a, b), (tr - 0.028, tr + 0.028), f, r, seg, h)
    for k, (p, q) in enumerate(lights):
        for c, d in ([(z0 + t, tr - 0.028), (tr + 0.028, z1 - t)] if tr else [(z0 + t, z1 - t)]):
            if fine and (k == 1 or d == z1 - t):                                    # a sash of its own stands a little proud
                e = 0.042
                for s in ((p, p + e, c, d), (q - e, q, c, d), (p, q, c, c + e), (p, q, d - e, d)):
                    span("sash", s[:2], (a - 0.016, a + 0.03), s[2:], f, 0.005, 2, h)
            g = mesh("pane", [(p, a + 0.032 + rng.uniform(-.002, .002), c), (q, a + 0.032 + rng.uniform(-.002, .002), c), (q, a + 0.032 + rng.uniform(-.002, .002), d), (p, a + 0.032 + rng.uniform(-.002, .002), d)], [(0, 1, 2, 3)], M["house glass"], smooth=None, parent=h)
            del g
    stone = M["lintel stone"]
    span("lintel", (-w / 2 - 0.112, w / 2 + 0.112), (-0.016, 0.10), (z1 + 0.002, z1 + 0.222), stone, 0.006, 3, h)
    s = rbox("sill", (w + 0.144, 0.185, 0.118), (0, 0.022, z0 - 0.070), stone, 0.010, 3, rot=(math.radians(5), 0, 0), parent=h)
    del s
    # behind the glass
    kind = rng.choice(("drawn", "drawn", "nets", "nets", "gap")) if up else rng.choice(("drawn", "nets", "nets"))
    col = M[rng.choice(("drape teal", "drape plum", "drape grey", "drape blue"))]
    n, ph = 90 if fine else 40, rng.uniform(0, 9)

    def cloth(nm, x0, x1, m, y, amp, waves, z_lo):
        u = np.linspace(0, 1, n)
        fold = amp * np.sin(2 * np.pi * waves * u + ph + 0.8 * np.sin(5 * u + ph)) * (0.6 + 0.4 * np.sin(9 * u + ph * 2))
        P = np.zeros((2, n, 3))
        P[..., 0] = x0 + (x1 - x0) * u
        P[..., 1] = y + fold
        P[0, :, 2], P[1, :, 2] = z_lo, z1
        grid(nm, P, m, smooth=179, parent=h)
    if lit:
        nm = "lit cloth %.2f %.2f %.2f" % lit[0]
        cloth("drape", -w / 2, w / 2, M[nm] if nm in M else lit_cloth(nm, *lit), 0.215, 0.026, 6.5 * w, z0 - 0.2)
        group("homes", *[o for o in h.children if o.name.startswith("drape")])
    elif kind == "nets":
        cloth("nets", -w / 2, w / 2, M["nets"], 0.190, 0.010, 11 * w, z0 + 0.02)
    elif kind == "drawn":
        cloth("drape", -w / 2, w / 2, col, 0.215, 0.026, 6.5 * w, z0 - 0.2)
    else:
        cloth("drape", -w / 2, -w * 0.10, col, 0.215, 0.030, 4 * w, z0 - 0.2)
        cloth("drape", w * 0.16, w / 2, col, 0.215, 0.030, 3.2 * w, z0 - 0.2)
    mesh("room dark", [(-w / 2 - .3, 0.55, z0 - .3), (w / 2 + .3, 0.55, z0 - .3), (w / 2 + .3, 0.55, z1 + .3), (-w / 2 - .3, 0.55, z1 + .3)], [(0, 1, 2, 3)], M["void"], smooth=None, parent=h)


def door(h, w, z1, rng, fine):
    """A panelled front door over one stone step, a light above it, a letter flap; no number."""
    col = M[rng.choice(("door green", "door red", "door blue", "door white", "door black"))]
    f, r = M["upvc"] if rng.random() < 0.5 else M["door white"], 0.004 if fine else 0.0
    zs = 0.155
    span("step", (-w / 2 - 0.10, w / 2 + 0.10), (-0.30, 0.13), (-0.10, zs - 0.012), M["step stone"], 0.014, 4, h)
    t = 0.060
    for x in (-w / 2 + t / 2, w / 2 - t / 2):
        span("door jamb", (x - t / 2, x + t / 2), (0.050, 0.130), (zs - 0.02, z1), f, r, 2, h)
    zl = 2.130
    for z in (zl, z1 - t / 2):
        span("door head", (-w / 2, w / 2), (0.050, 0.130), (z - t / 2, z + t / 2), f, r, 2, h)
    a, b = -w / 2 + t + 0.003, w / 2 - t - 0.003
    c, d = zs, zl - t / 2 - 0.003
    span("door leaf", (a, b), (0.092, 0.122), (c, d), col, 0.0, parent=h)
    st = 0.105
    for p, q, s, e in ((a, a + st, c, d), (b - st, b, c, d), (a, b, c, c + 0.19), (a, b, c + 0.80, c + 0.95), (a, b, d - 0.11, d), (-0.045, 0.045, c, d)):
        span("door rail", (p, q), (0.078, 0.100), (s, e), col, 0.0035 if fine else 0.0, 2, h)
    if fine:
        for p, q in ((a + st, -0.045), (0.045, b - st)):
            for s, e in ((c + 0.19, c + 0.80), (c + 0.95, d - 0.11)):
                span("door panel", (p + 0.022, q - 0.022), (0.083, 0.095), (s + 0.022, e - 0.022), col, 0.006, 3, h)
    span("letter plate", (-0.135, 0.135), (0.070, 0.079), (c + 0.845, c + 0.905), M["chrome"], 0.003, 2, h)
    span("letter flap", (-0.110, 0.110), (0.066, 0.071), (c + 0.855, c + 0.897), M["chrome"], 0.002, 2, h)
    lathe("door knob", [(0, 0), (0.012, 0), (0.012, 0.018), (0.024, 0.028), (0.029, 0.042), (0.024, 0.055), (0, 0.060)], M["chrome"], 28, parent=h, loc=(b - st / 2, 0.079, c + 0.985), rot=(math.pi / 2, 0, 0))
    mesh("fanlight", [(-w / 2 + t, 0.092, zl + t / 2), (w / 2 - t, 0.090, zl + t / 2), (w / 2 - t, 0.092, z1 - t), (-w / 2 + t, 0.093, z1 - t)], [(0, 1, 2, 3)], M["house glass"], smooth=None, parent=h)
    mesh("hall dark", [(-w / 2, 0.40, zl), (w / 2, 0.40, zl), (w / 2, 0.40, z1 + .1), (-w / 2, 0.40, z1 + .1)], [(0, 1, 2, 3)], M["void"], smooth=None, parent=h)
    span("lintel", (-w / 2 - 0.112, w / 2 + 0.112), (-0.016, 0.10), (z1 + 0.002, z1 + 0.222), M["lintel stone"], 0.006, 3, h)


def roof(name, x, side, y0, n, seed):
    """Slates, a gutter, downpipes every second house, chimneys with their pots against the sky."""
    y1, ze, pitch, run = y0 + n * UNIT, ZH + EAVES, math.radians(37), 4.1
    rows = int(run / math.cos(pitch) / 0.20)
    V, UV = [], []
    for k in range(rows + 1):
        d = -0.17 + k * 0.20 * math.cos(pitch)
        z = ze + 0.05 + k * 0.20 * math.sin(pitch)
        for lift in ((0.012, 0.0) if k else (0.0,)):
            for y in (y0 - 0.05, y1 + 0.05):
                V.append((x - side * d, y, z + (0.010 if lift else 0.0)))
                UV.append((y, k * 0.20))
    m = len(V) // 2
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)]
    mesh(f"{name} slates", V, F if side > 0 else [f[::-1] for f in F], M["slate"], smooth=None, uv=UV)
    zr, xr = ze + 0.05 + rows * 0.20 * math.sin(pitch), x - side * (-0.17 + rows * 0.20 * math.cos(pitch))
    tube(f"{name} ridge", [(xr, y0 - 0.05, zr), (xr, y1 + 0.05, zr)], 0.085, M["slate"], seg=10)
    xg = x + side * 0.155
    a = np.linspace(math.pi, 2 * math.pi, 9)
    sec = [(0.056 * math.cos(q), 0.056 * math.sin(q)) for q in a] + [(0.052 * math.cos(q), 0.052 * math.sin(q)) for q in a[::-1]]
    loft(f"{name} gutter", [[(xg + p, y, ze + 0.045 + q) for p, q in sec] for y in np.linspace(y0, y1, 2 * n + 1)], M["gutter black"], smooth=40)
    for k in range(0, n + 1, 2):
        y = y0 + k * UNIT + 0.06
        tube(f"{name} downpipe", [(xg, y, ze), (xg, y, ze - 0.10), (x + side * 0.062, y, ze - 0.34), (x + side * 0.062, y, ZH + 0.13), (x + side * 0.15, y, ZH + 0.05)], 0.034, M["gutter black"], bend=0.05, seg=16)
        for z in (ZH + 0.9, ZH + 2.7, ZH + 4.5):
            lathe("pipe collar", [(0.034, -0.03), (0.041, -0.028), (0.041, 0.028), (0.034, 0.03)], M["gutter black"], 24, loc=(x + side * 0.062, y, z))
            span("pipe lug", (x + side * 0.0, x + side * 0.05) if side > 0 else (x - 0.05, x), (y - 0.055, y + 0.055), (z - 0.012, z + 0.012), M["gutter black"], 0.003, 1)
    rng = random.Random(seed + 5)
    for k in range(1, n + 1, 2):
        y = y0 + k * UNIT
        cx = xr
        rbox("stack", (0.62, 1.10, 1.45), (cx, y, zr + 0.35), M["coursed brick"], 0.0)
        for e, (g, hh) in enumerate(((0.05, 0.075), (0.10, 0.075))):
            rbox("stack head", (0.62 + 2 * g, 1.10 + 2 * g, hh), (cx, y, zr + 1.075 + 0.075 * e), M["coursed brick"], 0.0)
        for j in range(4):
            lathe("pot", [(0.095, 0), (0.090, 0.05), (0.078, 0.30), (0.088, 0.34), (0.088, 0.37), (0.066, 0.37), (0.060, 0.10)], M["pot clay"], 18, loc=(cx + rng.uniform(-.02, .02), y - 0.39 + 0.26 * j, zr + 1.19), rot=(rng.uniform(-.03, .03), rng.uniform(-.03, .03), 0))
        if rng.random() < 0.5:                                                      # a television aerial
            tube("mast", [(cx, y + 0.57, zr + 0.3), (cx, y + 0.57, zr + 2.5)], 0.016, M["zinc"], seg=8)
            tube("boom", [(cx - 0.45, y + 0.57, zr + 2.45), (cx + 0.45, y + 0.57, zr + 2.45)], 0.008, M["zinc"], seg=6)
            for j in range(9):
                tube("rod", [(cx - 0.42 + 0.105 * j, y + 0.57 - 0.16, zr + 2.45), (cx - 0.42 + 0.105 * j, y + 0.57 + 0.16, zr + 2.45)], 0.0035, M["zinc"], seg=5)


# ---------------------------------------------------------------- the ground
def street():
    n = 29
    xs = np.linspace(-0.02, ROAD + 0.02, n)
    ys = np.concatenate([np.linspace(-10, 20, 121), np.linspace(20.5, 50, 60)])
    N = Noise(12)
    G = np.zeros((len(ys), n, 3))
    X, Y = np.meshgrid(xs, ys)
    G[..., 0], G[..., 1] = X, Y
    G[..., 2] = ground(X, Y) + 0.007 * N.fbm(X * 0.9 + 3, Y * 0.5, 3)
    G[..., 2] -= 0.008 * np.exp(-((X - 1.35) / 0.28) ** 2) + 0.008 * np.exp(-((X - 4.45) / 0.28) ** 2)
    G[:, :2, 2] = np.minimum(G[:, :2, 2], 0.002)
    mesh("road", G.reshape(-1, 3), quads(len(ys), n), M["asphalt"], smooth=179)
    mesh("cross road", [(-40, 50, 0.0), (50, 50, 0.0), (50, 56.2, 0.0), (-40, 56.2, 0.0)], [(0, 1, 2, 3)], M["asphalt"], smooth=None)
    for s, x0 in ((1, 0.0), (-1, ROAD)):                                            # s: the pavement lies at -s
        rng = random.Random(4 + s)
        # the gutter's two rows of blue pavers
        B = []
        for r_ in range(2):
            y = -6.0 + 0.11 * r_
            while y < (26 if s > 0 else 20):
                B.append((0.004 + 0.112 * r_, 0.109 + 0.112 * r_, y, y + 0.217, 0.0045 + 0.010 * r_ + rng.gauss(0, 0.0011), rng.random(), 1, 0.5))
                y += 0.226
        if s > 0:
            tiles("gutter pavers", B, M["blue paver"], lambda u, v, d: (u, v, d), True, False, r=0.005, deep=0.03, seed=3, tilt=0.010)
        else:
            tiles("gutter pavers far", [(ROAD - b[1], ROAD - b[0], *b[2:]) for b in B], M["blue paver"], lambda u, v, d: (u, v, d), True, False, r=0.005, deep=0.03, seed=4, tilt=0.010)
        # kerb stones
        y = -6.0
        while y < 48:
            L = rng.uniform(0.82, 1.12)
            kerb(x0, y + 0.004, y + L - 0.004, s, rng, fine=(y < 12 and s > 0))
            y += L
        # flags
        B, widths = [], ((0.305, 0.905), (0.913, 1.513), (1.521, 1.90))
        for j, (a, b) in enumerate(widths):
            y = -6.0 - 0.31 * j
            while y < 48:
                L = 0.75 if rng.random() < 0.8 else 0.60
                B.append((a, b, y, y + L - 0.008, rng.gauss(0, 0.0022), rng.random(), 0, 0.5))
                y += L
        if s > 0:
            B = [(-b[1], -b[0], *b[2:]) for b in B]
            tiles("flags", B, M["flag"], lambda u, v, d: (u, v, ZK + FALL * -u + d), True, False, r=0.006, deep=0.045, seed=7, tilt=0.0036, edge=9, wear=0.55)
            mesh("bed", [(-1.95, -10, ZK - 0.010 + FALL * 1.95), (-0.02, -10, ZK - 0.012), (-0.02, 50, ZK - 0.012), (-1.95, 50, ZK - 0.010 + FALL * 1.95)], [(0, 1, 2, 3)], M["joint sand"], smooth=None)
        else:
            B = [(ROAD + b[0], ROAD + b[1], *b[2:]) for b in B]
            tiles("flags far", B, M["flag"], lambda u, v, d: (u, v, ZK + FALL * (u - ROAD) + d), True, False, r=0.006, deep=0.045, seed=8, tilt=0.0036, edge=9, wear=0.55)
            mesh("bed far", [(ROAD + 0.02, -10, ZK - 0.012), (XR + 0.05, -10, ZK - 0.010 + FALL * 1.95), (XR + 0.05, 50, ZK - 0.010 + FALL * 1.95), (ROAD + 0.02, 50, ZK - 0.012)], [(0, 1, 2, 3)], M["joint sand"], smooth=None)
    gully(0.0, 5.35)
    cover(1.72, 4.15, 0.30)
    cover(3.4, 15.5, 0.30)
    cover(-1.05, 7.6, 0.18, flat=True)


def kerb(x0, y0, y1, s, rng, fine):
    """One granite kerb: 0.30 wide, its outer arris worn round, a chip here and there."""
    w, hh, L = 0.298, 0.24, y1 - y0
    prof = [(0.0, -hh)] + [(0.0, z) for z in (-0.10, -0.05)] + [(0.022 * (1 - math.cos(a)), -0.022 * (1 - math.sin(a))) for a in np.linspace(0, math.pi / 2, 7)] + [(x, 0.0) for x in (0.06, 0.10, 0.15, 0.20, 0.25)] + [(w - 0.006, 0.0), (w, -0.006), (w, -hh)]
    prof = np.array(prof)
    ny = max(5, int(L / (0.022 if fine else 0.25)))
    ys = np.linspace(y0, y1, ny)
    N = Noise(rng.randrange(9999))
    dz, dx, tl = rng.gauss(0, 0.003), rng.gauss(0, 0.003), rng.gauss(0, 0.004)
    chips = [(rng.uniform(y0, y1), rng.uniform(0.012, 0.045), rng.uniform(0.004, 0.012)) for _ in range(rng.randrange(1, 4))]
    R = np.zeros((ny, len(prof), 3))
    for i, y in enumerate(ys):
        e = min(y - y0, y1 - y)
        end = 0.010 * max(0.0, 1 - e / 0.012) ** 2
        px, pz = prof[:, 0].copy(), prof[:, 1].copy()
        edge = np.exp(-((px - 0.01) / 0.03) ** 2) * (pz > -0.07)
        rough = N.fbm(px * 14 + 2, np.full_like(px, y * 9), 4)
        pz = pz + 0.0026 * rough - end - edge * 0.0045 * abs(float(N.fbm(np.array(1.0), np.array(y * 13), 3)))
        px = px + edge * 0.0040 * abs(float(N.fbm(np.array(5.0), np.array(y * 11), 3))) + end * 0.4
        for cy, cr, cd in chips:
            k = max(0.0, 1 - ((y - cy) / cr) ** 2)
            pz, px = pz - edge * cd * k, px + edge * cd * 0.8 * k
        R[i, :, 0] = x0 - s * (px + dx + 0.0)
        R[i, :, 1] = y
        R[i, :, 2] = ZK + dz + pz + FALL * px + tl * (y - (y0 + y1) / 2)
    F = [tuple(f) for f in quads(ny, len(prof))]
    k = len(prof)
    F += [tuple(range(k)), tuple(reversed(range((ny - 1) * k, ny * k)))]
    if s < 0:
        F = [f[::-1] for f in F]
    mesh("kerb", R.reshape(-1, 3), F, M["granite kerb"], smooth=40)


def gully(x, y):
    """A road gully against the kerb: an iron grate in its frame, water shining under it."""
    h = holder("gully", (x + 0.235, y, 0.004))
    w, d = 0.43, 0.40
    for a, b, c, e in ((-w / 2, w / 2, -d / 2, -d / 2 + 0.03), (-w / 2, w / 2, d / 2 - 0.03, d / 2), (-w / 2, -w / 2 + 0.03, -d / 2, d / 2), (w / 2 - 0.03, w / 2, -d / 2, d / 2)):
        span("gully frame", (a, b), (c, e), (-0.06, 0.012), M["cast iron"], 0.003, 2, h)
    for k in range(9):
        q = -d / 2 + 0.052 + k * 0.037
        span("gully bar", (-w / 2 + 0.028, -0.008), (q - 0.0105, q + 0.0105), (-0.035, 0.0095), M["cast iron"], 0.003, 2, h)
        span("gully bar", (0.008, w / 2 - 0.028), (q - 0.0105, q + 0.0105), (-0.035, 0.0095), M["cast iron"], 0.003, 2, h)
    span("gully spine", (-0.010, 0.010), (-d / 2 + 0.03, d / 2 - 0.03), (-0.035, 0.0095), M["cast iron"], 0.003, 2, h)
    mesh("gully water", [(-w / 2, -d / 2, -0.22), (w / 2, -d / 2, -0.22), (w / 2, d / 2, -0.22), (-w / 2, d / 2, -0.22)], [(0, 1, 2, 3)], M["still water"], smooth=None, parent=h)
    for a, b, c, e in ((-w / 2, w / 2, -d / 2, -d / 2), (-w / 2, w / 2, d / 2, d / 2), (-w / 2, -w / 2, -d / 2, d / 2), (w / 2, w / 2, -d / 2, d / 2)):
        mesh("gully side", [(a, c, -0.25), (b, e, -0.25), (b, e, 0.0), (a, c, 0.0)], [(0, 1, 2, 3)], M["void"], smooth=None, parent=h)


def cover(x, y, r, flat=False):
    """A cast cover with a pattern of studs and no words."""
    z = (ground(x, y) + 0.001) if not flat else ZK + FALL * -x + 0.001
    h = holder("cover", (x, y, z), 12)
    if flat:
        rbox("cover plate", (0.44, 0.30, 0.012), (0, 0, 0.0), M["cast iron"], 0.003, 2, parent=h)
        for i in range(10):
            for j in range(6):
                rbox("stud", (0.022, 0.009, 0.005), (-0.19 + 0.042 * i, -0.115 + 0.046 * j, 0.0065), M["cast iron"], 0.0015, 1, rot=(0, 0, math.radians(45 if (i + j) % 2 else -45)), parent=h)
        return
    lathe("cover ring", [(0, -0.01), (r + 0.06, -0.01), (r + 0.06, 0.004), (r + 0.006, 0.005), (r + 0.004, 0.0), (r, 0.0), (r - 0.002, 0.004), (0, 0.004)], M["cast iron"], 64, parent=h)
    for i in range(-7, 8):
        for j in range(-7, 8):
            if math.hypot(i, j) * 0.040 < r - 0.02:
                rbox("stud", (0.021, 0.021, 0.005), (i * 0.040, j * 0.040, 0.0055), M["cast iron"], 0.0015, 1, parent=h)


# ---------------------------------------------------------------- what stands in the street
def bin_(x, y, z, rz, body, lid, seed=0):
    """A wheeled bin, lid shut, blank."""
    h = holder("bin", (x, y, z), rz)
    rings = []
    for zz, w, d, yy in ((0.060, 0.385, 0.40, 0.03), (0.075, 0.405, 0.42, 0.03), (0.50, 0.475, 0.51, 0.005), (0.86, 0.530, 0.585, -0.010), (0.90, 0.540, 0.600, -0.012), (0.915, 0.575, 0.635, -0.012), (0.955, 0.575, 0.635, -0.012), (0.955, 0.50, 0.56, -0.012)):
        rings.append([(p, q + yy, zz) for p, q in round_rect(w, d, 0.055, 6)])
    loft("bin body", rings, M[body], parent=h, smooth=40)
    R = []
    for zz, w, d, yy in ((0.948, 0.590, 0.655, -0.016), (0.972, 0.595, 0.660, -0.018), (0.990, 0.575, 0.635, -0.016), (1.008, 0.50, 0.54, -0.01), (1.012, 0.30, 0.30, 0.0)):
        R.append([(p, q + yy, zz + 0.05 * (q / 0.33) * (0.35 if zz > 0.98 else 0.2)) for p, q in round_rect(w, d, 0.060, 6)])
    loft("bin lid", R, M[lid], parent=h, smooth=40)
    tube("bin handle", [(-0.20, 0.30, 0.955), (-0.20, 0.365, 0.965), (0.20, 0.365, 0.965), (0.20, 0.30, 0.955)], 0.0125, M[body], bend=0.03, parent=h, seg=12)
    for s in (-1, 1):
        lathe("bin wheel", [(0, -0.022), (0.085, -0.022), (0.100, -0.014), (0.100, 0.014), (0.085, 0.022), (0, 0.022)], M["dark plastic"], 40, parent=h, loc=(s * 0.235, 0.215, 0.100), rot=(0, math.pi / 2, 0))
        span("bin rib", (s * 0.12 - 0.008, s * 0.12 + 0.008), (-0.250, -0.215), (0.18, 0.84), M[body], 0.006, 2, h)
    return h


def pole(x, y):
    """A telephone pole with its steps and a wire to every other house."""
    z = ZK
    rng = random.Random(8)
    tube("pole", [(x, y, z - 0.2), (x + 0.01, y, 3.5), (x + 0.03, y + 0.01, 8.4)], [0.135, 0.118, 0.092], M["pole wood"], seg=28)
    for k in range(7):
        s = 1 if k % 2 else -1
        tube("pole step", [(x, y + s * 0.10, 2.7 + 0.42 * k), (x, y + s * 0.255, 2.7 + 0.42 * k), (x, y + s * 0.255, 2.745 + 0.42 * k)], 0.0085, M["zinc"], bend=0.02, seg=8)
    lathe("pole head", [(0, 0.10), (0.12, 0.09), (0.16, 0.03), (0.16, 0.0), (0, 0.0)], M["zinc"], 28, loc=(x + 0.03, y + 0.01, 8.38))
    top = np.array([x + 0.03, y + 0.01, 8.30])
    for hx, hy, hz in [(XL + 0.05, y + 2.25 + 4.5 * k, 5.35) for k in (-4, -3, -2, -1, 0, 1, 2, 3)] + [(XR - 0.05, y + 1.1 + 4.5 * k, 5.35) for k in (-3, -2, -1, 0, 1, 2)]:
        a = np.array([hx, hy, hz + ZH])
        L = np.linalg.norm(a - top)
        sag = 0.018 * L ** 1.15 + rng.uniform(0, 0.05)
        t = np.linspace(0, 1, 18)[:, None]
        P = top * (1 - t) + a * t
        P[:, 2] -= 4 * sag * (t * (1 - t))[:, 0]
        tube("wire", [tuple(p) for p in P], 0.0042, M["gutter black"], seg=5)


def lamp_post(x, y, side, lit, power=900.0):
    """An LED lantern on a tapered steel column; side: the way its arm points (+1 to +x)."""
    z = ZK
    h = 6.6
    tube("column", [(x, y, z - 0.05), (x, y, 1.25), (x, y, 1.30), (x, y, h)], [0.084, 0.084, 0.060, 0.040], M["lamp column"], seg=24)
    span("column door", (x - 0.03, x + 0.03), (y - 0.088, y - 0.075), (0.55, 1.05), M["lamp column"], 0.004, 2)
    tube("arm", [(x, y, h - 0.05), (x, y, h + 0.22), (x + side * 0.55, y, h + 0.30)], 0.030, M["lamp column"], bend=0.16, seg=16)
    lx = x + side * 0.86
    b = holder("lantern", (lx, y, h + 0.31), 0)
    b.rotation_euler.y = math.radians(-4 * side)
    prism("lantern body", round_rect(0.66, 0.27, 0.06, 6), 0.065, M["lamp column"], 0.018, 3, parent=b, loc=(0, 0, -0.01))
    if lit:
        nm = f"lantern {lit}"
        if nm not in M:
            m = Mat(nm)
            o = m.obj()
            px, py, _ = m.xyz(o)
            cell = m.mul(m.band(m.sub(m.fract(m.mul(px, 16.0)), 0.5), 0.0, 0.20, 0.2), m.band(m.sub(m.fract(m.mul(py, 16.0)), 0.5), 0.0, 0.20, 0.2))
            e = m.n("ShaderNodeEmission")
            e.inputs["Color"].default_value = (*LAMP, 1)
            eye = m.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
            m.put(e.inputs["Strength"], m.mul(m.add(0.25, m.mul(cell, 1.6)), 900.0, m.lerp(eye, 1.0, 0.10)))
            m.surface(e.outputs[0])
            m.m.cycles.emission_sampling = "NONE"
        g = rbox("lantern glass", (0.44, 0.19, 0.008), (0, 0, -0.014), M[nm], 0.002, 1, parent=b)
        li = light(f"{lit} light", "AREA", (lx, y, h + 0.27), power, LAMP, (0.44, 0.19), rot=(0, math.radians(-4 * side), 0), spread=165)
        group(lit, g, li)


def shops():
    """Across the far end: a parade of five, shutters down. Their boards are blank."""
    rng = random.Random(3)
    y = YS
    z0 = ZK
    mesh("shop pavement", [(-22, 56.2, z0), (30, 56.2, z0), (30, y + 0.2, z0 + 0.03), (-22, y + 0.2, z0 + 0.03)], [(0, 1, 2, 3)], M["flag"], smooth=None)
    span("shop kerb", (-22, 30), (56.05, 56.35), (-0.1, z0 + 0.002), M["granite kerb"], 0.02, 3)
    W_, n = 5.2, 9
    x0 = 2.9 - W_ * n / 2
    mesh("shop wall", [(x0, y, 3.55), (x0 + n * W_, y, 3.55), (x0 + n * W_, y, 7.3), (x0, y, 7.3)], [(0, 1, 2, 3)], M["coursed brick"], smooth=None)
    span("shop parapet", (x0, x0 + n * W_), (y - 0.08, y + 0.3), (7.3, 7.48), M["lintel stone"], 0.01, 2)
    mesh("shop roof", [(x0, y + 0.1, 7.4), (x0 + n * W_, y + 0.1, 7.4), (x0 + n * W_, y + 5, 10.2), (x0, y + 5, 10.2)], [(0, 1, 2, 3)], M["slate"], smooth=None, uv=[(0, 0), (n * W_, 0), (n * W_, 5.7), (0, 5.7)])
    boards = ["door blue", "door green", "door red", "door black", "cabinet green"]
    for k in range(n):
        a = x0 + k * W_
        for x in (a, a + W_):
            span("pilaster", (x - 0.16, x + 0.16), (y - 0.12, y + 0.1), (z0, 3.45), M["lintel stone"], 0.01, 2)
        span("fascia", (a + 0.16, a + W_ - 0.16), (y - 0.16, y + 0.1), (2.78, 3.38), M[boards[(k * 3) % 5]], 0.01, 2)
        span("fascia cornice", (a, a + W_), (y - 0.24, y + 0.1), (3.38, 3.52), M["lintel stone"], 0.02, 3)
        door_w = 1.0
        d0 = a + 0.30 if k % 2 else a + W_ - 0.30 - door_w
        # shutter laths: a wave every 7.5 cm
        s0, s1 = (a + 0.20, a + W_ - 0.20)
        zz = np.arange(z0 + 0.04, 2.56, 0.0125)
        dd = 0.011 * np.abs(np.sin(np.pi * zz / 0.075)) ** 0.7
        P = np.zeros((len(zz), 2, 3))
        P[:, 0, 0], P[:, 1, 0] = s0, s1
        P[..., 1] = (y - 0.02 - dd)[:, None]
        P[..., 2] = zz[:, None]
        grid("shutter", P, M["shutter"], smooth=60)
        span("shutter box", (s0, s1), (y - 0.17, y + 0.08), (2.55, 2.80), M["zinc"], 0.012, 2)
        for x in (s0, s1):
            span("shutter guide", (x - 0.035, x + 0.035), (y - 0.055, y), (z0, 2.56), M["zinc"], 0.004, 1)
        span("shutter foot", (s0, s1), (y - 0.050, y - 0.005), (z0 + 0.005, z0 + 0.065), M["zinc"], 0.006, 2)
        del d0
        for xx in (a + W_ * 0.28, a + W_ * 0.72):
            h = holder("shop flat", (xx, y, 0))
            window(h, 1.15, 4.35, 5.80, rng, False, up=True)
    for x in (-7.5, 11.5):
        bin_(x, 57.2, z0 + 0.02, 180, "bin grey", "bin grey")


def litter():
    rng = random.Random(17)
    N = Noise(5)
    u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 9))
    base = []
    for k in range(4):
        w = 0.55 * np.sqrt(np.clip(1 - v ** 2, 0, 1)) * (1 + 0.25 * np.sin(7 * v + k))
        P = np.stack([u * w * 0.030, v * 0.042, 0.007 * u ** 2 * (1 if k % 2 else -1) * -1 + 0.006 * N.fbm(u * 2 + k, v * 2) + 0.006 * v ** 2 + 0.004], -1)
        base.append(grid(f"leaf {k}", P, M["leaf"], thick=0.0004))
        base[-1].location = (0, 0, -5)
    for k in range(95):
        near = rng.random() < 0.7
        x = abs(rng.gauss(0.0, 0.10)) + 0.03 if near else rng.uniform(-1.8, 2.2)
        y = rng.uniform(1.2, 15)
        z = 0.010 if 0 < x < 0.23 else float(ground(x, y)) + 0.004 if x > 0 else ZK + FALL * -x + 0.003
        s = rng.uniform(0.55, 1.15)
        o = dup(base[k % 4], loc=(x, y, z), rot=(rng.uniform(-.25, .25), rng.uniform(-.25, .25), rng.uniform(0, 6.3)))
        o.scale = (s, s, s)
    P = np.zeros((14, 10, 3))
    for i in range(14):
        for j in range(10):
            a, b = i / 13 - .5, j / 9 - .5
            P[i, j] = (b * 0.13, a * 0.18, 0.018 + 0.016 * N.fbm(a * 6, b * 6) + 0.02 * abs(b))
    p = grid("packet", P, M["packet"], thick=0.0003)
    p.location, p.rotation_euler = (0.42, 7.2, 0.012), (0.1, 0.05, 1.1)


def wall_things():
    """What years have screwed to the near fronts: a cable, an alarm box, a dish, a meter cupboard, vents."""
    N = Noise(2)
    ys = np.linspace(-8, 46, 110)
    tube("cable", [(XL + 0.030, y, ZH + 3.16 + 0.018 * float(N(np.array(y * 0.8), np.array(1.0)))) for y in ys], 0.0065, M["gutter black"], seg=6)
    for y in (8.25, 21.8):
        tube("cable drop", [(XL + 0.030, y, ZH + 3.16), (XL + 0.032, y + 0.03, ZH + 2.9), (XL + 0.020, y + 0.03, ZH + 2.72)], 0.0050, M["gutter black"], seg=6)
    for y, z in ((6.95, 3.20 + 1.55), (15.9, 4.72)):
        span("alarm box", (XL, XL + 0.075), (y - 0.13, y + 0.13), (ZH + z - 0.14, ZH + z + 0.14), M["bin blue"], 0.02, 3)
    for y in (-4.35, 13.70, 22.60):
        span("meter cupboard", (XL - 0.02, XL + 0.055), (y - 0.20, y + 0.20), (ZH + 0.42, ZH + 1.00), M["door white"], 0.006, 3)
        span("meter door", (XL + 0.05, XL + 0.062), (y - 0.185, y + 0.185), (ZH + 0.435, ZH + 0.985), M["door white"], 0.004, 2)
        lathe("meter lock", [(0, 0.006), (0.011, 0.005), (0.012, 0), (0, 0)], M["dark plastic"], 20, loc=(XL + 0.062, y + 0.15, ZH + 0.71), rot=(0, math.pi / 2, 0))
    for y, z in ((6.45, 0.40), (10.9, 0.40), (11.6, 2.95), (15.4, 0.40)):           # air bricks
        span("air brick", (XL + 0.002, XL + 0.027), (y - 0.108, y + 0.108), (ZH + z - 0.032, ZH + z + 0.032), M["pot clay"], 0.003, 2)
        for i in range(7):
            span("air slot", (XL + 0.0265, XL + 0.0280), (y - 0.095 + 0.0285 * i, y - 0.082 + 0.0285 * i), (ZH + z - 0.022, ZH + z + 0.022), M["void"], 0)
    for y, z in ((12.4, 5.05), (30.0, 5.1)):
        h = holder("dish", (XL + 0.30, y, ZH + z), 0)
        h.rotation_euler = (0, math.radians(62), math.radians(-32))
        lathe("dish bowl", [(0, 0), (0.12, 0.010), (0.24, 0.040), (0.30, 0.065), (0.303, 0.062), (0.24, 0.034), (0.12, 0.004), (0, -0.006)], M["dish grey"], 48, parent=h)
        tube("dish arm", [(0.28, 0, 0.05), (0.18, 0, 0.30), (0.03, 0, 0.36)], 0.011, M["dish grey"], parent=h, seg=10)
        rbox("dish eye", (0.06, 0.06, 0.09), (0.0, 0, 0.37), M["dish grey"], 0.015, 3, parent=h)
        tube("dish bracket", [(XL, y, ZH + z - 0.20), (XL + 0.16, y, ZH + z - 0.20), (XL + 0.27, y, ZH + z - 0.02)], 0.016, M["zinc"], bend=0.06, seg=10)


def sky():
    """A low wet sky with the town's light in it."""
    w = bpy.data.worlds.new("town sky")
    w.use_nodes = True
    w["own"] = True
    nt = w.node_tree
    b = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    n = nt.nodes.new("ShaderNodeTexNoise")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 4.5)
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 1.3, 6.0, 0.55
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.168, 0.258, 0.340, 1)
    e[1].position, e[1].color = 1.0, (0.030, 0.058, 0.112, 1)
    k = r.color_ramp.elements.new(0.22)
    k.color = (0.096, 0.160, 0.238, 1)
    nt.links.new(sx.outputs[2], r.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY_ADD"
    nt.links.new(n.outputs["Fac"], mx.inputs[0])
    mx.inputs[1].default_value, mx.inputs[2].default_value = 2.2, -0.35
    nt.links.new(r.outputs[0], b.inputs[0])
    nt.links.new(mx.outputs[0], b.inputs[1])
    # the same sky by day: a flat grey-blue winter cover, a little lighter low down. "day" 0 or 1 (daylight())
    d = nt.nodes.new("ShaderNodeBackground")
    rd = nt.nodes.new("ShaderNodeValToRGB")
    e = rd.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.700, 0.770, 0.800, 1)
    e[1].position, e[1].color = 1.0, (0.470, 0.580, 0.690, 1)
    nt.links.new(sx.outputs[2], rd.inputs[0])
    md = nt.nodes.new("ShaderNodeMath")
    md.operation = "MULTIPLY_ADD"
    nt.links.new(n.outputs["Fac"], md.inputs[0])
    md.inputs[1].default_value, md.inputs[2].default_value = 3.2, 4.0
    nt.links.new(rd.outputs[0], d.inputs[0])
    nt.links.new(md.outputs[0], d.inputs[1])
    day, ms = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeMixShader")
    day.name, day.outputs[0].default_value = "day", 0.0
    nt.links.new(day.outputs[0], ms.inputs[0])
    nt.links.new(b.outputs[0], ms.inputs[1])
    nt.links.new(d.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], nt.nodes["World Output"].inputs[0])
    bpy.context.scene.world = w
    vl = bpy.context.view_layer
    if "sky" not in vl.lightgroups:
        vl.lightgroups.add(name="sky")
    w.lightgroup = "sky"
    return w


def extra_mats():
    m = Mat("joint sand", (0.060, 0.066, 0.062), 0.9)
    p = m.world()
    m.set(base=m.mix(m.mr(m.noise(p, 9.0, 5.0, 0.66), 0.42, 0.62, 0.0, 1.0), (0.030, 0.034, 0.032), (0.028, 0.056, 0.024)))
    m.bump(m.noise(p, 300.0, 3.0, 0.7), 0.6, 0.002)
    w = Mat("still water", (0.004, 0.006, 0.007), 0.03)
    w.bump(w.noise(w.world(), 12.0), 0.1, 0.002)
    c = Mat("pot clay", (0.190, 0.085, 0.060), 0.8)
    o = c.obj()
    c.set(base=c.mix(c.mr(c.noise(o, 12.0, 5.0, 0.66), 0.35, 0.7, 0.0, 1.0), (0.200, 0.092, 0.066), (0.060, 0.045, 0.042)))



def build():
    extra_mats()
    sky()
    street()
    row("left", XL, 1, Y0, N_LEFT, lambda i: Y0 + i * UNIT < 15, 21, painted=(5,), rendered=(8,))
    row("right", XR, -1, hedge.Y1 + 0.95, 7, lambda i: False, 33, painted=(3,), rendered=(2,))     # before it, no houses: the hedge
    hedge.build(ZH, EAVES, XR)
    roof("back row", 44.0, -1, -14.0, 12, 51)
    mesh("back wall", [(44, -14, 0), (44, 40, 0), (44, 40, ZH + EAVES), (44, -14, ZH + EAVES)], [(0, 3, 2, 1)], M["coursed brick"], smooth=None)
    shops()
    for n, (x, y, s, w) in LAMPS.items():
        lamp_post(x, y, s, n, w)
    pole(6.38, 27.0)
    bin_(-1.52, 11.30, ZK + 0.033, 96, "bin green", "bin green")
    bin_(-1.50, 11.95, ZK + 0.033, 84, "bin grey", "bin blue")
    bin_(7.28, 22.9, ZK + 0.033, -92, "bin grey", "bin grey")
    span("cabinet", (-1.84, -1.44), (20.2, 21.5), (ZK, 1.42), M["cabinet green"], 0.012, 3)
    litter()
    wall_things()
