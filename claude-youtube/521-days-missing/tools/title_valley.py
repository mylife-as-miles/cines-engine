"""The picture behind the film's title (v2-01-11): a valley seen from the air while one night falls, 180 frames at 24 a second.
It starts far out of focus (the orange phone of the cut before becomes an orange disc, then a point in a town), the afterglow
goes, the lamps come on by chance, and the one orange light goes out. No words in it: they are laid on by the edit.

    <graphics python> tools/title_valley.py                          out/title/valley.mp4, the light out at frame 81
    <graphics python> tools/title_valley.py --out 82                 the same with the light going out at frame 82
    <graphics python> tools/title_valley.py --stills 0,24,80 <dir>   single graded frames to look at

It needs the light layers of scenes/stages/lake_town_title.py (one Blender render, kept in out/title/); if they are missing it
renders them first, with BPY=<bpy python> in the environment. Everything is mixed in linear light, developed through Blender's
AgX (a table the stage writes), the orange laid on in its own ramp (scenes/stages/light_layers.py) and graded as every picture
of the film is (GRADE of scenes/shoot.py). Seeds are fixed: the same command gives the same picture.
"""
import json
import multiprocessing as mp
import os
import re
import subprocess
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W, H, N, FPS = 1920, 1080, 180, 24
argv = sys.argv[1:]
opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d  # noqa: E731
LAYERS = os.path.abspath(opt("--layers", os.path.join(ROOT, "out", "title", "valley_layers.npz")))
TO = os.path.abspath(opt("--to", os.path.join(ROOT, "out", "title", "valley.mp4")))
OUT_AT = int(opt("--out", 81))              # the first frame of the orange light going out
FOCUS_BY = 22                               # the frame at which the picture is sharp
BOKEH = 45.0                                # the disc's radius at frame 0, pixels
CROP = (0.909, 0.960)                       # how much of the plate is seen, first and last frame: the slow pull-back
MID = (0.5, 0.503)                          # the point of the plate the camera holds
MID_0 = 0.5455                              # where it looks at frame 0, a little lower: the orange disc stands nearer to the phone of the cut before

# ---------------------------------------------------------------- the night's times. Sky colours as they should be on the screen (0..255, before the grade)
KNOTS = (0.0, 4.0, 9.0, 16.0, 26.0, 48.0)   # height above the horizon, degrees
SKY = {0: ((140, 118, 147), (128, 112, 148), (107, 104, 146), (85, 91, 135), (68, 77, 123), (54, 64, 110)),
       26: ((130, 112, 144), (120, 108, 145), (101, 100, 143), (80, 87, 132), (64, 74, 120), (52, 63, 108)),
       52: ((114, 104, 141), (106, 101, 142), (91, 94, 139), (74, 83, 129), (60, 71, 118), (50, 61, 107)),
       78: ((98, 98, 141), (93, 96, 141), (82, 90, 137), (68, 80, 127), (57, 68, 117), (48, 59, 107)),
       104: ((86, 95, 141), (84, 94, 140), (75, 87, 134), (63, 76, 125), (54, 66, 115), (47, 59, 107)),
       130: ((83, 94, 141), (80, 91, 139), (71, 83, 132), (60, 73, 122), (51, 63, 112), (46, 58, 106))}
