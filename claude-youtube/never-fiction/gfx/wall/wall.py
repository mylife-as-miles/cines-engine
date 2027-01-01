"""An ordinary plastered wall in an unlit room, with words in its plaster under many coats of paint.

Two lights can fall on it. A television in the next room, through a door left ajar: a band of blue that moves with every cut of a
programme nobody sees (eight parts of its screen, each with its own colour and its own way through the gap). And low winter sun through a window to the right, with its glazing bars and a bare branch
outside moving a little. The television only ever shows pieces of the words; the sun, lying almost along the wall, shows them all.

    from wall import Wall; w = Wall(lines=[...]); frame = w.draw(t, tv=1.0, sun=0.0, ...)
"""
import hashlib
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import relief as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "out/gfx/cache"
GOLD = np.array([1.0, .50, .115], np.float32)
NIGHT = np.array([.040, .085, .145], np.float32)
PAINT = np.array([.72, .70, .65], np.float32)
TV_AT, TV_SIDE, TV_UP, DOOR = np.array([-2.55, -.28, 1.75]), np.array([.566, 0, .825]) * .95, np.array([0, .55, 0]), .62      # the screen; the door's edge stands DOOR m before the wall


def plaster(h, w, cell, seed=5):
    """The wall itself: a skim coat that was never quite flat, trowel strokes, roller stipple, knocks, one hairline crack."""
    res = 1 / cell / 1000; r = np.random.default_rng(seed)                                       # cells per mm
    H = .0016 * R.fbm(h, w, res, 620, seed, 2) + .00042 * R.fbm(h, w, res, 130, seed + 1, 3, (1.8, 1))
    H += .00015 * R.fbm(h, w, res, 30, seed + 2, 3, (2.6, 1)) + .000030 * R.fbm(h, w, res, 4.5, seed + 3, 3)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = (xx - w / 2) * cell, (h / 2 - yy) * cell
    for _ in range(34):                                                                          # edges the trowel left
        cx, cy, a, L = r.uniform(-1.5, 1.5), r.uniform(-.9, .9), r.normal(.25, .5), r.uniform(.12, .5); u = (X - cx) * np.cos(a) + (Y - cy) * np.sin(a); v = -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a) + u * u * r.uniform(-.5, .5)
        H += np.where(v > 0, 1, 0) * np.exp(-np.maximum(v, 0) / .035) * np.exp(-(u / L) ** 4) * r.uniform(.00004, .00015)
    for _ in range(16):                                                                          # knocks
        cx, cy, q = r.uniform(-1.4, 1.4), r.uniform(-.8, .6), r.uniform(.0012, .0045); H -= q * .22 * np.exp(-(((X - cx) / q) ** 2 + ((Y - cy) / q / r.uniform(.6, 1.5)) ** 2))
    return H.astype(np.float32)


def crack(H, cell, pts, seed=3, depth=.0012, width=.0011):
    """A hairline crack through the points (m)."""
    h, w = H.shape; r = np.random.default_rng(seed); q = [np.array(pts[0], float)]
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); n = int(np.linalg.norm(b - a) / .012) + 1; d = (b - a) / np.linalg.norm(b - a); s = 0.0
        for i in range(1, n + 1): s = s * .86 + r.normal(0, .0042); q.append(a + (b - a) * i / n + np.array([-d[1], d[0]]) * s)
    m = np.zeros((h, w), np.uint8); p = np.array([[(x / cell + w / 2) * 16, (h / 2 - y / cell) * 16] for x, y in q], np.int32); cv2.polylines(m, [p], False, 255, 1, cv2.LINE_AA, 4)
    return H - depth * np.clip(cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), width / cell * .6) * 2.0, 0, 1)


