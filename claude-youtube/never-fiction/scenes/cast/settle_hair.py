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

from bob import bob  # noqa: E402
from fall import along, close_gaps, furrows, one_fall, over_the_parting, round_crown, skull  # noqa: E402
from groom import groom, smooth, sparse, turned  # noqa: E402
from solid import Field  # noqa: E402
from tied import Head, stubble, tied  # noqa: E402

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


def settle(cid, pose, name, samples=46, steps=240, many=1, wind=(0.0, 0.0), seed=5, scarf=False, again=False, log=print):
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
    path = os.path.join(OUT, "hair", f"{cid}-{name or pose}.npz")
    if "tied" in k:                                                # combed back and held: nothing falls
        hd = Head(a["skin"].astype(float), np.array(json.loads(str(a["joints"]))["head"]), skin)
        lo, hi = hd.o - [0.40, 0.40, 0.24], hd.o + [0.40, 0.40, 0.26]       # wide enough not to cut the shoulders open at the side
        low = hd.o - [0.24, 0.24, 0.075]                           # the head and its neck alone
        F = Field(triangles(os.path.join(OUT, "cloth", f"{cid}-{name or pose}-parts.npz")), [(skin, skin_t)], lo, hi)
        X, R, C = tied(P0[:, 0], hd, Field([], [(skin, skin_t)], low, hd.o + [0.24, 0.24, 0.26]), F, k["tied"], rng, samples, log, (skin, skin_t))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, P=X.astype(np.float32), radius=R.astype(np.float32), colour=C.astype(np.float32))
        log(f"  hair: {len(X)} hairs in {time.time() - t0:.0f} s: {path}")
        return
    if "bob" in k:                                                 # a smooth short cut of its own: nothing falls
        hd = Head(a["skin"].astype(float), np.array(json.loads(str(a["joints"]))["head"]), skin)
        lo, hi = hd.o - [0.40, 0.40, 0.24], hd.o + [0.40, 0.40, 0.26]
        F = Field(triangles(os.path.join(OUT, "cloth", f"{cid}-{name or pose}-parts.npz")), [(skin, skin_t)], lo, hi, bridge=0.006)
        own = np.linalg.norm(a["skin"].astype(float) - np.array(json.loads(str(a["joints"]))["head"]), axis=1) < 0.20
        low = hd.o - [0.24, 0.24, 0.13]
        X, R, C = bob(P0, c0, hd, skin[own], Field([], [(skin[own], own_faces(skin_t, own))], low, hd.o + [0.24, 0.24, 0.26]), F, k["bob"], rng, s=samples, beside=held(cid, pose, d), log=log)
        for _ in range(2):                                         # the second time takes what the first one's softness left of the step
            X = round_crown(X, skull(skin, np.array(json.loads(str(d["joints"]))["head"])), k.get("crown", 0.004) / 2, log=log)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, P=X.astype(np.float32), radius=R.astype(np.float32), colour=C.astype(np.float32))
        log(f"  hair: {len(X)} hairs in {time.time() - t0:.0f} s: {path}")
        return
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
    bare = Field([], [(skin, skin_t)], lo, hi) if long else None
    up = scarf and long and SPEC[cid]["poses"][pose].get("hair") == "lifted"      # both hands under it, lifting it out over the scarf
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
        if up:                                                     # only what hangs before her shoulders is still in it
            low = np.abs(X[..., 2] - head[2] - 0.02).argmin(1)
            inside = X[np.arange(n), low, 1] < head[1] - 0.012
            inside |= draw < 0.04
        log(f"  hair: {int(inside.sum())} hairs stay inside the scarf")
    if long:                                                       # grown past the editor's cut; cut to its own hem when it has settled
        more = (k.get("longer", 0) + 0.05) * np.clip((head[2] - 0.10 - X[:, -1, 2]) / 0.08, 0, 1)            # short hairs round the face stay short
        w = hang[:, 1:] * L
        L = L * (1 + hang[:, 1:] * (more / np.maximum(w.sum(1), 1e-6))[:, None])
        S = np.c_[np.zeros(n), np.cumsum(L, 1)]
    if up:
        X, hang = lifted(X, S, L, head, hang, ~inside)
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
        if "head_ids" in q:                                        # the head has been turned since: what lies on it goes along
            w = smooth((X[..., 2] - q["head"][2] + 0.10) / 0.12)
            X = X + (turned(q["head_skin"].astype(float), skin[q["head_ids"]])(X) - X) * w[..., None]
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
        ids = np.flatnonzero(skin[:, 2] > head[2] + 0.05)[::7]
        np.savez(raw, X=X.astype(np.float32), inside=inside, head_ids=ids, head_skin=skin[ids], head=head)
    if long:
        keep = ~(curled(X, S) & ~inside)
        log(f"  hair: {int((~keep).sum())} hairs that came to lie curled left out")
        X, R, C, S, hang, inside, need = (v[keep] for v in (X, R, C, S, hang, inside, need))
        if not scarf:                                              # no scarf's end for hair to lie over
            k = {**k, "veil": -9.0, "even": k.get("even", 60)}
        if up:
            k = {**k, "lifted": True, "veil": -9.0}
        X, S, keep, big, mid, end, loose = groom(X, S, hang, need, k, head, inside, after, bare, rng, log)
        X, R, C, q = cut(X, R, C, S, end)
        hang = np.stack([np.interp(b_, a_, h) for a_, b_, h in zip(S, q, hang)])
        S = q
        R = R * (0.30 + 0.70 * np.where(S[:, -1:] > 0.12, smooth((S[:, -1:] - S) / 0.055), 1.0))
        keep &= ~(alone(X) & ~inside & ~loose)
        X, R, C, S, hang, inside, need, big, mid = (v[keep] for v in (X, R, C, S, hang, inside, need, big, mid))
        seen = ~inside & (X[:, -1, 1] > head[1])
        log(f"  hair: {int((~keep).sum())} lone hairs left out; {int(seen.sum())} down the back, hem {np.percentile(X[seen, -1, 2], [2, 25, 50, 75]).round(3).tolist()}")
        if "tone" in k:                                            # brown-black: every lock a little lighter or darker, tips a little lighter
            v = np.exp(0.24 * rng.standard_normal(big.max() + 1))[big] * np.exp(0.16 * rng.standard_normal(mid.max() + 1))[mid] * np.exp(0.14 * rng.standard_normal(len(X)))
            C = np.array(k["tone"])[None, None] * v[:, None, None] * (1 + k.get("tips", 0.35) * smooth((S / S[:, -1:] - 0.45) / 0.55))[..., None]
    clear = 0.0012
    if long and not scarf:                                         # no ledge at the height of the chin; and clear of a light jumper, which would
        # glint through the strands wherever one dips into it
        X, clear = one_fall(X, head, log=log), 0.0034
        thin = sparse(X, big, np.flatnonzero(~inside))[big] * ~inside
        R = R * (1 + 0.8 * thin[:, None])
        log(f"  hair: {int((thin > 0.3).sum())} hairs in thin locks made stronger")
    if long:
        X, R, C, src = last_touch(X, R, C, d["skin"].astype(float), skin_t, head, bare, now, rng, k, log)
        S, hang, need, inside = along(X), hang[src], need[src], inside[src]
    for _ in range(3):
        o = ~inside
        h, g = after.at(X[o])
        X[o] += g * (np.clip(clear + 0.5 * need[o] * hang[o] - h, 0, 0.02) * np.minimum(1, hang[o] * 3))[..., None]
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
    if "stubble" in k:
        more = stubble(a["skin"].astype(float), np.array(json.loads(str(a["joints"]))["head"]), skin, skin_t, (X, C), k["stubble"], rng, X.shape[1], log)
        X, R, C = (np.concatenate([v, w]) for v, w in zip((X, R, C), more))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez(path, P=X.astype(np.float32), radius=R.astype(np.float32), colour=C.astype(np.float32))
    log(f"  hair: {len(X)} hairs settled in {time.time() - t0:.0f} s, lowest {X[..., 2].min():.3f}: {path}")


