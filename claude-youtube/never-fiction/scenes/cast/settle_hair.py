"""Let somebody's hair fall over the clothes they wear in a pose. Runs in the editor's solver environment (no Blender):

    $BE/venv/bin/python -B settle_hair.py <character> <pose> [--as name] [--samples 52] [--steps 240] [--many 1] [--wind x,y]

The editor styles hair over its own garments; a coat with a collar, or a scarf, is not there yet. This takes the hairs of
the package (hair.bin) as they were styled, keeps every root, every length and the order in which they lie over each other,
and lets their free lengths hang over the new clothes. The body and the clothes become one closed solid (a distance field
with the crevices between collar and neck bridged, as a head of hair bridges them).

Writes $CAST_OUT/hair/<character>-<name or pose>.npz: P (hairs x samples x 3, metres, z up), radius, colour. This is
Epic-derived geometry and stays outside Git.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from scipy import ndimage
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
CELL = 0.005


def read(folder):
    """The package's hairs: points, radii and colours."""
    k = json.load(open(os.path.join(folder, "look.json")))["hair"]
    raw = open(os.path.join(folder, "hair.bin"), "rb").read()
    n, s = k["count"], k["samples"]
    lo, hi = np.array(k["min"]), np.array(k["max"])
    P = np.frombuffer(raw, "<u2", n * s * 3).reshape(n, s, 3) / 65535 * (hi - lo) + lo
    r = np.frombuffer(raw, np.uint8, n * s, n * s * 6).reshape(n, s) / 255 * k["radius"]
    c = (np.frombuffer(raw, np.uint8, n * s * 3, n * s * 7).reshape(n, s, 3) / 255) ** 2
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1), r, c


def points_on(P, T, step):
    """Points spread over triangles, none further than about a step from the next."""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    m = np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)), np.linalg.norm(c - b, axis=1))
    k = np.clip(np.ceil(m / step).astype(int), 1, 40)
    out = []
    for q in np.unique(k):
        s = k == q
        for i in range(q + 1):
            for j in range(q + 1 - i):
                out.append(a[s] + (b[s] - a[s]) * (i / q) + (c[s] - a[s]) * (j / q))
    return np.vstack(out)


class Field:
    """Signed distance to a closed solid, on a grid: outside positive."""

    def __init__(self, sheets, solid, lo, hi, bridge=0.022):
        self.lo = np.asarray(lo, float)
        n = np.ceil((np.asarray(hi) - self.lo) / CELL).astype(int) + 1
        full = np.zeros(n, bool)
        for P, T in [*sheets, *solid]:
            on = ((P > self.lo - 0.05) & (P < np.asarray(hi) + 0.05)).all(1)
            T = T[on[T].all(1)]
            if not len(T):
                continue
            q = np.round((points_on(P, T, CELL * 0.8) - self.lo) / CELL).astype(int)
            q = q[((q >= 0) & (q < n)).all(1)]
            full[tuple(q.T)] = True
        # closed by a ball: gaps narrower than twice `bridge` are spanned; then everything the open air cannot reach is solid
        near = ndimage.distance_transform_edt(~full) * CELL <= bridge
        tag, _ = ndimage.label(~near)
        air = np.zeros_like(full)
        for i in np.unique(np.concatenate([tag[:, :, -1].ravel(), tag[0].ravel(), tag[-1].ravel(), tag[:, 0].ravel(), tag[:, -1].ravel()])):
            if i:
                air |= tag == i
        solid_ = ndimage.distance_transform_edt(~air) * CELL > bridge
        solid_ |= full
        d = ndimage.distance_transform_edt(~solid_) - ndimage.distance_transform_edt(solid_)
        self.d = ndimage.gaussian_filter(d.astype(np.float32) * CELL, 0.9)
        self.g = np.stack(np.gradient(self.d, CELL), -1).astype(np.float32)

    def at(self, X):
        q = ((X - self.lo) / CELL).reshape(-1, 3).T
        d = ndimage.map_coordinates(self.d, q, order=1, mode="nearest").reshape(X.shape[:-1])
        g = np.stack([ndimage.map_coordinates(self.g[..., k], q, order=1, mode="nearest") for k in range(3)], -1).reshape(X.shape)
        return d, g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-6)


