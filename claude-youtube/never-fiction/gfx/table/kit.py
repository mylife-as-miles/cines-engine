"""The things this film lays on its table, beside those of the Blender stage: green baize, tags with the night's times, glass headed pins,
cotton thread, and sheets of paper that bend. Meshes are (v, i): rows of x y z nx ny nz u v in metres, and triangles.

    <gfx python> gfx/table/kit.py [felt tags ...]          # draws the textures into out/gfx/tex
"""
import math
import sys
from pathlib import Path
import cv2
import numpy as np
import skia
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import prints as P  # noqa: E402

MM = .001


# ---------------------------------------------------------------- shapes
def grid(X, uv=None, flip=False):
    """Points (rows, columns, 3) as a smooth sheet."""
    h, w = X.shape[:2]; du, dv = np.gradient(X, axis=1), np.gradient(X, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12; n = -n if flip else n
    if uv is None: u, v = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); uv = np.stack([u, v], -1)
    i = np.arange(h * w).reshape(h, w); return np.concatenate([X, n, uv], -1).reshape(-1, 8).astype("f4"), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).reshape(-1).astype("i4")


def join(*ms):
    v, i, k = [], [], 0
    for a, b in ms: v.append(a); i.append(b + k); k += len(a)
    return np.concatenate(v), np.concatenate(i)


def plane(x0, x1, y0, y1, z=0.0, step=20.0):
    u, v = np.meshgrid(np.linspace(0, 1, int((x1 - x0) / step) + 2), np.linspace(0, 1, int((y1 - y0) / step) + 2)); return grid(np.stack([(x0 + u * (x1 - x0)) * MM, (y0 + v * (y1 - y0)) * MM, u * 0 + z * MM], -1))


def wave(u, v, seed, k=3):
    """A slow random swell over 0..1 x 0..1, about 0."""
    r = np.random.default_rng(seed); o = 0
    for a in range(k): fx, fy, ph = r.uniform(.5, 2.4, 3) * (1, 1, 2.6); o = o + r.uniform(.4, 1) * np.sin(6.28 * (fx * u * r.choice([-1, 1]) + fy * v) + ph) / (1 + a)
    return o


def leaf(w, h, seed, curl=(1.2, .8), lift=.25, step=.8, pin=None, thick=.11):
    """A small piece of paper (mm), origin in its middle: its corners rise a little; with `pin` (x, y) it is held down there."""
    nx, ny = int(w / step) + 2, int(h / step) + 2; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); x, y = (u - .5) * w, (v - .5) * h; r = np.random.default_rng(seed); a = r.uniform(-.5, .5)
    px, py = pin or (0.0, 0.0); q = ((x - px) * math.cos(a) + (y - py) * math.sin(a)) / w * 2; s = ((y - py) * math.cos(a) - (x - px) * math.sin(a)) / h * 2; z = curl[0] * np.abs(q) ** 2.2 + curl[1] * np.abs(s) ** 2.0 * .5 + lift * wave(u, v, seed + 1); z = z - z.min() * .9
    z = np.maximum(z, 0) + .06
    return grid(np.stack([x, y, z], -1) * MM)


def ball(r, at=(0, 0, 0), nu=28, nv=18):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, nu + 1), np.linspace(-np.pi / 2, np.pi / 2, nv + 1)); d = np.stack([np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)], -1); v, i = grid(d * r * MM + np.array(at) * MM); v[:, 3:6] = d.reshape(-1, 3); return v, i


def bead(x0, x1, y, r, n=9):
    """A half round moulding along x."""
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 1, 40)); X = np.stack([x0 + (x1 - x0) * b, y + r * np.cos(a), r * np.sin(a) * .8], -1) * MM; v, i = grid(X); v[:, 3:6] = np.stack([a * 0, np.cos(a), np.sin(a)], -1).reshape(-1, 3); return v, i


def rod(r0, r1, z0, z1, n=10):
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), (0.0, 1.0)); r = r0 + (r1 - r0) * b; X = np.stack([np.cos(a) * r, np.sin(a) * r, z0 + (z1 - z0) * b], -1) * MM; v, i = grid(X); v[:, 3:6] = np.stack([np.cos(a), np.sin(a), a * 0], -1).reshape(-1, 3); return v, i


