"""romania_table's painter: every cloth, glaze and crumb picture of the three home places, worked out in code (nothing downloaded).

    <graphics python> -I scenes/stages/romania_table_tex.py <folder> [name ...]

Colours are written as sRGB PNG from linear pigments, heights and masks as plain data. The patterns are this film's own: the
woven band is built on a stitch grid from stepped lozenges, teeth and bars, the wall rug from a tree with two birds and carnations,
the pottery from dragged rings and dots, in the manner of southern Romania but copied from no piece.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import skia  # noqa: E402

import romania_table_shape as sh  # noqa: E402
from romania_table_shape import fractal, noise, smooth  # noqa: E402

OUT = None


def srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * np.power(np.maximum(c, 1e-8), 1 / 2.4) - 0.055)


def save_colour(name, c, alpha=None):
    """Linear (h, w, 3), row 0 at the BOTTOM of the picture, to an sRGB PNG."""
    rng = np.random.default_rng(3)
    p = srgb(c) * 255 + rng.random(c.shape[:2] + (1,)) - 0.5
    p = np.clip(np.round(p), 0, 255).astype(np.uint8)[::-1, :, ::-1]
    if alpha is not None:
        p = np.dstack([p, np.clip(alpha[::-1] * 255, 0, 255).astype(np.uint8)])
    cv2.imwrite(os.path.join(OUT, name + ".png"), p, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    print("TEX", name, p.shape, flush=True)


def save_data(name, *ch, bits=8):
    """One or three channels 0..1 (R, G, B), row 0 at the bottom, as plain data."""
    top = 65535 if bits == 16 else 255
    a = [np.clip(c[::-1] * top, 0, top).astype(np.uint16 if bits == 16 else np.uint8) for c in ch]
    a = a[0] if len(a) == 1 else np.dstack(a[::-1])
    cv2.imwrite(os.path.join(OUT, name + ".png"), a, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    print("TEX", name, a.shape, flush=True)


def plane(w, h, px):
    """x, y (metres) of a picture's pixels, row 0 at the bottom."""
    nx, ny = int(round(w / px)), int(round(h / px))
    x = ((np.arange(nx, dtype=np.float32) + 0.5) * px)[None, :].repeat(ny, 0)
    y = ((np.arange(ny, dtype=np.float32) + 0.5) * px)[:, None].repeat(nx, 1)
    return x, y


def tint(*stops):
    """Colour stops (t, (r, g, b)) as a function of an array."""
    ts = [s[0] for s in stops]
    return lambda t: np.stack([np.interp(t, ts, [s[1][i] for s in stops]) for i in range(3)], -1).astype(np.float32)


def draw(w, h, fn, bg=0):
    """A one-channel skia drawing (0..1), y up, in the caller's own units through fn(canvas, paint)."""
    s = skia.Surface(w, h)
    c = s.getCanvas()
    c.clear(skia.ColorSetARGB(255, bg, bg, bg))
    c.translate(0, h)
    c.scale(1, -1)
    fn(c)
    return s.toarray()[::-1, :, 0].astype(np.float32) / 255.0


def paint(v=255, stroke=None, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(255, v, v, v))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


