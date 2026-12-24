"""v2-09-02 .. v2-09-05 in colour: page B over a night country, the lights, the threads, her thread to one window and back.

The country is invented here (no real map, house, town or place): a blue-hour valley of fields with a river catching the
low sky, woods on the slopes, ridges, far mountains with snow in the afterglow, haze settling in the valleys; a violet to
teal to rose sky with stars and thin cloud; lights in several lamp colours. Her thread rides low over fields, trees and
lit roofs to one house with a gable, a chimney, trees, a fence, a path and a gold window (nobody in it), and back.
The page (card B), its type, masks and the heat of her bar are shots_page's, unchanged; so are the moves and the timing.
"""
import math

import cv2
import moderngl
import numpy as np
from scipy.spatial import cKDTree

from gl import FPS, QUAD, SIGNAL, Camera, Track, cl, finish, io, mixf, out, ss
import shots_page as sp
from shots_page import (HP, LIGHT, NO, OUT, SH, WINDOW, Page, arclen, at_len, bez, card_pt, caps, contact, depth, flat, heat_of,
                        look, mat4, path_at, put, subs, word)

LB = (-64000., -64000., 128000., 128000.); NL = 2048              # the land's maps: x0, y0, w, h; texels a side
D2 = (-1500., -1000., 7200., 7800.)                                # the fine light map along her way
GB = (-23000., -9000., 46000., 34000.)                             # the threads' light on the land, seen from above
GLOW = math.radians(20.0)                                          # the afterglow's bearing
WIN_Y = 14.0                                                       # the end window's middle over its ground
NIGHT_LIGHT = dict(sp.NIGHT_LIGHT, amb=(.035, .04, .065))
LAMPC = (1.0, .80, .50)                                            # pale gold: the window and the lamps
SKY = dict(horA=(.30, .108, .125), horB=(.074, .140, .172), midC=(.038, .096, .128), zenC=(.046, .026, .104), glowC=(.14, .050, .048),
           glowD=(math.sin(GLOW), math.cos(GLOW)), keyD=tuple(np.array([-.35, -.70, .62]) / np.linalg.norm([-.35, -.70, .62])),
           keyC=(.12, .18, .26), rimD=tuple(np.array([math.sin(GLOW) * .96, math.cos(GLOW) * .96, .26]) / np.linalg.norm([.96, .26])),
           rimC=(.22, .09, .10), ambK=(1.5, 1.5, 1.5), fogK=(4.0e-5, 1 / 850., .6e-5), townC=(1.0, .76, .52), lampC=LAMPC)
LAND_V, WORLD_V = 1, 5                                            # bump when land() or world() change: their maps are kept on disk
_W = {}


def ss_(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def _fbm(rng, n0, octs, ridged=False, gain=.5):
    a, w, t = 0., 1., 0.
    for k in range(octs):
        n = n0 * 2 ** k; r = cv2.resize(rng.random((n + 1, n + 1)).astype(np.float32), (NL, NL), interpolation=cv2.INTER_CUBIC)
        if ridged: r = (1 - np.abs(2 * r - 1)) ** 2
        a = a + w * r; t += w; w *= gain
    return a / t


def bil(A, x, y):
    """A land map at world points (bilinear between texel centres)."""
    x0, y0, w, h = LB; n = A.shape[0]; fx = (np.asarray(x) - x0) / w * n - .5; fy = (np.asarray(y) - y0) / h * n - .5
    ix = np.clip(np.floor(fx).astype(int), 0, n - 2); iy = np.clip(np.floor(fy).astype(int), 0, n - 2); ux = np.clip(fx - ix, 0, 1); uy = np.clip(fy - iy, 0, 1)
    return (A[iy, ix] * (1 - ux) + A[iy, ix + 1] * ux) * (1 - uy) + (A[iy + 1, ix] * (1 - ux) + A[iy + 1, ix + 1] * ux) * uy


def river():
    """The river from the far north-west mountains through the valley to the south-east, meandering: line (M, 2), half widths (M,)."""
    K = np.array([(-62000, 34000), (-44000, 27000), (-30000, 22500), (-19000, 17000), (-10000, 12500), (-4500, 8200), (-500, 5200),
                  (2250, 3120), (5200, 1300), (9000, -400), (14500, -2800), (22000, -5200), (32000, -9000), (46000, -13500), (64000, -18000)], float)
    P = []
    for i in range(len(K) - 1):
        p0, p1, p2, p3 = K[max(i - 1, 0)], K[i], K[i + 1], K[min(i + 2, len(K) - 1)]; u = np.linspace(0, 1, 300, endpoint=False)[:, None]
        P.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    P = np.vstack(P + [K[-1:]])

    def even(P, step=20.):
        s = arclen(P); S = np.arange(0, s[-1], step); return np.column_stack([np.interp(S, s, P[:, 0]), np.interp(S, s, P[:, 1])]), S
    P, S = even(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    P = P + np.column_stack([-T[:, 1], T[:, 0]]) * (430 * np.sin(S / 2900 + .6) + 170 * np.sin(S / 1150 + 2.1) + 80 * np.sin(S / 280 + .3))[:, None]
    P, S = even(P); return P, 26 + 32 * S / S[-1]


def cached(name, make):
    f = OUT / f"{name}.npz"
    if f.exists(): return dict(np.load(f))
    for old in OUT.glob(name.rsplit("_", 1)[0] + "_*.npz"): old.unlink()
    d = make(); np.savez(f, **d); return d


def land(seed=7):
    """The land's maps over LB: height, slope (x, y), the river (signed, in its half widths), woods."""
    return cached(f"night_land_{LAND_V}", lambda: _land(seed))


def _land(seed):
    rng = np.random.default_rng(seed); x0, y0, w, h = LB; cs = w / NL
    X, Y = np.meshgrid((x0 + (np.arange(NL) + .5) * cs).astype(np.float32), (y0 + (np.arange(NL) + .5) * cs).astype(np.float32))
    R, hw = river(); T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    Q = np.column_stack([X.ravel(), Y.ravel()]); dd, ii = cKDTree(R).query(Q, workers=2); dv = Q - R[ii]
    sg = np.sign(T[ii, 0] * dv[:, 1] - T[ii, 1] * dv[:, 0]); dist = dd.reshape(NL, NL).astype(np.float32)
    q = (sg * dd / hw[ii]).reshape(NL, NL).astype(np.float32); del Q, dv, sg, dd, ii
    roll = (_fbm(rng, 48, 4) - .5) * 70
    hills = _fbm(rng, 24, 5, ridged=True)
    rr = np.hypot(X - 1500, Y - 3500) + (_fbm(rng, 5, 3) - .5) * 18000
    H = roll + (1100 * ss_(1500, 7500, dist) + 650 * ss_(7500, 17000, dist)) * hills ** 1.7 + 7400 * ss_(23000, 50000, rr) * _fbm(rng, 9, 6, ridged=True) ** 1.2
    fl = ss_(950, 180, dist); H = H * (1 - fl) + (roll * .25 - 4) * fl
    k = ss_(650, 220, np.hypot(X - WINDOW[0], Y - WINDOW[1])); H = H * (1 - k) + float(bil(H, *WINDOW)) * k   # level ground for the house
    gy, gx = np.gradient(H, cs); sl = np.hypot(gx, gy)
    F = np.clip(ss_(.52, .66, _fbm(rng, 60, 4)) * (1 - fl) + ss_(.16, .42, sl) * .9, 0, 1) * (1 - ss_(2600, 3400, H)) * ss_(1.8, 4., np.abs(q))
    return dict(H=H.astype(np.float32), T=np.dstack([gx, gy, np.clip(q, -60, 60), F]).astype(np.float16), river=R, hw=hw)


# ---- the land's mesh: fixed in the world, fine along her way and round the page, wider and wider away -----------------
def axis(a, b, s0, lo, hi, r=1.13, smax=2400.):
    mid = np.arange(a, b + s0 * .5, s0); up = [mid[-1]]; dn = [mid[0]]; s = s0
    while up[-1] < hi: s = min(s * r, smax); up.append(up[-1] + s)
    s = s0
    while dn[-1] > lo: s = min(s * r, smax); dn.append(dn[-1] - s)
    return np.concatenate([dn[:0:-1], mid, up[1:]])


class Mesh:
    """The ground as a grid in a frame along her way (u ahead, v to the right), and the height anywhere on it."""
    def __init__(s, H, dh, kept=None):
        s.eu = np.array(dh); s.ev = np.array([dh[1], -dh[0]])
        if kept is not None:
            s.U, s.V, s.Z, s.verts, s.idx = (kept[k] for k in ("mU", "mV", "mZ", "mverts", "midx")); return
        s.U = axis(-1700, 7900, 40, -95000, 95000); s.V = axis(-1100, 1100, 40, -95000, 95000)
        u, v = np.meshgrid(s.U, s.V); x = u * s.eu[0] + v * s.ev[0]; y = u * s.eu[1] + v * s.ev[1]
        s.Z = bil(H, x, y).astype(np.float32); nu, nv = len(s.U), len(s.V)
        s.verts = np.column_stack([x.ravel(), y.ravel(), s.Z.ravel()]).astype(np.float32)
        a = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)[None]).ravel()
        s.idx = np.stack([a, a + 1, a + nu + 1, a, a + nu + 1, a + nu], 1).astype(np.int32).ravel()

    def z(s, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); u = x * s.eu[0] + y * s.eu[1]; v = x * s.ev[0] + y * s.ev[1]
        j = np.clip(np.searchsorted(s.U, u) - 1, 0, len(s.U) - 2); i = np.clip(np.searchsorted(s.V, v) - 1, 0, len(s.V) - 2)
        fu = np.clip((u - s.U[j]) / (s.U[j + 1] - s.U[j]), 0, 1); fv = np.clip((v - s.V[i]) / (s.V[i + 1] - s.V[i]), 0, 1)
        za, zb, zc, zd = s.Z[i, j], s.Z[i, j + 1], s.Z[i + 1, j], s.Z[i + 1, j + 1]
        return np.where(fu >= fv, za + fu * (zb - za) + fv * (zd - zb), za + fv * (zc - za) + fu * (zd - zc))


