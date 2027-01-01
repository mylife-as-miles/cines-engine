"""A smooth chin-length bob from the roots and the guides of one of the editor's styles (cast_spec.json, blender.hair:
{"bob": {"back": -0.060, "side": -0.072, "bend": 0.012}}: where it ends, from the head joint down, and how far its ends turn in).

The style comes as thick wavy strands cut off in one line, with steps where its shorter layers end. Here every hair finds its way
between several of them, lies at a depth of its own under one even outline, turns in a little at its end, and ends where its own
lock and its own luck let it. Worked out in the head's axes of the A pose (x to the side, y to the back, z up). Arithmetic only.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree

from tied import resample, smooth, unit

TOP = np.array([0.0, 0.004, 0.070])                                # the middle of the skull; from there an axis runs straight down
R0 = 0.095


def capsule(X):
    """Round the head: the way round (0 behind, + to their left), how far down from the crown along the surface, and how far out."""
    d = X - TOP
    low = d[..., 2] < 0
    flat = np.linalg.norm(d[..., :2], axis=-1)
    r = np.where(low, flat, np.linalg.norm(d, axis=-1))
    u = np.where(low, R0 * np.pi / 2 - d[..., 2], R0 * np.arctan2(flat, np.maximum(d[..., 2], 1e-9)))
    return np.arctan2(d[..., 0], d[..., 1]), u, np.maximum(r, 1e-6)


def shifted(X, r, want):
    """The same points, `want` away from the axis instead of r."""
    d = X - TOP
    low = (d[..., 2] < 0)[..., None]
    return X + d * np.where(low, [1.0, 1.0, 0.0], [1.0, 1.0, 1.0]) * ((want - r) / r)[..., None]


class Sheet:
    """A height over the capsule as a smooth map."""

    def __init__(self, n=48, m=34, deep=0.34):
        self.n, self.m, self.deep = n, m, deep

    def cell(self, th, u):
        return (th / (2 * np.pi) * self.n) % self.n, np.clip(u / self.deep * self.m, 0, self.m - 1.001)

    def gather(self, th, u, r, share):
        a, b = self.cell(th.ravel(), u.ravel())
        i, r = a.astype(int) * self.m + b.astype(int), r.ravel()
        o = np.lexsort((r, i))
        i, r = i[o], r[o]
        first = np.searchsorted(i, np.arange(self.n * self.m))
        cnt = np.bincount(i, minlength=self.n * self.m)
        g = np.where(cnt > 5, r[np.minimum(first + (cnt * share).astype(int), len(r) - 1)], np.nan)
        return g.reshape(self.n, self.m)

    def full(self, g, soft=(1.0, 1.0)):
        ok = np.isfinite(g)
        a, b = np.nonzero(ok)
        p = np.stack([np.cos(a / self.n * 2 * np.pi) * 7, np.sin(a / self.n * 2 * np.pi) * 7, b * 1.0], 1)
        A, B = np.nonzero(~ok)
        if len(A):
            g = g.copy()
            g[A, B] = g[a, b][cKDTree(p).query(np.stack([np.cos(A / self.n * 2 * np.pi) * 7, np.sin(A / self.n * 2 * np.pi) * 7, B * 1.0], 1))[1]]
        g = gaussian_filter(g, soft, mode=("wrap", "nearest"))
        ring = np.arange(self.m) + 0.5                               # one point at the crown, and round it ever less smoothing along the ring
        for j in range(min(12, self.m)):
            g[:, j] = gaussian_filter1d(g[:, j], 1.1 * 12 / ring[j] * (1 - smooth((ring[j] - 5) / 6)) + 1e-3, mode="wrap")
        w = 1 - smooth((ring - 0.5) / 4)
        return g * (1 - w) + g[:, :4].mean() * w

    def at(self, g, th, u):
        a, b = self.cell(th, u)
        a, b = a - 0.5, np.clip(b - 0.5, 0, self.m - 1.001)
        i, j = np.floor(a).astype(int), b.astype(int)
        s, t = a - i, b - j
        i0, i1 = i % self.n, (i + 1) % self.n
        return (g[i0, j] * (1 - s) + g[i1, j] * s) * (1 - t) + (g[i0, j + 1] * (1 - s) + g[i1, j + 1] * s) * t


def along(X):
    return np.c_[np.zeros(len(X)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)]


def bob(P, C, head, scalp, skin, cloth, k, rng, many=54000, s=46, beside=None, log=print):
    """P (hairs x points x 3, world), C their colours; head (tied.Head); scalp: points of its skin in the same axes as the roots (world); skin and cloth: fields with .at(X); beside: points (world) of
    what is held against the head. Returns points, radii, colours."""
    at = lambda f, X: (lambda h, g: (h, g @ head.R))(*f.at(head.out(X)))         # noqa: E731
    Y = resample(head.into(P), 64)
    L = along(Y)[:, -1]
    h, _ = at(skin, Y[:, 0])
    grown = np.abs(h) < 0.010
    lead = np.flatnonzero(grown & (L > 0.13) & (Y[:, -1, 2] < 0.0))
    for _ in range(45):                                             # no waves: the guides in one line
        Y[lead, 2:-1] = 0.25 * Y[lead, 1:-2] + 0.5 * Y[lead, 2:-1] + 0.25 * Y[lead, 3:]
    down = np.array([0, 0, -1.0]) @ head.R
    G = Y[lead]
    G = resample(np.concatenate([G, G[:, -1:] + (down * np.linspace(0.01, 0.06, 6)[:, None])[None]], 1), 64)       # long enough to be cut
    # where they grow, and between which guides each of them runs
    fringe = grown & (Y[:, 0, 1] < -0.050) & (L < 0.12)               # the short ones round the face stay as they are
    pool = np.flatnonzero(grown & ~fringe)
    root = Y[rng.choice(pool, many), 0] + rng.normal(0, 0.0016, (many, 3))
    h, g = at(skin, root)
    root = root - g * (h + 0.0005)[:, None]
    near = cKDTree(G[:, 0]).query(root, k=18)[1]
    one = near[np.arange(many), rng.integers(0, 6, many)]
    mid = G[:, 26]
    apart = np.linalg.norm(mid[near] - mid[one][:, None], axis=-1)     # only guides that go the same way: a parting stays a parting
    w = rng.random(near.shape) ** 2 * (apart < 0.045) + 1e-6
    w[near == one[:, None]] += 0.25
    w /= w.sum(1, keepdims=True)
    X = np.einsum("nk,nksd->nsd", w, G[near])
    X += (root - X[:, 0])[:, None] * (1 - smooth(np.linspace(0, 1, 64) / 0.45))[None, :, None]
    # one even outline, and a depth under it for every hair: what grows higher lies further out
    m = Sheet()
    th, u, r = capsule(G[:, 4:58])
    out = m.full(m.gather(th, u, r, 0.80), (1.3, 1.2))
    V = head.into(scalp)
    a_, b_, c_ = capsule(V)
    sc = m.full(m.gather(a_, b_, c_, 0.5), (0.8, 0.8))
    zc = TOP[2] + R0 * np.pi / 2 - (np.arange(m.m) + 0.5) / m.m * m.deep
    on = smooth((zc + 0.035) / 0.05)[None]                          # below the skull the neck says nothing about the hair
    out = np.maximum(out, sc * on + k.get("full", 0.010) * on)
    if beside is not None and len(beside):                          # under a phone it lies flat
        B = head.into(beside)
        a_, b_, c_ = capsule(B)
        lim = m.gather(np.r_[a_, a_ + 0.06, a_ - 0.06], np.r_[b_, b_, b_], np.r_[c_, c_, c_], 0.0)
        flat = gaussian_filter(np.where(np.isfinite(lim), np.maximum(out - lim + 0.003, 0), 0), 0.9, mode=("wrap", "nearest"))
        flat = np.maximum(flat, np.where(np.isfinite(lim), np.maximum(out - lim + 0.003, 0), 0))
        out = out - gaussian_filter(flat, 0.6, mode=("wrap", "nearest"))
        log(f"  hair: held flat by {1000 * flat.max():.0f} mm at most where something lies against it")
    S = along(X)
    th, u, r = capsule(X)
    _, ur, rr = capsule(root)
    depth = np.argsort(np.argsort(ur + rng.normal(0, 0.016, many))) / many
    edge, ground = m.at(out, th, u), m.at(sc, th, u)
    thick = np.where(X[..., 2] > 0.0, np.clip(0.75 * (edge - ground), 0.003, 0.015), 0.015)
    lock = cKDTree(np.c_[root, mid[one] * 1.3]).query(np.c_[root, mid[one] * 1.3][rng.choice(many, 620, replace=False)], k=1)[1]
    F = np.c_[root, X[:, 40] * 1.4]
    lock = cKDTree(F[lock]).query(F)[1]
    n = lock.max() + 1
    furrow = rng.normal(0, 0.0007, n)[lock][:, None] * smooth((S - 0.03) / 0.05)
    want = edge - depth[:, None] * thick + furrow
    up = smooth(S / 0.045)
    X = shifted(X, r, rr[:, None] * (1 - up) + want * up)
    for _ in range(4):
        X[:, 1:-1] = 0.25 * X[:, :-2] + 0.5 * X[:, 1:-1] + 0.25 * X[:, 2:]
    # the cut: lower at the sides than behind; every lock its own length, every hair its own
    side = np.abs(np.sin(np.arctan2(X[:, 44, 0], X[:, 44, 1] - TOP[1])))
    hem = k.get("back", -0.060) + (k.get("side", -0.072) - k.get("back", -0.060)) * side ** 2
    hem = hem + rng.uniform(-0.007, 0.011, n)[lock] + rng.normal(0, 0.0050, many) + 0.034 * rng.random(many) ** 2.2
    S = along(X)
    below = X[..., 2] < hem[:, None]
    i = np.where(below.any(1), below.argmax(1), 63)
    end = S[np.arange(many), i]
    X = cut_at(X, S, end, s)
    S = along(X)
    # the ends turn in, toward the neck
    q = S[:, -1:] - S
    bend = k.get("bend", 0.012) * rng.normal(1.0, 0.16, n)[lock][:, None] * smooth(1 - q / 0.062) ** 1.3 * smooth(S / 0.06)
    th, u, r = capsule(X)
    X = shifted(X, r, r - bend)
    X += down * np.array([1.0, 1.0, 0]) * (np.clip(0.01 - X[..., 2], 0, None) * 0.7)[..., None]       # it hangs, whatever the head does
    # fine locks, and a little disorder that grows toward the ends
    t = np.linspace(0, 1, s)
    M, c = np.zeros((n, s, 3)), np.bincount(lock, minlength=n).astype(float)
    np.add.at(M, lock, X)
    M /= np.maximum(c, 1)[:, None, None]
    X = X + (M[lock] - X) * (0.20 * smooth((t - 0.45) / 0.55))[None, :, None] * rng.uniform(0.2, 1.3, n)[lock][:, None, None]
    f, p = rng.uniform(4, 9, (n, 1)), rng.uniform(0, 6.283, (n, 2))
    sway = np.stack([np.sin(f * t + p[:, :1]), np.cos(0.8 * f * t + p[:, 1:])], -1) * 0.0011
    X[..., :2] += sway[lock] * smooth((t - 0.1) / 0.5)[None, :, None]
    X += gaussian_filter1d(rng.normal(0, 1, X.shape), 5.0, axis=1) * 0.0030 * (smooth((t - 0.05) / 0.5) * (0.35 + 0.65 * t))[None, :, None]
    high = np.argsort(depth + 0.25 * rng.random(many))              # those that lie outermost
    fly = high[:int(0.12 * many)][rng.permutation(int(0.12 * many))[:k.get("loose", 620)]]
    m_ = len(fly)
    far = np.where(rng.random(m_) < 0.72, rng.uniform(0.0010, 0.0045, m_), rng.uniform(0.0045, 0.0120, m_))
    a_, b_ = rng.uniform(0.05, 0.45, m_)[:, None], rng.uniform(0.35, 0.85, m_)[:, None]
    lift = far[:, None] * np.sin(np.pi * np.clip((t - a_) / b_, 0, 1)) ** 1.5      # out of the outline and back into it
    free = rng.random(m_) < 0.22                                   # and some end in the air
    lift = np.where(free[:, None], far[:, None] * smooth((t - a_) / 0.55), lift)
    th, u, r = capsule(X[fly])
    X[fly] = shifted(X[fly], r, r + lift)
    X[fly, :, 0] += (rng.normal(0, 0.0035, m_)[:, None] * np.sin(np.pi * t * rng.uniform(0.7, 1.6, m_)[:, None]))
    for _ in range(4):                                              # nothing in the skin, nothing in the clothes
        for f_, least in ((skin, 0.0009), (cloth, 0.0013)):
            h, g = at(f_, X)
            push = np.clip(least - h, 0, 0.012) * smooth(S / 0.02)
            push[:, 1:-1] = np.maximum(push[:, 1:-1], 0.25 * push[:, :-2] + 0.5 * push[:, 1:-1] + 0.25 * push[:, 2:])
            X = X + g * push[..., None]
    R = np.full((many, s), k.get("thick", 0.000072)) * rng.uniform(0.75, 1.2, many)[:, None] * (0.35 + 0.65 * smooth((1 - t) / 0.22))[None]
    R[fly] *= 0.8
    tone = np.einsum("nk,nkc->nc", w, np.median(C[lead], 1)[near])
    col = tone[:, None] * np.exp(0.10 * rng.standard_normal(n)[lock] + 0.13 * rng.standard_normal(many))[:, None, None] * (1 + 0.18 * smooth((t - 0.5) / 0.5))[None, :, None]
    short = resample(Y[fringe], s)
    log(f"  hair: a bob of {many} hairs from {len(lead)} guides, {int(fringe.sum())} short ones round the face kept; ends from {np.percentile(X[:, -1, 2], 2):.3f} to {np.percentile(X[:, -1, 2], 98):.3f} under the head joint")
    return head.out(np.concatenate([X, short])), np.concatenate([R, np.full((len(short), s), 0.00006)]), np.concatenate([col, resample(C[fringe], s) if len(short) else np.zeros((0, s, 3))])


def cut_at(X, S, end, s):
    """Every hair up to its own length `end`, with s points."""
    q = np.linspace(0, 1, s)[None] * end[:, None]
    i = np.stack([np.clip(np.searchsorted(a, b, side="right") - 1, 0, X.shape[1] - 2) for a, b in zip(S, q)])
    a, b = np.take_along_axis(S, i, 1), np.take_along_axis(S, i + 1, 1)
    t = np.clip((q - a) / np.maximum(b - a, 1e-9), 0, 1)[..., None]
    return np.take_along_axis(X, i[..., None], 1) * (1 - t) + np.take_along_axis(X, (i + 1)[..., None], 1) * t
