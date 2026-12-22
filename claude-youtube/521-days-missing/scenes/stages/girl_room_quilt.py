"""girl_room's camera `phone_quilt` (v2-01-09): her phone on her patchwork quilt at night, from straight above.

It is cut against basement_room's `phone_dark`, the other phone on a rough blanket: the same lens and distance, the phone at the
same place and size in the frame, the cloth's edge along the left and the top, a corner thrown back at the lower left, the light
from the left. Not a pretty flat-lay: a quilt that has been slept in for years, dragged into folds, its colours deep and dull in a
dark room (blue and teal against wine and rose, no more), one weak lamp on the left and blue shade on the right, and the phone
left in a hollow of it as if someone had just gone out.

A small set of its own, 30 m from the room, so nothing the room's other cameras see is touched: girl_room hides the room for this
camera and this set for the others. The quilt is a slab of two cloths and the filling between them: the squares with their
prints, the sunk seams, the hand quilting (a running stitch round each square and across it), the puckers a stitch pulls, the
washing, the bound edge. All of it is worked out in numpy on the quilt's own pattern (metres) and used twice, as the relief of the
mesh and as its cloth's colour. The phone is the coral one, used, its glass dark with the desk lamp soft in it, finger marks and
fine scratches where the light lies. No icon, no brand, no letter anywhere.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import girl_room_mats as mt

AT = Vector((30.0, 0.0, 0.0))                                   # the set's own corner of the file
DIST, ELEV, IN_FRAME = 1.061977, math.radians(68.43128), (0.50, 0.56)      # basement_room's phone camera (the numbers must stay its)
PHONE = dict(w=0.0712, l=0.1592, d=0.0080, r=0.0112, bezel=0.0032, disp_r=0.0085, out=0.0019, lip=0.0008, under=0.0012)
TURN, TILT = -2.6, (1.0, -1.4)                                   # a little askew (degrees); how it lies on the cloth
PX = 0.0003                                                     # one pixel of the cloth's pictures (m)
U0, U1, V0, V1 = -0.283, 0.520, -0.281, 0.205                   # the quilt's pattern: x to the right of the frame, y up in it
BORDER, BOX, BIND = 0.040, 0.124, 0.0085                         # the strip round the squares, a square, the bound edge
CROOKED = 3.6                                                   # how the quilt lies in the frame (degrees)
CREASE, OUTWARD, ROLL = (-0.2865, -0.0664), (-0.764, -0.645), 0.0125     # the thrown-back corner: a point of the fold, away from it, its radius

# old dyes, washed for years: two families only, blue-green and wine-rose, and an unbleached cotton
TEAL, BLUE, WINE = (0.026, 0.076, 0.098), (0.030, 0.045, 0.118), (0.108, 0.020, 0.032)
ROSE, OAT, OCHRE = (0.190, 0.074, 0.082), (0.235, 0.206, 0.168), (0.165, 0.117, 0.050)
CORAL = (0.285, 0.062, 0.072)                                   # the phone's case
# the squares, row by row from the top: (cloth, print, the print's colour)
SQUARES = (((BLUE, "plain", OAT), (OAT, "stripes", BLUE), (WINE, "plain", OAT), (TEAL, "dots", OAT), (ROSE, "plain", OAT), (BLUE, "gingham", OAT)),
           ((ROSE, "gingham", OAT), (TEAL, "plain", OAT), (BLUE, "dots", OAT), (OAT, "flowers", ROSE), (WINE, "plain", OAT), (TEAL, "stripes", OAT)),
           ((WINE, "plain", OAT), (OAT, "dots", TEAL), (ROSE, "plain", OAT), (TEAL, "gingham", OAT), (BLUE, "plain", OAT), (OAT, "stripes", WINE)),
           ((TEAL, "plain", OAT), (BLUE, "stripes", OAT), (WINE, "dots", OAT), (BLUE, "plain", OAT), (ROSE, "gingham", OAT), (TEAL, "plain", OAT)))
# the folds it has been dragged into, over the frame's own x, y (m): from, to, how far the middle bends out, height, width
FOLDS = (((0.215, 0.300), (0.060, -0.330), 0.022, 0.0205, 0.0165), ((0.345, 0.270), (0.235, -0.310), -0.018, 0.0235, 0.0210),
         ((-0.240, 0.215), (-0.072, 0.036), 0.014, 0.0145, 0.0125), ((-0.060, 0.240), (0.118, 0.116), -0.012, 0.0145, 0.0125),
         ((0.000, -0.112), (0.225, -0.190), 0.012, 0.0120, 0.0115), ((-0.222, 0.050), (-0.112, -0.160), -0.012, 0.0100, 0.0120),
         ((0.095, 0.085), (0.330, 0.030), 0.016, 0.0095, 0.0105), ((-0.115, -0.085), (-0.010, -0.250), 0.010, 0.0105, 0.0125))
OBJECTS = []
LIGHTS = {}


# ---------------------------------------------------------------- numbers
def _s(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def noise(u, v, seed):
    """Smooth value noise, -1..1, at the points u, v (arrays, in cells)."""
    u, v = np.broadcast_arrays(np.asarray(u, np.float64), np.asarray(v, np.float64))
    iu, iv = np.floor(u), np.floor(v)
    fu, fv = _s(u - iu).astype(np.float32), _s(v - iv).astype(np.float32)
    iu, iv = iu.astype(np.int64), iv.astype(np.int64)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 974634777) & 0x7FFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0x7FFFFFFF
        return (((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0).astype(np.float32)
    a = h(iu, iv) * (1 - fu) + h(iu + 1, iv) * fu
    b = h(iu, iv + 1) * (1 - fu) + h(iu + 1, iv + 1) * fu
    return a * (1 - fv) + b * fv


def fractal(u, v, seed, octaves=3, rough=0.5):
    out, k, a = 0.0, 1.0, 1.0
    for i in range(octaves):
        out, k, a = out + a * noise(u * k, v * k, seed + 31 * i), k * 2.03, a * rough
    return out / sum(rough ** i for i in range(octaves))


def _line(d, half, soft=0.00025):
    return _s((half + soft - d) / (2 * soft))


# ---------------------------------------------------------------- the quilt's pattern
def _print(kind, x, y):
    """How much of the print's colour lies at x, y of a square (m)."""
    if kind == "dots":
        p = 0.0098
        row = np.floor(y / p)
        xx = x / p + 0.5 * (row % 2)
        return _s((0.175 - np.hypot(xx - np.floor(xx) - 0.5, y / p - row - 0.5)) / 0.05) * 0.80
    if kind == "stripes":
        q = x / 0.0092
        return _s((0.150 - np.abs(q - np.floor(q) - 0.5)) / 0.035) * 0.80
    if kind == "gingham":
        def f(q):
            q = q / 0.0136
            return _s((np.abs(q - np.floor(q) - 0.5) - 0.25) / 0.02 + 0.5)
        return (f(x) + f(y)) * 0.36
    if kind == "flowers":                                       # five round petals about a middle, a leaf beside it
        p = 0.0205
        row = np.floor(y / p)
        xx = x / p + 0.5 * (row % 2)
        col = np.floor(xx)
        ax, ay = (xx - col - 0.5) * p, (y / p - row - 0.5) * p
        ang, rad = np.arctan2(ay, ax) + col * 2.1 + row * 3.7, np.hypot(ax, ay)
        petal = 0.0046 * (0.62 + 0.38 * np.abs(np.cos(2.5 * ang)) ** 0.6)
        k = _s((petal - rad) / 0.0006) * _s((rad - 0.0011) / 0.0005) * 0.75
        return np.maximum(k, _s((0.0016 - np.hypot(ax - 0.0085, (ay - 0.0055) * 1.9)) / 0.0005) * 0.5)
    return np.zeros_like(x)