def tube(c, r, sides=7):
    """A round thread (radius r mm) along the points c (mm). u runs in mm, so the twist of the yarn stays even."""
    c = np.asarray(c, float); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; up = np.array([0, 0, 1.0]); a = np.cross(t, up); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(a, t); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); g = np.linspace(0, 2 * np.pi, sides + 1)
    n = a[:, None] * np.cos(g)[None, :, None] + b[:, None] * np.sin(g)[None, :, None]; X = (c[:, None] + n * r) * MM; v, i = grid(X, np.stack([np.repeat(L[:, None], sides + 1, 1), np.repeat(g[None] / (2 * np.pi), len(c), 0)], -1)); v[:, 3:6] = n.reshape(-1, 3); return v, i


PIN = dict(head=3.1, stem=.42, top=12.5, hold=5.2)                      # mm: the head's radius, the needle's, how high the head sits, where the thread runs


def pin():
    return ball(PIN["head"], (0, 0, PIN["top"])), join(rod(PIN["stem"], PIN["stem"], 0, PIN["top"]), rod(.95, .8, PIN["top"] - PIN["head"] - .7, PIN["top"] - PIN["head"] + .6))


def thread(pins, tight, seed=1, slack=.20, r=.50, tails=(None, None), quiver=0.0, rest=1.0):
    """A thread from pin to pin (x, y in mm). tight[k] = 0 loose .. 1 taut for each way between two pins: loose it lies on the cloth in a
    bow, taut it runs straight through the air. It goes once round every needle."""
    rng = np.random.default_rng(seed); P_ = [np.array(p, float) for p in pins]; out = []; hold = PIN["hold"]
    ways = ([(np.array(tails[0], float), P_[0], tight[0])] if tails[0] is not None else []) + [(a, b, tight[k]) for k, (a, b) in enumerate(zip(P_, P_[1:]))] + ([(P_[-1], np.array(tails[1], float), tight[-1])] if tails[1] is not None else [])
    for k, (a, b, w) in enumerate(ways):
        d = b - a; L = np.linalg.norm(d); d = d / L; q = np.array([-d[1], d[0]]); n = max(24, int(L / .9)); u = np.linspace(0, 1, n); c1, c2, c3 = rng.uniform(.6, 1) * rng.choice([-1, 1]), rng.uniform(-.6, .6), rng.uniform(-.3, .3); ends = (k > 0 or tails[0] is None, k < len(ways) - 1 or tails[1] is None); m = (1 - w) ** 1.25
        side = L * slack * m * (c1 * np.sin(np.pi * u) ** 1.4 + c2 * np.sin(2 * np.pi * u) * np.sin(np.pi * u) + c3 * np.sin(3 * np.pi * u) * np.sin(np.pi * u) ** 2) + quiver * w * np.sin(np.pi * u); along = a[None] + d[None] * (u * L)[:, None] + q[None] * side[:, None]
        e0, e1 = np.exp(-u * L / 5.5) if ends[0] else 0 * u, np.exp(-(1 - u) * L / 5.5) if ends[1] else 0 * u; low = rest + (hold - rest) * np.clip(e0 + e1, 0, 1); z = low * (1 - w ** 1.6) + hold * w ** 1.6
        if k and ends[0]:                                                # round the needle
            g = np.linspace(0, 2 * np.pi, 16); a0 = math.atan2(-q[1], -q[0]); out.append(np.stack([a[0] + np.cos(a0 + g) * (PIN["stem"] + r), a[1] + np.sin(a0 + g) * (PIN["stem"] + r), hold - .6 + 1.2 * g / 6.2832], 1))
        out.append(np.concatenate([along - q[None] * (PIN["stem"] + r) * (1 if ends[0] else 0), z[:, None]], 1)[1:-1])
    c = np.concatenate(out); return tube(c, r)


