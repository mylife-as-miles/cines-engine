"""Drape one of the editor's own garments (its washed hoodie) on a character in a film pose. Same solver environment as
make_clothes.py:

    $PY -B carry_editor.py <character> <pose> [garment ...] [finish]

editor_clothes.py has taken the garment off the editor's A-pose export and made an even sheet of each of its pieces. Here the
sheets settle on the A-pose body, over the clothes of ours that lie under them, ride it into the pose and rest there, exactly
like the garments cut in patterns/; then every point of the editor's garment (seams, stitching, pocket, hood, cord) is carried
by the sheet under it. The new points go into <character>-<pose>-worn.npz in place of the rig's, where finish.py and assemble.py
find them. "finish" alone repeats only that last part.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

import drape as D  # noqa: E402
from make_clothes import layer, moving  # noqa: E402
from patterns.wearer import OUT, Wearer  # noqa: E402

SPEC = json.load(open(os.path.join(HERE, "cast_spec.json")))["characters"]

# weight g/m2, stiffness as in patterns/: a washed heavy cotton fleece and its ribbing
CLOTH = {
    "hoodie": {"body": dict(weight=420, warp=50, weft=42, shear=32, bend=9, stretch=0.9),
               "sleeves": dict(weight=420, warp=50, weft=42, shear=32, bend=9, stretch=0.9),
               "hood": dict(weight=520, warp=54, weft=48, shear=36, bend=16, stretch=0.9),
               "ribbing": dict(weight=520, warp=52, weft=26, shear=26, bend=16, stretch=0.9)},
}


GRIP = 0.86
UNDER = {"hoodie": ["trousers"]}                                  # clothes of ours it is draped over


def flat(P, T):
    """Each triangle laid flat on its own, its second axis along the garment's length."""
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    n = np.cross(e1, e2)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    up = np.tile([0.0, 0.0, 1.0], (len(T), 1))
    arm = np.abs(P[T].mean(1)[:, 0]) > 0.22                        # a sleeve's length runs down the arm
    up[arm] = [0.75, 0, -0.66]
    v = up - (up * n).sum(1, keepdims=True) * n
    v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    u = np.cross(v, n)
    z = np.zeros(len(T))
    return np.stack([np.stack([z, z], 1), np.stack([(e1 * u).sum(1), (e1 * v).sum(1)], 1), np.stack([(e2 * u).sum(1), (e2 * v).sum(1)], 1)], 1)


def joins(P, T, of, reach=0.016):
    """Pull the sheets of one garment together where the editor's are sewn: every point on a sheet's open edge to the
    nearest point of another sheet."""
    from finish import boundary_loops
    comp = np.arange(len(P))
    for _ in range(200):
        m = comp.copy()
        for a, b in ((0, 1), (1, 2), (2, 0)):
            np.minimum.at(m, T[:, a], comp[T[:, b]])
            np.minimum.at(m, T[:, b], comp[T[:, a]])
        if (m == comp).all():
            break
        comp = m
    out = []
    for L in boundary_loops(T):
        other = np.flatnonzero(comp != comp[L[0]])
        if not len(other):
            continue
        d, j = cKDTree(P[other]).query(P[L])
        if np.median(d) < reach:                                  # a seam, not a hem
            out += [(i, other[k], max(r * 0.6, 0.0015), 12.0) for i, k, r in zip(L, j, d) if r < 2.5 * reach]
    return out