# ---------------------------------------------------------------- the woven band
def band_grid():
    """One repeat of the band on its stitch grid: 45 rows, 44 columns; 0 cloth, 1 red, 2 black."""
    rows, per = 45, 44
    g = np.zeros((rows, per), np.uint8)
    for j in range(rows):
        for i in range(per):
            R, C = abs(j - 22), abs(i - 22)
            d, e = C + R, (22 - C) + R
            v = 0
            if R <= 14:
                if d <= 14:                                        # the big lozenge
                    v = 2 if d >= 13 else 0
                    if 3 < d <= 11:
                        v = 1
                    if d in (7,) and C > 0 and R > 0:
                        v = 0
                    if d <= 3:
                        v = 2 if (C == 0 or R == 0) and d <= 2 else 0
                elif e <= 6:                                       # the small one between
                    v = 2 if e in (5, 6) else (1 if e <= 3 else 0)
                else:                                              # a stepped gable over the small one, with a comb of three
                    a, b = 22 - C, R
                    if b - a in (8, 9) and b <= 14:
                        v = 1
                    if b in (13, 14) and a <= 1:
                        v = 2
                    if b == 14 and a <= 6:
                        v = 1 if a > 1 else 2
            if R == 16:
                v = 1
            if R in (18, 19):
                v = 2 if (i // 2 + (R - 18)) % 2 == 0 else 1
            if R == 21:
                v = 1
            if R == 22:
                v = 2 if i % 4 == 0 else 0
            g[j, i] = v
    return g


def line_grid():
    """The narrow band: 11 rows, 22 columns (two to a repeat)."""
    g = np.zeros((11, 44), np.uint8)
    for j in range(11):
        for i in range(44):
            R, C = abs(j - 5), abs(i % 11 - 5)
            if R == 5:
                g[j, i] = 1
            elif R <= 3 and C + R <= 3:
                g[j, i] = 2 if C + R >= 3 else 1
            elif R == 0 and C == 5:
                g[j, i] = 2
    return g


def border_grid():
    """The narrow border of her cushion: 15 rows, 16 columns. Hollow stepped lozenges with a black heart, small black crosses between them, a
    black line on either side."""
    g = np.zeros((15, 16), np.uint8)
    for j in range(15):
        for i in range(16):
            R, C = abs(j - 7), abs(i - 8)
            D = 8 - C
            if R == 7:
                g[j, i] = 2
            elif C + R in (4, 5):
                g[j, i] = 1
            elif C + R <= 2:
                g[j, i] = 2 if C + R <= 1 else 1
            elif D + R <= 1:
                g[j, i] = 2
            elif R == 5 and D == 0:
                g[j, i] = 1
    return g


RED, BLACK = np.array((0.400, 0.0140, 0.0160), np.float32), np.array((0.0115, 0.0095, 0.0115), np.float32)


def weave_grid(name, g, cell=(16, 14), repeats=6, seed=1, red=None):
    """The grid in yarn: every stitch two soft threads lying over the cloth, the dye uneven from skein to skein."""
    rng = np.random.default_rng(seed)
    g = np.tile(g, (1, repeats))
    rows, cols = g.shape
    cw, ch = cell
    H, W = rows * ch, cols * cw
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    # the hand's unevenness: rows wander a little, stitches are not all one length
    xx = x + 1.5 * noise(y / 33.0, x / 410.0, 5) + 0.8 * noise(x / 21.0, y / 15.0, 6)
    yy = y + 1.7 * noise(x / 95.0, y / 60.0, 7)
    i, j = np.clip((xx // cw).astype(int), 0, cols - 1), np.clip((yy // ch).astype(int), 0, rows - 1)
    fx, fy = xx / cw - np.floor(xx / cw), yy / ch - np.floor(yy / ch)
    v = g[j, i]
    two = fy * 2 - np.floor(fy * 2)                                # two threads to a stitch
    top = np.sqrt(np.clip(1 - (2 * two - 1) ** 2, 0, 1))
    along = np.sqrt(np.clip(1 - (2 * fx - 1) ** 4, 0, 1))
    hgt = top * (0.45 + 0.55 * along)
    fibre = noise(xx / 2.1 + yy * 0.55, yy / 1.5, 11) * 0.5 + noise(xx / 5.0 + yy * 1.1, yy / 2.4, 12) * 0.5
    dye = rng.normal(0, 1, (rows * 2, 1)).repeat(cols, 1) * 0.09 + rng.normal(0, 1, (rows * 2, cols)) * 0.06
    dd = dye[np.clip((yy / ch * 2).astype(int), 0, rows * 2 - 1), i]
    col = np.where((v == 1)[..., None], RED if red is None else np.array(red, np.float32), BLACK)
    fade = 0.5 + 0.5 * fractal(x / 380.0, y / 190.0, 15, 3)
    k = np.clip(0.52 + 0.46 * hgt + 0.22 * fibre + dd, 0.16, 1.35)
    col = col * k[..., None]
    col = col + (np.array((0.52, 0.13, 0.12), np.float32) - col) * ((v == 1) * 0.16 * fade * hgt)[..., None]      # washed
    col = col + (np.array((0.075, 0.060, 0.062), np.float32) - col) * ((v == 2) * 0.35 * fade * hgt)[..., None]
    # the cloth shows only at a pattern's own edge, and through a few thin places
    a = cv2.GaussianBlur((v > 0).astype(np.float32), (0, 0), 0.9)
    a = a * (1 - 0.30 * (hgt < 0.22) * smooth((noise(x / 9.0, y / 7.0, 13) - 0.1) / 0.5))
    save_colour(name, col, np.clip(a, 0, 1))
    save_data(name + "_h", np.where(v > 0, 0.25 + 0.75 * hgt + 0.07 * fibre, 0.0))


def band():
    weave_grid("band", band_grid(), seed=1)


def line():
    weave_grid("line", line_grid(), seed=2)


def border():
    weave_grid("border", border_grid(), seed=3, red=(0.235, 0.0100, 0.0125))


def linen():
    """Homespun cotton and flax, plain weave, the threads uneven: R the tone, G the height, B the slubs."""
    n, size = 2048, sh.LINEN_TILE
    k = 320                                                       # threads across the picture: 0.8 mm
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    rng = np.random.default_rng(4)

    def wander(q, t, s):                                           # periodic wobble
        out = 0
        for m in range(1, 7):
            a, b = rng.uniform(0, 1, 2)
            out = out + np.sin(2 * np.pi * (m * t + a + 3 * np.sin(2 * np.pi * (q + b)))) / m
        return out * s
    xw, yw = x * k + wander(x, y, 0.10), y * k + wander(y, x, 0.10)
    i, j = np.floor(xw).astype(int) % k, np.floor(yw).astype(int) % k
    fx, fy = xw - np.floor(xw), yw - np.floor(yw)
    thick = rng.normal(0, 1, (2, k))
    lengthwise = [cv2.GaussianBlur(np.tile(rng.normal(0, 1, (k, 256)), (1, 3)).astype(np.float32), (0, 0), 3.0, sigmaY=0.35)[:, 256:512] for _ in range(2)]
    for q in lengthwise:
        q /= q.std()
    slub_w = lengthwise[0][j, (x * 256).astype(int) % 256]
    slub_v = lengthwise[1][i, (y * 256).astype(int) % 256]
    over = ((i + j) % 2).astype(np.float32)                        # which thread lies on top
    px = np.sqrt(np.clip(1 - (2 * fx - 1) ** 2, 0, 1))
    py = np.sqrt(np.clip(1 - (2 * fy - 1) ** 2, 0, 1))
    weft = py * (1 + 0.10 * slub_w + 0.05 * thick[0][j]) * (0.35 + 0.65 * np.where(over > 0.5, np.sin(np.pi * fx), 0.10))
    warp = px * (1 + 0.10 * slub_v + 0.05 * thick[1][i]) * (0.35 + 0.65 * np.where(over > 0.5, 0.10, np.sin(np.pi * fy)))
    h = np.maximum(weft, warp)
    tone = 0.62 + 0.30 * h + 0.045 * np.where(weft > warp, slub_w + thick[0][j], slub_v + thick[1][i])
    save_data("linen", np.clip(tone, 0, 1), np.clip(h * 0.8, 0, 1), np.clip(0.5 + 0.16 * np.where(weft > warp, slub_w, slub_v), 0, 1))


def cloth_low():
    """The whole tablecloth at a millimetre: R how it was folded in the cupboard and has lain since (height), G grease and crumbs'
    shadows, B wine."""
    w, d = sh.CLOTH
    x, y = plane(w, d, 0.001)
    hgt = np.zeros_like(x)
    for k, (c, s) in enumerate(((w * 0.25, 1), (w * 0.5, -1), (w * 0.75, 1))):
        q = (x - c - 0.002 * noise(y / 0.12, k, 21)) / 0.0050
        hgt += s * np.exp(-q * q) * (0.65 + 0.35 * noise(y / 0.10, k, 22)) + 0.22 * s * np.exp(-((x - c) / 0.024) ** 2)
    for k, (c, s) in enumerate(((d * 0.3333, -1), (d * 0.6667, 1))):
        q = (y - c - 0.002 * noise(x / 0.12, k, 23)) / 0.0050
        hgt += s * np.exp(-q * q) * (0.60 + 0.35 * noise(x / 0.10, k, 24)) + 0.22 * s * np.exp(-((y - c) / 0.024) ** 2)
    hgt += 0.55 * fractal(x / 0.16, y / 0.13, 25, 3) + 0.22 * fractal(x / 0.045, y / 0.030, 26, 2)
    # short pressed wrinkles the iron missed: each a line of its own, sharp in its middle, gone at its ends
    rng = np.random.default_rng(28)
    wr = np.zeros(x.shape, np.float32)
    for _ in range(54):
        cx, cy = rng.uniform(0, w), rng.uniform(0, d)
        an = (0 if rng.random() < 0.6 else np.pi / 2) + rng.normal(0, 0.30)
        L, bend, top = rng.uniform(0.035, 0.150), rng.normal(0, 0.9), rng.uniform(0.25, 0.80)
        q = np.linspace(-0.5, 0.5, 28)
        px = cx + L * (q * np.cos(an) - bend * L * (q ** 2 - 0.25) * np.sin(an)) + 0.0008 * noise(q * 9, _ * 3.1, 33)
        py = cy + L * (q * np.sin(an) + bend * L * (q ** 2 - 0.25) * np.cos(an)) + 0.0008 * noise(q * 9, _ * 5.3, 34)
        one = np.zeros_like(wr)
        for i in range(27):
            cv2.line(one, (int(px[i] * 16000), int(py[i] * 16000)), (int(px[i + 1] * 16000), int(py[i + 1] * 16000)), float(top * np.sin(np.pi * (i + 0.5) / 27) ** 0.8), 2, cv2.LINE_AA, 4)
        wr = np.maximum(wr, one)
    hgt += 0.75 * cv2.GaussianBlur(wr, (0, 0), 1.5) + 0.35 * cv2.GaussianBlur(wr, (0, 0), 5.0)
    save_data("cloth_low", np.clip(0.5 + 0.16 * hgt, 0, 1), np.zeros_like(x), np.zeros_like(x))


# ---------------------------------------------------------------- pottery and porcelain
def _polar(n, size):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x + 0.5) / n * size - size / 2, (y + 0.5) / n * size - size / 2
    return x, y, np.hypot(x, y), np.arctan2(y, x)


def pottery():
    """A country bowl seen from above, 0.34 m: cream slip, a brown rim, rings dragged into feathers, green and brown dots."""
    n, size = 2048, 0.36
    x, y, r, a = _polar(n, size)
    ca, sa = np.cos(a), np.sin(a)
    r = r + 0.0016 * fractal(ca * 1.3 + 9, sa * 1.3 + r * 9, 31, 2) + 0.0005 * noise(ca * 6.0 + 9, sa * 6.0 + r * 40, 32)
    cream, brown = np.array((0.520, 0.405, 0.235), np.float32), np.array((0.098, 0.030, 0.0125), np.float32)
    green, rust = np.array((0.055, 0.125, 0.048), np.float32), np.array((0.300, 0.075, 0.022), np.float32)
    c = np.empty((n, n, 3), np.float32)
    c[:] = cream
    c *= (1.0 + 0.10 * fractal(x / 0.03, y / 0.03, 33, 3))[..., None]

    def lay(col, k):
        nonlocal c
        c = c + (col - c) * np.clip(k, 0, 1)[..., None]
    lay(brown, smooth((r - 0.1600) / 0.0016))                                         # the rim
    lay(rust, smooth((0.0016 - np.abs(r - 0.1525)) / 0.0008))
    # feathered rings: dragged in and out in turn with a fine point
    m = 26
    drag = 0.0062 * np.abs(((a / (2 * np.pi) * m) % 1) * 2 - 1) ** 2.2
    for k, (rr, col) in enumerate(((0.140, brown), (0.1325, green), (0.125, brown), (0.1175, rust), (0.110, brown))):
        lay(col, 0.94 * smooth((0.0015 - np.abs(r + drag - rr - 0.003)) / 0.0007))
    for k in range(30):                                                               # dots with a lighter heart
        t = 2 * np.pi * (k + 0.5) / 30
        q = np.hypot(x - 0.0935 * np.cos(t), y - 0.0935 * np.sin(t))
        lay(green if k % 2 else brown, smooth((0.0044 - q) / 0.0008))
        lay(cream, 0.8 * smooth((0.0016 - q) / 0.0007))
    lay(brown, smooth((0.0013 - np.abs(r - 0.0825)) / 0.0006))
    lay(brown, smooth((0.0009 - np.abs(r - 0.0785)) / 0.0006))
    sp = (r / 0.0125 - a / (2 * np.pi)) % 1                                           # a slow spiral in the middle
    lay(rust, 0.92 * (r < 0.070) * smooth((0.11 - np.abs(sp - 0.5)) / 0.05) * smooth((r - 0.006) / 0.004))
    craze = np.abs(fractal(x / 0.010, y / 0.010, 36, 2))
    lay(brown, 0.16 * np.maximum(1 - craze * 26, 0))
    save_colour("pottery", c)


def plate():
    """The good plates, 0.25 m: an off-white glaze, a worn gold line on the edge, a thin blue one, four small sprays on the rim."""
    n, size = 2048, 0.26
    x, y, r, a = _polar(n, size)
    k = n / size

    def sprays(c):
        for s in range(4):
            c.save()
            c.translate(n / 2, n / 2)
            c.rotate(90 * s + 14)
            c.translate(0.1035 * k, 0)
            c.rotate(90)
            stem = skia.Path()
            stem.moveTo(-0.019 * k, -0.002 * k)
            stem.cubicTo(-0.008 * k, 0.004 * k, 0.006 * k, -0.005 * k, 0.019 * k, 0.002 * k)
            c.drawPath(stem, paint(120, 0.0006 * k))
            for t, side in ((-0.014, 1), (-0.009, -1), (-0.004, 1), (0.007, -1), (0.012, 1), (0.016, -1)):
                c.save()
                c.translate(t * k, 0.0008 * side * k)
                c.rotate(38 * side)
                c.drawOval(skia.Rect.MakeXYWH(0, -0.0011 * k, 0.0052 * k, 0.0022 * k), paint(110))
                c.restore()
            for t, q, s2 in ((0.0015, 0.0, 1.0), (-0.0175, -0.0025, 0.6), (0.0185, 0.0028, 0.6)):
                for p in range(5):
                    an = 2 * math.pi * p / 5 + s
                    c.drawCircle((t + 0.0021 * s2 * math.cos(an)) * k, (q + 0.0021 * s2 * math.sin(an)) * k, 0.0015 * s2 * k, paint(255))
                c.drawCircle(t * k, q * k, 0.0009 * s2 * k, paint(60))
            c.restore()
    d = draw(n, n, sprays)
    glaze = np.array((0.700, 0.675, 0.610), np.float32)
    c = np.empty((n, n, 3), np.float32)
    c[:] = glaze
    c *= (1 + 0.020 * fractal(x / 0.05, y / 0.05, 41, 3))[..., None]
    blue, rose, leaf, gold = (np.array(q, np.float32) for q in ((0.050, 0.090, 0.240), (0.430, 0.100, 0.110), (0.130, 0.190, 0.095), (0.430, 0.265, 0.070)))
    worn = np.clip(0.80 + 0.35 * fractal(x / 0.012, y / 0.012, 42, 3), 0, 1)
    fl = smooth((d - 0.72) / 0.2)
    lf = smooth((d - 0.25) / 0.15) * (1 - fl)
    c = c + (leaf - c) * (0.80 * lf * worn)[..., None]
    c = c + (rose - c) * (0.82 * fl * worn)[..., None]
    c = c + (blue - c) * (0.80 * worn * smooth((0.00055 - np.abs(r - 0.1165)) / 0.0003))[..., None]
    au = smooth((r - 0.1232) / 0.0004) * np.clip(0.55 + 1.1 * fractal(a * 6, r * 30, 43, 3), 0, 1)
    c = c + (gold - c) * au[..., None]
    save_colour("plate", c)
    save_data("plate_m", au, np.clip(0.5 + 0.5 * fractal(x / 0.004, y / 0.004, 44, 3), 0, 1), np.zeros_like(au))


# ---------------------------------------------------------------- what is cut
def foam(X, Y, seed, size, spread=0.45, stretch=1.3, turn=None):
    """A risen crumb as real foam: cells of uneven size with thin walls between them. 0 on a wall .. 1 deep in a hole. `turn` bends the
    cells' long side (radians, an array)."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    w, h = float(X.max() - X.min()), float(Y.max() - Y.min())
    n = int(w * h / (size * size))
    P = np.stack([rng.uniform(X.min(), X.max(), n * 3), rng.uniform(Y.min(), Y.max(), n * 3)], 1)
    keep = rng.random(len(P)) < 0.33 * (1 + 0.9 * noise(P[:, 0] / (size * 9), P[:, 1] / (size * 7), seed + 3))      # denser here, more open there
    P = P[keep]
    big = np.exp(rng.normal(0, spread, len(P))) * size * 0.55                                                  # each cell's own reach
    xx, yy = X + size * 0.45 * noise(X / (size * 1.3), Y / (size * 1.3), seed + 1), Y + size * 0.45 * noise(X / (size * 1.3), Y / (size * 1.3), seed + 2)
    t = cKDTree(P * np.array((1 / stretch, 1.0)))
    d, i = t.query(np.stack([xx.ravel() / stretch, yy.ravel()], 1), k=5, workers=2)
    e = np.sort(d - big[i] * 0.75, axis=1)
    gap = (e[:, 1] - e[:, 0]).reshape(X.shape)
    return smooth(gap / (size * 0.62)).astype(np.float32)


def sweet_cut():
    """The sweet loaf's cut face: two strands, each a rolled sheet of yellow dough and a dark walnut and cocoa filling; the seam
    where they grew together; a thin brown crust. 0.15 m wide, 0.14 high."""
    px = 0.00010
    w, h = 0.150, 0.140
    x, y = plane(w, h, px)
    x = x - w / 2
    y = y - 0.010
    P = sh.loaf_outline()
    d = sh.outline_distance(P, x, y)
    wx, wy = x + 0.0046 * fractal(x / 0.019, y / 0.019, 51, 3), y + 0.0046 * fractal(x / 0.019, y / 0.019, 52, 3)
    lean = 0.0065 * np.sin(wy / 0.018 + 0.7)
    left = wx < lean
    fill = np.zeros_like(x)
    for side, (cx, cz, turn, tw, sq) in ((True, (-0.0265, 0.054, 0.3, 1, 1.50)), (False, (0.0275, 0.050, 2.1, -1, 1.42))):
        rx, rz = wx - cx, (wy - cz) / sq
        r, a = np.hypot(rx, rz), np.arctan2(rz, rx) * tw + turn
        u, v = np.cos(a), np.sin(a)
        pitch = 0.0150 + 0.0031 * np.sin(a * 1.0 + 1.3 * tw)         # two thick turns to each strand, as an unhurried hand rolls them
        q = r / pitch - a / (2 * np.pi) + 0.24 * noise(u * 1.5 + 7, v * 1.5 + r / 0.020, 53 + tw)
        f = q - np.floor(q)
        thick = 0.118 + 0.105 * noise(u * 2.3 + 5, v * 2.3 + r / 0.012, 55 + tw)
        k = smooth((thick - np.abs(f - 0.5)) / 0.07)
        k = k * smooth((r - 0.0012) / 0.0012)
        fill = np.where(left == side, k, fill)
    seam = np.abs(wx - lean)
    fill = fill * smooth((d - 0.0042) / 0.0016) * smooth((seam - 0.0016) / 0.0014)
    cell = np.maximum(0.85 * foam(x, y, 5, 0.00062, 0.55, 1.5), foam(x, y, 9, 0.00185, 0.7, 1.7) * smooth((noise(x / 0.008, y / 0.006, 50) - 0.1) / 0.3))
    grit = fractal(x / 0.0010, y / 0.0010, 57, 3)
    gaps = smooth((noise(x / 0.0052, y / 0.0034, 64) - 0.42) / 0.12) * smooth((fill - 0.2) / 0.3)                 # the filling shrinks from the dough
    dough = tint((0, (0.700, 0.450, 0.145)), (0.5, (0.850, 0.620, 0.260)), (1, (0.900, 0.730, 0.390)))(np.clip(0.52 + 0.28 * fractal(x / 0.006, y / 0.004, 56, 3) + 0.20 * smooth(d / 0.018), 0, 1))
    nut = smooth((noise(x / 0.0023, y / 0.0020, 58) + 0.35 * grit - 0.34) / 0.14) * 0.85
    filling = tint((0, (0.095, 0.0370, 0.0140)), (0.6, (0.175, 0.0730, 0.0280)), (1, (0.250, 0.115, 0.0460)))(np.clip(0.5 + 0.7 * grit, 0, 1))
    filling = filling + (np.array((0.470, 0.270, 0.115), np.float32) * (0.9 + 0.3 * grit[..., None]) - filling) * nut[..., None]
    hole = np.maximum(cell * (1 - 0.75 * fill), gaps)
    dough = dough * (1.04 - np.array((0.20, 0.27, 0.36), np.float32) * cell[..., None])                          # a pore is a warm shade, not a black hole
    c = dough + (filling * (1 - 0.6 * gaps)[..., None] - dough) * np.clip(fill, 0, 1)[..., None]
    stain = smooth((cv2.GaussianBlur(fill, (0, 0), 0.0008 / px) - 0.04) / 0.5) * (1 - fill)
    c = c * (1 - 0.30 * stain)[..., None]
    crust = smooth((0.0024 + 0.0008 * noise(x / 0.006, y / 0.006, 59) - d) / 0.0012)
    gold = smooth((0.0075 - d) / 0.0055)[..., None]                                                             # it browned from the outside in
    c = c * (1 - gold * np.array((0.16, 0.34, 0.58), np.float32))
    c = c + (np.array((0.165, 0.058, 0.0165), np.float32) * (0.9 + 0.3 * grit[..., None]) - c) * (0.94 * crust)[..., None]
    save_colour("sweet_cut", c)
    save_data("sweet_cut_h", np.clip(cv2.GaussianBlur((0.80 - 0.46 * hole + 0.10 * grit * fill).astype(np.float32), (0, 0), 1.6), 0, 1))


def bread_cut():
    """The house loaf's cut face: an open grey-cream crumb, tighter at the foot, a thick crust. 0.26 m wide, 0.13 high."""
    px = 0.00013
    w, h = 0.260, 0.130
    x, y = plane(w, h, px)
    x = x - w / 2
    y = y - 0.010
    P = sh.bread_outline()
    d = sh.outline_distance(P, x, y)
    small, mid, big = foam(x, y, 7, 0.00085, 0.5, 1.4), foam(x, y, 8, 0.0024, 0.6, 1.5), foam(x, y, 10, 0.0060, 0.7, 1.6)
    open_ = noise(x / 0.014, y / 0.010, 65)
    hole = np.maximum(0.62 * small, 0.85 * mid * smooth((open_ + 0.25) / 0.5))
    hole = np.maximum(hole, big * smooth((noise(x / 0.011, y / 0.009, 66) - 0.25) / 0.2)) * smooth((d - 0.0030) / 0.002)
    c = tint((0, (0.640, 0.490, 0.290)), (0.5, (0.770, 0.645, 0.445)), (1, (0.830, 0.735, 0.555)))(np.clip(0.58 + 0.30 * fractal(x / 0.012, y / 0.010, 61, 4) - 0.25 * smooth((0.012 - y) / 0.012), 0, 1))
    hole = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.9)                                                  # torn by the knife, soft at their rims
    c = c * (1.03 - np.array((0.21, 0.28, 0.37), np.float32) * hole[..., None])
    gold = smooth((0.0120 + 0.003 * noise(x / 0.012, y / 0.012, 63) - d) / 0.0085)[..., None]
    c = c * (1 - gold * np.array((0.15, 0.33, 0.56), np.float32))
    fine = fractal(x / 0.0009, y / 0.0009, 67, 2)
    crust = smooth((0.0042 + 0.0012 * noise(x / 0.010, y / 0.010, 62) + 0.0016 * (y < 0.01) - d) / 0.0024)
    c = c + (np.array((0.190, 0.078, 0.0240), np.float32) * (0.9 + 0.35 * fine[..., None]) - c) * (0.95 * crust)[..., None]
    save_colour("bread_cut", c)
    save_data("bread_cut_h", np.clip(0.82 - 0.55 * hole + 0.03 * fine, 0, 1))


# ---------------------------------------------------------------- the lace curtain
def lace():
    """One half of a machine lace curtain: a net, roses and leaves on a climbing stem, a scalloped foot with eyelets. Alpha."""
    px = 0.0005
    w, h = sh.LACE
    W, H = int(round(w / px)), int(round(h / px))
    k = 1 / px
    rx, ry = w / 3, 0.47

    def leaf(c, x, y, a, s, p, vein=None):
        c.save()
        c.translate(x * k, y * k)
        c.rotate(a)
        q = skia.Path()
        q.moveTo(0, 0)
        q.cubicTo(0.012 * s * k, 0.017 * s * k, 0.036 * s * k, 0.016 * s * k, 0.056 * s * k, 0)
        q.cubicTo(0.036 * s * k, -0.016 * s * k, 0.012 * s * k, -0.017 * s * k, 0, 0)
        c.drawPath(q, p)
        if vein:
            c.drawLine(0.004 * s * k, 0, 0.050 * s * k, 0, vein)
            for t in (0.014, 0.024, 0.034):
                for sg in (1, -1):
                    c.drawLine(t * s * k, 0, (t + 0.009) * s * k, sg * 0.0085 * s * k, vein)
        c.restore()

    def rose(c, x, y, s, p, kind):
        for ring, (n, r, q) in enumerate(((7, 0.0285, 0.0135), (5, 0.0150, 0.0100))):
            for i in range(n):
                a = 2 * math.pi * (i + 0.35 * ring) / n
                cx, cy = (x + r * s * math.cos(a)) * k, (y + r * s * math.sin(a)) * k
                if kind == "fill":
                    c.drawCircle(cx, cy, q * s * k, p)
                elif kind == "line":
                    c.drawCircle(cx, cy, q * s * k, p)
        if kind == "hole":
            for i in range(6):
                a = 2 * math.pi * i / 6
                c.drawCircle((x + 0.0052 * s * math.cos(a)) * k, (y + 0.0052 * s * math.sin(a)) * k, 0.0016 * s * k, p)

    def each(c, fn):
        for i in range(-1, 4):
            for j in range(-1, 5):
                c.save()
                c.translate((i + 0.5) * rx * k, (j * ry + (0.5 * ry if i % 2 else 0) + 0.16) * k)
                fn(c)
                c.restore()

    def stem(c, p):
        q = skia.Path()
        q.moveTo(0, -0.235 * k)
        q.cubicTo(0.075 * k, -0.15 * k, -0.085 * k, -0.06 * k, 0.0, 0.03 * k)
        q.cubicTo(0.070 * k, 0.10 * k, -0.020 * k, 0.17 * k, 0.0, 0.235 * k)
        c.drawPath(q, p)
    leaves = ((0.028, -0.185, 20, 1.0), (-0.004, -0.150, 160, 0.9), (-0.030, -0.085, 200, 1.0), (-0.020, -0.030, 60, 0.8), (0.030, 0.075, -10, 1.0), (0.024, 0.120, 150, 0.9), (0.006, 0.185, 20, 0.8), (0.000, 0.215, 170, 0.8))

    def fills(c):
        def one(c):
            for x, y, a, s in leaves:
                leaf(c, x, y, a, s, paint(255))
            rose(c, 0.004, 0.022, 1.25, paint(255), "fill")
            rose(c, -0.062, 0.145, 0.72, paint(255), "fill")
            rose(c, 0.070, -0.110, 0.66, paint(255), "fill")
        each(c, one)
        c.drawRect(skia.Rect.MakeLTRB(0, 0.050 * k, W, 0.062 * k), paint(255))

    def lines(c):
        def one(c):
            stem(c, paint(255, 0.0024 * k))
            for x, y, a, s in leaves:
                leaf(c, x, y, a, s, paint(255, 0.0015 * k), paint(255, 0.0010 * k))
            rose(c, 0.004, 0.022, 1.25, paint(255, 0.0016 * k), "line")
            rose(c, -0.062, 0.145, 0.72, paint(255, 0.0013 * k), "line")
            rose(c, 0.070, -0.110, 0.66, paint(255, 0.0013 * k), "line")
        each(c, one)
        for i in range(int(w / 0.0725) + 1):                       # the scallops at its foot
            c.drawCircle((i + 0.5) * 0.0725 * k, 0.050 * k, 0.034 * k, paint(255, 0.0026 * k))
            c.drawCircle((i + 0.5) * 0.0725 * k, 0.050 * k, 0.026 * k, paint(255, 0.0011 * k))
            for q in range(5):
                a = math.pi * (1.14 + 0.18 * q)
                c.drawCircle(((i + 0.5) * 0.0725 + 0.0175 * math.cos(a)) * k, (0.050 + 0.0175 * math.sin(a)) * k, 0.0034 * k, paint(255, 0.0010 * k))

    def holes(c):
        def one(c):
            for x, y, s in ((0.004, 0.022, 1.25), (-0.062, 0.145, 0.72), (0.070, -0.110, 0.66)):
                rose(c, x, y, s, paint(255), "hole")
        each(c, one)
        for i in range(int(w / 0.0145) + 1):
            c.drawCircle((i + 0.5) * 0.0145 * k, 0.056 * k, 0.0026 * k, paint(255))

    def foot(c):
        c.drawRect(skia.Rect.MakeLTRB(0, 0.050 * k, W, H), paint(255))
        for i in range(int(w / 0.0725) + 1):
            c.drawCircle((i + 0.5) * 0.0725 * k, 0.050 * k, 0.0352 * k, paint(255))
    f, ln, ho, body = (draw(W, H, q) for q in (fills, lines, holes, foot))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) * px
    p = 0.0030
    net = np.zeros_like(x)
    for an in (30, 90, 150):
        q = (x * math.cos(math.radians(an)) + y * math.sin(math.radians(an))) / p + 0.05 * noise(x / 0.02, y / 0.02, 71 + an)
        net = np.maximum(net, np.clip((0.00032 - np.abs(q - np.round(q)) * p) / px + 0.5, 0, 1))
    cloth = 0.60 + 0.22 * np.sin(2 * np.pi * x / 0.0016) * np.sin(2 * np.pi * y / 0.0016) + 0.10 * noise(x / 0.002, y / 0.002, 75)
    a = np.maximum(net * 0.90, f * cloth)
    a = np.maximum(a * (1 - ho), ln * 0.96) * body
    a = np.maximum(a, 0.98 * (np.minimum(x, w - x) < 0.004) * body)
    save_data("lace", np.clip(a, 0, 1))


