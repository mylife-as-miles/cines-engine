"""Let somebody's hair fall over the clothes they wear in a pose. Runs in the editor's solver environment (no Blender):

    $BE/venv/bin/python -B settle_hair.py <character> <pose> [--as name] [--samples 46] [--steps 240] [--many 1] [--wind x,y] [--scarf]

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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

from solid import Field  # noqa: E402

OUT = os.environ.get("CAST_OUT", "/home/user/cast/out")
SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]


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


def triangles(path, keep=None):
    """What finish.py made: [(P, T), ...]."""
    d = np.load(path)
    out = []
    for i, p in enumerate(json.loads(str(d["index"]))):
        if keep is None or keep(p["name"]):
            out.append((d[f"{i}_P"].astype(float), d[f"{i}_T"].astype(int)))
    return out


def worn(path):
    """What the editor dressed them in, and styled the hair over (cloth_body.py)."""
    d = np.load(path)
    return [(d[f"{i}:P"].astype(float), d[f"{i}:T"].astype(int)) for i, g in enumerate(json.loads(str(d["index"]))) if not g["shoe"]]


def with_skin(P, before, after, k=24):
    """Hairs rooted in skin that has moved: each goes along as the skin round its root does, turned as that is turned."""
    tree = cKDTree(before)
    u, of = np.unique(tree.query(P[:, 0])[1], return_inverse=True)
    near = tree.query(before[u], k=k)[1]
    A, B = before[near], after[near]
    a, b = A.mean(1), B.mean(1)
    U, _, V = np.linalg.svd(np.einsum("nki,nkj->nij", A - a[:, None], B - b[:, None]))
    flip = np.ones((len(u), 3))
    flip[:, 2] = np.sign(np.linalg.det(np.einsum("nij,njk->nik", U, V)))
    R = np.einsum("nji,nj,nkj->nik", V, flip, U)
    for _ in range(2):                                             # neighbours go together
        q = cKDTree(before[u]).query(before[u], k=10)[1]
        U, _, V = np.linalg.svd(R[q].mean(1))
        R = np.einsum("nij,njk->nik", U, V)
    return np.einsum("nij,nsj->nsi", R[of], P - a[of][:, None]) + b[of][:, None]


def relay(P, L):
    """Give every hair its own length back, from the root on."""
    for i in range(1, P.shape[1]):
        v = P[:, i] - P[:, i - 1]
        P[:, i] = P[:, i - 1] + v * (L[:, i - 1] / np.maximum(np.linalg.norm(v, axis=1), 1e-9))[:, None]
    return P


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def locks_of(X, size, rng):
    """Hairs that run side by side from root to tip belong to one lock. Returns each hair's lock and the locks' leading hairs."""
    n, s = X.shape[:2]
    F = np.concatenate([0.5 * X[:, 0], X[:, int(0.45 * s)], 0.8 * X[:, int(0.80 * s)]], 1)
    lead = rng.choice(n, max(40, n // size), replace=False)
    return cKDTree(F[lead]).query(F)[1], lead


def on_the_head(X, S, head, k, lock, rng):
    """The sleek cap of the editor's style made into hair: lifted at the crown, parted a little way down behind it, every
    lock lying a hair higher or lower than the next and wandering a little. k: the person's numbers (cast_spec.json)."""
    m = lock.max() + 1
    c, a = head + [0.0, -0.016, 0.070], np.array([0.079, 0.090, 0.095])
    out = (X - c) / a ** 2
    out /= np.maximum(np.linalg.norm(out, axis=-1, keepdims=True), 1e-9)
    root = (X[:, 0] - c) / a
    root /= np.linalg.norm(root, axis=1, keepdims=True)
    top = np.exp(-(np.arccos(np.clip(root @ (np.array([0, 0.45, 0.90]) / np.hypot(0.45, 0.90)), -1, 1)) / np.radians(62)) ** 2)
    f = np.clip(1 + 0.45 * rng.standard_normal(m), 0.25, 2.0)[lock]
    lift = k.get("lift", 0.012) * top * f
    lift = lift[:, None] * smooth(S / 0.035) * (1 - smooth((S - 0.11) / 0.16))
    ridge = (rng.uniform(-0.0012, 0.0034, m)[lock])[:, None] * smooth((S - 0.02) / 0.05)
    X = X + out * (lift + ridge)[..., None]
    # the parting goes on over the crown and is lost in the hair behind it; from it the hair falls to both sides
    x0 = k.get("part_x", 0.004) + 0.0016 * np.sin(X[:, 0, 1] * 130) + 0.0010 * np.sin(X[:, 0, 1] * 330 + 1.0)
    r = X[:, 0, 0] - x0
    way = np.where(r < 0, -1.0, 1.0)
    far = smooth((X[:, 0, 2] - (c[2] + k.get("part_low", 0.040))) / 0.030)          # 1 on top, 0 down the back of the head
    push = way * far * (0.0030 * np.exp(-np.abs(r) / 0.004) + 0.0085 * np.exp(-np.abs(r) / 0.022) * (X[:, 0, 1] > -0.02))
    X = X + (push[:, None] * smooth(S / 0.030) * (1 - 0.6 * smooth((S - 0.10) / 0.20)))[..., None] * [1.0, 0, 0]
    sway = rng.uniform(0.0010, 0.0032, m)[lock][:, None] * np.sin(2 * np.pi * S / rng.uniform(0.15, 0.27, m)[lock][:, None] + rng.uniform(0, 6.28, m)[lock][:, None])
    return X + (sway * smooth((S - 0.03) / 0.08))[..., None] * [1.0, 0, 0]


