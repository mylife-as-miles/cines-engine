"""The building: a hall, one bay behind a rail, and the corridor beside it. Metres, floor at 0, the camera looks along +y.

         y 26  double doors, a cool window light in their panes
         |     |
         |cor- |   x 0.3 .. 2.5, tubes at 5.2, 8.4 (lit, unsteady), 11.6, 14.8 (lit), 18.0, 21.2 (lit, old); night lamps low in the walls
  y 6.5 ----+  |
  | bay     |  |   x -2.6 .. 0.2, bedhead lamp on the back wall, rail and curtain at y 3.2, an examination lamp behind the curtain
  y 3.2 - - +  |
  |  hall      |   x -2.6 .. 2.5, back to y -4.4
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector

import hospital_bay_mats as mats
from hospital_bay_kit import (M, add, bevel, dup, fillet, grid, holder, lathe, light, loft, mesh, prism, rbox, round_rect, smooth, span, sweep, text,
                              tube)
from hospital_bay_layers import group

X0, X1, YB, YF, YK, PX0, PX1, YE, H = -2.6, 2.5, -4.4, 3.2, 6.5, 0.2, 0.32, 26.0, 2.6
CLAD = 1.06                                         # top of the wall vinyl
RAIL_Z = 2.215
TUBE = (0.84, 1.00, 0.82)                           # a tired 4000 K tube: white with green in it
OLD = (0.78, 1.00, 0.72)
COOL = (0.10, 0.36, 0.66)                           # screens, a yard at night
NIGHT = (0.30, 0.58, 1.00)                          # the new lamps of the hall, turned down for the night: blue beside the old tubes


# ---------------------------------------------------------------- walls
def wall(name, p0, rz, L, paint, clad, doors=(), rail=(), z0=0.0, skirt=True):
    """One wall in its own space: +x along it, its face at y 0 looking to -y. doors: (a, b, top, kind). rail: pieces (a, b)."""
    h = holder(name, (p0[0], p0[1], 0), rz)
    V, F = [], []

    def face(a, b, c, d, w=0.0):
        if b - a > 1e-4 and d - c > 1e-4:
            k = len(V)
            V.extend([(a, w, c), (b, w, c), (b, w, d), (a, w, d)])
            F.append((k, k + 1, k + 2, k + 3))

    def strips(lo, hi, w):
        at = 0.0
        for a, b, top, *_ in sorted(doors):
            face(at, a - 0.0, lo, hi, w)
            face(a, b, max(lo, top), hi, w)
            at = b
        face(at, L, lo, hi, w)
    strips(z0, H, 0.0)
    mesh(name + " face", V, F, paint, smooth=None, parent=h)
    V, F = [], []
    strips(0.095, CLAD, -0.0025)
    mesh(name + " cladding", V, F, clad, smooth=None, parent=h)
    at, runs = 0.0, []
    for a, b, *_ in sorted(doors):
        runs.append((at, a - 0.065))
        at = b + 0.065
    runs.append((at, L))
    for k, (a, b) in enumerate(runs):
        if b - a < 0.05:
            continue
        sweep(f"{name} trim{k}", [(a, 0), (b, 0)], [(0.0, CLAD - 0.016), (0.0045, CLAD - 0.014), (0.006, CLAD - 0.004), (0.0035, CLAD + 0.004), (0.0, CLAD + 0.005)], M["rail plastic"], parent=h)
        if skirt:
            sec = [(0.0, 0.10), (0.0030, 0.10), (0.0045, 0.094), (0.0055, 0.050)] + [(0.0055 + 0.032 * (1 - math.cos(q)), 0.034 - 0.032 * math.sin(q)) for q in np.linspace(0.1, math.pi / 2, 7)] + [(0.046, 0.0), (0.0, 0.0)]
            sweep(f"{name} skirting{k}", [(a, 0), (b, 0)], sec, M["skirting"], parent=h)
    for k, (a, b) in enumerate(rail):
        bumper(f"{name} bumper{k}", a, b, h)
    for k, (a, b, top, kind) in enumerate(doors):
        door(f"{name} door{k}", a, b, top, kind, h)
    return h


def bumper(name, a, b, h, z=0.86):
    """A crash rail: a hollow vinyl profile, 145 mm deep, on its aluminium carrier, with moulded ends."""
    sec = [(0.0, -0.072), (0.014, -0.0725), (0.027, -0.066), (0.0335, -0.050), (0.0335, -0.018), (0.0305, -0.012), (0.0305, 0.012), (0.0335, 0.018), (0.0335, 0.050), (0.027, 0.066), (0.014, 0.0725), (0.0, 0.072)]
    sweep(name, [(a + 0.02, 0), (b - 0.02, 0)], [(d, z + q) for d, q in sec], M["rail plastic"], parent=h, smooth=50)
    for x, s in ((a + 0.02, -1), (b - 0.02, 1)):
        rings = []
        for q in np.linspace(0, math.pi / 2, 7):
            k, e = math.cos(q), math.sin(q)
            rings.append([(x + s * 0.020 * e, -d * (0.15 + 0.85 * k) if d > 0 else 0.0, z + w * (0.90 + 0.10 * k)) for d, w in sec])
        if s < 0:
            rings = rings[::-1]
        loft(name + " end", rings, M["dark plastic"], parent=h, smooth=60)


def door(name, a, b, top, kind, h):
    """A hospital door: steel-lined frame, painted leaf with a kick plate, push plate, a slot of glass. kind: one | two | dark."""
    w = b - a
    for x0, x1, z0, z1 in ((a - 0.055, a + 0.012, 0, top + 0.055), (b - 0.012, b + 0.055, 0, top + 0.055), (a + 0.012, b - 0.012, top - 0.012, top + 0.055)):
        span(name + " frame", (x0, x1), (-0.018, 0.125), (z0, z1), M["grey enamel"], 0.004, 2, h)
    if kind == "dark":                                                              # open on a dark room
        span(name + " room", (a - 1.2, b + 1.2), (2.2, 2.25), (0, H), M["dark plastic"], 0, parent=h)
        return
    leaves = [(a + 0.014, b - 0.014, 1)] if kind == "one" else [(a + 0.014, a + w / 2 - 0.0015, 1), (a + w / 2 + 0.0015, b - 0.014, -1)]
    for k, (x0, x1, s) in enumerate(leaves):
        y0, y1 = 0.040, 0.084
        vx = (x1 - 0.235, x1 - 0.095) if s > 0 else (x0 + 0.095, x0 + 0.235)
        vz = (1.02, 1.82)
        for p, q, r, t in ((x0, vx[0], 0.006, top - 0.016), (vx[1], x1, 0.006, top - 0.016), (vx[0], vx[1], 0.006, vz[0]), (vx[0], vx[1], vz[1], top - 0.016)):
            span(f"{name} leaf{k}", (p, q), (y0, y1), (r, t), M["door paint"], 0, parent=h)
        span(f"{name} glass{k}", vx, (0.060, 0.064), vz, M["door glass"], 0, parent=h)
        for p, q, r, t in ((vx[0] - 0.014, vx[0] + 0.004, vz[0] - 0.014, vz[1] + 0.014), (vx[1] - 0.004, vx[1] + 0.014, vz[0] - 0.014, vz[1] + 0.014),
                           (vx[0], vx[1], vz[0] - 0.014, vz[0] + 0.004), (vx[0], vx[1], vz[1] - 0.004, vz[1] + 0.014)):
            span(f"{name} bead{k}", (p, q), (y0 - 0.006, y0 + 0.014), (r, t), M["door paint"], 0.003, 2, h)
        span(f"{name} kick{k}", (x0 + 0.015, x1 - 0.015), (y0 - 0.0016, y0 + 0.001), (0.02, 0.30), M["stainless"], 0.0006, 1, h)
        px = x1 - 0.055 if s > 0 else x0 + 0.055
        span(f"{name} push{k}", (px - 0.0375, px + 0.0375), (y0 - 0.0016, y0 + 0.001), (0.98, 1.28), M["stainless"], 0.0006, 1, h)
        hx = x0 if s > 0 else x1
        for z in (0.22, 1.02, 1.80):
            tube(f"{name} hinge{k}", [(hx, y0 - 0.004, z), (hx, y0 - 0.004, z + 0.10)], 0.0065, M["stainless"], parent=h, seg=10)
        span(f"{name} closer{k}", (min(hx + s * 0.05, hx + s * 0.30), max(hx + s * 0.05, hx + s * 0.30)), (y0 - 0.045, y0), (top - 0.095, top - 0.035), M["aluminium"], 0.006, 2, h)


def shell():
    floor = mesh("floor", [(X0, YB, 0), (X1, YB, 0), (X1, YE, 0), (X0, YE, 0)], [(0, 1, 2, 3)], M["floor vinyl"], smooth=None)
    del floor
    wall("hall left", (X0, YB), 90, YF - YB, M["wall hall"], M["vinyl y"], rail=[(0.2, 7.2)])
    wall("bay left", (X0, YF), 90, YK - YF, M["wall bay side"], M["vinyl y"], rail=[(0.35, 3.05)])
    wall("bay back", (X0, YK), 0, PX0 - X0, M["wall bay back"], M["vinyl x"], rail=[(0.12, 2.68)])
    wall("bay right", (PX0, YK), -90, YK - YF, M["wall bay side"], M["vinyl y"], rail=[(0.25, 2.95)])
    # corridor: its left wall begins at the partition's end
    wall("corridor left", (PX1, YF), 90, YE - YF, M["wall hall"], M["vinyl y"], doors=[(3.35, 4.30, 2.06, "one"), (9.0, 9.95, 2.06, "one"), (14.6, 16.2, 2.06, "two")],
         rail=[(0.16, 3.22), (4.45, 8.86), (10.10, 14.45), (16.4, 22.6)])
    wall("corridor right", (X1, YE), -90, YE - YB, M["wall right"], M["vinyl y"], doors=[(6.4, 7.35, 2.06, "one"), (11.9, 12.85, 2.06, "dark"), (15.2, 16.75, 2.06, "two")],
         rail=[(0.2, 6.25), (7.5, 11.75), (13.0, 15.05), (16.9, 21.0), (21.4, 30.2)])
    wall("corridor end", (PX1, YE), 0, X1 - PX1, M["wall end"], M["vinyl x"], doors=[(0.24, 1.94, 2.06, "two")])
    wall("hall back", (X1, YB), 180, X1 - X0, M["wall end"], M["vinyl x"], rail=[(0.2, 4.9)])
    # the partition's end: plaster, and a guard of hard plastic where trolleys turn
    span("partition end", (PX0, PX1), (YF, YF + 0.06), (0, H), M["wall bay side"], 0)
    for x, s in ((PX0, -1), (PX1, 1)):
        sec = [(x + s * 0.0035, YF + 0.052), (x + s * 0.0035, YF + 0.004)] + [(x + s * (0.0035 - 0.0075 * (1 - math.cos(q))), YF - 0.0035 + 0.0075 * (1 - math.sin(q))) for q in np.linspace(0.2, 1.4, 5)] + \
              [(x - s * 0.048, YF - 0.0035), (x - s * 0.048, YF + 0.001), (x - s * 0.001, YF + 0.001), (x - s * 0.001, YF + 0.052)]
        if s < 0:
            sec = sec[::-1]
        prism("corner guard", sec, 1.33 - 0.102, M["grey plastic"], parent=None, loc=(0, 0, 0.102))
    sec = [(0.0, 0.10), (0.0035, 0.10), (0.0055, 0.06), (0.012, 0.022), (0.036, 0.003), (0.046, 0.0), (0.0, 0.0)]
    sweep("partition skirting", [(PX0, YF + 0.04), (PX0, YF), (PX1, YF), (PX1, YF + 0.04)], sec, M["skirting"])


# ---------------------------------------------------------------- the ceiling
def ceiling():
    """Lay-in tiles on a 600 grid, no two at the same height or of the same age."""
    rng = random.Random(8)
    gx = [X0, -2.17] + [-2.17 + 0.6 * k for k in range(1, 8)] + [X1]
    gy = [YB + 0.6 * k for k in range(int((YE - YB) / 0.6) + 1)] + [YE]
    wet = {(2, 14): 0.5, (3, 14): 0.5, (1, 16): 0.5, (6, 22): 1.0, (5, 28): 1.0}        # water marks; faint over the bed, where the clock is
    V, F, tone, wt = [], [], [], []
    holes = {(3, 9), (6, 9), (3, 4), (6, 4)}                                       # recessed fittings in the hall, switched off at night
    for i in range(len(gx) - 1):
        for j in range(len(gy) - 1):
            if (i, j) in holes:
                continue
            z = H + 0.004 + rng.random() * 0.002
            t = min(1.0, max(0.0, rng.gauss(0.62, 0.20)))
            if rng.random() < 0.06:
                t = 1.0
            k = len(V)
            V += [(x, y, z + rng.uniform(-0.0016, 0.0022)) for x, y in ((gx[i], gy[j]), (gx[i], gy[j + 1]), (gx[i + 1], gy[j + 1]), (gx[i + 1], gy[j]))]
            F.append((k, k + 1, k + 2, k + 3))
            tone += [t] * 4
            wt += [wet.get((i, j), 0.0)] * 4
    mesh("ceiling tiles", V, F, M["ceiling tile"], smooth=None, attrs=dict(tone=tone, wet=wt))
    V, F = [], []

    def bar(x0, x1, y0, y1, z):
        k = len(V)
        V.extend([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0, y0, z + 0.02), (x1, y0, z + 0.02), (x1, y1, z + 0.02), (x0, y1, z + 0.02)])
        F.extend([(k, k + 3, k + 2, k + 1), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)])
    for x in gx[1:-1]:
        bar(x - 0.012, x + 0.012, YB, YE, H)
    for y in gy[1:-1]:
        for a, b in zip(gx, gx[1:]):
            bar(a + 0.012, b - 0.012, y - 0.012, y + 0.012, H + 0.0006)
    for x, s in ((X0, 1), (X1, -1)):                                                # wall angle
        bar(min(x, x + s * 0.02), max(x, x + s * 0.02), YB, YE, H - 0.001)
    mesh("ceiling bars", V, F, M["t bar"], smooth=None)
    for i, j in sorted(holes):
        louvre((gx[i] + gx[i + 1]) / 2, (gy[j] + gy[j + 1]) / 2)
    for x, y in ((-1.27, 4.95), (1.13, 7.05), (1.13, 16.6)):                       # smoke heads and a sprinkler or two
        lathe("smoke head", [(0, -0.045), (0.018, -0.044), (0.030, -0.036), (0.034, -0.026), (0.048, -0.020), (0.050, -0.004), (0.050, 0.0), (0, 0)], M["white plastic"], 40, loc=(x, y, H))
    for x, y in ((-0.37, 5.55), (0.83, 5.6), (1.43, 12.9)):
        lathe("sprinkler", [(0, -0.030), (0.013, -0.030), (0.013, -0.028), (0.004, -0.026), (0.005, -0.008), (0.014, -0.004), (0.034, -0.0015), (0.036, 0.0), (0, 0)], M["chrome"], 28, loc=(x, y, H))


def louvre(x, y):
    """A recessed fitting with bright blades, off."""
    h = holder("louvre", (x, y, H))
    for a, b, c, d in ((-0.298, 0.298, -0.298, -0.286), (-0.298, 0.298, 0.286, 0.298), (-0.298, -0.286, -0.286, 0.286), (0.286, 0.298, -0.286, 0.286)):
        span("louvre edge", (a, b), (c, d), (-0.003, 0.05), M["t bar"], 0.001, 1, h)
    rbox("louvre tray", (0.58, 0.58, 0.004), (0, 0, 0.085), M["white enamel"], 0, parent=h)
    for k in range(3):
        tube("dead tube", [(-0.27, -0.19 + 0.19 * k, 0.055), (0.27, -0.19 + 0.19 * k, 0.055)], 0.008, M["label"], parent=h, seg=12)
    for k in range(1, 9):
        rbox("blade", (0.572, 0.0012, 0.042), (0, -0.286 + 0.0636 * k, 0.022), M["mirror blade"], 0, parent=h)
    for k in range(1, 4):
        rbox("blade", (0.0012, 0.572, 0.042), (-0.286 + 0.143 * k, 0, 0.022), M["mirror blade"], 0, parent=h)


# ---------------------------------------------------------------- lamps
def batten(name, x, y, on=None, strength=0.0, rgb=TUBE, tilt=0.0, seen=0.10):
    """A surface fitting along the corridor: white tray, ribbed cover, grey ends. `on` = its light group."""
    h = holder(name, (x, y, H), 0)
    h.rotation_euler.y = math.radians(tilt)
    L, w = 1.52, 0.150
    sec = [(-w / 2, 0.0), (-w / 2, -0.030), (-w / 2 + 0.006, -0.036), (w / 2 - 0.006, -0.036), (w / 2, -0.030), (w / 2, 0.0)]
    loft(name + " tray", [[(a, s * L / 2, b) for a, b in sec] for s in (-1, 1)][::-1], M["white enamel"], parent=h, smooth=30)
    c = [(w / 2 * 0.93 * math.cos(q), -0.036 - 0.052 * math.sin(q) ** 0.8) for q in np.linspace(0.0, math.pi, 15)]
    c = [(a, b) for a, b in c]
    rings = [[(a, y_, b) for a, b in c] for y_ in np.linspace(-L / 2 + 0.03, L / 2 - 0.03, 9)]
    m = M["cover off y"] if on is None else mats.lit_tube(name + " cover", rgb, strength, L / 2 - 0.03, "y", 0.34, end=0.16, dirt=0.55, ribs=0.011, seen=seen)
    k, n = len(rings), len(c)
    from hospital_bay_kit import quads
    cov = mesh(name + " cover", np.array(rings).reshape(-1, 3), quads(k, n)[:, ::-1], m, smooth=60, parent=h)
    for s in (-1, 1):
        pts = [(a * 1.03, b * 1.02) for a, b in [(-w / 2, 0.0)] + [(-w / 2, -0.036)] + [(w / 2 * 0.95 * math.cos(q), -0.036 - 0.054 * math.sin(q) ** 0.8) for q in np.linspace(math.pi, 0, 13)] + [(w / 2, -0.036), (w / 2, 0.0)]]
        e = prism(name + " end", pts, 0.034, M["grey plastic"], 0.003, 2, parent=h)
        e.rotation_euler = (math.pi / 2, 0, 0)
        e.location = (0, s * (L / 2 - 0.014) + 0.017, 0)
    if on:
        group(on, cov)
    return h


def bedhead(x=-1.30, z=1.70, L=1.20, strength=340.0):
    """The lamp over the trolley: a long wall fitting, one tube up and one down behind a ribbed cover. The light of the room."""
    h = holder("bedhead lamp", (x, YK, z))
    d = 0.088
    back = [(0.0, -0.052), (-0.020, -0.056), (-0.030, -0.050), (-0.030, 0.050), (-0.020, 0.056), (0.0, 0.052)]
    loft("bedhead body", [[(s * L / 2, a, b) for a, b in back] for s in (-1, 1)], M["white enamel"], parent=h, smooth=30)
    sec = [(-0.030, -0.046)] + [(-0.030 - (d - 0.030) * math.sin(q) ** 0.72, -0.046 * math.cos(q)) for q in np.linspace(0.12, math.pi - 0.12, 15)] + [(-0.030, 0.046)]
    xs = np.linspace(-L / 2 + 0.022, L / 2 - 0.022, 9)
    from hospital_bay_kit import quads
    P = np.array([[(x_, a, b) for a, b in sec] for x_ in xs])
    m = mats.lit_tube("bedhead cover", TUBE, strength, L / 2 - 0.022, "x", 0.30, end=0.11, dirt=0.35, ribs=0.008, seen=0.125)
    cov = mesh("bedhead glow", P.reshape(-1, 3), quads(len(xs), len(sec)), m, smooth=60, parent=h)
    for s in (-1, 1):
        pts = [(0.0, -0.056), (-0.034, -0.060)] + [(-0.032 - (d - 0.026) * math.sin(q) ** 0.72, -0.054 * math.cos(q)) for q in np.linspace(0.2, math.pi - 0.2, 13)] + [(-0.034, 0.060), (0.0, 0.056)]
        e = prism("bedhead end", pts, 0.026, M["grey plastic"], 0.004, 2, parent=h)                  # outline (y, z) pushed along x
        e.rotation_euler = (math.pi / 2, 0, math.pi / 2)
        e.location = (s * (L / 2 - 0.011) - 0.013, 0, 0)
    tube("pull cord", [(L / 2 - 0.16, -0.060, -0.050), (L / 2 - 0.160, -0.061, -0.155), (L / 2 - 0.158, -0.060, -0.290)], 0.0011, M["white plastic"], parent=h, seg=6)
    lathe("pull", [(0, 0), (0.0055, 0.001), (0.0068, 0.012), (0.0045, 0.030), (0.0015, 0.034), (0, 0.034)], M["white plastic"], 16, parent=h, loc=(L / 2 - 0.158, -0.060, -0.322))
    # its upper tube on the white ceiling, and from there down on the bed
    b = light("bay bounce", "AREA", (x + 0.04, YK - 1.30, H - 0.05), 12.0, TUBE, (1.20, 1.50), rot=(0, 0, 0))
    group("bay", cov)
    group("bounce", b)
    return cov


def exit_sign(x, z, w=0.44, h=0.20):
    """Over the doors at the far end: the lit green box with the running figure, a doorway and an arrow. No word on it."""
    from hospital_bay_kit import Mat

    def glow(name, rgb, k):
        m = Mat(name)
        e = m.n("ShaderNodeEmission")
        m.put(e.inputs["Color"], rgb)
        m.put(e.inputs["Strength"], k)
        m.surface(e.outputs[0])
        m.m.cycles.emission_sampling = "NONE"
        return m.m
    green, white = glow("exit green", (0.010, 0.420, 0.130), 2.6), glow("exit white", (0.80, 1.00, 0.88), 3.6)
    o = holder("exit sign", (x, YE - 0.075, z))
    rbox("exit box", (w + 0.024, 0.050, h + 0.024), (0, 0.027, 0), M["white enamel"], 0.006, 3, parent=o)
    parts = [rbox("exit face", (w, 0.003, h), (0, 0, 0), green, 0, parent=o)]

    def flat(name, pts):
        q = prism(name, pts, 0.0015, white, 0, parent=o, rot=(math.pi / 2, 0, 0), loc=(0, -0.0018, 0))
        parts.append(q)

    def limb(pts, a, b):
        for (x0, z0), (x1, z1), r0, r1 in zip(pts, pts[1:], np.linspace(a, b, len(pts)), np.linspace(a, b, len(pts))[1:]):
            d = math.hypot(x1 - x0, z1 - z0)
            n = (-(z1 - z0) / d, (x1 - x0) / d)
            flat("exit limb", [(x0 + n[0] * r0, z0 + n[1] * r0), (x0 - n[0] * r0, z0 - n[1] * r0), (x1 - n[0] * r1, z1 - n[1] * r1), (x1 + n[0] * r1, z1 + n[1] * r1)])
    flat("exit door", [(0.030, -0.082), (0.030, 0.082), (0.092, 0.082), (0.092, -0.082)])
    cx = -0.022
    flat("exit head", [(cx + 0.010 + 0.0135 * math.cos(q), 0.058 + 0.0135 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
    limb([(cx + 0.002, 0.040), (cx - 0.012, -0.012)], 0.0130, 0.0105)
    limb([(cx - 0.010, -0.008), (cx + 0.018, -0.034), (cx + 0.014, -0.074)], 0.0085, 0.0060)
    limb([(cx - 0.014, -0.010), (cx - 0.026, -0.044), (cx - 0.062, -0.050)], 0.0085, 0.0060)
    limb([(cx + 0.006, 0.034), (cx + 0.030, 0.014), (cx + 0.046, 0.024)], 0.0055, 0.0042)
    limb([(cx - 0.004, 0.036), (cx - 0.034, 0.026), (cx - 0.046, -0.002)], 0.0055, 0.0042)
    limb([(0.118, 0.0), (0.172, 0.0)], 0.0095, 0.0095)
    flat("exit arrow", [(0.166, 0.034), (0.204, 0.0), (0.166, -0.034)])
    li = light("exit light", "AREA", (x, YE - 0.16, z - 0.02), 5.0, (0.06, 1.00, 0.34), (w, h), aim=(x, YE - 3.0, 0.0), spread=170)
    group("exit", li, *parts)


def nightlight(name, x, y, side, power=5.5):
    """A louvred night lamp low in the wall: it lights the floor and nobody's eyes. side: +1 looks to +x, -1 to -x."""
    h = holder(name, (x, y, 0.365), 90 if side > 0 else -90)
    span("night plate", (-0.120, 0.120), (-0.0085, 0.0), (-0.050, 0.050), M["stainless"], 0.003, 2, h)
    span("night hood", (-0.100, 0.100), (-0.024, -0.006), (0.020, 0.032), M["stainless"], 0.002, 2, h)
    glow = span("night slot", (-0.096, 0.096), (-0.0135, -0.0080), (-0.030, 0.018), M["night lamp"], 0, parent=h)
    li = light(name + " light", "AREA", (x + side * 0.040, y, 0.375), power, NIGHT, (0.19, 0.030), aim=(x + side * 0.42, y, 0.0), spread=150)
    group("night", glow, li)