GLOW = {0: (216, 160, 160), 26: (200, 148, 156), 52: (170, 129, 150), 78: (133, 111, 145), 104: (99, 98, 141), 130: (83, 94, 141)}    # low in the gap
GLOW_W = {0: (32.0, 6.0), 52: (25.0, 4.8), 104: (18.0, 4.0), 130: (16.0, 4.0)}       # its width and height, degrees
# what the sky, the afterglow and the moon give the ground
TOP = {0: (38, 46, 88), 26: (32, 39, 77), 52: (25, 31, 65), 78: (18, 23.5, 53), 104: (13, 18, 44), 130: (11, 16, 40)}
WEST = {0: (2.4, 1.5, 2.1), 26: (1.95, 1.26, 1.85), 52: (1.35, 0.92, 1.45), 78: (0.72, 0.56, 0.98), 104: (0.28, 0.27, 0.53), 130: (0.12, 0.15, 0.34)}
MOON = {0: (0.0, 0.0, 0.0), 44: (0.14, 0.155, 0.29), 78: (0.44, 0.49, 0.92), 104: (0.74, 0.83, 1.52), 130: (0.86, 0.96, 1.76)}
ON = (-20, 7, 21, 35, 49, 63, 78, 93)       # when each group of the town's lights comes on (its lamps within 7 frames round it)
TOWN = 9.0                                  # the town's lamps on the ground and walls
CLOUD = 0.78                                # how much the thickest cloud hides
SPILL = 14.0                                # the orange light on the ground and walls round it
CORE = 1.9                                  # and their own points of light

AMBER = ((0.0, (0.0, 0.0, 0.0)), (0.12, (0.130, 0.046, 0.010)), (0.35, (0.420, 0.168, 0.030)), (0.62, (0.780, 0.355, 0.065)),
         (0.82, (0.970, 0.465, 0.095)), (0.93, (1.0, 0.535, 0.140)), (1.0, (1.0, 0.640, 0.240)))
GOLD, STREET = np.array((1.0, 0.64, 0.30), np.float32), np.array((1.0, 0.70, 0.38), np.float32)
LUM = np.array((0.2126, 0.7152, 0.0722), np.float32)
D = {}                                      # everything a frame needs, made once (setup), shared by the workers


def ease(a, b, t):
    s = np.clip((t - a) / (b - a), 0.0, 1.0)
    return s * s * (3 - 2 * s)


def keyed(table, t):
    k = sorted(table)
    v = np.array([table[q] for q in k], float)
    return np.array([np.interp(t, k, c) for c in v.reshape(len(k), -1).T]).reshape(v.shape[1:])


# ---------------------------------------------------------------- developing
def agx(lin):
    """Scene linear -> the screen, through the table of Blender's AgX (65 a side, over log2)."""
    T = D["agx"]
    n = T.shape[0]
    s = (np.log2(np.maximum(lin, 0.0) + 2.0 ** -12) + 12.0) * ((n - 1) / 19.0)
    np.clip(s, 0.0, n - 1.001, out=s)
    i = s.astype(np.int32)
    f = (s - i).astype(np.float32)
    flat = T.reshape(-1, 3)
    at = (i[..., 0] * n + i[..., 1]) * n + i[..., 2]
    fr, fg, fb = f[..., 0:1], f[..., 1:2], f[..., 2:3]

    def row(o):
        a = flat[at + o]
        return a + (flat[at + o + 1] - a) * fb
    a = row(0)
    a += (row(n) - a) * fg
    b = row(n * n)
    b += (row(n * n + n) - b) * fg
    return a + (b - a) * fr


def undo(screen):
    """The linear light that AgX shows as this screen colour (0..255)."""
    goal = np.asarray(screen, float).reshape(-1, 3) / 255.0
    x = np.log(np.maximum(goal, 1e-3) ** 2.2 * 0.5 + 1e-4)
    for _ in range(60):
        y = agx(np.exp(x).astype(np.float32)).astype(float)
        J = np.stack([(agx(np.exp(x + 0.02 * np.eye(3)[k]).astype(np.float32)) - y) / 0.02 for k in range(3)], -1)
        J = J + np.eye(3) * 1e-4
        x = x + np.clip(np.linalg.solve(J, (goal - y)[..., None])[..., 0], -0.5, 0.5) * 0.7
    return np.exp(x).reshape(np.shape(screen))


def blur(a, s):
    """A Gaussian, made on a smaller copy when it is wide."""
    k = max(1, int(s // 3))
    if k == 1:
        return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)
    h, w = a.shape[:2]
    q = cv2.resize(a, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / k, borderType=cv2.BORDER_REFLECT), (w, h), interpolation=cv2.INTER_LINEAR)


