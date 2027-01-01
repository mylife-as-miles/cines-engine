"""The marks people leave, drawn in numbers: no picture files, no letters, nothing that could be taken for blood.

Each art(w, h, seed) gives (rows, columns, 4) floats, seen from the front, row 0 at the bottom, w and h in metres:
    0 cover   how much of the mark's colour lies there, 0..1
    1 gloss   added to the roughness: + duller, - shinier
    2 relief  height, -1..1, times the mark's own depth
    3 tone    light and dark inside the mark, about -1..1
Numpy only, so that they can be looked at without Blender: python surface_art.py out.png
"""
import numpy as np

def px(w, h):
    """Points per metre: fine for small marks, never more than 640 a side."""
    return 3000.0 if max(w, h) < 0.25 else 1100.0


def noise(shape, cells, rs, octaves=4, rough=0.55):
    """Smooth noise 0..1 over an array; cells: lumps along its longer side (or a pair: rows, columns)."""
    h, w = shape; out = np.zeros(shape); amp, tot = 1.0, 0.0
    cy, cx = cells if hasattr(cells, "__len__") else (cells * h / max(h, w), cells * w / max(h, w))
    for k in range(octaves):
        ny, nx = max(cy * 2 ** k, 0.5), max(cx * 2 ** k, 0.5); g = rs.uniform(0, 1, (int(ny) + 3, int(nx) + 3))
        y, x = np.arange(h) / h * ny, np.arange(w) / w * nx; iy, ix = y.astype(int), x.astype(int); fy, fx = y - iy, x - ix
        fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
        out += amp * ((g[iy][:, ix] * (1 - fx) + g[iy][:, ix + 1] * fx) * (1 - fy) + (g[iy + 1][:, ix] * (1 - fx) + g[iy + 1][:, ix + 1] * fx) * fy)
        tot += amp; amp *= rough
    return np.clip((out / tot - 0.5) * 1.6 + 0.5, 0, 1)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def sheet(w, h, seed):
    n = lambda s: int(np.clip(s * px(w, h), 48, 640)); rs = np.random.RandomState(seed)
    X, Y = np.meshgrid((np.arange(n(w)) + .5) / n(w) * w - w / 2, (np.arange(n(h)) + .5) / n(h) * h - h / 2)
    edge = np.minimum(np.minimum(X + w / 2, w / 2 - X) / w, np.minimum(Y + h / 2, h / 2 - Y) / h)
    return rs, X, Y, ss(0.0, 0.07, edge)