def zipped(P, T, of, reach=0.022):
    """Close the seams between sheets with a strip of triangles: loops of two sheets that lie along each other."""
    from finish import boundary_loops
    loops = [np.array(L) for L in boundary_loops(T) if len(L) > 5]
    new, lab, used = [], [], set()
    for i in range(len(loops)):
        for j in range(i + 1, len(loops)):
            if i in used or j in used:
                continue
            A, B = loops[i], loops[j]
            d1, d2 = cKDTree(P[B]).query(P[A])[0], cKDTree(P[A]).query(P[B])[0]
            if max(np.percentile(d1, 80), np.percentile(d2, 80)) > reach:
                continue
            used |= {i, j}
            B = np.roll(B, -int(np.argmin(np.linalg.norm(P[B] - P[A[0]], axis=1))))
            q = lambda L, t: P[L[int(t * len(L)) % len(L)]]                  # noqa: E731
            if sum(np.linalg.norm(q(A, t) - q(B, t)) for t in (0.2, 0.4, 0.6, 0.8)) > sum(np.linalg.norm(q(A, t) - q(B, 1 - t)) for t in (0.2, 0.4, 0.6, 0.8)):
                B = np.r_[B[:1], B[1:][::-1]]
            a, b, na, nb = 0, 0, len(A), len(B)
            while a < na or b < nb:
                A0, B0, A1, B1 = A[a % na], B[b % nb], A[(a + 1) % na], B[(b + 1) % nb]
                go_a = b >= nb or (a < na and np.linalg.norm(P[A1] - P[B0]) <= np.linalg.norm(P[B1] - P[A0]))
                new.append((A0, A1, B0) if go_a else (A0, B1, B0))
                a, b = a + go_a, b + (not go_a)
            names = {of[np.flatnonzero((T == A[0]).any(1))[0]], of[np.flatnonzero((T == B[0]).any(1))[0]]}
            lab += ["ribbing" if "ribbing" in names else "sleeves"] * (len(new) - len(lab))
    return (np.vstack([T, new]), np.r_[of, lab], len(used) // 2) if new else (T, of, 0)


def recut(P, w, longer=0.0, hem=None, sleeve=0.0):
    """The same garment cut to measure, on the A pose: longer below the armpits and as wide at its new hem as the hips there
    want it (hem: its girth against theirs), the cuffs drawn up the arm by `sleeve` metres."""
    P = P.copy()
    smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))         # noqa: E731
    top, foot = w.armpit - 0.02, w.waist + 0.025                                # the rib below `foot` goes down as it is
    trunk = (np.abs(P[:, 0]) < 0.245) & (P[:, 2] < top)
    if longer:
        s = smooth((top - P[:, 2]) / (top - foot)) * trunk
        if hem:
            low = trunk & (P[:, 2] < foot)
            a = np.arctan2(P[low, 1] - P[low, 1].mean(), P[low, 0])
            r = np.array([np.linalg.norm(P[low][np.abs(a - b) < 0.10][:, :2] - [0, P[low, 1].mean()], axis=1).mean() for b in np.linspace(-np.pi, np.pi, 61)[1:-1]])
            b = np.linspace(-np.pi, np.pi, 61)[1:-1]
            ring = np.stack([r * np.cos(b), r * np.sin(b)], 1)
            now = np.linalg.norm(ring - np.roll(ring, 1, 0), axis=1).sum()
            want = hem * w.girth(P[low, 2].mean() - longer)
            k, yc = want / now - 1, P[low, 1].mean()
            P[:, 0] *= 1 + k * s
            P[:, 1] = yc + (P[:, 1] - yc) * (1 + k * s)
            print(f"  recut: hem {now:.2f} m round, now {want:.2f}, {longer * 100:.0f} cm lower")
        P[:, 2] -= longer * s
    if sleeve:
        for sd, sg in (("l", 1), ("r", -1)):
            E, W = w.J[f"lowerarm_{sd}"], w.J[f"hand_{sd}"]
            a = (W - E) / np.linalg.norm(W - E)
            t = (P - E) @ a / np.linalg.norm(W - E)
            m = (P[:, 0] * sg > 0.26) & (np.linalg.norm(P - E - np.outer((P - E) @ a, a), axis=1) < 0.16)
            P -= np.outer(smooth(t / 0.80) * m, a) * sleeve
    return P


def hold(P, T, of):
    """What stays put on the wearer: the ribbed cuffs on the wrists."""
    c = np.unique(T[of == "ribbing"])
    return c[np.abs(P[c, 0]) > 0.30]