# ---------------------------------------------------------------- pictures
def felt(px=2048, mm=64.0, colour=(.0092, .0225, .0162)):
    """Baize: short wool hairs lying every way, a tile of 64 mm. felt.png its colour, felt_n.png its relief."""
    k = px / mm; r = np.random.default_rng(8); n = 52000; A, B = skia.Surface(px, px), skia.Surface(px, px); ca, cb = A.getCanvas(), B.getCanvas(); ca.clear(skia.Color(70, 70, 70)); cb.clear(skia.Color(0, 0, 0)); p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    x, y, a, L, b, w = r.uniform(0, px, n), r.uniform(0, px, n), r.uniform(0, 6.283, n), r.uniform(1.2, 5.0, n) * k, r.normal(0, .9, n), r.uniform(.045, .095, n) * k; g = np.clip(r.normal(128, 34, n), 30, 245)
    for j in range(n):
        q = skia.Path(); q.moveTo(0, 0); q.quadTo(L[j] * .5 * math.cos(a[j]), L[j] * .5 * math.sin(a[j]), L[j] * .5 * (math.cos(a[j]) + math.cos(a[j] + b[j])), L[j] * .5 * (math.sin(a[j]) + math.sin(a[j] + b[j]))); p.setStrokeWidth(float(w[j])); v, z = int(g[j]), int(30 + 225 * j / n)
        for ox in ((0, -px) if x[j] + L[j] > px else (0, px) if x[j] - L[j] < 0 else (0,)):
            for oy in ((0, -px) if y[j] + L[j] > px else (0, px) if y[j] - L[j] < 0 else (0,)):
                for c, t in ((ca, v), (cb, z)): p.setColor(skia.Color(t, t, t)); c.save(); c.translate(float(x[j] + ox), float(y[j] + oy)); c.drawPath(q, p); c.restore()
    s, z = A.toarray()[..., 0].astype(np.float32) / 128, B.toarray()[..., 0].astype(np.float32) / 255; wrap = lambda q, t: cv2.GaussianBlur(np.pad(q, 64, mode="wrap"), (0, 0), t)[64:-64, 64:-64]
    zb = wrap(z, 1.1); occ = np.clip(1 + 1.6 * (zb - wrap(z, 9)), .45, 1.35); col = np.array(colour, np.float32)[None, None] * (s * occ)[..., None]; hue = wrap(np.random.default_rng(3).standard_normal((px, px)).astype(np.float32), 40); hue /= hue.std(); col = col * (1 + .05 * hue)[..., None] * np.array([1.0, 1.0, 1.0], np.float32)
    P.save("felt", col); gy, gx = np.gradient(np.pad(zb, 2, mode="wrap")); q = np.stack([.5 - gx[2:-2, 2:-2] * 3.0, .5 + gy[2:-2, 2:-2] * 3.0, np.ones_like(z)], -1); cv2.imwrite(str(P.TEX / "felt_n.png"), (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]); print("wrote felt_n")


TAG, BIG = (40.0, 21.0), (72.0, 27.0)
TAGS = {"1022pm": "10.22pm", "1250am": "12.50am", "105am": "1.05am", "220am": "2.20am", "240am": "2.40am", "335am": "3.35am", "blank_a": "", "blank_b": "", "blank_c": "", "342am": "3.42am"}
TAGPIN = {False: (0.0, 8.2), True: (-30.0, 0.0)}                         # where a pin goes through (the big tag: at its left)


def tags(res=36):
    """The night's times, each on a tag of its own; the blank ones are for what nobody has published the time of."""
    for i, (name, s) in enumerate(TAGS.items()):
        wm, hm = BIG if name == "342am" else TAG; size = 17.0 if name == "342am" else 9.6; w, h = round(wm * res), round(hm * res); f = P.font("serif", size * res, 560); r = np.random.default_rng(700 + i); dx, dy, rot = r.uniform(-.5, .5) * res, r.uniform(-.2, .2) * res, r.uniform(-.6, .6)
        a = P.sheet(wm, hm, res, 720 + 9 * i, (.870 - .010 * (i % 3), .838 - .012 * (i % 3), .762 - .018 * (i % 2)))
        if s:
            n = f.measureText(s)
            def d(c, p): c.rotate(rot, w / 2, h / 2); big = name == "342am"; c.drawString(s, (w - n) / 2 + dx + (5.5 * res if big else 0), h * .5 + (size * .33 + (0 if big else hm * .172)) * res + dy, f, p)
            a = P.ink(a, P.mask(w, h, d), res, 730 + i)
        X, Y = (np.arange(w) + .5) / res, (np.arange(h) + .5) / res; e = lambda q, k: .12 + .09 * P.T.noise1(q, 13, 800 + 7 * i + k) + .03 * P.T.noise1(q, 1.9, 810 + 7 * i + k)
        al = np.clip(np.minimum(Y[:, None] - e(X, 0)[None], hm - e(X, 1)[None] - Y[:, None]) * res + .5, 0, 1) * np.clip(np.minimum(X[None] - e(Y, 2)[:, None], wm - e(Y, 3)[:, None] - X[None]) * res + .5, 0, 1); P.save("tag_" + name, a, al)


