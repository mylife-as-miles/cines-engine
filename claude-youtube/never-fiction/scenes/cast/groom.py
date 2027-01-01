"""Long hair, once it has fallen over the clothes: laid closer to the head, hung in one line from there to the shoulders,
gathered into locks that wave, lean and lie over each other, and cut. settle_hair.py calls it; arithmetic only.

A simulation lets twenty thousand hairs fall side by side, and that is a curtain, or a wig. Somebody's hair hangs in some
sixty locks: each with a line, a height and a length of its own, ending in a point, with dark gaps between them.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def turned(was, now):
    """The turn and shift that carries the skin of a head from where it was to where it is."""
    a, b = was.mean(0), now.mean(0)
    U, _, V = np.linalg.svd((was - a).T @ (now - b))
    R = V.T @ np.diag([1, 1, np.sign(np.linalg.det(V.T @ U.T))]) @ U.T
    return lambda P: (P - a) @ R.T + b


def flatten(X, hang, rounds):
    """Kinks out of the hanging part; roots stay."""
    for _ in range(rounds):
        m = 0.5 * (X[:, :-2] + X[:, 2:])
        X[:, 1:-1] += 0.5 * hang[:, 1:-1, None] * (m - X[:, 1:-1])
        X[:, -1] += 0.25 * hang[:, -1, None] * (2 * X[:, -2] - X[:, -3] - X[:, -1])
    return X


def sort_into(X, count, rng, who, by=(0.9, 0.7, 0.45)):
    """Which lock every hair belongs to: by its root first, then by where it passes the neck and where it hangs."""
    s = X.shape[1]
    F = np.concatenate([by[0] * X[:, 0], by[1] * X[:, int(0.42 * s)], by[2] * X[:, int(0.75 * s)]], 1)
    lead = [int(rng.choice(who))]                                  # spread evenly, then jostled: locks of like but not equal width
    pool = rng.choice(who, min(len(who), 12 * count), replace=False)
    far = np.linalg.norm(F[pool] - F[lead[0]], axis=1)
    while len(lead) < min(count, len(pool)):
        i = int(np.argmax(far * (0.45 + 0.55 * rng.random(len(pool)))))
        lead.append(int(pool[i]))
        far = np.minimum(far, np.linalg.norm(F[pool] - F[pool[i]], axis=1))
    return cKDTree(F[lead]).query(F)[1]


def middle(X, lab, who):
    """The line down the middle of every lock."""
    m = lab.max() + 1
    G, c = np.zeros((m, *X.shape[1:])), np.bincount(lab[who], minlength=m).astype(float)
    np.add.at(G, lab[who], X[who])
    return G / np.maximum(c, 1)[:, None, None]


def frame(X, field):
    """Across every hair, along the cloth under it; and away from that cloth."""
    T = unit(np.gradient(X, axis=1))
    _, g = field.at(X)
    return unit(np.cross(T, g)), g


def settle_out(X, hang, field, least, rounds=3):
    """What lies inside the clothes comes out to their surface."""
    for _ in range(rounds):
        h, g = field.at(X)
        X = X + g * (np.clip(least - h, 0, 0.02) * np.minimum(1, hang * 3))[..., None]
    return X


def closer_to_the_head(X, head, bare, side, back, top):
    """The hair lies nearer to the scalp. side, back, top: what is left of its height over the skin there."""
    h, g = bare.at(X)
    u = np.abs(unit(X - (head + [0.0, -0.016, 0.070])))
    f = side + (back - side) * smooth((u[..., 1] - 0.45) / 0.40)
    f = f + (top - f) * smooth((u[..., 2] - 0.50) / 0.38)
    w = smooth((X[..., 2] - head[2] + 0.030) / 0.075)
    return X - g * (np.maximum(h, 0) * (1 - f) * w)[..., None]


def one_line(X, S, head, who, low=0.235, convex=0.035):
    """From the head to the shoulders hair hangs as a taut string does: it leaves the head where the line to the scarf, or
    to the coat, touches it, and arrives where it first rests on them. Nothing of the hollow under the skull is followed.
    low: how far under the head joint a resting place is looked for. convex: how much the line bows out, of its length."""
    Y = X[who]
    n, s = Y.shape[:2]
    axis = head[:2] + [0.0, 0.010]
    r, z = np.linalg.norm(Y[..., :2] - axis, axis=-1), Y[..., 2]
    i = np.arange(s)[None]
    on_head = (z > head[2] + 0.005) & (S[who] > 0.012)
    below = (z < head[2] - 0.02) & (z > head[2] - low)
    a = np.where(on_head.any(1), np.where(on_head, r, -1).argmax(1), 1)
    take = lambda v, k: np.take_along_axis(v, k[:, None], 1)        # noqa: E731
    for _ in range(4):
        ra, za = take(r, a), take(z, a)
        q = np.where(below & (i > a[:, None] + 1) & (za - z > 0.03), (r - ra) / np.maximum(za - z, 1e-3), -np.inf)
        b = q.argmax(1)
        rb, zb = take(r, b), take(z, b)
        q = np.where((on_head | (i == 1)) & (i < b[:, None] - 1) & (z - zb > 0.03), (rb - r) / np.maximum(z - zb, 1e-3), np.inf)
        a = np.where(np.isfinite(q).any(1), q.argmin(1), a)
    ok = np.isfinite(np.where(below, 1.0, -np.inf)).any(1) & (b > a + 1)
    A, B = (np.take_along_axis(Y, k[:, None, None].repeat(3, 2), 1) for k in (a, b))
    t = np.clip((i - a[:, None]) / np.maximum(b - a, 1)[:, None], 0, 1)
    chord = np.linalg.norm(B - A, axis=-1)
    L = A + (B - A) * t[..., None]
    L[..., :2] += unit(L[..., :2] - axis) * (convex * chord * 4 * t * (1 - t))[..., None]
    between = ok[:, None] & (i > a[:, None]) & (i < b[:, None])
    X = X.copy()
    X[who] = np.where(between[..., None], L, Y)
    return X


def length_along(X):
    return np.c_[np.zeros(len(X)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)]


def sparse(X, lab, who, at=0.62):
    """0 to 1 for every lock: 1 where a few hairs are spread so far that what they lie on glints through them."""
    i = int(at * X.shape[1])
    m = lab.max() + 1
    c = middle(X, lab, who)[:, i]
    n = np.bincount(lab[who], minlength=m)
    wide = np.sqrt(np.bincount(lab[who], ((X[who, i] - c[lab[who]]) ** 2).sum(1), m) / np.maximum(n, 1))
    thick = n / np.maximum(wide, 0.002)
    return np.where(n > 8, smooth((0.75 - thick / np.median(thick[n > 8])) / 0.45), 0.0)


def groom(X, S, hang, need, k, head, inside, field, bare, rng, log=print):
    """Returns the hairs, their lengths, which are kept, the lock and the strand each belongs to, where each is cut
    (length from the root), and the few that fly loose. k: the person's numbers (cast_spec.json, blender.hair)."""
    n, s = S.shape
    free_ = ~inside
    who = np.flatnonzero(free_)
    X = flatten(X.copy(), hang * free_[:, None], 22)
    # the outline: close to the head, and from there in one line
    X = closer_to_the_head(X, head, bare, *k.get("close", [0.42, 0.55, 0.72]))
    if not k.get("lifted"):                                         # over two hands it takes the line that it fell in
        X = one_line(X, S, head, who)
    X = flatten(X, free_[:, None] * smooth((S - 0.05) / 0.05), 5)
    if k.get("even"):                                              # without a scarf nothing holds it at the neck: one smooth fall from under the skull
        X = flatten(X, free_[:, None] * smooth((head[2] + 0.035 - X[..., 2]) / 0.07), k["even"])
    S = length_along(X)
    back = smooth((X[:, int(0.7 * s), 1] - head[1] - 0.01) / 0.03) * free_
    below = head[2] - X[..., 2]
    W = PchipInterpolator([-0.30, -0.085, 0.0, 0.12, 0.24, 0.37, 0.60], [1.0, *k.get("shape", [1.0, 1.0, 1.02, 0.98, 0.86, 0.80])])(np.clip(below, -0.3, 0.6))
    X[..., 0] += ((X[..., 0] - head[0]) * (W - 1) + k.get("drift", 0.008) * smooth((below - 0.02) / 0.34)) * hang * back[:, None]
    X = settle_out(X, hang * free_[:, None], field, 0.0012 + 0.5 * need * hang, 2)
    # locks, strands in them, and hairs that stick together
    big = sort_into(X, k.get("locks", 60), rng, who)
    # a thin veil over the scarf's hanging end is no hair anybody has: it is drawn together into one lock, or it is not there
    keep = np.ones(n, bool)
    low = np.abs(below - 0.17).argmin(1)
    at = np.take_along_axis(X[..., 0], low[:, None], 1)[:, 0] - head[0]
    veil = free_ & (back > 0.5) & (at < k.get("veil", -0.100))
    if veil.any():
        v = np.flatnonzero(veil)
        mid_ = np.median(X[v], 0)
        v = v[np.argsort(np.linalg.norm(X[v][:, int(0.35 * s):] - mid_[int(0.35 * s):], axis=-1).mean(1))]
        one = v[:k.get("veil_hairs", 230)]
        keep[v[len(one):]] = False
        if len(one) < 90:
            keep[one] = False
        big[one] = big.max() + 1
        log(f"  hair: {len(v)} hairs over the scarf's end, {int(keep[one].sum())} of them kept as one lock")
    who = np.flatnonzero(free_ & keep)
    mid, few = sort_into(X, 320, rng, who), sort_into(X, 1400, rng, who)
    a, b, f = big.max() + 1, mid.max() + 1, few.max() + 1
    p = S / S[:, -1:]
    much = rng.uniform(0.60, 0.80, a)
    if veil.any():
        much[-1] = 0.88
        mid[big == a - 1], few[big == a - 1] = mid[one[0]], few[one[0]]
    thin = sparse(X, big, who)                                      # hair lying thinly on a shoulder sticks together
    much = much + (0.90 - much) * thin
    for lab, m, lo, hi in ((few, rng.uniform(0.45, 0.70, f), 0.08, 0.45), (mid, rng.uniform(0.30, 0.60, b), 0.18, 0.70), (big, much, 0.25, 0.84)):
        G = middle(X, lab, who)
        X = X + (G[lab] - X) * (m[lab][:, None] * smooth((p - lo) / (hi - lo)) * hang * free_[:, None])[..., None]
    side, g = frame(X, field)
    free = hang * smooth((S - 0.15) / 0.14) * free_[:, None]
    wave = lambda m, lo, hi, l0, l1, lab: rng.uniform(lo, hi, m)[lab][:, None] * np.sin(2 * np.pi * S / rng.uniform(l0, l1, m)[lab][:, None] + rng.uniform(0, 6.283, m)[lab][:, None])  # noqa: E731
    lean = np.tan(np.radians(np.clip(rng.normal(0, 2.8, a), -6, 6)))[big][:, None] * np.maximum(S - 0.20, 0)
    slow = wave(a, 0.0040, 0.0075, 0.12, 0.18, big)
    X = X + side * ((slow + lean) * free + wave(b, 0.0006, 0.0022, 0.10, 0.20, mid) * free)[..., None] \
        + g * ((rng.uniform(0, 0.009, a)[big][:, None] + rng.uniform(0, 0.004, b)[mid][:, None] + 0.35 * np.abs(wave(a, 0.0040, 0.0075, 0.12, 0.18, big))) * free)[..., None]
    # on the head every lock rises, dips and turns a little as well: the light breaks up there
    crown = smooth((S - 0.02) / 0.05) * (1 - 0.6 * free) * free_[:, None]
    X = X + g * ((wave(a, 0.0006, 0.0016, 0.09, 0.15, big) + wave(b, 0.0003, 0.0008, 0.05, 0.10, mid)) * crown)[..., None] \
        + side * ((wave(a, 0.0012, 0.0030, 0.12, 0.18, big) + wave(b, 0.0004, 0.0014, 0.07, 0.13, mid)) * crown)[..., None]
    # the cut: a shallow curve; every lock its own length, its middle the longest, so that it ends in a point
    hem = head[2] - k.get("below", 0.365)
    main = free_ & keep & (back > 0.5)
    L = float(np.median(S[main, -1])) if main.any() else 0.5
    G = middle(X, big, who)
    x0 = float(np.median(X[main, -1, 0])) if main.any() else head[0]
    q = int(0.30 * s)                                              # how far out in its lock a hair runs, before the lock closes
    off = np.linalg.norm(X[:, q] - G[big][:, q], axis=1)
    rim = np.array([np.percentile(off[(big == i) & free_], 90) if ((big == i) & free_).any() else 1.0 for i in range(a)])[big]
    e = (rng.random(a) * 0.12 * L)[big] + np.abs(rng.normal(0, 0.04 * L, n)) + 0.045 * np.clip(off / np.maximum(rim, 1e-4), 0, 1.3) ** 1.5 + (rng.random(b) * 0.020)[mid] \
        + np.where(rng.random(n) < 0.16, rng.exponential(0.060, n), 0)
    want = hem + 0.050 * np.clip(np.abs(G[big][:, -1, 0] - x0) / 0.11, 0, 1.7) ** 1.7 + np.minimum(e, 0.24)
    under = X[..., 2] < want[:, None]
    i = np.where(under.any(1), under.argmax(1), s - 1)
    end = np.take_along_axis(S, i[:, None], 1)[:, 0]
    end = np.where(under.any(1), end, S[:, -1] - np.minimum(0.6 * e, 0.10))
    end = np.where(inside, S[:, -1], np.maximum(end, 0.25 * S[:, -1]))
    # some ends turn outwards
    turn = (rng.random(a) < 0.35) * rng.uniform(0.010, 0.026, a)
    way = np.sign(G[:, -1, 0] - x0 + rng.normal(0, 0.03, a))
    u = np.clip(1 - (end[:, None] - S) / 0.085, 0, 1.3) ** 2 * free_[:, None] * hang
    flip = np.sign((side[:, -4:-1, 0]).mean(1))
    X = X + side * ((turn * way)[big][:, None] * flip[:, None] * u)[..., None] + g * (0.35 * turn[big][:, None] * u)[..., None]
    # and a few hairs fly loose outside the outline
    loose = np.zeros(n, bool)
    edge = np.flatnonzero(main & (S[:, -1] > 0.25) & ~veil)
    if len(edge):
        rank = np.abs(X[edge, int(0.6 * s), 0] - head[0]) + 0.075 * rng.random(len(edge))
        loose[rng.choice(edge[np.argsort(-rank)[:len(edge) // 4]], k.get("loose", 26), replace=False)] = True
        o = np.flatnonzero(loose)
        bow = np.sin(np.pi * np.clip((p[o] - 0.15) / rng.uniform(0.7, 1.1, len(o))[:, None], 0, 1)) * rng.uniform(0.004, 0.018, len(o))[:, None]
        v = unit(np.concatenate([X[o, :, :1] - head[0], 0.5 * np.abs(X[o, :, 1:2] - head[1]), np.zeros((len(o), s, 1))], -1))
        X[o] += v * bow[..., None]
    wide = lambda z0: float(np.ptp(np.percentile(X[main][np.abs(X[main][..., 2] - head[2] - z0) < 0.008][:, 0], [1, 99])))  # noqa: E731
    log(f"  hair: {len(who)} hairs in {a} locks; width over the ears {wide(0.06):.3f}, at the neck {wide(-0.02):.3f}, shoulders {wide(-0.12):.3f}, lower {wide(-0.26):.3f} m")
    return X, S, keep, big, mid, end, loose