def cut(X, R, C, S, end):
    """Every hair cut off at its own length `end`, with the same number of points, thinner toward its tip."""
    n, s = S.shape
    q = np.linspace(0, 1, s)[None] * np.minimum(end, S[:, -1])[:, None]
    i = np.clip((S[:, None, :] <= q[..., None]).sum(-1) - 1, 0, s - 2) if n * s * s < 2e8 else \
        np.stack([np.clip(np.searchsorted(a, b, side="right") - 1, 0, s - 2) for a, b in zip(S, q)])
    a, b = np.take_along_axis(S, i, 1), np.take_along_axis(S, i + 1, 1)
    t = np.clip((q - a) / np.maximum(b - a, 1e-9), 0, 1)
    at = lambda V: np.take_along_axis(V, i[..., None], 1) * (1 - t[..., None]) + np.take_along_axis(V, (i + 1)[..., None], 1) * t[..., None]  # noqa: E731
    return at(X), at(R[..., None])[..., 0], at(C), q


def settle(cid, pose, name, samples=46, steps=240, many=1, wind=(0.0, 0.0), clump=0.62, wave=0.010, seed=5, scarf=False, again=False, log=print):
    """again: do not let it fall once more, only part, cut and colour what had settled."""
    t0 = time.time()
    k = SPEC[cid].get("blender", {}).get("hair", {})
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))
    folder = os.path.join(OUT, "pkg", f"{cid}-{pose}")
    a = np.load(os.path.join(OUT, "cloth", f"{cid}-a.npz"))
    skin, skin_t = d["skin"].astype(float), a["skin_faces"].astype(int)
    posed = os.path.isdir(folder)
    P0, r0, c0 = read(folder if posed else os.path.join(OUT, "pkg", f"{cid}-a"))
    if not posed:
        P0 = with_skin(P0, a["skin"].astype(float), skin)
    n, s0 = P0.shape[:2]
    rng = np.random.default_rng(seed)
    u0, u = np.linspace(0, 1, s0), np.linspace(0, 1, samples)
    X = CubicSpline(u0, P0, axis=1)(u)
    R = np.stack([np.interp(u, u0, q) for q in r0]) if n < 5e4 else r0
    C = np.stack([CubicSpline(u0, c0[..., q], axis=1)(u) for q in range(3)], -1).clip(0, 1)
    head = np.array(json.loads(str(d["joints"]))["head"])
    long = "longer" in k or "hem" in k
    L = np.linalg.norm(np.diff(X, axis=1), axis=-1)
    S = np.c_[np.zeros(n), np.cumsum(L, 1)]                        # how far along the hair
    if long:
        lock, lead = locks_of(X, 75, rng)
        X = on_the_head(X, S, head, k, lock, rng)
    lo, hi = X.min((0, 1)) - 0.10, X.max((0, 1)) + 0.10
    lo[2] -= 0.12
    old = worn(os.path.join(OUT, "cloth", f"{cid}-{pose}-worn.npz"))
    before = Field(old, [(skin, skin_t)], lo, hi)
    mine = os.path.join(OUT, "cloth", f"{cid}-{name or pose}-parts.npz")
    now = triangles(mine)
    if scarf:
        now += triangles(mine.replace("-parts", "-scarf-parts"), lambda q: q == "scarf")
    after = Field(now, [(skin, skin_t)], lo, hi)
    log(f"  hair: {n} hairs, solids ready in {time.time() - t0:.0f} s, field {before.d.shape}")
    # how high each hair lies over what is under it, as it was styled: that order is kept
    h0, _ = before.at(X)
    need = np.clip(h0, 0.0015, 0.045)
    hang = np.clip((S - 0.10) / 0.10, 0, 1) * np.clip((head[2] + 0.055 - X[..., 2]) / 0.06, 0, 1)        # the head's own shape stays
    hang = hang * hang * (3 - 2 * hang)
    hang = np.maximum.accumulate(hang, 1)
    inside = np.zeros(n, bool)
    if scarf and long:                                             # what was caught when the scarf was wound: most of what would
        front, nape = X[:, -1, 1] < head[1] - 0.015, X[:, 0, 2] < head[2] + 0.045                   # fall forward, half of the nape's
        draw = rng.random(lock.max() + 1)[lock]
        inside = (front & (draw < 0.95)) | (nape & (draw < 0.55)) | (draw < 0.10)
        bare = Field([], [(skin, skin_t)], lo, hi)
        log(f"  hair: {int(inside.sum())} hairs stay inside the scarf")
    if long:                                                       # grown past the editor's cut; cut to its own hem when it has settled
        more = (k.get("longer", 0) + 0.05) * np.clip((head[2] - 0.10 - X[:, -1, 2]) / 0.08, 0, 1)            # short hairs round the face stay short
        w = hang[:, 1:] * L
        L = L * (1 + hang[:, 1:] * (more / np.maximum(w.sum(1), 1e-6))[:, None])
        S = np.c_[np.zeros(n), np.cumsum(L, 1)]
    X0, V = X.copy(), np.zeros_like(X)
    pull = np.array([wind[0], wind[1], -9.81])
    dt = 1 / 120
    need = need * (1 - 0.45 * hang)                                # free lengths pack closer than they were styled
    axis = np.array(json.loads(str(d["joints"]))["neck_01"])
    moving, over = (np.arange(n), ~inside) if hang[:, -1].max() > 0.02 else (np.zeros(0, int), ~inside)
    raw = os.path.join(OUT, "hair", f"{cid}-{name or pose}-raw.npz")
    if again:
        q = np.load(raw)
        X, inside = q["X"].astype(float), q["inside"]
        over, steps = ~inside, 0
    for it in range(steps if len(moving) else 0):
        calm = 0.90 if it < 0.7 * steps else 0.75
        old_x = X.copy()
        force = np.broadcast_to(pull, X.shape).copy()
        if inside.any():                                           # toward the neck, where the scarf holds it
            to = axis[:2] - X[inside][..., :2]
            far = np.linalg.norm(to, axis=-1, keepdims=True)
            force[inside, :, :2] += 5.0 * to / np.maximum(far, 0.02) * smooth((head[2] + 0.02 - X[inside][..., 2:3]) / 0.06)
        X = X + V * calm + force * dt * dt * hang[..., None]
        X = X0 * (1 - hang[..., None]) + X * hang[..., None]
        for _ in range(2):
            X = relay(X, L)
            h, g = np.empty(X.shape[:2]), np.empty(X.shape)
            h[over], g[over] = after.at(X[over])
            if inside.any():
                h[inside], g[inside] = bare.at(X[inside])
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
            if np.percentile(fast, 98) < 2e-5:
                break
    os.makedirs(os.path.dirname(raw), exist_ok=True)
    if long and not again:
        np.savez(raw, X=X.astype(np.float32), inside=inside)
    if long:
        curl = curled(X, S) & ~inside
        X, R, C, S, hang = locks_and_hem(X, R, C, S, hang, lock, lead, k, head, inside, after, rng, clump, wave, log)
        keep = ~(curl | (alone(X, rng) & ~inside))
        log(f"  hair: {int(curl.sum())} curled and {int((~keep).sum() - curl.sum())} lone hairs left out")
        X, R, C, S, hang, inside, need = (v[keep] for v in (X, R, C, S, hang, inside, need))
        if "tone" in k:                                            # brown-black: every lock a little lighter or darker, tips a little lighter
            v = np.exp(0.26 * rng.standard_normal(lock.max() + 1))[lock[keep]] * np.exp(0.16 * rng.standard_normal(len(X)))
            C = np.array(k["tone"])[None, None] * v[:, None, None] * (1 + 0.35 * smooth((S / S[:, -1:] - 0.45) / 0.55))[..., None]
    for _ in range(3):
        o = ~inside
        h, g = after.at(X[o])
        X[o] += g * (np.clip(0.0012 + 0.5 * need[o] * hang[o] - h, 0, 0.02) * np.minimum(1, hang[o] * 3))[..., None]
    if inside.any():                                               # the caught ones end inside it
        h, _ = after.at(X[inside])
        deep = (h < -0.016) & (X[inside][..., 2] < head[2] + 0.01)
        i = np.where(deep.any(1), deep.argmax(1), X.shape[1] - 1)
        X[inside], R[inside], C[inside], S[inside] = cut(X[inside], R[inside], C[inside], S[inside], np.take_along_axis(S[inside], i[:, None], 1)[:, 0])
    if many > 1:                                                   # every hair a small family, for close pictures
        q = np.repeat(np.arange(len(X)), many)
        o = rng.normal(0, 1, (len(q), 1, 3)) * 0.0009
        sway = rng.normal(0, 1, (len(q), 1, 3)) * 0.0019 * np.linspace(0, 1, X.shape[1])[None, :, None] ** 1.5
        o[::many] = 0
        sway[::many] = 0
        X, R, C = X[q] + o + sway, R[q] / np.sqrt(many) * 1.05, C[q]
    path = os.path.join(OUT, "hair", f"{cid}-{name or pose}.npz")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez(path, P=X.astype(np.float32), radius=R.astype(np.float32), colour=C.astype(np.float32))
    log(f"  hair: {len(X)} hairs settled in {time.time() - t0:.0f} s, lowest {X[..., 2].min():.3f}: {path}")