QUOTES = {"decision": "\u201cmurder a stranger without getting caught\u201d", "protect": "\u201cattempts to protect herself\u201d", "homicide": "\u201cto try and get away with homicide\u201d"}
PT = .3528                                                               # mm


def blank(res=16):
    """A plain sheet, A4."""
    P.save("blank", P.sheet(210, 297, res, 940, (.850, .828, .770)))


def line(name, text, pt=15.0, res=40, wght=430, face="serif"):
    """Words as toner: how much of it covers the paper. Returns its size in mm; the picture is out/gfx/tex/ink_<name>.png."""
    f = P.font(face, pt * PT * res, wght); w, h = int(f.measureText(text) + 6 * res), int(pt * PT * 1.9 * res); c = P.mask(w, h, lambda c, p: c.drawString(text, 3 * res, h * .66, f, p)); c = np.clip(c * (1 + .9 * (1 - c) * P.fbm(h, w, res, .09, 51, 2)), 0, 1) * np.clip(.965 + .03 * P.fbm(h, w, res, .6, 52, 3), .8, 1)
    cv2.imwrite(str(P.TEX / f"ink_{name}.png"), (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)); print("wrote ink_" + name, w / res, h / res); return w / res, h / res


def quotes():
    for k, t in QUOTES.items(): line(k, t)
    line("pages", "Twelve Pages", 30.0)


def inksize(name): a = cv2.imread(str(P.TEX / f"ink_{name}.png"), cv2.IMREAD_GRAYSCALE); return a.shape[1] / 40, a.shape[0] / 40


CAL = dict(size=(190.0, 150.0), cell=(24.0, 17.5), at=(11.0, 41.0))      # the sheet, a day, where the first day's corner is (from the top left)


def day(n):
    """Where a day of December 2025 stands on its sheet: mm from the sheet's middle, y up. The 1st was a Monday."""
    c, r = (n - 1) % 7, (n - 1) // 7; w, h = CAL["size"]; return CAL["at"][0] + (c + .5) * CAL["cell"][0] - w / 2, h / 2 - (CAL["at"][1] + (r + .5) * CAL["cell"][1])


def calendar(res=24):
    """December 2025, a sheet of a plain paper calendar."""
    (W, H), (cw, ch), (x0, y0) = CAL["size"], CAL["cell"], CAL["at"]; w, h = round(W * res), round(H * res); f, g, t = P.font("serif", 8.4 * res, 430), P.font("serif", 3.9 * res, 430), P.font("serif", 9.2 * res, 500)
    def d(c, p):
        c.drawString("December", x0 * res, 20 * res, t, p); s = "2025"; c.drawString(s, (x0 + 7 * cw) * res - t.measureText(s), 20 * res, t, p)
        for k, s in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")): c.drawString(s, (x0 + (k + .5) * cw) * res - g.measureText(s) / 2, (y0 - 6.0) * res, g, p)
        for n in range(1, 32): s = str(n); x, y = day(n); c.drawString(s, (x + W / 2) * res - f.measureText(s) / 2, (H / 2 - y) * res + 2.9 * res, f, p)
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(.13 * res)
        for k in range(6): c.drawLine(x0 * res, (y0 + k * ch) * res, (x0 + 7 * cw) * res, (y0 + k * ch) * res, p)
    P.save("calendar", P.ink(P.sheet(W, H, res, 960, (.850, .826, .765)), P.mask(w, h, d), res, 961))