# ---- things on the land: houses, trees, a fence, the house at the end --------------------------------------------------
class Build:
    """Triangles with normal, (material, seed, a, b) and a surface position (2): 12 floats a corner."""
    def __init__(s): s.v = []

    def tri(s, p, n, a, uv):
        for k in range(3): s.v.append([*p[k], *n[k], *a, *uv[k]])

    def quad(s, p, a, uv, n=None):
        p = [np.asarray(q, float) for q in p]; nn = n if n is not None else np.cross(p[1] - p[0], p[3] - p[0]); nn = nn / (np.linalg.norm(nn) + 1e-9)
        s.tri([p[0], p[1], p[2]], [nn] * 3, a, [uv[0], uv[1], uv[2]]); s.tri([p[0], p[2], p[3]], [nn] * 3, a, [uv[0], uv[2], uv[3]])

    def box(s, c, ex, ey, sx, sy, z0, z1, a, top=True):
        ex, ey = np.array([*ex, 0.]), np.array([*ey, 0.]); c = np.array([*c[:2], 0.]); P = lambda i, j, z: c + ex * sx * i + ey * sy * j + (0, 0, z)
        for (i0, j0), (i1, j1), L in (((-1, -1), (1, -1), 2 * sx), ((1, -1), (1, 1), 2 * sy), ((1, 1), (-1, 1), 2 * sx), ((-1, 1), (-1, -1), 2 * sy)):
            s.quad([P(i0, j0, z0), P(i1, j1, z0), P(i1, j1, z1), P(i0, j0, z1)], a, [(0, 0), (L, 0), (L, z1 - z0), (0, z1 - z0)])
        if top: s.quad([P(-1, -1, z1), P(1, -1, z1), P(1, 1, z1), P(-1, 1, z1)], a, [(0, 0), (1, 0), (1, 1), (0, 1)])

    def house(s, c, ex, z0, W, D, Hw, rise, seed, chim=None, wall=0, o=2.5):
        """A house with a gable roof: its front (the gable end) faces -ey; c is the middle of its ground plan."""
        ex = np.asarray(ex, float); ey = np.array([-ex[1], ex[0]]); C = np.array([*c[:2], z0]); X3, Y3 = np.array([*ex, 0.]), np.array([*ey, 0.])
        P = lambda x, y, z: C + X3 * x + Y3 * y + (0, 0, z); w, d = W / 2, D / 2; fl = 1.0 if Hw >= 27 or Hw + rise >= 38 else 0.0
        for (x0, y0), (x1, y1), L, f in (((-w, -d), (w, -d), W, fl), ((w, d), (-w, d), W, fl), ((w, -d), (w, d), D, 1. if Hw >= 27 else 0.), ((-w, d), (-w, -d), D, 1. if Hw >= 27 else 0.)):
            s.quad([P(x0, y0, 0), P(x1, y1, 0), P(x1, y1, Hw), P(x0, y0, Hw)], (wall, seed, L, f), [(0, 0), (L, 0), (L, Hw), (0, Hw)])
        for yy, sg in ((-d, 1), (d, -1)):                                  # the gables
            p = [P(-w * sg, yy, Hw), P(w * sg, yy, Hw), P(0, yy, Hw + rise)]; nn = np.cross(p[1] - p[0], p[2] - p[0]); nn /= np.linalg.norm(nn)
            s.tri(p, [nn] * 3, (wall, seed, W, fl), [(0, Hw), (W, Hw), (W / 2, Hw + rise)])
        sl = rise / w
        for sg in (-1, 1):                                                  # the two slopes, a little over the walls
            p = [P(sg * (w + o), -d - o, Hw - o * sl), P(0, -d - o, Hw + rise), P(0, d + o, Hw + rise), P(sg * (w + o), d + o, Hw - o * sl)]
            if sg > 0: p = [p[3], p[2], p[1], p[0]]
            s.quad(p, (1, seed, 0, 0), [(0, 0), (0, 1), (D, 1), (D, 0)])
        if chim is not None:                                                # a chimney through one slope
            cx, cy = chim; zt = Hw + rise * (1 - abs(cx) / w) ; cc = C[:2] + ex * cx + ey * cy
            s.box(cc, ex, ey, 2.3, 2.3, z0 + zt - 6, z0 + max(zt, Hw + rise) + 7, (4, seed, 0, 0))

    def tree(s, c, z0, h, r, seed, kind=0):
        rng = np.random.default_rng(int(seed * 1e6) % 2 ** 31)
        if kind == 0:                                                       # broadleaf: a lumpy crown on a short trunk
            tk = h * .32; zc = z0 + tk + (h - tk) / 2; V, F = ICO
            k = 1 + .22 * (rng.random(len(V)) - .5); P = c[:2] + V[:, :2] * (r * k)[:, None]; Z = zc + V[:, 2] * ((h - tk) / 2 * k)
            Pw = np.column_stack([P, Z]); Nn = V / np.array([r, r, (h - tk) / 2]); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
            for f in F: s.tri(Pw[f], Nn[f], (2, seed, 0, 0), [(0, 0)] * 3)
            s.box(c, (1, 0), (0, 1), r * .09 + .6, r * .09 + .6, z0, zc, (3, seed, 0, 0), top=False)
        else:                                                               # a conifer: two cones
            n = 9; a = np.linspace(0, 2 * math.pi, n + 1)
            for z1, z2, rr in ((z0 + h * .14, z0 + h * .70, r), (z0 + h * .42, z0 + h, r * .68)):
                for i in range(n):
                    p0 = np.array([c[0] + rr * math.cos(a[i]), c[1] + rr * math.sin(a[i]), z1]); p1 = np.array([c[0] + rr * math.cos(a[i + 1]), c[1] + rr * math.sin(a[i + 1]), z1])
                    tp = np.array([c[0], c[1], z2]); sl = rr / (z2 - z1)
                    n0 = np.array([math.cos(a[i]), math.sin(a[i]), sl]); n1 = np.array([math.cos(a[i + 1]), math.sin(a[i + 1]), sl]); nt = (n0 + n1) / 2
                    s.tri([p0, p1, tp], [q / np.linalg.norm(q) for q in (n0, n1, nt)], (2, seed, 0, 0), [(0, 0)] * 3)
            s.box(c, (1, 0), (0, 1), .9, .9, z0, z0 + h * .2, (3, seed, 0, 0), top=False)

    def array(s): return np.asarray(s.v, np.float32)


