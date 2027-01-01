"""romania_table_alive: what moves in the home places, drawn at the desk into the kept light of one render (see romania_table_layers.py): candle
flames, snow outside a window, the steam over a dish or a cup, the smoke of a cigarette left on a saucer. numpy only; cv2 and numba are used
where they exist, for speed.

Each moving thing was set down in Blender with a matte of its own (`m_<name>`: a clear pane that only says how much of it the camera can see,
behind glasses, chairs and lace), so what is drawn here stands at its right place and depth, out of focus by the same lens. Time is in
seconds; every thing is a plain function of time, so a picture can be made alone, in any order, or as a moving shot.
"""
import math
import os

import numpy as np

from romania_table_shape import fractal, noise, smooth

try:
    import cv2
except ImportError:
    cv2 = None

try:
    import romania_table_flame as body                             # needs numba; without it the older, simpler flame is drawn
except ImportError:
    body = None

SHUTTER = 1 / 48


# ---------------------------------------------------------------- the lens
def project(cam, P):
    """Points in the room to pixels (x, y) and depth along the axis."""
    d = np.atleast_2d(np.asarray(P, float)) - np.array(cam["loc"])
    z = d @ np.array(cam["fwd"])
    zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
    return cam["res"][0] / 2 + cam["f"] * (d @ np.array(cam["right"])) / zz, cam["res"][1] / 2 - cam["f"] * (d @ np.array(cam["up"])) / zz, z


def coc(cam, z):
    """Diameter in pixels of the disc a point at depth z is spread over."""
    if not cam.get("fstop"):
        return 0.0 * np.asarray(z, float)
    f, s = cam["mm"] / 1000.0, cam["focus"]
    return f / cam["fstop"] * f / (s - f) * np.abs(z - s) / np.maximum(z, 1e-3) * cam["f"] / f


def disc_blur(a, d):
    """Spread a small picture (h, w) or (h, w, c) over a disc of diameter d pixels."""
    if d < 0.6:
        return a
    n = int(math.ceil(d / 2 + 1))
    y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32)
    k = np.clip(d / 2 + 0.5 - np.hypot(x, y), 0, 1)
    k /= k.sum()
    if cv2 is not None:
        return cv2.filter2D(a, -1, k, borderType=cv2.BORDER_CONSTANT)
    h, w = a.shape[:2]
    H, W = h + 2 * n, w + 2 * n
    b = a.reshape(h, w, -1)
    K = np.fft.rfft2(k, (H, W))[..., None]
    q = np.fft.irfft2(np.fft.rfft2(b, (H, W), axes=(0, 1)) * K, (H, W), axes=(0, 1))[n:n + h, n:n + w]
    return q.reshape(a.shape).astype(np.float32)


def wander(t, rate, seed):
    """Smooth noise of time, about -1..1."""
    return float(1.6 * noise(np.array([t * rate]), np.array([seed * 7.31]), 900 + seed)[0])


def _window(res, x0, x1, y0, y1):
    """A box of pixels cut to the picture: slices and pixel centres; None when it lies outside."""
    a, b, c, d = int(math.floor(x0)), int(math.ceil(x1)) + 1, int(math.floor(y0)), int(math.ceil(y1)) + 1
    a0, b0, c0, d0 = max(a, 0), min(b, res[0]), max(c, 0), min(d, res[1])
    return None if a0 >= b0 or c0 >= d0 else (a0, b0, c0, d0)


def cover(cam, item):
    """How much of the matte's pane each pixel would see if nothing stood in front of it: its outline, spread by the lens."""
    x, y, z = project(cam, item["pane"])
    c = float(coc(cam, z.mean()))
    p = c / 2 + 2
    w = _window(cam["res"], x.min() - p, x.max() + p, y.min() - p, y.max() + p)
    if w is None:
        return None
    a, b, c0, d = w
    S = 3
    gx, gy = np.meshgrid(a + (np.arange((b - a) * S) + 0.5) / S, c0 + (np.arange((d - c0) * S) + 0.5) / S)
    inn = np.ones(gx.shape, bool)
    area = sum(x[i] * y[(i + 1) % 4] - x[(i + 1) % 4] * y[i] for i in range(4))
    for i in range(4):
        j = (i + 1) % 4
        inn &= ((x[j] - x[i]) * (gy - y[i]) - (y[j] - y[i]) * (gx - x[i])) * np.sign(area) >= 0
    m = inn.reshape(d - c0, S, b - a, S).mean((1, 3)).astype(np.float32)
    return w, disc_blur(m, c), c