def block(w, d, h, r=.8):
    """A plain block (mm) standing on z = 0, edges a little round."""
    V = []
    for n, a, b, L in (((1, 0, 0), (0, 1, 0), (0, 0, 1), w), ((-1, 0, 0), (0, -1, 0), (0, 0, 1), w), ((0, 1, 0), (-1, 0, 0), (0, 0, 1), d), ((0, -1, 0), (1, 0, 0), (0, 0, 1), d), ((0, 0, 1), (1, 0, 0), (0, 1, 0), h), ((0, 0, -1), (1, 0, 0), (0, -1, 0), h)):
        n, a, b = (np.array(q, float) for q in (n, a, b)); e = np.array([w, d, h]) / 2; A, B = abs(a @ e), abs(b @ e); u, v = np.meshgrid((-1, -1 + r / A, 1 - r / A, 1), (-1, -1 + r / B, 1 - r / B, 1)); q = (np.abs(u) > .999) | (np.abs(v) > .999); X = n * (abs(n @ e)) + u[..., None] * a * A + v[..., None] * b * B - n * (q * r * .55)[..., None]; N = n + ((np.abs(u) > .999) * np.sign(u))[..., None] * a * .9 + ((np.abs(v) > .999) * np.sign(v))[..., None] * b * .9; m, i = grid((X + np.array([0, 0, h / 2])) * MM); m[:, 3:6] = (N / np.linalg.norm(N, axis=-1, keepdims=True)).reshape(-1, 3); V.append((m, i))
    return join(*V)


def skirt(w, d, h):
    """The four cut edges of a stack of paper: a band round it, h mm high."""
    V = []
    for n, a, L, D in (((1, 0, 0), (0, 1, 0), d, w), ((-1, 0, 0), (0, -1, 0), d, w), ((0, 1, 0), (-1, 0, 0), w, d), ((0, -1, 0), (1, 0, 0), w, d)):
        n, a = np.array(n, float), np.array(a, float); u, v = np.meshgrid(np.linspace(-.5, .5, 60), (0.0, .5, 1.0)); V.append(grid((n * D / 2 + a * (u * L)[..., None] + np.array((0, 0, 1.0)) * (v * h)[..., None]) * MM))
    return join(*V)


SCREEN = P.SCREEN                                                        # a phone's lit face, mm
GROUND = (np.array([.085, .135, .165], np.float32), np.array([.050, .088, .112], np.float32))   # a phone at night: dim


def message(lines, seen, time_="", res=14, left=True, tall=1.0, size=7.0, lead=9.0, top=40.0):
    """A phone's face with one message on a plain ground, as linear light: no name, no maker's signs, no buttons. lines = the words by
    line, seen = for every word how much of it has arrived (0..1), tall = how many lines high the bubble is by now."""
    w, h = round(SCREEN[0] * res), round(SCREEN[1] * res); g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; a = np.ones((h, w, 3), np.float32) * ((1 - g) * GROUND[0] + g * GROUND[1]); f = P.font("sans", size * res, 440); space = f.measureText(" "); width = max(f.measureText(" ".join(q)) for q in lines) / res; bw = width + 8.4; x0 = 3.4 if left else SCREEN[0] - 3.4 - bw
    if time_: t = P.font("sans", 3.7 * res, 480); k = P.mask(w, h, lambda c, p: c.drawString(time_, (x0 + 4.2) * res, (top - 3.2) * res, t, p))[..., None]; a = a * (1 - .75 * k) + np.array([.62, .74, .80], np.float32) * .75 * k
    if tall > 0:
        bh = lead * max(tall, .0) + 5.4; b = P.mask(w, h, lambda c, p: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 * res, top * res, (x0 + bw) * res, (top + bh) * res), 5.0 * res, 5.0 * res), p))[..., None]; a = a * (1 - b) + np.array([.66, .77, .82], np.float32) * b
        def d(c, p):
            k = 0
            for i, q in enumerate(lines):
                x = (x0 + 4.2) * res
                for s in q:
                    if seen[k] > 0: p.setAlphaf(float(min(seen[k], 1))); c.drawString(s, x, (top + 2.7 + size * .80 + i * lead) * res, f, p)
                    x += f.measureText(s) + space; k += 1
        k = P.mask(w, h, d)[..., None]; a = a * (1 - k) + np.array([.010, .014, .020], np.float32) * k
    return a


if __name__ == "__main__":
    for k in sys.argv[1:] or ["felt", "tags"]: globals()[k]()
