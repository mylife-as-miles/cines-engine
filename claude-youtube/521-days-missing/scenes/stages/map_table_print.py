"""What is printed on the map sheet: a relief map of the north-west (Utah, Idaho, Oregon and their neighbours) with rivers
and lakes and NO words: no place names, no roads, no route, no figures, no maker's mark.

The rivers, the lakes and the state lines are real (Natural Earth, public domain: gfx/data/map_region.json and
map_detail.json, already projected to kilometres). They are laid on the sheet so that the two ends of what the film tells
(Salt Lake City, and eastern Oregon) fall exactly under the two pins: a turn and a scale, about 1 : 1 000 000. The mountains are made up in numpy: broad ranges
where the real ones stand, filled with eroded ridged noise, valleys cut along the rivers, the plain low along the Snake.

fields() returns two float pictures the paper's material reads (map_table_mats.map_paper):
  A  R elevation 0..1, G hillshade 0..1 (0.5 = flat), B distance to the nearest river in mm less half its width,
     A signed distance to the lake shores in mm (negative on water)
  B  R distance to the nearest state line in mm, G steepness (elevation per mm), B woodland 0..1, A unused
Distances, not lines, so that every river, shore and contour is drawn crisp by the shader at any size.
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "gfx", "data")
# the printed height tints (linear inks on paper): valley green, leaf, straw, ochre, tan, brown, bare rock, snow
RAMP = ((0.00, (0.045, 0.190, 0.085)), (0.20, (0.095, 0.300, 0.085)), (0.32, (0.260, 0.430, 0.120)), (0.43, (0.570, 0.520, 0.190)),
        (0.55, (0.580, 0.400, 0.140)), (0.68, (0.440, 0.240, 0.110)), (0.82, (0.560, 0.430, 0.320)), (0.95, (0.860, 0.830, 0.780)))
FAR = 40.0                      # mm: the distance fields stop here


def _load():
    with open(os.path.join(DATA, "map_region.json")) as fh:
        reg = json.load(fh)
    with open(os.path.join(DATA, "map_detail.json")) as fh:
        det = json.load(fh)
    return reg, det


def _pts(flat):
    a = np.asarray(flat, float).reshape(-1, 2)
    return np.stack([a[:, 0], -a[:, 1]], 1)             # km, x east, y north


def _area(p):
    """A ring's area in square kilometres."""
    q = np.roll(p, -1, 0)
    return 0.5 * abs(float(np.sum(p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1])))


def _ll(lon, lat):
    """Close enough to the data's projection to put a mountain range where it stands (km)."""
    k = math.cos(math.radians(43.5)) * 111.2
    return ((lon + 114.5) * k * (1.0 - 0.010 * (lat - 43.5)), (lat - 43.5) * 111.2 + 0.24 * (lon + 114.5) ** 2)


# ---------------------------------------------------------------- noise

def _grad_table(seed, n=256):
    r = np.random.default_rng(seed)
    a = r.random((n, n)) * 2 * np.pi
    return np.cos(a).astype(np.float32), np.sin(a).astype(np.float32)


def _perlin(x, y, tab):
    """Gradient noise and its two derivatives."""
    gx, gy = tab
    n = gx.shape[0]
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = (x - xi).astype(np.float32), (y - yi).astype(np.float32)
    u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
    du, dv = 30 * fx ** 2 * (fx * (fx - 2) + 1), 30 * fy ** 2 * (fy * (fy - 2) + 1)
    c = []
    for i in (0, 1):
        for j in (0, 1):
            a, b = gx[(xi + i) % n, (yi + j) % n], gy[(xi + i) % n, (yi + j) % n]
            c.append((a, b, a * (fx - i) + b * (fy - j)))
    (a0, b0, n00), (a1, b1, n01), (a2, b2, n10), (a3, b3, n11) = c
    k1, k2, k3 = n10 - n00, n01 - n00, n00 - n10 - n01 + n11
    val = n00 + u * k1 + v * k2 + u * v * k3
    dx = a0 + u * (a2 - a0) + v * (a1 - a0) + u * v * (a0 - a2 - a1 + a3) + du * (k1 + v * k3)
    dy = b0 + u * (b2 - b0) + v * (b1 - b0) + u * v * (b0 - b2 - b1 + b3) + dv * (k2 + u * k3)
    return val, dx, dy


