"""romania_table_smoke: the smoke of a cigarette that lies by itself. Worked out at the desk (numpy and numba), scene linear.

Smoke is not a line that is bent: it is what was given off a moment ago, carried along by the air since. So every frame follows some thousands of specks
from the ember to where the air has taken them by now. They leave as a band a few millimetres wide and stay side by side, so it is one ribbon however it
turns; it folds where the air folds it and is brighter where we look along it. The air: a warm column that rises evenly for a hand's breadth, then waves
that grow as they travel up more slowly than the smoke does, and a slow draught, as if somebody had just walked by."""
import math

import numba as nb
import numpy as np

STEP = 1 / 70


@nb.njit(fastmath=True, cache=False)
def _s(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


@nb.njit(fastmath=True, cache=False)
def _air(x, y, h, t, M, w, D):
    """The air's speed at a place (metres from the ember) at the time t."""
    dx = D[0] * (math.sin(D[1] * t + D[2]) + 0.45 * math.sin(1.9 * D[1] * t + D[3]))
    dy = D[0] * 0.8 * (math.sin(0.83 * D[1] * t + D[4]) + 0.45 * math.sin(2.3 * D[1] * t + D[2]))
    k = _s((h + 0.004) / 0.10)
    cx, cy = dx * k * h / w * 0.55, dy * k * h / w * 0.55          # where the middle of the column stands by now, near enough
    px, py = x - cx, y - cy
    r2 = px * px + py * py
    vx, vy = dx * k, dy * k
    vh = w * (0.62 + 0.45 * _s(h / 0.03) - 0.25 * _s((h - 0.08) / 0.20)) * (0.55 + 0.45 * math.exp(-r2 / (0.030 * 0.030)))
    if h < 0.02:                                                   # the column draws in above the ember
        vx -= px * 9.0 * (1 - h / 0.02)
        vy -= py * 9.0 * (1 - h / 0.02)
    wide = 1.5 * _s((h - 0.07) / 0.09)                             # where the column grows slower it grows wider
    vx += px * wide
    vy += py * wide
    for i in range(M.shape[0]):
        k_, om, ph, ex, ey, U, L, h0, l = M[i]
        A = U * _s((h - h0) / l)
        if A <= 0.0:
            continue
        s = px * ex + py * ey
        g = math.exp(-(s / L) ** 2)
        a = k_ * h - om * t + ph
        u = -A * math.cos(a) * g                                   # both from one stream function: the air goes round, it is not made or lost
        vx += u * ex
        vy += u * ey
        vh += A / k_ * math.sin(a) * g * (-2 * s / (L * L))
    return vx, vy, vh


@nb.njit(parallel=True, fastmath=True, cache=False)
def _carry(P, age, t, M, w, D):
    n, m, _ = P.shape
    for j in nb.prange(m):
        N = max(1, int(math.ceil(age[j] / STEP)))
        dt = age[j] / N
        for i in range(n):
            x, y, h = P[i, j]
            q = t - age[j]
            for _ in range(N):
                a, b, c = _air(x, y, h, q, M, w, D)
                a, b, c = _air(x + a * dt / 2, y + b * dt / 2, h + c * dt / 2, q + dt / 2, M, w, D)
                x, y, h, q = x + a * dt, y + b * dt, h + c * dt, q + dt
            P[i, j, 0], P[i, j, 1], P[i, j, 2] = x, y, h


@nb.njit(fastmath=True, cache=False)
def _lay(out, X, Y, S, W):
    h, w = out.shape
    for n in range(X.size):
        s, g = S[n], W[n]
        if g <= 0.0:
            continue
        r = int(2.6 * s) + 1
        x, y = X[n], Y[n]
        x0, x1, y0, y1 = max(0, int(x) - r), min(w, int(x) + r + 1), max(0, int(y) - r), min(h, int(y) + r + 1)
        c, e = g / (6.2832 * s * s), 0.5 / (s * s)
        for j in range(y0, y1):
            a = c * math.exp(-e * (j + 0.5 - y) ** 2)
            for i in range(x0, x1):
                out[j, i] += a * math.exp(-e * (i + 0.5 - x) ** 2)


def waves(seed, w):
    """What grows in the column: a few long waves and some shorter ones, each leaning its own way."""
    rng = np.random.default_rng(seed)
    M = []
    for lam, U, h0, l in ((0.118, 0.22, 0.060, 0.13), (0.082, 0.25, 0.085, 0.12), (0.060, 0.24, 0.100, 0.11), (0.046, 0.20, 0.115, 0.10), (0.034, 0.14, 0.130, 0.09)):
        for q in (0, 1):
            k = 2 * math.pi / (lam * rng.uniform(0.9, 1.1))
            a = rng.uniform(0, math.pi)
            M.append((k, k * w * rng.uniform(0.50, 0.66), rng.uniform(0, 6.28), math.cos(a), math.sin(a), U * w * (1.0 if q == 0 else 0.6), max(0.016, 0.62 / k * 2), h0, l))
    return np.array(M)


def thickness(cam, project, coc, item, t, shape):
    """How much smoke each line of sight goes through: (h, w), 1 = the straight thread over the ember."""
    w, gone = item.get("speed", 0.17), item.get("gone", 0.235)
    M, half = waves(item["seed"], w), item.get("half", 0.0034)
    M[:, 5] *= item.get("wild", 1.8)
    M[:, 7] -= item.get("early", 0.015)
    D = np.array([item.get("draught", 0.022), 0.95, 0.7 + item["seed"], 2.1, 4.0 + item["seed"]])
    lanes, many = 9, 760
    age = np.linspace(0.0, 1.55 * gone / w, many)
    c = np.linspace(-1, 1, lanes)
    P = np.zeros((lanes, many, 3))
    tw = 0.5 * np.sin(0.8 * (t - age) + item["seed"])              # the band turns a little as the ash burns back
    P[..., 0] = half * c[:, None] * np.cos(tw)
    P[..., 1] = half * c[:, None] * np.sin(tw) + 0.3 * half * (1 - c[:, None] ** 2)
    _carry(P, age, float(t), M, w, D)
    import cv2
    n, m = 40, many * 5
    Q = np.stack([cv2.resize(P[..., i], (m, n), interpolation=cv2.INTER_CUBIC) for i in range(3)], -1)
    h = Q[..., 2]
    x, y, z = project(cam, Q.reshape(-1, 3) + np.array(item["at"]))
    big = cam["f"] / z                                             # pixels to a metre
    old = np.tile(np.linspace(0, age[-1], m), (n, 1)).ravel()
    s = np.sqrt((big * (0.00034 + 0.0016 * np.clip(old - 0.35, 0, None) ** 1.2)) ** 2 + 0.55 ** 2 + (coc(cam, z) * 0.22) ** 2)
    fade = (1 - np.clip((h.ravel() - 0.110) / (gone - 0.110), 0, 1)) ** 0.9 * np.clip(h.ravel() / 0.003, 0, 1)
    out = np.zeros(shape, np.float64)
    _lay(out, x, y, np.minimum(s, 9.0), fade)
    k = float(np.median(big))
    per = n * m / age[-1] / (w * 1.05 * k)                         # specks to a pixel of the straight thread, and how wide it is there
    return out / (per / (2.5066 * math.hypot(k * 0.00085, 0.6)))