def pattern():
    """The cloth in its own plane: (colour of the face, colour of the back, relief of the face in metres), arrays over the pattern
    at PX, rows from V0 up."""
    nu, nv = int(round((U1 - U0) / PX)), int(round((V1 - V0) / PX))
    u = (U0 + (np.arange(nu, dtype=np.float32) + 0.5) * PX)[None, :].repeat(nv, 0)
    v = (V0 + (np.arange(nv, dtype=np.float32) + 0.5) * PX)[:, None].repeat(nu, 1)
    edge = np.minimum(np.minimum(u - U0, U1 - u), np.minimum(v - V0, V1 - v))
    # seams sewn by hand are never quite straight, and the squares were cut a little uneven
    su = u - U0 - BORDER + 0.0013 * noise(v / 0.031, u / 0.2, 3) + 0.0007 * noise(v / 0.011, u / 0.2, 4)
    sv = V1 - BORDER - v + 0.0013 * noise(u / 0.029, v / 0.2, 5) + 0.0007 * noise(u / 0.012, v / 0.2, 6)
    iu, iv = np.floor(su / BOX).astype(np.int64), np.floor(sv / BOX).astype(np.int64)
    pu, pv = su - (iu + 0.5) * BOX, sv - (iv + 0.5) * BOX           # from the square's middle
    inside = (su > 0) & (sv > 0)
    du = np.where(inside, BOX / 2 - np.abs(pu), np.where(su < 0, -su, 1.0))
    dv = np.where(inside, BOX / 2 - np.abs(pv), np.where(sv < 0, -sv, 1.0))
    seam = np.minimum(np.minimum(du, dv), np.abs(edge - BIND))
    cloth, inkcol = np.empty((nv, nu, 3), np.float32), np.empty((nv, nu, 3), np.float32)
    cloth[:], inkcol[:] = (0.026, 0.028, 0.070), (0.120, 0.115, 0.160)
    a, b = u / 0.0090, v / 0.0090                               # the border: a dark cloth with a small worn speck
    ja, jb = np.floor(a), np.floor(b)
    ink = _s((0.15 - np.hypot(a - ja - 0.5 + 0.18 * np.sin(ja * 12.9 + jb * 4.1), b - jb - 0.5 + 0.18 * np.sin(ja * 7.7 + jb * 9.3))) / 0.06) * 0.7
    rng = np.random.default_rng(9)
    for j, row in enumerate(SQUARES):
        for i, (c, kind, pc) in enumerate(row):
            t, ox, oy, shade = math.radians(rng.uniform(-3.4, 3.4)), rng.uniform(0, 0.02), rng.uniform(0, 0.02), rng.uniform(0.86, 1.10)
            m = inside & (iu == i) & (iv == j)
            x, y = pu[m] * math.cos(t) - pv[m] * math.sin(t) + ox, pu[m] * math.sin(t) + pv[m] * math.cos(t) + oy
            cloth[m], inkcol[m], ink[m] = np.array(c, np.float32) * shade, pc, _print(kind, x, y)
    bind = edge < BIND
    cloth[bind], ink[bind] = np.array(WINE) * 0.8, 0.0
    # the print sits in the threads, and years of washing have taken some of it
    gone = np.clip(0.86 + 0.24 * fractal(u / 0.0016, v / 0.0016, 21, 2) + 0.22 * fractal(u / 0.045, v / 0.045, 22, 2), 0.0, 1.0)
    face = cloth + (inkcol - cloth) * (ink * gone)[..., None]

    # the quilting: a line 8 mm inside each square's seams and the two diagonals, sewn by hand; here and there a stitch is gone
    quilted = inside & (edge > BIND)
    ring = np.where(quilted, np.abs(seam - 0.0080), np.abs(edge - BIND - 0.0125))
    a, b = (pu + pv) / math.sqrt(2), (pu - pv) / math.sqrt(2)
    mid = quilted & (seam > 0.0080)
    diag1, diag2 = np.where(mid, np.abs(b), 1.0), np.where(mid, np.abs(a), 1.0)
    wob = 0.00030 * noise(u / 0.009, v / 0.009, 33)
    lost = _s((noise(u / 0.017, v / 0.017, 36) + 0.42) / 0.06)

    def stitches(d, s, k):
        q = s / 0.0043 + 0.10 * noise(s / 0.017, k, 35) + k * 0.37
        q = q - np.floor(q)
        return _line(np.abs(d + wob), 0.00034, 0.00022) * _s((q - 0.03) / 0.07) * _s((0.66 - q) / 0.07) * lost
    thread = np.maximum(stitches(ring, np.where(du < dv, v, u), 0.0), np.maximum(stitches(diag1, a, 1.0), stitches(diag2, b, 2.0)))
    line = np.minimum(ring, np.minimum(diag1, diag2))

    # the relief: the filling, lumpy with age, rises from every line of stitches and every seam; the thread pulls the cloth into puckers
    lumps = 0.74 + 0.62 * fractal(u / 0.034, v / 0.034, 38, 2)
    puff = 0.0074 * np.where(mid, 1.0, 0.42) * lumps * (1.0 - np.exp(-(line / 0.0080) ** 1.15)) * _s(seam / 0.0052 + 0.12)
    near = np.exp(-np.minimum(seam, ring) / 0.0066)
    puck = near * np.where(du < dv, noise(u / 0.030, v / 0.0068, 42), noise(u / 0.0068, v / 0.030, 41))
    puck = puck + np.exp(-diag1 / 0.0070) * noise(a / 0.0074, b / 0.032, 43) + np.exp(-diag2 / 0.0070) * noise(b / 0.0074, a / 0.032, 44)
    warp = 0.8 * noise(u / 0.055, v / 0.055, 50)
    rumple = fractal(u / 0.034 + warp, v / 0.022, 51, 3, 0.55)
    # slept on: short sharp creases, most of them slanting the way the cloth was dragged
    p, q = u * 0.82 - v * 0.57, u * 0.57 + v * 0.82
    crease = np.maximum(1.0 - np.abs(fractal(p / 0.021 + warp, q / 0.075, 53, 2)) * 1.6 - 0.62, 0.0) / 0.38
    crease = crease * _s((noise(u / 0.07, v / 0.07, 54) + 0.35) / 0.7)
    relief = puff + 0.00125 * puck + 0.0017 * rumple + 0.0026 * crease ** 1.5 * _s(line / 0.005)
    band = np.clip(edge / BIND, 0.0, 1.0)                       # the bound edge: a round strip of its own, sewn down at its inner side
    run = np.where(np.minimum(u - U0, U1 - u) < np.minimum(v - V0, V1 - v), v, u)
    relief = np.where(bind, 0.0022 * np.sqrt(np.clip(1.0 - (2 * band - 1.0) ** 2, 0.0, 1.0)) + 0.0005 * noise(run / 0.006, 0.5, 47), relief)
    relief = relief - 0.0009 * _line(seam, 0.0005, 0.0009)
    fine = 0.00016 * thread - 0.00020 * _line(line, 0.0005, 0.0006) * (1 - thread)

    # the threads of the cloth, the wear (crowns and the seams' edges rubbed pale), what has settled in the valleys
    tu, tv = np.floor(u / 0.00062).astype(np.int64), np.floor(v / 0.00066).astype(np.int64)
    ru, rv = (np.random.default_rng(k).normal(0, 1, 4000).astype(np.float32) for k in (61, 62))
    weave = 0.055 * ru[(tu + iu * 97 + iv * 311) % 4000] + 0.055 * rv[(tv + iu * 131 + iv * 17) % 4000] + 0.05 * noise(u / 0.0007, v / 0.0007, 63)
    crown = np.clip(relief / 0.0080, 0.0, 1.0)
    rub = 0.02 + 0.15 * _s((crown - 0.55) / 0.45) * np.clip(0.35 + 1.1 * fractal(u / 0.05, v / 0.05, 71, 3), 0, 1.5)
    rub = rub + 0.34 * _line(np.abs(seam - 0.0012), 0.0004, 0.0008) * np.clip(0.25 + 1.2 * noise(u / 0.007, v / 0.007, 72), 0, 1) + 0.20 * crease ** 2
    rub = np.where(bind, 0.55 * np.clip(0.2 + noise(run / 0.018, band * 2, 73), 0, 1), rub)
    dull = (1.0 - 0.36 * np.exp(-(seam / 0.0026))) * (1.0 - 0.22 * np.exp(-(line / 0.0022)))
    blot = 0.96 + 0.13 * fractal(u / 0.075, v / 0.075, 75, 3)
    # where it has been washed and lain on most the dye is half gone; a few old stains with a darker rim; pills of rubbed cotton
    pale = 0.50 * _s((fractal(u / 0.115, v / 0.090, 81, 4, 0.6) + 0.10) / 0.55)
    stain = np.zeros_like(u)
    for x, y, size, k in ((0.118, -0.128, 0.052, 1.0), (-0.168, 0.128, 0.036, 0.8), (0.262, 0.060, 0.058, 0.9), (-0.030, -0.205, 0.030, 0.7), (0.020, 0.150, 0.022, 0.8)):
        d = np.hypot(u - x, (v - y) * 1.18) / size + 0.42 * fractal(u / 0.026, v / 0.026, 83 + int(size * 1000), 3)
        stain = np.maximum(stain, k * (0.52 * _s((1.0 - d) / 0.10) + 0.42 * np.exp(-((d - 0.94) / 0.055) ** 2)))
    pu2, pv2 = u / 0.0034, v / 0.0034
    ja, jb = np.floor(pu2), np.floor(pv2)
    at = np.hypot(pu2 - ja - 0.5 - 0.3 * np.sin(ja * 91.7 + jb * 47.3), pv2 - jb - 0.5 - 0.3 * np.sin(ja * 53.1 + jb * 77.9))
    pill = _s((0.17 - at) / 0.07) * (np.sin(ja * 12.7 + jb * 78.2) > 0.25) * _s((fractal(u / 0.040, v / 0.040, 84, 2) + 0.05) / 0.4)

    def finish(c, stitch):
        grey = c.mean(axis=2, keepdims=True) * np.array((1.12, 1.0, 0.90), np.float32) + np.array((0.030, 0.027, 0.024), np.float32)
        c = c + (grey - c) * pale[..., None]
        c = c + (np.array((0.235, 0.215, 0.195), np.float32) - c) * np.clip(rub, 0, 0.8)[..., None]
        c = c * (1.0 - stain[..., None] * np.array((0.34, 0.46, 0.60), np.float32))
        c = c + (np.array((0.215, 0.195, 0.175), np.float32) - c) * (0.45 * pill)[..., None]
        c = c * ((1.0 + weave) * dull * blot)[..., None]
        t = np.array((0.300, 0.270, 0.220), np.float32) * (0.90 + 0.14 * noise(u / 0.0008, v / 0.0008, 77))[..., None]
        return np.clip(c + (t - c) * (stitch * 0.88)[..., None], 0.0, 1.0).astype(np.float32)
    # the back: one ochre cloth, the same stitches coming through, and where the corner is thrown back a broad and two thin wine
    # stripes: the rough blanket's own, at the place where it has them in the next picture
    q = np.abs(u * 0.312 + v * 0.950 + 0.262 + 0.0012 * noise(u / 0.05, v / 0.05, 78))
    stripe = np.maximum(_s((0.0175 - q) / 0.0012), _s((0.0036 - np.abs(q - 0.0285)) / 0.0012)) * 0.92
    back = np.empty_like(cloth)
    back[:] = OCHRE
    back = back + (np.array(WINE, np.float32) * 0.9 - back) * (stripe * gone)[..., None]
    back[bind] = np.array(WINE) * 0.8
    return finish(face, thread), finish(back, thread), (relief + fine + 0.00035 * pill).astype(np.float32)