def seen(cam, item, layers):
    """The share of a moving thing that the camera sees at each pixel of its box (1: nothing in front)."""
    m = layers.get("m_" + item["name"])
    q = cover(cam, item)
    if m is None or q is None:
        return None
    (a, b, c, d), cov, r = q
    share = layers.get("s_" + item["name"])                        # a camera on its way (romania_table_move) has worked it out already
    s = (np.clip(m[c:d, a:b, 2] / np.maximum(cov, 0.04), 0, 1) if share is None else share[c:d, a:b]) * smooth((cov - 0.02) / 0.06)
    return (a, b, c, d), s.astype(np.float32), r


# ---------------------------------------------------------------- a candle's flame
def flame_now(item, t):
    """A flame in a quiet room at the time t. Its rhythm wanders, so that it never comes round again and no two candles keep step; now and then the air
    moves a little. Its light rises and falls with it by three to five in a hundred."""
    s = item["seed"]
    p = 2 * math.pi * (t / 4.1 + 0.381 * s) + 1.1 * wander(t, 0.33, s)
    air = 0.05 + 0.20 * max(0.0, wander(t, 0.23, s + 60)) ** 2
    high = 1 + 0.036 * math.sin(3 * p) + 0.020 * math.cos(5 * p) + air * 0.060 * math.sin(5 * p) + 0.030 * wander(t, 0.5, s + 10)
    strength = 1 + 0.022 * math.sin(4 * p) + air * 0.080 * math.sin(6 * p)
    up = 0.0
    for much, begins, lasts in item.get("lift", ()):               # the one thing that happens in a shot: it draws itself up, a little quicker than it sinks back
        q = (t - begins) / lasts
        if 0 < q < 1:
            up += much * math.sin(math.pi * q ** 0.80) ** 2
    high, strength = high * (1 + up), strength * (1 + 0.20 * up)
    return dict(phase=p, draft=air, high=high, strength=strength, sway=0.060 * wander(t, 0.42, s + 20) + 0.26 * air * wander(t, 1.1, s + 30), gives=1 + 0.40 * (high - 1) + 0.80 * (strength - 1))


def flame_state(item, t):
    """How this flame stands at the time t: its height, its lean, how much light it gives (1 = at rest)."""
    f = flame_now(item, t)
    return f["high"], f["sway"], f["gives"]