def lamps():
    from hospital_bay_kit import Mat
    bedhead()
    # one fitting in two burns in full, those between at a third: a ward at night, open and in use. The third is the unsteady one
    for k, (y, on, s, rgb) in enumerate(((5.2, "dim", 110.0, TUBE), (8.4, "tubes", 330.0, TUBE), (11.6, "flicker", 330.0, TUBE), (14.8, "dim", 110.0, TUBE), (18.0, "dim", 110.0, TUBE), (21.2, "tubes", 260.0, TUBE))):
        batten(f"batten{k}", 1.41 + 0.004 * k, y, on, s, rgb, tilt=(0.4, -0.3, 0.8, 0.2, -0.5, 0.3)[k])
    m = Mat("night lamp")
    e = m.n("ShaderNodeEmission")
    m.put(e.inputs["Color"], NIGHT)
    m.put(e.inputs["Strength"], 9.0)
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    for k, (x, y, sd) in enumerate(((X0, 1.75, 1), (PX1, 4.75, 1), (PX1, 9.6, 1), (PX1, 13.3, 1), (X1, 7.3, -1), (X1, 12.0, -1), (X1, 16.1, -1), (X1, 20.3, -1))):
        nightlight(f"night{k}", x, y, sd)
    exit_sign(1.41, 2.335)
    # the hall: one of the new panels over the chairs, turned down; the screens of an empty desk behind us
    panel = light("hall panel", "AREA", (-0.67, 1.30, 2.585), 76.0, NIGHT, (0.56, 0.56), rot=(0, 0, 0), spread=150)
    panel.visible_glossy = True                                                     # the polish of floor and chairs shows it
    desk = light("desk screens", "AREA", (1.7, -3.6, 1.25), 58.0, COOL, (1.5, 0.45), aim=(-0.4, 3.0, 0.9))
    desk.visible_glossy = True
    group("hall", panel, desk)
    yard = light("yard", "AREA", (1.41, YE + 1.2, 1.5), 210.0, COOL, (1.9, 1.4), aim=(1.41, 20.0, 0.3))
    group("yard", yard)
    bg = rbox("yard glow", (2.4, 0.02, 2.2), (1.41, YE + 1.35, 1.2), None, 0)
    m = Mat("yard light")
    e = m.n("ShaderNodeEmission")
    z = m.xyz(m.obj())[2]
    m.put(e.inputs["Color"], (0.14, 0.42, 0.74))
    m.put(e.inputs["Strength"], m.mr(z, -1.0, 1.0, 1.2, 5.6))
    m.surface(e.outputs[0])
    m.m.cycles.emission_sampling = "NONE"
    bg.data.materials.clear()
    bg.data.materials.append(m.m)
    group("yard", bg)