def image(name, rgb):
    """An array (rows from the bottom up) as an image of the file, its numbers as they are."""
    h, w = rgb.shape[:2]
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = rgb if rgb.ndim == 3 else rgb[..., None]
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(px.ravel())
    im.update()
    return im


def blur(a, n):
    """Box blur, twice, over 2 n + 1 pixels."""
    for _ in range(2):
        for ax in (0, 1):
            p = np.pad(a, [(n + 1, n) if k == ax else (0, 0) for k in (0, 1)], mode="edge").astype(np.float64).cumsum(ax)
            hi = np.take(p, np.arange(2 * n + 1, p.shape[ax]), ax)
            lo = np.take(p, np.arange(0, p.shape[ax] - 2 * n - 1), ax)
            a = ((hi - lo) / (2 * n + 1)).astype(np.float32)
    return a


def cloth_material(name, colour, detail, sheen=0.15):
    """Old washed cotton: the picture of the pattern, and the relief too fine for the mesh as a bump (in millimetres)."""
    m, nt, b = mt._new(name)
    for im, to in ((colour, "Base Color"), (detail, None)):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = im, "EXTEND"
        nt.links.new(mt._uv(nt), t.inputs["Vector"])
        if to:
            nt.links.new(t.outputs["Color"], b.inputs[to])
        else:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 1.0, 0.001
            nt.links.new(t.outputs["Color"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.90
    b.inputs["Specular IOR Level"].default_value = 0.14
    b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = sheen, 0.5
    return m


# ---------------------------------------------------------------- how it lies
def _folds(x, y):
    """The folds at x, y: (height, shift in x, shift in y): a fold stands on cloth it has pulled in from both its sides."""
    z, dx, dy = np.zeros_like(x), np.zeros_like(x), np.zeros_like(x)
    for k, (a, b, bend, high, wide) in enumerate(FOLDS):
        a, b = np.array(a), np.array(b)
        ln = np.hypot(*(b - a))
        t = (b - a) / ln
        n = np.array((-t[1], t[0]))
        if n[0] < 0:
            n = -n                                              # d grows to the right, away from the lamp
        s = ((x - a[0]) * t[0] + (y - a[1]) * t[1]) / ln
        d = (x - a[0]) * n[0] + (y - a[1]) * n[1] - bend * 4 * s * (1 - s) - 0.0055 * noise(s * ln / 0.045, 0.5, 840 + k) - 0.0022 * noise(s * ln / 0.017, 0.5, 850 + k)
        end = _s(s / 0.24) * _s((1 - s) / 0.24) * (0.86 + 0.22 * noise(s * ln / 0.060, 0.5, 860 + k))
        w = wide * np.where(d > 0, 0.70, 1.22)                  # it leans: steep on the side away from the lamp, a tight valley at its foot
        z = z + end * high * (1.0 / np.cosh(d / w) ** 2 - 0.20 * np.exp(-((d - 1.35 * wide) / (0.45 * wide)) ** 2))
        pull = -end * 0.5 * 0.55 * high * high / wide * np.tanh(d / wide)
        dx, dy = dx + n[0] * pull, dy + n[1] * pull
    return z, dx, dy


def _bed(x, y):
    """The hollow of a mattress someone sleeps on."""
    return 0.0060 * noise(x / 0.21 + 0.3, y / 0.17 + 1.7, 81) + 0.0035 * noise(x / 0.09, y / 0.11, 82)


def _phone_out(x, y):
    """Distance outside the phone's outline (m, 0 on it)."""
    c, s = math.cos(math.radians(-TURN)), math.sin(math.radians(-TURN))
    a, b, r = np.abs(x * c - y * s), np.abs(x * s + y * c), PHONE["r"]
    qa, qb = a - (PHONE["w"] / 2 + PHONE["out"] - r), b - (PHONE["l"] / 2 + PHONE["out"] - r)
    return np.maximum(np.hypot(np.maximum(qa, 0), np.maximum(qb, 0)) + np.minimum(np.maximum(qa, qb), 0) - r, 0.0)


def _quads(h, w):
    i = np.arange(h * w).reshape(h, w)
    return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)


def quilt():
    face, back, relief = pattern()
    k = 6                                                       # a vertex every 1.8 mm; what is finer goes into the bump
    coarse = blur(relief, k // 2)
    detail = (relief - coarse) * 1000.0
    nv, nu = relief.shape
    ju, jv = np.unique(np.r_[np.arange(0, nu, k), nu - 1]), np.unique(np.r_[np.arange(0, nv, k), nv - 1])
    U, V = np.meshgrid(U0 + (U1 - U0) * ju / (nu - 1), V0 + (V1 - V0) * jv / (nv - 1))
    H = coarse[np.ix_(jv, ju)].astype(np.float64)
    uv = np.stack(np.meshgrid(ju / (nu - 1), jv / (nv - 1)), -1)
    edge = np.minimum(np.minimum(U - U0, U1 - U), np.minimum(V - V0, V1 - V))
    # the flat pattern with its corner cut round and its edges pulled out of true by the quilting
    X, Y = U.copy(), V.copy()
    R = 0.042
    a, b = np.clip((U0 + R - U) / R, 0, 1), np.clip((V - V1 + R) / R, 0, 1)
    both = (a > 0) & (b > 0)
    X, Y = np.where(both, U0 + R - R * a * np.sqrt(1 - b * b / 2), X), np.where(both, V1 - R + R * b * np.sqrt(1 - a * a / 2), Y)
    X, Y = X + 0.0060 * noise(Y / 0.115 + 2.0, X / 0.6, 91) + 0.0018 * noise(Y / 0.036, X / 0.3, 92), Y + 0.0075 * noise(X / 0.135 + 5.0, Y / 0.6, 93) + 0.0018 * noise(X / 0.040, Y / 0.3, 94)
    # nobody has laid it out: it is dragged out of square and lies crooked
    X, Y = X + 0.0085 * noise(Y / 0.145 + 0.4, X / 0.21, 98), Y + 0.0105 * noise(X / 0.165 + 0.7, Y / 0.19, 99)
    c, s = math.cos(math.radians(CROOKED)), math.sin(math.radians(CROOKED))
    X, Y = X * c - Y * s, X * s + Y * c
    # the corner thrown back over a soft roll
    n = np.array(OUTWARD) / np.hypot(*OUTWARD)
    t = np.array((-n[1], n[0]))
    s, w = (X - CREASE[0]) * n[0] + (Y - CREASE[1]) * n[1], (X - CREASE[0]) * t[0] + (Y - CREASE[1]) * t[1]
    s = s + 0.0050 * noise(w / 0.06, 3.1, 95) + 0.35 * w * w
    r = ROLL * (1.0 + 0.12 * noise(w / 0.05, 8.1, 96))
    ang = np.clip(s / r, 0.0, math.pi)
    past = np.maximum(s - math.pi * r, 0.0)
    off = np.where(s > 0, r * np.sin(ang) - past - s, 0.0)
    X, Y = X + n[0] * off, Y + n[1] * off
    # the flap is not flat: it stands up a little behind the roll and sinks to its tip
    lift = np.where(s > 0, r * (1.0 - np.cos(ang)), 0.0) + 0.0085 * _s(past / 0.030) * np.exp(-((past - 0.045) / 0.032) ** 2) * (1 + 0.5 * noise(w / 0.045, 1.7, 97))
    up = np.where(s > 0, np.sin(ang), 0.0)
    N = np.stack([n[0] * up, n[1] * up, np.where(s > 0, np.cos(ang), 1.0)], -1)
    P = np.stack([X, Y, lift], -1)
    half = 0.0016 + 0.0024 * _s(edge / 0.026)
    top, bot = P + N * (half + H)[..., None], P - N * (half + 0.62 * H)[..., None]
    fall = 1.0 - 0.55 * _s(past / 0.03)                         # what lies on a fold takes only part of it over
    for q in (top, bot):
        z, dx, dy = _folds(q[..., 0], q[..., 1])
        q[..., 2] += _bed(q[..., 0], q[..., 1]) + z * fall
        q[..., 0] += dx
        q[..., 1] += dy
    # the phone's weight: the cloth under it is pressed to its back, and rises again round it
    level = float(np.percentile(top[..., 2][(_phone_out(top[..., 0], top[..., 1]) <= 0) & (s <= 0)], 72))
    for q, depth in ((top, 0.0), (bot, 0.004)):
        lim = level + math.tan(math.radians(TILT[0])) * q[..., 1] - math.tan(math.radians(TILT[1])) * q[..., 0] - depth + 0.42 * _phone_out(q[..., 0], q[..., 1]) ** 0.92
        z = q[..., 2]
        q[..., 2] = np.where(past > 0, z, z - 0.0012 * np.log1p(np.exp(np.clip((z - lim) / 0.0012, -30, 30))))
    h, wd = U.shape
    fine = image("quilt_detail", detail)
    mats = [cloth_material("quilt face", image("quilt_face", face), fine), cloth_material("quilt back", image("quilt_back", back), fine)]
    idx, m = np.arange(h * wd).reshape(h, wd), h * wd
    rim = np.concatenate([idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]])
    nxt, quads = np.roll(rim, -1), _quads(h, wd)
    side = np.stack([rim + m, nxt + m, nxt, rim], -1)           # the bound edge's outer face closes the slab
    ob = mesh("quilt", np.concatenate([top.reshape(-1, 3), bot.reshape(-1, 3)]), np.concatenate([quads, quads[:, ::-1] + m, side]), mats,
              np.concatenate([np.zeros(len(quads), np.int32), np.ones(len(quads) , np.int32), np.zeros(len(side), np.int32)]),
              np.concatenate([uv.reshape(-1, 2), uv.reshape(-1, 2)]))
    print(f"QUILT {len(ob.data.vertices)} vertices; the phone lies at {level * 1000:.1f} mm", flush=True)
    return level


def _add(ob):
    bpy.context.scene.collection.objects.link(ob)
    OBJECTS.append(ob)
    return ob


def mesh(name, verts, faces, mats, mat_index=None, uv=None):
    """A mesh of quads from arrays, in the set's corner of the file."""
    me = bpy.data.meshes.new(name)
    faces = np.asarray(faces, np.int32)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", (np.asarray(verts, np.float32) + np.array(AT, np.float32)).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    for mm in mats:
        me.materials.append(mm)
    if uv is not None:
        me.uv_layers.new(name="UVMap").uv.foreach_set("vector", np.asarray(uv, np.float32)[faces.ravel()].ravel())
    me.update(calc_edges=True)
    if mat_index is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_index, np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    me.update()
    return _add(bpy.data.objects.new(name, me))


def sheet():
    """The bed under it: a grey-lavender sheet that has been lain on, drawn into long creases toward the quilt."""
    step = 0.004
    x, y = np.meshgrid(np.arange(-0.62, 0.70, step), np.arange(-0.50, 0.66, step))
    wx, wy = x + 0.05 * noise(x / 0.16, y / 0.16, 101), y + 0.05 * noise(x / 0.16 + 9, y / 0.16, 102)
    a, b = wx * 0.80 + wy * 0.60, -wx * 0.60 + wy * 0.80
    fold, fold2 = 1.0 - np.abs(noise(a / 0.070, b / 0.42, 103)), 1.0 - np.abs(noise(a / 0.030 + 4, b / 0.17, 104))
    fold3 = 1.0 - np.abs(noise(a / 0.017 + 0.6 * noise(x / 0.05, y / 0.05, 106), b / 0.062, 107))
    z = -0.0150 + 0.0130 * fold ** 3 + 0.0085 * fold2 ** 3 + 0.0045 * fold3 ** 4 * _s(noise(x / 0.11, y / 0.11, 108) + 0.5) + 0.007 * noise(x / 0.24, y / 0.24, 105)
    under = _s((np.minimum(x - U0, V1 - y) + 0.012) / 0.05)     # the quilt's weight lies on it
    z = z * (1 - under) + under * np.minimum(z, -0.0135) + _bed(x, y) * 0.8
    m = mt.fabric("quilt sheet", (0.072, 0.078, 0.122), rough=0.88, pitch=0.0006, sheen=0.2, bump=0.10, cvar=0.14, slub=0.2, uv=False, spec=0.15)
    mesh("quilt_sheet", np.stack([x, y, z], -1).reshape(-1, 3), _quads(*x.shape), [m])


# ---------------------------------------------------------------- the phone
def _ring(e, seg=14):
    w, l, r = PHONE["w"] + 2 * e, PHONE["l"] + 2 * e, PHONE["r"] + e
    out = []
    for cx, cy, a0 in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180), (w / 2 - r, -l / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * k / seg)), cy + r * math.sin(math.radians(a0 + 90 * k / seg))) for k in range(seg + 1)]
    return out


