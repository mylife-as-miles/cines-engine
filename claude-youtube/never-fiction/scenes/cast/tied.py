"""Two things the editor's hair styles do not have, made from the roots of its own hair:

tied     combed back over the head into a short ponytail at the nape, above the collar (an officer on duty).
         cast_spec.json, blender.hair: {"tied": {"length": 0.13, "tone": [r, g, b]}}
stubble  the very short hair below a faded crop, down to the hairline at the neck and round the ears.
         cast_spec.json, blender.hair: {"stubble": {"nape": -0.016}}   (metres, from the head joint)

Both are worked out in the axes the head has in the A pose (x to the side, y to the back, z up), whatever way the person looks.
"""
import numpy as np


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Head:
    """The head's own axes: (A-pose point - head joint) -> world."""

    def __init__(self, skin_a, head_a, skin):
        m = (skin_a[:, 2] > head_a[2] + 0.06) & (np.linalg.norm(skin_a - head_a, axis=1) < 0.25)
        a, b = skin_a[m], skin[m]
        U, _, V = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
        self.R = (V.T * [1, 1, np.sign(np.linalg.det(V.T @ U.T))]) @ U.T
        self.o = b.mean(0) + self.R @ (head_a - a.mean(0))

    def out(self, X):
        return X @ self.R.T + self.o

    def into(self, X):
        return (X - self.o) @ self.R


def resample(X, s):
    """The same hairs with s points, evenly along each."""
    S = np.c_[np.zeros(len(X)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)]
    q = np.linspace(0, 1, s)[None] * S[:, -1:]
    i = np.stack([np.clip(np.searchsorted(a, b, side="right") - 1, 0, X.shape[1] - 2) for a, b in zip(S, q)])
    a, b = np.take_along_axis(S, i, 1), np.take_along_axis(S, i + 1, 1)
    t = ((q - a) / np.maximum(b - a, 1e-9))[..., None]
    return np.take_along_axis(X, i[..., None], 1) * (1 - t) + np.take_along_axis(X, (i + 1)[..., None], 1) * t


def waves(x, rng, among, high):
    """A smooth, uneven ripple along x."""
    return sum(high / len(among) ** 0.5 * np.sin(f * x + p) for f, p in zip(among, rng.uniform(0, 6.283, len(among))))


def hairline(r0, mesh):
    """How far each root stands inside the edge of the hair (metres), and the skin just outside it. mesh: points, triangles."""
    from scipy.spatial import cKDTree
    P, T = mesh
    m = (np.linalg.norm(P - [0, 0, 0.06], axis=1) < 0.21) & (P[:, 2] > -0.05)
    far = cKDTree(r0).query(P[m], k=3)[0][:, -1]                    # bare: no three roots within half a centimetre
    bare = P[m][far > 0.0055]
    return cKDTree(bare).query(r0)[0], m, far