# ---------------------------------------------------------------- the bay's wall
def socket(h, x, z, kind="double", red=False):
    """A British switched socket in white plastic: rocker switches, three slots."""
    w = 0.146 if kind == "double" else 0.086
    o = holder("socket", (x, 0, z), 0, h)
    pl = prism("plate", round_rect(w, 0.086, 0.005, 4), 0.009, M["white plastic"], 0.0025, 3, parent=o)
    pl.rotation_euler = (math.pi / 2, 0, 0)
    for s in ((-0.5, 0.5) if kind == "double" else (0,)):
        cx = s * 0.072
        if kind == "blank":
            continue
        for dx, dz, a, b in ((0, 0.000, 0.0042, 0.0085), (-0.0111, -0.0222, 0.0068, 0.0042), (0.0111, -0.0222, 0.0068, 0.0042)):
            rbox("slot", (a, 0.002, b), (cx + dx, -0.0092, dz - 0.004), M["black plastic"], 0, parent=o)
        r = rbox("rocker", (0.011, 0.006, 0.018), (cx + (0.022 if s >= 0 else -0.022), -0.0095, 0.024), M["white plastic"], 0.0015, 2, parent=o)
        r.rotation_euler.x = math.radians(9 if s > 0 else -9)
        rbox("mark", (0.007, 0.0012, 0.0025), (cx + (0.022 if s >= 0 else -0.022), -0.0128, 0.0305), M["call red"], 0, parent=o)
    for dx in (-w / 2 + 0.013, w / 2 - 0.013):
        lathe("screw", [(0, 0.0012), (0.0028, 0.0010), (0.0034, 0.0), (0, 0)], M["chrome"], 12, parent=o, loc=(dx, -0.0090, 0.0), rot=(math.pi / 2, 0, 0))
    return o


