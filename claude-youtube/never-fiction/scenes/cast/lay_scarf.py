"""A long soft scarf, wound once and a half round the neck over a finished coat, one end down behind the right shoulder.
Runs in the editor's solver environment (no Blender), after finish.py:

    $BE/venv/bin/python -B lay_scarf.py <character> <pose> [name of the outfit]

It is laid in its folds along a line round the neck, as hands would lay it, and let go: the cloth solver lets it sink and
bunch on one closed solid made of the body and the finished coat, collar included. Adds the scarf and its twisted fringe
to $CAST_OUT/cloth/<character>-<name or pose>-scarf-parts.npz, which dress.py brings into Blender.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scipy.optimize import brentq  # noqa: E402

import drape as D  # noqa: E402
import finish as F_  # noqa: E402
from patterns.cloth import Garment, Piece, line, resample  # noqa: E402
from patterns.wearer import OUT  # noqa: E402
from settle_hair import triangles  # noqa: E402
from solid import Field  # noqa: E402

SOFT = dict(weight=210, warp=30, weft=22, shear=9, bend=1.6, stretch=0.6)          # brushed wool, loosely woven
# wide, pleats: how the cloth is gathered; tall: height of the gathered roll; front, back: how long the two ends hang
LAID = {"maria": dict(wide=0.29, pleats=4, tall=0.115, front=0.36, back=0.33, start=150, stop=-402, nape=0.050, throat=-0.012)}
unit = F_.unit


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def profile(wide, tall, pleats):
    """Depth of the pleats so that the cloth's whole width fits in the roll: n(u), b(u) for u across the scarf."""
    u = np.linspace(-0.5, 0.5, 2001)

    def run(a):
        b, n = tall * u, a * np.sin(2 * np.pi * pleats * u)
        return np.hypot(np.diff(b), np.diff(n)).sum()
    a = brentq(lambda v: run(v) - wide, 0, wide) if tall < wide * 0.999 else 0.0
    b, n = tall * u, a * np.sin(2 * np.pi * pleats * u)
    L = np.r_[0, np.cumsum(np.hypot(np.diff(b), np.diff(n)))]
    return a, lambda w: (np.interp(w + wide / 2, L, n), np.interp(w + wide / 2, L, b))


def line_round(S, J, half, k):
    """The scarf's middle line: up from the left front, round the neck, and down behind the right shoulder."""
    nk, hd = np.array(J["neck_01"]), np.array(J["head"])
    lean = (hd - nk)[:2] / max(hd[2] - nk[2], 1e-6)

    def out_to(c, d, need, r0=0.03, r1=0.30):
        r = np.linspace(r0, r1, 140)
        h, _ = S.at(c + r[:, None] * d)
        free = h > need
        for i in range(len(r)):
            if free[i:i + 12].all():
                return r[i]
        return r1
    ph = np.radians(np.linspace(k["start"], k["stop"], 260))
    turn = np.linspace(0, 1, len(ph)) * (k["start"] - k["stop"]) / 360.0        # turns since the start
    z = nk[2] + k["nape"] * (1 + np.cos(ph)) / 2 + k["throat"] * (1 - np.cos(ph)) / 2
    second = smooth((turn - 0.90) / 0.22)                         # the outer turn lies over the inner, a little lower
    R = []
    for p, zz, m in zip(ph, z, second):
        c = np.array([nk[0] + lean[0] * (zz - nk[2]), nk[1] + lean[1] * (zz - nk[2]) + 0.002, zz])
        d = np.array([np.sin(p), np.cos(p), 0.0])
        R.append(c + d * (out_to(c, d, half + 0.004) + m * (2 * half + 0.004)) - [0, 0, 0.012 * m])
    R = np.array(R)
    for _ in range(25):                                            # a hand lays it in an even line
        R[1:-1] = 0.25 * R[:-2] + 0.5 * R[1:-1] + 0.25 * R[2:]

    def hang(P0, T0, long, x_to, sign):
        """On from a point of the neck line straight down over the chest or the back, just clear of the coat."""
        out, P, T = [], P0.copy(), T0.copy()
        for i in range(int(long / 0.006)):
            want = np.array([np.clip((x_to - P[0]) * 4, -0.5, 0.5), 0, -1.0])
            T = unit(T + 0.085 * (unit(want) - T))
            P = P + T * 0.006
            h, n = S.at(P[None])
            P = P + n[0] * (half + 0.005 - h[0]) * (1.0 if h[0] < half + 0.005 else 0.10)
            out.append(P.copy())
        return np.array(out)
    tail = hang(R[-1], unit(R[-1] - R[-4]), k["back"] + 0.05, -0.135, 1)
    head = hang(R[0], unit(R[0] - R[3]), k["front"] + 0.05, 0.085, -1)
    C = np.vstack([head[::-1], R, tail])
    for _ in range(12):
        C[1:-1] = 0.25 * C[:-2] + 0.5 * C[1:-1] + 0.25 * C[2:]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    n = int(L[-1] / 0.004)
    C = np.stack([np.interp(np.linspace(0, L[-1], n), L, C[:, i]) for i in range(3)], 1)
    return C, L[-1]


