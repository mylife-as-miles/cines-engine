"""One unbroken fall: what a whole head of long hair does at one height (a ledge where it leaves the head, a dent under the skull) is
taken out of it. The outline of the back, for every direction, is drawn as a taut string would run, outwards only, and the hair
goes with it; the single locks keep their own lines. Arithmetic only; settle_hair.py calls it, or: fall.py who pose"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree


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


def skull(skin, head):
    """The middle of the skull in world axes: crown() and its neighbours measure from there."""
    t = skin[skin[:, 2] > head[2] + 0.09]
    return np.array([(t[:, 0].min() + t[:, 0].max()) / 2, (t[:, 1].min() + t[:, 1].max()) / 2, head[2] + 0.070])


def along(X):
    return np.c_[np.zeros(len(X)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)]


def round_crown(X, c, lift=0.007, wide=0.078, cell=0.006, even=0.0, log=print):
    """The top of the head seen against a window: a flat place or a step in the outline is drawn taut, and the whole is rounded up by
    `lift`. Roots stay on the skin; a centimetre on, the hair has its height."""
    from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator
    from scipy.spatial import ConvexHull
    d = X - c
    g = np.arange(-0.108, 0.1081, cell)
    i, j = (np.round((d[..., q] - g[0]) / cell).astype(int) for q in (0, 1))
    ok = (i >= 0) & (i < len(g)) & (j >= 0) & (j < len(g)) & (d[..., 2] > 0)
    key, z = (i * len(g) + j)[ok], d[..., 2][ok]
    o = np.lexsort((z, key))
    key, z = key[o], z[o]
    u, first, n = np.unique(key, return_index=True, return_counts=True)
    m = n > 6
    Z = np.full(len(g) ** 2, np.nan)
    Z[u[m]] = z[(first + 0.93 * n).astype(int)[m]]
    Z = Z.reshape(len(g), -1)
    gx, gy = np.meshgrid(g, g, indexing="ij")
    rho = np.hypot(gx, gy)
    have = np.isfinite(Z) & (rho < wide + 0.022)
    soft = gaussian_filter(np.where(have, Z, 0), 1.0) / np.maximum(gaussian_filter(have.astype(float), 1.0), 1e-3)
    other = np.where(have & have[::-1], np.clip(soft[::-1] - soft, 0, 0.012), 0) * even      # the lower side of a parting comes up to the other
    other = gaussian_filter(other, 0.8)
    soft = soft + other
    p = np.c_[gx[have], gy[have], soft[have]]
    H = ConvexHull(p)
    up = np.unique(H.simplices[H.equations[:, 2] > 0.05])
    hull = LinearNDInterpolator(p[up, :2], p[up, 2])(gx, gy)
    taut = np.where(np.isfinite(hull) & have, np.clip(hull - soft, 0, 0.009), 0)
    fade = smooth((wide + 0.006 - rho) / 0.030)
    taut = taut + other
    add = gaussian_filter(taut, 1.3) * fade + lift * np.clip(1 - (rho / wide) ** 2, 0, 1) ** 1.4
    f = RegularGridInterpolator((g, g), add, bounds_error=False, fill_value=0.0)
    up = f(d[..., :2]) * smooth(along(X) / 0.014) * smooth((d[..., 2] - 0.010) / 0.030)
    X = X.copy()
    X[..., 2] += up
    log(f"  hair: the crown rounded, {1000 * up.max():.1f} mm higher at most, {1000 * (gaussian_filter(taut, 1.3) * fade).max():.1f} of it to draw the outline taut")
    return X


def over_the_parting(X, R, C, c, skin, faces, rng, many=2000, wide=0.034, log=print):
    """The parting runs out behind the crown, and where the hair divides there the skin shows from behind as a pale notch. Hair that
    grows at that place falls straight back over it and joins the rest a hand's breadth down. Returns the arrays with the new
    hairs, and for every hair the old one it goes on as."""
    from bob import TOP, Sheet, capsule
    o = c - TOP
    th, u, r = capsule(X - o)
    m = Sheet(n=40, m=34)
    out = m.full(m.gather(th[:, 3:], u[:, 3:], r[:, 3:], 0.88), (1.0, 1.0))
    F = skin[faces]
    q = F.mean(1) - c
    F = F[(q[:, 2] > 0.050) & (q[:, 1] > -0.016) & (q[:, 1] < 0.060) & (np.abs(q[:, 0]) < wide)]
    w = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1)
    i = rng.choice(len(F), many, p=w / w.sum())
    a, b = rng.random((2, many))
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    Q = F[i, 0] + a[:, None] * (F[i, 1] - F[i, 0]) + b[:, None] * (F[i, 2] - F[i, 0])
    # where each joins: an outer hair that passes that height behind, near the same line
    at = np.abs(u - 0.165).argmin(1)
    row = np.arange(len(X))
    J = X[row, at]
    can = np.flatnonzero((np.abs(u[row, at] - 0.165) < 0.008) & (np.abs(th[row, at]) < 0.9) & (at < X.shape[1] - 8) & (r[row, at] > m.at(out, th[row, at], u[row, at]) - 0.006))
    _, k = cKDTree(J[can, :1]).query(c[:1] + (Q[:, :1] - c[:1]) * 1.35 + rng.normal(0, 0.006, (many, 1)), k=25)
    src = can[k[np.arange(many), rng.integers(0, 25, many)]]
    s, t = X.shape[1], np.linspace(0, 1, 24)[None, :, None]
    chord = (Q[:, None] - o) * (1 - t) + (J[src][:, None] - o) * t                       # over the outline from root to there
    a_, b_, r_ = capsule(chord)
    lie = m.at(out, a_, b_) - rng.uniform(0.0, 0.0022, many)[:, None]
    rise = smooth(t[..., 0] / 0.13)
    lie = r_[:, :1] * (1 - rise) + lie * rise
    lie = lie * (1 - smooth((t[..., 0] - 0.75) / 0.25)) + r_ * smooth((t[..., 0] - 0.75) / 0.25)
    d = chord - TOP
    low = (d[..., 2] < 0)[..., None]
    chord = chord + d * np.where(low, [1.0, 1.0, 0.0], [1.0, 1.0, 1.0]) * ((lie - r_) / r_)[..., None] + o
    new = np.empty((many, s, 3))
    rad, col = np.empty((many, s)), np.empty((many, s, 3))
    for n, h in enumerate(src):
        line = np.vstack([chord[n], X[h, at[h] + 1:]])
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        v = np.linspace(0, L[-1], s)
        new[n] = np.stack([np.interp(v, L, line[:, e]) for e in range(3)], 1)
        f = np.linspace(0, 1, s)
        rad[n], col[n] = np.interp(f, np.linspace(0, 1, s), R[h]), C[h]
    for _ in range(3):
        new[:, 1:-1] = 0.25 * new[:, :-2] + 0.5 * new[:, 1:-1] + 0.25 * new[:, 2:]
    log(f"  hair: {many} hairs fall back over the end of the parting, {len(can)} to join")
    return np.concatenate([X, new]), np.concatenate([R, rad]), np.concatenate([C, col]), np.r_[np.arange(len(X)), src]


def furrows(X, c, rng, bare=None, many=26, deep=(0.0020, 0.0048), width=(0.0018, 0.0038), log=print):
    """A few fine grooves from the crown to the tips, along the way the hair runs: all layers give way together, so nothing opens."""
    from bob import TOP, capsule
    th, u, r = capsule(X - c + TOP)
    mid = X.shape[1] // 2
    outer = np.flatnonzero((np.abs(th[:, mid]) < 2.1) & (u[:, -1] > 0.33))
    lead = []
    for a in np.linspace(-1.9, 1.9, many) + rng.normal(0, 0.03, many):
        q = outer[np.abs(th[outer, mid] - a) < 0.06]
        if len(q) > 5:
            lead.append(q[np.argsort(r[q, mid])[int(0.8 * len(q))]])
    d = np.zeros_like(r)
    for q in lead:
        o = np.argsort(u[q])
        a = np.interp(u, u[q][o], gaussian_filter1d(np.unwrap(th[q])[o], 2.0))
        far = np.abs((th - a + np.pi) % (2 * np.pi) - np.pi) * r
        from_, to = rng.uniform(0.08, 0.14), rng.uniform(0.36, 0.60)
        a_ = rng.uniform(*deep) * smooth((u - from_) / 0.06) * smooth((to - u) / 0.08) * (0.55 + 0.45 * smooth((u - 0.13) / 0.06))
        d = np.maximum(d, a_ * np.exp(-(far / rng.uniform(*width)) ** 2))
    if bare is not None:                                           # never nearer to the skin than a hair's layer
        h, _ = bare.at(X)
        d = np.minimum(d, np.clip(h - 0.0022, 0, None))
    e = X - c
    flat = np.where((e[..., 2] < 0)[..., None], e * [1, 1, 0], e)
    log(f"  hair: {len(lead)} fine grooves, up to {1000 * d.max():.1f} mm deep")
    return X - flat / np.maximum(np.linalg.norm(flat, axis=-1, keepdims=True), 1e-6) * d[..., None]


def close_gaps(X, R, cloth, rng, views=(-23, 0), px=0.0015, log=print):
    """Light cloth that shows through a closed place in the middle of thick hair, seen from behind: a few hairs from beside it are drawn
    across. The thin ends at the hem and at the sides are left as they are."""
    from scipy.ndimage import binary_dilation, binary_fill_holes, label, uniform_filter
    X, moved = X.copy(), np.zeros(len(X), bool)
    for turn in range(2):
        for v in views:
            t = np.radians(v)
            e, f = np.array([-np.cos(t), -np.sin(t)]), np.array([-np.sin(t), np.cos(t)])      # across the picture; toward the camera
            U, V_, D = X[..., :2] @ e, X[..., 2], X[..., :2] @ f
            u0, v0 = U.min() - 0.02, V_.min() - 0.02
            shape = (int((U.max() - u0 + 0.02) / px) + 1, int((V_.max() - v0 + 0.02) / px) + 1)
            front = np.full(shape, -9.0)                             # the cloth nearest to the camera
            a, b, q = ((cloth[:, :2] @ e - u0) / px).astype(int), ((cloth[:, 2] - v0) / px).astype(int), cloth[:, :2] @ f
            for i in range(-2, 3):
                for j in range(-2, 3):
                    m = (a + i >= 0) & (a + i < shape[0]) & (b + j >= 0) & (b + j < shape[1])
                    np.maximum.at(front, (a[m] + i, b[m] + j), q[m])
            s = np.linspace(0, 1, 5)[:-1]
            P = lambda A: (A[:, :-1, None] * (1 - s) + A[:, 1:, None] * s).reshape(len(A), -1)      # noqa: E731
            a, b, q = ((P(U) - u0) / px).astype(int), ((P(V_) - v0) / px).astype(int), P(D)
            long = np.repeat(np.linalg.norm(np.diff(X, axis=1), axis=-1), 4, axis=1) / 4
            seen = q > front[a, b] - 0.002
            cov = np.zeros(shape)
            np.add.at(cov, (a[seen], b[seen]), (2 * np.repeat(R[:, :-1], 4, axis=1) * long)[seen] / px ** 2)
            full = cov > 0.9
            body = binary_fill_holes(uniform_filter(full.astype(float), 9) > 0.80)      # where the hair is thick all round
            hole = body & ~full & (front > -5)
            lab, n = label(binary_dilation(hole, iterations=2))
            done = []
            for k in range(1, n + 1):
                i, j = np.nonzero((lab == k) & hole)
                if len(i) < 4:
                    continue
                lo, hi, z0, z1 = u0 + i.min() * px, u0 + (i.max() + 1) * px, v0 + j.min() * px, v0 + (j.max() + 1) * px
                zc, high = (z0 + z1) / 2, max(0.035, 0.7 * (z1 - z0))
                w = np.abs(V_ - zc)
                n_ = w.argmin(1)
                row = np.arange(len(X))
                at = U[row, n_]
                away = np.maximum(np.maximum(lo - at, at - hi), 0)
                can = np.flatnonzero((w.min(1) < 0.008) & (away > 0) & (away < 0.022) & ~moved & (D[row, n_] > np.median(front[i, j]) - 0.002))
                want = min(int(np.clip(len(i) * px * px / max(z1 - z0, px) / 0.00014 * 1.8, 8, 140)), len(can) // 5)
                if want < 4:
                    continue
                p = np.exp(-away[can] / 0.008)
                who = rng.choice(can, want, replace=False, p=p / p.sum())
                moved[who] = True
                du = (rng.uniform(lo, hi, want) - at[who])[:, None] * np.exp(-0.5 * ((V_[who] - zc) / high) ** 2)
                X[who, :, :2] += du[..., None] * e
                done.append((len(i), want))
            log(f"  hair: from {v:+d}: {len(done)} closed gaps in the thick of it, {sum(q for q, _ in done) * px * px * 1e4:.1f} cm2, {sum(q for _, q in done)} hairs drawn across")
    return X