def _poly(name, verts, faces, m, smooth=False, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth and len(p.vertices) == 4
    if uv:
        lay = me.uv_layers.new(name="UVMap")
        for lo in me.loops:
            x, y, _ = verts[lo.vertex_index]
            lay.data[lo.index].uv = (x / uv[0] + 0.5, y / uv[1] + 0.5)
    return _add(bpy.data.objects.new(name, me))


def marks(w, l, px=0.00012, seed=5):
    """What a year of thumbs and keys leaves on a glass: grease, scratches and dust, each 0..1, rows from the foot up."""
    nx, ny = int(w / px), int(l / px)
    x = ((np.arange(nx, dtype=np.float32) + 0.5) * px - w / 2)[None, :].repeat(ny, 0)
    y = ((np.arange(ny, dtype=np.float32) + 0.5) * px - l / 2)[:, None].repeat(nx, 1)
    rng = np.random.default_rng(seed)
    grease = np.zeros((ny, nx), np.float32)
    for _ in range(15):                                         # wiped strokes of a thumb, most of them up and down its right side
        cx, cy, a = rng.normal(0.010, 0.016), rng.uniform(-0.055, 0.045), math.radians(rng.normal(72, 26))
        ln, wd, bow = rng.uniform(0.012, 0.034), rng.uniform(0.0035, 0.0065), rng.normal(0, 6)
        p, q = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        q = q + bow * p * p
        g = np.exp(-(p / ln) ** 4 - (q / wd) ** 4) * (0.55 + 0.45 * noise(q / 0.0009, p / 0.02, int(rng.integers(1000000))))
        grease = np.maximum(grease, g * rng.uniform(0.35, 0.9))
    for _ in range(9):                                          # and whole prints, their ridges just there
        cx, cy, a = rng.uniform(-0.024, 0.024), rng.uniform(-0.060, 0.060), rng.uniform(-0.6, 0.6)
        p, q = (x - cx) * math.cos(a) + (y - cy) * math.sin(a), -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        ridge = 0.5 + 0.5 * np.sin(np.hypot(p, q + 0.004) / 0.00052 + 2.5 * noise(p / 0.003, q / 0.003, int(rng.integers(1000000))))
        grease = np.maximum(grease, _s(1.6 - 1.6 * np.hypot(p / 0.0072, q / 0.0098)) * (0.30 + 0.55 * ridge) * rng.uniform(0.4, 0.9))
    grease = grease * (0.75 + 0.35 * noise(x / 0.004, y / 0.004, 7))
    lines = np.zeros_like(grease)
    for i in range(74):
        cx, cy, a, bow = rng.uniform(-w / 2, w / 2), rng.uniform(-l / 2, l / 2), rng.uniform(0, math.pi), rng.normal(0, 3)
        ln, wd = (rng.uniform(0.012, 0.030), 0.00018) if i < 10 else (rng.uniform(0.002, 0.011), 0.00009)
        p = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        q = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a) + bow * p * p
        lines = np.maximum(lines, np.exp(-(q / wd) ** 2) * _s((ln - np.abs(p)) / (0.4 * ln)) * rng.uniform(0.35, 1.0))
    dust = np.minimum(1.0, blur((rng.random((ny, nx)) > 0.99965).astype(np.float32), 1) * 9.0) * (0.4 + 0.6 * np.clip(noise(x / 0.02, y / 0.02, 8) + 0.5, 0, 1))
    return np.stack([grease, lines, dust], -1).astype(np.float32)