def flame(cam, item, layers, t, out, bright=1.0):
    """Draw one flame: a hollow cone of glowing soot seen from the side. Dark round the wick, blue and nearly clear at the foot, gold where
    we look through the most of it, orange at the thin rim and the tip."""
    q = seen(cam, item, layers)
    if q is None:
        return
    (a, b, c, d), see, r = q
    x0, y0, z = (float(v[0]) for v in project(cam, item["at"]))
    px = cam["f"] / z
    high, sway, gives = flame_state(item, t)
    h, R = item["size"] * 0.0315 * high, item["size"] * 0.0050 * (1.0 + 0.25 * (1 - high))
    tilt = math.cos(math.asin(np.clip(cam["fwd"][2], -1, 1)))
    S = max(1, int(math.ceil(5 / max(0.5, 2 * R * px)))) if r < 4 else 1
    S = min(S, 6)
    gx, gy = np.meshgrid(a + (np.arange((b - a) * S) + 0.5) / S, c + (np.arange((d - c) * S) + 0.5) / S)
    if body is not None:
        one = item["size"] * 0.0315 / 1.11                         # metres in one unit of the flame
        I = body.look((gx - x0) / px / one, ((y0 - gy) / px + 0.0018) / one, cam, flame_now(item, t), item.get("lean", (0.0, 0.0)))
        I = np.array((1.30, 1.08, 0.74), np.float32) * I.reshape(d - c, S, b - a, S, 3).mean((1, 3)).astype(np.float32)
        out[c:d, a:b] += disc_blur(I, r) * see[..., None] * bright
        return
    Z = (y0 - gy) / px / tilt + 0.0018
    T = Z / h
    tc = np.clip(T, 0, 1)
    lean = item.get("lean", (0.0, 0.0))
    side = float(np.array(cam["right"])[:2] @ np.array(lean))
    X = (gx - x0) / px - h * (side * tc ** 1.7 + sway * tc ** 1.9 + 0.012 * np.sin(2 * math.pi * (1.15 * tc - 7.5 * t)) * tc ** 2)
    f = np.sin(math.pi * np.clip(tc, 0, 1) ** 0.60) ** 0.86 * (1 - 0.34 * tc)
    ro = R * f / 0.80 + 1e-6
    ri = ro * 0.74 * np.clip(1 - (tc / 0.46) ** 1.5, 0, 1)
    on = (T > 0) & (T < 1)
    full = np.sqrt(np.clip(ro ** 2 - X ** 2, 0, None))
    hole = np.sqrt(np.clip(ri ** 2 - X ** 2, 0, None))
    deep = np.clip(full / R, 0, 1)
    e = smooth((tc - 0.10) / 0.34) * (1 - 0.45 * smooth((tc - 0.68) / 0.32))
    L = (full - 0.90 * hole) / R * e * on
    hot = smooth((deep - 0.10) / 0.60)[..., None]
    col = np.array((1.0, 0.255, 0.026)) * (1 - hot) + np.array((1.0, 0.520, 0.150)) * hot
    I = 7.6 * L[..., None] * col
    rim = np.exp(-((np.abs(X) - 0.90 * ro) / (0.20 * R)) ** 2) * on
    blue = smooth(tc / 0.05) * (1 - smooth((tc - 0.10) / 0.20))
    I = I + (blue * (0.55 * rim + 0.12 * deep * on))[..., None] * np.array((0.050, 0.150, 1.0))
    I = I.reshape(d - c, S, b - a, S, 3).mean((1, 3)).astype(np.float32)
    out[c:d, a:b] += disc_blur(I, r) * see[..., None] * bright * gives