def gas(h, x, z, ring):
    """A piped-gas outlet: round plate, coloured ring, socket; no letters."""
    o = holder("gas", (x, 0, z), 0, h)
    rx = (math.pi / 2, 0, 0)
    lathe("gas plate", [(0.0, 0.0), (0.046, 0.0), (0.046, 0.006), (0.043, 0.010), (0.030, 0.012), (0.0, 0.012)], M["gas white"], 48, parent=o, rot=rx)
    lathe("gas ring", [(0.0205, 0.011), (0.029, 0.011), (0.029, 0.018), (0.026, 0.021), (0.0205, 0.021)], M[ring], 48, parent=o, rot=rx)
    lathe("gas socket", [(0.0, 0.016), (0.0075, 0.016), (0.0085, 0.030), (0.0115, 0.034), (0.0195, 0.034), (0.0205, 0.030), (0.0205, 0.012)], M["chrome"], 40, parent=o, rot=rx)


def services():
    """The trunking along the back wall, what is plugged into it, and what hangs from it."""
    h = holder("services", (X0, YK, 0))
    z0, z1, a, b, d = 1.235, 1.455, 0.16, 1.69, 0.062
    sec = [(0.0, z0), (d - 0.010, z0), (d - 0.003, z0 + 0.003), (d, z0 + 0.010), (d, z0 + 0.066), (d - 0.004, z0 + 0.069), (d - 0.004, z0 + 0.072), (d, z0 + 0.075), (d, z1 - 0.010), (d - 0.003, z1 - 0.003), (d - 0.010, z1), (0.0, z1)]
    sweep("trunking", [(a, 0), (b, 0)], sec, M["white enamel"], parent=h, smooth=30)
    for x in (a, b):
        span("trunking end", (x - 0.006, x + 0.006), (-d - 0.003, 0), (z0 - 0.003, z1 + 0.003), M["grey plastic"], 0.003, 2, h)
    f = holder("trunking face", (0, -d, 0), 0, h)
    for x, k in ((0.30, "double"), (0.47, "double"), (0.62, "blank"), (1.30, "double")):
        socket(f, x, z1 - 0.072, k)
    for x, r in ((0.80, "gas white"), (0.91, "gas yellow"), (1.02, "black plastic")):
        gas(f, x, z1 - 0.070, r)
    for k in range(3):                                                              # seams of the cover
        span("seam", (0.70 + 0.5 * k - 0.0006, 0.70 + 0.5 * k + 0.0006), (-d - 0.0004, -d + 0.002), (z0 + 0.005, z1 - 0.005), M["black plastic"], 0, parent=h)
    # nurse call: a plate with a lamp and a socket, its lead, the hand unit hooked over the rail
    cx = 1.56
    pl = prism("call plate", round_rect(0.086, 0.146, 0.006, 4), 0.012, M["white plastic"], 0.003, 3, parent=f)
    pl.rotation_euler, pl.location = (math.pi / 2, 0, 0), (cx, 0, z1 - 0.100)
    lathe("call button", [(0, 0.021), (0.010, 0.020), (0.013, 0.016), (0.0135, 0.010), (0, 0.010)], M["call red"], 32, parent=f, rot=(math.pi / 2, 0, 0), loc=(cx, 0, z1 - 0.070))
    lathe("reset button", [(0, 0.016), (0.006, 0.0155), (0.008, 0.013), (0.008, 0.010), (0, 0.010)], M["switch green"], 24, parent=f, rot=(math.pi / 2, 0, 0), loc=(cx, 0, z1 - 0.108))
    w = [(cx, -d - 0.012, z1 - 0.145), (cx, -d - 0.040, z1 - 0.150), (cx + 0.01, -d - 0.052, z1 - 0.26), (cx - 0.05, -d - 0.040, z1 - 0.52), (cx - 0.17, -d - 0.05, z1 - 0.60),
         (cx - 0.26, -d - 0.07, z1 - 0.44), (cx - 0.29, -d - 0.09, z1 - 0.36)]
    tube("call lead", w, 0.0027, M["grey plastic"], bend=0.05, seg=8, parent=h)
    tube("bed lead", [(1.336, -d - 0.045, z1 - 0.085), (1.336, -d - 0.085, z1 - 0.10), (1.35, -d - 0.080, z1 - 0.36), (1.42, -d - 0.060, 0.62), (1.50, -d - 0.16, 0.50)], 0.0036, M["dark plastic"], bend=0.06, seg=8, parent=h)
    plug = rbox("plug", (0.048, 0.030, 0.050), (1.336, -d - 0.024, z1 - 0.088), M["dark plastic"], 0.007, 3, parent=h)
    del plug
    tube("plug lead", [(0.336, -d - 0.028, z1 - 0.095), (0.336, -d - 0.05, z1 - 0.13), (0.35, -d - 0.045, z1 - 0.50), (0.43, -d - 0.05, z1 - 0.64), (0.37, -d - 0.06, 0.60), (0.24, -d - 0.05, 0.42)], 0.0034, M["dark plastic"], bend=0.05, seg=8, parent=h)
    rbox("plug", (0.048, 0.030, 0.050), (0.336, -d - 0.022, z1 - 0.088), M["white plastic"], 0.007, 3, parent=h)
    # oxygen: a flow meter in its outlet, the tubing hung in a loop over it
    fx = 0.80
    lathe("flow body", [(0, 0), (0.011, 0), (0.011, 0.055), (0, 0.055)], M["chrome"], 24, parent=f, loc=(fx, -0.030, z1 - 0.070), rot=(math.pi / 2, 0, 0))
    lathe("flow tube", [(0, 0), (0.0135, 0), (0.0135, 0.115), (0.011, 0.120), (0, 0.120)], M["clear plastic"], 28, parent=f, loc=(fx, -0.074, z1 - 0.050))
    lathe("flow core", [(0, 0), (0.005, 0), (0.005, 0.110), (0, 0.110)], M["white plastic"], 16, parent=f, loc=(fx, -0.074, z1 - 0.050))
    lathe("flow cap", [(0, 0), (0.0155, 0), (0.0155, 0.012), (0, 0.012)], M["chrome"], 24, parent=f, loc=(fx, -0.074, z1 + 0.070))
    lathe("flow knob", [(0, 0), (0.015, 0), (0.017, 0.006), (0.017, 0.016), (0.013, 0.021), (0, 0.021)], M["gas white"], 20, parent=f, loc=(fx, -0.074, z1 - 0.112))
    lathe("flow foot", [(0, 0), (0.012, 0), (0.014, 0.040), (0, 0.040)], M["chrome"], 24, parent=f, loc=(fx, -0.074, z1 - 0.092))
    loop = [(fx, -0.078, z1 - 0.120)]
    rng = np.random.RandomState(2)
    for k in range(3):
        r = 0.095 + 0.013 * rng.rand()
        for q in np.linspace(0, 2 * math.pi, 22, endpoint=False):
            loop.append((fx + 0.004 + r * 0.60 * math.sin(q) + 0.006 * k, -0.082 - 0.006 * k - 0.004 * math.sin(3 * q + k), z1 - 0.200 - r + r * 1.25 * math.cos(q) * (1.0 if math.cos(q) > 0 else 1.25)))
    loop += [(fx + 0.03, -0.095, z1 - 0.40), (fx + 0.075, -0.088, z1 - 0.56), (fx + 0.06, -0.090, z1 - 0.66)]
    tube("oxygen tubing", loop, 0.0032, M["tubing"], seg=8, parent=f)


