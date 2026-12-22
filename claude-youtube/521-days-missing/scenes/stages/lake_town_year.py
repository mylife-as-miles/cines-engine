"""Her house in three seasons, for lake_town: the porch camera in December, August and May, and her window alone.
Loaded only when a year_* camera is asked for, so nothing here can touch the other cameras.

  year_dec_window  December night, a long lens on the dormer window: the desk lamp left on, half open curtains, snow
  year_dec         the porch camera, December night: 15 to 20 cm of snow on everything, not one footprint on the walk
  year_aug         the porch camera, late August: the sun goes down (states _s00, _s01, ...), the porch lamp comes on
  year_may         the porch camera, late May: the first sun comes down the gable to her window (states)

The tone is a sober documentary: heavy, silent, a little lonely. No sparkle, no glow for its own sake, no round toy snow.
Snow is geometry: shells of real thickness laid on the roofs, sills, rails, steps, branches and the ground, blunt and
uneven at every free edge, drifted where something stands in the way.
"""
import math
import os
import subprocess
import sys

import bmesh
import bpy
import numpy as np

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt
import lake_town_set as st
import lake_town_house as h
from lake_town_geo import Buf, Frame

M = mt.M


def nz(x, y, seed, size, octaves=3):
    """Smooth noise, about -0.6..0.6, its largest bumps `size` metres wide."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    v, a, f = np.zeros(x.shape), 1.0, 1.0 / size
    for k in range(octaves):
        v = v + a * st._perlin(x * f + 1000.3 + 31.7 * k, y * f + 1000.7 + 17.3 * k, seed + k)[0]
        a, f = a * 0.5, f * 2.03
    return v


def ss(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- snow as shells
def shoulder(d, R):
    """Height 0..1 at the distance d from a free edge: steep at the edge, blunt, level after R (flatter than a circle)."""
    q = 1.0 - np.clip(d / R, 0.0, 1.0)
    return np.clip(1.0 - q ** 2.6, 0.0, 1.0) ** (1 / 1.7)


def cuts(a, b, step, R, free0=True, free1=True, m=7):
    """Positions from a to b, crowded at a free edge so that its shoulder is smooth; and the shoulder's height there."""
    L = b - a
    R = min(R, L * 0.499)
    e = R * (1 - np.cos(np.linspace(0, math.pi / 2, m + 1))) ** 1.25
    lo = e if free0 else np.zeros(1)
    hi = L - (e if free1 else np.zeros(1))[::-1]
    n = max(1, int(round((hi[0] - lo[-1]) / step)))
    d = np.concatenate([lo, np.linspace(lo[-1], hi[0], n + 1)[1:-1], hi])
    s = np.ones(len(d))
    if free0:
        s = np.minimum(s, shoulder(d, R))
    if free1:
        s = np.minimum(s, shoulder(L - d, R))
    return a + d, s


class Snow:
    def __init__(self):
        self.V, self.F, self.n = [], [], 0

    def add(self, V, F):
        self.V.append(np.asarray(V, float))
        self.F.append(np.asarray(F, int) + self.n)
        self.n += len(V)

    def grid(self, X, Y, Z, keep=None):
        ny, nx = X.shape
        i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
        a = (j * nx + i).ravel()
        F = np.stack([a, a + 1, a + nx + 1, a + nx], 1)
        V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
        if keep is not None:
            c = V[F].mean(1)
            F = F[keep(c[:, 0], c[:, 1])]
        self.add(V, F)

    def lay(self, x0, x1, y0, y1, base, T, R=0.08, free=(1, 1, 1, 1), step=0.05, wob=0.018, seed=1, rough=0.20, lump=0.5, keep=None):
        """A layer on a rectangle: base(X, Y) or a height, T(X, Y) or a thickness; free: which edges (x0, x1, y0, y1) are open.
        The free edges wander, crumble and vary in height, as snow does that has lain and settled."""
        xs, sx = cuts(x0, x1, step, R, free[0], free[1])
        ys, sy = cuts(y0, y1, step, R, free[2], free[3])
        X, Y = np.meshgrid(xs, ys)
        SX, SY = np.meshgrid(sx, sy)
        t = T(X, Y) if callable(T) else np.full(X.shape, float(T))
        t = t * (1 + rough * 1.6 * nz(X, Y, seed, lump, 3))
        S = SX * SY
        # the shoulder settles more in some places than in others
        S = S ** (1.0 + 1.1 * np.clip(nz(X + 3.1, Y - 1.7, seed + 3, 0.7, 2) + 0.15, 0, 1))
        Z = (base(X, Y) if callable(base) else np.full(X.shape, float(base))) + t * S - 0.004
        side = np.where(X > (x0 + x1) / 2, 1.0, -1.0)
        X2 = X - (np.abs(nz(Y, side * 9.0, seed + 7, 0.42, 4)) * 2.2 * wob - 0.3 * wob) * side * (1 - SX)
        side = np.where(Y > (y0 + y1) / 2, 1.0, -1.0)
        Y2 = Y - (np.abs(nz(X, side * 9.0, seed + 9, 0.42, 4)) * 2.2 * wob - 0.3 * wob) * side * (1 - SY)
        self.grid(X2, Y2, Z, keep)

    def heap(self, x, y, z, r, hgt, seed=1, n=26, m=8):
        """A settled heap on something small and round."""
        a = np.linspace(0, 2 * math.pi, n + 1)
        p = np.linspace(0, 1, m + 1)
        A, Q = np.meshgrid(a, p)
        k = 1 + 0.30 * nz(np.cos(A) * 1.3, np.sin(A) * 1.3 + Q * 0.8, seed, 0.9, 3)
        self.grid(x + r * Q * np.cos(A) * (1 + 0.10 * (k - 1)), y + r * Q * np.sin(A) * (1 + 0.10 * (k - 1)), z + hgt * shoulder(r * (1 - Q), r * 0.7) * k + 0.03 * Q * np.cos(A))

    def mesh(self, name, m):
        return g.fast_mesh(name, np.concatenate(self.V), np.concatenate(self.F), m, smooth=True)

    def obj(self, name, m):
        return g.obj(name, self.mesh(name, m))


