"""A hillside town at night, one window lit for every missing person.

v2-04-03b  December: her window alone in the snow; the camera goes back until thousands of others stand around it.
v2-09-02   autumn, the same town: her window is dark. A cold light goes from window to window, people passing a story on;
           far away one window nobody noticed lights up in the signal's orange, and the camera comes to it.
The windows are photographed (scenes/stages/window_tiles.py), her house is the set's own picture (lake_town year_dec);
houses, ground, trees, haze and snow are drawn by shaders/windows.glsl. Nothing in it is written, nobody is seen.
"""
import math
from pathlib import Path
import cv2
import moderngl
import numpy as np
from gl import FPS, HERE, SIGNAL, Camera, Track, cl, finish, halton, ss

TILE, TOWN = HERE.parent / "out/stages/window_tiles", HERE.parent / "out/stages/lake_town"
N, T, R, MID, ROOM, TOP = 29, 2.6, 3.4, .13, 1.3, 4.0
LUM = np.array([.2126, .7152, .0722], np.float32)
FOV = 30.0; LENS = 1 / math.tan(math.radians(FOV / 2))
KITCHEN = 28


# ---------------------------------------------------------------- the photographed windows
def tiles(kind):
    """Every window at one brightness, as 8 bit square roots: front, front by night, curtain, room (+ the phone's light)."""
    src = sorted(TILE.glob("w??_*.npz")); pack = TILE / f"pack_{kind}.npz"
    if pack.exists() and all(p.stat().st_mtime < pack.stat().st_mtime for p in src): z = np.load(pack); return {k: z[k] for k in z.files}
    have = [i for i in range(N) if (TILE / f"w{i:02d}_snow.npz").exists() and (TILE / f"w{i:02d}_dry.npz").exists()]
    enc = lambda a: (np.sqrt(np.clip(a / TOP, 0, 1)) * 255 + .5).astype(np.uint8); fit = lambda a, n: a if a.shape[0] == n else cv2.resize(a, (n, n), interpolation=cv2.INTER_CUBIC if a.shape[0] < n else cv2.INTER_AREA)
    o = dict(F0=[], F1=[], M0=[], R0=[], M1=[], tint=[], wall=[], size=[])
    for i in range(N):
        j = i if i in have else have[i % len(have)]; s, d = np.load(TILE / f"w{j:02d}_snow.npz"), np.load(TILE / f"w{j:02d}_dry.npz"); w, h = s["size"]; q = s if kind == "snow" else d
        f, n, m, r = [fit(np.maximum(a.astype(np.float32), 0), k) for a, k in ((q["front"], 1024), (q["night"], 1024), (s["mid"], 1024), (s["room"], 640))]; mp, rp = fit(np.maximum(d["midp"].astype(np.float32), 0), 512), fit(np.maximum(d["roomp"].astype(np.float32), 0), 640)
        c = int(640 * T / R / 2); rs = cv2.resize(r[320 - c:320 + c, 320 - c:320 + c, :3], (1024, 1024)); rq = cv2.resize(rp[320 - c:320 + c, 320 - c:320 + c], (1024, 1024)); mq = cv2.resize(mp, (1024, 1024))
        y, x = int(512 - h / T * 512), int(512 - w / T * 512); box = np.s_[y:1024 - y, x:1024 - x]; op = (m[..., :3] + (1 - m[..., 3:]) * rs)[box]; k = .5 / float((np.minimum(op @ LUM, 12 * np.median(op @ LUM))).mean())
        wl = np.concatenate([f[:, :90].reshape(-1, 4), f[:, -90:].reshape(-1, 4)]); wm = float((wl[:, :3] @ LUM).mean()); kf = cl(.030 / wm, .1 * k, 1.3 * k)
        warm = op.reshape(-1, 3).mean(0) * k; tint = np.minimum(warm / .5, 2); spill = np.array([1, .80, .56], np.float32); hue = (f[..., :3] + .15 * wm) / ((f[..., :3] @ LUM) + .15 * wm)[..., None] / spill; hue /= (hue @ LUM)[..., None]
        nw = float(n[:, :90].mean()); night = n[..., None] / .022 * (.45 + .55 * hue); kp = .35 / float((mq + (1 - m[..., 3]) * rq)[box].mean())
        o["F0"].append(np.dstack([enc(f[..., :3] * kf), (np.clip(f[..., 3], 0, 1) * 255).astype(np.uint8)])); o["F1"].append(enc(night)); o["M0"].append(np.dstack([enc(m[..., :3] * k), (np.clip(m[..., 3], 0, 1) * 255).astype(np.uint8)]))
        o["R0"].append(np.dstack([enc(r[..., :3] * k), enc(rp * kp)])); o["M1"].append(enc(mp * kp)); o["tint"].append(tint)
        a = wl[:, :3].mean(0) / spill; o["wall"].append(a / a.max() * cl(nw / .022 * .20, .07, .34)); o["size"].append((w / 2, h / 2))
    o = {k: np.stack(v) for k, v in o.items()}
    if len(have) == N: np.savez(pack, **o)
    return o


