"""house_exterior_sky's ramp and low band in numpy, for the late_response lens (checked against a Blender render)."""
import numpy as np, math
def dirs(W, H, lens=40.0, shift=0.08, sub=1):
    f = np.array([0.85, 400.0, 0.0]); f /= np.linalg.norm(f)
    r = np.array([f[1], -f[0], 0.0]); u = np.array([0, 0, 1.0])
    x = ((np.arange(W) + .5) / W - .5) * 36 / lens
    y = ((.5 - (np.arange(H) + .5) / H) * H / W + shift) * 36 / lens
    d = f + x[None, :, None] * r + y[:, None, None] * u
    return d / np.linalg.norm(d, axis=2, keepdims=True)
def ramp(x, stops):
    p = np.array([s[0] for s in stops]); c = np.array([s[1] for s in stops], float); n = len(p)
    i = np.clip(np.searchsorted(p, x, side="right"), 0, n)          # right-hand element
    out = np.zeros(x.shape + (3,))
    lo, hi = np.clip(i - 1, 0, n - 1), np.clip(i, 0, n - 1)
    f = np.where(hi > lo, (x - p[hi]) / np.where(hi > lo, p[lo] - p[hi], 1), 0.0)
    f = np.clip(f, 0, 1)[..., None]
    t0 = -f**3 / 6 + f**2 / 2 - f / 2 + 1 / 6
    t1 = f**3 / 2 - f**2 + 2 / 3
    t2 = -f**3 / 2 + f**2 / 2 + f / 2 + 1 / 6
    t3 = f**3 / 6
    c0, c3 = c[np.clip(hi + 1, 0, n - 1)], c[np.clip(lo - 1, 0, n - 1)]
    out = t3 * c3 + t2 * c[lo] + t1 * c[hi] + t0 * c0
    return np.where((x >= p[-1])[..., None], c[-1], np.where((x <= p[0])[..., None], c[0], out))
def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def base(spec, W, H):
    d = dirs(W, H); up = np.maximum(d[..., 2], 0)
    col = ramp(up, spec["ramp"])
    s = spec["sun"]; hl = math.hypot(s[0], s[1])
    side = d[..., 0] * s[0] / hl + d[..., 1] * s[1] / hl
    near = smooth(side, -.6, 1.0)
    rgb, h, ka, ks = spec["low"]
    k = np.clip(np.exp(-up / h) * (ka + near * ks), 0, 1)[..., None]
    col = col * (1 - k) + np.array(rgb) * k
    return col, near[..., None], up[..., None]