def carried(P0, sheet0, sheet1, T, of_sheet, near):
    """Points P0 of the editor's garment after its sheet moved from sheet0 to sheet1. near: per point, which sheets it
    may ride on (names) or None."""
    N0, N1 = D.vertex_normals(sheet0, T), D.vertex_normals(sheet1, T)
    out = np.zeros_like(P0)
    key = np.array([k or "" for k in near])
    for k in np.unique(key):
        rows = np.flatnonzero(key == k)
        t = T if k == "" else T[np.isin(of_sheet, k.split("+"))]
        from finish import Solid
        f, _, _, _ = Solid(sheet0, t).closest(P0[rows], 0.3)
        cand = cKDTree(sheet0[t].mean(1)).query(f, k=12)[1]
        best, bw, bi = np.full(len(rows), 1e9), np.zeros((len(rows), 3)), np.zeros(len(rows), int)
        for c in cand.T:
            a, b, d = sheet0[t[c, 0]], sheet0[t[c, 1]], sheet0[t[c, 2]]
            n = np.cross(b - a, d - a)
            dd = (n * n).sum(1) + 1e-18
            v, w = (np.cross(f - a, d - a) * n).sum(1) / dd, (np.cross(b - a, f - a) * n).sum(1) / dd
            W = np.clip(np.stack([1 - v - w, v, w], 1), 0, 1)
            W /= W.sum(1, keepdims=True)
            r = np.linalg.norm((sheet0[t[c]] * W[..., None]).sum(1) - f, axis=1)
            m = r < best
            best[m], bw[m], bi[m] = r[m], W[m], c[m]
        q = t[bi]
        foot0, foot1 = (sheet0[q] * bw[..., None]).sum(1), (sheet1[q] * bw[..., None]).sum(1)
        n0, n1 = (N0[q] * bw[..., None]).sum(1), (N1[q] * bw[..., None]).sum(1)
        n0 /= np.linalg.norm(n0, axis=1, keepdims=True)
        n1 /= np.linalg.norm(n1, axis=1, keepdims=True)

        def frame(X, n):
            u = X[q[:, 1]] - X[q[:, 0]]
            u -= (u * n).sum(1, keepdims=True) * n
            u /= np.linalg.norm(u, axis=1, keepdims=True)
            return np.stack([u, np.cross(n, u), n], 1)
        local = np.einsum("nij,nj->ni", frame(sheet0, n0), P0[rows] - foot0)
        out[rows] = foot1 + np.einsum("nij,ni->nj", frame(sheet1, n1), local)
    return out


def run(cid, pose, names=("hoodie",), log=print):
    w = Wearer(cid)
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-editor.npz"))
    last = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))["frames"][-1].astype(float) if pose != "a" else w.P
    for name in names:
        P, T, of = d[f"{name}_sheet_P"].astype(float), d[f"{name}_sheet_T"].astype(int), d[f"{name}_sheet_of"]
        T, of, seams = zipped(P, T, of)
        P = recut(P, w, **SPEC[cid].get("recut", {}).get(name, {}))
        # sheets come out of the editor facing out; make sure of it against the body
        from body import Body
        c = P[T].mean(1)
        _, foot, _ = Body(w.P.astype(np.float32), w.F).closest(c.astype(np.float32), 0.5)
        T, _ = D.orient(T, P, c - foot)
        rest = flat(P, T)
        # its bottom rib grips: knitted narrower than the body of it
        low = (of == "ribbing") & (np.abs(P[T][:, :, 0]) < 0.24).all(1) & (P[T][:, :, 2].max(1) < w.waist + 0.02 - SPEC[cid].get("recut", {}).get(name, {}).get("longer", 0))
        rest[low, :, 0] *= GRIP
        cl = {k: np.array([CLOTH[name][o][k] for o in of], float) for k in ("weight", "warp", "weft", "shear", "bend", "stretch")}
        per = {}
        for k in ("bend", "stretch"):
            s, n = np.zeros(len(P)), np.zeros(len(P))
            for q in range(3):
                np.add.at(s, T[:, q], cl[k])
                np.add.at(n, T[:, q], 1)
            per[k] = s / np.maximum(n, 1)
        pad = np.full(len(w.P), 0.0015) + w.hollows(w.waist, w.armpit + 0.08, 0.02)
        under = [u for u in UNDER[name] if os.path.exists(os.path.join(OUT, "cloth", f"{cid}-{pose}-{u}.npz"))]
        if under:
            pad = np.maximum(pad, layer(w, cid, pose, last, under))
        B, F, shift = moving(w, cid, pose, pad)
        x = P + shift
        # start clear of the padded body
        for _ in range(6):
            h, foot, _ = Body(B[0].astype(np.float32), F).closest(x.astype(np.float32), 0.2)
            nn = np.sign(h)[:, None] * (x - foot) / np.maximum(np.linalg.norm(x - foot, axis=1, keepdims=True), 1e-9)
            x += nn * np.clip(0.0035 - h, 0, 0.01)[:, None]
        pins = hold(P, T, of)
        tacks = joins(P, T, of)
        log(f"{cid} {pose} {name}: {len(P)} points, {len(pins)} held, {len(T)} triangles, {seams} seams closed, {len(tacks)} stitches, {len(D.crossings(x, T))} edges crossing")
        C = D.Cloth(x, T, rest, B[0], F, dict(cl, **per, damping=1.0), pins=pins, tacks=tacks or None, log=log)
        still = D.follow(x[pins], B[0][:len(w.P)], w.F, [b[:len(w.P)] for b in B]) if len(pins) else None
        first = None if still is None else still[:1]
        C.run([B[0]], 40, targets=first, label=f"{name} settles")
        C.run(B, 540, targets=still, label=f"{name} into {pose}")
        y = C.run([B[-1]], 420, targets=None if still is None else still[-1:], label=f"{name} rests", quiet=2.0)
        if SPEC[cid]["poses"].get(pose, {}).get("props", {}).get("seat"):
            y = gathered(y, P, T, rest, low, np.intersect1d(T[low], T[of == "body"]), B[-1], F, dict(cl, **per, damping=1.0), pins, tacks, log)
        log(f"  {name}: {len(D.crossings(y, T))} edges crossing at the end")
        np.savez_compressed(os.path.join(OUT, "cloth", f"{cid}-{pose}-{name}.npz"), x=y.astype(np.float32), tri=T.astype(np.int32),
                            x0=(P + shift).astype(np.float32), of=of, body=B[-1][:len(w.P)].astype(np.float32))