# ---------------------------------------------------------------- snow
def snow(cam, item, layers, t, out, bright=1.0):
    """Big slow flakes in the dark outside a window. The near ones catch the gold of the room, the far ones only the blue; each is as soft as
    the lens makes it and as long as the shutter."""
    m = layers.get("m_" + item["name"])
    if m is None:
        return
    rng = np.random.default_rng(item["seed"])
    n = item["count"]
    (xa, xb), (ya, yb), (za, zb) = item["box"]
    u = rng.random((n, 8))
    y = ya + (yb - ya) * u[:, 1] ** 1.25
    v = (0.44 + 0.36 * u[:, 3]) * item.get("speed", 0.70)
    lean = item.get("lean", 0.30) * (1 + 0.5 * (u[:, 7] - 0.5))       # how far the wind carries each of them
    P = np.stack([xa + (xb - xa) * np.mod(u[:, 0] + lean * v * t / (xb - xa), 1.0), y, za + np.mod((zb - za) * u[:, 2] - v * t, zb - za)], 1)
    ph = 6.28 * u[:, 4]
    w = 1.3 + 1.6 * u[:, 5]
    P[:, 0] += 0.055 * np.sin(w * t + ph)
    P[:, 1] += 0.040 * np.cos(0.8 * w * t + 2 * ph)
    vx = lean * v + 0.055 * w * np.cos(w * t + ph)
    x, yy, z = project(cam, P)
    D = (0.0032 + 0.0058 * u[:, 6] ** 2.2) * item.get("size", 1.0) * cam["f"] / np.maximum(z, 0.1)
    c = coc(cam, z)
    wide = np.sqrt(D ** 2 + c ** 2 + 0.7 ** 2)
    shut = SHUTTER * item.get("streak", 0.45)                      # with the full shutter each flake was a little rod
    wide = wide * 1.35                                             # and with a hard edge a pill: its light runs out softly
    sx, sy = vx * shut * cam["f"] / np.maximum(z, 0.1), v * shut * cam["f"] / np.maximum(z, 0.1)
    L = np.hypot(sx, sy)
    A = np.minimum(1.0, 0.785 * D ** 2 / (0.785 * wide ** 2 + wide * L))
    near = (1.0 / (1.0 + ((y - item["glass"]) / 0.75) ** 2))[:, None]
    col = np.array(item["far"]) * (0.65 + 0.5 * u[:, 7:8]) + np.array(item["warm"]) * near
    W, H = cam["res"]
    ok = (z > 0.1) & (x > -40) & (x < W + 40) & (yy > -40) & (yy < H + 40)
    add = np.zeros_like(out)
    for i in np.nonzero(ok)[0]:
        p = wide[i] / 2 + 1
        q = _window((W, H), x[i] - abs(sx[i]) / 2 - p, x[i] + abs(sx[i]) / 2 + p, yy[i] - sy[i] / 2 - p, yy[i] + sy[i] / 2 + p)
        if q is None:
            continue
        a, b, c0, d = q
        vis = m[c0:d, a:b, 2]
        if vis.max() < 0.02:
            continue
        gx = np.arange(a, b, dtype=np.float32)[None] + 0.5 - x[i]
        gy = np.arange(c0, d, dtype=np.float32)[:, None] + 0.5 - yy[i]
        s = np.clip((gx * -sx[i] + gy * sy[i]) / (L[i] ** 2 + 1e-6), -0.5, 0.5)
        r = np.hypot(gx + s * sx[i], gy - s * sy[i])
        e = np.clip((wide[i] / 2 + 0.5 - r) / (0.55 * wide[i] / 2 + 0.5), 0, 1)
        add[c0:d, a:b] += (e * e * (3 - 2 * e) * A[i] * 1.55)[..., None] * col[i]
    out += add * m[..., 2:3] * bright


# ---------------------------------------------------------------- steam and smoke
def _tile(seed, n=256, fine=5):
    """A picture of soft noise that joins at all its edges; `fine` octaves of detail."""
    y, x = np.mgrid[0:n, 0:n] / n
    a = [fractal(x * 4 + 9 * seed + 4 * i, y * 4 + 4 * j, 700 + seed, fine, 0.55) for i, j in ((0, 0), (-1, 0), (0, -1), (-1, -1))]
    u, v = smooth(x), smooth(y)
    return ((a[0] * (1 - u) + a[1] * u) * (1 - v) + (a[2] * (1 - u) + a[3] * u) * v).astype(np.float32)


_TILES = {}


def _look(seed, u, v, fine=5):
    """Read a tile at u, v (any numbers)."""
    if (seed, fine) not in _TILES:
        _TILES[seed, fine] = _tile(seed, fine=fine)
    T = _TILES[seed, fine]
    n = T.shape[0]
    x, y = np.mod(u, 1.0) * n, np.mod(v, 1.0) * n
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    i, j, i1, j1 = i % n, j % n, (i + 1) % n, (j + 1) % n
    return (T[j, i] * (1 - fx) + T[j, i1] * fx) * (1 - fy) + (T[j1, i] * (1 - fx) + T[j1, i1] * fx) * fy


def _pane_uv(cam, item, a, b, c, d):
    """Pane coordinates (0..1 across, 0..1 up) of the pixels of a box; the pane is upright and faces the camera."""
    x, y, _ = project(cam, item["pane"])                           # foot left, foot right, top right, top left
    gx, gy = np.meshgrid(np.arange(a, b) + 0.5, np.arange(c, d) + 0.5)
    v = (y[0] - gy) / (y[0] - y[3])
    l, r = x[0] + (x[3] - x[0]) * v, x[1] + (x[2] - x[1]) * v
    return (gx - l) / (r - l), v