def lifted(X, S, L, head, hang, who, high=0.078, near=0.50):
    """Hair held out behind her by both hands, drawn together a little, at the moment she lets it fall over them. Above `high` it
    lies on the head as before; from there on it is free. near: how wide it stays."""
    X, hang = X.copy(), hang.copy()
    i = np.flatnonzero(who)
    low = (X[i, :, 2] < head[2] + high) & (S[i] > 0.02)
    at = np.where(low.any(1), low.argmax(1), X.shape[1] - 1)
    s0 = np.take_along_axis(S[i], at[:, None], 1)
    P = np.take_along_axis(X[i], at[:, None, None].repeat(3, 2), 1)
    t = np.clip(S[i] - s0, 0, None)
    x = head[0] + (P[..., 0] - head[0]) * (1 - (1 - near) * smooth(t / 0.14))
    Y = np.stack([x, P[..., 1] + 0.97 * t, P[..., 2] + 0.05 * np.sin(np.clip(t / 0.10, 0, np.pi)) - 0.12 * t], -1)
    X[i] = np.where((t > 0)[..., None], Y, X[i])
    X[i] = relay(X[i], L[i])
    hang[i] = smooth(t / 0.035)
    return X, hang


def last_touch(X, R, C, skin, skin_t, head, bare, cloth, rng, k, log):
    """Long hair seen from behind against a window or a lit wall: a round crown without a pale notch, fine grooves, no closed gaps."""
    c = skull(skin, head)
    if os.environ.get("KEEP_TOUCH"):                               # to try this step alone: fall_try.py
        np.savez(os.environ["KEEP_TOUCH"], X=X, R=R, C=C)
    own = np.linalg.norm(skin - c, axis=1) < 0.14
    X = round_crown(X, c, k.get("crown", 0.007), log=log)
    X, R, C, src = over_the_parting(X, R, C, c, skin[own], own_faces(skin_t, own), rng, log=log)
    X = furrows(X, c, rng, bare, log=log)
    X = close_gaps(X, R, np.vstack([P for P, _ in cloth]), rng, log=log)
    return X, R, C, src