def soft_edge(r0, mesh, toward, rng, tone, s, n=7600, out=0.0085, into=0.019):
    """The fine short hair along the nape and round the ears, where combed-back hair begins. toward(points) -> the way it is combed."""
    P, T = mesh
    from scipy.spatial import cKDTree
    d = cKDTree(r0).query(P, k=3)[0][:, -1]
    e, m, _ = hairline(r0, mesh)
    inside = np.zeros(len(P))
    near = np.flatnonzero(m)
    inside[near] = e[cKDTree(r0).query(P[near])[1]]
    ok = m & (P[:, 1] > -0.010) & (P[:, 2] < 0.085) & (d < out) & (inside < into)
    ear = (P[:, 1] > -0.034) & (P[:, 1] < 0.026) & (P[:, 2] < 0.064) & (np.abs(P[:, 0]) > 0.071)
    tri = T[(ok & ~ear)[T].all(1)]
    a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
    N = np.cross(b - a, c - a)
    w = np.linalg.norm(N, axis=1)
    f = rng.choice(len(tri), n, p=w / w.sum())
    q = rng.dirichlet((1, 1, 1), n)
    X0 = (P[tri[f]] * q[..., None]).sum(1)
    N = unit(N[f])
    t = np.clip(1 - (d[tri[f]] * q).sum(1) / out, 0, 1)             # 0 where the skin is bare, 1 at the first full hairs
    keep = rng.random(n) < 0.12 + 0.88 * t
    X0, N, t = X0[keep], N[keep], t[keep]
    n = len(X0)
    go = unit(unit(toward(X0)) * 0.75 + np.array([0, 0.15, -0.55]) + rng.normal(0, 0.30, (n, 3)))
    go = unit(go - (go * N).sum(1, keepdims=True) * N)
    long = (0.0025 + 0.0095 * t) * rng.uniform(0.6, 1.4, n)
    p = np.linspace(0, 1, s)[None, :, None]
    bow = rng.normal(0, 0.16, (n, 1, 1)) * np.cross(N, go)[:, None]
    X = X0[:, None] - N[:, None] * 0.0002 + long[:, None, None] * p * (go[:, None] + bow * p + N[:, None] * 0.20 * (1 - 0.6 * p))
    R = np.full((n, s), 0.000034) * (0.7 + 0.5 * t)[:, None] * (1 - 0.75 * np.linspace(0, 1, s) ** 2)[None]
    return X, R, np.broadcast_to((tone * np.exp(0.2 * rng.standard_normal(n))[:, None])[:, None], (n, s, 3))