CLOCK = dict(x=-1.76, z=2.205, size=0.56)                                            # over him, beside the lamp: the first thing to be read


def clock(x=CLOCK["x"], z=CLOCK["z"], size=CLOCK["size"], when=3.35):
    """A plain wall clock, battery driven: white dial, twelve bold bars, flat black hands, a pressed cover glass. Nobody's name on it.
    It has to be read at 3.35 on a telephone: no numerals, they only make the dial grey from afar."""
    r = 0.158                                                                       # drawn at 32 cm across, then scaled
    h = holder("clock", (x, YK, z))
    h.scale = (size / 0.319,) * 3
    face = holder("clock face", (0, 0, 0), 0, h)
    face.rotation_euler = (math.pi / 2, 0, 0)                                       # its own z looks into the room, y up
    face.rotation_euler.z = 0
    lathe("clock case", [(0, 0.004), (r - 0.010, 0.004), (r - 0.004, 0.006), (r, 0.012), (r + 0.0015, 0.024), (r, 0.036), (r - 0.005, 0.042), (r - 0.011, 0.0425), (r - 0.0155, 0.039), (r - 0.0165, 0.030), (r - 0.0165, 0.016), (0, 0.016)],
          M["clock rim"], 128, parent=face, smooth=50)
    lathe("clock dial plate", [(0, 0.0185), (r * 0.70, 0.0183), (r - 0.0168, 0.0175)], M["clock dial"], 128, parent=face, smooth=60)
    pane = lathe("clock pane", [(0, 0.0465), (r * 0.35, 0.0460), (r * 0.65, 0.0440), (r * 0.84, 0.0415), (r - 0.0150, 0.0375)], M["clock glass"], 128, parent=face, smooth=80)
    pane.visible_shadow = False                                                     # the lamp under it grazes: glass would keep its light off the dial
    R = r - 0.0168
    for k in range(60):
        a = math.radians(90 - 6 * k)
        L, w = (0.0330, 0.0112) if k % 15 == 0 else (0.0250, 0.0082) if k % 5 == 0 else (0.0062, 0.0013)
        c = R - 0.0060 - L / 2
        t = rbox("tick", (L, w, 0.0003), (c * math.cos(a), c * math.sin(a), 0.01795), M["clock black"], 0, rot=(0, 0, a), parent=face)
        del t

    def hand(name, outline, z_, m, t=0.0009):
        o = prism(name, outline, t, m, 0.0002, 1, parent=face, loc=(0, 0, z_))
        return o
    hand("hour hand", [(-0.0092, -0.026), (0.0092, -0.026), (0.0076, 0.0790), (-0.0076, 0.0790)], 0.0235, M["clock black"])
    hand("minute hand", [(-0.0070, -0.030), (0.0070, -0.030), (0.0054, 0.1200), (-0.0054, 0.1200)], 0.0272, M["clock black"])
    hand("second hand", [(-0.0026, -0.034), (0.0026, -0.034), (0.0009, -0.010), (0.0005, 0.120), (-0.0005, 0.120), (-0.0009, -0.010)], 0.0306, M["clock red"], 0.0006)
    lathe("clock boss", [(0, 0.0335), (0.0088, 0.0332), (0.0104, 0.0318), (0.0104, 0.0235), (0, 0.0235)], M["clock black"], 32, parent=face)
    set_clock(when)
    # what the bed lamp gives the dial: a small lamp of the same colour, for the clock alone
    li = light("clock lamp", "AREA", (x + 0.25, YK - 0.90, z - 0.35), 21.5, TUBE, (0.30, 0.10), aim=(x, YK, z))
    c = bpy.data.collections.new("clock only")
    for o in h.children_recursive:
        if o.type == "MESH":
            c.objects.link(o)
    li.light_linking.receiver_collection = c
    group("clock", li)
    return h