def locks_and_hem(X, R, C, S, hang, lock, lead, k, head, inside, after, rng, clump, wave, log=print):
    """Neighbours draw together toward their ends; the locks wander, so that they cross and lie over each other; the ends
    are cut in a shallow curve, lowest in the middle of the back, each lock and each hair at its own length."""
    n, m = len(X), lock.max() + 1
    part = S / S[:, -1:]
    sub = rng.choice(n, n // 14, replace=False)                    # strands within a lock
    of = sub[cKDTree(X[sub, int(0.7 * X.shape[1])]).query(X[:, int(0.7 * X.shape[1])])[1]]
    loose = rng.random(n) < 0.05
    w = smooth((part - 0.30) / 0.70) * clump * hang * (0.50 + 0.50 * rng.random(m))[lock][:, None]
    w2 = smooth((part - 0.25) / 0.45) * 0.55 * hang
    w, w2 = w * ~loose[:, None], w2 * ~loose[:, None]
    X = X * (1 - w2[..., None]) + X[of] * w2[..., None]
    X = X * (1 - w[..., None]) + X[lead][lock] * w[..., None]
    free = hang * smooth((S - 0.16) / 0.16)
    a, lam, ph = rng.uniform(0.003, 0.011, m), rng.uniform(0.24, 0.44, m), rng.uniform(0, 2 * np.pi, m)
    wander = a[lock][:, None] * np.sin(2 * np.pi * S / lam[lock][:, None] + ph[lock][:, None])
    T = np.gradient(X, axis=1)
    T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9)
    _, g = after.at(X)
    side = np.cross(T, g)
    side /= np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-9)
    X = X + side * (wander * free)[..., None] + g * (rng.uniform(0.0, 0.0055, m)[lock][:, None] * free)[..., None]
    # the hem
    top = k.get("hem", -1.0)                                       # without one, the editor's own cut
    x0 = float(np.median(X[~inside, -1, 0])) if (~inside).any() else 0.0
    e = np.where(rng.random(n) < 0.28, rng.exponential(0.060, n), rng.exponential(0.014, n)) + (rng.beta(1.2, 2.6, m) * 0.050)[lock]
    want = top + 0.045 * np.clip((X[:, -1, 0] - x0) / 0.12, -1.6, 1.6) ** 2 + np.minimum(e, 0.17)
    below = X[..., 2] < want[:, None]
    back = X[:, -1, 1] > head[1]                                   # what lies in front of the shoulders has a hem of its own, a little higher
    i = np.where(below.any(1), below.argmax(1), X.shape[1] - 1)
    end = np.take_along_axis(S, i[:, None], 1)[:, 0]
    end = np.where(below.any(1), end, S[:, -1] - np.minimum(e, 0.10))
    end = np.where(inside, S[:, -1], np.maximum(end, 0.25 * S[:, -1]))
    X, R, C, q = cut(X, R, C, S, end)
    hang = np.stack([np.interp(b, a_, h) for a_, b, h in zip(S, q, hang)])
    S = q
    log(f"  hair: {int((~inside & back).sum())} hairs down the back, hem {np.percentile(X[~inside & back, -1, 2], [2, 25, 50, 75]).round(3).tolist()}")
    tip = smooth((S[:, -1:] - S) / 0.055)
    R = R * (0.30 + 0.70 * np.where(S[:, -1:] > 0.12, tip, 1.0))
    if wave:                                                       # one soft wave in the ends
        T = np.gradient(X, axis=1)
        T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9)
        _, g = after.at(X)
        side = np.cross(T, g)
        side /= np.maximum(np.linalg.norm(side, axis=-1, keepdims=True), 1e-9)
        up = S[:, -1:] - S                                         # from the tip up
        amp = wave * np.exp(-(up / 0.15) ** 2) * hang * (0.5 + 0.9 * rng.random(m))[lock][:, None]
        X = X + side * (amp * np.sin(2 * np.pi * up / 0.20 + (ph * 0.35)[lock][:, None] + X[:, :1, 0] * 8.0))[..., None]
    return X, R, C, S, hang