def steam(cam, item, layers, t, out, bright=1.0):
    """Warm damp air: thin sheets that roll up at their edges, rise, widen, grow soft and are gone."""
    q = seen(cam, item, layers)
    if q is None:
        return
    (a, b, c, d), see, r = q
    u, v = _pane_uv(cam, item, a, b, c, d)
    s, up = item["seed"], item.get("speed", 0.16) * t / item["high"]
    wide = item.get("foot", 0.30) + (1 - item.get("foot", 0.30)) * np.clip(v, 0, 1) ** 0.8
    x = (u - 0.5 - 0.10 * np.sin(2.2 * v + 0.35 * t + s) * v) / wide
    k = item.get("fine", 1.0)
    wx = _look(s, 0.42 * k * x + 0.1, 0.42 * v - 0.50 * up)
    wy = _look(s + 1, 0.42 * k * x + 0.6, 0.42 * v - 0.44 * up)
    n = _look(s + 2, 0.50 * k * x + 0.42 * wx + 0.013 * t, 0.30 * v - 0.36 * up + 0.34 * wy)
    fold = np.exp(-(np.abs(n) / 0.085) ** 1.15) * 0.85 + 0.35 * smooth((n + 0.05) / 0.35)
    gate = 0.72 + 0.42 * _look(s + 3, 0.03 * x + 0.2, 0.13 * v - 0.16 * up)
    env = smooth((0.5 - np.abs(x)) / 0.42) * smooth(v / 0.10) * (1 - smooth((v - 0.12) / 0.82)) ** 1.3
    I = (fold * env * np.clip(gate, 0, 1.3) * item["strength"] * bright)[..., None] * np.array(item["colour"])
    # a sheet's edge is a fine line only where it leaves the cup; higher up it has spread, and a line there is a drawing of steam
    I = I.astype(np.float32)
    px = (b - a) / max(float(np.ptp(u)), 1e-3)                     # the pane in pixels
    high = smooth((v - 0.06) / 0.22)[..., None].astype(np.float32)
    side = smooth((np.abs(x) - 0.14) / 0.20)[..., None].astype(np.float32) * smooth((v - 0.03) / 0.12)[..., None].astype(np.float32)
    far = np.maximum(high, side)
    soft = disc_blur(disc_blur(I, r + 0.085 * px), r + 0.055 * px)
    out[c:d, a:b] += (disc_blur(I, r + 0.016 * px) * (1 - far) + soft * far) * see[..., None]


def smoke(cam, item, layers, t, out, bright=1.0):
    """The thread from a cigarette nobody is holding: one line for a hand's breadth, then it wavers, folds over and comes apart."""
    q = seen(cam, item, layers)
    if q is None:
        return
    (a, b, c, d), see, r = q
    try:
        import romania_table_smoke as ribbon
    except ImportError:                                            # without numba: a drawn thread
        ribbon = None
    if ribbon is not None:
        try:
            D = ribbon.thickness(cam, project, coc, item, t, out.shape[:2])
        except Exception as x:                                     # a picture is never lost for a thread of smoke
            print("SMOKE drawn the old way:", repr(x), flush=True)
            ribbon = None
    if ribbon is not None:
        if see.min() < 0.999 and layers.get("s_" + item["name"]) is None:       # something may stand before it
            M_ = np.zeros(out.shape[:2], np.float32)
            M_[c:d, a:b] = see
            D = D * M_
        I = 1 - np.exp(-0.80 * D)
        out += (I * item["strength"] * 1.27 * bright)[..., None].astype(np.float32) * np.array(item["colour"], np.float32)
        return
    u, v = _pane_uv(cam, item, a, b, c, d)
    s, up = item["seed"], item.get("speed", 0.20) * t / item["high"]
    vv = v[:, :1]
    one = np.ones_like(vv)
    dv = np.minimum(np.gradient(vv[:, 0]), -1e-6)[:, None]         # v falls from row to row
    I = np.zeros(u.shape)
    for i, (amp, w0, a0) in enumerate(((0.20, 0.0060, 1.0), (0.24, 0.0045, 0.70), (0.27, 0.0050, 0.45))):
        loose = smooth((vv - 0.12 - 0.03 * i) / 0.60)
        roll = smooth((vv - 0.22 - 0.03 * i) / 0.35)
        cx = (0.5 + 0.06 * vv * math.sin(0.5 * t + s) + loose * amp * 1.7 * _look(s + 7 * i, 0.37 * one + 0.11 * i, 0.30 * vv - 0.33 * up, 2)
              + roll * amp * 0.95 * _look(s + 5 + 7 * i, 0.21 * one + 0.2 * i, 0.85 * vv - 0.94 * up, 2))
        slope = np.gradient(cx[:, 0])[:, None] / dv
        w = w0 + 0.034 * np.clip(vv - 0.08, 0, 1) ** 1.35
        across = (u - cx) / np.sqrt(1 + (0.45 * slope) ** 2)       # a thread that leans is no thicker than one that stands
        line = np.exp(-(across / w) ** 2) + 0.28 * np.exp(-((across - 1.6 * w * np.tanh(3.0 * slope)) / (2.6 * w)) ** 2) * roll
        I += a0 * line * (w0 / w) ** 0.80 * (1 + 0.5 * np.clip(np.abs(slope), 0, 1.0)) * (1 if i == 0 else smooth((vv - 0.13 - 0.03 * i) / 0.2))
    env = smooth(v / 0.012) * (1 - smooth((v - 0.30) / 0.66))
    I = (I * env * item["strength"] * bright)[..., None] * np.array(item["colour"])
    out[c:d, a:b] += disc_blur(I.astype(np.float32), r) * see[..., None]