def snow_paint(name="snow", deep=0.0):
    """Settled snow: matt, a little blue and grey, fine-grained, softly pitted; `deep`: light goes in and comes out again."""
    m, nt, b = mt._new(name)
    o = mt._world(nt)
    col = mt._mix(nt, mt._maprange(nt, mt._noise(nt, o, 1.3, 4.0, 0.6), 0.3, 0.7, 0.0, 1.0), (0.70, 0.76, 0.86), (0.82, 0.86, 0.92))
    mt._link(nt, col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    b.inputs["Specular IOR Level"].default_value = 0.15
    if deep:
        b.inputs["Subsurface Weight"].default_value = deep
        b.inputs["Subsurface Radius"].default_value = (0.7, 0.85, 1.0)
        b.inputs["Subsurface Scale"].default_value = 0.03
    f = mt._math(nt, "ADD", mt._noise(nt, o, 26.0, 5.0, 0.62), mt._math(nt, "MULTIPLY", mt._noise(nt, o, 380.0, 2.0, 0.7), 0.20))
    mt._bump(nt, b, f, 0.60, 0.011)
    return m


def smooth_profile(knots, s, lo, hi):
    """A polyline z(y), rounded by s metres. -> function"""
    y = np.linspace(lo, hi, 4000)
    z = np.interp(y, [k[0] for k in knots], [k[1] for k in knots])
    n = int(3 * s / (y[1] - y[0]))
    k = np.exp(-0.5 * (np.arange(-n, n + 1) * (y[1] - y[0]) / s) ** 2)
    z = np.convolve(np.pad(z, n, mode="edge"), k / k.sum(), "valid")
    return lambda q: np.interp(q, y, z)


def snow_house(sn, fine=False):
    """The family house: main roof, dormer, garage, chimney, her window's sill, rails, steps, caps, pots."""
    step = 0.035 if fine else 0.055
    x0, x1 = h.X0 - 0.55, h.X1 + 0.55
    sm, sp = h.SL, h.SP
    zr = h.ZR0 + sm * h.YR
    roof = smooth_profile([(-6.0, h.ZR0 - 6 * sp), (0.0, h.ZR0), (h.YR, zr), (10.0, zr - sm * (10 - h.YR))], 0.10, -5.5, 9.5)

    def T(X, Y):
        t = 0.180 + 0.012 * ss(Y, -0.5, 0.8) + 0.034 * nz(X, Y, 15, 2.6, 2) + 0.016 * nz(X * 0.35 + Y * 0.1, Y, 16, 0.34, 3)
        ax = np.abs(X - h.DX)
        near = np.exp(-np.clip(h.DY - Y, 0, 9) / 0.24) * (1 - ss(ax, h.DW / 2 - 0.1, h.DW / 2 + 0.5)) * (Y < h.DY + 0.4)
        t = t + near * (0.115 + 0.06 * (X - h.DX) / 1.6 + 0.10 * nz(X, Y * 0.3, 5, 0.6, 2)) * (1 - 0.75 * np.exp(-((X - h.DX) / 0.50) ** 4))        # blown against the dormer's boards
        cheek = np.exp(-np.clip(ax - h.DW / 2, 0, 9) / 0.20) * (Y > h.DY - 0.15) * (ax > h.DW / 2 - 0.05)
        cheek = cheek * ss(dorm(np.clip(ax, 0, h.DW / 2 + 0.3)) - roof(Y), 0.05, 0.55)                  # only as far as there is a cheek
        return t + 0.09 * cheek + 0.020 * np.exp(-(Y - h.YE) / 0.5)

    ds, zd = 0.65, 5.42
    zt = zd + ds * h.DW / 2 + 0.112
    dorm = smooth_profile([(-3.0, zt - 3 * ds), (0.0, zt), (3.0, zt - 3 * ds)], 0.070, -2.6, 2.6)

    def inside(X, Y):
        return ~((np.abs(X - h.DX) < h.DW / 2 - 0.012) & (Y > h.DY + 0.012) & (roof(Y) + 0.12 < dorm(X - h.DX)))
    sn.lay(x0 - 0.012, x1 + 0.012, h.YE - 0.085, h.YR + 1.1, lambda X, Y: roof(Y) + 0.010, T, R=0.10, free=(1, 1, 1, 0), step=step, seed=11, keep=inside, wob=0.024)
    # the dormer's own roof
    e = h.DW / 2 + 0.30
    sn.lay(h.DX - e - 0.006, h.DX + e + 0.006, h.DY - 0.38 - 0.012, 3.7, lambda X, Y: dorm(X - h.DX), lambda X, Y: 0.165 + 0.035 * np.abs(X - h.DX) / e + 0.02 * (X - h.DX) / e, R=0.080,
           free=(1, 1, 1, 0), step=step * 0.7, seed=23, wob=0.022, lump=0.36)
    # her window: the sill (blown to one side, up against the sash), the head's ledge, the meeting rail
    a, b, zs, hh = h.DX - 0.51, h.DX + 0.51, 4.62, 1.18

    def sill(X, Y):
        return 0.046 + 0.034 * ss(X, h.DX - 0.6, h.DX + 0.70) + 0.012 * ss(-X, -h.DX + 0.40, -h.DX + 0.60) + 0.030 * ss(Y, h.DY - 0.06, h.DY + 0.07)
    sn.lay(a - 0.140, b + 0.140, h.DY - 0.090, h.DY + 0.080, zs, sill, R=0.040, free=(1, 1, 1, 0), step=0.012, seed=33, wob=0.008, lump=0.9, rough=0.05)
    sn.lay(a - 0.145, b + 0.145, h.DY - 0.080, h.DY + 0.004, zs + hh + 0.165, 0.046, R=0.028, free=(1, 1, 1, 0), step=0.016, seed=37, wob=0.008, lump=0.2, rough=0.30)
    sn.lay(a + 0.050, b - 0.050, h.DY + 0.086, h.DY + 0.112, zs + 0.075, lambda X, Y: 0.008 + 0.022 * ss(np.abs(X - h.DX), 0.25, 0.46), R=0.010, step=0.014, seed=41, wob=0.002, lump=0.1, rough=0.4)
    # the garage
    gx0, gx1, gy, ge, gs = -6.7, 0.0, 0.9, 2.78, 0.52
    mid = (gx0 + gx1) / 2
    zg = ge + gs * (mid - gx0) + 0.140
    gar = smooth_profile([(-5.0, zg - 5 * gs), (0.0, zg), (5.0, zg - 5 * gs)], 0.10, -4.6, 4.6)
    sn.lay(gx0 - 0.392, -0.004, gy - 0.42 - 0.035, 7.6, lambda X, Y: gar(X - mid), 0.190, R=0.10, free=(1, 0, 1, 1), step=step * 1.1, seed=51, wob=0.024)
    # the chimney's cap
    sn.lay(8.965, 9.735, 4.765, 5.635, 7.868, 0.14, R=0.09, step=0.05, seed=61)
    # rails, the piers' caps, the cheeks of the steps
    F = h.FF
    for k, (p, q) in enumerate(((h.PIERS[0] + 0.255, h.PIERS[1] - 0.255), (h.PIERS[2] + 0.255, h.PIERS[3] - 0.255))):
        sn.lay(p, q, h.PY - 0.034, h.PY + 0.074, F + 0.844, 0.050, R=0.040, free=(0, 0, 1, 1), step=0.03, seed=71 + k, wob=0.010, lump=0.34, rough=0.45)
    for k, xc in enumerate(h.PIERS):
        sn.lay(xc - 0.300, xc + 0.300, h.PY - 0.280, h.PY - 0.170, F + 0.984, 0.050, R=0.035, free=(1, 1, 1, 0), step=0.025, seed=81 + k, wob=0.009, lump=0.2, rough=0.4)
    for k, xc in enumerate((h.STEP[0] - 0.12, h.STEP[1] + 0.12)):
        sn.lay(xc - 0.148, xc + 0.148, h.PY - 1.232, h.PY - 0.30, F - 0.061, lambda X, Y: 0.14 - 0.09 * ss(Y, -3.3, -2.9), R=0.065, step=0.03, seed=91 + k, lump=0.3)
    # the steps: soft terraces, thinner where the porch roof keeps the snow off, a little blown onto the floor
    top = F - 0.035
    r = (top - h.G) / 4
    y1 = h.PY - 0.24
    kn = [(-6.0, h.G), (y1 - 0.932, h.G), (y1 - 0.928, top - 3 * r), (y1 - 0.622, top - 3 * r), (y1 - 0.618, top - 2 * r), (y1 - 0.312, top - 2 * r), (y1 - 0.308, top - r),
          (y1 - 0.002, top - r), (y1 + 0.002, F), (0.0, F)]
    stair = smooth_profile(kn, 0.045, -5.0, -0.5)

    def depth(X, Y):
        return np.interp(Y, (-4.6, -3.72, -3.35, -3.0, -2.75, -2.45, -2.2), (0.175, 0.165, 0.140, 0.105, 0.065, 0.026, 0.0)) * (1 + 0.5 * nz(X, Y, 97, 0.5, 2) * ss(Y, -3.1, -2.6))
    sn.lay(h.STEP[0] - 0.02, h.STEP[1] + 0.02, -4.45, -2.2, lambda X, Y: stair(Y) - 0.02 * (1 - ss(Y, -4.45, -4.1)) - 0.008 * ss(Y, -2.62, -2.25), depth, free=(0, 0, 0, 0), step=0.035, seed=98, rough=0.10)
    for x, y in ((h.STEP[0] - 0.12, h.PY - 1.02), (h.STEP[1] + 0.12, h.PY - 1.02)):                # the empty pots on the cheeks
        sn.heap(x, y, F - 0.06 + 0.235 * 0.82, 0.128, 0.11, seed=int(x * 10))


# ---------------------------------------------------------------- the snow around the house
def walk_d(X, Y):
    d = np.full(np.shape(X), 1e9)
    for a, b in st._WALK[::2]:
        d = np.minimum(d, np.hypot(X - a, Y - b))
    return d


def snow_ground(sn):
    """Lawn, front walk, drive, street and lots under one sheet. The walk was cleared once, its low banks show it still; since
    then it has snowed on and nobody has gone there: a shallow, whole hollow up to the steps."""
    def z(X, Y):
        base = st.gz(X, Y)
        street = np.maximum(ss(-np.abs(X + 13.9), -4.4, -3.9), ss(-np.abs(Y + 17.2), -4.4, -3.9))
        base = base * (1 - street) - 0.10 * street
        w = walk_d(X, Y) + 0.05 * nz(X, Y, 404, 0.7, 2)
        t = 0.180 - 0.078 * (1 - ss(w, 0.52, 0.84)) * (Y > -10.6)
        bank = np.exp(-((w - 1.04) / 0.21) ** 2) * ss(-Y, 4.15, 4.9) * (Y > -10.1)
        t = t + bank * (0.090 + 0.095 * nz(X, Y, 405, 0.55, 3))
        t = t - 0.030 * ss(-np.abs(X + 3.45), -3.0, -2.5) * ss(-Y, -0.4, 0.2) * (Y > -13.3)                       # the drive lies a little lower
        t = t + 0.030 * nz(X, Y, 401, 3.4, 2) + 0.016 * nz(X, Y, 402, 0.8, 3) + 0.006 * nz(X * 0.5, Y, 403, 0.16, 2)
        # against the garage door, along the porch skirt, at the foot of the fence
        t = t + 0.090 * np.exp(-np.clip(1.0 - Y, 0, 9) / 0.30) * (X < -0.2) * (X > -6.7)
        t = t + 0.050 * np.exp(-np.clip(-2.80 - Y, 0, 9) / 0.35) * (X > -0.2) * (X < 10.7) * (np.abs(X - 5.5) > 1.0)
        t = t + 0.110 * np.exp(-np.abs(Y - 3.15) / 0.40) * (X > 10.7) * (X < 19.3)
        t = t + 0.035 * np.exp(-((Y + 3.67) / 0.16) ** 2) * (X > -0.2) * (X < 10.7) * (np.abs(X - 5.5) > 1.36)       # the brick edging of the beds
        return base + t
    x, y = np.arange(-9.6, 20.4, 0.06), np.arange(-9.4, 4.6, 0.06)
    X, Y = np.meshgrid(x, y)
    sn.grid(X, Y, z(X, Y), keep=lambda a, b: ~((a > 0.05) & (a < 10.35) & (b > -2.3)) & ~((a > -6.6) & (a < 0.1) & (b > 1.06)))
    for x0, x1, y0, y1, q in ((-170.0, -9.55, -45.0, 90.0, 0.9), (-9.6, 130.0, 4.5, 90.0, 0.9), (20.3, 130.0, -45.0, 4.6, 0.7), (-9.6, 20.4, -13.6, -9.35, 0.2)):
        X, Y = np.meshgrid(np.linspace(x0, x1, int((x1 - x0) / q) + 1), np.linspace(y0, y1, int((y1 - y0) / q) + 1))
        sn.grid(X, Y, z(X, Y) - 0.012)


def _blur(A, k):
    w = np.exp(-0.5 * (np.arange(-2 * k, 2 * k + 1) / k) ** 2)
    w /= w.sum()
    A = np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2 * k, mode="edge"), w, "valid"), 0, A)
    return np.apply_along_axis(lambda v: np.convolve(np.pad(v, 2 * k, mode="edge"), w, "valid"), 1, A)