def glass(w, l):
    """The dark display: black glass that mirrors softly where it is clean, and hazes where it was touched."""
    m, nt, b = mt._new("quilt phone glass")
    f = mt._math
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image, t.extension = image("quilt_marks", marks(w, l)), "EXTEND"
    nt.links.new(mt._uv(nt), t.inputs["Vector"])
    gr, sc, du = mt._xyz(nt, t.outputs["Color"])
    b.inputs["Specular IOR Level"].default_value = 0.62
    nt.links.new(f(nt, "ADD", 0.050, f(nt, "ADD", f(nt, "MULTIPLY", gr, 0.30), f(nt, "MULTIPLY", sc, 0.35))), b.inputs["Roughness"])
    veil = f(nt, "ADD", f(nt, "MULTIPLY", gr, 0.016), f(nt, "ADD", f(nt, "MULTIPLY", sc, 0.045), f(nt, "MULTIPLY", du, 0.22)))
    nt.links.new(mt._mix(nt, veil, (0.0035, 0.0045, 0.0085), (0.80, 0.82, 0.90)), b.inputs["Base Color"])
    return m


def rubber():
    """The coral case, a year old: dull where it is held, rubbed pale along its lip and at the corners, dark in the groove."""
    m, nt, b = mt._new("quilt phone case")
    f, P = mt._math, PHONE
    o = mt._obj(nt)
    x, y, z = mt._xyz(nt, o)
    corner = mt._maprange(nt, f(nt, "ADD", f(nt, "MULTIPLY", f(nt, "ABSOLUTE", x), 1.9), f(nt, "ABSOLUTE", y)), 0.104, 0.146, 0.0, 1.0)
    big, small = mt._noise(nt, o, 85.0, 4.0, 0.62), mt._noise(nt, o, 520.0, 3.0, 0.6)
    lip = mt._maprange(nt, z, P["d"] + 0.0002, P["d"] + P["lip"], 0.0, 1.0)
    rub = f(nt, "MULTIPLY", f(nt, "MULTIPLY", lip, mt._maprange(nt, big, 0.48, 0.62, 0.0, 1.0)), f(nt, "ADD", 0.35, f(nt, "MULTIPLY", corner, 0.65)))
    grime = f(nt, "MULTIPLY", mt._maprange(nt, small, 0.45, 0.70, 0.0, 0.80), mt._maprange(nt, big, 0.38, 0.58, 1.0, 0.20))
    col = mt._mix(nt, mt._maprange(nt, big, 0.30, 0.70, 0.0, 0.6), CORAL, tuple(c * 0.74 for c in CORAL))
    col = mt._mix(nt, f(nt, "MULTIPLY", grime, 0.66), col, (0.100, 0.026, 0.026))
    col = mt._mix(nt, f(nt, "MULTIPLY", rub, 0.75), col, (0.520, 0.300, 0.265))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(mt._maprange(nt, big, 0.3, 0.7, 0.38, 0.62), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    mt._bump(nt, b, small, 0.25, 0.00012)
    return m


def phone(level):
    P = PHONE
    o, u, d, lip = P["out"], P["under"], P["d"], P["lip"]
    dw, dl, gw, gl = P["w"] - 2 * P["bezel"], P["l"] - 2 * P["bezel"], P["w"] - 0.0006, P["l"] - 0.0006
    case = rubber()
    prof = [(o - 0.0016, -u), (o - 0.0006, -u + 0.0003), (o - 0.0001, -u + 0.0011), (o, d * 0.5), (o - 0.0001, d - 0.0004), (o - 0.0004, d + 0.55 * lip), (o - 0.0010, d + lip),
            (0.0002, d + lip), (-0.0004, d + 0.6 * lip), (-0.0006, d + 0.0001)]
    rings = [[(x, y, z) for x, y in _ring(e)] for e, z in prof]
    n = len(rings[0])
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    parts = [_poly("quilt_phone_case", [p for r in rings for p in r], faces + [tuple(range(n))[::-1]], case, smooth=True)]
    # one sheet of glass over display and bezel, its rim just under the case's lip; the camera's small eye at its top
    pane = _poly("quilt_phone_glass", [(x, y, d) for x, y in _ring(-0.0003)], [tuple(range(n))], glass(gw, gl), uv=(gw, gl))
    eye = [(0.0018 * math.cos(k * math.pi / 14), dl / 2 - 0.0058 + 0.0018 * math.sin(k * math.pi / 14), d + 0.00005) for k in range(28)]
    parts += [pane, _poly("quilt_phone_eye", eye, [tuple(range(28))], mt.plastic("quilt phone black", (0.006, 0.0065, 0.008), rough=0.16, spec=0.6))]
    for k, yy in enumerate((0.036, 0.020)):                     # two buttons on its left side
        a, b, c = 0.0007, 0.0055, 0.0014
        key = _poly(f"quilt_phone_key{k}", [(sx * a, sy * b, sz * c) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)],
                    [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], case)
        bv = key.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.0006, 3
        key.location = (-P["w"] / 2 - o, yy, d * 0.52)
        parts.append(key)
    # the display's rectangle, for the edit (never rendered)
    plate = _poly("quilt_screen_phone", [(-dw / 2, -dl / 2, 0), (dw / 2, -dl / 2, 0), (dw / 2, dl / 2, 0), (-dw / 2, dl / 2, 0)], [(0, 1, 2, 3)], case)
    plate.location, plate.hide_render = (0, 0, d + 0.0001), True
    h = _add(bpy.data.objects.new("quilt_phone", None))
    for ob in (*parts, plate):
        ob.parent = h
    h.rotation_euler = (math.radians(TILT[0]), math.radians(TILT[1]), math.radians(TURN))
    h.location = AT + Vector((0.0, 0.0, level + u - 0.0005))
    bpy.context.view_layer.update()
    return pane, plate


