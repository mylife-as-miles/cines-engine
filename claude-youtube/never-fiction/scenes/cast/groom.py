"""Long hair, once it has fallen over the clothes: gathered at the neck, parted into locks that lean, cross and lie over
each other, and cut. settle_hair.py calls it; numpy only.

A simulation lets twenty thousand hairs fall side by side, and that is a curtain, or a wig. What makes it somebody's hair
is added here, in three sizes: locks of three or four centimetres, strands of one, and a few hairs that stick together.
Each has its own line, its own height over the others and its own length.
"""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def flatten(X, hang, rounds):
    """Kinks out of the hanging part; roots stay."""
    for _ in range(rounds):
        m = 0.5 * (X[:, :-2] + X[:, 2:])
        X[:, 1:-1] += 0.5 * hang[:, 1:-1, None] * (m - X[:, 1:-1])
        X[:, -1] += 0.25 * hang[:, -1, None] * (2 * X[:, -2] - X[:, -3] - X[:, -1])
    return X


def sort_into(X, count, rng, who):
    """Which lock every hair belongs to: by where it is rooted, where it passes the neck and where it hangs."""
    s = X.shape[1]
    F = np.concatenate([0.45 * X[:, 0], 1.0 * X[:, int(0.45 * s)], 0.9 * X[:, int(0.78 * s)]], 1)
    lead = rng.choice(who, min(count, len(who)), replace=False)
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
    """Nothing lies in what is under it."""
    for _ in range(rounds):
        h, g = field.at(X)
        X = X + g * (np.clip(least - h, 0, 0.02) * np.minimum(1, hang * 3))[..., None]
    return X


def groom(X, S, hang, need, k, head, inside, field, rng, log=print):
    """Returns the hairs, which lock and strand each belongs to, and where each is cut (length from the root)."""
    n = len(X)
    free_ = ~inside
    who = np.flatnonzero(free_)
    X = flatten(X.copy(), hang * free_[:, None], 26)
    back = smooth((X[:, int(0.7 * X.shape[1]), 1] - head[1] - 0.01) / 0.03) * free_
    # gathered where a hand drew it out over the collar, wider over the shoulder blades, closing again toward the ends
    below = head[2] - X[..., 2]
    w = k.get("shape", [1.0, 0.80, 0.90, 0.98, 0.90, 0.66])
    W = PchipInterpolator([-0.30, -0.075, 0.015, 0.12, 0.24, 0.37, 0.60], [1.0, *w])(np.clip(below, -0.3, 0.6))
    drift = k.get("drift", 0.010) * smooth((below - 0.02) / 0.34)
    dx = (X[..., 0] - head[0]) * (W - 1) + drift
    X[..., 0] += dx * hang * back[:, None]
    X = settle_out(X, hang * free_[:, None], field, 0.0012 + 0.5 * need * hang, 2)
    # three sizes of locks
    big, mid, few = (sort_into(X, c, rng, who) for c in k.get("locks", [26, 130, 1100]))
    p = S / S[:, -1:]
    a, b = big.max() + 1, mid.max() + 1
    loose = rng.random(n) < 0.035
    for lab, top, lo, hi, vary in ((few, 0.66, 0.10, 0.45, 0.2), (mid, 0.66, 0.25, 0.90, 0.5), (big, 0.44, 0.45, 1.0, 0.5)):
        G = middle(X, lab, who)
        q = top * smooth((p - lo) / (hi - lo)) * (1 - vary * rng.random(lab.max() + 1))[lab][:, None] * hang * (free_ & ~loose)[:, None]
        X = X + (G[lab] - X) * q[..., None]
    side, g = frame(X, field)
    free = hang * smooth((S - 0.17) / 0.13) * free_[:, None]
    along = np.maximum(S - 0.19, 0)
    wave = lambda m, lo, hi, l0, l1, lab: rng.uniform(lo, hi, m)[lab][:, None] * np.sin(2 * np.pi * S / rng.uniform(l0, l1, m)[lab][:, None] + rng.uniform(0, 6.283, m)[lab][:, None])  # noqa: E731
    across = np.tan(np.radians(rng.normal(0, 2.0, a)))[big][:, None] * along + np.tan(np.radians(np.clip(rng.normal(0, 3.2, b), -7, 7)))[mid][:, None] * along \
        + wave(a, 0.002, 0.007, 0.30, 0.50, big) + wave(b, 0.001, 0.0045, 0.15, 0.30, mid)
    high = rng.uniform(0, 0.007, a)[big][:, None] + rng.uniform(0, 0.005, b)[mid][:, None]
    X = X + side * (across * free)[..., None] + g * (high * free)[..., None]
    # on the head every strand rises and dips a little: the light breaks up there
    bump = wave(b, 0.0004, 0.0014, 0.07, 0.13, mid) + wave(few.max() + 1, 0.0001, 0.0005, 0.03, 0.07, few)
    X = X + g * (bump * smooth((S - 0.03) / 0.04) * (1 - 0.5 * hang) * free_[:, None])[..., None]
    # the cut: a shallow curve, every lock at its own length and pointed, every hair a little shorter than the longest
    low = head[2] - k.get("below", 0.365)
    tip = np.array([np.median(X[(mid == i) & free_, -1, 0]) if ((mid == i) & free_).any() else head[0] for i in range(b)])[mid]
    x0 = float(np.median(X[free_ & (back > 0.5), -1, 0])) if (free_ & (back > 0.5)).any() else head[0]
    G = middle(X, mid, who)
    off = np.linalg.norm((X - G[mid])[:, int(0.6 * X.shape[1])], axis=1)
    rim = np.array([np.percentile(off[mid == i], 90) if (mid == i).any() else 1.0 for i in range(b)])[mid]
    e = np.where(rng.random(n) < 0.30, rng.exponential(0.065, n), rng.exponential(0.011, n)) + (rng.beta(1.1, 2.4, b) * 0.055)[mid] + (rng.beta(1.2, 2.2, a) * 0.040)[big] \
        + 0.030 * np.clip(off / np.maximum(rim, 1e-4), 0, 1.4) ** 1.6
    want = low + 0.050 * np.clip(np.abs(tip - x0) / 0.10, 0, 1.8) ** 1.7 + np.minimum(e, 0.20)
    under = X[..., 2] < want[:, None]
    i = np.where(under.any(1), under.argmax(1), X.shape[1] - 1)
    end = np.take_along_axis(S, i[:, None], 1)[:, 0]
    end = np.where(under.any(1), end, S[:, -1] - np.minimum(0.6 * e, 0.10))
    end = np.where(inside, S[:, -1], np.maximum(end, 0.25 * S[:, -1]))
    log(f"  hair: {len(who)} hairs outside the scarf in {a} locks and {b} strands")
    return X, big, mid, few, end