def triangles(path, keep=None):
    """What finish.py made: [(P, T), ...]."""
    d = np.load(path)
    out = []
    for i, p in enumerate(json.loads(str(d["index"]))):
        if keep is None or keep(p["name"]):
            out.append((d[f"{i}_P"].astype(float), d[f"{i}_T"].astype(int)))
    return out


def worn(path, names=None):
    d = np.load(path)
    return [(d[f"{n}:P"].astype(float), d[f"{n}:T"].astype(int)) for n in sorted({k.split(":")[0] for k in d.files}) if names is None or n in names]


def relay(P, L):
    """Give every hair its own length back, from the root on."""
    for i in range(1, P.shape[1]):
        v = P[:, i] - P[:, i - 1]
        P[:, i] = P[:, i - 1] + v * (L[:, i - 1] / np.maximum(np.linalg.norm(v, axis=1), 1e-9))[:, None]
    return P


def settle(cid, pose, name, samples=52, steps=240, many=1, wind=(0.0, 0.0), clump=0.55, wave=0.010, seed=5, log=print):
    t0 = time.time()
    folder = os.path.join(OUT, "pkg", f"{cid}-{pose}")
    P0, r0, c0 = read(folder)
    n, s0 = P0.shape[:2]
    u0, u = np.linspace(0, 1, s0), np.linspace(0, 1, samples)
    X = CubicSpline(u0, P0, axis=1)(u)
    R = np.stack([np.interp(u, u0, q) for q in r0]) if n < 5e4 else r0
    C = np.stack([CubicSpline(u0, c0[..., k], axis=1)(u) for k in range(3)], -1).clip(0, 1)
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))
    a = np.load(os.path.join(OUT, "cloth", f"{cid}-a.npz"))
    skin, skin_t = d["skin"].astype(float), a["skin_faces"].astype(int)
    lo, hi = X.min((0, 1)) - 0.10, X.max((0, 1)) + 0.10
    lo[2] -= 0.12
    old = worn(os.path.join(OUT, "cloth", f"{cid}-{pose}-worn.npz"))
    before = Field(old, [(skin, skin_t)], lo, hi)
    after = Field(triangles(os.path.join(OUT, "cloth", f"{cid}-{pose}-parts.npz")), [(skin, skin_t)], lo, hi)
    log(f"  hair: {n} hairs, solids ready in {time.time() - t0:.0f} s, field {before.d.shape}")
    L = np.linalg.norm(np.diff(X, axis=1), axis=-1)
    S = np.c_[np.zeros(n), np.cumsum(L, 1)]                        # how far along the hair
    head = np.array(json.loads(str(d["joints"]))["head"])
    # how high each hair lies over what is under it, as it was styled: that order is kept
    h0, _ = before.at(X)
    need = np.clip(h0, 0.0015, 0.045)
    hang = np.clip((S - 0.10) / 0.10, 0, 1) * np.clip((head[2] + 0.055 - X[..., 2]) / 0.06, 0, 1)        # the head's own shape stays
    hang = hang * hang * (3 - 2 * hang)
    hang = np.maximum.accumulate(hang, 1)
    X0, V = X.copy(), np.zeros_like(X)
    pull = np.array([wind[0], wind[1], -9.81])
    dt = 1 / 120
    need = need * (1 - 0.45 * hang)                                # free lengths pack closer than they were styled
    for it in range(steps):
        calm = 0.90 if it < 0.7 * steps else 0.75
        old_x = X.copy()
        X = X + V * calm + pull * dt * dt * hang[..., None]
        X = X0 * (1 - hang[..., None]) + X * hang[..., None]
        for _ in range(2):
            X = relay(X, L)
            h, g = after.at(X)
            lift = np.clip(need - h, 0, 0.012 if it > 20 else 0.03)
            X = X + g * (lift * np.minimum(1, hang * 3))[..., None]
        # a little stiffness: each point leans toward the middle of its neighbours
        m = 0.5 * (X[:, :-2] + X[:, 2:])
        X[:, 1:-1] += 0.10 * hang[:, 1:-1, None] * (m - X[:, 1:-1])
        X = relay(X, L)
        V = X - old_x
        fast = np.linalg.norm(V, axis=-1, keepdims=True)
        V *= np.minimum(1, 0.02 / np.maximum(fast, 1e-9))
        if it % 60 == 59:
            log(f"    step {it + 1}: moving {np.percentile(fast, 95) * 1000:.2f} mm, {100 * (h < -0.001).mean():.2f}% of points inside")
    # locks: neighbours draw together toward their ends, and the ends turn in one soft wave
    rng = np.random.default_rng(seed)
    mid = X[:, int(0.72 * samples)]
    lead = rng.choice(n, max(60, n // 75), replace=False)
    near = cKDTree(mid[lead]).query(mid)[1]
    G = X[lead][near]
    w = np.clip((S / S[:, -1:] - 0.35) / 0.65, 0, 1) ** 1.6 * clump * hang * (0.55 + 0.45 * rng.random((len(lead), 1)))[near]
    X = X * (1 - w[..., None]) + G * w[..., None] if clump else X
    if wave:
        T = np.gradient(X, axis=1)
        T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9)
        side = np.cross(T, [0, 1.0, 0])
        side /= np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-9)
        back = S[:, -1:] - S                                       # from the tip up
        ph = (rng.random(len(lead)) * 2.2 + 3.0 * np.sin(lead * 0.37))[near][:, None] * 0.5 + mid[:, :1] * 9.0
        amp = wave * np.exp(-(back / 0.16) ** 2) * hang * (0.6 + 0.8 * rng.random(len(lead)))[near][:, None]
        X = X + side * (amp * np.sin(2 * np.pi * back / 0.19 + ph))[..., None]
    for _ in range(3):
        h, g = after.at(X)
        X = X + g * (np.clip(0.0012 + 0.5 * need * hang - h, 0, 0.02) * np.minimum(1, hang * 3))[..., None]
    if many > 1:                                                   # every hair a small family, for close pictures
        k = np.repeat(np.arange(n), many)
        o = rng.normal(0, 1, (len(k), 1, 3)) * 0.0009
        sway = rng.normal(0, 1, (len(k), 1, 3)) * 0.0016 * np.linspace(0, 1, samples)[None, :, None] ** 1.5
        o[::many] = 0
        sway[::many] = 0
        X, R, C = X[k] + o + sway, R[k] / np.sqrt(many) * 1.15, C[k]
    path = os.path.join(OUT, "hair", f"{cid}-{name or pose}.npz")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez(path, P=X.astype(np.float32), radius=R.astype(np.float32), colour=C.astype(np.float32))
    log(f"  hair: {len(X)} hairs settled in {time.time() - t0:.0f} s, lowest {X[..., 2].min():.3f}: {path}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cid")
    ap.add_argument("pose")
    ap.add_argument("--as", dest="name", default=None)
    ap.add_argument("--samples", type=int, default=52)
    ap.add_argument("--steps", type=int, default=240)
    ap.add_argument("--many", type=int, default=1)
    ap.add_argument("--wind", default="0,0")
    a = ap.parse_args()
    settle(a.cid, a.pose, a.name, a.samples, a.steps, a.many, tuple(float(v) for v in a.wind.split(",")), log=lambda m: print(m, flush=True))
    sys.exit(0)