def pattern(S, J, k, spacing):
    half, _ = profile(k["wide"], k["tall"], k["pleats"])
    C, L = line_round(S, J, half, k)
    T = unit(np.gradient(C, axis=0))
    _, N = S.at(C)
    for _ in range(30):
        N[1:-1] = 0.25 * N[:-2] + 0.5 * N[1:-1] + 0.25 * N[2:]
    N = unit(N - T * (N * T).sum(1, keepdims=True))
    B = np.cross(N, T)
    s0 = np.linspace(0, L, len(C))
    W = k["wide"]
    at = lambda M, s: np.stack([np.interp(s, s0, M[:, i]) for i in range(3)], -1)         # noqa: E731

    def place(P):
        s = P[:, 1]
        end = np.minimum(s, L - s)
        ease = smooth(1 - end / 0.22)                              # the ends open a little
        out = np.zeros((len(P), 3))
        flat = profile(W, k["tall"] * 1.45, k["pleats"])[1](P[:, 0])
        tight = profile(W, k["tall"], k["pleats"])[1](P[:, 0])
        n, b = (tight[i] * (1 - ease) + flat[i] * ease for i in (0, 1))
        out = at(C, s) + unit(at(N, s)) * n[:, None] + unit(at(B, s)) * b[:, None]
        return out
    g = Garment("scarf", spacing)
    h = W / 2
    g.add(Piece("scarf", dict(end_a=line((-h, 0), (h, 0), n=60), side_r=line((h, 0), (h, L), n=300), end_b=line((h, L), (-h, L), n=60),
                              side_l=line((-h, L), (-h, 0), n=300)), place, **SOFT))
    g.info = dict(length=L, width=W)
    return g


def fringe(G, S, coat=None, way=None, seed=3, long=0.082, every=0.0085, rad=0.00105):
    """Twisted tassels on both ends: two strands round each other, hanging and lying on what is under them."""
    rng = np.random.default_rng(seed)
    W, L = G.info["width"], G.info["length"]
    cords = []
    for s, sg in ((0.002, -1), (L - 0.002, 1)):
        for x in np.arange(-W / 2 + 0.004, W / 2 - 0.003, every):
            x = x + rng.normal(0, 0.0008)
            P, N, U, V = G.at("scarf", [(x, s)], 0.0)
            P, d = P[0], unit(V[0]) * sg
            ln, n = long * rng.uniform(0.86, 1.08), 15
            C, v = [P - d * 0.006], unit(d + rng.normal(0, 0.10, 3))
            for i in range(n):
                v = unit(v + 0.28 * (np.array([0, 0, -1.0]) - v) + rng.normal(0, 0.035, 3))
                C.append(C[-1] + v * ln / n)
            C = np.array(C)
            for _ in range(12):
                h, m = S.at(C)
                C[1:] += (m * np.clip(0.0060 - h, 0, 0.01)[:, None])[1:]
                C[1:-1] = 0.2 * C[:-2] + 0.6 * C[1:-1] + 0.2 * C[2:]
            if coat is not None:                                   # and off the coat as it was finished
                w_ = np.broadcast_to(way[np.linalg.norm(G.P - C[0], axis=1).argmin()], C.shape)
                for _ in range(2):
                    up = depth(coat, C, w_, np.full(len(C), 0.09), 0.0045)
                    up[0] = 0
                    for i in range(1, len(C)):
                        up[i] = max(up[i], 0.9 * up[i - 1], *(up[i + 1:i + 4] * 0.8 if i + 1 < len(C) else [0]))
                    C = C + w_ * np.convolve(np.r_[up[0], up, up[-1]], [0.25, 0.5, 0.25], "valid")[:, None]
            Q = resample(C, 34)
            t = unit(np.gradient(Q, axis=0))
            u = unit(np.cross(t, [0.3, 0.5, 0.1]))
            w = np.cross(t, u)
            a = np.linspace(0, 2 * np.pi * ln / 0.011, len(Q)) + rng.uniform(0, 6)
            taper = np.r_[np.full(len(Q) - 4, 1.0), 0.9, 0.75, 0.55, 0.3]
            for f in (0, np.pi):
                cords.append(F_.tube(Q + (np.cos(a + f)[:, None] * u + np.sin(a + f)[:, None] * w) * rad * 0.85 * taper[:, None], rad, 6))
            cords.append(F_.tube(np.array([Q[0], Q[1], Q[2]]), rad * 1.9, 7))     # the knot at the cloth's edge
    return F_.stack("fringe", "scarf", "scarf_yarn", cords)


def spread(T, n, need, rounds, keep=0.96):
    """A lift handed on to the neighbours, falling slowly: never less than each point needs."""
    E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    cnt = np.maximum(np.bincount(E.ravel(), minlength=n), 1)
    up = need.copy()
    for _ in range(rounds):
        m = np.zeros(n)
        np.add.at(m, E[:, 0], up[E[:, 1]])
        np.add.at(m, E[:, 1], up[E[:, 0]])
        up = np.maximum(need, keep * m / cnt)
    return up