def gathered(x, P, T, rest, low, seam, body, F, cloth, pins, tacks, log=print, reach=0.012):
    """Sitting with the knees drawn up, the front of the bottom rib is caught in the lap and its back is left standing
    off the hips. Do what the wearer would: take the back of the rib (seam: the points it is sewn on at), pull it down
    onto the hips, its own depth below the seam, and let go."""
    from body import Body
    B = Body(body.astype(np.float32), F)

    def against(q):
        h, foot, _ = B.closest(q.astype(np.float32), 0.3)
        v = (q - foot) * np.sign(h)[:, None]
        return np.abs(h), foot + v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9) * 0.006
    h, _ = against(x[seam])
    far = (h > reach) & (x[seam, 1] > 0.0)
    log(f"  hoodie rib: {int(far.sum())} of {len(seam)} seam points stand off the hips, by up to {h[far].max() * 1000 if far.any() else 0:.0f} mm")
    if not far.any():
        return x
    top = x[seam].copy()
    top[far] = against(x[seam][far] - np.array([0, 0, 1.0]) * (0.18 * h[far])[:, None])[1]
    near = cKDTree(P[seam]).query(P[seam], k=5)[1]
    for _ in range(3):                                             # an even line, not one point at a time
        top[far] = (0.5 * top + 0.5 * top[near].mean(1))[far]
    rib = np.setdiff1d(np.unique(T[low]), np.r_[seam, pins])
    k = cKDTree(P[seam][:, :2]).query(P[rib][:, :2], k=3)[1]
    use = far[k].all(1)
    rib, k = rib[use], k[use]
    under = top[k].mean(1)
    under[:, 2] -= np.maximum(P[seam][k, 2].mean(1) - P[rib, 2], 0)
    take, goal = np.r_[seam[far], rib], np.vstack([top[far], against(under)[1]])
    C = D.Cloth(x, T, rest, body, F, cloth, pins=np.r_[pins, take], tacks=tacks or None, log=log)
    a = np.linspace(0, 1, 13)[:, None, None]
    path = np.concatenate([np.repeat(x[pins][None], 13, 0), x[take] + a * (goal - x[take])], 1)
    C.run([body] * 13, 150, targets=path, label="hoodie rib drawn in")
    y = C.run([body], 90, targets=path[-1:], label="hoodie rib held")
    C = D.Cloth(y, T, rest, body, F, cloth, pins=pins, tacks=tacks or None, log=log)
    return C.run([body], 90, targets=x[pins][None], label="hoodie rib let go", quiet=2.0)


def softened(x, T, still, turn=48.0, rounds=6, most=0.030, log=print):
    """Heavy fleece does not hold a sharp point: where the sheet turns by more than `turn` degrees over one edge, it is
    smoothed until it no longer does."""
    H = D.hinges(T)[1]
    E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    n = np.bincount(E.ravel(), minlength=len(x)).astype(float)
    keep = np.zeros(len(x), bool)
    keep[still] = True
    y = x.copy()

    def sharp():
        a, b, c, d = y[H[:, 2]], y[H[:, 3]], y[H[:, 0]], y[H[:, 1]]
        n1, n2 = np.cross(b - a, c - a), np.cross(d - a, b - a)
        cos = (n1 * n2).sum(1) / np.maximum(np.linalg.norm(n1, axis=1) * np.linalg.norm(n2, axis=1), 1e-18)
        return cos < np.cos(np.radians(turn))
    first = int(sharp().sum())
    for _ in range(rounds):
        w = np.zeros(len(x))
        w[np.unique(H[sharp()])] = 1.0
        for _ in range(3):                                         # and a little way round it
            m = w.copy()
            np.maximum.at(m, E[:, 0], w[E[:, 1]] * 0.75)
            np.maximum.at(m, E[:, 1], w[E[:, 0]] * 0.75)
            w = m
        w[keep] = 0
        for _ in range(8):
            s = np.zeros_like(y)
            np.add.at(s, E[:, 0], y[E[:, 1]])
            np.add.at(s, E[:, 1], y[E[:, 0]])
            y += (0.5 * w)[:, None] * (s / n[:, None] - y)
    v = y - x
    size = np.linalg.norm(v, axis=1, keepdims=True)
    y = x + v * np.minimum(1, most / np.maximum(size, 1e-9))
    log(f"  sharp edges {first} -> {int(sharp().sum())}, moved by up to {np.linalg.norm(y - x, axis=1).max() * 1000:.0f} mm")
    return y