def _eroded(x, y, octaves, seed, damp=1.1):
    """Ridged noise whose finer octaves die away on the steep flanks: sharp crests, smooth valley floors."""
    h = np.zeros_like(x, dtype=np.float32)
    ddx, ddy = np.zeros_like(h), np.zeros_like(h)
    amp, norm = 1.0, 0.0
    c, s = math.cos(0.65), math.sin(0.65)
    for o in range(octaves):
        v, dx, dy = _perlin(x, y, _grad_table(seed + o))
        sg = np.where(v > 0, 1.0, -1.0).astype(np.float32)
        ridge = 1.0 - np.abs(v) * 1.7
        ddx, ddy = ddx - sg * dx * amp * 0.6, ddy - sg * dy * amp * 0.6
        h += amp * ridge / (1.0 + damp * (ddx * ddx + ddy * ddy))
        norm += amp
        x, y = (c * x - s * y) * 2.03 + 11.3, (s * x + c * y) * 2.03 + 5.7
        amp *= 0.5
    return h / norm


def _fbm(x, y, octaves, seed):
    h, amp = 0.0, 0.5
    for o in range(octaves):
        h = h + amp * _perlin(x, y, _grad_table(seed + o))[0]
        x, y, amp = x * 2.03 + 3.1, y * 2.03 + 7.7, amp * 0.5
    return h


# ---------------------------------------------------------------- distance fields

def _segments(field, lines, to_px, mm_px, reach, offsets=None):
    """field = min(field, distance to the polylines less each line's offset), in mm, within `reach` mm."""
    H, W = field.shape
    R = int(reach / mm_px) + 2
    for k, ln in enumerate(lines):
        p = to_px(ln)
        off = 0.0 if offsets is None else offsets[k]
        for (x0, y0), (x1, y1) in zip(p[:-1], p[1:]):
            a0, a1 = int(max(0, min(x0, x1) - R)), int(min(W, max(x0, x1) + R + 1))
            b0, b1 = int(max(0, min(y0, y1) - R)), int(min(H, max(y0, y1) + R + 1))
            if a0 >= a1 or b0 >= b1:
                continue
            yy, xx = np.ogrid[b0:b1, a0:a1]
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            d = np.hypot(xx - x0 - t * dx, yy - y0 - t * dy) * mm_px - off
            np.minimum(field[b0:b1, a0:a1], d, out=field[b0:b1, a0:a1])
    return field


def _inside(shape, rings, to_px):
    """Even-odd fill of a set of rings."""
    H, W = shape
    out = np.zeros(shape, bool)
    for ring in rings:
        p = to_px(ring)
        if np.hypot(*(p[0] - p[-1])) > 1e-6:
            p = np.vstack([p, p[:1]])
        x0, y0, x1, y1 = p[:-1, 0], p[:-1, 1], p[1:, 0], p[1:, 1]
        for j in range(max(0, int(p[:, 1].min())), min(H, int(p[:, 1].max()) + 2)):
            hit = (y0 <= j) != (y1 <= j)
            for a in x0[hit] + (j - y0[hit]) / (y1[hit] - y0[hit]) * (x1[hit] - x0[hit]):
                out[j, max(0, int(math.ceil(a))):] ^= True if a < W else False
    return out


def _smooth_line(p, rounds=2):
    """Chaikin: rounds the corners of coarse polylines."""
    for _ in range(rounds):
        if len(p) < 3:
            break
        q = np.empty((2 * len(p) - 2, 2))
        q[0::2], q[1::2] = 0.75 * p[:-1] + 0.25 * p[1:], 0.25 * p[:-1] + 0.75 * p[1:]
        p = np.vstack([p[:1], q, p[-1:]])
    return p


# ---------------------------------------------------------------- the map

# ranges: (lon, lat, half length km, half width km, bearing of the long axis in degrees from north, height)
RANGES = [(-111.65, 41.3, 150, 22, 4, .62), (-111.55, 42.35, 60, 20, 8, .46), (-110.75, 42.9, 110, 24, 2, .62), (-110.4, 40.75, 95, 26, 88, .74),
          (-114.9, 44.6, 140, 95, 20, .66), (-113.6, 44.5, 120, 34, -35, .60), (-117.3, 45.2, 40, 30, 60, .66), (-118.7, 44.6, 90, 30, 70, .44),
          (-118.6, 42.7, 45, 14, 15, .50), (-115.4, 40.6, 60, 13, 20, .58), (-109.8, 44.5, 80, 50, -20, .72), (-109.4, 42.9, 85, 28, -38, .78),
          (-116.2, 42.9, 60, 24, -50, .42), (-114.0, 42.1, 55, 18, 85, .40), (-117.6, 41.4, 60, 12, 10, .40), (-113.2, 41.9, 32, 12, 80, .48),
          (-110.9, 44.0, 40, 14, 5, .78), (-116.1, 45.2, 80, 26, 5, .50), (-112.6, 42.6, 60, 12, -10, .38), (-112.1, 42.1, 60, 9, -5, .34)]