def depth(coat, P, d, high, gap):
    """How far each point has to go along d to lie `gap` outside the outermost coat there (looked for from `high` above it)."""
    t, _ = coat.ray(P + d * high[:, None], -d, float(high.max() + gap))
    return np.where((t >= 0) & (t < high + gap), high - t + gap, 0.0)


def off_the_coat(G, coat, S, J, gap=0.0068, rounds=60):
    """The scarf clear of the coat as it was finished: the solid it was laid on is coarser than the cloth, and the sleeve
    came through its hanging end. Every point looks down at the coat from outside, along the way its own cloth faces; what is
    too near rises, and the cloth round it with it. Returns the way out at every point as well, for the fringe."""
    _, n = S.at(G.P)
    N = D.vertex_normals(G.P, G.T)
    N *= np.sign((N * n).sum(1).mean())
    E = np.unique(np.sort(np.vstack([G.T[:, [0, 1]], G.T[:, [1, 2]], G.T[:, [2, 0]]]), 1), axis=0)
    cnt = np.maximum(np.bincount(E.ravel(), minlength=len(G.P)), 1)[:, None]
    d = N + 0.5 * n
    for _ in range(150):                                           # the way a hanging end faces as a whole, pleats apart
        m = np.zeros_like(d)
        np.add.at(m, E[:, 0], d[E[:, 1]])
        np.add.at(m, E[:, 1], d[E[:, 0]])
        d = unit(0.3 * d + 0.7 * m / cnt)
    nk = np.array(J["neck_01"])
    ends = smooth((nk[2] - 0.035 - G.P[:, 2]) / 0.05)              # the two ends hang free; what goes round the neck stays near it
    way = unit(n * (1 - ends[:, None]) + d * ends[:, None])
    high = 0.035 + 0.065 * ends
    first = 0.0
    for r in range(3):
        need = depth(coat, G.P, way, high, gap)
        if r == 0:
            low, first = int((need > gap).sum()), float(need.max())
        G.P = G.P + way * spread(G.T, len(G.P), need, rounds)[:, None]
    left = int((depth(coat, G.P, way, high, 0.0) > 0).sum())
    G.N = D.vertex_normals(G.P, G.T)
    return way, low, first - gap, left


def lay(cid, pose, name=None, spacing=0.0085, steps=480, again=False, log=print):
    """again: keep the scarf as it was laid, and only finish it (over a coat that was changed a little)."""
    t0 = time.time()
    folder = os.path.join(OUT, "cloth")
    k = LAID[cid]
    d, a = np.load(os.path.join(folder, f"{cid}-{pose}.npz")), np.load(os.path.join(folder, f"{cid}-a.npz"))
    J = json.loads(str(d["joints"]))
    nk = np.array(J["neck_01"])
    S = Field(triangles(os.path.join(folder, f"{cid}-{name or pose}-parts.npz"), lambda n: not n.startswith("trousers")),
              [(d["skin"].astype(float), a["skin_faces"].astype(int))], nk - [0.36, 0.34, 0.60], nk + [0.36, 0.34, 0.24], bridge=0.016)
    path = os.path.join(folder, f"{cid}-{name or pose}-scarf.npz")
    if not again:
        B, T = S.surface(0.001)
        log(f"  scarf: solid of {len(B)} points in {time.time() - t0:.0f} s")
        g = pattern(S, J, k, spacing)
        log(f"  scarf: {g.info['length']:.2f} m long, {k['wide']:.2f} m wide, pleats {2000 * profile(k['wide'], k['tall'], k['pleats'])[0]:.0f} mm deep")
        s = D.Sewn(g, B, T, rounds=0, log=log)
        C = s.cloth(damping=2.0)
        x = C.run([B], steps, label="scarf settles", quiet=1.5)
        log(f"  scarf: {len(D.crossings(x, s.tri))} edges crossing at the end")
        s.save(path, x, uv=s.vert_uv.astype(np.float32))
    G = F_.Draped(path, smooth=1, ironing=2)
    made = triangles(os.path.join(folder, f"{cid}-{name or pose}-parts.npz"), lambda n: n.startswith("coat"))
    of = np.cumsum([0] + [len(P) for P, _ in made])
    coat = F_.Solid(np.vstack([P for P, _ in made]), np.vstack([T + o for (_, T), o in zip(made, of)]))
    way, low, most, left = off_the_coat(G, coat, S, J)
    log(f"  scarf: {low} points lay under the coat's surface, by {1000 * most:.0f} mm at most; lifted clear, {left} still under it")
    parts = [G.part("scarf", "scarf", "scarf", thick=0.0030), fringe(G, S, coat, way)]
    arr = {"index": json.dumps([{q: p[q] for q in ("name", "key", "kind")} for p in parts])}
    for i, p in enumerate(parts):
        for q in ("P", "T", "uv", "seam", "edge", "trim"):
            arr[f"{i}_{q}"] = p[q]
    path = os.path.join(folder, f"{cid}-{name or pose}-scarf-parts.npz")
    np.savez_compressed(path, **arr)
    log(f"  {path} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    lay(*args[:3], again="--again" in sys.argv, spacing=0.0085 * float(os.environ.get("COARSE", "1")), log=lambda m: print(m, flush=True))
