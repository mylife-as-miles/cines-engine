"""romania_table: numbers shared by the painter (romania_table_tex.py, graphics Python) and the set (Blender Python).

Plain numpy only. Sizes in metres. What is cut (bread, the sweet loaf) has one outline here, so that the painted cut face and
the modelled body fit each other.
"""
import numpy as np

# the tablecloth: its size, its woven band (one repeat along the edge, its depth) and where the band runs, measured from the hem
CLOTH = (2.16, 1.42)
BAND_REPEAT, BAND_DEPTH, BAND_REPEATS = 0.088, 0.07875, 6
BAND_AT = 0.052                                                  # hem to band, the wide band on the drop
LINE_AT = 0.300                                                  # hem to the narrow band that frames the table's top
LACE = (1.16, 1.50)                                              # one half of the lace curtain, flat
PANE = (0.447, 1.158)                                            # the glass of one casement of the window, and its three small panes (from, to) in height
PANES = ((0.046, 0.394), (0.404, 0.788), (0.798, 1.124))
RUG = (1.64, 1.12)                                               # the wall rug
LINEN_TILE = 0.256                                               # the plain weave's picture covers this much cloth
ROLLER = (0.42, 0.56)                                            # the painted wall's roller repeat


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def noise(u, v, seed):
    """Smooth value noise, -1..1, at u, v (arrays, in cells)."""
    u, v = np.broadcast_arrays(np.asarray(u, np.float64), np.asarray(v, np.float64))
    iu, iv = np.floor(u), np.floor(v)
    fu, fv = smooth(u - iu).astype(np.float32), smooth(v - iv).astype(np.float32)
    iu, iv = iu.astype(np.int64), iv.astype(np.int64)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 974634777) & 0x7FFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0x7FFFFFFF
        return (((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0).astype(np.float32)
    a = h(iu, iv) * (1 - fu) + h(iu + 1, iv) * fu
    b = h(iu, iv + 1) * (1 - fu) + h(iu + 1, iv + 1) * fu
    return a * (1 - fv) + b * fv


def fractal(u, v, seed, octaves=3, rough=0.5):
    out, k, a = 0.0, 1.0, 1.0
    for i in range(octaves):
        out, k, a = out + a * noise(u * k, v * k, seed + 31 * i), k * 2.03, a * rough
    return out / sum(rough ** i for i in range(octaves))


def loaf_outline(n=128):
    """The sweet loaf cut across (x across, z up, its foot at z = 0): straight sides from the tin, a top of two risen strands."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    x = 0.056 * np.sign(c) * np.abs(c) ** 0.55
    z = 0.050 + 0.050 * np.sign(s) * np.abs(s) ** 0.62
    up = smooth((z - 0.060) / 0.045)
    x = x * (1.0 + 0.10 * smooth((z - 0.020) / 0.050) - 0.02 * up)                       # it widens over the tin's edge
    z = z + up * (0.017 * np.exp(-((x + 0.024) / 0.021) ** 2) + 0.021 * np.exp(-((x - 0.022) / 0.022) ** 2) - 0.004)
    return np.stack([x, z], 1)


def bread_outline(n=128):
    """The round house loaf cut through its middle (x across, z up, its foot at z = 0)."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s = np.cos(t), np.sin(t)
    x = 0.118 * np.sign(c) * np.abs(c) ** 0.86
    z = np.where(s > 0, 0.030 + 0.072 * np.abs(s) ** 0.82, 0.030 - 0.030 * np.abs(s) ** 0.42)
    z = z + 0.004 * np.sin(5.0 * t + 0.6) * (s > 0)
    return np.stack([x, np.maximum(z, 0.0)], 1)


def outline_distance(P, X, Z):
    """Distance from the points X, Z to the closed outline P, positive inside."""
    d = np.full(X.shape, 1e9, np.float32)
    inside = np.zeros(X.shape, bool)
    for (x0, z0), (x1, z1) in zip(P, np.roll(P, -1, 0)):
        ex, ez = x1 - x0, z1 - z0
        t = np.clip(((X - x0) * ex + (Z - z0) * ez) / (ex * ex + ez * ez + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(X - x0 - t * ex, Z - z0 - t * ez).astype(np.float32))
        inside ^= ((z0 > Z) != (z1 > Z)) & (X < ex * (Z - z0) / (z1 - z0 + 1e-12) + x0)
    return np.where(inside, d, -d)