def set_clock(when, second=None):
    """when: 3.35 is 3:35. The second hand stands where it stands: a quartz clock between two beats."""
    hh, mm = int(when), round((when - int(when)) * 100)
    ss = 47 if second is None else second
    for n, deg in (("hour hand", 30 * (hh % 12) + 0.5 * (mm + ss / 60)), ("minute hand", 6 * (mm + ss / 60)), ("second hand", 6 * ss + 0.4)):
        bpy.data.objects[n].rotation_euler.z = -math.radians(deg)


# ---------------------------------------------------------------- the rail and its curtain
def rail():
    import hospital_bay_cloth as cloth
    y = YF + 0.02
    # an aluminium track on droppers, a flange on each wall
    sec = [(-0.013, -0.010), (-0.004, -0.010), (-0.004, -0.007), (-0.010, -0.007), (-0.010, 0.010), (0.010, 0.010), (0.010, -0.007), (0.004, -0.007), (0.004, -0.010), (0.013, -0.010), (0.013, 0.013), (-0.013, 0.013)]
    loft("curtain track", [[(x, y + a, RAIL_Z + b) for a, b in sec] for x in (X0, PX0 - 0.0)], M["aluminium"], smooth=30)
    for x in (X0 + 0.004, PX0 - 0.004):
        rbox("track flange", (0.008, 0.060, 0.070), (x, y, RAIL_Z), M["aluminium"], 0.003, 2)
    for x in (-2.02, -0.66):
        tube("dropper", [(x, y, RAIL_Z + 0.012), (x, y, H - 0.006)], 0.0065, M["aluminium"], seg=14)
        lathe("dropper plate", [(0, -0.012), (0.012, -0.011), (0.026, -0.004), (0.027, 0), (0, 0)], M["aluminium"], 28, loc=(x, y, H))
        rbox("dropper clamp", (0.030, 0.032, 0.016), (x, y, RAIL_Z + 0.018), M["aluminium"], 0.003, 2)
    c = cloth.curtain()
    P = c["P"].astype(float).copy()
    P[..., 0] = np.maximum(P[..., 0] + 1.400, 0.006)                                  # x from the wall: 0 .. 1.40, scaled by draw()
    cu = grid("curtain", P, M["curtain"], uv=c["uv"])
    cu.location = (X0 + 0.025, y, RAIL_Z - 0.040 - 1.90)
    hooks = [1.400 + float(a) for a, _ in c["hooks"]]
    for k, x in enumerate(hooks + [None] * 4):                                        # four gliders nobody used, pushed along with the free edge
        g = holder("glider place", (0, y, RAIL_Z))
        g["along"], g["past"] = (x, 0.0) if x is not None else (1.400, 0.030 + 0.021 * (k - len(hooks)))
        rbox("glider", (0.010, 0.0066, 0.020), (0, 0, -0.010), M["white plastic"], 0.0015, 2, parent=g)
        if x is not None:
            tube("hook", [(0, 0, -0.018), (0, 0, -0.030), (0.004, 0.004, -0.039), (0.001, 0.006, -0.060)], 0.0011, M["white plastic"], seg=6, parent=g)
        else:
            tube("hook", [(0, 0, -0.018), (0, 0, -0.032), (0.004, 0, -0.040), (-0.001, 0, -0.046)], 0.0011, M["white plastic"], seg=6, parent=g)
    draw(-1.175)
    return cu