def icosphere(n=1):
    t = (1 + 5 ** .5) / 2; V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
         (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    for _ in range(n):
        mid = {}; G = []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F: ab, bc, ca = m(a, b), m(b, c), m(c, a); G += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = G
    return np.array(V), np.array(F)


ICO = icosphere(1)


# ---- the world: land, her way, the things along it, the lights -------------------------------------------------------
def page_hero():
    L = sp.layout(); c = L["cards"]["B"]
    return [sp.mask_rect(it, L) for it in c["items"] if it.get("mask") == "N" and it["st"] == "head"][0]


def world():
    if _W: return _W
    Ld = land(); d = cached(f"night_world_{LAND_V}_{WORLD_V}", _world)
    me = Mesh(None, d["dh"], d); _W.update(d, land=Ld, mesh=me, Z=me.z, M=flat(-450, 290, HP), paper=[tuple(p) for p in d["paper"]], npap=int(d["npap"]),
                                           path=tuple(d["path"]), lights=(d["G"], d["Cl"], d["R"]))
    return _W


def _world():
    Ld = land(); H = Ld["H"]; M = flat(-450, 290, HP); hero = page_hero(); hy = (hero[1] + hero[3]) / 2; yl = 203.0
    paper = [(hero[2] - 2, hy + 10), (hero[2] + 10, yl - 2), (hero[2] + 26, yl), (900, yl)]; a = card_pt(M, paper[-1])
    dh = (WINDOW - a[:2]) / np.linalg.norm(WINDOW - a[:2]); me = Mesh(H, dh); Z = me.z
    zW = float(Z(*WINDOW)); W3 = np.array([*WINDOW, zW + WIN_Y]); side = np.array([dh[1], -dh[0]])
    # her thread: along the paper, off its edge and down, then low over the land to the window
    pl = a[:2] + dh * 1300; pL = np.array([*pl, float(Z(*pl)) + 64])
    b1 = bez(a, a + np.array([240, 110, -40]), np.array([*(a[:2] + dh * 760), pL[2] + 120]), pL, np.linspace(0, 1, 150))
    v = np.linspace(0, 1, 520); xy = pl + (WINDOW - pl) * v[:, None] + side * (np.sin(v * 7.5) * 140 * (1 - v))[:, None]
    g = Z(xy[:, 0], xy[:, 1]); g2 = cv2.GaussianBlur(g.astype(np.float64)[None], (0, 0), sigmaX=10, borderType=cv2.BORDER_REPLICATE)[0]
    g2 = g2 + cv2.GaussianBlur(np.maximum(g - g2, 0)[None], (0, 0), sigmaX=6, borderType=cv2.BORDER_REPLICATE)[0] * 1.6
    zz = g2 + 64 - 8 * v + 9 * np.sin(v * 5 + .7) * (1 - v); e = ss_(.88, 1.0, v); zz = zz * (1 - e) + W3[2] * e
    skim = np.column_stack([xy, zz]); pp = np.array([card_pt(M, q) for q in paper])
    Pt = np.concatenate([pp[:-1], b1, skim[1:]]); cum = arclen(Pt); npap = len(pp) - 1
    wn = np.array([*(Pt[-1] - Pt[-40])[:2], 0.]); wn /= np.linalg.norm(wn)
    rng = np.random.default_rng(33); B = Build(); lamps = []; lit = []
    sk = skim[:, :2]; ks = arclen(sk); kt = cKDTree(sk)
    nrm = np.gradient(sk, axis=0); nrm /= np.linalg.norm(nrm, axis=1)[:, None]; nrm = np.column_stack([nrm[:, 1], -nrm[:, 0]])
    Q2 = Ld["T"][..., 2].astype(np.float32); rq = lambda p: abs(float(bil(Q2, p[0], p[1])))
    taken = []                                                            # (centre, radius) of what is placed
    endc = WINDOW + wn[:2] * 29.0

    def free(c, r, lane):
        if kt.query(c)[0] < lane + r or rq(c) < 3.2 + r / 30: return False
        if np.hypot(*(c - endc)) < 120 + r: return False
        return all(np.hypot(*(c - q)) > r + rr + 6 for q, rr in taken)

    def put_house(c, ex, seed, big=1.0):
        W, D = rng.uniform(26, 36) * big, rng.uniform(34, 50) * big; Hw = rng.choice([18., 20., 22., 28.]); rise = W / 2 * rng.uniform(.55, .85)
        B.house(c, ex, float(Z(*c)), W, D, Hw, rise, seed, chim=(rng.uniform(-.3, .3) * W, rng.uniform(.05, .3) * D) if rng.random() < .6 else None)
        taken.append((c, .5 * math.hypot(W, D))); lit.append((c, .5 * math.hypot(W, D)))
        if rng.random() < .7:
            q = c - ex * rng.uniform(-1, 1) * W * .5 + np.array([-ex[1], ex[0]]) * (-D * .5 - rng.uniform(8, 16))
            lamps.append((*q, float(Z(*q)) + rng.uniform(10, 14)))

    def along(f, lat):
        i = int(np.clip(np.searchsorted(ks, f * ks[-1]), 0, len(sk) - 1)); return sk[i] + nrm[i] * lat, i
    # hamlets on her way, one side then the other; farms between; lit windows and lamps
    for k, f in enumerate((.06, .20, .34, .47, .61, .75, .87)):
        sg = 1 if k % 2 else -1; c0, i = along(f, sg * rng.uniform(110, 170)); tries = 0; n = rng.integers(5, 10)
        while n > 0 and tries < 70:
            tries += 1; c = c0 + rng.normal(0, 62, 2)
            ex = np.array([nrm[i][1], -nrm[i][0]]) if rng.random() < .5 else nrm[i] * 1.0; tw = rng.uniform(-.25, .25)
            ex = ex @ np.array([[math.cos(tw), -math.sin(tw)], [math.sin(tw), math.cos(tw)]])
            if free(c, 24, 58): put_house(c, ex, rng.random()); n -= 1
    for f in np.arange(.02, .97, .04):                                    # farms
        sg = rng.choice([-1, 1]); c, i = along(f + rng.uniform(-.012, .012), sg * rng.uniform(95, 480))
        if free(c, 26, 70): ang = rng.uniform(0, 2 * math.pi); put_house(c, np.array([math.cos(ang), math.sin(ang)]), rng.random(), big=rng.uniform(.9, 1.2))
    for f in np.arange(.03, .965, .028):                                  # single houses close by her way, so roofs and windows stream past
        if rng.random() < .3: continue
        sg = rng.choice([-1, 1]); c, i = along(f + rng.uniform(-.008, .008), sg * rng.uniform(84, 140))
        ex = np.array([nrm[i][1], -nrm[i][0]]) if rng.random() < .5 else nrm[i] * 1.0
        if free(c, 22, 60): put_house(c, ex, rng.random(), big=rng.uniform(.85, 1.05))
    trees = []
    for f0 in np.arange(.0, .98, .07):                                    # hedgerows along her way, one side at a time
        sg = rng.choice([-1, 1]); lat = sg * rng.uniform(52, 84); f = f0 + rng.uniform(0, .02); f1 = f + rng.uniform(.025, .06)
        while f < f1:
            c, i = along(f, lat + rng.normal(0, 4)); trees.append((c, rng.uniform(26, 42), rng.uniform(9, 14), rng.random() < .25)); f += rng.uniform(17, 26) / ks[-1]
    for _ in range(34):                                                    # clumps and small woods
        c0, i = along(rng.uniform(0, .97), rng.choice([-1, 1]) * rng.uniform(110, 700))
        for _ in range(rng.integers(6, 26)): trees.append((c0 + rng.normal(0, 55, 2), rng.uniform(28, 48), rng.uniform(10, 16), rng.random() < .45))
    for c, r in list(taken):                                              # a tree or two by each house
        for _ in range(rng.integers(1, 3)): a_ = rng.uniform(0, 2 * math.pi); trees.append((c + np.array([math.cos(a_), math.sin(a_)]) * (r + rng.uniform(8, 20)), rng.uniform(30, 46), rng.uniform(10, 15), rng.random() < .3))
    for c, h, r, con in trees:
        if kt.query(c)[0] < 46 + r * .5 or rq(c) < 3.0 + r / 30 or np.hypot(*(c - endc)) < 95: continue
        if any(np.hypot(*(c - q)) < rr + r * .6 for q, rr in taken): continue
        B.tree(c, float(Z(*c)), h, r, rng.random(), kind=1 if con else 0)
    # the house at the end: its front (a gable end) faces her thread; one window lit, a door, a chimney, trees, a fence, a path
    ey = wn[:2]; ex = np.array([ey[1], -ey[0]]); zg = zW; Wd, Dp, Hw, rise = 46., 58., 26., 24.
    hc = WINDOW + ey * (Dp / 2); B.house(hc, ex, zg, Wd, Dp, Hw, rise, .4321, chim=(-10.5, -Dp / 2 + 13), wall=7)
    fr = np.array([*WINDOW, zg]) - np.array([*ey, 0.]) * .35; X3 = np.array([*ex, 0.])
    B.quad([fr + X3 * -6.5 + (0, 0, WIN_Y - 6.5), fr + X3 * 6.5 + (0, 0, WIN_Y - 6.5), fr + X3 * 6.5 + (0, 0, WIN_Y + 6.5), fr + X3 * -6.5 + (0, 0, WIN_Y + 6.5)],
           (5, .5, 0, 0), [(0, 0), (1, 0), (1, 1), (0, 1)], n=-np.array([*ey, 0.]))
    B.quad([fr + X3 * 10 + (0, 0, 0), fr + X3 * 17 + (0, 0, 0), fr + X3 * 17 + (0, 0, 17.5), fr + X3 * 10 + (0, 0, 17.5)], (6, .5, 0, 0),
           [(0, 0), (1, 0), (1, 1), (0, 1)], n=-np.array([*ey, 0.]))
    for c, h, r, kd in ((-42, 64, 19, 0), (46, 76, 12, 1), (27, 62, 18, 0), (-64, 52, 14, 1)):
        p = WINDOW + ex * c + ey * (10 if abs(c) < 30 else rng.uniform(-6, 18)); p = p + ey * (Dp * .9 if abs(c) < 30 else 0)
        B.tree(p, float(Z(*p)), h, r, .77 + c * .001, kind=kd)
    fy = -30.0; posts = [x for x in np.arange(-52, 53, 8.0) if not 8.5 < x < 18.5]
    for x in posts:
        p = WINDOW + ex * x + ey * fy; B.box(p, ex, ey, .65, .65, float(Z(*p)), float(Z(*p)) + 10.5, (3, .1, 0, 0))
    for x0, x1 in ((-52, 8), (18.5, 52)):
        p = WINDOW + ex * ((x0 + x1) / 2) + ey * fy; z = float(Z(*p))
        for zz0 in (4.2, 8.2): B.box(p, ex, ey, (x1 - x0) / 2, .4, z + zz0, z + zz0 + .9, (3, .2, 0, 0))
    path = (*(WINDOW + ex * 13.5 + ey * -.5), *(WINDOW + ex * 15 + ey * -95))
    obj = B.array()
    # the lights: the towns as before (sp.people), lifted onto the land, in lamp colours; none in the river or on her way
    G, C, R = sp.people(); keep = (np.abs(bil(Q2, G[:, 0], G[:, 1])) > 3.4) & (kt.query(G[:, :2])[0] > 520) & (bil(H, G[:, 0], G[:, 1]) < 1500)
    G, C, R = G[keep], C[keep], R[keep]; prng = np.random.default_rng(16)
    pal = np.array([(1.0, .80, .50), (1.0, .91, .76), (.66, 1.0, .72), (1.0, .60, .74), (.80, .90, 1.0)])
    ci = prng.choice(5, len(G), p=[.36, .30, .09, .09, .16]); Cl = pal[ci] * C.max(1)[:, None]
    G = np.column_stack([G[:, :2], Z(G[:, 0], G[:, 1]) + 6])
    lp = np.array(lamps); lc = pal[prng.choice(5, len(lp), p=[.45, .33, .08, .08, .06])] * prng.uniform(1.4, 2.6, len(lp))[:, None]
    G = np.vstack([G, lp]); Cl = np.vstack([Cl, lc]); R = np.concatenate([R, prng.uniform(2.0, 2.8, len(lp))])
    # light on the ground: the towns (wide), and along her way the lamps' pools and the lit windows' spill
    dens = density(G, Cl)
    d2 = np.zeros((1024, 1024, 3), np.float32); x0, y0, w, h = D2
    for (px, py, pz), col in zip(lp, lc):
        i, j = int((py - y0) / h * 1024), int((px - x0) / w * 1024)
        if 0 <= i < 1024 and 0 <= j < 1024: d2[i, j] += col * .9
    for c, r in lit:
        i, j = int((c[1] - y0) / h * 1024), int((c[0] - x0) / w * 1024)
        if 0 <= i < 1024 and 0 <= j < 1024: d2[i, j] += np.array(LAMPC) * .7
    d2 = cv2.GaussianBlur(d2, (0, 0), 2.6) * 30 + cv2.GaussianBlur(d2, (0, 0), 9) * 9
    return dict(mU=me.U, mV=me.V, mZ=me.Z, mverts=me.verts, midx=me.idx, paper=np.array(paper), Pt=Pt, cum=cum, npap=npap, W3=W3, wn=wn, obj=obj,
                path=np.array(path), G=G, Cl=Cl, R=R, dens=dens, dens2=d2.astype(np.float16), dh=dh, side=side, ex=ex, ey=ey, zW=zW)


def density(G, Cl):
    """The towns' light on the land, near (r) and wide (g), over sp.DBOX."""
    n = 1024; x0, y0, w, h = sp.DBOX; a = np.zeros((n, n), np.float32)
    ix = ((G[:, 0] - x0) / w * n).astype(int); iy = ((G[:, 1] - y0) / h * n).astype(int); ok = (ix >= 0) & (ix < n) & (iy >= 0) & (iy < n)
    np.add.at(a, (iy[ok], ix[ok]), Cl[ok].mean(1))
    r = cv2.GaussianBlur(a, (0, 0), 1.6); g = cv2.GaussianBlur(a, (0, 0), 9)
    return np.dstack([r / np.percentile(r[r > 0], 99.5), g / np.percentile(g[g > 0], 99.5)]).astype(np.float16)


def hue(k, s=.72):
    """The k-th thread's own colour: round the wheel by the golden angle, past yellow-green, cyan, blue, violet to pink (never red or amber)."""
    hh = .15 + (k * .618034 % 1) * .78; i = int(hh * 6) % 6; f = hh * 6 - int(hh * 6); p, q, t = 1 - s, 1 - s * f, 1 - s * (1 - f)
    return np.array([(1, t, p), (q, 1, p), (p, 1, t), (p, q, 1), (t, p, 1), (1, p, q)][i])


# ---- GL: the passes of the coloured night ------------------------------------------------------------------------------
class NightGL:
    def __init__(s, g):
        c = g.c; W = world(); src = (SH / "page_land.glsl").read_text(); d = lambda k: src.replace("#version 450", "#version 450\n#define " + k, 1)
        s.g = g; s.p = {k: g.prog(d(k + "_VERT"), d(k + "_FRAG")) for k in ("LAND", "OBJ", "SKY", "CAP", "THR", "GLT")}
        s.star = g.prog(QUAD, d("STAR")); s.vstar = g.quad(s.star); s.vsky = c.vertex_array(s.p["SKY"], [])
        me = W["mesh"]; s.vland = c.vertex_array(s.p["LAND"], [(c.buffer(me.verts.tobytes()), "3f", "p")], c.buffer(me.idx.tobytes()))
        s.vobj = c.vertex_array(s.p["OBJ"], [(c.buffer(W["obj"].tobytes()), "3f 3f 4f 2f", "p", "n", "a", "b")])
        s.landT = g.tex(W["land"]["T"], "f2", mip=True, aniso=1.0); s.dens = g.tex(W["dens"], "f2", mip=False); s.dens2 = g.tex(W["dens2"], "f2", mip=False)
        s.gT = c.texture((1024, 1024), 4, dtype="f2"); s.gT.filter = (moderngl.LINEAR, moderngl.LINEAR); s.gT.repeat_x = s.gT.repeat_y = False; s.gF = c.framebuffer([s.gT])
        s.buf = {}

    def dyn(s, k, data, fmt, names):
        data = np.ascontiguousarray(data, "f4"); b = s.buf.get(k)
        if b is None or b[0].size < data.nbytes:
            bb = s.g.c.buffer(reserve=max(data.nbytes, 1 << 20) * 2); s.buf[k] = b = (bb, s.g.c.vertex_array(s.p[k], [(bb, fmt, *names)]))
        b[0].write(data.tobytes()); return b[1]

    def glt(s, thr, gain=1.0):
        """The threads' light on the land below them, drawn from above into a map: wide and dim under the high arcs, bright where they come down."""
        c = s.g.c; s.gF.use(); s.gF.clear(0, 0, 0, 0); V = []
        Z = world()["Z"]
        for P, _, C in thr:
            P = np.asarray(P, float)
            if len(P) < 2: continue
            H = np.maximum(P[:, 2] - Z(P[:, 0], P[:, 1]), 0); w = 40 + .45 * H                  # none under the page itself, where they all begin
            I = C * (gain / (1 + (H / 250) ** 1.5) * ss_(500, 2200, np.hypot(P[:, 0], P[:, 1])))[:, None]
            T = np.gradient(P[:, :2], axis=0); L = np.linalg.norm(T, axis=1); T = np.where(L[:, None] > 1e-6, T / np.maximum(L, 1e-9)[:, None], (1, 0))
            nn = np.column_stack([-T[:, 1], T[:, 0]]); a, b = P[:, :2] - nn * w[:, None], P[:, :2] + nn * w[:, None]
            q = np.stack([a[:-1], b[:-1], b[1:], a[:-1], b[1:], a[1:]], 1); s_ = np.array([-1, 1, 1, -1, 1, -1], float)
            cc = np.stack([I[:-1], I[:-1], I[1:], I[:-1], I[1:], I[1:]], 1)
            V.append(np.concatenate([q, np.broadcast_to(s_[None, :, None], (len(q), 6, 1)), cc], -1).reshape(-1, 6))
        if V:
            V = np.concatenate(V); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
            put(s.p["GLT"], gbox=GB); s.dyn("GLT", V, "3f 3f", ("p", "col")).render(moderngl.TRIANGLES, vertices=len(V)); c.disable(moderngl.BLEND)
        return len(V) > 0


def strips(threads, cam, h, px=5.0):
    """Threads as camera-facing strips at least px pixels (at 1080) to each side, brighter in the middle: vertices (n, 7)."""
    V = []; k = h * .5 * cam.lens
    for P, W, C in threads:
        P = np.asarray(P, float)
        if len(P) < 2: continue
        T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]
        sd = np.cross(T, P - cam.eye); sd /= np.maximum(np.linalg.norm(sd, axis=1), 1e-9)[:, None]
        dep = np.maximum((P - cam.eye) @ cam.f, .5); We = np.maximum(W, px * h / 1080 * dep / k)
        a, b = P - sd * We[:, None], P + sd * We[:, None]
        q = np.stack([a[:-1], b[:-1], b[1:], a[:-1], b[1:], a[1:]], 1); s_ = np.array([-1, 1, 1, -1, 1, -1], float)
        cc = np.stack([C[:-1], C[:-1], C[1:], C[:-1], C[1:], C[1:]], 1); ok = (dep[:-1] > 1) | (dep[1:] > 1)
        V.append(np.concatenate([q, np.broadcast_to(s_[None, :, None], (len(q), 6, 1)), cc], -1)[ok].reshape(-1, 7))
    return np.concatenate(V) if V else np.zeros((0, 7))