def tied(roots, head, skin, cloth, k, rng, s=46, log=print, mesh=None):
    """roots (world), head (Head), skin and cloth: fields with .at(X) -> distance, direction. Returns points, radii, colours."""
    at = lambda f, X: (lambda h, g: (h, g @ head.R))(*f.at(head.out(X)))         # noqa: E731
    tall = k.get("height", 0.030)                                   # of the tie, over the head joint
    r0 = head.into(roots)
    h, _ = at(skin, r0)
    r0 = r0[np.abs(h) < 0.010]                                       # some styles are built of locks that begin in the air
    log(f"  hair: {len(r0)} of {len(roots)} roots stand on the head, from {r0.min(0).round(3).tolist()} to {r0.max(0).round(3).tolist()}")
    if len(r0) < 20000:
        r0 = np.vstack([r0, r0[rng.integers(0, len(r0), 20000 - len(r0))] + rng.normal(0, 0.0016, (20000 - len(r0), 3))])
    r0 = np.vstack([r0, r0[rng.choice(len(r0), int(0.6 * len(r0)), replace=False)] + rng.normal(0, 0.0011, (int(0.6 * len(r0)), 3))])
    h, g = at(skin, r0)
    r0 = r0 - g * h[:, None] - g * 0.0006
    skin_ = (head.into(mesh[0]), mesh[1])
    first = r0                                                     # the combed hair does not begin in one edge: its roots thin out over a centimetre and a half
    e = hairline(r0, skin_)[0]
    side = smooth((np.abs(r0[:, 0]) - 0.035) / 0.030) * (r0[:, 2] < 0.07)      # wider behind the ears, where a hard edge shows most
    stay = rng.random(len(r0)) < 0.10 + 0.90 * smooth((e - 0.0015) / (0.013 + 0.008 * side))
    r0, e = r0[stay], e[stay]
    side = side[stay]
    thin = 0.38 + 0.62 * smooth(e / (0.014 + 0.008 * side))
    n = len(r0)
    # the tie: behind the nape, its band one and a half centimetres off the skin
    line = np.c_[np.zeros(60), np.linspace(0.02, 0.14, 60), np.full(60, tall)]
    back = float(np.interp(0, at(skin, line)[0], line[:, 1]))
    R0 = k.get("thick", 0.0095)
    T = np.array([0.0, back + R0 + 0.0035, tall])
    # over the head: straight toward the tie, above the ears, and laid on the skin
    m = 40
    t = np.linspace(0, 1, m)
    c = np.array([0.0, 0.0, 0.075])
    a, b = unit(r0 - c), unit(np.array([0.0, back, tall]) - c)
    ang = np.arccos(np.clip(a @ b, -1, 1))[:, None]
    X = (np.sin((1 - t) * ang) / np.maximum(np.sin(ang), 1e-3))[..., None] * a[:, None] + (np.sin(t * ang) / np.maximum(np.sin(ang), 1e-3))[..., None] * b
    X = c + X * (np.linalg.norm(r0 - c, axis=1)[:, None] * (1 - t) + np.linalg.norm(T - c) * t)[..., None]
    ear = np.exp(-((X[..., 1] - 0.004) / 0.034) ** 2)
    low = np.clip(0.084 + 0.004 * rng.standard_normal(n)[:, None] - X[..., 2], 0, None) * (np.abs(X[..., 0]) > 0.035) * (r0[:, 1] < 0.016)[:, None]
    lift = low * ear
    for _ in range(3):
        lift[:, 1:-1] = 0.25 * lift[:, :-2] + 0.5 * lift[:, 1:-1] + 0.25 * lift[:, 2:]
    X[..., 2] += lift * smooth(t / 0.18)
    # how it lies: what comes from far lies on top; combed furrows run toward the tie
    e1 = np.arctan2(r0[:, 0], r0[:, 2] - tall)                      # from which side it comes to the tie: 0 straight from above
    rank = np.argsort(np.argsort(ang[:, 0] + rng.normal(0, 0.10, n))) / n
    furrow = waves(e1, rng, (23, 37, 52, 71), 0.0012) + waves(e1, rng, (110, 170, 240), 0.0007)
    full = 0.0035 + 0.0035 * np.exp(-((X[..., 2] - 0.150) / 0.040) ** 2) + 0.0070 * smooth((t - 0.45) / 0.55)
    want = (0.0008 + rank[:, None] * full + furrow[:, None]) * smooth(t / 0.10) - 0.0006 * (1 - smooth(t / 0.05))
    for it in range(5):
        h, g = at(skin, X)
        X = X + g * (want - h)[..., None] * (1 - smooth((t - 0.86) / 0.14))[:, None]
        if it < 4:
            X[:, 1:-1] = 0.25 * X[:, :-2] + 0.5 * X[:, 1:-1] + 0.25 * X[:, 2:]
    # through the band: the side a hair comes from is the side it has in the tail
    q = np.sqrt(0.15 + 0.85 * rng.random(n)) * np.where(rng.random(n) < 0.35, rng.random(n) ** 0.5, 1.0)
    disc = np.c_[np.sin(e1) * q, np.cos(e1) * q] + rng.normal(0, 0.08, (n, 2))
    disc /= np.maximum(1, np.linalg.norm(disc, axis=1, keepdims=True))
    # the tail's middle line: out of the band, over, and down by its weight; off the collar and the back
    long, v = k.get("length", 0.13), 60
    u = np.linspace(0, 1, v)
    d0, d1 = unit(np.array([0.0, 0.86, -0.50])), unit(np.array([0.02, 0.05, -1.0]))
    way = unit(d0 + (d1 - d0) * smooth(u * long / 0.045)[:, None])
    C = T + np.r_[np.zeros((1, 3)), np.cumsum(0.5 * (way[1:] + way[:-1]) * (long / (v - 1)), 0)]
    wide = (R0 * (1 + 0.85 * smooth(u / 0.30)) * (1 - 0.62 * smooth((u - 0.35) / 0.65)))
    for _ in range(40):
        h = np.minimum(at(cloth, C)[0], at(skin, C)[0])
        need = np.clip(wide * 0.8 + 0.003 - h, 0, 0.004) * smooth(u / 0.15)
        for _ in range(6):
            need[1:-1] = np.maximum(need[1:-1], 0.25 * need[:-2] + 0.5 * need[1:-1] + 0.25 * need[2:])
            need[-1] = max(need[-1], need[-2])
        C[:, 1] += need
        if need.max() < 1e-4:
            break
    side = np.array([1.0, 0, 0])
    if k.get("knot"):                                              # wound up into a small low knot instead: a turn and three quarters round the tie
        rk = k["knot"]
        turn_, outw = 2 * np.pi * 1.75 * u, np.array([0, 0.97, 0.24])
        ax2 = np.cross(outw, side)
        K = T + outw * 0.010
        rr = rk * (1 - 0.42 * smooth((u - 0.45) / 0.55)) * smooth(u / 0.10)
        C = K + rr[:, None] * (np.cos(turn_)[:, None] * ax2 + np.sin(turn_)[:, None] * side) + outw * (0.014 * smooth((u - 0.35) / 0.5))[:, None] - outw * 0.010 * (1 - smooth(u / 0.10))[:, None]
        wide = R0 * (1.0 + 0.10 * smooth(u / 0.2) - 0.35 * smooth((u - 0.6) / 0.4))
        way = unit(np.gradient(C, axis=0))
        side = unit(np.cross(way, outw) + 1e-9)                     # the strand of hair keeps its flat side to the head while it winds
        up = unit(np.cross(side, way))
    else:
        way = unit(np.gradient(C, axis=0))
        up = unit(np.cross(side, way))
        up *= np.sign(up[0] @ np.array([0, 0.5, 0.85]))
    lead = disc[rng.choice(n, 46, replace=False)]                   # the tail falls in locks that close toward their ends
    from scipy.spatial import cKDTree
    lock = cKDTree(lead).query(disc)[1]
    close = (0.78 if k.get("knot") else 0.55) * smooth((u - 0.15) / 0.75)
    at2 = disc[:, None] + (lead[lock] - disc)[:, None] * close[None, :, None]
    sway = lambda lo, hi, f: (rng.uniform(lo, hi, 46)[lock][:, None] * np.sin(rng.uniform(*f, 46)[lock][:, None] * u + rng.uniform(0, 6.283, 46)[lock][:, None]))      # noqa: E731
    w = smooth((u - 0.10) / 0.5)
    tail = C + side * (at2[..., 0] * wide * 1.15 + sway(0.0008, 0.0030, (5, 12)) * w)[..., None] \
        + up * (at2[..., 1] * wide * 0.85 + sway(0.0006, 0.0022, (5, 12)) * w)[..., None]
    tail += rng.normal(0, 1, (n, 1, 3)) * 0.0016 * (u ** 1.5)[None, :, None]
    enter = tail[:, 0]
    for j in range(m):                                             # the last stretch over the head turns into the band
        w = smooth((t[j] - 0.72) / 0.28)
        X[:, j] = X[:, j] * (1 - w) + (enter - (1 - t[j]) * ang * 0.095 * unit(enter - X[:, int(0.72 * m)])) * w
    end = np.clip((0.90 + 0.10 * rng.random(46)[lock]) + rng.normal(0, 0.02, n), 0.8, 1.0) if k.get("knot") else np.clip((0.66 + 0.34 * rng.random(46)[lock]) + rng.normal(0, 0.06, n) - 0.30 * rng.random(n) ** 3, 0.35, 1.0)        # every lock its own length
    tail = np.stack([np.stack([np.interp(u * e, u, p[:, q_]) for q_ in range(3)], 1) for p, e in zip(tail, end)])
    Y = np.concatenate([X, tail[:, 1:]], 1)
    for _ in range(2):
        Y[:, 2:-1] = 0.25 * Y[:, 1:-2] + 0.5 * Y[:, 2:-1] + 0.25 * Y[:, 3:]
    Y = resample(Y, s)
    R = np.full((n, s), 0.000078) * rng.uniform(0.8, 1.2, n)[:, None]
    R *= np.minimum(1, 0.25 + 6 * (1 - np.linspace(0, 1, s)))[None]
    R *= thin[:, None] + (1 - thin[:, None]) * smooth(np.linspace(0, 1, s) / 0.30)[None]
    R *= (0.45 + 0.55 * smooth(np.linspace(0, 1, s) / 0.06))[None]      # thin where it leaves the skin
    tone = np.array(k["tone"])
    strand = np.exp(0.24 * rng.standard_normal(n) + 0.13 * waves(e1, rng, (19, 37, 61, 97), 1.0))
    col = tone[None, None] * strand[:, None, None] * (1 + 0.25 * smooth((np.linspace(0, 1, s) - 0.6) / 0.4))[None, :, None]
    # the few that do not stay: short ones at the nape and behind the ears, and fine ones over the head
    edge = np.flatnonzero((r0[:, 2] < 0.014) & (r0[:, 1] > 0.015))
    pick = rng.choice(edge, 230, replace=False)
    far = rng.uniform(0.010, 0.030, 230) + np.where(rng.random(230) < 0.13, rng.uniform(0.015, 0.035, 230), 0)
    _, g = at(skin, r0[pick])
    p = np.linspace(0, 1, s)[None, :, None]
    down = unit(np.array([0, 0.10, -1.0]) + 0.30 * np.sign(r0[pick, :1]) * [-1.0, 0, 0] + rng.normal(0, 0.22, (230, 3)))[:, None]
    F = r0[pick][:, None] + far[:, None, None] * p * (down * (0.45 + 0.55 * p) + g[:, None] * 0.42 * (1 - 0.7 * p)) \
        + (0.0016 * np.sin(6 * p + rng.uniform(0, 6.28, (230, 1, 1))) * p * np.array([1.0, 0, 0]))
    fly = rng.choice(n, 420, replace=False)
    G = Y[fly].copy()
    q = np.linspace(0, 1, s)
    _, g = at(skin, G)
    G += g * ((rng.uniform(0.001, 0.0055, 420)[:, None] * np.sin(np.pi * np.clip(q / 0.55, 0, 1)) ** 2)[..., None])
    G += np.array([1.0, 0, 0]) * (rng.uniform(-0.0035, 0.0035, 420)[:, None] * np.sin(np.pi * np.clip(q / 0.5, 0, 1)))[..., None]
    # the band: a plain dark elastic, wound six times
    turn = np.linspace(0, 2 * np.pi * 1.03, s)
    B = []
    for j in range(260):
        r = R0 + 0.0012 + 0.0011 * np.sqrt(rng.random())
        along = rng.uniform(-0.0032, 0.0032)
        a0 = rng.uniform(0, 6.283)
        B.append(T + d0 * (along + 0.0004 * np.sin(turn + a0))[:, None] + np.array([1.15, 0, 0]) * (r * np.cos(turn + a0))[:, None] + np.cross([1.0, 0, 0], d0) * (0.90 * r * np.sin(turn + a0))[:, None])
    B = np.array(B)
    fine = soft_edge(first, skin_, lambda x: np.array([0.0, back, tall]) - x, rng, tone, s)
    P = np.concatenate([Y, F, G, B, fine[0]])
    R = np.concatenate([R, np.full((230, s), 0.000045) * (1 - 0.7 * q)[None], np.full((420, s), 0.000045), np.full((260, s), 0.00028), fine[1]])
    col = np.concatenate([col, np.broadcast_to(tone * 1.15, (230, s, 3)), np.broadcast_to(tone * 1.1, (420, s, 3)), np.broadcast_to([0.006, 0.006, 0.007], (260, s, 3)), fine[2]])
    L = np.linalg.norm(np.diff(Y, axis=1), axis=-1).sum(1)
    hc = at(cloth, P[:n])[0]
    hs = at(skin, P[:n])[0]
    log(f"  hair: tied back, {n} hairs {np.percentile(L, [5, 50, 95]).round(3).tolist()} m long, tie {T.round(3).tolist()} from the head joint, tail ends {P[:n, -1, 2].min():.3f}; "
        f"{100 * (hc < 0).mean():.2f}% of its points inside the clothes, {100 * (hs[:, 3:] < -0.0005).mean():.2f}% inside the skin")
    return head.out(P), R, col


