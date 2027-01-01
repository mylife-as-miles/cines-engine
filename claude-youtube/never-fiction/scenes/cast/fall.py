"""One unbroken fall: what a whole head of long hair does at one height (a ledge where it leaves the head, a dent under the skull) is
taken out of it. The outline of the back, for every direction, is drawn as a taut string would run, outwards only, and the hair
goes with it; the single locks keep their own lines. Arithmetic only; settle_hair.py calls it, or: fall.py who pose"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def majorant(y):
    """The least concave line over y, on even steps."""
    k = [0]
    for i in range(1, len(y)):
        while len(k) > 1 and (y[k[-1]] - y[k[-2]]) * (i - k[-2]) <= (y[i] - y[k[-2]]) * (k[-1] - k[-2]):
            k.pop()
        k.append(i)
    return np.interp(np.arange(len(y)), k, y[k])


def one_fall(X, head, top=0.115, low=-0.20, much=1.0, log=print):
    """X: hairs, points, 3. top, low: from and down to where, from the head joint."""
    ax = head[:2] + [0, 0.010]
    dz, da = 0.005, 6.0
    zs, az = np.arange(low - 0.04, top + 0.02, dz), np.arange(-100, 100 + da, da)
    t = X[..., :2] - ax
    r, a, z = np.linalg.norm(t, axis=-1), np.degrees(np.arctan2(t[..., 0], t[..., 1])), X[..., 2] - head[2]
    i, j = np.round((z - zs[0]) / dz).astype(int), np.round((a - az[0]) / da).astype(int)
    R = np.full((len(zs), len(az)), np.nan)
    ok = (i >= 0) & (i < len(zs)) & (j >= 0) & (j < len(az))
    key = (i * len(az) + j)[ok]
    o = np.lexsort((r[ok], key))
    k, rr = key[o], r[ok][o]
    u, first, n = np.unique(k, return_index=True, return_counts=True)
    take = n > 12
    R.ravel()[u[take]] = rr[(first + 0.90 * n).astype(int)[take]]
    for c in R.T:                                                  # gaps
        g = np.isfinite(c)
        c[:] = np.interp(zs, zs[g], c[g]) if g.sum() > 5 else 0
    R = gaussian_filter(R, (1.0, 1.0), mode="nearest")
    span = (zs >= low) & (zs <= top)
    E = R.copy()
    for c in range(len(az)):
        E[span, c] = majorant(R[span, c])
    E = np.maximum(gaussian_filter1d(E, 3.5, axis=0, mode="nearest"), R)
    d = gaussian_filter(E - R, (2.0, 1.2), mode="nearest")
    w = smooth((zs - low) / 0.04) * smooth((top - zs) / 0.03)
    side = smooth((92 - np.abs(az)) / 25)
    d *= w[:, None] * side * much
    from scipy.interpolate import RegularGridInterpolator
    at = lambda G: RegularGridInterpolator((zs, az), G, bounds_error=False, fill_value=0.0)(np.stack([z, a], -1))      # noqa: E731
    deep = np.clip(1 - (at(R) - r) / 0.035, 0, 1)                   # what lies close to the head stays
    X = X.copy()
    X[..., :2] += t / np.maximum(r, 1e-6)[..., None] * (at(d) * deep)[..., None]
    log(f"  hair: one fall from the head to the shoulders, {1000 * d.max():.1f} mm outwards at most, at {zs[np.unravel_index(d.argmax(), d.shape)[0]]:+.3f} m")
    return X