class NightPage(Page):
    """shots_page's Page, drawing the coloured night round its sheets."""
    def __init__(s, g):
        super().__init__(g); s.ng = NightGL(g)

    def render(s, fbo, S, j):
        g = s.g; c = g.c; cam = S["cam"]; asp = g.w / g.h; Mc = mat4(cam.mat(asp, j)); ng = s.ng; nt = S["night"]; W = world()
        Sp, Sn = S.get("_p", S), S.get("_n", S); MP, MN = mat4(Sp["cam"].mat(asp)), mat4(Sn["cam"].mat(asp))
        gon = nt.get("glt") is not None and ng.glt(nt["glt"], nt.get("gltGain", 1.0))
        s.scene.use(); s.scene.color_mask = ((True,) * 4, (True,) * 4); s.scene.clear(0, 0, 0, 1e5, depth=1.0)
        c.disable(moderngl.BLEND | moderngl.CULL_FACE); c.enable(moderngl.DEPTH_TEST)
        com = dict(cam=Mc, camP=MP, camN=MN, eye=cam.eye, camF=cam.f, scrn=(g.w, g.h), rt=cam.r, upv=cam.u, lens=cam.lens, aspect=asp, T=float(S.get("_t", 0.0)))
        gd = nt.get("ground", {}); lamp = nt.get("lamp", (0, 0, -1e5, 0)); U = {**com, **SKY, "dbox": sp.DBOX, "d2box": D2, "gbox": GB,
             "glowK": gd.get("glowK", .8), "fieldK": gd.get("fieldK", 1.0), "fieldS": gd.get("fieldS", 0.0), "baseK": gd.get("baseK", 1.0),
             "riverK": gd.get("riverK", 1.0), "d2K": nt.get("d2K", 1.0), "gltK": nt.get("gltK", 1.0) if gon else 0.0, "lamp": lamp, "lampN": nt.get("lampN", (0, 1, 0))}

        for k in ("LAND", "OBJ"):
            p = ng.p[k]
            for i, (nm, t) in enumerate((("landT", ng.landT), ("dens", ng.dens), ("dens2", ng.dens2), ("glt", ng.gT))):
                t.use(i)
                if nm in p: p[nm] = i
            put(p, **U, lbox=LB, path=W["path"], pathW=3.6, winK=nt.get("winK", 0.0), winC=LAMPC)
            (ng.vland if k == "LAND" else ng.vobj).render(moderngl.TRIANGLES)
        lt = {**LIGHT, **S.get("light", {})}; kd = np.asarray(lt["keyD"], float); kd /= np.linalg.norm(kd); fd = np.asarray(lt["fillD"], float); fd /= np.linalg.norm(fd)
        kp = {sh.get("key", i): sh for i, sh in enumerate(Sp["sheets"])}; kn = {sh.get("key", i): sh for i, sh in enumerate(Sn["sheets"])}
        for i, sh in enumerate(S["sheets"]):
            k = sh.get("key", i); s.sheet(sh, kp.get(k, sh), kn.get(k, sh), com, cam, asp, lt, kd, fd)
        c.depth_func = "<="; put(ng.p["SKY"], **U, jit=j); ng.vsky.render(moderngl.TRIANGLES, vertices=3); c.depth_func = "<"
        if nt.get("caps") is not None or nt.get("thr") is not None:
            c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.scene.color_mask = ((True, True, True, False), (False,) * 4); s.scene.depth_mask = False
            if nt.get("thr") is not None and len(nt["thr"]):
                put(ng.p["THR"], **com, core=nt.get("core", 14.0)); ng.dyn("THR", nt["thr"], "3f 4f", ("p", "a")).render(moderngl.TRIANGLES, vertices=len(nt["thr"]))
            if nt.get("caps") is not None and len(nt["caps"]):
                put(ng.p["CAP"], **com); ng.dyn("CAP", nt["caps"], "3f 3f 3f", ("p", "a", "col")).render(moderngl.TRIANGLES, vertices=len(nt["caps"]))
            c.disable(moderngl.BLEND); s.scene.depth_mask = True; s.scene.color_mask = ((True,) * 4, (True,) * 4)
        fbo.use(); c.disable(moderngl.DEPTH_TEST); s.ct.use(0); s.vt.use(1); s.dof["sc"] = 0; s.dof["vt"] = 1
        fdist, K = S.get("dof", (cam.dist, 0.0)); k = g.h / 1080
        put(s.dof, px=(1 / g.w, 1 / g.h), fd=fdist, K=K * k, maxR=S.get("maxR", 40.0) * k, rot=(j[0] * g.w * 3.7 + j[1] * g.h * 5.3) * 2.4 + 1.0, velK=S.get("velK", 1.0))
        s.vdof.render(moderngl.TRIANGLES, 3)
        sk = S.get("stars", 1.0)
        if sk > 0:
            c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE; s.ct.use(0)
            put(ng.star, **com, **SKY, sc=0, jit=j, starK=sk, starPx=S.get("starPx", .8) * max(k, .6))
            ng.vstar.render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)


