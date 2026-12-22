"""Her hooded jacket on the back of the hospital chair, as anybody leaves one: the chair wears it, seen from behind. The body
goes round the chair's back and hangs in loose folds to a ribbed hem, the hood falls back as a soft sack, the sleeves hang
beside it with their ribbed cuffs. Plum fleece, no print, no label. Shaped from its pattern in the chair's own frame
(x to the chair's right as it is seen from behind, y the way the chair faces, z up)."""
import math

import bpy  # first
import numpy as np
from mathutils import Matrix, Vector

import safe_room_mats as mt


def _soft(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _pw(v, p):
    return np.sign(v) * np.abs(v) ** p


def body(J):
    """The body as rings round the chair's back: rows from the shoulders to the hem."""
    ph = np.radians(np.linspace(-160, 160, 190))
    t = np.linspace(0.0, 1.0, 76)
    T, PH = np.meshgrid(t, ph, indexing="ij")
    a, br, bf = 0.227 + 0.016 * T, 0.046 + 0.040 * _soft(0.0, 0.6, T), 0.036 + 0.006 * T
    s, c = np.sin(PH), np.cos(PH)
    x = a * _pw(s, 0.60)
    shut = np.sin(math.pi / 2 * np.clip(T / 0.085, 0.0, 1.0)) ** 0.8              # the shoulders close over the chair's top edge
    y = -np.where(c > 0, br, bf) * _pw(c, 0.62) * shut
    top = 0.874 - 0.20 * np.maximum(np.abs(x) - 0.105, 0.0) - 0.020 * np.exp(-(x / 0.075) ** 2)
    z = top - 0.635 * T
    # folds: long ones that open toward the hem, finer ones across them, fans that hang from the two corners of the chair
    f = 0.0125 * T ** 0.8 * np.sin(4.4 * PH + 1.0 + 0.9 * np.sin(2.6 * T)) + 0.0075 * T * np.sin(9.3 * PH + 2.1 + 1.6 * T)
    f = f + 0.0030 * T * np.sin(18.0 * PH + 0.6 + 4.0 * T) + 0.0022 * np.sin(7.0 * T * 3 + 3.0 * PH) * _soft(0.1, 0.4, T)
    for sx, k in ((-1, 0.0), (1, 1.7)):
        dx, dz = (x - sx * 0.198), (z - 0.842)
        d, an = np.hypot(dx, dz), np.arctan2(dz, dx * -sx)
        f = f + 0.0060 * np.sin(8.5 * an + k) * np.exp(-((d - 0.10) / 0.095) ** 2) * (c > -0.2)
    # the sag of the back between the shoulders, the slack that gathers over the hem
    f = f + 0.0050 * np.sin(26.0 * (T - 0.12) - 7.0 * (x / 0.22) ** 2) * np.exp(-((T - 0.20) / 0.11) ** 2) * (c > 0)
    f = f + 0.016 * np.exp(-((T - 0.865) / 0.052) ** 2) * (1 + 0.45 * np.sin(6.1 * PH + 0.3)) - 0.007 * _soft(0.915, 0.935, T)
    f = f * _soft(0.0, 0.10, T)
    n = np.hypot(s, c)
    x, y = x + f * s / n, y - f * c / n
    # in front of the chair's back the two halves only reach the seat
    front = _soft(0.05, -0.35, c)
    z = np.maximum(z, 0.482 * front + (z - 1.0) * (1 - front))
    z = z + 0.006 * np.sin(3.2 * PH + 0.8) * T
    lean = math.tan(math.radians(9.0))                                          # the chair's back leans; the cloth hangs plumb below its middle
    y = y + J + lean * np.minimum(0.0, 0.0) - 0.020 * _soft(0.70, 0.86, z)
    P = np.stack([x, y, z], -1)
    UV = np.stack([PH * 0.16, T * 0.635], -1)
    k = int(np.searchsorted(t, 0.922))
    return (P[:k + 1], UV[:k + 1]), (P[k:], UV[k:])


def sleeve(J, sx, seed):
    """One sleeve: it keeps a little of the arm's bend, hangs flat, and bunches over its cuff."""
    r = np.random.RandomState(seed)
    way = np.array([(0.186, -0.006, 0.850), (0.232, -0.012, 0.822), (0.262, -0.026, 0.735), (0.269, -0.052, 0.600), (0.258, -0.074, 0.470), (0.254, -0.064, 0.360), (0.262, -0.050, 0.262)])
    way[:, 0] += r.uniform(-0.006, 0.006, len(way)) * np.linspace(0, 1, len(way))
    way[:, 1] += r.uniform(-0.012, 0.012, len(way)) * np.linspace(0, 1, len(way))
    k = np.linspace(0, len(way) - 1, 88)
    C = _spline(way, k)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    L = s[-1]
    q = s / L
    rad = np.interp(q, (0, 0.10, 0.30, 0.55, 0.80, 0.885, 0.905, 1.0), (0.050, 0.064, 0.060, 0.052, 0.050, 0.052, 0.037, 0.035))
    n = 44
    an = np.linspace(0, 2 * math.pi, n, endpoint=False)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    side = np.cross(T, (0.0, 1.0, 0.0))
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    fwd = np.cross(side, T)
    P = np.empty((len(k), n, 3))
    ph = r.uniform(0, 6.28, 6)
    for i in range(len(k)):
        w = _soft(0.05, 0.2, q[i]) * (1 - _soft(0.895, 0.915, q[i]))
        # wrinkles lie slanting round it, tighter at the elbow and above the cuff
        e = 0.055 * np.sin(q[i] * 34 + 1.2 * np.sin(an + ph[0]) + ph[1]) + 0.040 * np.sin(q[i] * 61 + 2.0 * np.sin(an + ph[2]) + ph[3])
        e = e * (0.35 + 0.9 * math.exp(-((q[i] - 0.50) / 0.13) ** 2) + 1.0 * math.exp(-((q[i] - 0.84) / 0.07) ** 2)) + 0.07 * np.sin(2 * an + ph[4] + q[i] * 5)
        rr = rad[i] * (1 + w * e)
        flat = 0.90 - 0.30 * _soft(0.08, 0.35, q[i])
        P[i] = C[i] + np.outer(rr * np.cos(an) * (1.08 if q[i] > 0.1 else 1.0), side[i]) + np.outer(rr * np.sin(an) * flat, fwd[i])
    P[..., 0] *= sx
    P[..., 1] += J
    UV = np.stack(np.broadcast_arrays(an[None, :] * 0.045, s[:, None]), -1)
    c = int(np.searchsorted(q, 0.905))
    # the cuff turns in at its end
    inner = P[-1:] * 1.0
    mid = P[-1].mean(0)
    inner = np.stack([mid + (P[-1] - mid) * 0.80 + (0, 0, 0.012), mid + (P[-1] - mid) * 0.55 + (0, 0, 0.035)])
    cuff = np.concatenate([P[c:], inner])
    cuv = np.concatenate([UV[c:], UV[-2:]])
    return (P[:c + 1], UV[:c + 1]), (cuff, cuv)


def _spline(way, k):
    """Catmull-Rom through the points."""
    w = np.concatenate([[2 * way[0] - way[1]], way, [2 * way[-1] - way[-2]]])
    i = np.minimum(k.astype(int), len(way) - 2)
    t = (k - i)[:, None]
    a, b, c, d = w[i], w[i + 1], w[i + 2], w[i + 3]
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3)


