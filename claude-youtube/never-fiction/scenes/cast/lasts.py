"""The outer form of a shoe as a closed solid, and which shoe is whose. Arithmetic only (cloth_body.py and finish.py)."""
import numpy as np


def outline(q):
    """Convex outline of flat points, counter-clockwise."""
    q = np.unique(np.round(q, 6), axis=0)
    q = q[np.lexsort((q[:, 1], q[:, 0]))]

    def half(r):
        h = []
        for p in r:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(q) + half(q[::-1]))


def last(P, step=0.007, n=72):
    """One shoe's outer form as a closed solid: its outline at every height, from the sole to its top edge."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    u = np.stack([np.cos(a), np.sin(a)], 1)
    rings = []
    for z in np.linspace(P[:, 2].min(), P[:, 2].max(), int(np.ptp(P[:, 2]) / step) + 2):
        h = P[np.abs(P[:, 2] - z) < 0.9 * step, :2]
        if len(h) < 10:
            continue
        h = outline(h)
        c = (h.min(0) + h.max(0)) / 2
        e = np.roll(h, -1, 0) - h
        m = np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
        away, d = m @ u.T, ((h - c) * m).sum(1)[:, None]
        r = np.where(away > 1e-6, d / np.maximum(away, 1e-6), np.inf).min(0)
        rings.append(np.c_[c + u * r[:, None], np.full(n, z)])
    R = np.array(rings)
    k = len(R)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij")
    q = (i * n + j).ravel()
    w = (i * n + (j + 1) % n).ravel()
    T = np.vstack([np.stack([q, w, w + n], 1), np.stack([q, w + n, q + n], 1)])
    lo, hi, r = k * n, k * n + 1, np.arange(n)
    T = np.vstack([T, np.stack([np.full(n, lo), (r + 1) % n, r], 1), np.stack([np.full(n, hi), (k - 1) * n + r, (k - 1) * n + (r + 1) % n], 1)])
    return np.vstack([R.reshape(-1, 3), R[0].mean(0), R[-1].mean(0)]), T


def two_shoes(P, feet, balls):
    """Every point of a pair of shoes to its own foot: the nearer of the two lines from ankle to ball. A plane between left and
    right would cut a shoe in two as soon as somebody stands with the weight on one leg."""
    def far(a, b):
        d = b[:2] - a[:2]
        b = a[:2] + 1.6 * d                                        # as far as the toes
        d = b - a[:2]
        t = np.clip((P[:, :2] - a[:2]) @ d / (d @ d), -0.4, 1)
        return np.linalg.norm(P[:, :2] - a[:2] - t[:, None] * d, axis=1)
    return far(feet[0], balls[0]) < far(feet[1], balls[1])