RIDES = {"body": "body", "sleeves": "sleeves", "hood": "hood", "ribbing": "ribbing"}


def finer(x0, x1, T, of, n=2):
    """The same sheet, before and after, subdivided smooth: so what rides on it follows curves, not facets."""
    from finish import loop_subdivide
    names = np.unique(of)
    K = np.repeat(np.searchsorted(names, of)[:, None, None].astype(float), 3, 1)
    a, b, Ta = x0, x1, T
    for _ in range(n):
        a, Tn, Kn = loop_subdivide(a, Ta, K)
        b, _, _ = loop_subdivide(b, Ta, K)
        Ta, K = Tn, Kn
    return a, b, Ta, names[np.round(K[:, 0, 0]).astype(int)]


def finish(cid, pose, names=("hoodie",)):
    """Bring the editor's full meshes along, and put them in the place of what its rig made of them."""
    from finish import Solid, lift_off
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-editor.npz"))
    shift = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))["shift"] if pose != "a" else 0
    path = os.path.join(OUT, "cloth", f"{cid}-{pose}-worn.npz")
    worn = dict(np.load(path))
    index = json.loads(str(worn["index"]))
    for name in names:
        s = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}-{name}.npz"))
        x, tri, of, x0 = s["x"].astype(float), s["tri"].astype(int), s["of"], s["x0"].astype(float)
        still = np.unique(tri[(of == "hood") | ((of == "ribbing") & (np.abs(x0[tri][:, :, 0]) > 0.30).any(1))])
        x = softened(x, tri, still)                                # the hood keeps its folds, the cuffs their grip
        for u in UNDER[name]:                                      # its body lies over the seat of the jeans
            q = os.path.join(OUT, "cloth", f"{cid}-{pose}-{u}.npz")
            if os.path.exists(q):
                c = np.load(q)
                t = tri[np.isin(of, ["body", "ribbing"]) & (np.abs(x0[tri][:, :, 0]) < 0.20).all(1)]
                use, back = np.unique(t, return_inverse=True)
                y = lift_off(x[use], back.reshape(-1, 3), Solid(c["x"].astype(float), c["tri"].astype(int)), 0.0045, rounds=40, deep=0.065)
                print(f"  {name} lifted over the {u} by up to {np.linalg.norm(y - x[use], axis=1).max() * 1000:.0f} mm")
                x[use] = y
        P0 = recut(d[f"{name}_P"].astype(float), Wearer(cid), **SPEC[cid].get("recut", {}).get(name, {})) + shift
        T, mat, mn = d[f"{name}_T"], d[f"{name}_mat"], [str(m).split(".")[0] for m in d[f"{name}_names"]]
        near = np.full(len(P0), None, object)
        for i, m in enumerate(mn):
            near[np.unique(T[mat == i])] = RIDES.get(m)
        X = carried(P0, *finer(x0, x, tri, of), near)
        i = next(i for i, g in enumerate(index) if g["mesh"] == str(d[f"{name}_mesh"]))
        assert worn[f"{i}:P"].shape == X.shape, (worn[f"{i}:P"].shape, X.shape)
        worn[f"{i}:P"], index[i]["draped"] = X.astype(np.float32), True
        print("CARRIED", cid, pose, name, X.shape, X.min(0).round(3), X.max(0).round(3))
    worn["index"] = json.dumps(index)
    np.savez_compressed(path, **worn)


if __name__ == "__main__":
    cid, pose, *names = sys.argv[1:]
    only = "finish" in names
    names = tuple(n for n in names if n != "finish") or ("hoodie",)
    if not only:
        run(cid, pose, names, log=lambda m: print(m, flush=True))
    finish(cid, pose, names)