def hood(J):
    """The hood, fallen back: a sack that hangs from the neck, its rim rolled, its inside in shadow."""
    th = np.radians(np.linspace(-118, 118, 96))
    v = np.linspace(0.0, 1.0, 46)                                                # 0 at the rim, 1 at the lowest point
    V, TH = np.meshgrid(v, th, indexing="ij")
    s, c = np.sin(TH), np.cos(TH)
    R0 = 1.0 / np.sqrt((s / 0.142) ** 2 + (c / 0.112) ** 2)
    zr = 0.835 + 0.036 * (np.abs(TH) / math.radians(118)) ** 1.5 + 0.004 * np.sin(5 * TH + 0.5)
    zb, zc = 0.578 + 0.020 * (1 - c), 0.750
    z = zr - V * (zr - zb)
    lo = np.clip((zc - z) / (zc - zb), 0, 1)
    up = np.clip((z - zc) / (zr - zc), 0, 1)
    r = R0 * np.where(z < zc, np.maximum(1 - lo ** 2.5, 0.0) ** 0.52, 1 - 0.10 * up ** 2)
    # it folds where it is heavy: crescents under the rim, the middle seam, one side lower than the other
    r = r + (0.0085 * np.sin(17 * V + 2.4 * c + 0.4) * np.exp(-((V - 0.42) / 0.26) ** 2) + 0.0045 * np.sin(29 * V - 3.1 * TH) * np.exp(-((V - 0.55) / 0.25) ** 2))
    r = r - 0.0045 * np.exp(-(TH / 0.045) ** 2) * (1 - 0.5 * V) + 0.0035 * np.exp(-((np.abs(TH) - 0.10) / 0.05) ** 2)
    r = np.maximum(r, 0.004)
    x, y = r * s, -r * c
    P = np.stack([x, y, z], -1)
    # over the rim and down inside
    back = []
    for k, (inn, down) in enumerate(((0.004, -0.0065), (0.011, -0.0045), (0.016, 0.004), (0.020, 0.030), (0.030, 0.075), (0.055, 0.110))):
        q = P[0].copy()
        f = 1 - inn / np.maximum(np.hypot(q[:, 0], q[:, 1]), 0.02)
        q[:, 0], q[:, 1], q[:, 2] = q[:, 0] * f, q[:, 1] * f, q[:, 2] - down
        back.append(q)
    P = np.concatenate([np.array(back[::-1]), P])
    a = math.radians(5.0)
    X, Z = P[..., 0].copy(), P[..., 2] - 0.85
    P[..., 0], P[..., 2] = X * math.cos(a) - Z * math.sin(a) + 0.004, X * math.sin(a) + Z * math.cos(a) + 0.85
    P[..., 1] += J - 0.022
    n = P.shape[0]
    UV = np.stack(np.broadcast_arrays(th[None, :] * 0.13, np.linspace(0, 0.33, n)[:, None]), -1)
    return P, UV


def build(R, J):
    from safe_room_set import curve, grid
    f, rb = mt.M["plum fleece"], mt.M["plum rib"]
    (p, uv), (ph, uvh) = body(J)
    obs = [grid("jk_body", p, uv, f, sub=1, thick=0.0035), grid("jk_hem", ph, uvh, rb, sub=1, thick=0.0045)]
    for sx, seed in ((-1, 3), (1, 8)):
        (p, uv), (pc, uvc) = sleeve(J, sx, seed)
        obs += [grid("jk_sleeve", p, uv, f, sub=1, close=True), grid("jk_cuff", pc, uvc, rb, sub=1, close=True)]
    p, uv = hood(J)
    obs.append(grid("jk_hood", p, uv, f, sub=1, thick=0.0030))
    obs.append(curve("jk_cord", [(0.088, J - 0.030, 0.868), (0.104, J - 0.056, 0.850), (0.112, J - 0.082, 0.790), (0.106, J - 0.092, 0.700), (0.110, J - 0.094, 0.665)], 0.0024, rb))
    for o in obs:
        o.matrix_world = R
    return obs