# ---------------------------------------------------------------- the ground: her hill, falling to the valley, closing in at the sides
_y = np.linspace(-420, 700, 2241); _s = np.interp(_y, (-420, -170, -80, -55, -12, 10, 30, 140, 320, 700), (.02, .08, .17, .10, .08, .28, .36, .45, .50, .50)); _h = np.r_[0, np.cumsum((_s[1:] + _s[:-1]) / 2 * np.diff(_y))]; _h -= np.interp(0, _y, _h)
def ground(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.abs(x + 6 * np.sin(y * .021)); st = lambda v: v * v * (3 - 2 * v)
    z = -5.6 + np.interp(y, _y, _h) + .0036 * q * q / (1 + q / 70) + 1.1 * np.sin(x * .061 + 1.3) * np.sin(y * .047 + .4) + .5 * np.sin(x * .17 + y * .11)
    w = st(np.clip((18 - np.abs(x)) / 7, 0, 1)) * st(np.clip((y + 22) / 9, 0, 1)) * st(np.clip((9 - y) / 6, 0, 1)); return z * (1 - w) - 5.55 * w


def slope(x, y): e = .5; return (ground(x + e, y) - ground(x - e, y)) / (2 * e), (ground(x, y + e) - ground(x, y - e)) / (2 * e)


# ---------------------------------------------------------------- the two journeys
D0, DE = 540 / 303 * LENS, 262.0                                   # her picture shows 303 pixels a metre: it fills the frame from here
def glide(t, a, b, c, d):                                          # the part of the way done: speed grows from a to b, holds to c, is gone at d
    up = lambda x: x ** 3 - x ** 4 / 2; s = (b - a) * up(cl((t - a) / (b - a))) + max(0, min(t, c) - b) + (d - c) * (.5 - up(1 - cl((t - c) / (d - c)))); return s / ((b - a) / 2 + c - b + (d - c) / 2)
def drift(t, a, w): x = max(0, (t - a) / w); return w * (x * x / 2 if x < 1 else x - .5)
def far(t): return math.exp(math.log(D0) + math.log(DE / D0) * glide(t, 0, 1.15, 1.9, 3.45)) + 1.9 * drift(t, 2.7, .8)
def eye_a(t): d = far(t); return np.array([-.0010 * max(0, d - 14) ** 1.55 + .8 * drift(t, 2.4, .8), -d, -.043 + 24 * (max(0, d - 12) / 250) ** 1.35])


NEAR, KIT = np.array([-15.5, -62.0]), np.array([19.0, 26.0])         # autumn: the window beside us; the far kitchen
ZK = float(ground(*KIT)) + 1.42 + 2.75; KW = np.array([*KIT, ZK])
EB = np.array([-12.6, -75.0, float(ground(-13, -75)) + 11.0])
def go(t): return glide(t, 5.5, 7.55, 7.7, 8.95)
def eye_b(t):
    a = EB + np.array([.52 * t + .012 * t * t, .16 * t, .03 * t]) - KW; L = np.linalg.norm(a); g = go(t); h = g * g * (3 - 2 * g); d = a / L * (1 - h) + np.array([.035, -1, .012]) * h; d /= np.linalg.norm(d)
    return KW + d * math.exp(math.log(L) * (1 - g) + math.log(4.6) * g) * (1 - .008 * max(0, t - 8.6)) + np.array([0, 0, 2.2 * math.sin(math.pi * g) ** 2])


def keepout(mode):
    if mode == "a": return [(eye_a(t), np.array([0, 0, -.2])) for t in np.linspace(.15, 4.1, 40)]
    return [(eye_b(t), np.array([KIT[0], KIT[1], ZK - .3])) for t in np.linspace(0, 9.7, 60)] + [(eye_b(t), np.array([-15.3, -62.2, EB[2] - .2])) for t in np.linspace(0, 3.2, 6)]


# ---------------------------------------------------------------- the town
class Town:
    def __init__(s, mode, look):
        s.rs = np.random.RandomState(11); s.look, s.mode = look, mode; s.V, s.W = [], []; s.B, s.nb = np.zeros((9000, 4)), 0; s.keep = keepout(mode); s.K = None; s.fill()

    def box(s, *b): s.B[s.nb] = b; s.nb += 1

    def face(s, P, n, uv, col, par, win=(0, 0, 1, 0)):
        for a in ((0, 1, 2), (0, 2, 3)) if len(P) == 4 else ((0, 1, 2),):
            for i in a: s.V.append((*P[i], *n, *col, *uv[i], *par, *win))

    def free(s, x, y, W, L):                                       # room for a house here?
        B = s.B[:s.nb]; return not np.any((np.abs(x - B[:, 0]) <= (W + B[:, 2]) / 2 + .25) & (y + L >= B[:, 1] + 1.1) & (y <= B[:, 1] + B[:, 3] - 1.1))

    def top(s, x, y, W, L):                                        # how high a house may be here, with the camera's way and view left open
        if s.K is None or len(s.K) != len(s.keep): s.K = np.array(s.keep)
        E, D = s.K[:, 0], s.K[:, 1] - s.K[:, 0]; dy = np.where(np.abs(D[:, 1]) < 1e-3, 1e-3, D[:, 1]); u = (y + L * np.array([0, .35, .7, 1])[:, None] - E[:, 1]) / dy; v = np.maximum(u, 0)
        hit = (u >= -.02 - 2.5 / np.abs(dy)) & (u <= 1) & (np.abs(E[:, 0] + D[:, 0] * v - x) < W / 2 + 1.7 + 1.2 * (u < .02)); return float(np.min(np.where(hit, E[:, 2] + D[:, 2] * v - .75, 1e9)))

    def house(s, x, y, W, L, floors, roof, tile, lit=None, yaw=0.0, zg=None, H=None, rise=None, col=None, gain=None, dx=None, must=False):
        """One house facing the valley, its lit windows taken from the tiles. Returns False if it would stand in the way."""
        rs = s.rs; zg = float(ground(x, y)) - .2 if zg is None else zg; H = H or 2.75 * floors + .45; rise = rise if rise is not None else {0: .30 * L, 1: .42 * W, 2: 0}[roof]
        if not must:
            if not s.free(x, y, W, L): return False
            lim = s.top(x, y, W, L)
            while zg + H + rise > lim and floors > 1: floors -= 1; H -= 2.75
            if zg + H + rise > lim: return False
        s.box(x, y, W, L); r = np.array([math.cos(yaw), math.sin(yaw), 0]); n = np.array([r[1], -r[0], 0]); c = np.array([x, y, zg]); at = lambda u, v, z: c + r * u - n * v + np.array([0, 0, z]); sd = rs.uniform(0, 90)
        col = s.look["wall"][tile] * rs.uniform(.7, 1.1) if col is None else col; rc = np.array([.055, .046, .050]) * rs.uniform(.7, 1.3) * np.array([rs.uniform(.9, 1.25), 1, rs.uniform(.85, 1.15)]); h, b = W / 2, -5.0; k = (0, sd, W, H)
        cols = max(1, int((W - 1.0) / 2.35)); step = 2.35 if cols > 1 else 1; first = h - (cols - 1) * step / 2 + (rs.uniform(-.25, .25) if dx is None else dx)
        if lit is not None: first = lit[0][0] + h; cols = 1
        while lit is not None and first - 2.35 > .85: first -= 2.35
        if lit is not None: step = 2.35; cols = 1 + int((W - .85 - first) / 2.35)
        wn = (cols, first, step, 0) if W > 2.8 else (0, 0, 1, 0)
        s.face([at(-h, 0, b), at(h, 0, b), at(h, 0, H), at(-h, 0, H)], n, [(0, b), (W, b), (W, H), (0, H)], col, k, wn)
        for q in (-1, 1): s.face([at(q * h, 0, b), at(q * h, L, b), at(q * h, L, H), at(q * h, 0, H)], r * q, [(0, b), (L, b), (L, H), (0, H)], col * .9, (2.2 if False else .2, sd, L, H))
        o, e = .38, .20
        if roof == 0:
            sl = rise / (L / 2); nz = np.array([0, 0, 1.0]); nf = (n * sl + nz) / math.hypot(sl, 1)
            s.face([at(-h - o, -o, H - o * sl + e), at(h + o, -o, H - o * sl + e), at(h + o, L / 2, H + rise + e), at(-h - o, L / 2, H + rise + e)], nf, [(0, 0), (W, 0), (W, L * .55), (0, L * .55)], rc, (1, sd, W, 1))
            s.face([at(-h - o, L + o, H - o * sl + e), at(h + o, L + o, H - o * sl + e), at(h + o, L / 2, H + rise + e), at(-h - o, L / 2, H + rise + e)], (nz - n * sl) / math.hypot(sl, 1), [(0, 0), (W, 0), (W, L * .55), (0, L * .55)], rc, (1, sd + 9, W, 1))
            s.face([at(-h - o, -o, H - o * sl), at(h + o, -o, H - o * sl), at(h + o, -o, H - o * sl + e), at(-h - o, -o, H - o * sl + e)], n, [(0, 0), (W, 0), (W, .2), (0, .2)], rc, (1, sd, W, 1))
            for q in (-1, 1): s.face([at(q * h, 0, H), at(q * h, L, H), at(q * h, L / 2, H + rise)], r * q, [(0, H), (L, H), (L / 2, H + rise)], col * .9, (.2, sd, L, H))
        elif roof == 1:
            sl = rise / h; s.face([at(-h, 0, H), at(h, 0, H), at(0, 0, H + rise)], n, [(0, H), (W, H), (h, H + rise)], col, (.2, sd, W, H))
            for q in (-1, 1):
                nn = (r * q * sl + np.array([0, 0, 1])) / math.hypot(sl, 1); a, z0 = q * (h + o), H - o * sl
                s.face([at(a, -o, z0 + e), at(a, L, z0 + e), at(0, L, H + rise + e), at(0, -o, H + rise + e)], nn, [(0, 0), (L, 0), (L, h * 1.2), (0, h * 1.2)], rc, (1, sd + q, L, 1))
                s.face([at(a, -o, z0), at(0, -o, H + rise), at(0, -o, H + rise + e), at(a, -o, z0 + e)], n * .6 + nn * .4, [(0, 0), (h, 0), (h, .2), (0, .2)], rc, (1, sd + q, L, 1))
        else:
            s.face([at(-h, 0, H + .02), at(h, 0, H + .02), at(h, L, H + .02), at(-h, L, H + .02)], np.array([0, 0, 1.0]), [(0, 0), (W, 0), (W, L), (0, L)], rc, (1, sd, W, 1)); s.face([at(-h - .1, -.1, H - .05), at(h + .1, -.1, H - .05), at(h + .1, -.1, H + .22), at(-h - .1, -.1, H + .22)], n, [(0, 0), (W, 0), (W, .2), (0, .2)], rc * 1.3, (1, sd, W, 1))
        if rs.uniform() < .55 and roof < 2:
            u, v = rs.uniform(-.3, .3) * W, L * rs.uniform(.45, .7); ct, z0 = np.array([.075, .040, .034]), H + rise * .4
            for P, m in (([at(u - .3, v - .3, z0), at(u + .3, v - .3, z0), at(u + .3, v - .3, H + rise + .9), at(u - .3, v - .3, H + rise + .9)], n), ([at(u - .3, v - .3, H + rise + .9), at(u + .3, v - .3, H + rise + .9), at(u + .3, v + .3, H + rise + .9), at(u - .3, v + .3, H + rise + .9)], np.array([0, 0, 1.0]))): s.face(P, m, [(0, 0), (.6, 0), (.6, 1), (0, 1)], ct, (.2 if m[2] < .5 else 1, sd, 1, 1))
        fl = max(1, int((H - 1.62 - .75) / 2.75) + 1)
        if lit is None:
            cells = [(i, j) for j in range(fl) for i in range(cols)]; p = np.array([1 + 2.2 * j for i, j in cells], float); m = min(len(cells), 1 + (rs.uniform() < .62) + (rs.uniform() < .3) + (cols * fl > 9) * rs.randint(3, 9)); pick = [cells[i] for i in rs.choice(len(cells), m, replace=False, p=p / p.sum())]
            lit = [(first - h + i * step, 1.62 + 2.75 * j) for i, j in pick]
        for i, (u, z) in enumerate(lit):
            g = gain if gain is not None else math.exp(rs.normal(-1.15, 1.0)); s.W.append((*at(u, 0, z), yaw, tile if i == 0 or W < 11 else 12 + rs.randint(16), min(g, 2.2), 0, 1 if rs.uniform() < .5 or gain else -1, 0, 1, zg))
        return True

    def fill(s):
        rs = s.rs; k = 0
        def named(x, y, W, L, z, roof, tile, u, g, rise=None):     # a house for one chosen window, its other floors below it
            j = max(0, round((z - float(ground(x, y)) - 1.42) / 2.75)); zg = z - 1.62 - 2.75 * j; s.house(x, y, W, L, j + 1, roof, tile, lit=[(u, z - zg)], zg=zg, gain=g, rise=rise, yaw=rs.uniform(-.05, .05) if u else 0.0, must=True)
        s.box(0, -72, 8.6, 60)                                     # her street
        if s.mode == "a":                                          # her neighbours, met one by one on the way back
            s.box(-.5, -13, 20, 24)
            for q in ((-7.6, -17.0, 6.6, 7.5, .35, 1, 1, 2.35, .60), (9.0, -22.5, 7.0, 7.5, 1.3, 0, 4, -2.75, .42), (-9.2, -28.5, 7.0, 7.0, -.3, 0, 8, 2.5, .34), (9.9, -34.0, 6.6, 7.6, .2, 1, 2, -2.2, .70), (-10.3, -40.5, 7.4, 7.6, 1.5, 1, 5, 2.1, .38), (12.0, -46.0, 8.6, 7.6, .4, 0, 6, -2.6, .85), (-12.4, -53, 8.0, 7.6, -.2, 0, 9, 2.0, .45), (14.2, -60, 8.0, 7.6, .6, 1, 11, -2.2, .34)):
                named(*q); s.keep += [(eye_a(t), np.array([q[0] + q[7], q[1], q[4] - .3])) for t in np.linspace(.6, 3.0, 60) if 3 < far(t) + q[1] < 40]
        else:
            named(NEAR[0] - 1.6, NEAR[1], 6.4, 7.5, EB[2] + .15, 1, 1, 1.6, .10); named(*KIT, 3.5, 7.0, ZK, 1, KITCHEN, 0, .0, rise=1.15); named(0, 0, 9, 8, -.05, 0, 0, 0, .0)
            for dx, dy, dz, W, tile, u, g in ((-6.3, 8.5, 1.2, 6.0, 5, 1.5, .10), (5.9, 7.0, -.9, 5.0, 3, -1.0, .07), (2.6, 14.0, 4.3, 6.0, 9, 1.2, .12), (-3.4, 19, 5.2, 6.0, 2, 1.9, .10)): named(KIT[0] + dx, KIT[1] + dy, W, 6.0, ZK + dz, 1, tile, u, g)
        y = -165.0
        while y < 372:
            X = .478 * max(0, y + DE + 6) + 16; x = -X + rs.uniform(-4, 4)
            while x < X:
                big = rs.uniform() < .07; W = rs.uniform(13, 21) if big else rs.uniform(5.4, 9.3); L = rs.uniform(5.8, 7.4); cx, cy = x + W / 2, y + rs.uniform(-2.0, 2.0) + 1.4 * math.sin(x * .05); fl = rs.randint(3, 6) if big else 1 + (rs.uniform() < .74) + (rs.uniform() < .12)
                if rs.uniform() < .93: s.house(cx, cy, W, L, fl, 2 if big or rs.uniform() < .10 else int(rs.uniform() < .45), int(1 + rs.randint(27)), yaw=math.atan2(cx, cy + 330) * .8 + rs.normal(0, .07))
                x += W + rs.uniform(.7, 3.4) * (1.8 if rs.uniform() < .12 else 1)
            y += rs.uniform(6.8, 8.3)
        q = []                                                     # bare trees between the houses
        for _ in range(9000):
            y = rs.uniform(-150, 300); x = rs.uniform(-1, 1) * (.478 * (y + DE) + 10); h = rs.uniform(4.5, 10.5)
            if s.free(x, y, 1.0, .8) and float(ground(x, y)) + h < s.top(x, y, h * .7, 1): q.append((x, y, float(ground(x, y)) - .3, h, rs.randint(6), rs.uniform(.8, 1.15) * (1 if rs.uniform() < .5 else -1), 0, 0)); s.box(x, y, .8, .8)
            if len(q) > 1100: break
        print(f"{s.nb - len(q)} houses, {len(q)} trees, {len(s.W)} windows", flush=True); s.trees = np.array(q, np.float32); s.V = np.array(s.V, np.float32); s.W = np.array(s.W, np.float32)


def bare_trees(n=6, S=512):
    o = []
    for k in range(n):
        rs = np.random.RandomState(40 + k); im = np.zeros((S, S), np.uint8)
        def grow(p, a, l, w):
            if l < 7 or w < .35: return
            q = p + np.array([math.sin(a), -math.cos(a)]) * l; cv2.line(im, tuple(int(v * 16) for v in p), tuple(int(v * 16) for v in q), 255 if w > 1 else int(255 * w), max(1, round(w)), cv2.LINE_AA, 4)
            for _ in range(2 + (rs.uniform() < .45)): grow(q, a + rs.normal(0, .42) - .05 * a, l * rs.uniform(.68, .90), w * rs.uniform(.55, .74))
        grow(np.array([S / 2, S - 1.0]), rs.normal(0, .05), S * .20, 11.0); o.append(cv2.resize(im, (S // 2, S // 2), interpolation=cv2.INTER_AREA))
    return np.stack(o)


def unprint(img, w, h):
    """The light that `finish` prints as this picture (found by trying)."""
    p = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32); a = (p / 255) ** 2.2 * 1.1
    for _ in range(9): b = finish(a, 0, grain=0).astype(np.float32); a *= np.clip(((p + 1.5) / (b + 1.5)) ** 1.9, .4, 2.5)
    return a


def passing_on(W, rs):
    """When the cold light reaches each window: a few people pass a story on, mostly to those beside them, now and then far away."""
    P = W[:, :3]; n = len(P); on = np.full(n, 99.0); a = int(np.argmin(np.linalg.norm(P[:, :2] - NEAR, axis=1))); on[a] = 1.36; line = [(1.36, a)]
    kit = int(np.argmin(np.linalg.norm(P[:, :2] - KIT, axis=1))); ban = {kit}; see = [i for i in range(n) if P[i, 1] > EB[1] + 6]; sees = np.array(see)
    while line:
        line.sort(); t, i = line.pop(0)
        if t > 8.6: break
        for _ in range(rs.choice([1, 2, 3, 4], p=[.22, .38, .28, .12])):
            d = np.linalg.norm(P[sees] - P[i], axis=1); reach = rs.choice([9, 22, 70], p=[.56, .32, .12]); w = np.exp(-d / reach) * (on[sees] > 90); w[d < .01] = 0
            if w.sum() <= 0: continue
            j = int(sees[rs.choice(len(sees), p=w / w.sum())]); u = t + (rs.uniform(.30, .95) if t < 3 else rs.uniform(.22, .85) if t < 5 else rs.uniform(.4, 1.4))
            if j in ban or u > 8.6: continue
            on[j] = u; line.append((u, j))
    return on, a, kit


# ---------------------------------------------------------------- the two takes
class Night:
    def __init__(s, g, mode):
        s.g, s.mode, c = g, mode, g.c; look = tiles("snow" if mode == "a" else "dry"); s.look = look; s.town = Town(mode, look); w = s.town
        text = (HERE / "shaders/windows.glsl").read_text().split("//@")[1:]; q = {t.split("\n", 1)[0].strip(): t.split("\n", 1)[1] for t in text}; s.p = {k: g.prog("#version 450\n" + q["common"] + q[k + "V"], "#version 450\n" + q["common"] + q[k + "F"]) for k in ("ground", "house", "tree", "win", "halo", "pool", "plate", "flake")}
        def arr(a, u, aniso=1.0):
            a = a if a.ndim == 4 else a[..., None]; t = c.texture_array((a.shape[2], a.shape[1], a.shape[0]), a.shape[3], np.ascontiguousarray(a).tobytes(), alignment=1); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.use(u); return t
        s.keep = [arr(look[k], i + 1) for i, k in enumerate(("F0", "F1", "M0", "R0", "M1"))] + [arr(bare_trees(), 6)]
        xs, ys = np.arange(-360, 361, 4.0), np.arange(-260, 441, 4.0); X, Y = np.meshgrid(xs, ys); gx, gy = slope(X, Y); nn = np.stack([-gx, -gy, np.ones_like(gx)], -1); nn /= np.linalg.norm(nn, axis=-1)[..., None]; m = len(xs); i = (np.arange(len(ys) - 1)[:, None] * m + np.arange(m - 1)).ravel(); ix = np.stack([i, i + 1, i + m, i + 1, i + m + 1, i + m], 1).astype(np.int32)
        s.vg = c.vertex_array(s.p["ground"], [(c.buffer(np.concatenate([X[..., None], Y[..., None], ground(X, Y)[..., None], nn], -1).reshape(-1, 6).astype(np.float32).tobytes()), "3f 3f", "pos", "nor")], c.buffer(ix.tobytes()))
        s.vh = c.vertex_array(s.p["house"], [(c.buffer(w.V.tobytes()), "3f 3f 3f 2f 4f 4f", "pos", "nor", "col", "uv", "par", "win")])
        s.cn = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], np.float32).tobytes()); inst = lambda p, data, fmt, *names: c.vertex_array(s.p[p], [(s.cn, "2f", "c"), (data, fmt, *names)])
        s.vt = inst("tree", c.buffer(w.trees.tobytes()), "4f 4f/i", "i0", "i1"); s.nt = len(w.trees)
        W = w.W; sz = look["size"][W[:, 4].astype(int)]; gx, gy = slope(W[:, 0], W[:, 1]); d = np.stack([gx, gy], 1); s.base = np.concatenate([W[:, :4], W[:, 4:8], W[:, 8:10], sz, d, W[:, 10:11] + .2, np.zeros((len(W), 1))], 1).astype(np.float32); s.buf = c.buffer(reserve=max(1, s.base.nbytes))
        s.vw = {k: inst(k, s.buf, "4f 4f 4f 4f/i" if k == "pool" else "4f 4f 4f 4x4/i", "i0", "i1", "i2", *(("i3",) if k == "pool" else ())) for k in ("win", "halo", "pool")}
        rs = np.random.RandomState(5); s.nf = 2600; s.vf = c.vertex_array(s.p["flake"], [(s.cn, "2f", "c"), (c.buffer(rs.uniform(0, 1, (s.nf, 4)).astype(np.float32).tobytes()), "4f/i", "s")]); s.vp = c.vertex_array(s.p["plate"], [(s.cn, "2f", "c")])
        for p in s.p.values(): s.put(p, F0=1, F1=2, M0=3, R0=4, M1=5, tree=6, pic=7, matte=8, T=T, R=R, MID=MID, ROOM=ROOM, top=TOP, lens=LENS, res=(g.w, g.h), signal=tuple(map(float, SIGNAL)), phonec=(.50, .78, 1.22), snowy=1.0 if mode == "a" else 0.0)
        for k in ("halo", "pool"):
            if "tint" in s.p[k]: s.p[k]["tint"].value = [tuple(map(float, v)) for v in np.concatenate([look["tint"], np.ones((3, 3))])[:, :3]]
        s.seed = 0; s.rnd = np.random.RandomState(9).uniform(0, 1, (len(W), 4))
        if mode == "a":
            rd = lambda n: cv2.imread(str(TOWN / n))[..., ::-1]; f = lambda a, wd: g.tex(a.astype(np.float32), "f4"); s.p1 = f(unprint(rd("color_year_dec_window_graded.png"), g.w, g.h), 0); h2 = unprint(rd("color_year_dec_graded.png"), min(g.w, 1920), min(g.h, 1080)); s.p2 = f(h2, 0)
            mt = np.zeros((1080, 1920), np.uint8); cv2.fillPoly(mt, [np.array([(132, 1012), (132, 790), (84, 778), (152, 710), (306, 610), (476, 652), (640, 500), (708, 490), (830, 404), (968, 464), (1304, 430), (1304, 368), (1362, 364), (1364, 424), (1464, 417), (1490, 598), (1526, 612), (1524, 640), (1458, 652), (1456, 930), (1506, 980), (1500, 1012)], np.int32)], 255, cv2.LINE_AA)
            mt = (cv2.GaussianBlur(mt, (0, 0), 2.0) * np.interp(np.arange(1080), (965, 1008), (1, 0))[:, None]).astype(np.uint8); s.m2 = g.tex(mt, "f1"); s.m1 = g.tex(np.full((4, 4), 255, np.uint8), "f1")
        else: s.on, s.first, s.kit = passing_on(W, np.random.RandomState(3))

    def put(s, p, **k):
        for n, v in k.items():
            if n in p: p[n].value = v

    def state(s, t):                                               # what burns in every window now
        W = s.base.copy(); r = s.rnd
        if s.mode == "a": W[:, 5] *= 1 + 1.9 * ss(25, 200, far(t)); return W
        on = s.on; u = t - on; lit = np.where(u > 0, np.minimum(1, u / .07), 0) * (1 + .25 * np.exp(-np.maximum(u, 0) * 5)); page = .86 + .14 * np.sin(np.floor(np.maximum(u, 0) * (1.2 + 1.6 * r[:, 0]) + r[:, 1] * 7) * 12.9898 + r[:, 2] * 40); done = 1 - np.clip((u - 3.4 - 5 * r[:, 3]) / .15, 0, 1) * (r[:, 0] < .6)
        W[:, 5] = np.minimum(W[:, 5] * .30, .22) * (r[:, 2] > .18) * (1 - .55 * (u > 0)); W[:, 6] = lit * page * done * (.30 + .75 * r[:, 1] ** 1.5); W[s.first, 6] = lit[s.first] * page[s.first] * .85
        k = s.kit; v = cl((t - 7.35) / .08) * (.45 + .55 * ss(7.6, 8.66, t)); W[k, 5] = 0; W[k, 6] = v * 1.15; W[k, 8] = 1; return W

    def camera(s, t):
        asp = s.g.w / s.g.h
        if s.mode == "a": e = eye_a(t); d = far(t); u = ss(8, 120, d); at, nx, ny = np.array([0, 0, -.043 * (1 - u)]), .135 * u, -.12 * u; foc = -e[1]
        else:
            e = eye_b(t); u = go(t); q = ss(.0, .45, u); a0 = e + np.array([3.4, 30.0, 1.9]); k = KW; f0, f1 = (a0 - e) / np.linalg.norm(a0 - e), (k - e) / np.linalg.norm(k - e); f = f0 * (1 - q) + f1 * q; at, nx, ny = e + f * 10, 0, 0
            foc = math.exp(math.log(26) * (1 - ss(5.6, 7.4, t)) + math.log(max(np.linalg.norm(k - e), 1)) * ss(5.6, 7.4, t))
        v = at - e; hd = math.degrees(math.atan2(v[0], v[1])) - math.degrees(math.atan(nx * asp / LENS)); pt = -math.degrees(math.atan2(v[2], math.hypot(v[0], v[1]))) + math.degrees(math.atan(ny / LENS))
        cam = Camera((0, 0, 0), 1, hd, pt, FOV, near=.35, far=1100); cam.eye = e; return cam, foc

    def draw(s, fbo, t, jit):
        g, c = s.g, s.g.c; cam, foc = s.camera(t); asp = g.w / g.h; i = s.seed; s.seed += 1; j = i % s.sub; ap = .045 if s.mode == "a" else .055
        r, a = math.sqrt((j + .5) / s.sub), j * 2.39996 + 1.0; ox, oy = ap * r * math.cos(a), ap * r * math.sin(a); V = np.eye(4); V[0, :3], V[1, :3], V[2, :3] = cam.r, cam.u, -cam.f; V[:3, 3] = -V[:3, :3] @ cam.eye; n, f = cam.near, cam.far; L = LENS
        P = np.array([[L / asp, 0, -jit[0] - L / asp * ox / foc, -L / asp * ox], [0, L, -jit[1] - L * oy / foc, -L * oy], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]]); M = (P @ V).T.astype("f4").tobytes(); eye = cam.eye + cam.r * ox + cam.u * oy
        dt = .5 / FPS / s.sub; dol = float((s.camera(t + dt / 2)[0].eye - s.camera(t - dt / 2)[0].eye) @ cam.f) * -1; snow = s.mode == "a"
        fc, fa, fk = ((.0115, .0148, .0430), (.0130, .0084, .0060), .0036) if snow else ((.0085, .0108, .0310), (.0085, .0058, .0050), .0034); fbo.clear(*[a * .7 for a in fc], 1.0, depth=1.0)
        amb = 1 - .5 * ss(14, 150, far(t)) if snow else .62
        for p in s.p.values():
            if "mvp" in p: p["mvp"].write(M)
            s.put(p, eye=tuple(eye), fogc=fc, foga=fa, fogk=fk, right=tuple(cam.r), up=tuple(cam.u), fw=tuple(cam.f), ap=ap, focus=float(foc), nsub=float(s.sub), dol=dol, seed=float(i % 97), amb=amb, nightc=tuple(amb * v for v in (.0050, .0094, .0300)))
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); c.depth_func = "<="; s.vh.render(moderngl.TRIANGLES); s.vg.render(moderngl.TRIANGLES); s.vt.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=s.nt)
        W = s.state(t); w = (W[:, :3] - cam.eye) @ cam.f; k = np.nonzero(w > .8)[0]; k = k[np.argsort(-w[k])]; s.buf.write(W[k].astype("f4").tobytes()); m = len(k)
        c.enable(moderngl.BLEND); fbo.depth_mask = False; c.blend_func = moderngl.ONE, moderngl.ONE; s.put(s.p["pool"], amt=.050 if snow else .030); s.vw["pool"].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=m)
        c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; s.vw["win"].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=m)
        c.blend_func = moderngl.ONE, moderngl.ONE; s.put(s.p["halo"], size=1.35, minpx=5.5 * g.h / 1080, amt=.085 if snow else .055); s.vw["halo"].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=m)
        if snow:
            c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
            d = far(t); turn = ss(.95, 2.35, t); pl = s.p["plate"]; pm = L * g.h / 2 / d; s.put(pl, turn=turn, gain=1 + 7 * ss(30, 200, d), hw=(.56, .63)); s.p2.use(7); s.m2.use(8); s.put(pl, half_=(960 / 76.5, 540 / 80), off=(1.503, -.07, -.063), edge=0.0, lod=max(0, math.log2(80 * g.h / 1080 / pm))); s.vp.render(moderngl.TRIANGLE_STRIP)
            if d < 34: s.p1.use(7); s.m1.use(8); s.put(pl, half_=(960 / 303, 540 / 303), off=(0, -.09, -.043), edge=min(.30, .9 * (d / D0 - 1)), lod=max(0, math.log2(303 * g.h / 1080 / pm))); s.vp.render(moderngl.TRIANGLE_STRIP)
        if snow:
            c.blend_func = moderngl.ONE, moderngl.ONE; her = np.zeros((1, 16), np.float32); her[0, 4:8] = 0, .5 + 9 * ss(20, 200, far(t)), 0, 1; her[0, 8] = ss(.95, 2.35, t); s.buf.write(her.tobytes()); s.put(s.p["halo"], size=1.7, minpx=22 * g.h / 1080, amt=.10); s.vw["halo"].render(moderngl.TRIANGLE_STRIP, vertices=4, instances=1)
            c.disable(moderngl.DEPTH_TEST); c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA; b = (17.0, 26.0, 11.0); s.put(s.p["flake"], box=b, off=(1.1 * t, 6.5 * math.log(far(t) / D0), -1.25 * t), org=tuple(cam.eye), t=t, fcol=(.115, .150, .260)); s.vf.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=s.nf)
        fbo.depth_mask = True; c.disable(moderngl.BLEND)


def make(shot, g, dur):
    n = Night(g, "a" if shot == "v2-04-03b" else "b")
    def f(t, sub):
        n.sub, n.seed = sub, 0; return dict(hdr=g.frame(n.draw, t, sub), finish=dict(grain=.012))
    return f