def own_faces(T, keep):
    """The triangles between the points that are kept, numbered anew."""
    new = np.cumsum(keep) - 1
    return new[T[keep[T].all(1)]]


def held(cid, pose, d):
    """Points of a phone at the ear and of the hand that holds it: the hair lies flat under them. None without one."""
    p = SPEC[cid]["poses"][pose]
    sd = next((s[0] for s, w in p.get("holds", {}).items() if "ear" in w), None)
    if sd is None:
        return None
    J = {n: np.array(v) for n, v in json.loads(str(d["joints"])).items()}
    w, k, i, q = J[f"hand_{sd}"], J[f"middle_01_{sd}"], J[f"index_01_{sd}"], J[f"pinky_01_{sd}"]
    a = (k - w) / np.linalg.norm(k - w)                            # along the hand
    c = (i - q) - a * ((i - q) @ a)
    c /= np.linalg.norm(c)                                         # toward the index side
    n = np.cross(a, c)                                             # out of the palm, toward the head
    n *= np.sign((J["head"] + [0, 0, 0.06] - w) @ n)
    up = c * np.cos(np.radians(62)) + a * np.sin(np.radians(62))      # as things.in_hand lays it
    x = np.cross(up, n)
    o = w + a * np.linalg.norm(k - w) * 1.02 + c * 0.006 + n * 0.0305
    u, v = np.meshgrid(np.linspace(-0.036, 0.036, 19), np.linspace(-0.074, 0.074, 38))
    return o + u.ravel()[:, None] * x + v.ravel()[:, None] * up


def push(cid, pose, name, scarf=True, log=print):
    """The finished hair as it is, only lifted out of clothes that were changed a little under it."""
    path = os.path.join(OUT, "hair", f"{cid}-{name or pose}.npz")
    d, a, q = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz")), np.load(os.path.join(OUT, "cloth", f"{cid}-a.npz")), np.load(path)
    X = q["P"].astype(float)
    mine = os.path.join(OUT, "cloth", f"{cid}-{name or pose}-parts.npz")
    now = triangles(mine) + (triangles(mine.replace("-parts", "-scarf-parts"), lambda n: n == "scarf") if scarf else [])
    field = Field(now, [(d["skin"].astype(float), a["skin_faces"].astype(int))], X.min((0, 1)) - 0.10, X.max((0, 1)) + 0.10)
    S = np.c_[np.zeros(len(X)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=-1), 1)]
    free = smooth((S - 0.10) / 0.08)
    total = np.zeros(X.shape[:2])
    for _ in range(3):
        h, g = field.at(X)
        up = np.where(h > -0.045, np.clip(0.0016 - h, 0, 0.02), 0) * free
        near = up.copy()
        for _ in range(4):                                         # a hair gives way as a whole, not point by point
            up[:, 1:-1] = np.maximum(near[:, 1:-1], 0.25 * up[:, :-2] + 0.5 * up[:, 1:-1] + 0.25 * up[:, 2:])
        X = X + g * up[..., None]
        total += up
    np.savez(path, P=X.astype(np.float32), radius=q["radius"], colour=q["colour"])
    log(f"  hair: {int((total.max(1) > 0.001).sum())} of {len(X)} hairs moved by more than 1 mm, {1000 * total.max():.0f} mm at most")


def curled(X, S, step=3):
    """Hairs that came to rest with a length turned back up: straight hair does not. Small kinks are smoothed away later."""
    v = X[:, step:] - X[:, :-step]
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
    up = (v[..., 2] > 0.30) & (S[:, :-step] > 0.17)
    return up.sum(1) >= 2


def alone(X, apart=0.010):
    """Hairs far from all others. The few that are meant to fly loose are chosen in groom.py."""
    far = np.zeros(len(X))
    for t in (0.5, 0.7, 0.85, 1.0):
        q = X[:, min(int(t * X.shape[1]), X.shape[1] - 1)]
        far += cKDTree(q).query(q, k=9)[0][:, -1] > apart
    return far >= 2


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
    ap.add_argument("--push", action="store_true", help="only lift the finished hair out of changed clothes")
    a = ap.parse_args()
    if a.push:
        push(a.cid, a.pose, a.name, a.scarf, log=lambda m: print(m, flush=True))
        sys.exit(0)
    settle(a.cid, a.pose, a.name, a.samples, a.steps, a.many, tuple(float(v) for v in a.wind.split(",")), scarf=a.scarf, again=a.again, log=lambda m: print(m, flush=True))
    sys.exit(0)