def disc(r):
    n = int(np.ceil(r)) + 1
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    d = np.hypot(x, y)
    k = np.clip(r + 0.5 - d, 0, 1) * (0.88 + 0.24 * (d / max(r, 1.0)) ** 4)
    return (k / k.sum()).astype(np.float32)


# ---------------------------------------------------------------- the sky
def fractal(n, seed, slope, stretch=1.0, turn=0.0):
    """A cloud field that repeats without a seam: noise with a falling spectrum, drawn out along one direction."""
    rs = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None, :]
    c, s = np.cos(turn), np.sin(turn)
    k = np.hypot((f[0] * c + f[1] * s) * stretch, -f[0] * s + f[1] * c) * n
    amp = np.where(k > 0, 1.0 / np.maximum(k, 1.6) ** slope, 0.0)
    q = np.fft.irfft2(np.fft.rfft2(rs.standard_normal((n, n))) * amp, s=(n, n))
    return ((q - q.mean()) / q.std()).astype(np.float32)


def sky_prepare():
    D["sky_lin"] = {k: undo(v) for k, v in SKY.items()}
    D["glow_lin"] = {k: undo(v) for k, v in GLOW.items()}
    A, B = fractal(1024, 5, 1.75, 2.6, 0.5), fractal(1024, 9, 1.45, 2.0, 0.35)

    def pyramid(a):
        out = [a]
        while out[-1].shape[0] > 32:
            out.append(cv2.resize(out[-1], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
        return out
    D["clouds"] = pyramid(A), pyramid(B)
    rs = np.random.default_rng(12)
    n = 620
    # a cap of sky round the west: where each star stands at frame 0 and how bright it is (few bright ones)
    D["stars"] = dict(u=rs.uniform(-1.35, 1.35, n), v=rs.uniform(0.02, 1.0, n) ** 0.8, m=0.10 + 0.9 * rs.uniform(0, 1, n) ** 7, warm=rs.uniform(0, 1, n), ph=rs.uniform(0, 6.28, n))


def sky_colour(t, el, az, glow=1.0):
    """Linear light of the clear sky at height el and azimuth az from the west (degrees; arrays of one shape)."""
    ks = sorted(SKY)
    i = min(max(int(np.searchsorted(ks, t, side="right")) - 1, 0), len(ks) - 2)
    f = float(np.clip((t - ks[i]) / (ks[i + 1] - ks[i]), 0, 1))
    tab = np.log(D["sky_lin"][ks[i]]) * (1 - f) + np.log(D["sky_lin"][ks[i + 1]]) * f
    fine = np.linspace(0, KNOTS[-1], 200)
    win = np.hanning(27)[1:-1]
    smooth = np.stack([np.convolve(np.pad(np.interp(fine, KNOTS, tab[:, c]), 12, mode="edge"), win / win.sum(), mode="valid") for c in range(3)], -1)
    x = np.clip(el / KNOTS[-1], 0, 1) * 199
    j = np.minimum(x.astype(np.int32), 198)
    q = (x - j)[..., None].astype(np.float32)
    E = np.exp(smooth).astype(np.float32)
    col = E[j] * (1 - q) + E[j + 1] * q
    g = keyed(D["glow_lin"], t)
    w, h = keyed(GLOW_W, t)
    a = np.exp(-(az / w) ** 2 - (np.maximum(el, 0) / h) ** 1.35)[..., None].astype(np.float32) * glow
    return col * (1 - a) + g.astype(np.float32) * a


def sample(pyr, x, y, foot):
    """The cloud field at x, y (in tiles), read from the level that suits the footprint (texels a pixel)."""
    lev = np.clip(np.log2(np.maximum(foot, 1.0)), 0, len(pyr) - 1.001)
    out = np.zeros_like(x, np.float32)
    for k, a in enumerate(pyr):
        wt = np.clip(1.0 - np.abs(lev - k), 0, 1).astype(np.float32)
        if not wt.any():
            continue
        n = a.shape[0]
        pad = cv2.copyMakeBorder(a, 0, 2, 0, 2, cv2.BORDER_WRAP)
        out += wt * cv2.remap(pad, (np.mod(x, 1.0) * n).astype(np.float32), (np.mod(y, 1.0) * n).astype(np.float32), cv2.INTER_LINEAR)
    return out


def sky_picture(t, view):
    """The sky of frame t, its thin clouds and its stars, at the frame's own size (rows down to a little under the horizon)."""
    u, v, rows = view["u"], view["v"], view["rows"]
    el = np.degrees(np.arctan2(v, np.sqrt(1 + u * u)))
    az = np.degrees(np.arctan(u))
    col = sky_colour(t, el, az)
    vv = np.maximum(v, 0.035)
    px, py = 1.0 / vv, u / vv
    foot = view["step"] / vv ** 1.5 * 1024 / 9.0
    a = sample(D["clouds"][0], (px + 0.0105 * t) / 9.0, (py - 0.0150 * t) / 9.0, foot)
    b = sample(D["clouds"][1], (px + 0.0135 * t) / 5.6 + 0.3, (py - 0.0115 * t) / 5.6 + 0.1, foot * 1.6)
    g = 0.80 * a + 0.60 * b
    c = np.clip((g - 0.15) / 2.1, 0, 1)
    c = (c * c * (3 - 2 * c)) * CLOUD * ease(0.5, 5.0, el) * (1 - 0.42 * ease(9.0, 19.0, el))       # thinner where the words stand
    under = sky_colour(t, el * 0.40 + 2.0, az * 0.8, 0.45)
    c = c[..., None].astype(np.float32)
    col = col * (1 - c) + (under * 0.94) * c
    # stars: west of us they sink to the right
    st = D["stars"]
    up = float(ease(46, 126, t))
    if up > 0:
        th = np.radians(0.020 * t)
        us, vs = st["u"] + th * (0.80 + 0.6 * st["v"]), st["v"] - th * (0.70 - 0.3 * st["u"])
        x, y = view["to_px"](us, vs)
        e = np.degrees(np.arctan2(vs, np.sqrt(1 + us * us)))
        for i in np.nonzero((x > 3) & (x < W - 4) & (y > 3) & (y < rows - 4))[0]:
            xi, yi = int(x[i]), int(y[i])
            k = st["m"][i] * up * ease(4, 15, e[i]) * (1 - 0.95 * float(c[yi, xi, 0]) / CLOUD) * (0.92 + 0.08 * np.sin(t * 0.9 + st["ph"][i]))
            k *= ease(0.0, 0.25, up - 0.55 * (1 - st["m"][i]))                         # the bright ones first
            if k < 0.01:
                continue
            gx, gy = np.arange(-3, 4) + xi + 0.5 - x[i], np.arange(-3, 4) + yi + 0.5 - y[i]
            s = 0.62 + 0.25 * st["m"][i]
            p = np.exp(-(gx[None] ** 2 + gy[:, None] ** 2) / (2 * s * s)) * k * 0.55
            tint = np.array((1.0, 0.86, 0.74)) if st["warm"][i] > 0.8 else np.array((0.80, 0.88, 1.0))
            col[yi - 3:yi + 4, xi - 3:xi + 4] += (p[..., None] * tint).astype(np.float32)
    return col


# ---------------------------------------------------------------- what is made once
def setup():
    z = np.load(LAYERS)
    J = json.load(open(os.path.splitext(LAYERS)[0] + ".json"))
    agx_file = os.path.splitext(LAYERS)[0] + ".agx.npy"
    D["agx"] = np.load(agx_file).astype(np.float32)
    D["J"] = J
    L = {k: z[k].astype(np.float32) for k in J["groups"]}
    alpha, depth, height = (z[k].astype(np.float32) for k in ("alpha", "depth", "height"))
    ph, pw = alpha.shape
    D["size"] = pw, ph
    alpha[alpha > 0.997] = 1.0
    # beyond the outline the depth pass knows nothing: it takes its neighbours'
    far = depth > 2.5e4
    near_d = cv2.erode(np.where(far, 1e9, depth).astype(np.float32), np.ones((5, 5), np.uint8))
    depth = np.where(far, np.where(near_d > 1e8, 9000.0, near_d), depth)
    height = np.where(far, 700.0, height)
    k = 36.0 / J["lens"]
    D["slope"] = lambda X, Y: ((X - 0.5) * k, (J["horizon"] - Y) * k * 9 / 16)
    D["unslope"] = lambda u, v: (u / k + 0.5, J["horizon"] - v / (k * 9 / 16))
    # the air: thin and even, thicker low in the valley beyond the town
    tau = np.maximum(depth - 150.0, 0) / 11500.0 + np.maximum(depth - 500.0, 0) / 5200.0 * np.exp(-np.maximum(height, 0) / 95.0)
    D["through"] = np.exp(-tau).astype(np.float32)
    D["air"] = (alpha * (1 - D["through"]))[..., None]
    D["alpha"] = alpha
    # the town's lamps, the greens they pick out of the lawns held back; the pools close to the camera kept low, so
    # that the eye goes to the middle of the town
    close = (0.38 + 0.62 * np.clip((depth - 230.0) / 420.0, 0, 1) ** 0.8)[..., None]
    for n in [n for n in L if re.fullmatch(r"t\d", n)]:
        y = (L[n] @ LUM)[..., None]
        L[n] = close * (0.40 * L[n] + 0.60 * y * np.array((1.34, 0.93, 0.52), np.float32))
    # sky light, afterglow and moon, each brought to one level (whatever the render gave), the mirrors of water and wet
    # asphalt held back: they shine, but never like snow; and by this light the eye sees little hue
    land = alpha > 0.99
    shine = (L["west"] @ LUM) / float(np.median((L["west"] @ LUM)[land]))
    water = ((np.abs(height - (-2.0)) < 0.06) | ((shine > 6.0) & (depth > 900.0) & (np.abs((np.arange(pw) + 0.5) / pw - 0.49)[None] < 0.075))).astype(np.float32)
    water = cv2.GaussianBlur(water, (0, 0), 0.8)[..., None]                                 # the river: it has the colour of the light on it, not its own
    for n, (level, knee, hue) in dict(top=(0.00083, 0.0050, 0.75), west=(0.0057, 0.030, 0.85), moon=(0.026, 0.085, 0.60)).items():
        y = (L[n] @ LUM)[..., None]
        gain = level / float(np.median(y[land]))
        hue = hue * (1 - 0.80 * water)
        L[n] = (hue * L[n] + (1 - hue) * y) * gain / (1.0 + y * gain / (knee * (1 + 2.2 * water)))
    D["L"] = L
    # every lamp and window: where it stands on the plate, how much of it is seen past trees and roofs
    ex, ey, ez = J["eye"]
    rs = np.random.default_rng(77)
    P = []
    for q in J["lights"]:
        x, y, zz = q["at"]
        f = ex - x
        X, Y = D["unslope"]((y - ey) / f, (zz - ez) / f)
        i, j = int(Y * ph), int(X * pw)
        if not (2 <= i < ph - 2 and 2 <= j < pw - 2):
            continue
        seen = float((depth[i - 1:i + 2, j - 1:j + 2] > f - 1.6).mean())
        gi = int(q["group"][1:])
        on = ON[gi] + rs.uniform(-7, 7) if gi else rs.uniform(-40, -8)
        P.append((X, Y, f, seen, on, gi, dict(street=1.0, yard=0.9, porch=0.55, window=0.42)[q["kind"]] * (q["strength"] if q["kind"] != "porch" else q["strength"] * 1.6),
                  0 if q["kind"] in ("street", "yard") else 2 if q["tone"] > 0.945 else 1, rs.uniform(0, 6.28), rs.uniform(0.7, 1.6)))
    D["lamps"] = np.array([p for p in P if p[3] > 0.2])
    s = J["signal"]["at"]
    f = ex - s[0]
    D["signal"] = (*D["unslope"]((s[1] - ey) / f, (s[2] - ez) / f), f)
    sky_prepare()
    print(f"VALLEY plate {pw}x{ph}, {len(D['lamps'])} of {len(J['lights'])} lights in sight, the orange one at ({D['signal'][0]:.3f}, {D['signal'][1]:.3f}) of the plate", flush=True)


def burning(t):
    """How strongly the orange light burns: steady, one faint dip eight frames before it goes, out within four frames."""
    if t >= OUT_AT:
        return (0.42, 0.13, 0.03)[int(t - OUT_AT)] if t < OUT_AT + 3 else 0.0
    return {8: 0.62, 7: 0.80, 6: 0.95}.get(OUT_AT - t, 1.0) * (1.0 + 0.012 * np.sin(t * 1.7))


def view_of(t):
    """The window of the plate that frame t shows."""
    pw, ph = D["size"]
    u = t / (N - 1.0)
    e = 0.55 * u + 0.45 * (u - np.sin(2 * np.pi * u) / (2 * np.pi))
    q = CROP[0] + (CROP[1] - CROP[0]) * e
    x0, y0 = MID[0] - q / 2, MID[1] + (MID_0 - MID[1]) * (1 - min(t / 58.0, 1.0)) ** 3 - q / 2
    y0 = min(max(y0, 0.0), 1 - q)
    M = np.array([[q * pw / W, 0, (x0 + q * 0.5 / W) * pw - 0.5], [0, q * ph / H, (y0 + q * 0.5 / H) * ph - 0.5]], np.float32)
    rows = int(min(H, ((D["J"]["horizon"] + 0.02 - y0) / q) * H))
    X, Y = np.meshgrid(x0 + (np.arange(W) + 0.5) / W * q, y0 + (np.arange(rows) + 0.5) / H * q)
    uu, vv = D["slope"](X.astype(np.float32), Y.astype(np.float32))

    def to_px(us, vs):
        a, b = D["unslope"](us, vs)
        return (a - x0) / q * W, (b - y0) / q * H
    return dict(M=M, q=q, x0=x0, y0=y0, rows=rows, u=uu.astype(np.float32), v=vv.astype(np.float32), step=float(vv[0, 0] - vv[1, 0]), to_px=to_px)


def stamp(img, x, y, r, value):
    """A soft-edged disc of light of radius r (a point when r is under a pixel), `value` its brightness."""
    s = max(r, 0.55)
    n = int(np.ceil(s + 1.6))
    xi, yi = int(np.floor(x)), int(np.floor(y))
    a, b, c, d = max(0, yi - n), min(img.shape[0], yi + n + 1), max(0, xi - n), min(img.shape[1], xi + n + 1)
    if a >= b or c >= d:
        return
    dy, dx = np.arange(a, b) + 0.5 - y, np.arange(c, d) + 0.5 - x
    q = np.sqrt(dx[None] ** 2 + dy[:, None] ** 2)
    k = np.clip((s + 0.75 - q) / 1.5, 0, 1)
    k = k * k * (3 - 2 * k)
    if r > 3:
        k = k * (0.86 + 0.26 * np.clip(q / s, 0, 1) ** 4)
    img[a:b, c:d] += (k[..., None] * value).astype(np.float32) if img.ndim == 3 else (k * value).astype(np.float32)


# ---------------------------------------------------------------- one frame
def frame(t):
    L, vw = D["L"], view_of(t)
    r = BOKEH * (1 - ease(-3.0, FOCUS_BY, t)) / (1 - ease(-3.0, FOCUS_BY, 0.0)) if t < FOCUS_BY else 0.0
    # the ground: sky light, afterglow, moon, the town's lamps that are on
    g = L["top"] * keyed(TOP, t).astype(np.float32) + L["west"] * keyed(WEST, t).astype(np.float32) + L["moon"] * keyed(MOON, t).astype(np.float32)
    town = np.zeros_like(g)
    for k in range(len(ON)):
        a = float(ease(ON[k] - 7, ON[k] + 7, t)) if k else 1.0
        if a > 0:
            town += L[f"t{k}"] * (a * TOWN)
    town = town / (1.0 + 0.45 * town.max(-1, keepdims=True))       # the pools under the lamps keep their colour
    g = (g + town) * D["through"][..., None]
    az = np.degrees(np.arctan(D["slope"]((np.arange(D["size"][0]) + 0.5) / D["size"][0], 0.0)[0]))
    low = sky_colour(t, np.full_like(az, 3.0), az, 0.30) * np.array((0.62, 0.70, 0.84), np.float32)
    g += D["air"] * low[None]
    warp = lambda a: cv2.warpAffine(a, vw["M"], (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)  # noqa: E731
    pic = np.maximum(warp(g), 0)
    al = np.clip(warp(D["alpha"]), 0, 1)[..., None]
    sk = sky_picture(t, vw)
    pic[:vw["rows"]] += sk * (1 - al[:vw["rows"]])
    glow = np.zeros_like(pic)
    lamps = np.zeros_like(pic)
    if r > 0.4:
        pic = cv2.filter2D(pic, -1, disc(r), borderType=cv2.BORDER_REFLECT)
    # the lamps themselves: points in focus, discs out of it
    P = D["lamps"]
    x, y = (P[:, 0] - vw["x0"]) / vw["q"] * W, (P[:, 1] - vw["y0"]) / vw["q"] * H
    for i in range(len(P)):
        f, seen, on, gi, stg, kind, ph, sp = P[i, 2:10]
        a = float(ease(on, on + 3, t))
        if a <= 0 or not (-60 < x[i] < W + 60 and -60 < y[i] < H + 60):
            continue
        a *= seen * stg * (1 + 0.05 * np.sin(t * sp + ph))
        air = np.exp(-f / 5200.0)
        rad = max(r * (0.9 + 0.1 * (gi % 3)), 0.72 + 1.05 * min(1.0, 330.0 / f) ** 1.5) if kind < 1 else max(r * 0.93, 0.55 + 0.25 * min(1.0, 330.0 / f))
        peak = min(3.6 if kind < 1 else 1.3, 0.16 * (BOKEH / max(rad, 1.0)) ** 1.05)
        col = STREET if kind == 0 else GOLD if kind == 1 else np.array((0.45, 0.66, 1.0), np.float32)
        stamp(lamps, x[i], y[i], rad, col * (a * air * peak * CORE * min(1.0, (640.0 / f) ** 0.5)))
    bright = lamps + np.maximum(np.maximum(warp(town * D["through"][..., None]), 0) - 0.05, 0) * (1.0 if r < 0.4 else 0.4)
    bright = np.minimum(bright, 4.0)
    for s, w in ((2.4, 0.22), (7.0, 0.17), (26.0, 0.10), (100.0, 0.06)):
        glow += blur(bright, s) * w
    lin = pic + lamps + glow * (1.0 if r < 1 else 0.5)
    d = agx(lin)
    # the orange light, in its own ramp, over everything
    b = burning(t)
    if b > 0:
        s = np.maximum(warp(L["sig"][..., 0]), 0) * SPILL
        s = 1.15 * (1.0 - np.exp(-s / 1.15))
        if r > 0.4:
            s = cv2.filter2D(s, -1, disc(r), borderType=cv2.BORDER_REFLECT)
        sx, sy = (D["signal"][0] - vw["x0"]) / vw["q"] * W, (D["signal"][1] - vw["y0"]) / vw["q"] * H
        rad = max(r * 1.12, 4.0)
        sharp = float(ease(13.0, 5.0, rad))                                             # 0 a disc out of focus, 1 a round soft point
        if sharp < 1:
            stamp(s, sx, sy, rad, (1.25 + 1.7 * ease(26.0, 4.0, rad)) * (1 - sharp))
        if sharp > 0:
            n = 22
            xi, yi = int(sx), int(sy)
            qx, qy = np.arange(-n, n + 1) + xi + 0.5 - sx, np.arange(-n, n + 1) + yi + 0.5 - sy
            q2 = qx[None] ** 2 + qy[:, None] ** 2
            s[yi - n:yi + n + 1, xi - n:xi + n + 1] += (sharp * (3.4 * np.exp(-q2 / (2 * 2.7 ** 2)) + 0.5 * np.exp(-q2 / (2 * 6.5 ** 2)))).astype(np.float32)
        s *= b
        c = np.minimum(s, 3.0)
        tot = s.copy()
        for sg, w in ((4.5, 0.75), (13.0, 1.05), (34.0, 1.60), (90.0, 1.5)):
            tot += blur(c, sg) * w * (1.0 if r < 6 else 0.35)
        a = 1.0 - np.exp(-tot)
        xs = [q for q, _ in AMBER]
        am = np.stack([np.interp(a, xs, [c_[k] for _, c_ in AMBER]) for k in range(3)], -1).astype(np.float32)
        under = d * (1.0 - a[..., None] * np.array((0.10, 0.30, 0.72), np.float32))
        d = 1.0 - (1.0 - under) * (1.0 - am)
    rs = np.random.default_rng(1000 + t)
    d = d + (rs.random((H, W, 1), np.float32) - 0.5) / 255.0
    return (np.clip(d, 0, 1) * 65535.0 + 0.5).astype(np.uint16)


def grade():
    """The film's grade, read from scenes/shoot.py, its grain moving from frame to frame."""
    src = open(os.path.join(ROOT, "scenes", "shoot.py")).read()
    m = re.search(r"^GRADE = \((.*?)\)\n", src, re.S | re.M)
    return "".join(eval(x) for x in re.findall(r'"[^"]*"', m.group(1))).replace("allf=u", "allf=t+u")


def still(job):
    t, where = job
    p = os.path.join(where, f"f{t:03d}.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-i", "-", "-vf", grade(), "-frames:v", "1", p],
                   input=frame(t).tobytes(), check=True)
    return p


def main():
    if not os.path.exists(LAYERS):
        bpy = os.environ.get("BPY")
        if not bpy:
            raise SystemExit(f"{LAYERS} is missing: set BPY=<bpy python> and run again, it will be rendered first")
        os.makedirs(os.path.dirname(LAYERS), exist_ok=True)
        subprocess.run([bpy, "-I", "scenes/shoot.py", "--", "lake_town_title", "valley", os.path.splitext(LAYERS)[0] + ".png", "--res", "2112x1188", "--spp", "40",
                        "--nograde", "--noise-threshold", "0.035"], cwd=ROOT, env={**os.environ, "LAYERS_OUT": LAYERS}, check=True)
    setup()
    cv2.setNumThreads(1)
    ctx = mp.get_context("fork")
    if "--stills" in argv:
        i = argv.index("--stills")
        where = os.path.abspath(argv[i + 2])
        os.makedirs(where, exist_ok=True)
        with ctx.Pool(int(opt("--jobs", 3))) as pool:
            for p in pool.imap(still, [(int(v), where) for v in argv[i + 1].split(",")]):
                print(p, flush=True)
        return
    os.makedirs(os.path.dirname(TO), exist_ok=True)
    part = TO.replace(".mp4", ".part.mp4")
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-vf", grade() + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", opt("--crf", "8"),
                            "-color_range", "tv", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-movflags", "+faststart", part], stdin=subprocess.PIPE)
    with ctx.Pool(int(opt("--jobs", 4))) as pool:
        for t, f in enumerate(pool.imap(frame, range(N), chunksize=1)):
            enc.stdin.write(f.tobytes())
            if t % 30 == 29:
                print(f"VALLEY {t + 1} of {N}", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")
    os.replace(part, TO)
    print("VALLEY wrote", TO, f"(the orange light goes out at frame {OUT_AT})", flush=True)


if __name__ == "__main__":
    main()