def _double(a, ny, nx):
    """Twice the size, linear between the samples (the distance fields are made at half size)."""
    h, w = a.shape
    yi, xi = (np.arange(ny) + 0.5) / 2 - 0.5, (np.arange(nx) + 0.5) / 2 - 0.5
    y0, x0 = np.clip(np.floor(yi).astype(int), 0, h - 2), np.clip(np.floor(xi).astype(int), 0, w - 2)
    fy, fx = np.clip(yi - y0, 0, 1)[:, None].astype(np.float32), np.clip(xi - x0, 0, 1)[None].astype(np.float32)
    top = a[y0][:, x0] * (1 - fx) + a[y0][:, x0 + 1] * fx
    bot = a[y0 + 1][:, x0] * (1 - fx) + a[y0 + 1][:, x0 + 1] * fx
    return top * (1 - fy) + bot * fy


def fields(sheet_w, sheet_h, pins, nx=3200):
    """pins: {"utah": (lx, ly), "oregon": (lx, ly)} in sheet metres. Returns (A, B), rows from the bottom up."""
    reg, det = _load()
    P = {k: np.array([reg["places"][v][0], -reg["places"][v][1]]) for k, v in (("utah", "salt_lake_city"), ("oregon", "huntington"))}
    a, b = complex(*pins["utah"]), complex(*pins["oregon"])
    A, B = complex(*P["utah"]), complex(*P["oregon"])
    m = (b - a) / (B - A)                                # km -> sheet metres: a turn and a scale
    mi = 1.0 / m
    ny = 2 * int(round(nx * sheet_h / sheet_w / 2))
    mm = sheet_w * 1000.0 / nx
    lx = ((np.arange(nx) + 0.5) / nx - 0.5) * sheet_w
    ly = ((np.arange(ny) + 0.5) / ny - 0.5) * sheet_h
    LX, LY = np.meshgrid(lx.astype(np.float32), ly.astype(np.float32))
    KX = (mi.real * (LX - a.real) - mi.imag * (LY - a.imag) + A.real).astype(np.float32)
    KY = (mi.imag * (LX - a.real) + mi.real * (LY - a.imag) + A.imag).astype(np.float32)

    hx, hy, hm = nx // 2, ny // 2, mm * 2                 # the distance fields: half size

    def to_px(p):
        z = (p[:, 0] + 1j * p[:, 1] - A) * m + a
        return np.stack([(z.real / sheet_w + 0.5) * hx - 0.5, (z.imag / sheet_h + 0.5) * hy - 0.5], 1)

    big = [(_smooth_line(_pts(l)), 0.42 if r["name"] in ("Snake", "Columbia") else 0.30) for r in reg["rivers"] for l in r["lines"]]
    small = [(_smooth_line(_pts(l)), 0.17) for l in det["rivers"]]
    lines, offs = zip(*(big + small))
    river_h = _segments(np.full((hy, hx), FAR, np.float32), lines, to_px, hm, 10.0, offs)
    # round the near pin only the one great lake is printed, the lake the string crosses: any smaller water beside the pin
    # would draw the eye (this sheet shows the way from one place to the other, not the country round it)
    lakes = [[_pts(r) for r in l["rings"]] for l in reg["lakes"]] + [[_pts(l)] for l in det["lakes"]]
    lakes = [r for l in lakes if _area(l[0]) > 2000.0 or np.hypot(*(l[0].mean(0) - P["utah"])) > 330.0 for r in l]
    lakes = [np.vstack([r, r[:1]]) for r in lakes]
    # islands are rings inside rings: even-odd over all rings keeps them dry
    wet_h = _inside((hy, hx), lakes, to_px)
    shore = _segments(np.full((hy, hx), FAR, np.float32), lakes, to_px, hm, 10.0)
    lake_h = np.where(wet_h, -shore, shore)
    border_h = _segments(np.full((hy, hx), FAR, np.float32), [_pts(l) for l in reg["arcs"]], to_px, hm, 3.0)
    river, lake = _double(river_h, ny, nx), _double(lake_h, ny, nx)
    wet = lake < 0

    # broad height
    wx = 26.0 * _fbm(KX / 90.0, KY / 90.0, 3, 40)
    wy = 26.0 * _fbm(KX / 90.0 + 31.0, KY / 90.0 + 17.0, 3, 50)
    X, Y = KX + wx, KY + wy
    up = np.zeros_like(X)
    for lon, lat, hl, hw, brg, h in RANGES:
        cx, cy = _ll(lon, lat)
        t = math.radians(brg)
        al, ac = (X - cx) * math.sin(t) + (Y - cy) * math.cos(t), (X - cx) * math.cos(t) - (Y - cy) * math.sin(t)
        g = h * np.exp(-0.5 * (np.abs(al / hl) ** 3 + (ac / hw) ** 2))
        up = 1.0 - (1.0 - up) * (1.0 - g)
    # basin and range: long north-south ridges over the south-west of the sheet
    br = np.clip((-60.0 - KY) / 90.0, 0, 1) * np.clip((150.0 - KX) / 60.0, 0, 1)
    stripes = _eroded((X * 0.98 + Y * 0.20) / 34.0, (Y * 0.98 - X * 0.20) / 150.0, 2, 70)
    up = 1.0 - (1.0 - up) * (1.0 - 0.50 * br * np.clip((stripes - 0.45) / 0.35, 0, 1))
    rid = _eroded(X / 46.0, Y / 46.0, 8, 100)
    fine = _eroded(X / 15.0 + 9.0, Y / 15.0, 6, 130)
    rolling = _fbm(X / 60.0, Y / 60.0, 6, 160)
    # uplands without a name: low worn hills and benches between the ranges, so no part of the sheet is empty
    hills = np.clip(_fbm(X / 120.0 + 2.0, Y / 120.0 + 8.0, 3, 210) * 1.9 + 0.38, 0, 1)
    el = 0.19 + 0.15 * np.clip((KX + 40.0) / 420.0, -0.6, 1) + 0.12 * rolling
    el = el + 0.16 * np.clip((-60.0 - KY) / 90.0, 0, 1) * (1.0 - 0.9 * up)     # the high desert of the south: straw and ochre
    el = el + up * (0.20 + 0.72 * rid + 0.26 * (fine - 0.4)) + hills * (0.30 * (rid - 0.35) + 0.20 * (fine - 0.4)) * (1.0 - 0.6 * up)
    # valleys along every river, flats round the lakes
    valley = np.exp(-np.maximum(river, 0) / 3.2)
    el = el * (1.0 - 0.34 * valley) - 0.05 * valley
    flat = np.exp(-np.maximum(lake, 0) / 5.0)
    el = el * (1.0 - 0.45 * flat)
    el = np.where(wet, 0.10, el)
    for _ in range(2):                                   # a soft pass so the shore and valley floors join
        el = (el + np.roll(el, 1, 0) + np.roll(el, -1, 0) + np.roll(el, 1, 1) + np.roll(el, -1, 1)) / 5.0
    el = np.clip(el, 0.02, 1.0)

    # hillshade from the map's north-west, two scales
    def shade(e, k):
        gy, gx = np.gradient(e)
        gx, gy = gx * k, gy * k
        n = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
        L = np.array([-0.50, 0.50, 0.7071])
        return np.clip((-gx * L[0] - gy * L[1] + L[2]) * n, 0, 1)
    k = 60.0 / mm * 0.3
    s1 = shade(el, k)
    wide = el[::4, ::4]
    for _ in range(6):
        wide = (wide + np.roll(wide, 1, 0) + np.roll(wide, -1, 0) + np.roll(wide, 1, 1) + np.roll(wide, -1, 1)) / 5.0
    s2 = np.kron(shade(wide, k * 0.45), np.ones((4, 4), np.float32))[:ny, :nx]
    if s2.shape != s1.shape:
        s2 = np.pad(s2, ((0, ny - s2.shape[0]), (0, nx - s2.shape[1])), mode="edge")
    hs = np.clip(0.5 + 0.80 * (s1 - 0.7071) + 0.45 * (s2 - 0.7071), 0, 1)
    hs = np.where(wet, 0.5, hs)
    gy, gx = np.gradient(el)
    steep = np.hypot(gx, gy) / mm
    wood = np.clip(0.5 + 1.6 * _fbm(X / 22.0 + 5.0, Y / 22.0, 6, 190) + 0.55 * np.clip((KY + 60.0) / 250.0, -0.7, 1), 0, 1)
    Af = np.stack([el, hs, river, lake], -1).astype(np.float32)
    Bf = np.stack([border_h, steep[::2, ::2], wood[::2, ::2], np.ones_like(border_h)], -1).astype(np.float32)
    return Af, Bf


def image(name, arr):
    """A float picture in memory (data, not colour)."""
    import bpy
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(arr.astype(np.float32).ravel())
    im.update()
    return im