def curled(X, S, step=3):
    """Hairs that came to rest with a length turned back up: straight hair does not. Small kinks are smoothed away later."""
    v = X[:, step:] - X[:, :-step]
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    up = (v[..., 2] > 0.30) & (S[:, :-step] > 0.17)
    return up.sum(1) >= 2


def alone(X, rng, apart=0.011):
    """Hairs far from all others: a few of them are hair in the light, more are a mistake."""
    far = np.zeros(len(X))
    for t in (0.6, 0.8, 1.0):
        q = X[:, min(int(t * X.shape[1]), X.shape[1] - 1)]
        far += cKDTree(q).query(q, k=7)[0][:, -1] > apart
    return (far >= 2) & (rng.random(len(X)) < 0.72)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cid")
    ap.add_argument("pose")
    ap.add_argument("--as", dest="name", default=None)
    ap.add_argument("--samples", type=int, default=46)
    ap.add_argument("--steps", type=int, default=240)
    ap.add_argument("--many", type=int, default=1)
    ap.add_argument("--wind", default="0,0")
    ap.add_argument("--again", action="store_true")
    ap.add_argument("--scarf", action="store_true", help="over the scarf that lay_scarf.py has laid")
    a = ap.parse_args()
    settle(a.cid, a.pose, a.name, a.samples, a.steps, a.many, tuple(float(v) for v in a.wind.split(",")), scarf=a.scarf, again=a.again, log=lambda m: print(m, flush=True))
    sys.exit(0)