def camera(at):
    """basement_room's phone camera, seen from the bed's foot: the display's centre at IN_FRAME."""
    back = Vector((0.0, -math.cos(ELEV), math.sin(ELEV)))
    f = -back
    up = (Vector((0, 0, 1)) - f.z * f).normalized()
    a = math.atan((IN_FRAME[1] - 0.5) * 20.25 / 50.0)
    loc = at + back * DIST
    return loc, loc + (f * math.cos(a) + up * math.sin(a)) * DIST


# ---------------------------------------------------------------- the light
def _reflection():
    """What the dark glass mirrors, as seen on it (0..1 across, 0..1 up): the mouth of the desk lamp's shade, large and soft, in its
    upper left with the lit wall round it, and the last blue of the window low on the right."""
    nx, ny = 128, 256
    x, y = np.meshgrid((np.arange(nx) + 0.5) / nx, (np.arange(ny) + 0.5) / ny)
    a = math.radians(-24)
    p, q = (x - 0.33) * math.cos(a) + (y - 0.735) * 2.0 * math.sin(a), -(x - 0.33) * math.sin(a) + (y - 0.735) * 2.0 * math.cos(a)
    r = np.hypot(p / 0.27, q / 0.40)
    lamp = _s((1.08 - r) / 0.34) * (0.55 + 0.55 * np.exp(-(r / 0.55) ** 2)) + 0.130 * np.exp(-np.hypot((x - 0.30) / 0.60, (y - 0.80) * 2.0 / 0.95) ** 2)
    pane = _s((x - 0.50 + 0.10 * (y - 0.2)) / 0.10) * _s((0.96 - x) / 0.10) * _s((y - 0.05) / 0.05) * _s((0.36 - y) / 0.05)
    bar = 1.0 - 0.8 * np.exp(-((y - 0.205) / 0.012) ** 2)
    return lamp.astype(np.float32), (0.25 * pane * bar + 0.05).astype(np.float32)