def thread(cam, item, layers, t, out, bright=1.0):
    """A loose end of wool that hangs from a hem and is hardly ever still. It has the colour and the light of the wool just above it."""
    s = np.linspace(0, 1, 40)
    k, long = item["seed"], item.get("long", 0.028)
    a = item.get("moves", 0.0042) * (math.sin(2 * math.pi * t / 3.9 + k) + 0.45 * math.sin(2 * math.pi * t / 1.7 + 2.0 * k))
    P = np.array(item["at"], float) + np.stack([0.0035 * np.sin(3.4 * s + 0.6) - 0.0020 + a * s ** 1.7, 0.0020 * np.sin(5.0 * s) + 0.4 * a * s ** 1.7, -long * s * (1 - 0.06 * s)], 1)
    x, y, z = project(cam, P)
    r, px = float(coc(cam, z.mean())) / 2, cam["f"] / float(z.mean())
    half, soft = 0.00052 * px, 0.65 + 0.9 * r
    w = _window(cam["res"], x.min() - half - 3 * soft - 2, x.max() + half + 3 * soft + 2, y.min() - 4, y.max() + half + 3 * soft + 2)
    if w is None:
        return
    a0, b0, c0, d0 = w
    gx, gy = np.meshgrid(np.arange(a0, b0) + 0.5, np.arange(c0, d0) + 0.5)
    d = np.full(gx.shape, 1e9)
    n = np.zeros(gx.shape, int)
    for i in range(len(x)):
        q = (gx - x[i]) ** 2 + (gy - y[i]) ** 2
        n, d = np.where(q < d, i, n), np.minimum(d, q)
    d = np.sqrt(d)
    al = np.clip(0.5 + (half - d) / (2 * soft), 0, 1) * min(1.0, half / 0.5)
    yy, xx = int(y[0]) - int(0.006 * px), int(x[0])
    m = max(2, int(0.004 * px))
    wool = out[max(0, yy - m):max(1, yy + m), max(0, xx - m):max(1, xx + m)]
    if not wool.size:
        return
    c = wool.reshape(-1, 3).mean(0)
    c = (0.65 * c + 0.35 * c.mean()) * (1.05 + 0.18 * np.sin(n * 1.9))[..., None]      # two strands turned round each other
    al = (al * np.clip(bright, 0, 1))[..., None].astype(np.float32)
    out[c0:d0, a0:b0] = out[c0:d0, a0:b0] * (1 - al) + c.astype(np.float32) * al