def on_shrub(me, seed, T=0.085, cell=0.024, share=0.62):
    """What stays on a leafy shrub: uneven loads on its upper lumps, the leaves dark between and under them."""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    top = np.percentile(co[:, 2], 99)
    co = co[co[:, 2] > 0.30 * top]
    lo, hi = co[:, :2].min(0) - 0.08, co[:, :2].max(0) + 0.08
    nx, ny = (np.ceil((hi - lo) / cell)).astype(int) + 1
    H = np.zeros((ny, nx))
    np.maximum.at(H, (((co[:, 1] - lo[1]) / cell).astype(int), ((co[:, 0] - lo[0]) / cell).astype(int)), co[:, 2])
    for _ in range(3):
        P = np.pad(H, 1)
        H = np.max([P[1 + a:ny + 1 + a, 1 + b:nx + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    X, Y = np.meshgrid(lo[0] + np.arange(nx) * cell, lo[1] + np.arange(ny) * cell)
    hold = nz(X, Y, seed, 0.24, 3) + 0.75 * (H / top - 0.72)                      # more at the top than on the flanks
    on = (H > 0) & (hold > np.quantile(hold[H > 0], 1 - share))
    W = _blur(on.astype(float), 2)
    Hs = _blur(np.where(H > 0, H, 0.0), 2) / np.maximum(_blur((H > 0).astype(float), 2), 1e-3)
    m = ss(W, 0.22, 0.98)
    Z = Hs - 0.030 + (T + 0.030) * m ** 0.65 * (1 + 0.35 * nz(X, Y, seed + 5, 0.13, 2))
    sn = Snow()
    ix = lambda v, l, n: np.clip(((v - l) / cell).astype(int), 0, n - 2)
    sn.grid(X, Y, Z, keep=lambda a, b: np.minimum.reduce([m[ix(b, lo[1], ny) + i, ix(a, lo[0], nx) + j] for i in (0, 1) for j in (0, 1)]) > 0.02)
    return sn.mesh(f"{me.name}_snow", M["snow"])


def shrubs_and_fence():
    """The beds and the fence as lake_town_set.build_near plants them, in winter: evergreens under their load, the hydrangeas
    dry and brown, snow along the fence."""
    big = [g.shrub_mesh(f"shrub{k}", 0.42, 0.62, M["leaf_shrub"], 20 + k, n=3000, leaf=0.042, lumps=6) for k in range(2)]
    hyd = [g.shrub_mesh(f"bloom{k}", 0.44, 0.58, M["dry_leaf"], 30 + k, n=900, leaf=0.070, lumps=6, bloom=(M["dry_bloom"], 19, 0.080)) for k in range(2)]
    cap = {me.name: on_shrub(me, 420 + k, share=q) for k, (me, q) in enumerate(((big[0], 0.62), (big[1], 0.66), (hyd[0], 0.40), (hyd[1], 0.44)))}
    beds = ((0.32, -3.16, big[0], 1.0), (1.22, -3.22, hyd[0], 0.95), (2.10, -3.18, big[1], 0.86), (2.98, -3.24, hyd[1], 0.90), (3.72, -3.22, big[0], 0.72),
            (7.22, -3.24, big[1], 0.70), (8.02, -3.20, hyd[0], 0.92), (8.92, -3.18, big[0], 0.95), (9.78, -3.22, hyd[1], 0.98), (10.45, -3.16, big[1], 0.80))
    side = ((-7.35, -0.4, 1.25), (-7.45, 1.3, 1.45), (-7.4, 3.1, 1.3), (11.5, -0.5, 1.3), (11.6, 1.2, 1.5))
    for k, (x, y, me, q) in enumerate(beds):
        g.instance(f"bed_plant{k}", me, (x, y, 0.12), rot_z=k * 2.1, scale=q)
        g.instance(f"bed_snow{k}", cap[me.name], (x, y, 0.12), rot_z=k * 2.1, scale=q)
    for k, (x, y, q) in enumerate(side):
        g.instance(f"side_plant{k}", big[k % 2], (x, y, 0.08), rot_z=k * 1.7, scale=q)
        g.instance(f"side_snow{k}", cap[big[k % 2].name], (x, y, 0.08), rot_z=k * 1.7, scale=q)
    fn = Buf(54)
    x = 10.75
    while x < 19.1:
        t = 1.78 + fn.rs.normal(0, 0.008)
        fn.box((x, 3.2, 0.10), (x + 0.138, 3.222, t), twist=(0, fn.rs.normal(0, 0.004), 0))
        x += 0.145
    for z in (0.45, 1.45):
        fn.box((10.75, 3.222, z), (19.1, 3.26, z + 0.09))
    x = 10.8
    while x < 19.2:
        fn.box((x, 3.222, 0.0), (x + 0.09, 3.312, 1.86))
        x += 2.4
    fn.obj("yard_fence", M["fence"], bevel=0.003)
    sn = Snow()
    sn.lay(10.74, 19.12, 3.188, 3.240, 1.772, lambda X, Y: 0.062 + 0.030 * nz(X, 0 * X, 431, 0.9, 3), R=0.022, step=0.03, seed=433, wob=0.006, lump=0.25, rough=0.35)
    x = 10.8
    while x < 19.2:
        sn.lay(x - 0.006, x + 0.096, 3.216, 3.318, 1.858, 0.085, R=0.040, step=0.02, seed=int(440 + x), wob=0.006, lump=0.2, rough=0.3)
        x += 2.4
    sn.lay(10.75, 19.1, 3.221, 3.262, 1.538, 0.028, R=0.016, step=0.03, seed=437, wob=0.004)
    sn.obj("fence_snow", M["snow"])


def lamp_on_snow():
    """The porch lamp is a small lamp in a big night: its pool on the snow is exposed as an eye sees it (one more lamp in the
    same place that lights only the snow). A board out of sight keeps it off the rafters' ends, which would shine like a
    string of little lights."""
    col = bpy.data.collections.new("lit snow")
    for o in list(bpy.data.collections["snow"].objects):
        if o.type == "MESH" and (o.name.startswith(("snow_ground", "snow_house", "bed_snow"))):
            col.objects.link(o)
    ob = g.light("porch_pool", "POINT", h.LAMP_AT if hasattr(h, "LAMP_AT") else (4.36, -0.15, 2.33), 96.0 * 1.7, mt.PORCH, "porch", size=0.028, falloff=0.85)
    ob.light_linking.receiver_collection = col
    b = Buf(60)
    b.box((-0.7, -2.665, 2.70), (11.1, -2.655, 2.96))
    o = b.obj("rafter_shade", M["fence"])
    for a in ("visible_camera", "visible_glossy", "visible_diffuse", "visible_transmission"):
        setattr(o, a, False)


def on_roofs(me, seed):
    """Snow for one of the neighbours' houses: a layer on every roof plane of its mesh (material slot 2)."""
    sn = Snow()
    co = np.array([v.co for v in me.vertices])
    k = 0
    for f in me.polygons:
        if f.material_index != 2 or f.normal.z < 0.3 or len(f.vertices) != 4:
            continue
        P = co[list(f.vertices)]
        i = int(np.argsort(P[:, 2])[0])
        a, b, c, d = (P[(i + j) % 4] for j in range(4))
        if abs(b[2] - a[2]) > abs(d[2] - a[2]):                      # a -> b is to be the level lower edge
            b, d = d, b
        u, v = b - a, d - a
        wid, run = np.linalg.norm(u), np.linalg.norm(v)
        xs, sx = cuts(0, wid, 0.30, 0.12, m=5)
        ys, sy = cuts(-0.03, run, 0.30, 0.12, True, False, m=5)
        X, Y = np.meshgrid(xs, ys)
        SX, SY = np.meshgrid(sx, sy)
        Q = a + X[..., None] * u / wid + Y[..., None] * v / run
        t = 0.185 * (1 + 0.30 * nz(Q[..., 0] + 7 * k, Q[..., 1], seed + k, 1.6, 3)) * SX * SY
        sn.grid(Q[..., 0], Q[..., 1], Q[..., 2] + t)
        k += 1
    return sn.mesh(f"{me.name}_snow", M["snow"])


# ---------------------------------------------------------------- trees by season
KIDS = ((10, 8, 7), (12, 8, 7), (9, 7, 7))            # of the three trees of lake_town_set.tree_kit


def limbs(me, kids):
    """The centre lines of a tree grown by lake_town_geo.tree_meshes, read back from its rings: [(level, points, radii)]"""
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    out, at = [], [0]

    def walk(lev):
        n, sg = (9, 7, 5, 4)[lev], (9, 6, 5, 3)[lev]
        R = co[at[0]:at[0] + n * (sg + 1)].reshape(sg + 1, n, 3)
        at[0] += n * (sg + 1)
        c = R.mean(1)
        out.append((lev, c, np.linalg.norm(R - c[:, None], axis=2).mean(1)))
        if lev < len(kids):
            for _ in range(kids[lev]):
                walk(lev + 1)
    walk(0)
    assert at[0] == len(co), (at[0], len(co))
    return out


def resample(c, r, n):
    t = np.linspace(0, len(c) - 1, n)
    k = np.arange(len(c))
    return np.stack([np.interp(t, k, c[:, i]) for i in range(3)], 1), np.interp(t, k, r)


def bare(k, wood):
    """The tree without its leaves: its finest twigs, and the snow that lies along every limb. -> (twigs + wood, snow)"""
    L = limbs(wood, KIDS[k])
    rs = np.random.RandomState(700 + k)
    tv, tf, n = [], [], 0
    sn = Snow()

    def strip(c, r, load):
        t = np.gradient(c, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
        s_ = np.stack([t[:, 1], -t[:, 0], 0 * t[:, 0]], 1)
        s_ /= np.linalg.norm(s_, axis=1)[:, None] + 1e-6
        lie = ss(np.hypot(t[:, 0], t[:, 1]), 0.30, 0.80)                       # nothing holds on what stands upright
        T = np.minimum(0.007 + 1.5 * r, 0.052) * lie * load * np.clip(1 + 0.9 * rs.normal(0, 1, len(c)) * 0.45, 0.15, 1.7)
        T[0] = T[-1] = 0.0
        w = r * 0.95 + 0.0025
        rows = []
        for a, b, e in ((-1.0, 0.15, 0.0), (-0.72, 0.62, 0.72), (0.0, 0.92, 1.0), (0.72, 0.62, 0.72), (1.0, 0.15, 0.0)):
            q = c + s_ * (a * w * (0.6 + 0.4 * (T > 0.002)))[:, None]
            q[:, 2] += r * b + T * e
            rows.append(q)
        P = np.stack(rows)
        sn.grid(P[..., 0], P[..., 1], P[..., 2])
    for lev, c, r in L:
        if lev:
            strip(*resample(c, r, (0, 16, 11, 7)[lev]), 1.0)
        if lev < 3:
            continue
        for _ in range(5):                                                     # the finest twigs, which the leaves had hidden
            f = rs.uniform(0.1, 1.0) * (len(c) - 1)
            i = min(int(f), len(c) - 2)
            p = c[i] + (c[i + 1] - c[i]) * (f - i)
            d = c[i + 1] - c[i]
            d = d / (np.linalg.norm(d) + 1e-9) * 0.8 + rs.normal(0, 0.55, 3) + np.array((0, 0, 0.12))
            d /= np.linalg.norm(d)
            ln = rs.uniform(0.16, 0.46)
            q = np.stack([p, p + d * ln * 0.5 + rs.normal(0, 0.012, 3), p + d * ln + rs.normal(0, 0.03, 3)])
            rr = np.array((0.0042, 0.0034, 0.0022))
            a = np.linspace(0, 2 * math.pi, 3, endpoint=False)
            e1 = np.cross(d, (0.3, 0.2, 1.0))
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(d, e1)
            ring = np.concatenate([q[j] + rr[j] * (np.outer(np.cos(a), e1) + np.outer(np.sin(a), e2)) for j in range(3)])
            tv.append(ring)
            tf += [(n + j * 3 + m_, n + j * 3 + (m_ + 1) % 3, n + (j + 1) * 3 + (m_ + 1) % 3, n + (j + 1) * 3 + m_) for j in range(2) for m_ in range(3)]
            n += 9
            if rs.uniform() < 0.6:
                strip(*resample(q, rr, 5), 0.9)
    return g.fast_mesh(f"twigs{k}", np.concatenate(tv), tf, M["bark"], smooth=True), sn.mesh(f"tree{k}_snow", M["snow"])


def on_spruce(k, needles):
    """Loads of snow on a spruce's boughs, as small bent pads over the upper shoots."""
    co = np.empty(len(needles.vertices) * 3, np.float32)
    needles.vertices.foreach_get("co", co)
    Q = co.reshape(-1, 4, 3)[::3].astype(float)
    rs = np.random.RandomState(740 + k)
    Q = Q[rs.uniform(size=len(Q)) < 0.42]
    b, tip = Q[:, 0], Q[:, 2]
    d = tip - b
    d[:, 2] *= 0.6
    ln = np.linalg.norm(d, axis=1)[:, None]
    d /= ln
    s_ = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
    s_ /= np.linalg.norm(s_, axis=1)[:, None] + 1e-6
    e = rs.uniform(0.75, 1.5, (len(b), 1))
    c = b + np.array((0, 0, 0.018))
    up = np.array((0, 0, 1.0))
    V = np.stack([c - d * ln * 0.15, c + d * ln * 0.5 + s_ * ln * 0.36 * e - up * 0.02, c + d * ln * 1.12 * e, c + d * ln * 0.5 - s_ * ln * 0.36 * e - up * 0.02, c + d * ln * 0.48 + up * 0.052 * e], 1)
    i = np.arange(len(b))[:, None] * 5
    F = np.concatenate([i + np.array([[0, 1, 2, 4]]), i + np.array([[0, 4, 2, 3]])])
    return g.fast_mesh(f"spruce{k}_snow", V.reshape(-1, 3), F, M["snow"], smooth=True)


def town_dec():
    """The neighbours and the trees of lake_town_set.build_homes in snow; no lamp and no window lit but hers."""
    designs = {}
    with g.into("homes"):
        for k in range(9):
            designs[k] = st.cottage(k, dim=False)
    with g.into("trees"):
        T, S = st.tree_kit()
    loads = {k: on_roofs(D["mesh"], 500 + 20 * k) for k, D in designs.items()}
    twigs = [bare(k, t[1]) for k, t in enumerate(T)]
    pads = [on_spruce(k, t[2]) for k, t in enumerate(S)]
    st.build_homes(designs, ([(t[0], t[1], twigs[k][1]) for k, t in enumerate(T)], S))
    near = {t[1].name: k for k, t in enumerate(T)}
    fir = {t[2].name: k for k, t in enumerate(S)}
    with g.into("trees"):
        for ob in list(bpy.data.collections["trees"].objects):
            me = ob.data
            if me.name in near:
                g.instance(ob.name + "_twigs", twigs[near[me.name]][0], ob.location, rot_z=ob.rotation_euler.z, scale=tuple(ob.scale))
            elif me.name in fir:
                g.instance(ob.name + "_snow", pads[fir[me.name]], ob.location, rot_z=ob.rotation_euler.z, scale=tuple(ob.scale))
    with g.into("homes"):
        for k, (x, y, r, seed, on) in enumerate(st.HOMES):
            g.instance(f"home{k}_snow", loads[seed], (x, y, 0.02), rot_z=math.pi if r else 0.0)
        g.obj("valley", g.fast_mesh("valley", [(-1000, -5000, 0.05), (900, -5000, 0.05), (900, 5000, 0.05), (-1000, 5000, 0.05)], [(0, 1, 2, 3)], M["snow"]))


# ---------------------------------------------------------------- skies
def _add(nt, a, b, fac=1.0):
    n = mt._n(nt, "ShaderNodeMix", data_type="RGBA", blend_type="ADD")
    n.clamp_factor = False
    f = [i for i in n.inputs if i.name == "Factor" and i.type == "VALUE"][0]
    if isinstance(fac, (int, float)):
        f.default_value = fac
    else:
        mt._link(nt, fac, f)
    for sock, v in (("A", a), ("B", b)):
        s = [i for i in n.inputs if i.name == sock and i.type == "RGBA"][0]
        if isinstance(v, tuple):
            s.default_value = (*v[:3], 1.0)
        else:
            mt._link(nt, v, s)
    return [o for o in n.outputs if o.type == "RGBA"][0]


def _times(nt, col, k):
    n = mt._n(nt, "ShaderNodeVectorMath", operation="SCALE")
    mt._link(nt, col, n.inputs[0])
    if isinstance(k, (int, float)):
        n.inputs["Scale"].default_value = k
    else:
        mt._link(nt, k, n.inputs["Scale"])
    return n.outputs[0]


def _toward(nt, dx, dy, az, width):
    """1 looking toward the azimuth, 0 at `width` degrees from it."""
    c = mt._n(nt, "ShaderNodeCombineXYZ")
    mt._link(nt, dx, c.inputs[0])
    mt._link(nt, dy, c.inputs[1])
    n = mt._n(nt, "ShaderNodeVectorMath", operation="NORMALIZE")
    mt._link(nt, c.outputs[0], n.inputs[0])
    d = mt._n(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    mt._link(nt, n.outputs[0], d.inputs[0])
    d.inputs[1].default_value = (math.sin(math.radians(az)), math.cos(math.radians(az)), 0.0)
    return mt._maprange(nt, d.outputs["Value"], math.cos(math.radians(width)), 1.0, 0.0, 1.0, smooth=True)


def sky_dec(nt, d):
    """A low, heavy snow sky: violet-blue, its underside in broad folds, a little of the town's light in it low down."""
    dx, dy, dz = mt._xyz(nt, d)
    up = mt._math(nt, "MAXIMUM", dz, 0.0)
    col = mt._mix(nt, mt._maprange(nt, up, 0.02, 0.62, 0.0, 1.0, smooth=True), (0.046, 0.044, 0.118), (0.0145, 0.0160, 0.056))
    # the folds are seen in perspective: directions meet a flat layer overhead
    inv = mt._math(nt, "DIVIDE", 1.0, mt._math(nt, "ADD", up, 0.16))
    c = mt._n(nt, "ShaderNodeCombineXYZ")
    mt._link(nt, mt._math(nt, "MULTIPLY", dx, inv), c.inputs[0])
    mt._link(nt, mt._math(nt, "MULTIPLY", dy, inv), c.inputs[1])
    a = mt._noise(nt, c.outputs[0], 0.62, 5.0, 0.52, mapping=(1.0, 1.9, 1.0))
    k = mt._maprange(nt, a, 0.30, 0.70, 0.62, 1.42, smooth=True)
    return _times(nt, col, k)


FILL = {"dec": (0.0070, 0.0180, 0.0700)}
GAIN = {}                    # how much more the sky gives to surfaces than it shows (1 where a season does not say)
SKYFUN = {"dec": sky_dec}
mt.HAZE["dec"] = dict(k=0.86, d0=9.0, dd=420.0, rho=1 / 210.0, H=11.0, tint=(0.86, 0.86, 1.0))


def sky_group(season):
    """The node group that the world and every surface's haze read (as lake_town_mats.sky_group), for a season."""
    ng = bpy.data.node_groups.new(f"sky {season}", "ShaderNodeTree")
    ng.interface.new_socket(name="Dir", in_out="INPUT", socket_type="NodeSocketVector")
    ng.interface.new_socket(name="Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    n = mt._n(ng, "ShaderNodeVectorMath", operation="NORMALIZE")
    mt._link(ng, gi.outputs["Dir"], n.inputs[0])
    mt._link(ng, SKYFUN[season](ng, n.outputs[0]), go.inputs["Color"])
    mt.SKY["group"], mt.SKY["time"] = ng, season
    return ng


def world(w, season):
    """Seen: the sky. For bounced light: the sky and a blue fill on top of it."""
    w.use_nodes = True
    nt = w.node_tree
    for n in [n for n in nt.nodes if n.type != "OUTPUT_WORLD"]:
        nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    sky = mt._sky_node(nt, mt._n(nt, "ShaderNodeTexCoord").outputs["Generated"])
    lit = mt._n(nt, "ShaderNodeLightPath").outputs["Is Diffuse Ray"]
    bg = mt._n(nt, "ShaderNodeBackground")
    if GAIN.get(season, 1.0) != 1.0:
        sky = _times(nt, sky, mt._math(nt, "ADD", 1.0, mt._math(nt, "MULTIPLY", lit, GAIN[season] - 1.0)))
    mt._link(nt, _add(nt, sky, FILL[season], lit), bg.inputs["Color"])
    mt._link(nt, bg.outputs[0], out.inputs["Surface"])


# ---------------------------------------------------------------- her room, seen through the window
def her_room():
    """December: the desk lamp left on, the curtains half open; a shelf with books, a plant, the lampshade. Nobody."""
    for n in ("room", "win_lit_curt0_panel-1", "win_lit_curt0_panel1"):
        bpy.data.objects[n].hide_render = True
    D = Frame((0, h.DY, 0), (1, 0, 0), (0, -1, 0))
    M["her_wall"] = mt.pbr("her wall", mt.lin("#C9B79C"), rough=(0.75, 0.9), nscale=2.0, cvar=0.06)
    M["shade"] = mt.emit("lampshade", (1.0, 0.72, 0.42), 1.25, sampling="NONE")
    nt = M["shade"].node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    z = mt._xyz(nt, mt._world(nt))[2]
    lw = mt._n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    up = mt._maprange(nt, z, 4.875, 4.985, 1.0, 0.42, smooth=True)
    dn = mt._maprange(nt, z, 4.80, 4.855, 0.72, 1.0, smooth=True)
    k = mt._math(nt, "MULTIPLY", mt._math(nt, "MULTIPLY", up, dn), mt._math(nt, "SUBTRACT", 1.0, mt._math(nt, "MULTIPLY", lw.outputs["Facing"], 0.55)))
    mt._link(nt, mt._math(nt, "MULTIPLY", k, 2.3), em.inputs["Strength"])
    M["shelf"] = mt.pbr("shelf wood", mt.lin("#7C5E42"), rough=(0.5, 0.7), nscale=9.0, cvar=0.2)
    # the room under the roof: its section follows the dormer's slopes; the main roof's deck is cut out where it would cross it
    y0, y1, ya = h.DY + 0.126, 4.0, h.DY + 0.146
    sec = [(2.52, 3.9), (5.48, 3.9), (5.48, 5.40), (4.80, 5.85), (3.20, 5.85), (2.52, 5.40)]
    n = len(sec)
    V = [(x, y0, z) for x, z in sec] + [(x, y1, z) for x, z in sec]
    r = Buf(201)
    r.add(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))], 0, 0.5)
    ha, hb = h.DX - 0.54, h.DX + 0.54
    for A, B in (((2.52, y0, 3.9), (ha, ya, 5.40)), ((hb, y0, 3.9), (5.48, ya, 5.40)), ((ha, y0, 3.9), (hb, ya, 4.60)), ((3.2, y0, 5.82), (4.8, ya, 5.85)), ((3.2, y0, 5.40), (ha, ya, 5.82)), ((hb, y0, 5.40), (4.8, ya, 5.82))):
        r.box(A, B, 0, tone=0.5)
    r.obj("her_room", M["her_wall"])
    deck = bpy.data.objects["house_deck"].data
    bm = bmesh.new()
    bm.from_mesh(deck)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(8, 16)], context="VERTS")
    bm.to_mesh(deck)
    bm.free()
    c = math.hypot(1, h.SL)
    sM, nM = (0, 1 / c, h.SL / c), (0, -h.SL / c, 1 / c)
    dk = Buf(7)
    a, b = h.DX - h.DW / 2, h.DX + h.DW / 2
    for x0, x1, q0, q1 in ((h.X0 - 0.55, a, 0.0, h.YR), (b, h.X1 + 0.55, 0.0, h.YR), (a, b, 0.0, h.DY - 0.02), (a, b, 3.25, h.YR)):
        h.roof_board(dk, (x0, q0, h.ZR0 + q0 * h.SL), (1, 0, 0), sM, nM, x1 - x0, (q1 - q0) * c, 0.13)
    dk.obj("house_deck_cut", M["trim_x"], bevel=0.004)
    d1 = h.DY - y1
    h.curtains("her_curtain", D, h.DX, 5.80 + 0.06, 4.62 - 0.03, 1.02, -0.20, M["curtain"], gap=0.50)
    s = Buf(202)
    zs = 5.02
    s.box((2.50, d1, zs - 0.028), (4.05, d1 + 0.24, zs), 0, D, 0.4)
    s.obj("her_shelf", M["shelf"], bevel=0.003)
    rs = np.random.RandomState(6)
    hue = [mt.pbr(f"book {k}", mt.lin(c), rough=(0.6, 0.8), nscale=6.0) for k, c in enumerate(("#66788C", "#946352", "#B8AB8C", "#52695E", "#74505A", "#9A8250"))]
    bk = Buf(203)
    u = 2.62
    while u < 3.30:
        w, t = rs.uniform(0.018, 0.045), rs.uniform(0.17, 0.27)
        bk.box((u, d1 + 0.03, zs), (u + w - 0.002, d1 + 0.03 + rs.uniform(0.12, 0.17), zs + t), rs.randint(6), D)
        u += w
    bk.obj("her_books", hue, bevel=0.002)
    pot = [(0.0, 0.0), (0.045, 0.0), (0.060, 0.085), (0.064, 0.09), (0.056, 0.09), (0.0, 0.08)]
    p = D(3.58, d1 + 0.13, zs)
    g.lathe("her_pot", pot, tuple(p), M["pot"], n=28)
    g.instance("her_plant", g.shrub_mesh("her_plant", 0.13, 0.20, M["leaf_shrub"], 12, n=340, leaf=0.060, lumps=4), (p[0], p[1], p[2] + 0.07))
    # the desk under the window, the lamp on it
    k = Buf(204)
    k.box((3.05, -0.75, 4.50), (4.75, -0.20, 4.535), 0, D, 0.5)
    q = D(4.02, -0.52, 0.0)
    k.cyl((q[0], q[1], 4.535), (q[0], q[1], 4.553), 0.075, n=28)
    k.cyl((q[0], q[1], 4.55), (q[0], q[1], 4.80), 0.010, n=12)
    k.obj("her_desk", M["shelf"], bevel=0.003)
    sh = g.lathe("her_shade", [(0.135, 0.0), (0.128, 0.035), (0.084, 0.170), (0.080, 0.172), (0.0, 0.168)], (q[0], q[1], 4.80), M["shade"], n=40)
    sh.visible_shadow = False
    sh.visible_diffuse = False
    g.light("desk_lamp", "POINT", (q[0], q[1], 4.90), 30.0, mt.ROOM, "desk", size=0.075)
    # what the lamp's light does on walls and ceiling, as one soft source high in the room (its own bounces are few)
    g.light("desk_glow", "AREA", (3.7, h.DY + 1.6, 5.80), 2.6, mt.ROOM, "desk", size=(1.4, 1.2))
    # and what the lit curtains give to the snow outside
    g.light("desk_out", "AREA", (h.DX, h.DY - 0.02, 5.20), 2.6, mt.ROOM, "desk", rot=(math.radians(-66), 0, 0), size=(0.86, 0.95))


def frost(name="frost on the panes"):
    """Ice at the foot and in the corners of the panes: milky, broken, lit from the room; the middle of the glass is clear."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    o = mt._world(nt)
    u, v, _ = mt._xyz(nt, mt._uv(nt))                              # 0..1 across and up the pane
    side = mt._math(nt, "MULTIPLY", mt._math(nt, "ABSOLUTE", mt._math(nt, "SUBTRACT", u, 0.5)), 2.0)
    k = mt._math(nt, "ADD", mt._math(nt, "MULTIPLY", mt._math(nt, "POWER", side, 5.0), 0.55), mt._math(nt, "POWER", mt._math(nt, "SUBTRACT", 1.0, v, clamp=True), 7.0))
    k = mt._math(nt, "ADD", k, mt._math(nt, "MULTIPLY", mt._math(nt, "SUBTRACT", mt._noise(nt, o, 16.0, 6.0, 0.68), 0.5), 1.1))
    f = mt._math(nt, "MULTIPLY", mt._maprange(nt, k, 0.42, 1.10, 0.0, 0.62, smooth=True), mt._maprange(nt, mt._noise(nt, o, 160.0, 3.0, 0.7), 0.3, 0.7, 0.55, 1.0))
    tl, df, tr = (mt._n(nt, q) for q in ("ShaderNodeBsdfTranslucent", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTransparent"))
    tl.inputs["Color"].default_value = (0.86, 0.90, 0.95, 1)
    df.inputs["Color"].default_value = (0.70, 0.78, 0.88, 1)
    a, b = mt._n(nt, "ShaderNodeMixShader"), mt._n(nt, "ShaderNodeMixShader")
    a.inputs[0].default_value = 0.45
    mt._link(nt, tl.outputs[0], a.inputs[1])
    mt._link(nt, df.outputs[0], a.inputs[2])
    mt._link(nt, f, b.inputs[0])
    mt._link(nt, tr.outputs[0], b.inputs[1])
    mt._link(nt, a.outputs[0], b.inputs[2])
    mt._link(nt, b.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def close_up():
    """What only the long lens sees: a frieze board under the gable's edge, ice on her panes."""
    D = Frame((0, h.DY, 0), (1, 0, 0), (0, -1, 0))
    ds, zd = 0.65, 5.42
    zpk = zd + ds * h.DW / 2
    c = math.hypot(1, ds)
    b = Buf(211)
    for sx in (-1, 1):
        n = np.array((-sx * ds, 0, -1.0)) / c                      # down and in, across the slope
        P = []
        for d in (0.0, 0.026):
            for x, z, off in ((h.DX + sx * (h.DW / 2 + 0.02), zd - 0.013, 0.0), (h.DX, zpk, 0.0), (h.DX, zpk, 0.150), (h.DX + sx * (h.DW / 2 + 0.02), zd - 0.013, 0.150)):
                q = np.array((x, 0, z)) + n * off * (1 if x != h.DX else 0) - np.array((0, 0, off * c)) * (x == h.DX)
                P.append(D(q[0], d, q[2] - 0.0))
        b.add(P, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 0, 0.5)
    b.obj("dormer_frieze", M["trim_x"], bevel=0.004)
    zt = zpk + 0.112                                                # the shingles' top at the peak
    u = np.linspace(-(h.DW / 2 + 0.31), h.DW / 2 + 0.31, 260)
    hang = np.clip(0.60 + 1.5 * nz(u, 0 * u, 231, 0.55, 4), 0.10, 1.35)         # how far it has crept over the edge, place by place
    fat = 1 + 0.5 * nz(u, 0 * u + 4, 232, 0.35, 3)
    rows = []
    for y, z, q in ((-0.300, 0.150, 0.0), (-0.352, 0.140, 0.0), (-0.396, 0.105, 0.0), (-0.424, 0.052, 0.10), (-0.432, 0.0, 0.45), (-0.424, -0.012, 0.85), (-0.404, -0.018, 1.0), (-0.388, -0.010, 0.9), (-0.376, 0.02, 0.4)):
        rows.append(np.stack([h.DX + u, h.DY + y - 0.016 * (fat - 1) * (y < -0.39), zt - 0.65 * np.abs(u) - 0.02 * np.exp(-(u / 0.10) ** 2) + z * (0.8 + 0.2 * fat) - 0.105 * q * hang], 1))
    P = np.stack(rows)
    sn = Snow()
    sn.grid(P[..., 0], P[..., 1], P[..., 2])
    sn.obj("snow_lip", M["snow_deep"])
    zs, hh, w = 4.62, 1.18, 1.02
    ua, ub, s = h.DX - w / 2, h.DX + w / 2, 0.048
    F = frost()
    V, Q, UV = [], [], []
    panes = [(ua + s, ub - s, zs + 0.075, zs + hh * 0.5 + 0.02 - s, -0.100)]
    for c_ in range(3):
        x0 = ua + s + (w - 2 * s) * c_ / 3
        panes.append((x0 + 0.011, x0 + (w - 2 * s) / 3 - 0.011, zs + hh * 0.5 - 0.02 + s, zs + hh - s, -0.060))
    for x0, x1, z0, z1, d in panes:
        k = len(V)
        V += [tuple(D(x0, d, z0)), tuple(D(x1, d, z0)), tuple(D(x1, d, z1)), tuple(D(x0, d, z1))]
        UV += [(0, 0), (1, 0), (1, 1), (0, 1)]
        Q.append((k, k + 1, k + 2, k + 3))
    g.obj("her_frost", g.fast_mesh("her_frost", V, Q, F, uv=UV))
    b = Buf(212)                                                   # the sashes' corners, where rail and stile share one face
    for z0, z1, dd, foot in ((zs, zs + hh * 0.5 + 0.02, -0.085, 0.075), (zs + hh * 0.5 - 0.02, zs + hh, -0.045, s)):
        for x0 in (ua, ub - s):
            for q0, q1 in ((z0, z0 + foot), (z1 - s, z1)):
                b.box((x0 + 0.0004, dd - 0.02, q0 + 0.0004), (x0 + s - 0.0004, dd + 0.0010, q1 - 0.0004), 0, D, 0.5)
    b.obj("sash_corners", M["trim"])


# ---------------------------------------------------------------- building
def materials(season):
    mt.materials("dawn")                 # the dry versions of the ground
    sky_group(season)
    if season == "dec":
        M["snow"] = snow_paint()
        M["snow_deep"] = snow_paint("snow, seen close", deep=0.5)
        M["leaf_shrub"] = mt.foliage("winter shrub", mt.lin("#1B2E22"), mt.lin("#4A5F45"), spec=0.4, rough=0.5, trans=0.15)
        M["needle"] = mt.foliage("winter needles", mt.lin("#12302B"), mt.lin("#33594F"), spec=0.25, rough=0.65, trans=0.08)
        M["dry_leaf"] = mt.foliage("dry leaves", mt.lin("#4A3524"), mt.lin("#8A6A48"), spec=0.2, rough=0.7, trans=0.2)
        M["dry_bloom"] = mt.foliage("dry heads", mt.lin("#6A5138"), mt.lin("#A88A62"), spec=0.2, rough=0.7, trans=0.25)


def eave_lip():
    """The porch fascia a hand deeper: it hides the rafters' tips, which a low light turns into a row of bright dots."""
    b = Buf(61)
    ze = h.ZR0 + h.YE * h.SP
    b.box((h.X0 - 0.55, h.YE - 0.024, ze - 0.240), (h.X1 + 0.55, h.YE + 0.004, ze - 0.180))
    return b.obj("eave_lip", M["trim_x"], bevel=0.003)


def build(season, names, lt):
    """names: the cameras asked for; lt: the stage module."""
    materials(season)
    alone = set(names) == {"year_dec_window"}
    h.build()
    if season == "dec":
        with g.into("house"):
            her_room()
            if alone:
                close_up()
        with g.into("snow"):
            sn = Snow()
            snow_house(sn, fine=alone)
            sn.obj("snow_house", M["snow_deep" if alone else "snow"])
            if not alone:
                sn = Snow()
                snow_ground(sn)
                sn.obj("snow_ground", M["snow"])
                shrubs_and_fence()
                lamp_on_snow()
        if not alone:
            for ob in bpy.data.objects:                                       # the summer's pots are empty now
                if ob.name.startswith("pot_plant"):
                    ob.hide_render = True
            town_dec()
        with g.into("sky_lights"):
            g.light("snow_light", "SUN", (0, 0, 60), 0.26 if alone else 0.34, (0.36, 0.52, 1.0), "moon", rot=lt.sun_rot(248.0, 38.0 if alone else 22.0), size=30.0 if alone else 16.0)
    mt.haze_all(season)
    lt.install_hook()
    print(f"LAKE_TOWN year: {season} built for {sorted(names)}, {len(bpy.data.objects)} objects", flush=True)