# ---- the grade ---------------------------------------------------------------------------------------------------------
CURVE = (1.6, .25)              # strength, pivot: the shade a little deeper and the lit things a little higher, whites kept
CA = {}                         # where a frame needs it, a stronger curve (build_ae3.py), so its mean and its lights both sit in the brief
LIFT = dict(fieldK=1.7, fieldS=.25, baseK=1.45, riverK=1.5)   # 09-02, 09-03 seen from high: fields and open ground about a quarter lighter
# each shot's exposure through time (night_measure2.py, build_ae.py): per moment the one nearest 1 that keeps the graded frame
# inside mean 42..53.5, p90 >= 83, p99 135..220 at 960x540, smoothed
AE_PTS = {
    "v2-09-02": [(2.0, 0.734), (2.083, 0.779), (2.167, 0.826), (2.25, 0.877), (2.333, 0.93), (2.417, 0.987), (2.5, 1.0), (2.583, 1.0), (2.667, 1.0), (2.75, 1.0), (2.833, 1.0), (2.917, 1.0), (3.0, 1.0), (3.083, 1.0), (3.167, 1.0), (3.25, 1.0), (3.333, 1.0), (3.417, 1.0), (3.5, 1.0), (3.583, 1.0), (3.667, 1.0), (3.75, 1.0)],
    "v2-09-03": [(0.0, 1.0), (0.083, 1.0), (0.167, 1.0), (0.25, 1.0), (0.333, 1.0), (0.417, 1.0), (0.5, 1.0), (0.583, 1.0), (0.667, 1.0), (0.75, 1.0), (0.833, 1.0), (0.917, 0.999), (1.0, 0.997), (1.083, 0.993), (1.167, 0.985), (1.25, 0.973), (1.333, 0.956), (1.417, 0.938), (1.5, 0.924), (1.583, 0.916), (1.667, 0.914), (1.75, 0.918), (1.833, 0.927), (1.917, 0.94), (2.0, 0.954), (2.083, 0.969), (2.167, 0.982), (2.25, 0.991), (2.333, 0.997), (2.417, 0.999), (2.5, 1.0), (2.583, 1.0), (2.667, 1.0), (2.75, 1.0), (2.833, 1.0), (2.917, 1.0), (3.0, 1.0)],
    "v2-09-04": [(0.0, 1.0), (0.083, 1.0), (0.167, 1.0), (0.25, 1.0), (0.333, 1.0), (0.417, 1.0), (0.5, 1.0), (0.583, 1.0), (0.667, 1.0), (0.75, 1.0), (0.833, 1.0), (0.917, 1.0), (1.0, 1.0), (1.083, 0.999), (1.167, 0.998), (1.25, 0.994), (1.333, 0.993), (1.417, 0.999), (1.5, 1.009), (1.583, 1.006), (1.667, 0.978), (1.75, 0.924), (1.833, 0.871), (1.917, 0.869), (2.0, 0.916), (2.083, 0.925), (2.167, 0.915), (2.25, 0.905), (2.333, 0.902), (2.417, 0.909), (2.5, 0.924), (2.583, 0.944), (2.667, 0.965), (2.75, 0.983), (2.833, 0.994), (2.917, 1.0), (3.0, 1.003), (3.083, 1.006), (3.167, 1.01), (3.25, 1.013), (3.333, 1.014), (3.417, 1.014), (3.5, 1.012), (3.583, 1.01), (3.667, 1.011), (3.75, 1.018), (3.833, 1.034), (3.917, 1.058), (4.0, 1.089), (4.083, 1.123), (4.167, 1.148), (4.25, 1.149), (4.333, 1.121), (4.417, 1.077), (4.5, 1.038), (4.583, 1.014), (4.667, 1.004), (4.75, 1.001), (4.833, 1.0), (4.917, 1.0), (5.0, 1.0), (5.083, 1.0), (5.167, 1.0), (5.25, 1.0), (5.333, 1.0), (5.417, 1.0), (5.5, 1.0)],
    "v2-09-05": [(0.0, 1.0), (0.083, 1.0), (0.167, 0.999), (0.25, 0.995), (0.333, 0.987), (0.417, 0.974), (0.5, 0.959), (0.583, 0.944), (0.667, 0.927), (0.75, 0.89), (0.833, 0.885), (0.917, 0.931), (1.0, 0.98), (1.083, 0.994), (1.167, 0.999), (1.25, 1.0)],
}
AE = {k: Track(*v) for k, v in AE_PTS.items()}
MEASURE = False                 # set by night_measure.py: hand back the light and the grade's weight instead of a picture