SCREENS: dict = {}


def screen(cam, item, layers, t, out, bright=1.0):
    """What a telephone shows, laid onto its glass and seen through the camera's own lens: the empty lock screen going over into the one with the card
    (item["card"]: 0..1). The graphics helper makes both (gfx/chat/lock_files.js). Its light comes on top of what the glass mirrors, as it does."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "gfx", "phone")
    pair = [os.path.join(here, n) for n in ("lock_empty.png", "lock_card.png")]
    if cv2 is None or not all(os.path.exists(p) for p in pair):
        print("SCREEN: no picture for the telephone, it stays dark", flush=True)
        return
    x, y, z = project(cam, item["corners"])
    c = float(coc(cam, z.mean()))
    w = _window(cam["res"], x.min() - c - 3, x.max() + c + 3, y.min() - c - 3, y.max() + c + 3)
    if w is None:
        return
    a, b, c0, d = w
    S = 4                                                          # worked out four times as fine, then brought together: no steps along its edge
    edge = lambda i, j: S * max(40, 20 * round(math.dist((x[i], y[i]), (x[j], y[j])) / 20 + 0.5))
    size = (max(edge(0, 1), edge(3, 2)), max(edge(0, 3), edge(1, 2)))
    for path in pair:
        key = (path, size)
        if key in SCREENS:
            continue
        im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        al = im[..., 3:4].astype(np.float32) / 255 if im.shape[2] == 4 else np.ones((*im.shape[:2], 1), np.float32)
        s = im[..., 2::-1].astype(np.float32) / 255
        s = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4) * al
        SCREENS[key] = cv2.resize(s, (min(size[0], s.shape[1]), min(size[1], s.shape[0])), interpolation=cv2.INTER_AREA).astype(np.float32)
    card = float(np.clip(item.get("card", 1.0), 0, 1))
    s = SCREENS[pair[0], key[1]] * np.float32(1 - card) + SCREENS[pair[1], key[1]] * np.float32(card)
    h, n = s.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (n, 0), (n, h), (0, h)]), np.float32([((p - a) * S, (q - c0) * S) for p, q in zip(x, y)]))
    im = cv2.warpPerspective(s, M, ((b - a) * S, (d - c0) * S), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    im = cv2.resize(im, (b - a, d - c0), interpolation=cv2.INTER_AREA)
    out[c0:d, a:b] += disc_blur(im, c) * np.float32(item.get("tint", (1.0, 1.0, 1.0))) * np.float32(item["strength"] * bright)


DRAW = {"flame": flame, "snow": snow, "steam": steam, "smoke": smoke, "thread": thread, "screen": screen}


def add(lin, layers, meta, gains, t=0.0):
    """Everything that moves, into the picture `lin` (scene linear), at the time t. A thing's gain is gains["<name>"] (1 when not given)."""
    for item in meta.get("alive", []):
        g = gains.get(item["name"], 1.0)
        if g:
            DRAW[item["kind"]](meta["cam"], item, layers, t, lin, float(g))
    return lin


def gain_of(gains, n, d=1.0):
    """The gain of a light group; "candle_her_2" listens to "candle_her" as long as it has none of its own."""
    if n in gains:
        return gains[n]
    return gains.get(n[:-2], d) if n[-2:] in ("_1", "_2", "_3") else d


def breath(meta, t):
    """{light group: factor} at the time t: each candle's own light rises and falls with its flame. A candle has two lamps side by side (<light> and
    <light>_2, romania_table_ware.candle): the one the flame leans to is the stronger, and every shadow on the table moves with it."""
    out = {}
    for item in meta.get("alive", []):
        if item["kind"] == "flame" and item.get("light"):
            _, sway, gives = flame_state(item, t)
            a = float(np.clip(7.0 * sway, -0.9, 0.9)) if item.get("pair") else 0.0
            out.setdefault(item["light"], []).append(gives * (1 + a))
            out.setdefault(item["light"] + "_2", []).append(gives * (1 - a))
    return {n: float(np.mean(v)) for n, v in out.items()}