def draw(x1):
    """Draw the curtain until its free edge stands at x1 (-1.175 as it was left, -0.89 half over the gap, 0.17 closed)."""
    k = (x1 - X0 - 0.025) / 1.400
    for o in bpy.data.objects:
        if o.name.startswith("glider place"):
            o.location.x = X0 + 0.025 + max(0.012, o["along"] * k) + o["past"]
    bpy.data.objects["curtain"].scale = (k, min(1.18, k ** -0.55), 1.0)               # the folds open as it is pulled wide


def hold(p, x1, fist=(-0.298, -0.405, 1.406), along=(-0.08, -0.33, -0.94)):
    """The curtain in the closed right hand of the placed figure p, drawn to x1. fist, along: the middle of the fist and the way the cloth
    goes down through it, in the figure's own axes. A second mesh, which only the camera with her in it sees; draw() leaves it alone."""
    import hashlib
    from mathutils import Vector
    import hospital_bay_cloth as cloth
    m, o0 = p.root.matrix_world, np.array((X0 + 0.025, YF + 0.02, RAIL_Z - 0.040 - 1.90))
    g, d = np.array(m @ Vector(fist)), np.array(m.to_3x3() @ Vector(along))
    dg, V, F, n = bpy.context.evaluated_depsgraph_get(), [], [], 0
    for o in p.objects:                                                             # what the cloth has to go round: arm, sleeve, hand without the inside of the fist
        if o.type != "MESH" or o.get("never_rendered"):
            continue
        box = np.array([o.matrix_world @ Vector(q) for q in o.bound_box])
        if box[:, 1].max() < g[1] - 0.25 or box[:, 2].max() < 0.95:
            continue
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        v = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", v)
        M4 = np.array(o.matrix_world)
        v = v.reshape(-1, 3) @ M4[:3, :3].T + M4[:3, 3]
        me.calc_loop_triangles()
        f = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", f)
        f = f.reshape(-1, 3)
        q = v[f].mean(1)
        f = f[(q[:, 1] > g[1] - 0.24) & (np.abs(q[:, 2] - g[2]) < 0.45) & (np.linalg.norm(q - g, axis=1) > 0.032)]
        e.to_mesh_clear()
        if len(f):
            V.append(v)
            F.append(f + n)
            n += len(v)
    V, F = np.concatenate(V), np.concatenate(F)
    u, i = np.unique(F, return_inverse=True)
    cloth.HOLD.update(V=V[u] - o0, F=i.reshape(-1, 3))
    key = hashlib.sha1(np.round(V[u], 3).tobytes()).hexdigest()[:12]
    c = cloth.held(key, x1 - o0[0], g - o0, d)
    cu = grid("curtain held", c["P"], M["curtain"], uv=c["uv"])
    cu.location = o0
    P = c["P"].astype(float) + o0
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(q) for q in V[u]], [tuple(int(k) for k in q) for q in i.reshape(-1, 3)])
    near = np.array([tree.find_nearest(Vector(q))[3] or 9.0 for q in P.reshape(-1, 3)[np.linalg.norm(P.reshape(-1, 3) - g, axis=1) < 0.5]])
    row = P[np.argmin(np.abs(P[:, :16, 2].mean(1) - g[2])), :16]
    print(f"CURTAIN in the hand: {1000 * np.linalg.norm(row.mean(0) - g):.1f} mm from the middle of the fist, {1000 * np.linalg.norm(row - row.mean(0), axis=1).max():.0f} mm from its own axis at most; nearest to the arm {1000 * near.min():.1f} mm", flush=True)
    return cu


def extra_mats():
    """What only the building needs."""
    from hospital_bay_kit import Mat
    mats.metal("mirror blade", (0.60, 0.62, 0.62), 0.16)
    mats.plastic("clock rim", (0.016, 0.018, 0.019), 0.30, 0.10, 500.0, dirt=0.12)
    mats.plastic("clock red", (0.42, 0.030, 0.022), 0.4, 0.05)
    mats.lens_glass("door glass", 0.05, 0.02)
    mats.lens_glass("clear plastic", 0.06, 0.05)
    del Mat


def build():
    extra_mats()
    shell()
    ceiling()
    lamps()
    services()
    clock()
    rail()