def stubble(skin_a, head_a, skin, T, hair, k, rng, s, log=print):
    """Short hairs where a faded crop ends too high: as long as the crop's at its edge, and a millimetre at the neck.
    hair: (points, colours) of the crop. Returns what is added."""
    q = skin_a - head_a
    nape = k.get("nape", -0.016)
    y = q[:, 1]
    low = np.where(y > 0.022, np.interp(y, [0.022, 0.040, 0.065, 0.10], [nape + 0.022, nape + 0.006, nape, nape]), np.where(y > -0.030, 0.069, 0.030))
    low = low + 0.0025 * np.sin(95 * q[:, 0] + 1.0) + 0.0016 * np.sin(210 * q[:, 0] + 2.0)
    roots = hair[0][:, 0]
    from scipy.spatial import cKDTree
    tree = cKDTree(skin)
    _, v = tree.query(roots)
    R0 = q[v]
    ring = np.linspace(-np.pi, np.pi, 73)                           # the crop's lower edge, round the head
    az = np.arctan2(R0[:, 0], R0[:, 1])
    edge = np.array([np.percentile(R0[np.abs(np.angle(np.exp(1j * (az - a)))) < 0.12, 2], 4) if (np.abs(np.angle(np.exp(1j * (az - a)))) < 0.12).sum() > 20 else np.nan for a in ring])
    edge = np.interp(ring, ring[~np.isnan(edge)], edge[~np.isnan(edge)])
    up = np.interp(np.arctan2(q[:, 0], q[:, 1]), ring, edge)
    ear = (y > -0.036) & (y < 0.022) & (q[:, 2] < 0.066) | (y > -0.045) & (y < 0.034) & (q[:, 2] < 0.066) & (np.abs(q[:, 0]) > np.interp(q[:, 2], [-0.02, 0.03, 0.07], [0.060, 0.070, 0.074]))
    here = (y > -0.055) & (q[:, 2] > low) & ~ear & (np.linalg.norm(q, axis=1) < 0.25)
    tri = T[here[T].all(1)]
    a, b, c = skin[tri[:, 0]], skin[tri[:, 1]], skin[tri[:, 2]]
    N = np.cross(b - a, c - a)
    area = np.linalg.norm(N, axis=1) / 2
    n = int(k.get("dense", 95) * area.sum() * 1e4)
    f = rng.choice(len(tri), n, p=area / area.sum())
    w = rng.dirichlet((1, 1, 1), n)
    P0 = (skin[tri[f]] * w[..., None]).sum(1)
    Q = (q[tri[f]] * w[..., None]).sum(1)
    z0, z1 = (low[tri[f]] * w).sum(1), (up[tri[f]] * w).sum(1)
    t = (Q[:, 2] - z0) / np.maximum(z1 - z0, 0.01)
    keep = rng.random(n) < smooth((Q[:, 2] - z0) / 0.016) * (1 - 0.55 * smooth((t - 1.0) / 0.5))      # under the crop too: no skin shines through it
    P0, N, Q, t = P0[keep], unit(N[f][keep]), Q[keep], np.clip(t[keep], 0, 1.2)
    n = len(P0)
    far = (0.0010 + 0.0055 * np.clip(t, 0, 1) ** 1.6) * rng.uniform(0.6, 1.25, n)
    down = np.array([0, 0, -1.0]) + rng.normal(0, 0.28, (n, 3))
    down = unit(down - (down * N).sum(1, keepdims=True) * N)
    lie = 0.55 - 0.25 * np.clip(t, 0, 1)
    d = unit(down * (1 - lie)[:, None] + N * lie[:, None])
    p = np.linspace(0, 1, s)[None, :, None]
    P = P0[:, None] - N[:, None] * 0.0002 + far[:, None, None] * p * (d[:, None] * (1 - 0.25 * p) + down[:, None] * 0.25 * p)
    R = np.full((n, s), 1.0) * (0.000050 + 0.000035 * np.clip(t, 0, 1))[:, None] * (1 - 0.6 * np.linspace(0, 1, s) ** 2)[None]
    tone = hair[1].reshape(-1, 3).mean(0)
    C = np.broadcast_to((tone * np.exp(0.2 * rng.standard_normal(n))[:, None])[:, None], (n, s, 3))
    log(f"  hair: {n} very short hairs below the crop, from {1000 * np.percentile(far, 2):.1f} to {1000 * np.percentile(far, 98):.1f} mm, down to {Q[:, 2].min():+.3f} from the head joint")
    return P, R, C