def stroke(X, Y, p, q, r0, r1, bow=0.0):
    """Distance from a slightly bent stroke over its width, and how far along it (0..1)."""
    d = np.array(q, float) - p; L = np.hypot(*d); d /= L; u = ((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / L
    v = -(X - p[0]) * d[1] + (Y - p[1]) * d[0] - bow * L * 4 * u * (1 - u); t = np.clip(u, 0, 1)
    return np.hypot(v, (u - t) * L) / np.maximum(r0 + (r1 - r0) * t, 1e-5), t


def out(cover, gloss, relief, tone, fade):
    return np.stack([np.clip(cover, 0, 1) * fade, gloss * fade, relief * fade, tone * fade], 2).astype(np.float32)


# ---------------------------------------------------------------- what shoes, bags and wheels do
def scuff(w, h, seed, n=9):
    """Rubber from shoe soles: a few short drags beside each other, thick where they begin, broken by the surface."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X); grain = noise(X.shape, 90, rs, 3)
    for _ in range(n):
        c = rs.normal(0, 0.20, 2) * (w, h); a = rs.normal(0.10, 0.35); L = w * rs.uniform(0.10, 0.34)
        d, t = stroke(X, Y, c - (np.cos(a) * L / 2, np.sin(a) * L / 2), c + (np.cos(a) * L / 2, np.sin(a) * L / 2), h * rs.uniform(.02, .07), h * .008, rs.normal(0, .05))
        C = np.maximum(C, ss(1.0, 0.35, d) * (1 - 0.75 * t) * ss(0.25, 0.62, grain + 0.35 * (1 - t)) * rs.uniform(0.35, 1.0))
    return out(C, C * 0.10, C * 0.1, noise(X.shape, 30, rs) - .5, f)


def scrape(w, h, seed, n=3):
    """Something hard dragged along: long thin grooves side by side, with a rubbed band between them."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X); G = np.zeros_like(X); wob = (noise(X.shape, (1.2, 5), rs, 3) - .5) * h * .10; a = rs.normal(0, .03)
    for k in range(n):
        y0 = h * rs.normal(0, .13); x0, x1 = -w * rs.uniform(.20, .46), w * rs.uniform(.15, .46)
        d, t = stroke(X, Y + wob, (x0, y0 - a * w / 2), (x1, y0 + a * w / 2), .0011 + .0012 * rs.uniform(), .0005, rs.normal(0, .012))
        C = np.maximum(C, ss(1.25, 0.5, d) * ss(.20, .45, noise(X.shape, (2, 60), rs, 2) + .30 * np.sin(np.pi * t))); G = np.maximum(G, ss(9, 1, d) * .35 * np.sin(np.pi * np.clip(t, 0, 1)))
    return out(np.maximum(C, G * ss(.45, .7, noise(X.shape, (18, 60), rs, 3))), G * .3, -C, noise(X.shape, 40, rs) - .5, f)


def bicycle(w, h, seed):
    """A handlebar end and a pedal going by, many times: dark rubber drawn out along the wall, and bright scratches under it."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X); R = np.zeros_like(X); chips = noise(X.shape, 120, rs, 3); gate = noise(X.shape, (6, 26), rs, 3)
    for k in range(11):
        x0 = rs.uniform(-.48, .15) * w; L = w * rs.uniform(.10, .55); y0 = h * (rs.normal(.10, .10)); q = (min(x0 + L, .48 * w), y0 + h * rs.normal(.02, .05))
        d, t = stroke(X, Y, (x0, y0), q, h * rs.uniform(.010, .035), h * .006, rs.normal(0, .02))
        C = np.maximum(C, ss(1.1, .2, d) * ss(.34, .70, chips * .6 + gate * .6) * rs.uniform(.3, 1.0) * (1 - .55 * t))
    for k in range(5):
        x0 = rs.uniform(-.45, .2) * w; y0 = -h * rs.uniform(.10, .36); d, t = stroke(X, Y, (x0, y0), (x0 + w * rs.uniform(.08, .28), y0 + h * rs.normal(0, .06)), .0016, .0006, rs.normal(0, .05)); R = np.maximum(R, ss(1.3, .5, d) * ss(.3, .5, gate + .2))
    return out(np.maximum(C, R * .55), C * .08, -R, np.where(R > C, 1.6, -.2) + (chips - .5) * .6, f)


def dents(w, h, seed, n=7):
    """Knocks: shallow bruises with a raised rim, the paint cracked off the hardest."""
    rs, X, Y, f = sheet(w, h, seed); H = np.zeros_like(X); C = np.zeros_like(X); nn = noise(X.shape, 30, rs)
    for _ in range(n):
        c = rs.uniform(-.40, .40, 2) * (w, h); r = rs.uniform(.0022, .0075); d = np.hypot((X - c[0]) * rs.uniform(.6, 1), Y - c[1]) / r + (nn - .5) * .7
        H += -ss(1, 0, d) + .25 * ss(.5, 1, d) * ss(1.5, 1, d); C = np.maximum(C, ss(.75, .55, d) * (rs.uniform() > .45))
    return out(C, C * .2, np.clip(H, -1, 1), nn - .5, f)


# ---------------------------------------------------------------- what hands do
def grime(w, h, seed):
    """Where hands go: a soft grey-brown bloom, thickest in its middle, made of many touches; it shines a little."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X)
    for _ in range(60):
        c = rs.normal(0, .17, 2) * (w, h); r = rs.uniform(.008, .016); a = rs.uniform(0, 3.14)
        u, v = (X - c[0]) * np.cos(a) + (Y - c[1]) * np.sin(a), -(X - c[0]) * np.sin(a) + (Y - c[1]) * np.cos(a); C = 1 - (1 - C) * (1 - .16 * ss(1.3, .3, np.hypot(u / (1.7 * r), v / r)))
    C = C * (.55 + .7 * noise(X.shape, 22, rs)); q = np.hypot(X / (w * .46), Y / (h * .46)); return out(C * ss(1.05, .35, q), -C * .30, 0 * C, noise(X.shape, 12, rs) - .5, f)


def fingers(w, h, seed, n=5):
    """Finger marks with their ridges, each pressed a little differently."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X); wave = (noise(X.shape, 14, rs, 2) - .5) * .006
    for k in range(n):
        c = (w * (-.33 + .66 * (k + rs.uniform(.2, .8)) / n), h * (.16 * np.sin(np.pi * (k + .5) / n) + rs.normal(0, .07))); a = rs.normal(0, .35); L = rs.uniform(.0095, .0125)
        u, v = (X - c[0]) * np.cos(a) + (Y - c[1]) * np.sin(a), -(X - c[0]) * np.sin(a) + (Y - c[1]) * np.cos(a); d = np.hypot(u / .0075, v / L)
        ridge = .5 + .5 * np.sin(2 * np.pi * (np.hypot(u, v * .62 + .003) + wave) / .00085); C = np.maximum(C, ss(1.05, .75, d) * (.45 + .55 * ridge) * ss(.15, .55, noise(X.shape, 26, rs)) * rs.uniform(.45, 1))
    return out(C, C * .34, 0 * C, C * 0, f)


def wipe(w, h, seed):
    """A cloth in a hurry: bent streaks where the dirt was moved and not taken away."""
    rs, X, Y, f = sheet(w, h, seed); r = np.hypot(X, Y + h * .95); a = np.arctan2(X, Y + h * .95)
    s = noise(X.shape, 4, rs, 2); k = np.interp(r + .004 * s, np.linspace(0, 2.2 * h, 900), np.convolve(rs.uniform(0, 1, 900), np.ones(3) / 3, "same")); band = ss(h * .75, h * .95, r) * ss(h * 1.42, h * 1.20, r) * ss(.62, .42, np.abs(a) * (1 + .3 * (s - .5)))
    return out(band * ss(.45, .8, k) * .6, band * (k - .42) * .5, 0 * X, k - .5, f)


# ---------------------------------------------------------------- what things do that stood or hung there
def ring(w, h, seed):
    """The foot of a cup: one ring, heavier on one side, a second one weakly beside it."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X); n = noise(X.shape, 26, rs)
    for dx, dy, r, k in ((0, 0, .0385, 1.0), (.017, .010, .0385, .35)):
        q = np.hypot(X - dx, Y - dy) - r + (n - .5) * .0016; a = np.arctan2(Y - dy, X - dx); C = np.maximum(C, k * (ss(.0016, .0004, np.abs(q)) * (.45 + .55 * np.cos(a - 1.1)) * ss(.2, .5, n + .2) + .16 * ss(.002, -.004, q)))
    return out(C, C * .30, C * .15, -C, f)


def tape(w, h, seed):
    """Where tape was: cleaner inside, its glue and the dust that stuck to it along both edges, a corner that tore the paint."""
    rs, X, Y, f = sheet(w, h, seed); n = noise(X.shape, 60, rs); wb = (noise(X.shape, 10, rs) - .5) * .0016; W, H = w * .40, h * .30; dx, dy = np.abs(X) - W + wb, np.abs(Y) - H + wb; d = np.maximum(dx, dy)
    rim = ss(.0026, .0004, np.abs(d)) * ss(.25, .6, n); rest = ss(.001, -.001, d) * ss(.58, .70, noise(X.shape, (5, 14), rs)) * .6; torn = ss(.0009, -.0009, np.maximum(d, -(X - W * .62 + (n - .5) * .03)))
    return out(np.maximum(np.maximum(rim * .8, rest), torn * .75), rim * .2 + rest * .25 + torn * .2, -torn * .8 + rest * .1, np.where(torn > .5, 1.7, -.6), f)


def holes(w, h, seed, n=4):
    """Screw holes of something that was taken down: two filled and sanded, one left open, a ghost of its plate between them."""
    rs, X, Y, f = sheet(w, h, seed); C, G, R, T = (np.zeros_like(X) for _ in range(4)); nn = noise(X.shape, 40, rs); pts = [(-.30, .30), (.30, .30), (-.30, -.30), (.30, -.30)][:n]
    d = np.maximum(np.abs(X) - w * .38, np.abs(Y) - h * .40) + (nn - .5) * .001; line = ss(.0012, .0002, np.abs(d)); C += line * .35; T -= line * .8
    for k, (u, v) in enumerate(pts):
        q = np.hypot(X - u * w - rs.normal(0, .002), Y - v * h); a = np.arctan2(Y - v * h, X - u * w)
        if k == 1: m = ss(.0031, .0025, q); C = np.maximum(C, m); T = np.where(m > .3, -2.2, T); R -= m
        else: m = ss(1, .8, q / (.0085 * (1 + .18 * np.sin(3 * a + k))) + (nn - .5) * .3); C = np.maximum(C, m * .85); T = np.where(m > .3, 1.3 + nn * .4, T); R += m * .35 - ss(.0016, .0004, np.abs(q - .0085)) * .2; G += m * .25
    return out(C, G, R, T, f)


def drip(w, h, seed):
    """Under a window: thin runs of clean and grey water, long and short, from the sill down."""
    rs, X, Y, f = sheet(w, h, seed); C = np.zeros_like(X); T = np.zeros_like(X); top = h / 2
    for _ in range(int(14 + w * 26)):
        x0 = rs.uniform(-.47, .47) * w; L = h * rs.uniform(.15, .95) ** 1.4; t = np.clip((top - Y) / L, 0, 1.2); x = x0 + .004 * np.sin(Y * 31 + x0 * 90) * rs.uniform(0, 1); r = rs.uniform(.0018, .0060) * (1 + .3 * (t > .9))
        m = ss(1.2, .3, np.abs(X - x) / r) * ss(1.05, .9, t) * (.35 + .65 * t) * rs.uniform(.25, 1); new = m > C; C = np.maximum(C, m); T = np.where(new, rs.choice((-.7, .9), p=(.65, .35)), T)
    return out(C * .8 * (.5 + .7 * noise(X.shape, (4, 40), rs)), C * .1, C * 0, T, np.minimum(1, ss(0, .05, (Y + h / 2) / h)) * ss(0, .05, (w / 2 - np.abs(X)) / w))


def tide(w, h, seed):
    """Pale salt that rose with the damp and stayed: a cloudy band, sharp along its upper edge, powder below."""
    rs, X, Y, f = sheet(w, h, seed); v = (Y + h / 2) / h; top = .62 + .30 * (noise(X.shape, (.5, 5), rs, 4) - .5); n = noise(X.shape, 34, rs, 5); C = ss(top + .03, top - .01, v) * (ss(.10, .0, np.abs(v - top + .03)) * .9 + .35) * ss(.38, .72, n); return out(C, C * .15, C * .2, n - .5, ss(0, .06, (w / 2 - np.abs(X)) / w))


ARTS = {k: v for k, v in list(globals().items()) if k in ("scuff", "scrape", "bicycle", "dents", "grime", "fingers", "wipe", "ring", "tape", "holes", "drip", "tide")}

if __name__ == "__main__":
    import sys
    from PIL import Image
    size = dict(scuff=(.22, .12), scrape=(.5, .10), bicycle=(1.1, .5), dents=(.3, .08), grime=(.26, .30), fingers=(.11, .05), wipe=(.5, .35), ring=(.12, .12), tape=(.16, .05), holes=(.09, .16), drip=(.9, .5), tide=(1.2, .5)); tiles = []
    for k, a in ARTS.items():
        q = a(*size[k], 3)[::-1]; s = 1 - .5 * q[..., 0]; r = .5 + .9 * q[..., 1]; z = .5 + .5 * q[..., 2]; im = np.stack([s * (1 + .12 * q[..., 3] * q[..., 0]), r, z], 0); im = np.hstack([np.clip(c, 0, 1) for c in im]); H = 150
        tiles.append(np.array(Image.fromarray((im * 255).astype(np.uint8)).resize((1500, H)))); print(k, q.shape, q.min((0, 1)).round(2), q.max((0, 1)).round(2))
    Image.fromarray(np.vstack(tiles)).save(sys.argv[1])