def fixtures(H, cell, x0=.985, switch=(.80, -.155)):
    """What makes it somebody's wall: the moulded edge of a door frame on the right, and a plain light switch beside it."""
    h, w = H.shape; X = (np.arange(w) + .5 - w / 2) * cell; u = X - x0
    k = [(-1, 0), (0, 0), (.001, .009), (.006, .0115), (.011, .0120), (.013, .0095), (.020, .0095), (.028, .0125), (.040, .0165), (.052, .0180), (.066, .0180), (.068, .0155), (.070, .0155), (.0715, -.012), (.096, -.012), (.0975, -.030), (1, -.030)]
    p = np.interp(u, [q[0] for q in k], [q[1] for q in k]).astype(np.float32); m = np.clip(u / .0015, 0, 1)[None].astype(np.float32); H = H * (1 - m * .93) + np.maximum(p[None], -.03)
    r = np.random.default_rng(6); H = H + m * .00005 * R.fbm(h, w, 1 / cell / 1000, 2.2, 31, 2)                                          # brush marks in the gloss paint
    n = round(.20 / cell / 2) * 2; cx, cy = round(switch[0] / cell + w / 2), round(h / 2 - switch[1] / cell); yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); a, b = (xx - n / 2) * cell, (n / 2 - yy) * cell
    box = lambda hw, hh, rr: np.hypot(np.maximum(np.abs(a) - hw + rr, 0), np.maximum(np.abs(b) - hh + rr, 0)) - rr
    d = -box(.0435, .0435, .006); s = np.clip(d / .004, 0, 1); plate = .0088 * np.sqrt(np.maximum(1 - (1 - s) ** 2, 0)) * (d > 0); q = -box(.0165, .0270, .0015); rock = (q > 0) * (.0008 + .0042 * np.clip(.5 + b / .054, 0, 1)); groove = np.exp(-(q / .0008) ** 2) * .0020
    for sx in (-1, 1): plate = plate - .0016 * (np.hypot(a - sx * .0302, b) < .0028)
    i, j = cy - n // 2, cx - n // 2; H[i:i + n, j:j + n] = np.where(d > 0, H[cy, cx - n // 2 - 3] + plate + rock - groove, H[i:i + n, j:j + n]); return H.astype(np.float32)