def _card(name, picture, pane, at, cam, size, far):
    """A picture that only the phone's glass sees: a card square to the mirrored line of sight, its middle over the display's."""
    turn = pane.matrix_world.to_3x3()
    n, along = (turn @ Vector((0, 0, 1))).normalized(), (turn @ Vector((0, 1, 0))).normalized()
    look = (at - cam).normalized()
    m = (look - 2 * look.dot(n) * n).normalized()
    up = (along - along.dot(m) * m).normalized()
    side = turn @ Vector((1, 0, 0))
    side = (side - side.dot(m) * m - side.dot(up) * up).normalized()
    k = (DIST + far) / DIST * 1.02
    w, h, c = size[0] * k, size[1] * abs(along.dot(up)) * k, at + m * far
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(c + side * sx * w / 2 + up * sy * h / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    for lo, q in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[lo.index].uv = q
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    t, e = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission")
    t.image, t.extension = image(name, picture), "EXTEND"
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    clear, both = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeAddShader")       # one card is seen through the other
    nt.links.new(e.outputs[0], both.inputs[0])
    nt.links.new(clear.outputs[0], both.inputs[1])
    nt.links.new(both.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    me.materials.append(mat)
    ob = _add(bpy.data.objects.new(name, me))
    ob.visible_camera = ob.visible_diffuse = ob.visible_shadow = ob.visible_transmission = False
    rc = bpy.data.collections.get("quilt_glass") or bpy.data.collections.new("quilt_glass")
    if pane.name not in rc.objects:
        rc.objects.link(pane)
    ob.light_linking.receiver_collection = rc
    return ob


def _light(name, kind, loc, aim, energy, **kw):
    li = bpy.data.lights.new(name, kind)
    li.energy, li.color = energy, (1.0, 1.0, 1.0)
    for k, v in kw.items():
        setattr(li, k, v)
    ob = _add(bpy.data.objects.new(name, li))
    ob.location = AT + Vector(loc)
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_glossy = False
    LIGHTS[name] = ob
    return ob


def pool(layers, centre=(0.37, 0.47), reach=0.315, floor=0.15):
    """The lamp's light as its shade lets it out: a pool round the phone, the rest of the bed left to the dark (applied to the layer,
    so it costs no render)."""
    h, w, _ = layers["q_lamp"].shape
    x, y = np.meshgrid((np.arange(w) + 0.5) / w - centre[0], ((np.arange(h) + 0.5) / h - centre[1]) * h / w)
    m = floor + (1.0 - floor) * np.exp(-(np.hypot(x * 0.92, y * 1.12) / reach) ** 2.6)
    return {**layers, "q_lamp": layers["q_lamp"] * m[..., None].astype(np.float32)}


def build():
    """Everything this camera sees. Returns (the camera's optics, light layer -> its lights and emitters)."""
    OBJECTS.clear()
    LIGHTS.clear()
    level = quilt()
    sheet()
    pane, plate = phone(level)
    at = plate.matrix_world.translation.copy()
    loc, aim = camera(at)
    lamp, window = _reflection()
    size = (PHONE["w"], PHONE["l"])
    # the desk lamp: a small mouth low at the left, so every fold and stitch throws its own shadow; its cone ends before the right side
    _light("quilt_lamp", "SPOT", (-0.68, 0.25, 0.44), (-0.12, -0.01, 0.0), 24.0, spot_size=math.radians(74), spot_blend=0.85, shadow_soft_size=0.045)
    _light("quilt_window", "AREA", (0.72, 0.70, 0.85), (0.10, 0.0, 0.0), 8.0, shape="RECTANGLE", size=0.7, size_y=0.9)
    _light("quilt_room", "AREA", (0.1, -0.2, 1.7), (0.0, 0.0, 0.0), 8.0, shape="RECTANGLE", size=2.2, size_y=2.2)
    layers = dict(q_lamp=[LIGHTS["quilt_lamp"]], q_window=[LIGHTS["quilt_window"]], q_room=[LIGHTS["quilt_room"]],
                  q_mouth=[_card("quilt_mirror_lamp", lamp, pane, at, loc, size, 0.55)], q_pane=[_card("quilt_mirror_window", window, pane, at, loc, size, 0.60)])
    return dict(loc=tuple(loc), aim=tuple(aim), lens=50, focus="quilt_screen_phone", fstop=5.6), layers