def shoulder(im, s, k=.70, c=.80):
    """A soft shoulder over the top of the range (s 0..1): whites roll off toward about 222 instead of running into the clip."""
    if s <= 0: return im
    x = im.astype(np.float32) / 255; h = (1 - k) * c; y = np.where(x > k, k + h * (1 - np.exp(-(x - k) / h)), x)
    return (np.clip(x + s * (y - x), 0, 1) * 255 + .5).astype(np.uint8)


def graded(shot, t, hdr, fin, w, sh=0.0):
    """The finished frame: the shot's own finish with the measured exposure and the curve, both weighted by w (0 on the page)."""
    if MEASURE: return {"hdr": hdr, "finish": fin, "w": w, "sh": sh}
    k = AE[shot](t) ** w if shot in AE else 1.0; im = finish(hdr, round(t * FPS), **{**fin, "exposure": fin.get("exposure", 1.0) * k})
    if w <= 0: return {"img": shoulder(im, sh)}
    a, p = CURVE; a = float(CA[shot](t)) if shot in CA else a; x = im.astype(np.float32) / 255; x += a * w * (x - p) * x * (1 - x) ** 2
    return {"img": shoulder((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), sh)}


# ---- the shots ---------------------------------------------------------------------------------------------------------
def night_page(P):
    return P.card("B"), flat(-450, 290, HP)


ORB_H = 1900.0 / 3200.0                                            # the high view, lower than the page shots' own: the sky over the far ridges in frame


def orbit(phi, k=1.0, h=1.0):
    e, t = sp.orbit(phi, k, h); e[2] *= ORB_H; return e, t


def page_lights(P, shot, dur):
    """09-02: the page folds light out of itself; the points fly out in many colours and become lights over the country."""
    when, someone, shares, child = (word(shot, "09.02", k) for k in ("when", "someone", "shares", "child"))
    C, M = night_page(P); W = world(); G, Cl, Rl = W["lights"]; N = len(G); rng = np.random.default_rng(12)
    src = np.column_stack([np.where(rng.uniform(0, 1, N) < .45, rng.normal(450, 60, N), rng.uniform(40, 860, N)).clip(20, 880), rng.uniform(30, 550, N)])
    dist = np.hypot(G[:, 0], G[:, 1]); te = shares + .05 + 1.0 * (rng.uniform(0, 1, N) ** 1.3) * .75 + .25 * np.clip(dist / 30000, 0, 1)
    fd = .5 + .95 * np.sqrt(np.clip(dist / 30000, 0, 1)); tl = te + fd
    Cf = np.array([hue(k, rng.uniform(.55, .85)) for k in range(N)]) * np.clip(Cl.max(1), .6, 3.0)[:, None] * 1.25   # in flight: every colour
    E2 = Track((0, (0., -650., HP + 880)), (shares, (0., -600., HP + 830)), (child, (0., -2700., 2900.)), (dur, orbit(0)[0]))
    T2 = Track((0, (0., 40., HP)), (shares, (0., 40., HP)), (child, (0., 4500., 600.)), (dur, orbit(0)[1]))   # the afterglow stays in frame on the way up

    def folded(t): return .62 * io(cl((t - someone) / .7), 2) * (1 - io(cl((t - child + .3) / 1.0), 2))

    def src_world(t):
        fa = folded(t); x = src[:, 0] - 450; xr = np.where(x > 0, x * math.cos(fa), x); zr = np.where(x > 0, x * math.sin(fa), 0)
        return np.column_stack([xr, -src[:, 1] + 290, HP + zr + 2])

    def pos(t):
        S0 = src_world(t); u = np.clip((t - te) / fd, 0, 1); s = u * u * (3 - 2 * u)
        mid = (S0 + G) / 2 + np.column_stack([np.zeros(N), np.zeros(N), 260 + .20 * np.hypot(*(G - S0)[:, :2].T)])
        p = (1 - s)[:, None] ** 2 * S0 + 2 * (s * (1 - s))[:, None] * mid + s[:, None] ** 2 * G
        I = np.where(t < te, 0.0, np.where(t < tl, 1.25, 1.0)) + 2.2 * np.clip(1 - (t - tl) / (14 / FPS), 0, 1) * (t >= tl) * np.clip((t - tl) / (3 / FPS), 0, 1)
        k = np.clip((t - tl) / .45, 0, 1)[:, None]; return p, I, Cf * (1 - k) + Cl * k

    def swung(t):
        # it opens travelling: at the cut the view is already swinging round the page and down onto it, at full speed for .4 s,
        # easing to rest by 1.1 s, as the page folds
        a_, b_ = .40, 1.10; x = cl(t, 0, a_) + max(0.0, min(t, b_) - a_) - max(0.0, min(t, b_) - a_) ** 2 / (2 * (b_ - a_)); l = 1 - x / (a_ + (b_ - a_) / 2)
        E, T = E2(t), T2(t); v = E - T; A = math.radians(30.0) * l; c, s_ = math.cos(A), math.sin(A)
        v = np.array([c * v[0] - s_ * v[1], s_ * v[0] + c * v[1], v[2]]) * (1 + .40 * l) + np.array([0, 0, 150. * l]); return T + v, T, -2.0 + 4.0 * l

    def scene(t):
        E_, T_, roll_ = swung(t); cam = look(E_, T_, 50.0, roll_, near=4, far=120000)
        glow = ss(when, shares, t) * (1 - .85 * ss(shares, child, t))
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, fold=(450, folded(t), 0, 0), grid=128,
                     glowR=(-40, -40, 980, 660), glowK=1.6 * glow, glowA=(1.0, .86, .66), glowB=(1.0, .84, .64), glowC=(1.0, .82, .62), rim=(1.0, .86, .62, .5 * glow))
        return dict(cam=cam, sheets=[sheet], dof=(mixf(depth(cam, (0, 40, HP)), depth(cam, (0, 6000, 0)), ss(shares, child, t)), mixf(10., 4., ss(shares, child, t))),
                    light=NIGHT_LIGHT, night=dict(ground=dict(glowK=.25 + .65 * ss(shares + .6, child + .6, t), **LIFT)), _t=t, stars=1.0 - .7 * ss(shares, shares + .3, t) * (1 - ss(child, dur, t)))

    def draw(fbo, tt, j):
        n = P._n; h = .25 / n / FPS; S = scene(tt); S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        p0, _, _ = pos(tt - h); p1, I, Cc = pos(tt + h); vis = I > 0
        S["night"]["caps"] = caps(p0[vis], p1[vis], Rl[vis] * np.where((tt > te) & (tt < tl), 1.4, 1.0)[vis], Cc[vis] * I[vis, None], S["cam"], P.g.h)
        P.render(fbo, S, j)

    def f(t, sub):
        fast = ss(shares - .2, shares + .2, t) * (1 - ss(child + .2, child + .8, t)); P._n = subs(sub, fast)
        return graded(shot, t, P.g.frame(draw, t, P._n, .5), dict(exposure=1.0, glow=.20, vig=.30, grain=.010), ss(shares + .3, shares + 1.0, t),
                      sh=ss(.85, 1.05, t) * (1 - ss(1.85, 2.05, t)))          # the fold's blaze rolls off under the clip
    return f