class Wall:
    def __init__(s, lines, size=.098, lead=.168, at=(-.80, .03), cell=.00092, field=(3.15, 1.85), depth=.0052, sun=(.945, .118, .300), window=None, place=True, **type_):
        s.cell, (w, h) = cell, (round(field[0] / cell), round(field[1] / cell)); s.window = window or dict(x=2.30, y0=.03, y1=.90, z0=.30, z1=1.085, cols=3, rows=2, bar=.016)
        key = hashlib.sha1(repr((lines, size, lead, at, cell, field, depth, sun, place, type_, Path(__file__).read_text().split('def gobo')[0], Path(R.__file__).read_text())).encode()).hexdigest()[:16]; f = CACHE / f"wall_{key}.npz"
        s.sun = np.array(sun, float) / np.linalg.norm(sun)
        if f.exists():
            z = np.load(f); s.H, s.T, s.S, s.A = z["H"], z["T"], z["S"], z["A"]
        else:
            m = R.words(lines, size, lead, cell, (h, w), at, **type_); H = crack(plaster(h, w, cell), cell, [(.52, .92), (.60, .55), (.50, .40)]); k = R.raised(m, cell, depth, .0034, .0017)
            u = np.clip(k / depth, 0, 1); H = (H * (1 - .55 * u) + k).astype(np.float32); s.H = fixtures(H, cell) if place else H; T = []
            for b in range(2):
                for a in range(4):                                                                 # the screen's eight parts
                    P = np.stack([TV_AT + TV_SIDE * ((a + (i + .5) / 2) / 4 - .5) + TV_UP * ((b + (j + .5) / 2) / 2 - .5) for i in range(2) for j in range(2)]); T.append(R.light(s.H, cell, P, np.full(4, 1 / 32), .5, .0005))
            s.T = np.stack(T); s.S = R.light(s.H, cell, *R.sun(s.sun, 9, .0055), .5, .0004)
            A = np.ones((h, w), np.float32)
            for q, g in ((.006, 32), (.018, 14), (.05, 4)): A -= np.clip((R.blur(s.H, q / cell) - s.H) * g, -.10, .45)
            s.A = np.clip(A, .25, 1.15); CACHE.mkdir(parents=True, exist_ok=True); np.savez(f, H=s.H, T=s.T, S=s.S, A=s.A)
        h, w = s.H.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.X, s.Y = (xx + .5 - w / 2) * cell, (h / 2 - yy - .5) * cell
        r = R.fbm(h, w, 1 / cell / 1000, 300, 77, 4); s.stain = (1 + .022 * r)[..., None] * PAINT

    def gobo(s, t, branch=1.0, shift=0.0):
        """How much of the sun's disc each place on the wall can see through the window at time t (0..1)."""
        q = s.window; d = s.sun; k = (q["x"] - s.X) / d[0]; z = s.H + k * d[2] + shift; y = s.Y + k * d[1]; pen = k * .0047
        edge = lambda v, e: R.smooth(-1, 1, (v - e) / pen)
        g = edge(z, q["z0"]) * (1 - edge(z, q["z1"])) * edge(y, q["y0"]) * (1 - edge(y, q["y1"]))
        for i in range(1, q["cols"]): c = q["z0"] + (q["z1"] - q["z0"]) * i / q["cols"]; g *= 1 - edge(z, c - q["bar"] / 2) * (1 - edge(z, c + q["bar"] / 2))
        for i in range(1, q["rows"]): c = q["y0"] + (q["y1"] - q["y0"]) * i / q["rows"]; g *= 1 - edge(y, c - q["bar"] / 2) * (1 - edge(y, c + q["bar"] / 2))
        if branch: g *= 1 - branch * s.twigs(z, y, t)
        return g

    def twigs(s, z, y, t):
        """A bare branch some metres outside: soft grey strokes, moving a little in the wind."""
        b = np.zeros_like(z); w1, w2 = np.sin(t * .9) * .5 + np.sin(t * 1.7 + 1) * .3, np.sin(t * .63 + 2) * .6 + np.sin(t * 2.1) * .2
        for z0, y0, a, c, wd, k, sw in ((.50, .55, .35, .8, .030, .34, 1.0), (.62, .74, -.25, -.6, .022, .26, 1.3), (.40, .30, .85, .4, .017, .22, 1.7), (.78, .42, 1.3, -.5, .019, .22, 1.5), (.33, .70, -.7, .9, .014, .18, 2.0)):
            u = (z - z0) * np.cos(a) + (y - y0) * np.sin(a); v = -(z - z0) * np.sin(a) + (y - y0) * np.cos(a) - c * u * u - .012 * sw * (w1 if c > 0 else w2) * (1 + 2 * u)
            b = np.maximum(b, k * np.exp(-(v / wd) ** 2) * np.exp(-(u / .5) ** 4))
        return b

    def ajar(s, lo, hi):
        """What of each part of the screen comes through the door's gap (lo..hi, m) to each column of the wall."""
        x = s.X[0]; g = []
        for b in range(2):
            for a in range(4): p = TV_AT + TV_SIDE * ((a + .5) / 4 - .5); q = x + (p[0] - x) * DOOR / p[2]; g.append(np.clip((q - lo) / .15 + .5, 0, 1) * np.clip((hi - q) / .15 + .5, 0, 1))
        return np.stack(g)

    def radiance(s, t, tv, sun, night=1.0, branch=1.0, shift=0.0, gap=(-1.04, -.74)):
        """Light leaving the wall: tv = eight colours (8 x 3) or None, sun = strength, gap = how the door stands."""
        L = np.multiply.outer(s.A * night, NIGHT * .16)
        if tv is not None:
            g = s.ajar(*gap)
            for k in range(8): L += (s.T[k] * g[k][None])[..., None] * np.asarray(tv[k], np.float32)
            L += s.A[..., None] * (np.asarray(tv).mean(0) * .0032).astype(np.float32)
        if sun > 0:
            g = s.gobo(t, branch, shift); back = R.blur(cv2.resize(g, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), .34 / s.cell / 8); back = cv2.resize(back, (g.shape[1], g.shape[0]))
            L += (s.S * g * sun)[..., None] * GOLD + (s.A * (.010 + .050 * back) * sun * .26)[..., None] * (GOLD ** 1.25)
        return (L * s.stain).astype(np.float32)