# ---------------------------------------------------------------- the wall rug
BIRD = """
..........11....
.........1131...
.........11112..
.....11..111....
....1111.111....
.1..11111111....
.11.444111441...
..1144441444411.
...11144444411..
....1111111111..
......11111.....
.......2..2.....
......22.22.....
"""
CARNATION = """
......2.2......
.....11111.....
..2.1131311.2..
.11.1113111.11.
.13111111111 31.
.1111311131111.
..11111111111..
....3331333....
......333......
..44...3...44..
.4444..3..4444.
..444443444 44..
....4443444....
......434......
.......3.......
.......3.......
"""
LEAF = """
....4..
...44..
..444..
.4434..
.4344..
.344...
3......
"""


def _sprite(s):
    rows = [r.replace(" ", "") for r in s.strip("\n").split("\n")]
    w = max(len(r) for r in rows)
    return np.array([[0 if c == "." else int(c) for c in r.ljust(w, ".")] for r in rows][::-1], np.uint8)


def rug_grid():
    """The rug on its knots, 4 x 3.2 mm: 0 ground, 1 rose, 2 ink, 3 straw, 4 green, 5 cream, 6 wine, 7 sky."""
    nx, ny = int(sh.RUG[0] / 0.004), int(sh.RUG[1] / 0.0032)
    nx, ny = nx // 2 * 2, ny // 2 * 2
    g = np.zeros((ny, nx), np.uint8)

    def put(s, cx, cy, flip=False, swap=None):
        s = s[:, ::-1] if flip else s
        h, w = s.shape
        y0, x0 = int(cy - h // 2), int(cx - w // 2)
        for j in range(h):
            for i in range(w):
                if s[j, i] and 0 <= y0 + j < ny and 0 <= x0 + i < nx:
                    g[y0 + j, x0 + i] = (swap or {}).get(int(s[j, i]), s[j, i])
    yy, xx = np.mgrid[0:ny, 0:nx]
    e = np.minimum(np.minimum(xx, nx - 1 - xx), np.minimum(yy, ny - 1 - yy))
    along = np.where(np.minimum(yy, ny - 1 - yy) <= np.minimum(xx, nx - 1 - xx), xx - nx // 2, yy - ny // 2)
    g[:] = 6
    g[e >= 4] = 5                                                  # the cream border
    g[(e >= 4) & (e < 8) & ((np.abs(along) // 3 + e) % 2 == 0)] = 2
    g[(e >= 46) & (e < 50)] = 6
    g[(e >= 50) & (e < 54) & ((np.abs(along) + 2 * (e - 50)) % 8 < 4)] = 3
    g[(e >= 54)] = 2                                               # the dark field
    bird, carn, leaf = _sprite(BIRD), _sprite(CARNATION), _sprite(LEAF)
    big = carn.repeat(2, 0).repeat(2, 1)
    for s in (-1, 1):                                              # flowers round the border, turned to the middle of each side
        for i in range(-4, 5):
            x = nx // 2 + i * 41
            put(big if i % 2 == 0 else bird.repeat(2, 0).repeat(2, 1), x, 27 if s < 0 else ny - 27, flip=i > 0, swap={2: 6} if i % 2 == 0 else {1: 7, 4: 1, 3: 3, 2: 2})
        for j in range(-2, 3):
            put(big if j % 2 == 0 else leaf.repeat(4, 0).repeat(4, 1), 27 if s < 0 else nx - 27, ny // 2 + j * 46, flip=s > 0, swap={2: 6, 1: 1})
    # the field: three trees in flower with a pair of birds at each foot
    for t in (-1, 0, 1):
        cx = nx // 2 + t * 100
        y0, y1 = 62, ny - 66
        for y in range(y0, y1):
            g[y, cx - 1:cx + 2] = 3
        for n, y in enumerate(range(y0 + 46, y1 - 8, 34)):
            L = 30 - 3 * n
            for q in range(L):
                for s in (-1, 1):
                    yy0 = y + q // 2
                    g[yy0:yy0 + 2, cx + s * q] = 3
                    if q % 9 == 6:
                        put(leaf, cx + s * (q + 1), yy0 + 6, flip=s < 0)
                        put(leaf[::-1], cx + s * (q + 1), yy0 - 5, flip=s < 0)
            for s in (-1, 1):
                put(carn if n % 2 else carn, cx + s * (L + 4), y + L // 2 + 6, swap={1: 1 if (n + t) % 2 else 7, 2: 5, 3: 3, 4: 4})
        put(big, cx, y1 + 2, swap={2: 5, 1: 1})
        for s in (-1, 1):
            put(bird.repeat(2, 0).repeat(2, 1), cx + s * 28, y0 + 16, flip=s > 0, swap={1: 1 if t else 7, 2: 5, 4: 3, 3: 2})
        g[y0 - 2:y0 + 2, cx - 12:cx + 13] = 4
    return g


def rug():
    g = rug_grid()
    ny, nx = g.shape
    cols = np.array(((0.012, 0.014, 0.030), (0.330, 0.042, 0.050), (0.0125, 0.0150, 0.0330), (0.420, 0.235, 0.060), (0.055, 0.115, 0.062), (0.430, 0.355, 0.235), (0.118, 0.0125, 0.0200), (0.085, 0.165, 0.265)), np.float32)
    kx, ky = 6, 5
    H, W = ny * ky, nx * kx
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    xx, yy = x + 1.2 * noise(y / 40.0, x / 300.0, 81), y + 2.0 * noise(x / 190.0, y / 90.0, 82)
    i, j = np.clip((xx // kx).astype(int), 0, nx - 1), np.clip((yy // ky).astype(int), 0, ny - 1)
    rng = np.random.default_rng(8)
    abr = (rng.normal(0, 1, (ny, 1)) * 0.10 + rng.normal(0, 1, (ny, nx)) * 0.07)[j, i]          # the wool dyed in small lots
    fx, fy = xx / kx - np.floor(xx / kx), yy / ky - np.floor(yy / ky)
    rib = 0.55 + 0.45 * np.sin(np.pi * fx) ** 0.7
    c = cols[g[j, i]] * (np.clip(rib * (0.80 + 0.20 * np.sin(np.pi * fy)) + 0.12 * noise(x / 1.6, y / 1.3, 83) + abr, 0.2, 1.4))[..., None]
    fade = np.clip(0.18 + 0.30 * fractal(x / 700.0, y / 500.0, 84, 3), 0, 0.5)
    grey = c.mean(-1, keepdims=True) * np.array((1.05, 0.98, 0.86), np.float32) + np.array((0.030, 0.024, 0.018), np.float32)
    c = c + (grey - c) * (0.55 * fade)[..., None]
    save_colour("rug", c)
    save_data("rug_h", np.clip(0.2 + 0.7 * rib, 0, 1))


def rag_rug():
    """A rag runner, 0.70 x 2.40 m: strips of worn-out clothes beaten together over a cotton warp."""
    px = 0.0012
    w, h = 0.70, 2.40
    x, y = plane(w, h, px)
    rng = np.random.default_rng(12)
    pal = np.array(((0.300, 0.035, 0.040), (0.045, 0.075, 0.170), (0.420, 0.340, 0.235), (0.070, 0.130, 0.085), (0.380, 0.190, 0.050), (0.170, 0.050, 0.110), (0.020, 0.020, 0.030), (0.220, 0.270, 0.330), (0.420, 0.140, 0.130)), np.float32)
    rows, k = [], 0
    while len(rows) < 600:                                         # bands of colour, each of some strips, never one even
        c = rng.integers(0, len(pal))
        for _ in range(int(rng.integers(1, 9))):
            rows.append(pal[c] * rng.uniform(0.75, 1.25) + rng.uniform(0, 0.02, 3))
    rows = np.array(rows, np.float32)
    yy = y + 0.004 * noise(x / 0.16, y / 0.3, 91) + 0.0012 * noise(x / 0.02, y / 0.05, 92)
    j = np.clip((yy / 0.0062).astype(int), 0, len(rows) - 1)
    f = yy / 0.0062 - np.floor(yy / 0.0062)
    beat = np.sin(np.pi * ((x / 0.0085 + 0.5 * (j % 2)) % 1))
    hg = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)) * (0.45 + 0.55 * beat)
    c = rows[j] * (0.35 + 0.75 * hg + 0.18 * noise(x / 0.0016, y / 0.0016, 93))[..., None]
    c = c * (1 - 0.30 * smooth(fractal(x / 0.2, y / 0.3, 94, 3) * 1.5))[..., None]
    save_colour("rag_rug", c)
    save_data("rag_rug_h", np.clip(hg, 0, 1))


# ---------------------------------------------------------------- the room
def roller():
    """The wall's pattern, put on with a rubber roller over the lime: small sprays in a half drop, thin here, fat there. Mask."""
    px = 0.0005
    w, h = sh.ROLLER
    W, H = int(round(w / px)), int(round(h / px))
    k = 1 / px

    def motif(c):
        for i in range(-1, 4):
            for j in range(-1, 5):
                c.save()
                c.translate((i * 0.14 + (0.07 if j % 2 else 0)) * k, (j * 0.14) * k)
                c.rotate(8 if (i + j) % 2 else -8)
                q = skia.Path()
                q.moveTo(0, -0.040 * k)
                q.cubicTo(0.014 * k, -0.018 * k, -0.012 * k, 0.006 * k, 0.002 * k, 0.034 * k)
                c.drawPath(q, paint(255, 0.0020 * k))
                for t, s in ((-0.026, 1), (-0.013, -1), (0.000, 1), (0.012, -1)):
                    c.save()
                    c.translate(0, t * k)
                    c.rotate(90 - 52 * s)
                    c.drawOval(skia.Rect.MakeXYWH(0.001 * k, -0.0036 * k, 0.019 * k, 0.0072 * k), paint(255))
                    c.restore()
                for p in range(5):
                    a = 2 * math.pi * p / 5 + 0.3
                    c.drawCircle((0.002 + 0.0060 * math.cos(a)) * k, (0.040 + 0.0060 * math.sin(a)) * k, 0.0042 * k, paint(255))
                c.restore()
                c.drawCircle((i * 0.14 + (0.07 if j % 2 else 0) + 0.07) * k, (j * 0.14 + 0.004) * k, 0.0028 * k, paint(200))
    m = draw(W, H, motif)
    save_data("roller", m)


def tile():
    """One stove tile's relief (0.22 m square): a raised frame, a quatrefoil with four leaves, a boss. Height."""
    n = 1024
    k = n / 0.22

    def relief(c, grow):
        c.translate(n / 2, n / 2)
        for s in range(4):
            c.save()
            c.rotate(90 * s)
            c.drawCircle(0.030 * k, 0, (0.022 + grow) * k, paint(255))
            c.restore()
            c.save()
            c.rotate(90 * s + 45)
            q = skia.Path()
            q.moveTo(0.030 * k, 0)
            q.cubicTo(0.048 * k, 0.020 * k, 0.074 * k, 0.018 * k, (0.097 + grow) * k, 0)
            q.cubicTo(0.074 * k, -0.018 * k, 0.048 * k, -0.020 * k, 0.030 * k, 0)
            c.drawPath(q, paint(255))
            c.restore()
    hgt = np.zeros((n, n), np.float32)
    for g, s in ((0.004, 12), (0.0, 6)):
        hgt += 0.5 * cv2.GaussianBlur(draw(n, n, lambda c: relief(c, g)), (0, 0), s)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x + 0.5) / k - 0.11, (y + 0.5) / k - 0.11
    ring = np.abs(np.hypot(x, y) - 0.068)
    hgt = np.maximum(hgt, 0.75 * smooth((0.0042 - ring) / 0.003) * (1 - 0.9 * hgt))
    r = np.hypot(x, y)
    hgt = np.where(r < 0.016, 0.35 + 0.65 * np.sqrt(np.clip(1 - (r / 0.016) ** 2, 0, 1)), hgt)
    e = np.minimum(0.11 - np.abs(x), 0.11 - np.abs(y))
    frame = smooth((e - 0.0015) / 0.006) * smooth((0.017 - e) / 0.005)
    hgt = np.maximum(hgt * smooth((e - 0.014) / 0.006), 0.85 * frame)
    hgt = cv2.GaussianBlur(hgt, (0, 0), 3.0) * smooth(e / 0.004)
    save_data("tile", np.clip(hgt, 0, 1), bits=16)


def hall_tiles():
    """Four by four stars of an old clay floor, 0.30 m each: a terracotta lozenge in four black points, buff between, chocolate in the corners.
    Every tile with its own fire, its own chips and its own tilt. Second picture: R height, G dirt, B the tile's own number."""
    n = 2000
    size, mod = 1.2, 0.30
    px = size / n
    x, y = plane(size, size, px)
    wx, wy = x + 0.0009 * noise(x / 0.11, y / 0.11, 801), y + 0.0009 * noise(x / 0.11, y / 0.11, 802)
    i, j = np.floor(wx / mod).astype(int), np.floor(wy / mod).astype(int)
    u, v = wx - (i + 0.5) * mod, wy - (j + 0.5) * mod
    a, b = np.abs(u), np.abs(v)
    d, m = a + b, np.maximum(a, b)
    h = mod / 2
    k = np.full(x.shape, 3)                                        # the corners
    k[(d < h)] = 2
    k[(m < h / 2)] = 1
    k[(d < h / 2)] = 0
    part = (u > 0) * 1 + (v > 0) * 2
    side = np.where(a > b, (u > 0) * 1, 2 + (v > 0) * 1)
    own = np.where(k == 0, 0, np.where(k == 1, 1 + part, np.where(k == 2, 5 + side, 9 + part)))
    ident = ((i % 4) * 4 + (j % 4)) * 13 + own
    r2 = math.sqrt(2)
    e = np.minimum.reduce([np.abs(d - h / 2) / r2, np.where(d > h / 2, np.abs(m - h / 2), 1.0), np.where(m > h / 2, np.abs(d - h) / r2, 1.0), np.where(k == 1, np.minimum(a, b) * 0 + 1.0, 1.0), np.where(k == 3, np.minimum(h - a, h - b), 1.0)])
    rng = np.random.default_rng(31)
    tone = rng.normal(0, 1, 16 * 13).astype(np.float32)[ident]
    hue = rng.normal(0, 1, (16 * 13, 3)).astype(np.float32)[ident] * 0.035
    cols = np.array(((0.270, 0.082, 0.036), (0.0200, 0.0185, 0.0205), (0.440, 0.335, 0.190), (0.125, 0.058, 0.030)), np.float32)
    c = cols[k] * (1 + 0.13 * tone[..., None] + hue)
    speck = fractal(x / 0.0016, y / 0.0016, 803, 2)
    c = c * (1 + 0.16 * speck[..., None] + 0.12 * fractal(x / 0.02, y / 0.02, 804, 3)[..., None])
    chip = smooth((0.0026 + 0.0030 * fractal(x / 0.012, y / 0.012, 805, 3) - e) / 0.0008) * smooth((fractal(x / 0.05, y / 0.05, 806, 3) - 0.18) / 0.12)
    crack = np.abs(fractal(x / 0.09 + tone * 7, y / 0.09 + tone * 3, 807, 2))
    crack = smooth((0.0055 - crack) / 0.0035) * (np.abs(tone) > 1.55)
    joint = smooth((0.00105 + 0.00035 * noise(x / 0.02, y / 0.02, 808) - e) / 0.0006)
    dirt = np.clip(smooth((0.0045 - e) / 0.0045) * (0.45 + 0.5 * fractal(x / 0.03, y / 0.03, 809, 3)), 0, 1)
    c = c + (np.array((0.300, 0.205, 0.125), np.float32) * (0.8 + 0.3 * speck[..., None]) - c) * (0.85 * chip)[..., None]
    c = c + (np.array((0.045, 0.034, 0.025), np.float32) - c) * np.clip(joint + 0.85 * crack + 0.45 * dirt, 0, 1)[..., None]
    tilt = rng.normal(0, 1, (16 * 13, 2)).astype(np.float32)[ident]
    hg = 0.72 + 0.10 * (tilt[..., 0] * u + tilt[..., 1] * v) / 0.05 - 0.40 * np.maximum(joint, 0.6 * chip) - 0.20 * crack - 0.06 * smooth((0.006 - e) / 0.005)
    save_colour("hall_tiles", c)
    save_data("hall_tiles_h", np.clip(hg, 0, 1), np.clip(np.maximum(joint, dirt * 0.6), 0, 1), np.clip(0.5 + 0.2 * tone, 0, 1))


def snowflake():
    """A flake cut from a sheet of paper folded in twelve, as children do it: the cuts a little clumsy, no two arms quite the same. Mask."""
    n = 700
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (x + 0.5) / n * 2 - 1, (y + 0.5) / n * 2 - 1
    x, y = x + 0.010 * fractal(x * 3, y * 3, 701, 3), y + 0.010 * fractal(x * 3 + 7, y * 3, 702, 3)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    t = np.abs(np.mod(a, math.pi / 3) - math.pi / 6)               # the angle from the fold, 0 .. 30 degrees
    u, v = r * np.cos(t), r * np.sin(t)                            # along the fold, away from it
    edge = 0.93 - 0.55 * np.maximum(0, v - 0.05) - 0.10 * np.abs(np.sin(t * 14))
    on = u < edge
    for cu, half, depth in ((0.30, 0.050, 0.060), (0.50, 0.062, 0.105), (0.70, 0.055, 0.120), (0.86, 0.035, 0.060)):   # notches cut from the fold
        on &= ~(np.abs(u - cu) < half * np.clip(1 - v / depth, 0, 1))
    w = r * np.sin(math.pi / 6 - t)                                # away from the other fold
    q = r * np.cos(math.pi / 6 - t)
    for cu, half, depth in ((0.24, 0.045, 0.060), (0.44, 0.060, 0.090), (0.63, 0.050, 0.075)):
        on &= ~(np.abs(q - cu) < half * np.clip(1 - w / depth, 0, 1))
    on &= ~((r < 0.085) & (r > 0.0) & (np.cos(6 * a) < 0.2) & (r > 0.03))
    save_data("snowflake", cv2.GaussianBlur(on.astype(np.float32), (0, 0), 0.9))


def hills():
    """A picture postcard with no word on it: hills under snow, firs, a low sun. Painted in six flat planes, a little faded."""
    w, h = 740, 525
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = x / w, y / h
    c = tint((0.0, (0.70, 0.50, 0.30)), (0.35, (0.62, 0.48, 0.38)), (1.0, (0.16, 0.28, 0.46)))((y - 0.45) / 0.55)
    sun = np.exp(-(((x - 0.70) * w) ** 2 + ((y - 0.60) * h) ** 2) / 60 ** 2)[..., None]
    c = c + sun * np.array((0.30, 0.20, 0.08), np.float32)
    for i, (base, amp, f, near, far) in enumerate(((0.60, 0.17, 3.1, (0.36, 0.44, 0.56), (0.62, 0.60, 0.58)), (0.50, 0.15, 4.2, (0.26, 0.35, 0.48), (0.60, 0.62, 0.66)), (0.38, 0.12, 3.0, (0.36, 0.46, 0.60), (0.72, 0.74, 0.76)), (0.24, 0.09, 2.2, (0.55, 0.62, 0.72), (0.80, 0.80, 0.78)))):
        ridge = base + amp * fractal(x[0] * f + 11 * i, np.zeros(w, np.float32) + i, 710 + i, 5, 0.55) * 1.6
        d = ridge[None] - y
        lit = np.clip(0.5 + 2.2 * fractal(x * f * 3 + i, (y - ridge[None]) * 6, 720 + i, 4, 0.6) + 0.3 * (x - 0.3), 0, 1)[..., None]
        col = np.array(near, np.float32) * (1 - lit) + np.array(far, np.float32) * lit
        m = np.clip(d * h / 1.5 + 0.5, 0, 1)[..., None]
        c = c * (1 - m) + col * m
    rng = np.random.default_rng(12)
    firs = []
    for _ in range(85):
        fx, fy = rng.random(), rng.uniform(0.02, 0.30)
        firs.append((fy, fx, 0.050 * (1.25 - 2.6 * fy) * rng.uniform(0.7, 1.3) + 0.02))
    for fy, fx, s in sorted(firs, reverse=True):
        t = (y - fy) / s
        wd = s * 0.50 * (1 - t) * (0.72 + 0.28 * np.abs(np.sin(t * 15)))
        m = np.clip((wd - np.abs(x - fx) * w / h) * h / 1.2 + 0.5, 0, 1) * (t > 0) * (t < 1)
        snow = np.clip(np.sin(t * 15 + 0.9) * 1.6 - 0.5, 0, 0.75)[..., None]
        c = c * (1 - m[..., None]) + m[..., None] * ((1 - snow) * np.array((0.020, 0.050, 0.045), np.float32) + snow * np.array((0.60, 0.66, 0.74), np.float32))
    c = c * 0.86 + 0.035
    e = np.minimum(np.minimum(x * w, (1 - x) * w), np.minimum(y * h, (1 - y) * h))
    c = np.where((e < 17)[..., None], np.array((0.66, 0.63, 0.54), np.float32), c)
    save_colour("hills", c * (1 + 0.05 * fractal(x * 30, y * 30, 730, 3))[..., None])


def kitchen_dial():
    """The face of her kitchen clock: cream enamel yellowed toward the rim, brown numerals, a ring of minutes, hair cracks. No maker's name."""
    n = 1600
    s = n / 2
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (X + 0.5) / s - 1, (Y + 0.5) / s - 1
    r = np.hypot(x, y)
    surf = skia.Surface(n, n)
    c = surf.getCanvas()
    c.clear(skia.ColorBLACK)
    p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
    f = skia.Font(skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf") or skia.Typeface("Liberation Serif", skia.FontStyle.Bold()), 0.215 * s)
    f.setScaleX(0.92)
    for h in range(1, 13):
        a = math.radians(90 - 30 * h)
        path = skia.Path()
        x0 = 0.0
        for g, w in zip(f.textToGlyphs(str(h)), f.getWidths(f.textToGlyphs(str(h)))):
            q = f.getPath(g)
            q.offset(x0, 0)
            path.addPath(q)
            x0 += w * 0.96
        b = path.computeTightBounds()
        path.offset(s + 0.700 * s * math.cos(a) - b.centerX(), s - 0.700 * s * math.sin(a) - b.centerY())
        c.drawPath(path, p)
    line = lambda w: skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style, StrokeWidth=w * s)
    for i in range(60):
        a = math.radians(6 * i)
        r0, w = (0.858, 0.022) if i % 5 == 0 else (0.888, 0.0075)
        c.drawLine(s + r0 * s * math.cos(a), s - r0 * s * math.sin(a), s + 0.945 * s * math.cos(a), s - 0.945 * s * math.sin(a), line(w))
    for q, w in ((0.950, 0.006), (0.884, 0.0035)):
        c.drawCircle(s, s, q * s, line(w))
    ink = surf.toarray()[..., 0].astype(np.float32)[::-1] / 255.0
    worn = 0.86 + 0.14 * smooth((fractal(x * 40, y * 40, 71, 4) + 0.35) / 0.5)
    tone = fractal(x * 3.0, y * 3.0, 72, 4)
    base = np.array((0.700, 0.620, 0.440), np.float32) * (1 + 0.05 * tone[..., None]) * (1 - 0.34 * smooth((r - 0.45) / 0.55)[..., None] * np.array((0.45, 0.75, 1.25), np.float32))
    crack = np.abs(noise(x * 5.0 + 0.35 * fractal(x * 9, y * 9, 73, 3), y * 5.0, 74))
    base = base * (1 - 0.30 * smooth((0.010 - crack) / 0.010) * smooth((fractal(x * 1.3, y * 1.3, 75, 2) - 0.02) / 0.15))[..., None]
    k = (ink * worn)[..., None]
    save_colour("kitchen_dial", np.clip(base * (1 - k) + np.array((0.060, 0.026, 0.014), np.float32) * k, 0, 1))


def wet_glass(name="wet_glass", W=0.66, H=0.86, seed=8, px=3200.0):
    """What a warm kitchen leaves on a cold window: a soft even mist, paler and thicker towards the foot, small beads low down and a row of fat ones
    along the foot. No runs: behind them the dark of the street showed in upright lines, like scratches or dripping paint.
    R: how thick the mist is, G: how high the water stands (drops as lenses), B: where there is a drop at all."""
    w, h = int(W * px), int(H * px)
    rng = np.random.default_rng(seed)
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = X / px, Y / px                                          # metres, y = 0 at the foot of the pane
    u = np.abs(x / W - 0.5) * 2
    edge = 0.235 + 0.125 * u ** 3 + 0.050 * fractal(x * 7, y * 3.5, 801, 4, 0.55) + 0.020 * fractal(x * 30, y * 22, 802, 3)
    veil = 0.40 + 0.60 * smooth((0.74 - y) / 0.72)                 # all over the pane, only thinner towards the top: no edge anywhere
    mist = veil * (0.95 + 0.06 * fractal(x * 60, y * 60, 803, 3) + 0.13 * fractal(x * 4.5, y * 3.2, 804, 3, 0.5))
    water = np.zeros((h, w), np.float32)

    def drop(cx, cy, r, sx=1.0, sy=1.0, fat=1.0):
        """One bead, a little heavier at its foot, its outline not quite round."""
        q = int(r * 1.6 * max(sx, sy) * px) + 2
        ix, iy = int(cx * px), int(cy * px)
        a, b, c_, d = max(0, ix - q), min(w, ix + q + 1), max(0, iy - q), min(h, iy + q + 1)
        if a >= b or c_ >= d:
            return
        dx, dy = (X[c_:d, a:b] / px - cx) / (r * sx), (Y[c_:d, a:b] / px - cy) / (r * sy)
        dx = dx * (1 + 0.18 * dy)
        an = np.arctan2(dy, dx)
        rr = np.hypot(dx, dy) / (1 + 0.07 * np.sin(2 * an + cx * 900) + 0.05 * np.sin(3 * an + cy * 700))
        water[c_:d, a:b] = np.maximum(water[c_:d, a:b], r * fat * np.sqrt(np.clip(1 - rr ** 2, 0, 1)))
    lane = np.zeros((h, w), np.float32)
    for _ in range(0):                                             # the runs
        cx = W * rng.uniform(0.03, 0.97)
        top = float(np.interp(cx, x[0], edge.mean(0))) * rng.uniform(0.45, 1.05)
        foot = max(0.004, top - rng.uniform(0.05, 0.30))
        rad = rng.uniform(0.0016, 0.0027)
        n = int((top - foot) * px) + 2
        yy = np.linspace(top, foot, n)
        path = cx + 0.0035 * fractal(yy * 30, np.full(n, _ * 3.7), 810 + _, 3) + 0.0011 * fractal(yy * 190, np.full(n, _ * 1.3), 840 + _, 2)
        wid = rad * (0.62 + 0.30 * fractal(yy * 90, np.full(n, 2.0 * _), 870 + _, 2)) * np.clip((top - yy) / 0.010, 0.25, 1)
        for j in range(0, n, 2):
            iy = int(yy[j] * px)
            if 0 <= iy < h:
                a, b = max(0, int((path[j] - 3.2 * wid[j]) * px)), min(w, int((path[j] + 3.2 * wid[j]) * px) + 1)
                s = smooth((1.25 - np.abs(X[iy, a:b] / px - path[j]) / wid[j]) / 0.45)
                lane[max(0, iy - 1):iy + 2, a:b] = np.maximum(lane[max(0, iy - 1):iy + 2, a:b], s)
        drop(path[-1], foot, rad * 1.25, 1.0, 1.35, 0.95)
        for _q in range(int((top - foot) * 110)):                  # what it left standing
            j = rng.integers(0, n)
            drop(path[j] + rng.normal(0, 0.0003), yy[j], rad * rng.uniform(0.16, 0.42), 1, rng.uniform(1.0, 1.4), 0.7)
    mist = mist * (1 - 0.93 * cv2.GaussianBlur(lane, (0, 0), 1.3))
    for _ in range(1500):                                          # beads in the mist, big ones rare
        cx, cy = W * rng.random(), 0.085 * rng.random() ** 1.5
        r = 0.00042 * (1 - rng.random()) ** -0.42
        iy, ix = min(h - 1, int(cy * px)), min(w - 1, int(cx * px))
        if mist[iy, ix] > 0.25 * rng.random() + 0.12:
            drop(cx, cy, min(r, 0.0013), 1, rng.uniform(0.95, 1.2), 0.75)
    for cx in np.arange(0.004, W, 0.0052):                         # the row along the foot
        if rng.random() < 0.8:
            drop(cx + rng.normal(0, 0.0012), 0.0016 + 0.0010 * rng.random(), rng.uniform(0.0014, 0.0030), 1.15, 0.9, 0.9)
    on = smooth(water / 0.00016)
    bare = cv2.GaussianBlur(cv2.dilate((water > 0.0006).astype(np.float32), np.ones((5, 5), np.uint8)), (0, 0), 1.4)
    mist = mist * (1 - 0.75 * bare)                                # a big bead has drunk the mist round it
    save_data(name, np.clip(mist, 0, 1), np.clip(water / 0.0030, 0, 1), on)


def frost(px=2400.0):
    """Frost flowers on old single glass, both casements side by side, three small panes each: they grow from the foot and the corners of every
    pane, ferns with feathered sides, grown together to white where they are oldest; the middle of the glass stays open. R how much."""
    W, H = sh.PANE
    n, m = int(W * px), int(H * px)
    out = np.zeros((m, 2 * n), np.float32)
    rng = np.random.default_rng(77)
    sub = 8.0

    def line(a, p, q, v, th=1):
        cv2.line(a, (int(p[0] * px * sub), int(p[1] * px * sub)), (int(q[0] * px * sub), int(q[1] * px * sub)), float(v), th, cv2.LINE_AA, 3)

    def fern(a, p, an, L, curl):
        """One fern: a bent stem, side shoots shorter toward its tip, each shoot feathered again."""
        ns = max(6, int(L / 0.0021))
        p = np.array(p, float)
        side = rng.uniform(0.30, 0.46)
        for i in range(ns):
            s = i / ns
            d = np.array((np.cos(an), np.sin(an)))
            q = p + d * L / ns
            line(a, p, q, 1.0 - 0.35 * s, 2 if s < 0.5 else 1)
            for f in (-1, 1):
                l = side * L * (1 - s) ** 0.85 * (0.35 + 0.65 * min(1, s * 5)) * rng.uniform(0.65, 1.15)
                if l < 0.0012:
                    continue
                b = an + f * rng.normal(0.98, 0.07)
                nb = max(2, int(l / 0.0016))
                r = p.copy()
                for j in range(nb):
                    e = np.array((np.cos(b), np.sin(b)))
                    r2 = r + e * l / nb
                    line(a, r, r2, 0.85 - 0.35 * j / nb)
                    ll = 0.42 * l * (1 - j / nb) * rng.uniform(0.5, 1.1)
                    if ll > 0.0008:
                        for g in (-1, 1):
                            c = b + g * 0.95
                            line(a, r, r + ll * np.array((np.cos(c), np.sin(c))), 0.55)
                    r = r2
                    b += -f * 0.030
            an += curl / ns + rng.normal(0, 0.020)
            p = q
    for s in (0, 1):
        for k, (lo, hi) in enumerate(sh.PANES):
            h = hi - lo
            M_, N_ = int(h * px), n
            Y, X = np.mgrid[0:M_, 0:N_].astype(np.float32) / px
            u = np.abs(X / W - 0.5) * 2
            old = (1.0, 0.62, 0.34)[k]                             # the lowest pane has the most
            sd = 900 + 10 * k + s
            up = (0.030 + 0.060 * old) + 0.090 * old * u ** 2.2 + 0.050 * old * fractal(X * 9, np.full_like(X, 1.7 * k + s), sd, 4, 0.6)
            in_ = (0.012 + 0.040 * old * np.maximum(0, 1 - Y / (h * 0.9))) * (1 + 0.7 * fractal(Y * 16, np.full_like(Y, 3.1 * k + 2 * s), sd + 3, 3))
            dist = np.minimum(np.minimum(Y / np.maximum(up, 1e-3), np.minimum(X, W - X) / np.maximum(in_, 1e-3)), (h - Y) / 0.008)
            n1 = fractal(X * 55, Y * 55, sd + 5, 4, 0.6)
            base = smooth((1.0 - dist + 0.45 * n1) / 0.55)
            a = np.zeros((M_, N_), np.float32)
            for _ in range(int(150 * old) + 24):
                side = rng.random()
                if side < 0.62:                                    # from the foot, thicker toward the corners
                    x = W * (0.5 + 0.5 * np.sign(rng.random() - 0.5) * rng.random() ** 0.55)
                    r0 = float(np.interp(x, X[0], up[0])) * rng.uniform(0.05, 0.95)
                    p, an = (x, r0), np.pi / 2 + rng.normal(0, 0.55) + 0.5 * (x / W - 0.5)
                    L = rng.uniform(0.022, 0.070) * (0.45 + 0.75 * old)
                else:
                    f = rng.random() < 0.5
                    y = h * rng.random() ** 1.5
                    p, an = ((0.002, y) if f else (W - 0.002, y)), (0.0 if f else np.pi) + (1 if f else -1) * rng.uniform(0.1, 0.9)
                    L = rng.uniform(0.014, 0.055) * (0.45 + 0.75 * old) * (1 - 0.5 * y / h)
                fern(a, p, an, L, rng.normal(0, 0.9))
            a = np.clip(0.75 * cv2.GaussianBlur(a, (0, 0), 0.7) + 0.55 * cv2.GaussianBlur(a, (0, 0), 3.0), 0, 1)
            veil = 0.030 + 0.05 * smooth((0.9 - dist / 3.2))
            grain = 0.80 + 0.20 * fractal(X * 420, Y * 420, sd + 7, 2)
            f_ = 1 - (1 - 0.86 * base * grain) * (1 - 0.80 * a) * (1 - veil)
            out[int(lo * px):int(lo * px) + M_, s * n:(s + 1) * n] = f_
    save_data("frost", np.clip(out, 0, 1))


ALL = dict(frost=frost, kitchen_dial=kitchen_dial, wet_glass=wet_glass, band=band, line=line, linen=linen, cloth_low=cloth_low, pottery=pottery, plate=plate, sweet_cut=sweet_cut, bread_cut=bread_cut,
           lace=lace, rug=rug, rag_rug=rag_rug, roller=roller, tile=tile, snowflake=snowflake, hills=hills, border=border, hall_tiles=hall_tiles)

if __name__ == "__main__":
    OUT = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[2:] or ALL:
        ALL[n]()