def fan(n=34, seed=21):
    """The threads that fan out from the page to the lights: each its own colour."""
    W = world(); G = W["lights"][0]; M = W["M"]; rng = np.random.default_rng(seed); d = np.hypot(G[:, 0], G[:, 1])
    pick = rng.choice(np.where((d > 700) & (d < 21000))[0], n, replace=False); T = []
    for k, i in enumerate(pick):
        s0 = card_pt(M, (rng.uniform(80, 820), rng.uniform(60, 520))); e = G[i] + (0, 0, 2); L = np.linalg.norm(e - s0)
        h = 200 + .22 * L; c1 = s0 + np.array([0, 0, h * .9]) + (e - s0) * .25; c2 = e + np.array([0, 0, h * .7]) - (e - s0) * .2
        T.append(dict(P=bez(s0, c1, c2, e, np.linspace(0, 1, 44)), col=hue(k) * rng.uniform(.9, 1.2), i=i, L=L,
                      t0=rng.uniform(0, 1) ** 1.4, run=.45 + .7 * cl(L / 21000), stay=rng.uniform(0, 1) < .22, tf=rng.uniform(0, 1)))
    return T


def thread_cols(T, t, t_on, t_fade, t_lead=None, n_lead=0, w=2.4):
    """Each thread drawn to its head, its light flashing on arrival; then most dim, but none goes out."""
    out_, flash = [], {}
    for k_, th in enumerate(T):
        lead = t_lead is not None and k_ < n_lead; run = th["run"] * (1.7 if lead else 1.0)
        a = (t_lead + .12 * k_ if lead else t_on + th["t0"] * .55); u = out(cl((t - a) / run), 2.0)
        if u <= 0: continue
        keep = .34 + .30 * th["stay"]; fade = 1 - (1 - keep) * ss(t_fade + th["tf"] * .6, t_fade + th["tf"] * .6 + .38, t)
        q = u * 43; k = min(int(q), 42); Pk = np.vstack([th["P"][:k + 1], th["P"][k] + (th["P"][k + 1] - th["P"][k]) * (q - k)])
        s = np.linspace(0, 1, len(Pk)); I = (.55 + .45 * s ** 1.5) * fade * 1.3
        out_.append((Pk, np.full(len(Pk), w), th["col"][None] * I[:, None]))
        arr_ = t - a - run
        if arr_ > 0: flash[th["i"]] = 3.0 * contact(arr_, 4, 16) + .9 * fade
    return out_, flash


def threads_fan(P, shot, dur):
    """09-03: threads fan out from the page to the lights, each its own colour, their light on the land below; most dim."""
    hoping, reach, whos, seen = (word(shot, "09.02", k) for k in ("hoping", "reach", "whos", "seen"))
    C, M = night_page(P); T = fan(); G, Cl, Rl = world()["lights"]
    ph = Track((0, 0.), (.7, 10.), (dur, 32.)); kk = Track((0, 1.0), (dur, .85)); hh = Track((0, 1.0), (dur, .88))   # the orbit is quicker at the cut

    def scene(t):
        cam = look(*orbit(ph(t), kk(t), hh(t)), 50.0, -2.0 + 3 * ss(0, dur, t), near=4, far=120000)
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, rim=(1.0, .86, .62, .22 * contact(t - hoping, 4, 16) + .3 * contact(t - reach + .3, 5, 20) + .08))
        return dict(cam=cam, sheets=[sheet], dof=(depth(cam, (0, 6000, 0)), 3.0), light=NIGHT_LIGHT, night=dict(ground=dict(glowK=.9, **LIFT)), _t=t)

    def draw(fbo, tt, j):
        S = scene(tt); h = .25 / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        thr, fl = thread_cols(T, tt, reach - .1, whos - .05, hoping + .02, 5); thr = [(a, b, c * .78) for a, b, c in thr]; F = np.zeros(len(G))
        for i, v in fl.items(): F[i] = v
        S["night"].update(thr=strips(thr, S["cam"], P.g.h, 6.5), glt=thr, gltK=.26, core=12.0, caps=caps(G, G, Rl, Cl * (1 + F)[:, None], S["cam"], P.g.h))
        P.render(fbo, S, j)

    def f(t, sub):
        fast = ss(reach - .1, reach + .1, t) * (1 - ss(seen, seen + .3, t)) * .5; P._n = subs(sub, fast)
        return graded(shot, t, P.g.frame(draw, t, P._n, .5), dict(exposure=.93, glow=.16, vig=.30, grain=.010), 1.0)
    return f


def her_ribbon(Pt, cum, s0, s1, w=1.2, k=1.0, head=True):
    m = (cum >= s0) & (cum <= s1); Q = Pt[m]
    if s1 < cum[-1]: Q = np.vstack([Q, at_len(Pt, cum, s1)[0]])
    if len(Q) < 2: return [], None
    I = np.full(len(Q), 1.15 * k); return [(Q, np.full(len(Q), w), np.array(SIGNAL)[None] * I[:, None])], (Q[-1] if head else None)


def ride_out(P, shot, dur):
    """09-04: one thread is orange; ride it low over fields, trees and lit roofs to one house with a gold window."""
    one, stories, reached, family, player, game = (word(shot, "09.03", k) for k in ("one", "stories", "reached", "family", "player", "game"))
    C, M = night_page(P); W = world(); T = fan(); G, Cl, Rl = W["lights"]; paper, Pt, cum, npap = W["paper"], W["Pt"], W["cum"], W["npap"]
    Lp = cum[npap]; Lt = cum[-1]; W3 = W["W3"]; wn = W["wn"]
    sh_ = Track((0, 0.), (one, 0.), (one + .22, Lp), (reached, Lp + 1400), (family, Lt * .42), (player, Lt * .78), (game - .25, Lt - 30), (game, Lt))
    lag = Track((0, 600.), (stories, 360.), (reached, 210.), (player, 170.), (game, 140.), (dur, 124.))
    wide = Track((0, 0.), (one + .25, 0.), (stories + .3, 1.0))
    ph = Track((0, 32.), (stories, 40.)); kk = Track((0, .85), (stories, .50)); hh = Track((0, .88), (stories, .42))
    r3, w3 = word("v2-09-03", "09.02", "reach"), word("v2-09-03", "09.02", "whos"); before, _ = thread_cols(T, 3.1, r3 - .1, w3 - .05, w=1.2)

    def ride_cam(t):
        sh = max(sh_(t) - lag(t), Lp + 10); e, tg = at_len(Pt, cum, sh); la = at_len(Pt, cum, min(sh + 420, Lt))[0]
        side = np.cross(tg, (0, 0, 1)); side /= max(np.linalg.norm(side), 1e-6); a = ss(game - .6, game + .3, t)
        b = ss(game - .5, game + .5, t); eye = e + np.array([0, 0, 16 + 10 * (1 - a) - 11 * b]) + side * (9 + 5 * b); tgt = la if t < game - .8 else la + (W3 + (0, 0, 9) - la) * ss(game - .8, game, t)
        tgt = tgt + np.array([0, 0, 90.]) * ss(one, one + .4, t) * (1 - ss(reached - .25, reached + .05, t))   # the dive looks less steeply down
        return eye, tgt

    def scene(t):
        w = io(wide(t), 2.2)
        if w < 1:
            e1, t1 = ride_cam(t); e0, t0 = orbit(ph(t), kk(t), hh(t)); e0[2] *= mixf(1.0, 1 / ORB_H, ss(0, stories, t))   # back to the page shots' height as it dives
            cam = look(e0 + (e1 - e0) * w, t0 + (t1 - t0) * w, mixf(50., 52., w), mixf(1., -4., w), near=1.5, far=120000)
        else:
            e1, t1 = ride_cam(t); cam = look(e1, t1, 52.0, -4 + 3 * ss(family, game, t), near=1.5, far=120000)
        shp = sh_(t); lk = (path_at(paper, min(shp, Lp)), 1.0 if shp > 0 else 0.0, 1.25)
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, line=paper, lineK=lk, rim=(1.0, .86, .62, .08), dim=1 - .65 * ss(one, one + .45, t))   # the page gives way as the view leaves it
        arrive = t - game; wk = 1.0 + 2.0 * contact(arrive, 4, 18) + .5 * ss(0, .4, arrive)
        fz = depth(cam, at_len(Pt, cum, min(sh_(t), Lt))[0]) if w > .5 else depth(cam, (0, 6000, 0))
        return dict(cam=cam, sheets=[sheet], dof=(fz, mixf(3., 2.5, w)), light=NIGHT_LIGHT, maxR=30., _t=t, stars=1.0 - .8 * ss(one, stories + .3, t) * (1 - ss(reached, family, t)),
                    night=dict(ground=dict(glowK=.9), lamp=(*(W3 - wn * 1.0), 1.6 * wk), lampN=tuple(-wn), winK=1.25 * wk))

    def draw(fbo, tt, j):
        S = scene(tt); h = .25 / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        thr = [(a, b, c * (1 - .82 * ss(0, 1.5, tt))) for a, b, c in before]
        rk = ss(one, stories, tt) * (1 - ss(game - .4, game, tt))                       # her line bolder and hotter while it rides
        dk = ss(stories + .12, stories + .19, tt) * (1 - ss(reached - .06, reached + .08, tt))   # and more again where the dive is darkest
        shp = sh_(tt); her, hd = her_ribbon(Pt, cum, Lp, shp, k=1 + .8 * rk + .5 * dk) if shp > Lp else ([], None)
        S["night"].update(thr=np.concatenate([strips(thr, S["cam"], P.g.h, 3.5), strips(her, S["cam"], P.g.h, 5.0 + 4.0 * rk + 3.0 * dk)]), glt=thr, gltK=.3, core=14.0 - 7.0 * rk - 2.0 * dk)
        cps = [caps(G, G, Rl, Cl, S["cam"], P.g.h)]
        if hd is not None and shp < Lt - 1: cps.append(caps(hd[None], hd[None], np.array([5.0]), np.array(SIGNAL)[None] * 2.2, S["cam"], P.g.h))
        S["night"]["caps"] = np.concatenate(cps); P.render(fbo, S, j)

    def f(t, sub):
        fast = ss(one, stories, t) * (1 - ss(game - .5, game, t)); P._n = subs(sub, fast)
        k = ss(game - .5, game, t)
        return graded(shot, t, P.g.frame(draw, t, P._n, .5), dict(exposure=mixf(.92, 1.0, k), glow=mixf(.16, .20, k), vig=.30, grain=.010), 1.0)
    return f


def ride_back(P, shot, dur):
    """09-05: the same thread ridden back the other way through the same country, fast, to the page and her bar, glowing. Hold."""
    was, one, sent = (word(shot, "09.04", k) for k in ("was", "one", "sent"))
    C, M = night_page(P); W = world(); G, Cl, Rl = W["lights"]; paper, Pt, cum, npap = W["paper"], W["Pt"], W["cum"], W["npap"]; Lp = cum[npap]; Lt = cum[-1]
    hero = C["hero"]; hx, hy = (hero[0] + hero[2]) / 2, (hero[1] + hero[3]) / 2; bar = card_pt(M, (hx, hy)); W3 = W["W3"]; wn = W["wn"]
    sc = Track((0, Lt - 70.), (.35, Lt - 520.), (was - .35, Lp + 900.), (was + .05, Lp + 90.))
    land_ = Track((0, 0.), (was - .3, 0.), (was + .5, 1.0))
    endc = Camera(bar + np.array([60, -18, 0]), 860.0, 7.0, 46.0, 32.0, -2.5)

    def scene(t):
        s = sc(t); e, tg = at_len(Pt, cum, max(s, Lp + 20)); la = at_len(Pt, cum, max(s - 500, 0))[0]
        side = np.cross(tg, (0, 0, 1)); side /= max(np.linalg.norm(side), 1e-6)
        rise = ss(was - .80, was - .40, t)                                 # up over the page's edge, looking at it, to land on her bar
        e1 = e + np.array([0, 0, 18 + 640 * rise]) - side * 9; t1 = la + (bar - la) * rise - np.array([0, 0, 26.]) * (1 - rise); u = io(land_(t), 2.2); push = mixf(1.0, .95, ss(one, dur, t))
        cam = look(e1 + (endc.eye - e1) * u, t1 + (endc.at - t1) * u, mixf(54., 32., u), mixf(4., -2.5, u), near=1.5, far=120000) if u < 1 else \
            Camera(endc.at, endc.dist * push, 7.0, 46.0, 32.0, -2.5, near=4, far=120000)
        lk = (path_at(paper, Lp), 1.0, 1.25)
        sheet = dict(key="B", card="B", M=M, curl=(.03, .02, .3, 320), relief=.2, seed=1.0, line=paper, lineK=lk, heat=heat_of(t - one + .02, breathe=t))
        fz = depth(cam, la) if u < .5 else depth(cam, bar)
        return dict(cam=cam, sheets=[sheet], dof=(fz, mixf(4., 15., u)), light=NIGHT_LIGHT, maxR=34., _t=t, stars=1.0 - .8 * (1 - ss(was - .2, was + .4, t)),
                    night=dict(ground=dict(glowK=.9), lamp=(*(W3 - wn * 1.0), 1.9), lampN=tuple(-wn), winK=1.4 + 1.2 * (1 - ss(was - .4, was + .2, t))))

    def draw(fbo, tt, j):
        S = scene(tt); h = .5 * P._sh / P._n / FPS; S["_p"], S["_n"] = scene(tt - h), scene(tt + h)
        rc = 1 - ss(was - .4, was + .2, tt); her, _ = her_ribbon(Pt, cum, Lp, Lt, k=1 + 1.1 * rc, head=False)   # hotter and bolder while it races
        S["night"].update(thr=strips(her, S["cam"], P.g.h, 5.0 + 6.5 * rc), core=14.0 - 9.0 * rc, caps=caps(G, G, Rl, Cl * (1 + 2.4 * rc), S["cam"], P.g.h))
        P.render(fbo, S, j)

    def f(t, sub):
        fast = 1 - ss(was, was + .4, t); P._n = subs(sub, fast); k = ss(was - .4, was + .2, t); P._sh = mixf(.25, .5, k)   # a shorter shutter in the race, so the country reads
        return graded(shot, t, P.g.frame(draw, t, P._n, P._sh), dict(exposure=1.0, glow=.08, vig=mixf(.18, .28, k), grain=.010), 1 - ss(was - .5, was - .1, t))
    return f


SHOTS = {"v2-09-02": page_lights, "v2-09-03": threads_fan, "v2-09-04": ride_out, "v2-09-05": ride_back}
_P = {}


def make(shot, g, dur):
    if shot not in SHOTS: raise SystemExit(f"{shot}: not a night shot")
    if id(g) not in _P: _P[id(g)] = NightPage(g)
    return SHOTS[shot](_P[id(g)], shot, dur)
