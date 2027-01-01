"""Everything a tailor adds once the shell hangs right: rolled edges and cloth thickness, turned collars and lapels,
pocket flaps, buttons, ties, belts. Works in numbers only (solver environment, no Blender), on what make_clothes.py
wrote. Details are drawn on the flat pattern and carried to the draped surface, so they follow its folds.

A finished part is a dict: name, key (colour key of cast_spec.json), P (points), T (triangles), uv (per corner, metres
on the cloth: its weave is laid by this), seam and edge (per corner, metres to the nearest sewn seam and to the nearest
free edge, for the stitch lines), kind (which fabric).
"""
import json

import numpy as np
import warp as wp
from scipy.spatial import cKDTree

import drape as D
from lasts import last, two_shoes
from patterns.cloth import Piece, curve, length, line, mesh, resample

FAR = 1.0


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def grid_tris(n, m, closed=False):
    """Triangles of an n x m grid of points (row major); closed joins the last column to the first."""
    out = []
    for i in range(n - 1):
        for j in range(m if closed else m - 1):
            a, b = i * m + j, i * m + (j + 1) % m
            c, d = a + m, b + m
            out += [(a, b, d), (a, d, c)]
    return np.array(out)


def boundary_loops(T):
    """Closed walks round every open edge, each edge in its triangle's own direction."""
    seen = {}
    for t in T.tolist():
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            seen[(a, b)] = 1
    nxt = {}
    for a, b in seen:
        if (b, a) not in seen:
            nxt.setdefault(a, []).append(b)
    loops = []
    while nxt:
        s = next(iter(nxt))
        loop, c = [s], nxt[s].pop()
        if not nxt[s]:
            del nxt[s]
        while c != s and c in nxt:
            loop.append(c)
            q = nxt[c].pop()
            if not nxt[c]:
                del nxt[c]
            c = q
        loops.append(np.array(loop))
    return loops


def loop_subdivide(P, T, corner):
    """One step of Loop subdivision; per-corner values (T x 3 x k) are split linearly, so pattern seams stay cuts."""
    n = len(P)
    E, inv = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0, return_inverse=True)
    inv = inv.ravel()
    m = len(T)
    cnt = np.bincount(inv, minlength=len(E))
    opp = np.concatenate([T[:, 2], T[:, 0], T[:, 1]])
    s = np.zeros((len(E), 3))
    np.add.at(s, inv, P[opp])
    mid = (P[E[:, 0]] + P[E[:, 1]]) / 2
    mid = np.where((cnt == 2)[:, None], 0.375 * (P[E[:, 0]] + P[E[:, 1]]) + 0.125 * s, mid)
    b = cnt == 1
    val = np.bincount(E.ravel(), minlength=n)
    nb = np.zeros((n, 3))
    np.add.at(nb, E[:, 0], P[E[:, 1]])
    np.add.at(nb, E[:, 1], P[E[:, 0]])
    beta = np.where(val == 3, 3 / 16, 3 / (8 * np.maximum(val, 1)))
    Q = P * (1 - val * beta)[:, None] + nb * beta[:, None]
    be = E[b]
    bn, bc = np.zeros((n, 3)), np.bincount(be.ravel(), minlength=n)
    np.add.at(bn, be[:, 0], P[be[:, 1]])
    np.add.at(bn, be[:, 1], P[be[:, 0]])
    on = bc > 0
    Q[on] = np.where((bc[on] == 2)[:, None], 0.75 * P[on] + 0.125 * bn[on], P[on])
    e01, e12, e20 = n + inv[:m], n + inv[m:2 * m], n + inv[2 * m:]
    a, b_, c = T.T
    T2 = np.vstack([np.stack([a, e01, e20], 1), np.stack([e01, b_, e12], 1), np.stack([e20, e12, c], 1), np.stack([e01, e12, e20], 1)])
    A, B, C = corner[:, 0], corner[:, 1], corner[:, 2]
    ab, bc_, ca = (A + B) / 2, (B + C) / 2, (C + A) / 2
    K = np.concatenate([np.stack([A, ab, ca], 1), np.stack([ab, B, bc_], 1), np.stack([ca, bc_, C], 1), np.stack([ab, bc_, ca], 1)])
    return np.vstack([Q, mid]), T2, K


def shell(P, T, corner, thick=0.0022, rows=3, inner=True):
    """Give a sheet its thickness: the outside stays, a lining lies `thick` inside, and free edges are turned round.
    P is the outer face, normals outward."""
    N = D.vertex_normals(P, T)
    loops = boundary_loops(T)
    V, F, K = [P], [T], [corner]
    n = len(P)
    k = corner.shape[-1]
    at = np.zeros((n, k))
    at[T.ravel()] = corner.reshape(-1, k)
    if inner:
        V.append(P - N * thick)
        F.append(T[:, ::-1] + n)
        K.append(corner[:, ::-1])
        base = 2 * n
        for L in loops:
            q = P[L]
            t = unit(np.roll(q, -1, 0) - np.roll(q, 1, 0))
            o = unit(np.cross(t, N[L]))                       # out of the cloth, across its edge
            m = len(L)
            ring = [L]
            for r in range(1, rows + 1):
                a = np.pi * r / (rows + 1)
                V.append(P[L] - N[L] * thick * (1 - np.cos(a)) / 2 + o * thick * 0.55 * np.sin(a))
                ring.append(base + np.arange(m))
                base += m
            ring.append(L + n)
            for u, v in zip(ring[:-1], ring[1:]):
                i, j = np.arange(m), (np.arange(m) + 1) % m
                F.append(np.stack([u[i], v[i], v[j]], 1))
                F.append(np.stack([u[i], v[j], u[j]], 1))
                c = at[L]
                K.append(np.stack([c[i], c[i], c[j]], 1))
                K.append(np.stack([c[i], c[j], c[j]], 1))
    return np.vstack(V), np.vstack(F), np.concatenate(K)


class Draped:
    """A draped garment, smoothed, with its pattern still attached."""

    def __init__(self, path, smooth=1, ironing=2, trim=()):
        d = np.load(path)
        self.d = d
        self.names = [str(n) for n in d["names"]]
        self.info = json.loads(str(d["info"]))
        self.edges = {k: np.array(v, int) for k, v in json.loads(str(d["edges"])).items()}
        self.lines = {k: np.array(v, int) for k, v in json.loads(str(d["lines"])).items()}
        P, T, flat, piece = d["x"].astype(float), d["tri"].astype(int), d["flat"].astype(float), d["piece"].astype(int)
        self.body = d["body"].astype(float) if "body" in d.files else None
        self.P0, self.T0, self.flat0, self.piece0 = P, T, flat, piece
        for _ in range(ironing):                                  # the solver leaves its grid's buzz: iron it off
            P = self.iron(P, T, 0.35)
        seam, edge = self.margins(T, flat)
        band = np.isin(piece, [i for i, n in enumerate(self.names) if n in trim]).astype(float)
        K = np.concatenate([flat, seam[..., None], edge[..., None], np.repeat(np.stack([band, piece], 1)[:, None], 3, 1)], 2)
        for _ in range(smooth):
            P, T, K = loop_subdivide(P, T, K)
        self.P, self.T, self.K, self.piece = P, T, K[..., :5], np.round(K[:, 0, 5]).astype(int)
        self.N = D.vertex_normals(P, T)
        self.trees = {}

    @staticmethod
    def iron(P, T, k):
        E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
        cnt = np.zeros(len(P))
        free = np.zeros(len(P), bool)
        key = np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
        u, c = np.unique(key, axis=0, return_counts=True)
        free[u[c == 1].ravel()] = True
        E = np.vstack([u[(c == 2) & ~(free[u[:, 0]] & free[u[:, 1]])], u[c == 1]])
        out = P
        for f in (k, -k * 1.04):
            s = np.zeros_like(P)
            cnt[:] = 0
            for a, b in ((0, 1), (1, 0)):
                ok = ~free[E[:, a]]                                # free edges are ironed along themselves only
                ok |= free[E[:, a]] & free[E[:, b]]
                np.add.at(s, E[ok, a], out[E[ok, b]])
                np.add.at(cnt, E[ok, a], 1)
            out = out + f * np.where(cnt[:, None] > 0, s / np.maximum(cnt, 1)[:, None] - out, 0)
        return out

    def margins(self, T, flat):
        """Per corner: distance in the flat to the nearest sewn seam, and to the nearest free edge, of its piece."""
        key = {}
        for i, t in enumerate(T.tolist()):
            for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 0))):
                key.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append((i, a, b))
        seams, free = {}, {}
        for v in key.values():
            if len(v) == 1:
                i, a, b = v[0]
                free.setdefault(self.piece0[i], []).append((flat[i, a], flat[i, b]))
            else:
                (i, a, b), (j, c, d) = v
                if self.piece0[i] != self.piece0[j] or np.linalg.norm(flat[i, a] - flat[j, c]) + np.linalg.norm(flat[i, a] - flat[j, d]) \
                        > 1e-6 + np.linalg.norm(flat[j, c] - flat[j, d]):
                    for t, p, q in ((i, a, b), (j, c, d)):
                        seams.setdefault(self.piece0[t], []).append((flat[t, p], flat[t, q]))
        out = []
        for S in (seams, free):
            r = np.full(T.shape, FAR)
            for p, segs in S.items():
                m = self.piece0 == p
                Q = flat[m].reshape(-1, 2)
                s = np.array(segs)
                a, e = s[:, 0], s[:, 1] - s[:, 0]
                best = np.full(len(Q), FAR)
                for c in range(0, len(Q), 4000):
                    q = Q[c:c + 4000, None] - a[None]
                    t = np.clip((q * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1)
                    best[c:c + 4000] = np.linalg.norm(q - t[..., None] * e, axis=-1).min(1)
                r[m] = best.reshape(-1, 3)
            out.append(r)
        self.segments = {"seam": seams, "edge": free}
        return out

    # ------------------------------------------------------------------------------------------ pattern -> surface
    def at(self, piece, Q, lift=0.0):
        """World points, normals and tangents (along the pattern's x and y) of flat points on a piece; points off
        the piece are carried on straight past its edge."""
        Q = np.atleast_2d(np.asarray(Q, float))
        if piece not in self.trees:
            m = np.flatnonzero(self.piece == self.names.index(piece))
            self.trees[piece] = (m, cKDTree(self.K[m][:, :, :2].mean(1)))
        m, tree = self.trees[piece]
        _, cand = tree.query(Q, k=min(24, len(m)))
        F = self.K[m][:, :, :2]
        best, bb = np.zeros(len(Q), int), np.full(len(Q), 1e9)
        W = np.zeros((len(Q), 3))
        for c in cand.T:
            f = F[c]
            e1, e2 = f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]
            det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
            q = Q - f[:, 0]
            v = (q[:, 0] * e2[:, 1] - q[:, 1] * e2[:, 0]) / det
            w = (e1[:, 0] * q[:, 1] - e1[:, 1] * q[:, 0]) / det
            out = np.maximum(0, -np.minimum(np.minimum(v, w), 1 - v - w)) * np.sqrt(np.abs(det))
            t = out < bb - 1e-12
            best[t], bb[t] = c[t], out[t]
            W[t] = np.stack([1 - v - w, v, w], 1)[t]
        t = self.T[m[best]]
        C = np.clip(W, 0, 1)
        C /= C.sum(1, keepdims=True)
        N = unit((self.N[t] * C[..., None]).sum(1))
        f = F[best]
        e1, e2 = f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]
        det = (e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])[:, None]
        p1, p2 = self.P[t[:, 1]] - self.P[t[:, 0]], self.P[t[:, 2]] - self.P[t[:, 0]]
        U = (p1 * e2[:, 1:2] - p2 * e1[:, 1:2]) / det
        V = (p2 * e1[:, 0:1] - p1 * e2[:, 0:1]) / det
        base = (self.P[t] * C[..., None]).sum(1)
        q0 = (f * C[..., None]).sum(1)
        X = base + U * (Q - q0)[:, :1] + V * (Q - q0)[:, 1:]
        return X + N * np.reshape(lift, (-1, 1)), N, unit(U), unit(V)

    def part(self, name, key, kind, drop=None, thick=0.0022, inner=True):
        """The garment itself with thickness. drop: triangles left out (hidden under another layer)."""
        T, K = self.T, self.K
        if drop is not None:
            T, K = T[~drop], K[~drop]
        used = np.unique(T)
        idx = np.zeros(len(self.P), int)
        idx[used] = np.arange(len(used))
        P, T, K = shell(self.P[used], idx[T], K, thick, inner=inner)
        return part(name, key, kind, P, T, K)


def part(name, key, kind, P, T, K=None, **more):
    if K is None:
        K = np.concatenate([np.zeros((len(T), 3, 2)), np.full((len(T), 3, 2), FAR)], 2)
    trim = K[..., 4] if K.shape[-1] > 4 else np.zeros(K.shape[:2])
    return dict(name=name, key=key, kind=kind, P=np.asarray(P, np.float32), T=np.asarray(T, np.int32), trim=trim.astype(np.float32),
                uv=K[..., :2].astype(np.float32), seam=K[..., 2].astype(np.float32), edge=K[..., 3].astype(np.float32), **more)


# ------------------------------------------------------------------------------------------------ keeping layers apart
class Solid:
    """Closest-point and ray questions against triangles."""

    def __init__(self, P, T):
        self.P, self.T = np.asarray(P, float), np.asarray(T, int)
        self.N = D.vertex_normals(self.P, self.T)
        self.mesh = wp.Mesh(wp.array(self.P.astype(np.float32), dtype=wp.vec3), wp.array(self.T.ravel().astype(np.int32), dtype=int))
        self._n = wp.array(self.N.astype(np.float32), dtype=wp.vec3)
        self._t = wp.array(self.T.astype(np.int32), dtype=int)

    def closest(self, Q, reach=0.2):
        """Foot points, smooth outward normals there, signed distance along them, and which queries were in reach."""
        n = len(Q)
        foot, nor, ok = wp.zeros(n, dtype=wp.vec3), wp.zeros(n, dtype=wp.vec3), wp.zeros(n, dtype=int)
        wp.launch(_closest, n, inputs=[self.mesh.id, wp.array(np.asarray(Q, np.float32), dtype=wp.vec3), self._t, self._n, reach, foot, nor, ok])
        f, m = foot.numpy().astype(float), nor.numpy().astype(float)
        return f, m, ((Q - f) * m).sum(1), ok.numpy() > 0

    def ray(self, O, d, far=0.2):
        n = len(O)
        t, s = wp.zeros(n, dtype=float), wp.zeros(n, dtype=float)
        wp.launch(_ray, n, inputs=[self.mesh.id, wp.array(np.asarray(O, np.float32), dtype=wp.vec3),
                                   wp.array(np.asarray(d, np.float32), dtype=wp.vec3), far, t, s])
        return t.numpy(), s.numpy()


@wp.kernel
def _closest(mesh: wp.uint64, x: wp.array(dtype=wp.vec3), t: wp.array2d(dtype=int), n: wp.array(dtype=wp.vec3), reach: float,
             foot: wp.array(dtype=wp.vec3), nor: wp.array(dtype=wp.vec3), ok: wp.array(dtype=int)):
    i = wp.tid()
    q = wp.mesh_query_point_no_sign(mesh, x[i], reach)
    if q.result:
        foot[i] = wp.mesh_eval_position(mesh, q.face, q.u, q.v)
        nor[i] = wp.normalize(n[t[q.face, 0]] * q.u + n[t[q.face, 1]] * q.v + n[t[q.face, 2]] * (1.0 - q.u - q.v))
        ok[i] = 1


@wp.kernel
def _ray(mesh: wp.uint64, o: wp.array(dtype=wp.vec3), d: wp.array(dtype=wp.vec3), far: float, t: wp.array(dtype=float),
         s: wp.array(dtype=float)):
    i = wp.tid()
    q = wp.mesh_query_ray(mesh, o[i], d[i], far)
    if q.result:
        t[i] = q.t
        s[i] = q.sign
    else:
        t[i] = -1.0


def tuck(P, T, over, gap=0.004, rounds=12, k=0.5):
    """Press an inner layer's points under an outer one wherever they come through or crowd it."""
    P = P.copy()
    E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    cnt = np.bincount(E.ravel(), minlength=len(P))[:, None]
    move = np.zeros_like(P)
    for _ in range(rounds):
        f, n, h, ok = over.closest(P + move, 0.05)
        ok &= np.linalg.norm(P + move - f - n * h[:, None], axis=1) < 0.004 + 0.4 * np.abs(h)     # under it, not beside its edge
        push = np.where(ok & (h > -gap) & (h < 0.045), h + gap, 0)
        move -= n * push[:, None]
        s = np.zeros_like(P)
        np.add.at(s, E[:, 0], move[E[:, 1]])
        np.add.at(s, E[:, 1], move[E[:, 0]])
        soft = move * (1 - k) + k * s / np.maximum(cnt, 1)
        near = push > 0
        move = np.where(near[:, None], move, soft)
    return P + move


def covered(P, T, over, depth=0.10, deep=0.02):
    """Triangles of an inner layer hidden under an outer one: every corner has cloth close outside it, and so do points
    `deep` along the surface round it (so what shows at an opening is kept, with a margin)."""
    N = D.vertex_normals(P, T)
    t, _ = over.ray(P + N * 0.0005, N, depth)
    i, _ = over.ray(P - N * 0.0005, -N, 0.018)                     # or it has come out through the cloth over it
    rim = np.unique(np.concatenate([np.r_[L] for L in boundary_loops(over.T)]))
    out = (i >= 0) & (cKDTree(over.P[rim]).query(P)[0] > 0.03)     # near an opening it may be lying over the edge
    hid = (t >= 0) | (i >= 0)
    tree = cKDTree(P[~hid]) if (~hid).any() else None
    if tree is not None:
        hid &= tree.query(P)[0] > deep
    return hid[T].all(1) | out[T].any(1)


def by_armhole(G, reach=0.05):
    """Triangles of a sleeveless under layer close to its armholes."""
    out = np.zeros(len(G.T), bool)
    for k, L in G.info["cut"].items():
        p, e = k.split(":")
        if not e.startswith("armhole") or p not in G.names:
            continue
        L = np.array(L)
        t = np.flatnonzero(G.piece == G.names.index(p))
        q = G.K[t][:, :, :2].mean(1)
        out[t] |= cKDTree(resample(L, max(4, int(length(L) / 0.005)))).query(q)[0] < reach
    return out


def in_opening(G, wide=0.165, neck=0.085):
    """The part of a shirt that can ever be seen under a buttoned jacket: its middle front, and round the neck."""
    out = np.zeros(len(G.T), bool)
    for i, p in enumerate(G.names):
        t = np.flatnonzero(G.piece == i)
        q = G.K[t][:, :, :2].mean(1)
        if p.split("_")[0] not in ("front", "back"):
            out[t] = not p.startswith("sleeve")                    # its stand and collar
            continue
        L = np.array(G.info["cut"][f"{p}:neck"])
        near = cKDTree(resample(L, max(4, int(length(L) / 0.005)))).query(q)[0] < neck
        mid = 0.5 * (L[:, 0].min() + L[:, 0].max()) if p == "front" else G.info["half"]
        out[t] = near | (p.startswith("front") & (np.abs(q[:, 0] - mid) < wide))
    return out


def out_of_coat(G, neck=0.075, wide=0.150, cuff=0.130):
    """The parts of a jumper that can be seen under a closed coat: round the neck, the V of the front, and the last of the
    sleeves. All else is left out, so that nothing can come through where the belt draws the coat in."""
    out = np.zeros(len(G.T), bool)
    for i, p in enumerate(G.names):
        t = np.flatnonzero(G.piece == i)
        q = G.K[t][:, :, :2].mean(1)
        kind = p.split("_")[0]
        if kind == "sleeve":
            out[t] = q[:, 1] < G.info[p]["end"] + cuff
        elif kind in ("front", "back"):
            L = np.array(G.info["cut"][f"{p}:neck"])
            near = cKDTree(resample(L, max(4, int(length(L) / 0.005)))).query(q)[0] < neck
            mid = 0.5 * (L[:, 0].min() + L[:, 0].max())
            out[t] = near | ((kind == "front") & (np.abs(q[:, 0] - mid) < wide) & (q[:, 1] > L[:, 1].min() - 0.26))
        else:
            out[t] = True                                          # its stand and cuffs
    return out


def lift_off(P, T, under, gap=0.003, rounds=12, k=0.5, deep=0.03):
    """Raise an outer layer's points off what it has sunk into (a trouser leg over a shoe)."""
    E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    cnt = np.bincount(E.ravel(), minlength=len(P))[:, None]
    move = np.zeros_like(P)
    for _ in range(rounds):
        f, n, h, ok = under.closest(P + move, deep + 0.01)
        push = np.where(ok & (h < gap) & (h > -deep), gap - h, 0)
        move += n * push[:, None]
        s = np.zeros_like(P)
        np.add.at(s, E[:, 0], move[E[:, 1]])
        np.add.at(s, E[:, 1], move[E[:, 0]])
        move = np.where((push > 0)[:, None], move, move * (1 - k) + k * s / np.maximum(cnt, 1))
    return P + move


def snug(G, under, gap=0.006, reach=0.075, upper=0.45):
    """Lay a jacket's neck and the upper part of its roll line on what is worn under them, as pressing and a good fit
    do; the rest of the front keeps the drape it was given."""
    L = G.info["lapel"]
    B0, u = np.array(L["start"]), np.array(L["up"])
    names = [i for i, q in enumerate(G.names) if q == "stand"]
    lines = [G.at(f"front_{sd}", B0 + np.outer(np.linspace(upper, 1, 40) * L["gorge"], u))[0] for sd in "lr"]
    stand = G.P[np.unique(G.T[np.isin(G.piece, names)])]
    d = cKDTree(np.vstack([stand, *lines])).query(G.P)[0]
    w = np.clip(1 - d / reach, 0, 1)
    low = np.vstack([q[:8] for q in lines])                        # fades out down the roll
    w *= np.clip(cKDTree(low).query(G.P)[0] / 0.05, 0, 1)
    w = w * w * (3 - 2 * w)
    E = np.unique(np.sort(np.vstack([G.T[:, [0, 1]], G.T[:, [1, 2]], G.T[:, [2, 0]]]), 1), axis=0)
    cnt = np.bincount(E.ravel(), minlength=len(G.P))[:, None]
    f, n, h, ok = under.closest(G.P, 0.09)
    m = -n * (np.where(ok, np.clip(h - gap, 0, 0.035), 0) * w)[:, None]
    for _ in range(40):
        s = np.zeros_like(m)
        np.add.at(s, E[:, 0], m[E[:, 1]])
        np.add.at(s, E[:, 1], m[E[:, 0]])
        m = 0.4 * m + 0.6 * s / np.maximum(cnt, 1)
    G.P = G.P + m
    G.N = D.vertex_normals(G.P, G.T)


def fair(G, centres, radius, rounds=120, k=0.5, keep=False):
    """Press out a crumple too small to be a fold: strong smoothing round some points, fading out over `radius`.
    Free edges are smoothed along themselves, so a hem or a neck edge stays a clean line. keep: smooth without shrinking (a closed neck would climb the neck)."""
    d = cKDTree(np.atleast_2d(centres)).query(G.P)[0]
    w = np.clip(1.6 * (1 - d / radius), 0, 1)
    w = (w * w * (3 - 2 * w))[:, None]
    key = np.sort(np.vstack([G.T[:, [0, 1]], G.T[:, [1, 2]], G.T[:, [2, 0]]]), 1)
    E, c = np.unique(key, axis=0, return_counts=True)
    E, c = E[w[E, 0].max(1) > 0], c[w[E, 0].max(1) > 0]
    free = np.zeros(len(G.P), bool)
    free[E[c == 1].ravel()] = True
    A = np.vstack([E, E[:, ::-1]])
    A = A[~free[A[:, 0]] | np.r_[c == 1, c == 1]]
    cnt = np.bincount(A[:, 0], minlength=len(G.P))[:, None]
    P = G.P
    for r in range(rounds):
        s = np.zeros_like(P)
        np.add.at(s, A[:, 0], P[A[:, 1]])
        P = P + (-1.03 * k if keep and r % 2 else k) * w * np.where(cnt > 0, s / np.maximum(cnt, 1) - P, 0)
    G.P = P
    G.N = D.vertex_normals(P, G.T)


def settle(P, pins, rows, over, gap, rounds=60, k=0.45):
    """Relax a turned collar (a grid of points, rows x columns) into an even curve that clears what it lies on."""
    n, m = rows
    G = P.reshape(n, m, 3).copy()
    hold = np.zeros((n, m), bool)
    hold.ravel()[pins] = True
    gap = np.broadcast_to(np.asarray(gap, float), (n, m)).ravel()
    for _ in range(rounds):
        S = G.copy()
        S[1:-1] += k * ((G[:-2] + G[2:]) / 2 - G[1:-1])
        S[:, 1:-1] += 0.8 * k * ((G[:, :-2] + G[:, 2:]) / 2 - G[:, 1:-1])
        S[hold] = G[hold]
        Q = S.reshape(-1, 3)
        f, nn, h, ok = over.closest(Q, 0.06)
        push = np.where(ok & (h < gap) & (h > -0.03), gap - h, 0)
        push[hold.ravel()] = 0
        G = (Q + nn * push[:, None]).reshape(n, m, 3)
    return G.reshape(-1, 3)


# ------------------------------------------------------------------------------------------------ turned-over cloth
def flat_piece(outline, h, lines=None):
    """Mesh a flat outline (list of (n x 2) polylines, end to start) at spacing h."""
    p = Piece("detail", {f"e{i}": e for i, e in enumerate(outline)}, None, lines)
    x, t, _, _ = mesh(p, h, rounds=12)
    return x, t


def edge_margin(x, t):
    """Per corner distance in the flat to the outline."""
    seg = np.array([(a, b) for L in boundary_loops(t) for a, b in zip(L, np.roll(L, -1))])
    a, e = x[seg[:, 0]], x[seg[:, 1]] - x[seg[:, 0]]
    q = x[:, None] - a[None]
    s = np.clip((q * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1)
    return np.linalg.norm(q - s[..., None] * e, axis=-1).min(1)[t]


def sheet(name, key, kind, x2, t, P, thick, stitched=True, offset=(0, 0), trim=0.0):
    """A detail: flat points x2 with triangles t carried to P, given thickness."""
    n = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
    del n
    K = np.concatenate([x2[t] + np.asarray(offset), np.full((*t.shape, 1), FAR), (edge_margin(x2, t) if stitched else np.full(t.shape, FAR))[..., None], np.full((*t.shape, 1), float(trim))], 2)
    V, F, K = shell(P, t, K, thick)
    return part(name, key, kind, V, F, K)


def facing(P, t, N):
    """Turn a detail's triangles to face along N (per point)."""
    n = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
    return t if (n * N[t].mean(1)).sum() > 0 else t[:, ::-1]


def turned(d, r_fold, lay):
    """Path of cloth turned over an edge: for a distance d along it from the fold, how far in from the edge it has got
    (negative: standing out past it) and how high above the cloth below. r_fold: radius of the roll; lay: the height
    it comes down to."""
    phi = np.minimum(d / r_fold, np.pi)
    inn = np.where(d < np.pi * r_fold, -r_fold * np.sin(phi), d - np.pi * r_fold)
    up = r_fold * (1 - np.cos(phi))
    far = np.maximum(d - np.pi * r_fold, 0)
    up = np.where(d > np.pi * r_fold, lay + (2 * r_fold - lay) * np.exp(-far / 0.022), up)
    return inn, up


def lapels(G, key, kind="suit", h=0.005, notch=0.50, thick=0.0028, roll=0.0034, lay=0.0042, soft=0.0030):
    """The jacket's lapels: cut past the roll line, turned back flat over the chest."""
    L = G.info["lapel"]
    B0, u, n = (np.array(L[k]) for k in ("start", "up", "out"))
    top, W = L["gorge"], L["width"]
    q = lambda s, d: B0 + s[:, None] * u + d[:, None] * n                      # noqa: E731
    corner = np.array([top - 0.016, notch * W])
    tip = np.array([top - 0.030, W])
    out = []
    for sd in "lr":
        outer = curve((0.004, 0.0), (0.16 * top, 0.42 * W), (0.50 * top, 0.86 * W), tip - [0.03, 0.0005], tip, start=(1, 0.75), end=(1, 0.10))
        x, t = flat_piece([outer, line(tip, corner), line(corner, (top, 0)), line((top, 0), (0.004, 0))], h)
        s, d = x[:, 0], x[:, 1]
        # softer roll toward the button, pressed flat at the chest
        r = roll + soft * np.clip(1 - s / (0.55 * top), 0, 1)
        inn, up = turned(d, r, lay)
        P, N, _, _ = G.at(f"front_{sd}", q(s, -inn), up)
        for _ in range(5):                                        # one even roll, whatever the cloth's mesh does there
            P = Draped.iron(P, t, 0.55)
        t = facing(P, t, N)
        out.append(sheet(f"lapel_{sd}", key, kind, x, t, P, thick, offset=(0.3, 0)))
    return out




def inward(P, poly):
    """Unit normals along an open polyline P of an outline, pointing into the piece poly surrounds."""
    t = unit(np.gradient(P, axis=0))
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    m = len(P) // 2
    c = poly.mean(0)
    return n if n[m] @ (c - P[m]) > 0 else -n


def walk(P, s):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return np.stack([np.interp(s, L, P[:, k]) for k in range(P.shape[1])], -1)


def neck_run(G, sd):
    """The neck edge from the middle back to the front end on one side: [(piece, polyline, inward normals)]."""
    cut = {k: np.array(v) for k, v in G.info["cut"].items()}
    whole = lambda p: np.vstack([v for k, v in cut.items() if k.split(":")[0] == p])  # noqa: E731
    out = []
    for piece, edges in ((f"back_{sd}" if f"back_{sd}" in G.names else "back", ["neck"]), (f"front_{sd}", ["neck", "gorge_in"])):
        P = [cut[f"{piece}:{e}"] for e in edges if f"{piece}:{e}" in cut]
        if piece == "back":                                     # one piece: keep this side's half
            N = P[0]
            N = N if sd == "l" else N * [-1, 1]
            N = N[N[:, 0] >= -1e-6]
            N = N[np.argsort(N[:, 0])] * ([1, 1] if sd == "l" else [-1, 1])
            line_ = N
        elif piece.startswith("back"):
            line_ = P[0][::-1]                                  # drawn shoulder to middle
        else:                                                   # drawn from the front to the shoulder; gorge_in before it
            line_ = np.vstack([P[0][::-1], P[1][::-1][1:]]) if len(P) > 1 else P[0][::-1]
        out.append((piece, line_, inward(line_, whole(piece))))
    return out


def turned_collar(G, name, key, kind, back_drop, side_drop, leaf, end=None, step=0.0055, rows=13, thick=0.0026, roll=0.0032, lay=0.0042,
                  smooth=60, seam=True, off=None):
    """A collar's fall, turned over the stand all round the neck.

    back_drop, side_drop: how far it reaches past the neck seam at the middle back and at the shoulder.
    leaf(sd): the point of its leaf on the front piece, in the flat. end(sd): for a jacket, the flat path its front end
    follows from the roll to the leaf's point (gorge seam, then the notch); None for a straight end."""
    st = G.info["stand"]
    L, lb, rl = st["length"], st["back"], np.array(st["roll"])
    m = int(round(2 * L / step)) | 1
    A = np.linspace(-L, L, m)
    fr = np.linspace(0, 1, rows)
    over = Solid(G.P, G.T)
    grid, flat = np.zeros((rows, m, 3)), np.zeros((rows, m, 2))
    for sd, sg in (("l", 1), ("r", -1)):
        run = neck_run(G, sd)
        lens = [length(q[1]) for q in run]
        tip = np.asarray(leaf(sd), float)
        SN = run[1][1][0]
        s_drop = SN + run[1][2][0] * side_drop
        cols = np.flatnonzero(A * sg >= -1e-9)
        for j in cols:
            a = abs(A[j])
            ry = np.interp(a, rl[:, 0], rl[:, 1])
            if a <= lb:
                pc, line_, nn = run[0]
                t = a / lb
                P1 = walk(line_, t * lens[0])
                n1 = unit(np.array([np.interp(t, np.linspace(0, 1, len(nn)), nn[:, k]) for k in (0, 1)]))
                e = back_drop + (side_drop - back_drop) * t ** 2
                P2 = P1 + n1 * e
            else:
                pc, line_, nn = run[1]
                t = (a - lb) / (L - lb)
                P1 = walk(line_, t * lens[1])
                bow = 4 * t * (1 - t) * 0.004
                P2 = s_drop * (1 - t) + tip * t
                nb = unit(np.array([-(tip - s_drop)[1], (tip - s_drop)[0]]))
                P2 = P2 + nb * bow * (1 if nb @ run[1][2][0] > 0 else -1)
            e = np.linalg.norm(P2 - P1)
            D_ = ry + e + np.pi * roll * 0.5
            d = fr * D_
            inn, up = turned(d, roll, lay)
            if off is not None:                                # heavy cloth does not cling: its edge stands off a little
                up = up + off(sg * a / L) * np.clip((fr - 0.35) / 0.65, 0, 1) ** 1.5
            inn = inn * (ry + e) / max(inn[-1], 1e-9) if inn[-1] > 0 else inn
            on = inn <= ry
            X = np.zeros((rows, 3))
            X[on] = G.at("stand", np.stack([np.full(on.sum(), sg * a), ry - inn[on]], 1), up[on])[0]
            if (~on).any():
                X[~on] = G.at(pc, P1 + (P2 - P1) / max(e, 1e-9) * (inn[~on] - ry)[:, None], up[~on])[0]
            grid[:, j] = X
            flat[:, j] = np.stack([np.full(rows, sg * a), -d], 1)
        if end is not None:
            path = np.asarray(end(sd), float)
            d = fr * (length(path) + np.pi * roll * 0.5)
            inn, up = turned(d, roll, lay)
            inn = inn * length(path) / inn[-1]
            Q = walk(path, np.maximum(inn, 0)) + np.minimum(inn, 0)[:, None] * unit(path[1] - path[0])
            X = G.at(f"front_{sd}", Q, up)[0]
            j1 = cols[-1] if sg > 0 else cols[0]
            delta = X - grid[:, j1]
            for j in cols:
                t = (abs(A[j]) - lb) / (L - lb)
                w = np.clip(1 - (1 - t) / 0.55, 0, 1)
                grid[:, j] += delta * (w * w * (3 - 2 * w))
    pins = np.zeros((rows, m), bool)
    pins[0] = True
    if end is not None:
        pins[:, [0, -1]] = True
    _, up = turned(fr * 0.045, roll, lay)
    gap = np.minimum(np.where(fr * 0.045 < np.pi * roll, 0.0, up), lay)[:, None]
    P = settle(grid.reshape(-1, 3), np.flatnonzero(pins.ravel()), (rows, m), over, gap, rounds=smooth)
    t = grid_tris(rows, m)
    f, n, _, ok = over.closest(P, 0.1)
    mid = (rows - 2) * m + m // 2                                   # judge the facing low on the middle back
    fn = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
    c = np.linalg.norm(P[t].mean(1) - P[mid], axis=1).argmin()
    if fn[c] @ n[mid] < 0:
        t = t[:, ::-1]
    x2 = flat.reshape(-1, 2)
    return sheet(name, key, kind, x2, t, P, thick, offset=(0.9, 0))


def jacket_collar(G, key, kind="suit", notch=0.50, leaf_up=0.012, leaf_out=0.026, back_drop=0.016, side_drop=0.022, **k):
    """The collar that meets the lapels in a notch."""
    L = G.info["lapel"]
    B0, u, n = (np.array(L[q]) for q in ("start", "up", "out"))
    top, W = L["gorge"], L["width"]
    q = lambda s, d: B0 + s * u - d * n                                       # noqa: E731  folded back over the chest
    corner = q(top - 0.016, notch * W)
    tip = q(top - 0.016 + leaf_up, notch * W + leaf_out)
    return turned_collar(G, "collar", key, kind, back_drop, side_drop, lambda sd: tip, end=lambda sd: np.vstack([line(q(top, 0), corner), line(corner, tip)[1:]]), **k)


def shirt_collar(G, key, kind="shirt", point=(0.040, 0.056), back_drop=0.011, side_drop=0.014, **k):
    """A shirt collar's fall. point: how far its leaf reaches out from the middle front and down from the neck seam."""
    h, y = G.info["cf_neck"]
    return turned_collar(G, "collar", key, kind, back_drop, side_drop, lambda sd: (h - point[0], y - point[1]), thick=0.0016,
                         roll=0.0022, lay=0.0028, **k)


# ------------------------------------------------------------------------------------------------ small parts
def patch(G, name, key, kind, piece, outline, lift, thick, h=0.006, clear=None, stitched=True, flip=False):
    """A flat shape laid on a piece (pocket flap, welt, patch pocket), standing `lift` off it."""
    x, t = flat_piece(outline, h)
    up = lift(x) if callable(lift) else np.full(len(x), lift)
    P, N, _, _ = G.at(piece, x, up)
    del clear, flip
    return sheet(name, key, kind, x, facing(P, t, N), P, thick, stitched=stitched, offset=(0.6, 0))


def rounded(x0, x1, y0, y1, r, skew=0.0, top=True):
    """Outline of a rectangle with rounded lower corners (upper ones too if not top)."""
    a = np.linspace(0, np.pi / 2, 9)
    q = lambda P: np.stack([P[:, 0], P[:, 1] + skew * (P[:, 0] - x0)], 1)       # noqa: E731
    low_r = np.stack([x1 - r + r * np.sin(a), y0 + r - r * np.cos(a)], 1)
    low_l = np.stack([x0 + r - r * np.sin(a), y0 + r - r * np.cos(a)], 1)[::-1]
    pts = [q(low_l[-1:]).repeat(1, 0)]
    del pts
    if top:
        return [q(line(low_l[-1], low_r[0])), q(low_r), q(line(low_r[-1], (x1, y1))), q(line((x1, y1), (x0, y1))), q(line((x0, y1), low_l[0])), q(low_l)]
    up_r = np.stack([x1 - r + r * np.cos(a), y1 - r + r * np.sin(a)], 1)
    up_l = np.stack([x0 + r - r * np.sin(a), y1 - r + r * np.cos(a)], 1)
    return [q(line(low_l[-1], low_r[0])), q(low_r), q(line(low_r[-1], up_r[0])), q(up_r), q(line(up_r[-1], up_l[0])), q(up_l), q(line(up_l[-1], low_l[0])), q(low_l)]


def lathe(profile, n=28):
    """Turn (radius, height) points round the z axis."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    p = np.asarray(profile, float)
    P = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:], n, 1)], -1).reshape(-1, 3)
    return P, grid_tris(len(p), n, closed=True)


def button(P, N, U, r=0.010, thick=0.0032, name="button", key="button"):
    """A four-hole button lying on a surface point, with a sunk middle and a rolled rim."""
    prof = [(1e-5, 0.62), (0.52, 0.62), (0.62, 0.74), (0.74, 1.0), (0.90, 0.98), (1.0, 0.62), (0.98, 0.25), (0.86, 0.0), (0.4, -0.05)]
    V, F = lathe([(a * r, b * thick) for a, b in prof])
    F = F[:, ::-1]
    N, U = unit(N), unit(U - (U @ unit(N)) * unit(N))
    R = np.stack([U, np.cross(N, U), N], 1)
    out = [part(name, key, "button", P + V @ R.T, F)]
    c, s = r * 0.20, r * 0.085
    for x, y in ((c, c), (-c, c), (c, -c), (-c, -c)):
        H, G_ = lathe([(1e-5, 0.70 * thick), (s, 0.70 * thick), (s, 0.4 * thick)], 8)
        out.append(part(name + "_hole", "hole", "button", P + (H + [x, y, 0]) @ R.T, G_[:, ::-1]))
    return out


def tube(C, rad, n=10, ends=True):
    """A round cord along points C."""
    T = unit(np.gradient(C, axis=0))
    u = np.cross(T, [0.13, 0.2, 0.97])
    u = unit(u)
    v = np.cross(T, u)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    P = (C[:, None] + rad * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None])).reshape(-1, 3)
    F = grid_tris(len(C), n, closed=True)
    if ends:
        k = len(P)
        P = np.vstack([P, C[:1], C[-1:]])
        F = np.vstack([F, [(k, (j + 1) % n, j) for j in range(n)], [(k + 1, k - n + j, k - n + (j + 1) % n) for j in range(n)]])
    return P, F


def stack(name, key, kind, pieces):
    P, T, n = [], [], 0
    for p, t in pieces:
        P.append(p)
        T.append(t + n)
        n += len(p)
    return part(name, key, kind, np.vstack(P), np.vstack(T))


def merge(parts, name):
    """Several parts of one fabric as one object."""
    n, P, T = 0, [], []
    for p in parts:
        P.append(p["P"])
        T.append(p["T"] + n)
        n += len(p["P"])
    return dict(name=name, key=parts[0]["key"], kind=parts[0]["kind"], P=np.vstack(P), T=np.vstack(T),
                **{k: np.concatenate([p[k] for p in parts]) for k in ("uv", "seam", "edge", "trim")})


# ------------------------------------------------------------------------------------------------ what each garment gets
def side_edge(G, piece, y):
    """x of a front piece's side seam at height y (flat)."""
    e = np.array(G.info["cut"][f"{piece}:side"])
    o = np.argsort(e[:, 1])
    return float(np.interp(y, e[o, 1], e[o, 0]))


def sleeve_head(G, roll=0.0042, sink=0.0016):
    """A set-in sleeve: a little wadding rolls the sleeve's head up beside its seam, and the seam itself sinks."""
    cut = {k: np.array(v) for k, v in G.info["cut"].items()}
    move, best = np.zeros(len(G.P)), np.full(len(G.P), FAR)
    for name in G.names:
        e = f"{name}:cap" if name.startswith("sleeve") else f"{name}:armhole"
        if e not in cut:
            continue
        L = cut[e]
        t = np.flatnonzero(G.piece == G.names.index(name))
        v, first = np.unique(G.T[t].ravel(), return_index=True)
        q = G.K[t][:, :, :2].reshape(-1, 2)[first]
        a, d = L[:-1], np.diff(L, axis=0)
        w = q[:, None] - a[None]
        s = np.clip((w * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
        r = np.linalg.norm(w - s[..., None] * d, axis=-1).min(1)
        lo, hi = L[:, 1].min(), L[:, 1].max()
        up = np.clip((q[:, 1] - lo - 0.45 * (hi - lo)) / (0.35 * (hi - lo)), 0, 1)   # fullest over the shoulder point
        groove = -sink * np.exp(-(r / 0.0035) ** 2) * (0.35 + 0.65 * up)
        if name.endswith("_top"):
            m = groove + roll * up * np.exp(-((r - 0.0115) / 0.0075) ** 2)
        elif name.startswith("sleeve"):
            m = groove * 0.5
        else:
            m = groove
        k = r < best[v]
        move[v[k]], best[v[k]] = m[k], r[k]
    G.P = G.P + G.N * move[:, None]
    G.N = D.vertex_normals(G.P, G.T)


def finish_jacket(G, key="jacket", womens=False, coat=False, cuff_buttons=3):
    i = G.info
    out = lapels(G, key, notch=0.50 if not coat else 0.46)
    out.append(jacket_collar(G, key))
    h, yw = i["half"], i["waist"]
    btn = []
    over = "r" if womens else "l"
    for y in i.get("button_y", [i["break_y"] - 0.018, i["break_y"] - 0.123]):
        P, N, U, _ = G.at(f"front_{over}", (h, y), 0.0014)
        btn += button(P[0], N[0], U[0], 0.0105 if not coat else 0.0125)
    yp = yw - (0.085 if not coat else 0.10)
    for sd in "lr":
        x0 = side_edge(G, f"front_{sd}", yp) + 0.010
        w = min(0.142, h - 0.055 - x0)
        out.append(patch(G, f"flap_{sd}", key, "suit", f"front_{sd}", rounded(x0, x0 + w, yp - 0.052, yp, 0.011, skew=-0.05), lambda x: 0.0016 + 0.0024 * np.clip((yp - 0.002 - x[:, 1]) / 0.012, 0, 1), 0.0022))
        out.append(patch(G, f"jet_{sd}", key, "suit", f"front_{sd}", rounded(x0 - 0.002, x0 + w + 0.002, yp - 0.0035, yp + 0.0045, 0.001, skew=-0.05),
                         lambda x: 0.0046 - 0.0030 * np.clip((x[:, 1] + 0.05 * (x[:, 0] - x0) - yp + 0.0035) / 0.008, 0, 1), 0.0016, h=0.004, stitched=False))
    if not womens and not coat:
        yb = i["chest_line"] + 0.012
        x0 = side_edge(G, "front_l", i["chest_line"] - 0.02) + 0.040
        out.append(patch(G, "welt", key, "suit", "front_l", rounded(x0, x0 + 0.098, yb - 0.011, yb + 0.012, 0.002, skew=0.16), 0.0024, 0.0018, h=0.005))
    for sd in "lr":                                               # buttons at the back seam of the cuff
        n = f"sleeve_{sd}_under"
        e, bk = np.array(i["cut"][f"{n}:hem"]), np.array(i["cut"][f"{n}:back"])
        lo = e[-1] if np.linalg.norm(e[-1] - bk[0]) < 1e-3 else e[0]
        up = unit(walk(bk if np.linalg.norm(bk[0] - lo) < 1e-3 else bk[::-1], 0.08) - lo)
        inw = np.array([1.0, 0.0])
        for k in range(cuff_buttons):
            P, N, U, _ = G.at(n, lo + up * (0.034 + 0.0165 * k) + inw * 0.012, 0.0008)
            btn += button(P[0], N[0], U[0], 0.0075, 0.0028)
    return out, btn


def under_belt(G, gap=0.0030, slope=1.1, reach=0.075, rounds=3):
    """Hold the cloth in under its belt. The solver lets a deep fold slip through the belt now and then; a real belt presses it
    flat, and it opens again above and below. Everything is measured round the belt's own middle, angle by angle."""
    b = np.unique(G.T[G.piece == G.names.index("belt")])
    c = G.P[b].mean(0)
    turn = lambda P: np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0])                                     # noqa: E731
    far = lambda P: np.hypot(P[:, 0] - c[0], P[:, 1] - c[1])                                        # noqa: E731
    n = 120
    k = ((turn(G.P[b]) + np.pi) / (2 * np.pi) * n).astype(int) % n
    R, lo, hi = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    for i in range(n):
        q = b[(k == i) | (k == (i + 1) % n) | (k == (i - 1) % n)]
        if len(q):
            R[i], lo[i], hi[i] = np.percentile(far(G.P[q]), 20), G.P[q, 2].min(), G.P[q, 2].max()
    for a_ in (R, lo, hi):
        bad = np.isnan(a_)
        a_[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), a_[~bad], period=n)
        for _ in range(3):
            a_[:] = 0.25 * np.roll(a_, 1) + 0.5 * a_ + 0.25 * np.roll(a_, -1)
    mid = (np.arange(n) + 0.5) / n * 2 * np.pi - np.pi
    at = lambda a_, t: np.interp(t, mid, a_, period=2 * np.pi)                                      # noqa: E731
    body = np.isin(G.piece, [i for i, m in enumerate(G.names) if m not in ("belt", "stand") and not m.startswith("sleeve")])
    v = np.setdiff1d(np.unique(G.T[body]), b)
    v = v[np.abs(G.P[v, 2] - c[2]) < 0.05 + reach]
    t, r = turn(G.P[v]), far(G.P[v])
    d = np.maximum(np.maximum(at(lo, t) - G.P[v, 2], G.P[v, 2] - at(hi, t)), 0)                     # how far past the belt's edge
    most = at(R, t) - gap + slope * d + 6.0 * d * d
    over = r - most
    w = np.clip(1 - d / reach, 0, 1)
    new = r - np.maximum(over, 0) * w
    G.P[v, 0], G.P[v, 1] = c[0] + (G.P[v, 0] - c[0]) * new / r, c[1] + (G.P[v, 1] - c[1]) * new / r
    print(f"  belt: {int((over * (w > 0) > 0.0005).sum())} points of the coat drawn in under it, at most {float(np.maximum(over * w, 0).max()) * 1000:.0f} mm")


def soft_belt(G, worn=0.050, seed=4):
    """A belt of soft wool: flat across, worn a little lower in the middle of the back than at the loops, not quite level, and
    with a few slanting pulls in it where it was drawn tight."""
    rng = np.random.default_rng(seed)
    m = G.piece == G.names.index("belt")
    v, first = np.unique(G.T[m].ravel(), return_index=True)
    q = G.K[m][:, :, :2].reshape(-1, 2)[first]
    G.info["belt"]["worn"] = worn
    step, lo, mid = 0.012, q[:, 0].min(), (q[:, 1].min() + q[:, 1].max()) / 2
    x, y = (q[:, 0] - lo) / step, q[:, 1] - mid
    n = int(x.max()) + 2
    i, f = x.astype(int), (x - x.astype(int))[:, None]
    A, B = np.zeros((n, 2, 2)), np.zeros((n, 2, 3))
    R = np.stack([np.ones(len(y)), y], 1)
    for j, w in ((i, 1 - f[:, 0]), (i + 1, f[:, 0])):
        np.add.at(A, j, w[:, None, None] * R[:, :, None] * R[:, None, :])
        np.add.at(B, j, w[:, None, None] * R[:, :, None] * G.P[v][:, None, :])
    C = np.linalg.solve(A + np.eye(2) * 1e-9, B)                     # its middle line, and the way across it
    for k, rounds in ((0, 3), (1, 8)):
        for _ in range(rounds):
            C[1:-1, k] = 0.25 * C[:-2, k] + 0.5 * C[1:-1, k] + 0.25 * C[2:, k]
    u = lo + step * np.arange(n)
    c = C[:, 0].mean(0)
    o = unit((C[:, 0] - c) * (1, 1, 0))                              # outward
    C[:, 0, 2] += -0.0085 * np.exp(-((u - 0.015) / 0.10) ** 2) + 0.010 * u + 0.0016 * np.sin(u * 31 + 1.0)
    C[:, 0] += o * (0.0016 * np.sin(u * 23 + 0.4) + 0.0010 * np.sin(u * 47))[:, None]
    C[:, 1] = unit(C[:, 1]) + o * (0.10 * np.sin(u * 19 + 2.0) + 0.05 * np.sin(u * 41))[:, None]
    C[:, 1] = unit(C[:, 1])
    D_ = C[i] * (1 - f[:, :, None]) + C[i + 1] * f[:, :, None]
    y = y * worn / G.info["belt"]["width"]
    up = np.zeros(len(v))
    for at_, lean, w, a in ((-0.062, 0.9, 0.0075, 0.0024), (0.038, -1.2, 0.0060, 0.0020), (0.090, 0.7, 0.0080, 0.0022), *((x_, rng.uniform(-1, 1), 0.007, 0.0014) for x_ in rng.uniform(-0.3, 0.3, 4))):
        d = (q[:, 0] - at_ - lean * y) / w
        up += a * (np.exp(-d * d) - 0.55 * np.exp(-((d - 1.9) ** 2)))    # a ridge with its own small hollow beside it
    G.P[v] = D_[:, 0] + D_[:, 1] * y[:, None]
    G.N = D.vertex_normals(G.P, G.T)
    G.P[v] += G.N[v] * up[:, None]


def gathers(G, high=0.0040, seed=8):
    """The small folds a belt presses into the cloth above and below it: strongest at its edges, gone a hand's breadth away."""
    rng = np.random.default_rng(seed)
    b = np.unique(G.T[G.piece == G.names.index("belt")])
    c = G.P[b].mean(0)
    body = np.isin(G.piece, [i for i, m in enumerate(G.names) if m not in ("belt", "stand") and not m.startswith("sleeve")])
    v = np.setdiff1d(np.unique(G.T[body]), b)
    v = v[np.abs(G.P[v, 2] - c[2]) < 0.20]
    t = np.arctan2(G.P[v, 1] - c[1], G.P[v, 0] - c[0])
    bt = np.arctan2(G.P[b, 1] - c[1], G.P[b, 0] - c[0])
    from scipy.spatial import cKDTree as Tree
    near = Tree(np.stack([np.cos(bt), np.sin(bt)], 1)).query(np.stack([np.cos(t), np.sin(t)], 1), k=12)[1]
    hi, lo = G.P[b[near], 2].max(1), G.P[b[near], 2].min(1)
    d = np.maximum(G.P[v, 2] - hi, lo - G.P[v, 2])
    below = G.P[v, 2] < c[2]
    out = np.zeros(len(v))
    for side in (0, 1):
        for _ in range(7):
            n = rng.integers(14, 34)                                 # waves round the waist: 20 to 50 mm each
            fan = rng.uniform(-2.2, 2.2)
            a = 0.5 + 0.5 * np.sin(rng.integers(2, 6) * t + rng.random() * 6.28)
            out += (below == bool(side)) * a * np.sin(n * t + fan * d / 0.05 + rng.random() * 6.28) / 2.1
    d = np.maximum(d, 0)
    fade = (1 - np.exp(-d / 0.007)) * np.exp(-d / np.where(below, 0.046, 0.034))
    G.P[v] += G.N[v] * (high * 1.9 * out * fade)[:, None]


def longer_sleeves(G, by, joints=None):
    """Draw the sleeves down the forearm: the elbow stays, the hem goes `by` metres further."""
    for sd in "lr":
        m = np.isin(G.piece, [i for i, n in enumerate(G.names) if n.startswith(f"sleeve_{sd}")])
        v = np.unique(G.T[m])
        hem = np.unique(np.concatenate([e for k, e in G.edges.items() if k.startswith(f"sleeve_{sd}") and k.endswith(":hem")]))
        end = G.P0[hem].mean(0)
        far = np.linalg.norm(G.P[v] - end, axis=1)
        ring = G.P[v][(far > 0.16) & (far < 0.22)]
        a = unit(end - ring.mean(0))
        t = (G.P[v] - end) @ a                                       # 0 at the hem, falling up the sleeve
        w = np.clip(1 + t / 0.24, 0, 1.2)
        G.P[v] += a * (by * w * w * (3 - 2 * np.minimum(w, 1)))[:, None]


def cuffs_to(G, joints, skin, ends, ease=0.0035, over=None, up=0.21, seed=5):
    """A knitted cuff that has ridden up or crumpled is drawn down the forearm to where it belongs and sits round it again;
    the sleeve above comes after it, less and less up to the elbow. ends: where its free edge lies, metres from the wrist along the
    arm (minus = before the wrist). over: how much thicker that arm is there, a bandage under the cuff."""
    for sd, end in ends.items():
        i = G.names.index(f"cuff_{sd}")
        E, W = np.array(joints[f"lowerarm_{sd}"]), np.array(joints[f"hand_{sd}"])
        u = unit(W - E)
        e1 = unit(np.cross(u, [0.0, 0.0, 1.0]))
        e2 = np.cross(u, e1)
        mine = np.flatnonzero(G.piece == i)
        v, first = np.unique(G.T[mine].ravel(), return_index=True)
        q = G.K[mine][:, :, :2].reshape(-1, 2)[first]
        high, wide = -q[:, 1].min(), np.ptp(q[:, 0])
        rel = G.P[v] - W
        now = np.arctan2(rel @ e2, rel @ e1)
        best = max((abs(np.exp(1j * (now - sg * 2 * np.pi * q[:, 0] / wide)).sum()), sg) for sg in (1, -1))[1]
        th = best * 2 * np.pi * q[:, 0] / wide + np.angle(np.exp(1j * (now - best * 2 * np.pi * q[:, 0] / wide)).sum())
        t = end - (high + q[:, 1]) * 0.96
        s, n = skin - W, 72
        st = s @ u
        sr = np.c_[s @ e1, s @ e2]
        ok = np.hypot(*sr.T) < 0.056
        A, S = np.linspace(-np.pi, np.pi, n, endpoint=False), np.arange(end - high - 0.006, end + 0.012, 0.004)
        R = []
        for a in S:                                                # the arm's outline, station by station
            m = ok & (np.abs(st - a) < 0.007)
            c = np.cos(A[:, None] - A[None])
            reach_ = (sr[m] @ np.stack([np.cos(A), np.sin(A)])).max(0)
            R.append(np.where(c > 0.05, reach_[None] / np.maximum(c, 0.05), np.inf).min(1))
        R = np.array(R)
        wrist = np.argmin(np.abs(S + 0.034))                       # the heel of a bent hand does not open the cuff
        R[wrist:] = np.minimum(R[wrist:], R[wrist] + 0.003)
        for _ in range(4):
            R = (np.roll(R, 1, 1) + 2 * R + np.roll(R, -1, 1)) / 4
            R[1:-1] = (R[:-2] + 2 * R[1:-1] + R[2:]) / 4
        fi, fa = np.clip((t - S[0]) / 0.004, 0, len(S) - 1.001), ((th + np.pi) % (2 * np.pi)) / (2 * np.pi) * n
        a, b = fi.astype(int), fa.astype(int)
        x, y = fi - a, fa - b
        r = (1 - x) * ((1 - y) * R[a, b % n] + y * R[a, (b + 1) % n]) + x * ((1 - y) * R[a + 1, b % n] + y * R[a + 1, (b + 1) % n])
        rng = np.random.default_rng(seed + ord(sd))
        soft = sum(np.sin(k * th + rng.random() * 6.28 + 20 * t) * 0.0010 / k for k in (2, 3, 5))
        r = r + ease + (over or {}).get(sd, 0.0) + soft + 0.0035 * np.clip((end - 0.030 - t) / 0.030, 0, 1)
        new = W + np.outer(t, u) + np.outer(r * np.cos(th), e1) + np.outer(r * np.sin(th), e2)
        top_ = q[:, 1] > -1e-4
        # the sleeve above it: the whole end goes down the arm with it, and its last hand's breadth is laid round the arm
        # again by its pattern, a little full, with the small gathers where it is taken into the cuff
        sname = f"sleeve_{sd}"
        mine = np.flatnonzero(G.piece == G.names.index(sname))
        sv, first = np.unique(G.T[mine].ravel(), return_index=True)
        p = G.K[mine][:, :, :2].reshape(-1, 2)[first]
        cut = {k: np.array(G.info["cut"][f"{sname}:{k}"]) for k in ("hem", "front", "back")}
        side = {k: cut[k][np.argsort(cut[k][:, 1])] for k in ("front", "back")}
        y = p[:, 1] - cut["hem"][:, 1].mean()
        xa, xb = (np.interp(p[:, 1], side[k][:, 1], side[k][:, 0]) for k in ("back", "front"))
        part_ = np.clip((p[:, 0] - xa) / (xb - xa), 0, 1) * 2 * np.pi
        both, ia, ib = np.intersect1d(sv, v[top_], return_indices=True)
        z = [np.exp(1j * (th[top_][ib] - sg * part_[ia])).sum() for sg in (1, -1)]
        sg = 1 if abs(z[0]) > abs(z[1]) else -1
        phi = sg * part_ + np.angle(z[0] if sg == 1 else z[1])
        w = np.clip(1 - np.maximum(y, 0) / up, 0, 1)
        keep = np.isin(sv, v)
        shift = (new[top_] - G.P[v[top_]]).mean(0)
        P = G.P[sv] + shift * (w * w * (3 - 2 * w))[:, None]
        ty = end - high * 0.96 - np.maximum(y, 0) * 0.90
        ax = (P - W) @ u
        rim = np.hypot(r[top_] * np.cos(th[top_]), r[top_] * np.sin(th[top_])).mean()
        arm_ = ok & (st < end - high + 0.01) & (st > end - high - 0.12)
        girth = np.interp(-ty, *(lambda b: (b, [np.percentile(np.hypot(*sr[arm_ & (np.abs(st + c) < 0.012)].T), 85) for c in b]))(np.linspace(high - end, high - end + 0.10, 6)))
        full = 0.0040 + 0.0065 * np.sin(np.pi * np.clip(y / 0.10, 0, 0.5)) + np.exp(-y / 0.022) * (0.0016 * np.sin(11 * phi + 1.7 * np.sin(2 * phi)) + 0.0011 * np.sin(17 * phi + 2)) * np.clip(y / 0.004, 0, 1)
        rr = np.maximum(girth, rim - 0.004) + full
        aim = W + np.outer(ty, u) + np.outer(rr * np.cos(phi), e1) + np.outer(rr * np.sin(phi), e2)
        k = np.clip((0.085 - y) / 0.055, 0, 1)
        k = (k * k * (3 - 2 * k))[:, None]
        G.P[sv[~keep]] = ((1 - k) * P + k * aim)[~keep]
        G.P[v] = new
        fair(G, W + u * (end - high - 0.045), 0.085, 10)
        G.P[v] = np.where((q[:, 1] > -0.004)[:, None], G.P[v] * 0.5 + new * 0.5, new)
    G.N = D.vertex_normals(G.P, G.T)


def ridge(q, line_, size):
    """Along a drawn line: how high a soft fold stands at the points q (1 on its crest, a valley on each side, the lower one
    deeper, as weight pulls it over), and how far along the line (0..1) each of them is."""
    a, d = line_[:-1], np.diff(line_, axis=0)
    w = q[:, None] - a[None]
    s = np.clip((w * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
    v = w - s[..., None] * d
    r = np.linalg.norm(v, axis=-1)
    i = r.argmin(1)
    k = np.arange(len(q))
    side = np.sign(d[i, 0] * v[k, i, 1] - d[i, 1] * v[k, i, 0])
    u = r[k, i] * side / size
    along_ = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]
    return np.exp(-u ** 2) - 0.50 * np.exp(-((u - 1.9) / 1.1) ** 2) - 0.28 * np.exp(-((u + 2.1) / 1.3) ** 2), (along_[i] + s[k, i] * np.linalg.norm(d[i], axis=1)) / along_[-1]


def body_folds(G, joints, high=1.0, size=1.0, pull=3, stack=3, elbows=3, waist=0, seed=3):
    """The folds a net of this size is too coarse to find: long soft ones pulled from the armpit across the back to the far hip,
    a small stack where the hem sits on the seat, short creases inside a bent elbow. They are drawn on the cloth's own pattern
    and raised as shape. high: how high (1 = heavy cotton), size: how broad."""
    rng = np.random.default_rng(seed)
    i = G.names.index("back")
    mine = np.flatnonzero(G.piece == i)
    v, first = np.unique(G.T[mine].ravel(), return_index=True)
    q = G.K[mine][:, :, :2].reshape(-1, 2)[first]
    arm_ = {sd: np.array(G.info["cut"][f"back:armhole_{sd}"]) for sd in "lr"}
    pit = {sd: L[L[:, 1].argmin()] for sd, L in arm_.items()}
    hem = np.array(G.info["cut"]["back:hem"])
    y0, xh = hem[:, 1].mean(), np.abs(hem[:, 0]).max()
    tall = pit["l"][1] - y0
    seated = joints["thigh_l"][2] - joints["calf_l"][2] < 0.30
    high = 0.8 * high                                              # a hard side light makes them stronger than they look in grey
    far = {sd: np.linalg.norm(np.array(joints[f"lowerarm_{sd}"]) - np.array(joints[f"thigh_{o}"])) for sd, o in ("lr", "rl")}
    lead = max(far, key=far.get)                                   # the arm that pulls more
    h = np.zeros(len(v))
    draws = []
    for sd, n, k in ((lead, pull, 1.0), ("r" if lead == "l" else "l", pull - 1, 0.62)):
        m = np.sign(pit[sd][0])
        for j, (x1, y1, a, w, run) in enumerate(((-0.52, 0.24, 0.0062, 0.0115, 1.0), (-0.12, 0.12, 0.0052, 0.0100, 0.94), (-0.80, 0.47, 0.0042, 0.0125, 0.86))[:n]):
            A = pit[sd] * [0.965, 1] + [0, (-0.004, -0.030, 0.026)[j]]
            B = np.array([m * x1 * xh, y0 + y1 * tall])
            t = np.linspace(0, run * (1 if k == 1 else 0.66), 26)[:, None]
            L = A + (B - A) * t + np.c_[np.zeros(26), -0.030 * np.sin(np.pi * t[:, 0]) + 0.0045 * np.sin(7 * t[:, 0] + rng.random() * 6.28)]
            draws.append((L if m > 0 else L, a * k, w, lambda s: np.clip(s / 0.20, 0, 1) ** 0.9 * np.clip((1 - s) / 0.55, 0, 1) ** 1.2))
    for j in range(stack):
        x = np.linspace(*sorted(((-0.86, -0.62, -0.30)[j % 3] * xh, (0.52, 0.84, 0.66)[j % 3] * xh)), 26)
        y = y0 + 0.017 + 0.0235 * j + 0.0060 * np.sin(x * 21 + rng.random() * 6.28) + 0.10 * x * (-1) ** j * 0.35
        draws.append((np.c_[x, y], (0.0056, 0.0050, 0.0036)[j % 3] * (1.0 if seated else 0.50), 0.0082, lambda s: np.sin(np.pi * np.clip(s, 0, 1)) ** 0.6))
    for j in range(waist):                                         # a loose straight top: soft folds that begin at the sides of the waist and run out
        m, y = (1, -1, 1)[j % 3] * (1 if lead == "l" else -1), y0 + (0.40, 0.47, 0.29)[j % 3] * tall
        x = np.linspace(0.97, (0.34, 0.46, 0.55)[j % 3], 26) * m * xh
        draws.append((np.c_[x, y - (0.055, 0.045, -0.030)[j % 3] * np.linspace(0, 1, 26) ** 1.3 * tall / 0.42], (0.0052, 0.0046, 0.0040)[j % 3], 0.0125, lambda s: np.clip(s / 0.15, 0, 1) * np.clip((1 - s) / 0.7, 0, 1) ** 1.3))
    for L, a, w, fade in draws:
        r, s = ridge(q, L, w * size)
        h += a * high * r * fade(s)
    edge_ = np.minimum(*(np.abs(q[:, 0] - np.interp(q[:, 1], *(P_ := np.array(G.info["cut"][f"back:side_{sd}"])[np.argsort(np.array(G.info["cut"][f"back:side_{sd}"])[:, 1])].T)[::-1])) for sd in "lr"))
    h *= np.where(q[:, 1] < pit["l"][1], np.clip(edge_ / 0.012, 0.25, 1), 1)
    N = G.N
    G.P[v] += N[v] * h[:, None]
    for sd in "lr":                                                # inside a bent elbow
        S, E, W = (np.array(joints[f"{b}_{sd}"]) for b in ("upperarm", "lowerarm", "hand"))
        a, b = unit(E - S), unit(W - E)
        bend = np.degrees(np.arccos(np.clip(a @ b, -1, 1)))
        if bend < 25:
            continue
        sl = np.unique(G.T[np.isin(G.piece, [i for i, n in enumerate(G.names) if n.startswith(f"sleeve_{sd}")])])
        inner, mid = unit(b - a), unit(a + b)
        side = unit(np.cross(a, b))
        rel = G.P[sl] - E
        t, y = rel @ mid, rel @ side
        face = np.clip((G.N[sl] @ inner - 0.05) / 0.5, 0, 1)
        m = np.zeros(len(sl))
        for j in range(elbows):
            t0, sl_ = (-0.026, 0.004, 0.031)[j % 3], (0.30, -0.16, -0.38)[j % 3]
            u = (t - t0 - sl_ * y) / (0.0074 * size)
            m += (0.0046, 0.0052, 0.0040)[j % 3] * (np.exp(-u ** 2) - 0.45 * np.exp(-((np.abs(u) - 2.0) / 1.1) ** 2)) * np.exp(-(y / (0.042, 0.050, 0.036)[j % 3]) ** 2)
        G.P[sl] += N[sl] * (m * face * high * min(1, bend / 70) * (np.linalg.norm(rel, axis=1) < 0.13))[:, None]
    G.N = D.vertex_normals(G.P, G.T)


def close_sleeves(G, joints, to=0.80, over=0.060):
    """A working jacket's sleeve is drawn in at the wrist by its tab: the last hand's breadth narrows round the arm."""
    for sd in "lr":
        hem = np.unique(np.concatenate([e for k, e in G.edges.items() if k.startswith(f"sleeve_{sd}") and k.endswith(":hem")]))
        E, W = np.array(joints[f"lowerarm_{sd}"]), np.array(joints[f"hand_{sd}"])
        u = unit(W - E)
        v = np.unique(G.T[np.isin(G.piece, [i for i, n in enumerate(G.names) if n.startswith(f"sleeve_{sd}")])])
        end = ((G.P0[hem] - W) @ u).mean()
        t = (G.P[v] - W) @ u
        rel = G.P[v] - W - np.outer(t, u)
        mid = rel[t > end - 0.02].mean(0) * 0.35                   # and hangs a little less off to one side
        k = np.clip(1 - (end - t) / over, 0, 1)
        k = (k * k * (3 - 2 * k))[:, None]
        r = np.linalg.norm(rel, axis=1, keepdims=True)
        new = rel * (1 - k * (1 - to)) - mid * k
        low = 0.033 / np.maximum(np.linalg.norm(new, axis=1, keepdims=True), 1e-6)
        G.P[v] += np.where(r > 0.033, new * np.maximum(1, low) - rel, 0)
    G.N = D.vertex_normals(G.P, G.T)


def no_pits(G, reach=0.085, sharp=55, log=print):
    """Below the armpits the drape's own crease and a drawn fold can meet in a pit with a hard edge: every such edge there is
    smoothed until the cloth turns round it."""
    pits = []
    for sd in "lr":
        for piece in [n for n in G.names if n.startswith(("back", "front")) and f"{n}:armhole_{sd}" in G.info["cut"]]:
            L = np.array(G.info["cut"][f"{piece}:armhole_{sd}"])
            L = L[L[:, 1].argmin()]
            inwards = -np.sign(L[0])
            pits.append(G.at(piece, [L + [inwards * 0.008, -0.004], L + [inwards * 0.03, -0.035], L + [inwards * 0.02, -0.075]])[0])
    pits = np.vstack(pits)
    fair(G, pits, 0.045, 16)
    key = np.sort(np.vstack([G.T[:, [0, 1]], G.T[:, [1, 2]], G.T[:, [2, 0]]]), 1)
    order = np.lexsort(key.T[::-1])
    k = key[order]
    same = np.flatnonzero((k[1:] == k[:-1]).all(1))
    tri = np.tile(np.arange(len(G.T)), 3)[order]
    for r in range(8):
        n = unit(np.cross(G.P[G.T[:, 1]] - G.P[G.T[:, 0]], G.P[G.T[:, 2]] - G.P[G.T[:, 0]]))
        turn = np.degrees(np.arccos(np.clip((n[tri[same]] * n[tri[same + 1]]).sum(1), -1, 1)))
        mid = G.P[k[same]].mean(1)
        bad = (turn > sharp) & (cKDTree(pits).query(mid)[0] < reach)
        if r == 0:
            was = int(bad.sum())
        if not bad.any():
            break
        fair(G, mid[bad], 0.024, 30)
    for _ in range(3):
        if not bad.any():
            break
        fair(G, mid[bad], 0.034, 70)
        n = unit(np.cross(G.P[G.T[:, 1]] - G.P[G.T[:, 0]], G.P[G.T[:, 2]] - G.P[G.T[:, 0]]))
        bad = (np.degrees(np.arccos(np.clip((n[tri[same]] * n[tri[same + 1]]).sum(1), -1, 1))) > sharp) & (cKDTree(pits).query(mid)[0] < reach)
    log(f"  below the armpits: {was} hard edges before, {int(bad.sum())} after")


def even_hems(G, starts="sleeve", sigma=0.022, over=0.035):
    """A short sleeve's hem is a stitched edge: it runs round the arm in one even curve and has no corner at the underarm seam."""
    for i in [i for i, n in enumerate(G.names) if n.startswith(starts)]:
        T = G.T[G.piece == i]
        ends = np.unique(np.concatenate([e for k, e in G.edges.items() if k.startswith(G.names[i]) and k.endswith(":hem")]))
        loops = [np.array(L) for L in boundary_loops(G.T)]
        L = min(loops, key=lambda L: cKDTree(G.P0[ends]).query(G.P[L])[0].mean())
        p = G.P[L]
        gap = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
        s = np.cumsum(gap) - gap[0]
        d = np.abs(s[:, None] - s[None])
        d = np.minimum(d, gap.sum() - d)
        k = np.exp(-0.5 * (d / sigma) ** 2) * np.minimum(gap, np.median(gap) * 3)
        move = (k @ p) / k.sum(1, keepdims=True) - p
        move *= 1 + 0.0 * s[:, None]
        v = np.unique(T)
        far, near = cKDTree(p).query(G.P[v], k=6)
        w = 1 / (far + 1e-4)
        m = (move[near] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
        c = np.clip(1 - far[:, 0] / over, 0, 1)
        G.P[v] += m * (c * c * (3 - 2 * c))[:, None]
    G.N = D.vertex_normals(G.P, G.T)


def stand_off(P, T, onto, seats=(), deep=0.035, rounds=14, passes=3, log=None):
    """The fit, by signed distance: every cloth point that lies nearer than it may to what it is worn over (or inside it) goes
    out along the distance's gradient, its neighbours go with it, and after every light smoothing it is asked again.
    onto: [(closed or open surface, distance)], seats: boxes ((low), (high)) the cloth cannot be in."""
    E = np.unique(np.sort(np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    cnt = np.bincount(E.ravel(), minlength=len(P))[:, None]

    def near(Q):
        out, n_in = np.zeros_like(Q), 0
        for s, gap in onto:
            f, n, h, ok = s.closest(Q + out, deep + 0.01)
            beside = np.linalg.norm(Q + out - f - n * h[:, None], axis=1)
            m = ok & (h < gap) & (h > -deep) & (beside < 0.004 + 0.4 * np.abs(h))
            out += n * np.where(m, gap - h, 0)[:, None]
            n_in += int((m & (h < 0)).sum())
        for lo, hi in seats:                                       # up on to the seat, never through its top
            q = Q + out
            m = (q > lo).all(1) & (q < hi).all(1) & (hi[2] - q[:, 2] < 0.05)
            out[m, 2] += (hi[2] - q[m, 2]) * 0.9
        return out, n_in

    def even(V, k):
        s = np.zeros_like(V)
        np.add.at(s, E[:, 0], V[E[:, 1]])
        np.add.at(s, E[:, 1], V[E[:, 0]])
        return V * (1 - k) + k * s / np.maximum(cnt, 1)
    move, before = np.zeros_like(P), near(P)[1]
    for p in range(passes):
        for _ in range(rounds):
            push, _n = near(P + move)
            move = move + push
            move = np.where((np.abs(push).sum(1) > 0)[:, None], even(move, 0.15), even(move, 0.5))
        bad = spikes(P + move, T) > 0.0040                         # what stands out as a point is smoothed into the cloth, then asked again
        if bad.any():
            Q, w = P + move, bad.astype(float)[:, None]
            for _ in range(6):
                w = np.maximum(w, even(w, 1.0))
            for _ in range(20):
                Q = Q + np.clip(w, 0, 1) * 0.5 * (even(Q, 1.0) - Q)
            move = Q - P
    push, after = near(P + move)
    if log:
        log(f"inside something before: {before} points, after: {after}; moved {1000 * np.linalg.norm(move, axis=1).max():.0f} mm at most")
    return P + move + push


def wrap_ready(G, out=0.0030, sleeves=0.0):
    """The belt soft and flat, the cloth drawn in under it and gathered above and below."""
    if sleeves:
        longer_sleeves(G, sleeves)
    if "belt" in G.names:
        v = np.unique(G.T[G.piece == G.names.index("belt")])
        soft_belt(G)
        under_belt(G)
        G.N = D.vertex_normals(G.P, G.T)
        gathers(G)
        G.N = D.vertex_normals(G.P, G.T)
        G.P[v] += G.N[v] * out
    G.N = D.vertex_normals(G.P, G.T)


def quilted(G, pitch=0.074, puff=0.0105, pucker=0.0019, skip=("stand",), seed=3):
    """A padded jacket: stitched through to its lining in level lines, full between them, drawn into small puckers along each."""
    rng = np.random.default_rng(seed)
    deep = rng.random(64) * 6.28
    add, cnt = np.zeros(len(G.P)), np.zeros(len(G.P))
    for k, name in enumerate(G.names):
        m = np.flatnonzero(G.piece == k)
        x, y = G.K[m][:, :, 0], G.K[m][:, :, 1]
        base = G.info.get("chest_line", 0.0) if not name.startswith(("sleeve", "cuff")) else 0.0
        q = (y - base) / (0.5 * pitch if name in skip else pitch)
        line_, f = np.round(q), np.abs(q - np.round(q)) * 2                       # 0 on a line, 1 half way between two
        full = puff * (0.45 if name in skip else 1.0) * (1 - (1 - f) ** 2.4) ** 0.62
        r = np.zeros_like(x)
        for j in range(6):                                                        # every line is drawn up in its own way
            w, ph, ph2, k_ = 2 * np.pi / rng.uniform(0.009, 0.034), rng.random(64) * 6.28, rng.random(64) * 6.28, line_.astype(int) % 64
            own = x * rng.uniform(0.82, 1.20, 64)[k_] + 0.0035 * np.sin(2 * np.pi * x / 0.083 + ph2[k_]) + 0.0016 * np.sin(2 * np.pi * x / 0.031 + 2 * ph2[k_])      # closer here, wider there
            r += np.sin(own * w + ph[k_]) / (1 + 0.5 * j)
        r *= 1 + 0.38 * np.sin(2 * np.pi * x / 0.127 + deep[line_.astype(int) % 64]) + 0.24 * np.sin(2 * np.pi * x / 0.049 + 3 * deep[line_.astype(int) % 64])      # deep in some places, nearly flat in others
        v = full + pucker * r * np.exp(-f / 0.35) * np.clip(f / 0.06, 0, 1)
        v = v * np.clip(G.K[m][:, :, 3] / 0.012, 0.15, 1) * np.clip(G.K[m][:, :, 2] / 0.010, 0.35, 1)      # thin at edges and seams
        np.add.at(add, G.T[m], v)
        np.add.at(cnt, G.T[m], 1)
    G.P = G.P + G.N * (add / np.maximum(cnt, 1))[:, None]
    G.N = D.vertex_normals(G.P, G.T)


def ribbed(G, high=0.060):
    """The foot of a closed jumper knitted as a rib."""
    body = np.isin(G.piece, [i for i, n in enumerate(G.names) if n in ("front", "back")])
    G.K[:, :, 4] = np.maximum(G.K[:, :, 4], body[:, None] * np.clip((G.info["hem"] + high - G.K[:, :, 1]) / 0.004, 0, 1))


def tape(G, name, piece, y0, y1, key="tape", lift=0.0008, thick=0.0006):
    """A level band of flat reflective tape sewn across a piece from side to side. It is a strip of the cloth's own triangles, cut
    off at y0 and y1 and lifted: where the cloth folds the tape folds with it, and nothing can come through."""
    m = np.flatnonzero(G.piece == G.names.index(piece))
    X2, Nn, Pp = G.K[m][:, :, :2], G.N[G.T[m]], G.P[G.T[m]]
    row = np.concatenate([X2, Pp, Nn], 2)                          # per corner: flat place, place in space, normal
    hit = (X2[..., 1].max(1) > y0) & (X2[..., 1].min(1) < y1)
    V, F, index = [], [], {}

    def number(r):
        k = (round(r[0] * 2e5), round(r[1] * 2e5))
        if k not in index:
            index[k] = len(V)
            V.append(r)
        return index[k]
    for poly in row[hit]:
        poly = list(poly)
        for y, side in ((y0, 1), (y1, -1)):
            cut = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = side * (a[1] - y), side * (b[1] - y)
                if da >= 0:
                    cut.append(a)
                if (da > 0) != (db > 0) and da != 0 and db != 0:
                    cut.append(a + (b - a) * da / (da - db))
            poly = cut
            if len(poly) < 3:
                break
        ids = list(dict.fromkeys(number(r) for r in poly)) if len(poly) > 2 else []
        F += [(ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)]
    V, F = np.array(V), np.array(F)
    Q, X, N = V[:, :2], V[:, 2:5], unit(V[:, 5:8])
    e = Q[F]
    area = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0]))
    F = facing(X, F[area > 1e-10], N)
    return sheet(name, key, "tape", np.stack([Q[:, 1] - y0, Q[:, 0]], 1), F, X + N * lift, thick, stitched=True)


def zipper(G, key, piece="front_l", width=0.016):
    """The flap over a jacket's zip, down the edge of its front."""
    e = np.array(G.info["cut"][f"{piece}:edge"])
    return [strip(G, "zip_flap", key, "shell", piece, e, width, 0.0010, 0.0014, stitched=True)]


def finish_jacket_shell(G, key="jacket", tapes=()):
    """A zipped jacket; tapes: (lower, upper) heights of reflective bands round the body, as parts of its chest height."""
    out = zipper(G, key)
    z0, z1 = G.info["hem"], G.info["chest_line"]
    for i, (a, b) in enumerate(tapes):
        for p in ("back", "front_l", "front_r"):
            mid = z0 + (a + b) / 2 * (z1 - z0)
            out.append(tape(G, f"tape_{i}_{p}", p, mid - 0.025, mid + 0.025))
    if tapes:
        for sd in "lr":
            lo = np.array(G.info["cut"][f"sleeve_{sd}:hem"])[:, 1].mean()
            out.append(tape(G, f"tape_sleeve_{sd}", f"sleeve_{sd}", lo * 0.56 - 0.025, lo * 0.56 + 0.025))
    return out, []


def flat_x(G, edge, y):
    """Where a pattern edge lies at a height, in the flat."""
    e = np.array(G.info["cut"][edge])
    e = e[np.argsort(e[:, 1], kind="stable")]
    return float(np.interp(y, e[:, 1], e[:, 0]))


def finish_wrap(G, x=None, key="coat", thick=0.0038):
    """The belted coat: broad lapels and collar, the pleat down the middle of its back, slanted welts, thread loops for
    the belt, and the belt's knot with its two ends."""
    i, K = G.info, "coat"
    zb, h = i["waist"], i["half"]
    wave = lambda a: 0.0035 + 0.0022 * np.sin(5.1 * a + 0.9) + 0.0016 * np.sin(11.3 * a + 2.2)      # noqa: E731
    out = lapels(G, key, K, h=0.0062, notch=0.42, thick=thick, roll=0.0052, lay=thick + 0.0012, soft=0.006)
    out.append(jacket_collar(G, key, K, notch=0.42, leaf_up=0.020, leaf_out=0.042, back_drop=0.056, side_drop=0.062, thick=thick, roll=0.0056,
                             lay=thick + 0.0014, step=0.0065, rows=23, smooth=70, off=wave))
    # slanted welts, in the side front
    a = np.radians(20)
    R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    for sd in "lr":
        c = np.array([i["side_f"] + 0.062, zb - 0.165])
        o = [q @ R + c for q in rounded(-0.021, 0.021, -0.080, 0.080, 0.003, top=False)]
        out.append(patch(G, f"welt_{sd}", key, K, f"front_{sd}", o, lambda q: 0.0026 + 0.0 * q[:, 0], 0.0026, h=0.007))
    if "belt" not in G.names:
        return out, []
    b2, L1 = i["belt"]["worn"] / 2, float(np.ptp(G.K[G.piece == G.names.index("belt")][:, :, 0]))
    cut_ = i["belt"]["width"] / i["belt"]["worn"]                    # across the belt: where on its pattern a place on the worn belt is
    cb = lambda y: flat_x(G, "back_l:cb", y)                                                       # noqa: E731
    W = flat_x(G, "back_l:side", zb) - cb(zb)
    whole = W + flat_x(G, "side_l:front", zb) - i["side_x"] + h - i["side_f"]
    thread = []
    for sg in (1, -1):                                               # thin thread loops at the side seams, as long as the belt is wide
        u = sg * W / whole * L1 / 2
        v = np.linspace(b2 + 0.0004, -b2 - 0.0004, 11)
        M, N, _, _ = G.at("belt", np.stack([np.full(11, u), v * cut_], 1), 0.0015)
        C = np.vstack([M[:1] - N[:1] * 0.0060, M[:1] - N[:1] * 0.0022, M, M[-1:] - N[-1:] * 0.0022, M[-1:] - N[-1:] * 0.0060])
        thread.append(tube(resample(C, 30), 0.00085, 8))
    out.append(stack("loops", key, K, thread))
    # the knot in front: one turn of the belt drawn tight over itself, and two long ends
    P, N, U, V = G.at("belt", [(-L1 / 2 + 0.001, 0.0)], 0.0)
    P, N = P[0], unit(N[0])
    up = unit(V[0] if V[0][2] > 0 else -V[0])
    sdw = np.cross(up, N)
    na, nr = 40, 17
    an = np.linspace(0, 2 * np.pi, na, endpoint=False)
    rows = np.linspace(-1, 1, nr)
    sq = lambda c, p=3.0: np.sign(c) * np.abs(c) ** (2 / p)                                        # noqa: E731
    ring = []
    for r in rows:
        wd, dp = b2 * 1.06 + 0.004, 0.0105 + 0.0035 * np.cos(r * np.pi / 2)
        c = P + N * 0.006 + sdw * (r * 0.021 * (1 + 0.12 * r)) + up * (0.004 * r)
        ring.append(c + np.outer(wd * sq(np.cos(an)), up) + np.outer(dp * sq(np.sin(an)), N))
    Q = np.vstack(ring)
    F = grid_tris(nr, na, closed=True)
    F = facing(Q, F, unit(Q - (P + N * 0.006)))
    uv = np.stack([np.tile(np.linspace(0, 0.18, na), nr), np.repeat(rows * 0.021, na)], 1)
    KK = np.concatenate([uv[F], np.full((len(F), 3, 1), FAR), np.repeat(np.abs(np.abs(rows) - 1) * 0.021, na)[F][..., None], np.zeros((len(F), 3, 1))], 2)
    V_, F_, K_ = shell(Q, F, KK, thick)
    out.append(part("knot", key, K, V_, F_, K_))
    for k, (piece, dx, ln, lean) in enumerate((("front_r", -0.020, 0.66, 0.10), ("front_r", 0.030, 0.58, -0.04))):
        o = [q + np.stack([lean * (zb - b2 - q[:, 1]), np.zeros(len(q))], 1) for q in
             rounded(h + dx - b2, h + dx + b2, zb - b2 - ln, zb + 0.004, 0.003)]
        out.append(patch(G, f"end_{k}", key, K, piece, o, lambda q, k=k: 0.0075 + 0.0050 * k + 0.004 * np.clip((q[:, 1] - zb + 0.10) / 0.10, 0, 1), thick, h=0.009))
    return out, []


def finish_trousers(G, key="trousers", belt=None, casual=False):
    """Belt loops, fly and pocket mouths; belt: key of a belt's colour."""
    i = G.info
    out, btn = [], []
    L, b = i["band_length"], i["band"]
    for s in (0.10, 0.30, 0.5, 0.70, 0.90):
        x = L * s
        o = rounded(x - 0.0055, x + 0.0055, -0.004, b + 0.003, 0.001)
        out.append(patch(G, f"loop_{int(s * 100)}", key, "suit", "band", o, lambda q: 0.0030 + (0.0035 if belt else 0.0012) * np.sin(np.pi * np.clip(q[:, 1] / b, 0, 1)), 0.0014, h=0.005))
    P, N, U, _ = G.at("band", (0.012, b / 2), 0.0016)
    if belt:
        s = np.linspace(-0.004, L + 0.004, 160)
        m = 7
        v = np.linspace(-0.5, 0.5, m) * 0.030 + b / 2
        X = np.array([[u, w] for w in v for u in s])
        W = X.copy()
        W[:, 0] = np.clip(W[:, 0], 0.001, L - 0.001)
        Q, Nn, _, _ = G.at("band", W, 0.0036)
        t = facing(Q, grid_tris(m, len(s)), Nn)
        out_b = sheet("belt", belt, "leather", X, t, Q, 0.0030)
        c, n, u = P[0] + N[0] * 0.006, N[0], U[0]
        vv = np.cross(n, u)
        a = np.linspace(0, 2 * np.pi, 41)
        sq = lambda t, p=5: np.sign(t) * np.abs(t) ** (2 / p)                 # noqa: E731
        ring = c + np.outer(0.020 * sq(np.cos(a)), u) + np.outer(0.019 * sq(np.sin(a)), vv)
        out.append(out_b)
        bk = [tube(ring, 0.0021, 8, ends=False), tube(np.linspace(c - vv * 0.0185, c + vv * 0.0185, 6), 0.0017, 8), tube(np.linspace(c + n * 0.001, c + n * 0.001 + u * 0.021, 6), 0.0014, 8)]
        out.append(stack("buckle", "metal", "metal", bk))
    else:
        btn += button(P[0], N[0], U[0], 0.0085)
    return out, btn


def strip(G, name, key, kind, piece, path, width, lift, thick, flip=False, step=0.006, rows=5, trim=0.0, stitched=True, ends=(None, None)):
    """A band of cloth laid along a flat path on a piece, reaching `width` to its inner side. ends: the directions of
    the seams it runs into, so that it meets the next piece's band edge to edge."""
    P = resample(path, max(4, int(length(path) / step)))
    whole = np.vstack([np.array(v) for k, v in G.info["cut"].items() if k.split(":")[0] == piece])
    n = inward(P, whole) * (-1 if flip else 1)
    for _ in range(6):
        n[1:-1] = unit(n[:-2] + n[2:] + 2 * n[1:-1])
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for e, near in zip(ends, (s_, s_[-1] - s_)):
        if e is not None:
            k = np.clip(1 - near / 0.035, 0, 1)[:, None]
            sq = 1 / max(abs(float(unit(np.asarray(e, float)) @ n[int(np.argmin(near))])), 0.5)     # as wide, measured across
            n = n * (1 - k) + unit(np.asarray(e, float)) * sq * k
    v = np.linspace(0, 1, rows) * width
    Q = (P[None] + n[None] * v[:, None, None]).reshape(-1, 2)
    X, N, _, _ = G.at(piece, Q, lift)
    t = facing(X, grid_tris(rows, len(P)), N)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    x2 = np.stack([np.repeat(v, len(P)), np.tile(L, rows)], 1)
    return sheet(name, key, kind, x2, t, X, thick, trim=trim, stitched=stitched, offset=(0.5, 0))


def round_band(G, key, width, lift=0.0014, thick=0.0034, rows=9, step=0.005):
    """One band in one piece round the whole opening of a cardigan: down one front, along the hem, up the other and round the neck.
    Worked on the cloth as it hangs, so that it has one width and no joint at the shoulders."""
    from scipy.ndimage import gaussian_filter1d
    loop = max(boundary_loops(G.T), key=len)
    C = G.P[loop]
    i0 = int(np.argmin(C[:, 2] + 2.0 * (C[:, 1] - C[:, 1].min())))      # it begins and ends low in front
    C = np.roll(C, -i0, 0)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1))]
    n = int(L[-1] / step)
    s = np.linspace(0, L[-1], n, endpoint=False)
    C = np.stack([np.interp(s, L, np.r_[C[:, k], C[0, k]]) for k in range(3)], 1)
    C = gaussian_filter1d(C, 0.010 / step, axis=0, mode="wrap")
    S = Solid(G.P, G.T)
    soft = lambda V, sg: unit(gaussian_filter1d(V, sg / step, axis=0, mode="wrap"))      # noqa: E731
    nearest = lambda X: S.closest(X, 0.08)[:2]                       # noqa: E731
    t = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0))
    _, N = nearest(C)
    d = soft(np.cross(N, t), 0.008)
    a, b = (np.linalg.norm(nearest(C + sg * d * 0.012)[0] - (C + sg * d * 0.012), axis=1).mean() for sg in (1, -1))
    d = d if a < b else -d
    X, rows_, normals_ = C - d * 0.0015, [], []
    dw = (width + 0.0015) / (rows - 1)
    for k in range(rows):
        f_, N = nearest(X)
        N = soft(N, 0.006)
        X = f_ if k else X
        rows_.append(X)
        normals_.append(N)
        d = soft(d - N * (d * N).sum(1, keepdims=True), 0.010)
        X = X + d * dw
    X, N = np.stack(rows_), np.stack(normals_)
    for _ in range(3):                                              # even across and along, the edge itself kept
        X[1:-1] = 0.5 * X[1:-1] + 0.25 * (X[:-2] + X[2:])
        X[1:] = gaussian_filter1d(X[1:], 0.006 / step, axis=1, mode="wrap")
    X = X + N * lift
    X = np.concatenate([X, X[:, :1]], 1)                            # closed, with the pattern running on to its end
    N = np.concatenate([N, N[:, :1]], 1)
    x2 = np.stack([np.repeat(np.arange(rows) * dw, n + 1), np.tile(np.arange(n + 1) * step, rows)], 1)
    X = X.reshape(-1, 3)
    tri = facing(X, grid_tris(rows, n + 1), N.reshape(-1, 3))
    return sheet("band_round", key, "knit", x2, tri, X, thick, trim=1.0, stitched=False, offset=(0.5, 0))


def finish_cardigan(G, key="cardigan", width=0.032, buttons=5):
    """One ribbed band all the way round: hem, rounded corner, front edge and neck; buttons on the wearer's left."""
    cut = {k: np.array(v) for k, v in G.info["cut"].items()}
    out, btn = [], []
    e = cut["front_l:edge"]
    e = e if e[0][1] < e[-1][1] else e[::-1]
    y = np.linspace(e[0][1] + 0.085, e[-1][1] - 0.005, buttons)
    x = np.interp(y, e[:, 1], e[:, 0]) - width / 2
    P, N, U, _ = G.at("front_l", np.stack([x, y], 1), 0.0030)
    for k in range(buttons):
        btn += button(P[k], N[k], U[k], 0.0088, 0.003)
    out.append(round_band(G, key, width))
    return out, btn


def sock(skin, skin_t, joints, sd, shoes, high=0.24, off=0.0016, thick=0.0012):
    """A plain sock: the ankle and the lower shin once more, smoothed, a little off the skin, and inside the shoe."""
    at = np.round(skin / 1e-5).astype(np.int64)                     # points that lie on one another are one
    _, first, of = np.unique(at, axis=0, return_index=True, return_inverse=True)
    P, T = skin[first], of.ravel()[skin_t]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    F, C, O = (np.array(joints[k]) for k in (f"foot_{sd}", f"calf_{sd}", f"foot_{'r' if sd == 'l' else 'l'}"))
    axis = F + (C - F) * np.clip((P[:, 2] - F[2]) / (C[2] - F[2]), 0, 1)[:, None]
    mine = (np.linalg.norm((P - axis)[:, :2], axis=1) < 0.085) & (P[:, 2] > 0.045) & (P[:, 2] < high) & (np.linalg.norm(P - F, axis=1) < np.linalg.norm(P - O, axis=1))
    T = T[mine[T].all(1)]
    used = np.unique(T)
    idx = np.zeros(len(P), int)
    idx[used] = np.arange(len(used))
    P, T = P[used], idx[T]
    P = P + D.vertex_normals(P, T) * off
    for _ in range(6):
        P = Draped.iron(P, T, 0.45)
    for o in shoes:                                                # not through the wall of the shoe
        _, m, h, ok = o.closest(P, 0.05)
        P = P - m * np.where(ok & (np.abs(m[:, 2]) < 0.6) & (h > -0.0035) & (h < 0.008), h + 0.0035, 0)[:, None]
    a = np.arctan2(P[:, 1] - F[1], P[:, 0] - F[0])
    x2 = np.stack([a * 0.036, P[:, 2]], 1)
    f = x2[T]
    f[..., 0] = np.where(np.ptp(f[..., 0], 1)[:, None] > 0.1, np.where(f[..., 0] < 0, f[..., 0] + 2 * np.pi * 0.036, f[..., 0]), f[..., 0])
    K = np.concatenate([f, np.full((len(T), 3, 2), FAR), np.zeros((len(T), 3, 1))], 2)
    V, F_, K = shell(P, T, K, thick)
    return part(f"sock_{sd}", "socks", "jersey", V, F_, K), mine[of.ravel()] & (skin[:, 2] < high - 0.015)


def finish_shirt(G, key="shirt", womens=False, pockets=False):
    i = G.info
    out, btn = [], []
    if i["opening"]:
        h, y0, y1 = i["half"], i["hem"] + 0.004, i["cf_neck"][1] - 0.004
        out.append(patch(G, "placket", key, "shirt", "front_l", [line((h - 0.016, y0), (h + 0.0165, y0)), line((h + 0.0165, y0), (h + 0.0165, y1)),
                                                                line((h + 0.0165, y1), (h - 0.016, y1)), line((h - 0.016, y1), (h - 0.016, y0))], 0.0011, 0.0009, h=0.0075))
    if pockets:
        yc = i["chest_line"] + 0.035
        for sd in "lr":
            x0 = side_edge(G, f"front_{sd}", i["chest_line"] - 0.01) + 0.050
            x1 = min(x0 + 0.115, i["half"] - 0.035)
            out.append(patch(G, f"pocket_{sd}", key, "shirt", f"front_{sd}", rounded(x0, x1, yc - 0.135, yc, 0.012), 0.0013, 0.0010, h=0.008))
            out.append(patch(G, f"pocketflap_{sd}", key, "shirt", f"front_{sd}", rounded(x0 - 0.002, x1 + 0.002, yc - 0.040, yc + 0.012, 0.010),
                             lambda q: 0.0028 + 0.001 * np.clip((yc - q[:, 1]) / 0.04, 0, 1), 0.0012, h=0.007))
            P, N, U, _ = G.at(f"front_{sd}", ((x0 + x1) / 2, yc - 0.028), 0.0042)
            btn += button(P[0], N[0], U[0], 0.0055, 0.0022, key="button")
    if i.get("stand") and i["opening"]:
        out.append(shirt_collar(G, key))
    for y in i.get("button_y", []):
        P, N, U, _ = G.at("front_l", (i["half"], y), 0.0018)
        btn += button(P[0], N[0], U[0], 0.0055, 0.0022, key="shirt button" if not pockets else "button")
    return out, btn


def neck_tie(G, key="tie", top_drop=0.010, reach=None, w0=0.031, w1=0.084):
    """A four-in-hand knot in the collar's opening and the blade below it: gathered under the knot with a dimple that
    runs out a hand's breadth down, standing off the chest where it leaves the knot, then lying on the shirt front."""
    i = G.info
    h, yn = i["cf_neck"]
    y1 = i["hem"] if reach is None else reach
    y0 = yn - top_drop
    m, n = 25, int((y0 - y1) / 0.0055)
    v = np.linspace(0, 1, n)
    along = v * (y0 - y1)                                          # metres down from the knot
    wid = w0 + (w1 - w0) * (1 - np.exp(-along / 0.16)) / (1 - np.exp(-(y0 - y1) / 0.16)) * (0.72 + 0.28 * v)
    u = np.linspace(-0.5, 0.5, m)
    X = np.stack([h + np.outer(wid, u), np.repeat((y0 - along)[:, None], m, 1)], -1).reshape(-1, 2)
    base, N, _, _ = G.at("front_l", np.stack([np.full(n, h), y0 - along], 1), 0.0)
    for _ in range(60):                                            # one stiff ribbon: it bridges the shirt's hollows
        base[1:-1] = (base[:-2] + base[2:] + 2 * base[1:-1]) / 4
        N[1:-1] = unit(N[:-2] + N[2:] + 2 * N[1:-1])
    T = unit(np.gradient(base, axis=0))
    S = unit(np.cross(N, T))
    S = S if S[n // 2, 0] > 0 else -S
    g1 = np.exp(-(along / 0.055) ** 1.5)[:, None]                   # gathered by the knot
    dimple = np.exp(-(along / 0.080) ** 2)[:, None]
    crown = 0.0040 * (1 - (2 * u[None]) ** 2) + 0.0080 * g1 * (1 - (2 * u[None]) ** 4)
    dent = 0.0125 * dimple * np.exp(-((u[None] + 0.02) / 0.115) ** 2)
    swell = 0.0105 * np.exp(-((along - 0.020) / 0.060) ** 2)[:, None] + 0.0030 * np.sin(np.pi * np.clip(along / 0.30, 0, 1))[:, None]
    drift = 0.0035 * np.sin(2.1 * along / max(along[-1], 1e-6))[:, None] # hung by hand, not by a ruler
    P = (base[:, None] + S[:, None] * (u[None, :] * wid[:, None] + drift)[..., None] + N[:, None] * (0.0045 + crown - dent + swell)[..., None]).reshape(-1, 3)
    P = settle(P, np.arange(3 * m), (n, m), Solid(G.P, G.T), 0.0040, rounds=6, k=0.12)
    P = lift_off(P, grid_tris(n, m), Solid(G.P, G.T), 0.0040, rounds=24, k=0.3)
    t = facing(P, grid_tris(n, m), np.repeat(N, m, 0))
    blade = sheet("tie_blade", key, "silk", X, t, P, 0.0034)
    # the knot: a tapered roll, fuller on one side, with the last wrap's edge crossing it and the dimple entering below
    down = unit(T[2] if T[2][2] < 0 else -T[2])
    out = unit(N[0] - (N[0] @ down) * down)
    side = S[0] - (S[0] @ down) * down - (S[0] @ out) * out
    side = unit(side)
    top = base[0] + out * 0.0135 + down * 0.003
    nn, rows = 72, 40
    a = np.linspace(0, 2 * np.pi, nn, endpoint=False)
    q = np.linspace(0, 1, rows)
    r = -0.021 + 0.040 * q
    end = np.sqrt(np.clip(1 - (2 * np.clip(q, 0.0, 1.0) - 1) ** 10, 0.02, 1))  # rounded off above and below
    ww = (0.0245 - 0.0085 * q - 0.0010 * np.sin(np.pi * q)) * end
    dd = (0.0088 + 0.0030 * np.sin(np.pi * np.clip(q * 0.85 + 0.10, 0, 1))) * end
    sq = lambda c, p=2.5: np.sign(c) * np.abs(c) ** (2 / p)                 # noqa: E731
    cs, sn = sq(np.cos(a)), sq(np.sin(a))
    lat = ww[:, None] * cs[None] * (1 + 0.06 * np.sin(a)[None])
    dep = dd[:, None] * sn[None]
    front = np.clip(np.sin(a), 0, 1)[None]
    x01 = np.cos(a)[None]
    wrap = q[:, None] - (0.62 - 0.30 * (x01 + 0.2))                         # the wrap's edge, slanting over the front
    dep += front * (0.0016 * np.tanh(-wrap / 0.035) - 0.0012 * np.exp(-(wrap / 0.030) ** 2))
    dep -= front * 0.0052 * np.exp(-((1 - q[:, None]) / 0.26) ** 2) * np.exp(-((x01 + 0.03) / 0.27) ** 2)   # the dimple
    for k_, o_ in ((0.42, 0.55), (-0.5, 0.35)):                             # pulls in the silk
        dep -= front * 0.0007 * np.exp(-((x01 - k_ - 0.35 * (q[:, None] - o_)) / 0.07) ** 2)
    K = (top + down * r[:, None, None] + side * lat[..., None] + out * dep[..., None]).reshape(-1, 3)
    F = grid_tris(rows, nn, closed=True)
    e = np.vstack([K, K[:nn].mean(0), K[-nn:].mean(0)])
    c0, c1 = len(K), len(K) + 1
    F = np.vstack([F, [(c0, (j + 1) % nn, j) for j in range(nn)], [(c1, c0 - nn + j, c0 - nn + (j + 1) % nn) for j in range(nn)]])
    fn = np.cross(e[F[:, 1]] - e[F[:, 0]], e[F[:, 2]] - e[F[:, 0]])
    if (fn[:rows * nn] * (e[F].mean(1) - e.mean(0))[:rows * nn]).sum() < 0:
        F = F[:, ::-1]
    uvk = np.stack([np.r_[np.tile(np.linspace(0, 0.09, nn), rows), 0, 0], np.r_[np.repeat(r, nn) * 0.8, 0, 0]], 1)
    uvk = uvk @ np.array([[0.8, 0.6], [-0.6, 0.8]])                         # the wrap runs across the blade's grain
    KK = np.concatenate([uvk[F], np.full((len(F), 3, 2), FAR)], 2)
    return [blade, part("tie_knot", key, "silk", e, F, KK)]


def cuffs(G, body, joints, key="shirt", show=0.013, back=0.05, slack=0.006, past=0.004):
    """The shirt's cuffs, coming out of the jacket sleeves. past: how far beyond the wrist joint they are cut to clear the
    hand (a hanging hand lies in line with its sleeve; a bent one must not count)."""
    out, btn = [], []
    for sd in "lr":
        hem = np.unique(np.concatenate([v for k, v in G.edges.items() if k.startswith(f"sleeve_{sd}") and k.endswith(":hem")]))
        H = G.P0[hem]
        E, W = np.array(joints[f"lowerarm_{sd}"]), np.array(joints[f"hand_{sd}"])
        d = unit(W - E)
        end = H.mean(0)
        end = end - d * ((end - W) @ d) + d * ((end - W) @ d)
        u = unit(np.cross(d, [0, 0, 1.0]))
        v = np.cross(d, u)
        t1 = np.percentile((H - W) @ d, 75) + show
        t0 = t1 - back
        a = np.linspace(0, 2 * np.pi, 49)[:-1]
        n = np.stack([np.cos(a), np.sin(a)], 1)
        q = body - W
        s = ((q @ d) > min(t0, -0.05)) & ((q @ d) < min(t1, past)) & (np.linalg.norm(q - np.outer(q @ d, d), axis=1) < 0.06)
        Q = np.stack([q[s] @ u, q[s] @ v], 1)
        c = (Q.min(0) + Q.max(0)) / 2
        sup = np.array([((Q - c) @ m).max() for m in n]) + slack
        ft = np.fft.rfft(sup)
        ft[4:] = 0
        sup = np.fft.irfft(ft, len(a))
        der = (np.roll(sup, -1) - np.roll(sup, 1)) / (2 * (a[1] - a[0]))
        R = c + sup[:, None] * n + der[:, None] * np.stack([-np.sin(a), np.cos(a)], 1)
        rows = np.linspace(t0, t1, 10)
        P = np.vstack([W + d * t + R[:, :1] * u + R[:, 1:] * v for t in rows])
        T = grid_tris(len(rows), len(a), closed=True)
        ax = np.repeat(np.array([W + d * t for t in rows]) + (c[0] * u + c[1] * v), len(a), 0)
        T = facing(P, T, unit(P - ax))
        P = tuck(P, T, Solid(G.P, G.T), 0.0035, rounds=10)
        x2 = np.stack([np.tile(np.linspace(0, 0.2, len(a)), len(rows)), np.repeat(rows, len(a))], 1)
        out.append(sheet(f"cuff_{sd}", key, "shirt", x2, T, P, 0.0018))
    return out, btn


# ------------------------------------------------------------------------------------------------ one outfit
def legs_apart(G, joints, gap=0.008, soft=0.007):
    """Standing, the two trouser legs hang beside each other: what has crossed the middle between them goes back to its side."""
    if joints["thigh_l"][2] - joints["calf_l"][2] < 0.30:
        return
    left = np.zeros(len(G.P), bool)
    left[np.unique(G.T[np.isin(G.piece, [i for i, n in enumerate(G.names) if n.endswith("_l")])])] = True
    z = np.arange(0.0, 0.80, 0.02)
    c = [np.stack([np.interp(z, *(np.array([joints[f"{b}_{sd}"] for b in ("foot", "calf", "thigh")])[:, i] for i in (2, a))) for a in (0, 1)], 1) for sd in "lr"]
    u, m = unit(c[0] - c[1]), (c[0] + c[1]) / 2
    at = lambda v: np.stack([np.interp(G.P[:, 2], z, v[:, i]) for i in (0, 1)], 1)       # noqa: E731
    U, sg = unit(at(u)), np.where(left, 1.0, -1.0)
    d = ((G.P[:, :2] - at(m)) * U).sum(1) * sg
    to = gap + soft * np.logaddexp(0, (d - gap) / soft)
    w = np.clip((0.62 - G.P[:, 2]) / 0.12, 0, 1)
    G.P[:, :2] += U * ((to - d) * w * sg)[:, None]
    G.N = D.vertex_normals(G.P, G.T)


def gauss(C, step, sigma):
    """A line of points made even: every point is a weighted mean of its neighbours, mirrored at the ends so that it does not shrink."""
    n, m = len(C), int(3 * sigma / step) + 1
    k = np.exp(-(np.arange(-m, m + 1) * step / sigma) ** 2 / 2)
    i = np.arange(-m, n + m)
    X = np.where((i < 0)[:, None], 2 * C[0] - C[np.clip(-i, 0, n - 1)], np.where((i >= n)[:, None], 2 * C[-1] - C[np.clip(2 * (n - 1) - i, 0, n - 1)], C[np.clip(i, 0, n - 1)]))
    return np.stack([np.convolve(X[:, a], k / k.sum(), "valid") for a in range(3)], 1)


def clean_seams(G, sigma=0.030, reach=0.040, which=("armhole", "shoulder"), log=print):
    """A sewn seam runs as an even line over the shoulder: its small waves (the net's, not the cloth's) are taken out and
    the cloth beside it goes along, less and less over `reach`."""
    C, M, own = [], [], []
    for name, L in G.info["cut"].items():
        piece, line_ = name.split(":")
        if not line_.startswith(which):
            continue
        L = resample(np.array(L), max(12, int(length(np.array(L)) / 0.004)))
        X = G.at(piece, L)[0]
        step = np.linalg.norm(np.diff(X, axis=0), axis=1).mean()
        Y = gauss(X, step, sigma)
        Y = Y + gauss(X - Y, step, sigma)                          # twice, so that the round of the armhole keeps its size
        C.append(X)
        M.append(Y - X)
    C, M = np.vstack(C), np.vstack(M)
    d, i = cKDTree(C).query(G.P, k=12)
    k = np.exp(-((d - d[:, :1]) / 0.006) ** 2)
    w = np.clip(1 - d[:, 0] / reach, 0, 1)
    G.P = G.P + (M[i] * k[..., None]).sum(1) / k.sum(1)[:, None] * (w * w * (3 - 2 * w))[:, None]
    G.N = D.vertex_normals(G.P, G.T)
    log(f"  seams made even: they moved {1000 * np.percentile(np.linalg.norm(M, axis=1), [50, 95, 100])[0]:.1f} mm in the middle, {1000 * np.linalg.norm(M, axis=1).max():.1f} at most")


def spikes(P, T):
    """How far every point stands out of the middle of its neighbours."""
    S, n = np.zeros_like(P), np.zeros(len(P))
    for a, b in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)):
        np.add.at(S, T[:, a], P[T[:, b]])
        np.add.at(n, T[:, a], 1)
    return np.linalg.norm(P - S / np.maximum(n, 1)[:, None], axis=1)


def even_press(G, was, most=0.022, rounds=40, log=print):
    """What the press has done, made even: no point goes further than `most`, neighbours go together; what still stands
    out as a point afterwards is smoothed into the cloth round it."""
    d = G.P - was
    far = np.linalg.norm(d, axis=1, keepdims=True)
    d = d * np.minimum(1, most / np.maximum(far, 1e-9))
    E = np.unique(np.sort(np.vstack([G.T[:, [0, 1]], G.T[:, [1, 2]], G.T[:, [2, 0]]]), 1), axis=0)
    n = np.bincount(E.ravel(), minlength=len(d))[:, None]
    for _ in range(rounds):
        s = np.zeros_like(d)
        np.add.at(s, E[:, 0], d[E[:, 1]])
        np.add.at(s, E[:, 1], d[E[:, 0]])
        d = 0.5 * d + 0.5 * s / np.maximum(n, 1)
    G.P = was + d
    for _ in range(4):
        k = spikes(G.P, G.T)
        if not (k > 0.0035).any():
            break
        fair(G, G.P[k > 0.0035], 0.022, 40)
    G.N = D.vertex_normals(G.P, G.T)
    log(f"  pressed under, {1000 * np.linalg.norm(d, axis=1).max():.0f} mm at most; points standing out more than 4 mm: {int((spikes(G.P, G.T) > 0.004).sum())}")


def under_the_hem(G, top, joints, gap=0.006, fade=0.13, log=print):
    """Loose trousers stand out at the side seams, and there they came through the jumper over them: round the hips they are laid in
    under its hem, all along one soft line that runs out a hand's breadth below. Returns the triangles that are above that hem."""
    from scipy.ndimage import gaussian_filter1d, maximum_filter1d, minimum_filter1d
    c = np.array(joints["pelvis"])[:2] + [0, -0.03]
    K = top.P[np.unique(top.T[~np.isin(top.piece, [i for i, q in enumerate(top.names) if q.startswith(("sleeve", "cuff"))])])]
    pol = lambda P: (np.degrees(np.arctan2(P[:, 0] - c[0], c[1] - P[:, 1])), np.linalg.norm(P[:, :2] - c, axis=1))      # noqa: E731
    at = np.arange(-180, 180, 3.0)
    (ak, rk), (ag, rg) = pol(K), pol(G.P)
    hem, lim, need = np.zeros(len(at)), np.zeros(len(at)), np.zeros(len(at))
    near = lambda a, b, w: np.abs((a - b + 180) % 360 - 180) < w   # noqa: E731
    for i, a in enumerate(at):
        m = near(ak, a, 4)
        hem[i] = K[m, 2].min() if m.any() else np.nan
    hem = np.interp(at, at[np.isfinite(hem)], hem[np.isfinite(hem)], period=360)
    hem = gaussian_filter1d(hem, 1.0, mode="wrap")
    for i, a in enumerate(at):
        m, q = near(ak, a, 4) & (np.abs(K[:, 2] - hem[i] - 0.015) < 0.020), near(ag, a, 4) & (np.abs(G.P[:, 2] - hem[i] - 0.015) < 0.027)
        lim[i] = rk[m].min() - gap if m.any() else 9.0
        need[i] = max(0, rg[q].max() - lim[i]) if q.any() else 0
    need = gaussian_filter1d(maximum_filter1d(need, 5, mode="wrap"), 1.3, mode="wrap")
    of = lambda v, a: np.interp(a, at, v, period=360)              # noqa: E731
    h, n_, l_ = of(hem, ag), of(need, ag), of(minimum_filter1d(lim, 3, mode="wrap"), ag)
    w = np.clip((G.P[:, 2] - h + 0.005 + fade) / fade, 0, 1)
    w = w * w * (3 - 2 * w)
    out = np.clip((rg - (l_ - 0.040)) / np.maximum(n_ + 0.040, 1e-6), 0, 1.3)      # the cloth next to the leg stays where it is
    d = np.minimum(n_, 0.040) * w * out
    G.P = G.P.copy()
    G.P[:, :2] -= (G.P[:, :2] - c) / np.maximum(rg, 1e-6)[:, None] * d[:, None]
    G.N = D.vertex_normals(G.P, G.T)
    log(f"  trousers: laid in under the hem of the jumper by {1000 * d.max():.0f} mm at most")
    return (G.P[:, 2] > h + 0.014)[G.T].all(1)


def legs_hang(G, joints, free=0.016):
    """Standing, a trouser leg hangs round its own shin: an end that the drape has left beside the shoe goes back over it."""
    if joints["thigh_l"][2] - joints["calf_l"][2] < 0.30:
        return []
    said = []
    for sd in "lr":
        v = np.unique(G.T[np.isin(G.piece, [i for i, n in enumerate(G.names) if n.endswith(f"_{sd}")])])
        F_, C = np.array(joints[f"foot_{sd}"]), np.array(joints[f"calf_{sd}"])
        z0 = G.P[v, 2].min()
        zs = np.arange(z0 + 0.01, C[2] - 0.02, 0.02)
        off = []
        for z in zs:
            q = G.P[v][np.abs(G.P[v, 2] - z) < 0.016][:, :2]
            bone = C[:2] + (F_ - C)[:2] * np.clip((C[2] - z) / (C[2] - F_[2]), 0, 1)
            d = (q.min(0) + q.max(0)) / 2 - bone if len(q) > 8 else np.zeros(2)
            far = np.linalg.norm(d)
            off.append(d * max(0, 1 - free / max(far, 1e-9)) * np.clip((C[2] - 0.05 - z) / 0.15, 0, 1))
        off = gauss(np.c_[np.array(off), np.zeros(len(off))], 0.02, 0.04)[:, :2]
        said.append(1000 * np.linalg.norm(off, axis=1).max())
        G.P[v, :2] -= np.stack([np.interp(G.P[v, 2], zs, off[:, k], right=0) for k in (0, 1)], 1)
    G.N = D.vertex_normals(G.P, G.T)
    return said


def shoe_ring(shoes, foot, low, most=0.150, ahead=0.062):
    """Round one ankle: how far the collar of the shoe reaches in every direction (a hull, the toe left out), and how high the
    shoe stands in front, where the cloth comes to lie. Returns (middle, reach(angle), height(xy)), or None for bare feet."""
    from scipy.interpolate import LinearNDInterpolator
    from scipy.spatial import ConvexHull
    shoes = sorted(shoes, key=lambda o: np.linalg.norm(o.P[:, :2].mean(0) - foot[:2]))[:1]      # this foot's own: with the feet close
    S = np.vstack([o.P for o in shoes]) if shoes else np.zeros((0, 3))                       # together the other toe would turn the front round
    S = S[np.linalg.norm(S[:, :2] - foot[:2], axis=1) < 0.30]
    S = S[(S[:, 2] < most + 0.03)]
    mine = np.linalg.norm(S[:, :2] - foot[:2], axis=1) < 0.085
    if mine.sum() < 50:
        return None
    toe = S[S[:, 2] < 0.05]
    toe = toe[np.linalg.norm(toe[:, :2] - foot[:2], axis=1) > 0.10]
    f = unit(np.median(toe[:, :2], 0) - foot[:2]) if len(toe) > 20 else np.array([0.0, -1.0])
    near = (np.abs((S[:, :2] - foot[:2]) @ [-f[1], f[0]]) < 0.075) & ((S[:, :2] - foot[:2]) @ f > -0.12) & ((S[:, :2] - foot[:2]) @ f < 0.17)
    S = S[near]
    R = S[(S[:, 2] > low - 0.006) & ((S[:, :2] - foot[:2]) @ f < ahead), :2]
    if len(R) < 50:
        return None
    H = R[ConvexHull(R).vertices]
    mid = (H.min(0) + H.max(0)) / 2
    a = np.linspace(-np.pi, np.pi, 181)
    dirs = np.stack([np.cos(a), np.sin(a)], 1)
    p, q = H - mid, np.roll(H, -1, 0) - mid                         # where a ray from the middle leaves the hull
    nrm = np.stack([(q - p)[:, 1], -(q - p)[:, 0]], 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (nrm * p).sum(1)[None] / (dirs @ nrm.T)
    reach = np.where(t > 1e-6, t, np.inf).min(1)
    cell = np.round(S[:, :2] / 0.006).astype(int)                  # the shoe seen from above
    u, i = np.unique(cell, axis=0, return_inverse=True)
    z = np.zeros(len(u))
    np.maximum.at(z, i.ravel(), S[:, 2])
    high = LinearNDInterpolator(u * 0.006, z, fill_value=0.0)
    return mid, (lambda phi: np.interp(np.angle(np.exp(1j * phi)), a, reach)), high, f


def legs_laid(G, joints, skin, low=0.050, top=0.41, over=0.15, seed=7, shoes=(), log=print):
    """The last foot of a trouser leg laid round the shin again by its pattern, hanging straight down to the shoe: the drape
    often leaves an end flattened, folded or standing off beside the boot. Above `top` metres from the hem the drape stays."""
    rng, said = np.random.default_rng(seed), []
    for sd in "lr":
        C, F_ = np.array(joints[f"calf_{sd}"]), np.array(joints[f"foot_{sd}"])
        half = {}
        for piece in (f"front_{sd}", f"back_{sd}"):
            m = np.flatnonzero(G.piece == G.names.index(piece))
            v, first = np.unique(G.T[m].ravel(), return_index=True)
            q = G.K[m][:, :, :2].reshape(-1, 2)[first]
            y = q[:, 1] - q[:, 1].min()
            at_ = np.arange(0.006, 0.50, 0.012)
            lo, hi = (np.array([f(q[np.abs(y - a) < 0.012, 0]) for a in at_]) for f in (np.min, np.max))
            a, b = np.interp(y, at_, lo), np.interp(y, at_, hi)
            half[piece[:-2]] = (v, y, np.clip((q[:, 0] - a) / (b - a), 0, 1), b - a)
        (vf, yf, uf, wf), (vb, yb, ub, wb) = half["front"], half["back"]
        both, i, j = np.intersect1d(vf, vb, return_indices=True)
        one = (uf[i] < 0.1) & (yf[i] < 0.45)
        tf, tb = np.pi * uf, -np.pi * (ub if ub[j][one].mean() < 0.5 else 1 - ub)
        new = ~np.isin(vb, vf)
        v, y, th = np.r_[vf, vb[new]], np.r_[yf, yb[new]], np.r_[tf, tb[new]]
        wide = np.interp(y, np.arange(0, 0.5, 0.02), [wf[np.abs(yf - a) < 0.02].mean() + wb[np.abs(yb - a) < 0.02].mean() for a in np.arange(0, 0.5, 0.02)])
        bone = lambda z: C[:2] + (F_ - C)[:2] * np.clip((C[2] - z) / (C[2] - F_[2]), 0, 1.0)[:, None]      # noqa: E731
        zs = np.arange(0.11, 0.44, 0.02)
        mid = []
        for z, b in zip(zs, bone(zs)):                             # the middle of the flesh, not of the bone
            s = skin[(np.abs(skin[:, 2] - z) < 0.012) & (np.linalg.norm(skin[:, :2] - b, axis=1) < 0.085), :2]
            mid.append((s.min(0) + s.max(0)) / 2 if len(s) > 8 else b)
        mid = np.array(mid)
        calf = mid[np.abs(zs - 0.32).argmin()]
        axis = lambda z: np.stack([np.interp(z, zs, mid[:, k] * 0.65 + calf[k] * 0.35 * (zs < 0.32) + mid[:, k] * 0.35 * (zs >= 0.32)) for k in (0, 1)], 1)      # noqa: E731
        P = G.P[v]
        ring = (y > top) & (y < top + 0.10)
        d = P[:, :2] - axis(P[:, 2])
        now = np.arctan2(d[:, 1], d[:, 0])
        z_ = {sg: np.exp(1j * (now - sg * th))[ring].sum() for sg in (1, -1)}
        sg = max(z_, key=lambda k: abs(z_[k]))
        phi = sg * th + np.angle(z_[sg])
        y1 = top + 0.02
        z1 = P[np.abs(y - y1) < 0.02, 2].mean()
        s = min(1.07, (z1 - low) / y1)                             # a little short: let down, a little long: it breaks over the instep
        z = z1 - (y1 - y) * s
        front = np.cos(phi + np.pi / 2)                            # +1 at the shin, -1 at the calf
        ph = rng.random(6) * 6.28
        bend = (0.0026 + 0.09 * max(0, 1 - s)) * np.exp(-((y - 0.085) / 0.065) ** 2) * np.sin(2 * np.pi * y / 0.060 + 1.1 * np.sin(phi + ph[0]) + ph[1]) * (0.55 + 0.45 * front)
        soft = 0.0030 * np.sin(2 * phi + ph[2] + 5 * y) + 0.0022 * np.sin(3 * phi + ph[3] - 7 * y) + 0.0012 * np.sin(5 * phi + ph[4] + 9 * y)
        soft = soft + 0.0024 * np.sin(2 * np.pi * (y + 0.028 * np.sin(phi + ph[0])) / 0.105 + ph[1] + phi) * np.exp(-((y - 0.24) / 0.10) ** 2)      # a few slanting ones down the calf
        r = wide / (2 * np.pi) + bend + soft
        ring_ = shoe_ring(shoes, F_, low)
        mid_xy = axis(z)
        if ring_:                                                  # the end hangs round the collar of the shoe, and in front it lies on the instep
            m_, reach, high, f_ = ring_
            w_ = np.clip((0.36 - z) / 0.24, 0, 1)                   # straight down from the calf, no bell
            w_ = w_ * w_ * (3 - 2 * w_)
            mid_xy = mid_xy * (1 - w_[:, None]) + m_ * w_[:, None]
            r = r + np.clip(reach(phi) + 0.0045 + 0.4 * soft - r, 0, None) * w_
            xy = mid_xy + r[:, None] * np.stack([np.cos(phi), np.sin(phi)], 1)
            fw = np.clip((xy - F_[:2]) @ f_ / 0.045, 0, 1)
            rim = np.array([high(*(m_ + (reach(p_) + 0.0045) * np.array([np.cos(p_), np.sin(p_)]))) for p_ in phi]).ravel()
            floor = low + np.clip(rim + 0.004 - low, 0, 0.085) * fw * fw * (3 - 2 * fw)
            y2 = 0.20                                              # what is too long there is pushed up into one soft fold
            z2 = z1 - (y1 - y2) * s
            z = np.where(y < y2, np.maximum(z, floor + (z2 - floor) * np.clip(y / y2, 0, 1)), z)
            up_ = np.clip((floor - low) / 0.030, 0, 1)             # and there the small ripples of the rest would stand in sharp teeth
            r = r - 0.85 * bend * up_ + 0.11 * np.clip(floor - low, 0, 0.06) * np.exp(-((y - 0.085) / 0.040) ** 2) * (0.75 + 0.25 * np.sin(2 * phi + ph[1]))
        aim = np.c_[mid_xy + r[:, None] * np.stack([np.cos(phi), np.sin(phi)], 1) + [0, 0.004], z + 0.004 * np.sin(phi + ph[5]) * np.clip(1 - y / 0.1, 0, 1)]
        k = np.clip((top - y) / over, 0, 1)
        k = (k * k * (3 - 2 * k))[:, None]
        G.P[v] = (1 - k) * P + k * aim
        said.append((round(1000 * float(np.median(np.linalg.norm(aim - P, axis=1)[y < 0.1]))), round(float(z.min()), 3)))
    G.N = D.vertex_normals(G.P, G.T)
    log(f"  trousers: the ends of the legs laid round the shins again (moved mm, height of the hem): {said}")


def press_under(G, over, gap, most=None):
    was = G.P
    G.P = tuck(G.P, G.T, over, gap)
    if most:                                                       # under a long coat a leg gives way a little; it is not pulled to shreds
        far = np.linalg.norm(G.P - was, axis=1, keepdims=True)
        G.P = was + (G.P - was) * np.minimum(1, most / np.maximum(far, 1e-9))
    G.N = D.vertex_normals(G.P, G.T)


def editor_worn(cid, pose):
    """What the editor dressed them in for this pose (cloth_body.py): a list of {id, type, name, mesh, shoe, P, T}, and
    its shoes once more as closed solids."""
    import os

    from patterns.wearer import OUT
    d = np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}-worn.npz"))
    items = json.loads(str(d["index"]))
    for i, g in enumerate(items):
        g["P"], g["T"] = d[f"{i}:P"].astype(float), d[f"{i}:T"].astype(int)
    shoes = [g["P"] for g in items if g["shoe"]]
    if not shoes:
        return items, []
    J = {k: np.array(v) for k, v in json.loads(str(np.load(os.path.join(OUT, "cloth", f"{cid}-{pose}.npz"))["joints"])).items()}
    Q = np.vstack(shoes)
    left = two_shoes(Q, [J["foot_l"], J["foot_r"]], [J["ball_l"], J["ball_r"]])
    return items, [Solid(*last(Q[m])) for m in (left, ~left) if m.sum() > 50]


def in_the_leg(P, G, joints, up=0.014):
    """Points of a shoe that stand higher than the end of the trouser leg over them: shaft, tongue and laces belong inside the
    leg, and whatever of them comes out through the cloth is not there."""
    inside = np.zeros(len(P), bool)
    for sd in "lr":
        f = np.array(joints[f"foot_{sd}"])[:2]
        q = G.P[np.isin(np.arange(len(G.P)), np.unique(G.T[np.isin(G.piece, [G.names.index(f"front_{sd}"), G.names.index(f"back_{sd}")])]))]
        q = q[q[:, 2] < 0.30]
        az = np.arctan2(q[:, 1] - f[1], q[:, 0] - f[0])
        ring = np.linspace(-np.pi, np.pi, 73)
        end = np.array([min([*q[np.abs(np.angle(np.exp(1j * (az - a)))) < 0.10, 2], 9.0]) for a in ring])
        d = P[:, :2] - f
        at = np.interp(np.arctan2(d[:, 1], d[:, 0]), ring, end)
        inside |= (np.linalg.norm(d, axis=1) < 0.135) & (P[:, 2] > at + up)
    return inside


def outward(P, T, body):
    """The sheet of a garment that faces away from the body: its lining and its turned edges left out."""
    a, b, c = (P[T[:, k]] for k in range(3))
    _, m, _, ok = body.closest((a + b + c) / 3, 0.4)
    return T[ok & ((unit(np.cross(b - a, c - a)) * m).sum(1) > 0.15)]


def lies_under(P, body, solids, margin=0.03, reach=0.12, past=0.035):
    """Points of an inner piece that the given clothes cover, with a margin left inside every opening; and every point
    that has come out through them."""
    _, m, _, ok = body.closest(P, 0.5)
    under, out = np.zeros(len(P), bool), np.zeros(len(P), bool)
    for s in solids:
        t, _ = s.ray(P - m * 0.003, m, reach)
        under |= ok & (t >= 0)
        t, _ = s.ray(P + m * 0.0005, -m, past)
        out |= ok & (t >= 0)
    seen = ~(under | out)
    if seen.any():
        under &= cKDTree(P[seen]).query(P)[0] > margin
    return under | out


def came_through(skin, N, apart, parts, solids, deep=0.012, rim=0.004):
    """Points of the skin that a camera meets before the cloth they should be under: cloth lies just beneath them, and nothing over
    them. apart: points not asked about (hidden ones, hands)."""
    off = np.cumsum([0] + [len(p["P"]) for p in parts])
    all_ = Solid(np.vstack([p["P"] for p in parts]).astype(float), np.vstack([p["T"] + o for p, o in zip(parts, off)]))
    t, _ = all_.ray(skin - N * 0.0002, -N, deep)
    out = ~apart & (t >= 0)
    q = np.flatnonzero(out)
    if len(q):
        u, _ = all_.ray(skin[q] + N[q] * 0.0004, N[q], 0.50)
        edge = np.vstack([s.P[np.unique(np.concatenate([np.r_[L] for L in boundary_loops(s.T)] or [np.arange(0)]).astype(int))] for s in solids.values()])
        out[q] = (u < 0) & (cKDTree(edge).query(skin[q])[0] > rim)
    return out


def finish_top(G, key="shirt", kind="shirt", width=0.014):
    """A top without an opening or a collar: a narrow band round its neck, meeting at the shoulder seams."""
    cut = {k: np.array(v) for k, v in G.info["cut"].items()}
    out = []
    for piece in ("front", "back"):
        nk = cut[f"{piece}:neck"]
        ends = []
        for q in (nk[0], nk[-1]):
            e = min((cut[f"{piece}:shoulder_{sd}"] for sd in "lr"), key=lambda L: min(np.linalg.norm(L[[0, -1]] - q, axis=1)))
            e = e if np.linalg.norm(e[0] - q) < np.linalg.norm(e[-1] - q) else e[::-1]
            ends.append(walk(e, width) - e[0])
        out.append(strip(G, f"neck_{piece}", key, kind, piece, nk, width, 0.0007, 0.0016, trim=1.0, stitched=True, step=0.005, ends=ends))
    return out, []


def soft_heads(G, radius=0.030, rounds=50):
    """An unpadded shoulder: the head of the sleeve runs on from it instead of standing up beside the seam."""
    P = []
    for name in G.names:
        L = G.info["cut"].get(f"{name}:cap" if name.endswith("_top") else f"{name}:armhole") if not name.startswith("sleeve") or name.endswith("_top") else None
        if L is not None:
            L = np.array(L)
            lo, hi = L[:, 1].min(), L[:, 1].max()
            P.append(G.at(name, L[L[:, 1] > lo + 0.55 * (hi - lo)])[0])
    fair(G, np.vstack(P), radius, rounds)


def spec_of(cid, pose=None):
    """What cast_spec.json says about a pose, or, without one, about the person's look in Blender."""
    import os
    c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast_spec.json")))["characters"][cid]
    return c["poses"].get(pose, {}) if pose else c.get("blender", {})


def outfit(cid, pose, names, name=None, log=print):
    """Finish and layer one character's draped garments: a list of parts, innermost first, and which skin to hide.
    name: what this outfit is called, when the same pose is worn with and without a coat."""
    import os

    from patterns.wearer import OUT
    from patterns.wardrobe import FINISH
    folder = os.path.join(OUT, "cloth")
    d = np.load(os.path.join(folder, f"{cid}-{pose}.npz")) if pose != "a" else np.load(os.path.join(folder, f"{cid}-a.npz"))
    joints = json.loads(str(d["joints"]))
    skin, skin_t = d["skin"].astype(float), np.load(os.path.join(folder, f"{cid}-a.npz"))["skin_faces"].astype(int)
    how = {n: FINISH[cid, n] for n in names}
    G = {n: Draped(os.path.join(folder, f"{cid}-{pose}-{n}.npz"), trim=how[n].get("trim", ()), smooth=how[n].get("smooth", 1)) for n in names}
    for n in names:
        if "prepare" in how[n]:
            how[n]["prepare"](G[n])
        if "cuffs_to" in how[n] and "coat" not in names and "cuff_l" in G[n].names:
            cuffs_to(G[n], joints, skin, how[n]["cuffs_to"], over=how[n].get("dressed", {}).get(pose.split("_")[0]))
        if how[n].get("even_seams"):
            clean_seams(G[n], log=log)
        if n == "jacket":
            close_sleeves(G[n], joints)
        if "folds" in how[n]:
            body_folds(G[n], joints, **how[n]["folds"])
            no_pits(G[n], log=log)
        elif how[n].get("pits"):
            no_pits(G[n], log=log)
        if how[n].get("short"):
            even_hems(G[n])
        if "soft_heads" in how[n]:
            soft_heads(G[n], **how[n]["soft_heads"])
        if "neck_fair" in how[n]:                                # a clean neck line, lying on the skin
            nk = np.vstack([G[n].at(q, np.array(G[n].info["cut"][f"{q}:neck"]))[0] for q in ("front", "back")])
            fair(G[n], nk, how[n]["neck_fair"], 160, keep=True)
            G[n].P = lift_off(G[n].P, G[n].T, Solid(skin, skin_t), 0.003, rounds=8)
            G[n].N = D.vertex_normals(G[n].P, G[n].T)
        if "set_in" in how[n]:
            sleeve_head(G[n], **how[n]["set_in"])
        if n == "cardigan":                                     # its band runs on over the shoulder seam without a corner
            nk = np.vstack([G[n].at(q, np.array(G[n].info["cut"][f"{q}:neck"]))[0] for q in ("back", "front_l", "front_r")])
            fair(G[n], nk, 0.050, 220, keep=True)
            fair(G[n], nk, 0.045, 50)                              # and without the corner that a raised shoulder pushes up beside the neck
        if G[n].info.get("lapel"):
            L = G[n].info["lapel"]
            top_ = np.array(L["start"]) + np.array(L["up"]) * L["gorge"]
            fair(G[n], np.vstack([G[n].at(f"front_{sd}", top_)[0] for sd in "lr"]), 0.075, 140)
            if not how[n].get("snug", True):                     # a coat that stands away from what is under it
                continue
            u = [o for o in ("shirt", "top") if o in names]
            ps, ts = [skin] + [G[o].P for o in u], [skin_t] + [G[o].T for o in u]
            off = np.cumsum([0] + [len(q) for q in ps])
            snug(G[n], Solid(np.vstack(ps), np.vstack([t + o for t, o in zip(ts, off)])))
    from layers import left_out, over_ours
    from patterns.wearer import Wearer
    w = Wearer(cid)
    skin_a = np.load(os.path.join(folder, f"{cid}-a.npz"))["skin"].astype(float)
    body_ = Solid(skin, skin_t)
    worn, on_feet = editor_worn(cid, pose)
    worn = [dict(g, no=i) for i, g in enumerate(worn) if not left_out(g, names)]
    outer = [g for g in worn if over_ours(g)]      # the editor's own pieces worn over ours
    outer_ = [Solid(g["P"], outward(g["P"], g["T"], body_)) for g in outer]
    for n in names:                                                # a trouser leg breaks over the shoe, not into it
        if how[n]["key"] == "trousers":
            standing = joints["thigh_l"][2] - joints["calf_l"][2] > 0.30
            if "coat" not in names:
                log(f"  {n}: the ends of the legs went back over the shoes by {np.round(legs_hang(G[n], joints))} mm")
            if standing and how[n].get("laid"):
                legs_laid(G[n], joints, skin, low=how[n].get("low", 0.050), shoes=on_feet, log=log)
            for o in on_feet:
                was = G[n].P
                G[n].P = lift_off(was, G[n].T, o, how[n].get("thick", 0.002) + 0.0025)
                if standing:                                       # off the shoe itself; a boot's shaft is inside the leg and not seen
                    G[n].P = was + (G[n].P - was) * np.clip((0.150 - was[:, 2:]) / 0.040, 0, 1)
            legs_apart(G[n], joints)
            G[n].N = D.vertex_normals(G[n].P, G[n].T)
    if "coat" not in names:                                        # from the skin outwards, each layer clear of what is under it
        seats = np.array(spec_of(cid, pose).get("props", {}).get("seat", []), float).reshape(-1, 2, 3)
        seats = [s for s in seats if s[1][2] > 0.2]
        for k, n in enumerate(names):
            under_ = {o: G[o].T for o in names[:k]}
            if n == "top" and "trousers" in under_ and how["trousers"].get("hips"):      # the spare width of loose trousers does not push a dent out of the
                under_["trousers"] = np.zeros((0, 3), int)          # jumper: they give way to it (under_the_hem), not the other way round
            onto = [(body_, how[n].get("off", 0.003))] + [(Solid(G[o].P, under_[o]), 0.0015 + how[o].get("thick", 0.0025) * 0.5 + how[n].get("thick", 0.0025) * 0.5) for o in names[:k] if len(under_[o])]
            G[n].P = stand_off(G[n].P, G[n].T, onto, seats, log=lambda t, n=n: log(f"  fit of the {n}: {t}"))
            G[n].N = D.vertex_normals(G[n].P, G[n].T)
    solids, parts, bare = {}, [], set()
    for k in range(len(names) - 1, -1, -1):                        # outermost first: what lies under gives way
        n = names[k]
        for o in outer_:
            press_under(G[n], o, 0.003 + how[n].get("under", 0.002))
        for o in names[k + 1:][::-1]:
            over_ = solids[o]
            if how[n]["key"] == "trousers":                      # not up into a sleeve that hangs beside the hip
                over_ = Solid(G[o].P, G[o].T[~np.isin(G[o].piece, [i for i, q in enumerate(G[o].names) if q.startswith(("sleeve", "cuff"))])])
            was = G[n].P
            press_under(G[n], over_, how[o].get("thick", 0.0025) + how[n].get("under", 0.002), 0.012 if o == "coat" and how[n]["key"] == "trousers" else None)
            if how[n]["key"] == "trousers" and o != "coat":
                even_press(G[n], was)
        if how[n].get("hips") and "top" in names[k + 1:] and "coat" not in names:
            how[n]["above"] = under_the_hem(G[n], G["top"], joints, log=log)
        if k < len(names) - 1 and "neck_fair" in how[n]:             # where nothing lies over it, it stays clear of the skin all the same
            over_ = np.zeros(len(G[n].P), bool)
            for o in names[k + 1:]:
                over_ |= solids[o].ray(G[n].P - G[n].N * 0.004, G[n].N, 0.07)[0] >= 0
            far_ = cKDTree(G[n].P[~over_]).query(G[n].P)[0] if (~over_).any() else np.full(len(over_), 1.0)
            w_ = np.clip(1 - far_ / 0.018, 0, 1)[:, None]
            rim = min(boundary_loops(G[n].T), key=lambda q: -G[n].P[q][:, 2].mean())      # its edge one even curve again, after the piece over it pressed on it
            fair(G[n], G[n].P[rim], 0.022, 90, keep=True)
            was = G[n].P
            G[n].P = was + (lift_off(was, G[n].T, body_, 0.0032, rounds=8, deep=0.006) - was) * w_
            G[n].N = D.vertex_normals(G[n].P, G[n].T)
            log(f"  {n}: lifted off the skin round the neck by {1000 * np.linalg.norm(G[n].P - was, axis=1).max():.1f} mm at most")
        solids[n] = Solid(G[n].P, G[n].T)
    for k, n in enumerate(names):
        h, g = how[n], G[n]
        drop = np.zeros(len(g.T), bool)
        for o in names[k + 1:]:
            if n == "shirt" and how[o]["key"] == "trousers" and names[-1] == o:
                continue                                         # a shirt worn without a jacket: tucked in, kept whole
            drop |= covered(g.P, g.T, solids[o], deep=h.get("margin", 0.025))
        for o in outer_:
            drop |= covered(g.P, g.T, o, deep=h.get("margin", 0.025))
        if h.get("above") is not None:
            drop |= h["above"]
        banded = None                                            # a waistband that is under the top nearly all round is not seen: it goes as a whole
        if how[n]["key"] == "trousers" and names[k + 1:] and "coat" not in names[k + 1:] and "band" in g.names:
            banded = g.piece == g.names.index("band")
            banded = banded if drop[banded].mean() > 0.55 else None
            if banded is not None:
                near_ = cKDTree(g.P[np.unique(g.T[banded])]).query(g.P)[0]
                outer_hem = solids[names[-1]]
                t_, _ = outer_hem.ray(g.P + g.N * 0.0005, g.N, 0.10)
                i_, _ = outer_hem.ray(g.P - g.N * 0.0005, -g.N, 0.05)
                drop |= banded | (((t_ >= 0) | (i_ >= 0)) & (near_ < 0.045))[g.T].all(1)
        if how[n]["key"] == "trousers" and "coat" in names[k + 1:]:       # only what can be seen below a long coat
            c = G["coat"]
            low_ = c.P[np.isin(np.arange(len(c.P)), c.T[~np.isin(c.piece, [i for i, q in enumerate(c.names) if q.startswith(("sleeve", "cuff", "belt"))])]), 2]
            drop |= g.P[g.T][..., 2].min(1) > np.percentile(low_, 0.5) + 0.16
        if n == "top" and "coat" in names[k + 1:]:
            drop |= ~out_of_coat(g)
        if n in ("shirt", "top") and any(G[o].info.get("lapel") for o in names[k + 1:]) and not h.get("whole"):
            drop |= ~in_opening(g)
        elif n == "top" and "cardigan" in names[k + 1:]:           # under an open cardigan: all but the middle of its back
            i = g.names.index("back")
            q = g.K[:, :, :2].mean(1)
            nk = cKDTree(resample(np.array(g.info["cut"]["back:neck"]), 40)).query(q)[0]
            long_ = g.P[g.T[g.piece == i]][..., 2].min() < solids["cardigan"].P[:, 2].min() + 0.03
            drop |= (g.piece == i) & (nk > 0.085) & ((q[:, 1] > g.info["hem"] + 0.12) | (not long_))
            drop |= np.isin(g.piece, [j for j, q_ in enumerate(g.names) if q_.startswith(("sleeve", "cuff"))])      # and its sleeves, which nobody ever sees
            bare.add(n)
        if names[k + 1:] and not any(q.startswith("sleeve") for q in g.names):
            drop |= by_armhole(g, 0.05 if any(G[o].info.get("lapel") for o in names[k + 1:]) else 0.010)    # no sleeves of its own
        cut = min([G[o].info["button_y"][0] + h.get("cut", -0.03) for o in names[k + 1:] if G[o].info.get("button_y") and G[o].info.get("lapel")], default=None) if n in ("shirt", "top") else None
        if cut is not None:                                      # below its top button a jacket is closed over the shirt
            front = np.isin(g.piece, [i for i, q in enumerate(g.names) if q.startswith("front")])
            drop |= front & (g.K[:, :, 1].max(1) < cut)
        shell_ = g.part(n, h["key"], h["kind"], drop=drop if drop.any() else None, thick=h.get("thick", 0.0025))
        extra, buttons = h["details"](g, dict(body=d["frames"][-1].astype(float) if "frames" in d.files else d["form"].astype(float), joints=joints, others=G)) if "details" in h and banded is None else ([], [])
        same = [p for p in extra if p["key"] == h["key"] and p["kind"] == h["kind"]]
        rest = [p for p in extra if not (p["key"] == h["key"] and p["kind"] == h["kind"])]
        if cut is not None:
            for p in extra:
                if p["name"] in ("placket", "tie_blade"):
                    keep = p["uv"][..., 1].min(1) > cut - 0.004
                    for a in ("T", "uv", "seam", "edge", "trim"):
                        p[a] = p[a][keep]
        if n != names[-1] and same:                              # details of a covered layer give way as well
            for p in same + rest:
                for o in names[k + 1:]:
                    p["P"] = tuck(p["P"].astype(float), p["T"], solids[o], 0.003, rounds=6).astype(np.float32)
        parts.append(merge([shell_] + same, n))
        parts += [dict(p, name=f"{n}_{p['name']}") for p in rest]
        if buttons:
            for key in dict.fromkeys(b["key"] for b in buttons):
                parts.append(merge([b for b in buttons if b["key"] == key], f"{n}_{key.replace(' ', '_')}s"))
        log(f"  {n}: {int(drop.sum())} of {len(drop)} triangles hidden under other layers, {len(extra)} details, {len(buttons)} button parts")
    hide = {}
    for g in worn:                                                 # and what the editor's pieces show of themselves under ours
        if g not in outer:
            hide[g["no"]] = lies_under(g["P"], body_, list(solids.values()) + outer_, past=0.035 if g["shoe"] or "coat" not in names else 0.13)
            if g["shoe"] and "trousers" in names and how["trousers"].get("laid") and joints["thigh_l"][2] - joints["calf_l"][2] > 0.30:
                hide[g["no"]] |= in_the_leg(g["P"], G["trousers"], joints)
            log(f"  {g['name']} ({g['mesh']}): {int(hide[g['no']].sum())} of {len(g['P'])} points hidden under our clothes")
    in_sock = np.zeros(len(skin), bool)
    if spec_of(cid).get("socks") and joints["thigh_l"][2] - joints["calf_l"][2] > 0.30:
        two = []
        for sd in "lr":
            p_, m_ = sock(skin, skin_t, joints, sd, sorted(on_feet, key=lambda o: np.linalg.norm(o.P[:, :2].mean(0) - np.array(joints[f"foot_{sd}"])[:2]))[:1])
            two.append(p_)
            in_sock |= m_
        parts.append(merge(two, "trousers_socks"))
    # skin under cloth is hidden, except a margin inside every opening
    N = D.vertex_normals(skin, skin_t)
    hid = np.zeros(len(skin), bool)
    for s in [*solids.values(), *outer_]:
        t, _ = s.ray(skin - N * 0.014, N, 0.10)
        hid |= t >= 0
    hid &= cKDTree(skin[~hid]).query(skin)[0] > 0.045               # the skin goes on at least 4 cm inside every opening
    hand = np.zeros(len(skin), bool)
    for sd, sg in (("l", 1), ("r", -1)):
        E, W = np.array(joints[f"lowerarm_{sd}"]), np.array(joints[f"hand_{sd}"])
        hand |= ((skin - W) @ unit(W - E) > -0.03) & (np.linalg.norm(skin - W, axis=1) < 0.25) & (skin_a[:, 0] * sg > 0.25)
    for s in solids.values():                                      # where the body has come out through the cloth
        t, _ = s.ray(skin + N * 0.0005, -N, 0.012)
        rim = np.unique(np.concatenate([np.r_[L] for L in boundary_loops(s.T)] or [np.arange(0)]).astype(int))
        out_ = (t >= 0) & ~hand & ((cKDTree(s.P[rim]).query(skin)[0] > 0.045) if len(rim) else True)
        hid[np.unique(skin_t[out_[skin_t].any(1)])] = True
    near = cKDTree(w.P).query(skin_a)[1]                           # inside a sleeve or a leg there is no skin to see at all
    for n in names:
        for sd, sg in (("l", 1), ("r", -1)):
            hem = [v for k, v in G[n].edges.items() if k.startswith(f"sleeve_{sd}") and k.endswith(":hem")] + [v for k, v in G[n].edges.items() if k.startswith(f"cuff_{sd}")]
            if hem and n not in bare:
                E, W = np.array(joints[f"lowerarm_{sd}"]), np.array(joints[f"hand_{sd}"])
                d_ = unit(W - E)
                t1 = np.percentile((G[n].P0[np.unique(np.concatenate(hem))] - W) @ d_, 10)
                if t1 < -np.linalg.norm(W - E) * 0.75:             # a short sleeve: the whole forearm is seen, and what the cloth covers is known from the rays
                    continue
                hid |= (w.arm[near] > 0.6) & (skin_a[:, 0] * sg > 0) & (((skin - W) @ d_ < t1 - 0.045) | (np.linalg.norm(skin - E, axis=1) < 0.09))
        if how[n]["key"] == "trousers":
            hid |= (w.arm[near] < 0.4) & (skin_a[:, 2] > 0.21) & (skin_a[:, 2] < G[n].info["top"] - 0.02)
    for o in on_feet:                                              # a foot is inside its shoe whatever the rays say
        _, _, h_, ok = o.closest(skin, 0.3)
        hid |= ok & (h_ < 0.004) & (skin[:, 2] < o.P[:, 2].max() - 0.025)
    # what can be looked at between the pieces as they are now, parts of them left out, is shown again: collarbones beside a neckline
    chest = np.array(joints["neck_01"])
    ask = np.flatnonzero(hid & (np.linalg.norm(skin - chest, axis=1) < 0.30) & (w.arm[near] < 0.5))
    if len(ask):
        whole_ = Solid(np.vstack([p["P"] for p in parts]).astype(float), np.vstack([p["T"] + o for p, o in zip(parts, np.cumsum([0] + [len(p["P"]) for p in parts]))]))
        n_ = N[ask]
        e1 = unit(np.cross(n_, [0.31, 0.17, 0.93]))
        e2 = np.cross(n_, e1)
        seen_ = np.zeros(len(ask), bool)
        for tilt, turns in ((0, 1), (28, 6), (52, 8)):
            for q in np.linspace(0, 2 * np.pi, turns, endpoint=False):
                r_ = n_ * np.cos(np.radians(tilt)) + (e1 * np.cos(q) + e2 * np.sin(q)) * np.sin(np.radians(tilt))
                t, _ = whole_.ray(skin[ask] - n_ * 0.003, r_, 0.60)
                seen_ |= t < 0
        show = ask[seen_]
        if len(show):
            back_ = np.flatnonzero(hid & (cKDTree(skin[show]).query(skin)[0] < 0.012))
            hid[back_] = False
            log(f"  skin: {len(show)} points near the neckline could be looked at between the pieces, {len(back_)} shown again")
    hid |= in_sock
    came = came_through(skin, N, hid | hand, parts, solids)          # and looked at from outside, cloth comes first everywhere
    if came.any():
        hid[np.unique(skin_t[came[skin_t].any(1)])] = True
        log(f"  skin: {int(came.sum())} points lay on the outside of the cloth and are hidden, the highest at {skin[came][skin[came][:, 2].argmax()].round(3).tolist()}; left: {int(came_through(skin, N, hid | hand, parts, solids).sum())}")
    log(f"  skin: {int(hid.sum())} of {len(hid)} points hidden")
    path = os.path.join(folder, f"{cid}-{name or pose}-parts.npz")
    arr = {"hidden": hid, "skin": skin.astype(np.float32), "skin_T": skin_t.astype(np.int32), "index": json.dumps([{k: p[k] for k in ("name", "key", "kind")} for p in parts])}
    for i, p in enumerate(parts):
        for k in ("P", "T", "uv", "seam", "edge", "trim"):
            arr[f"{i}_{k}"] = p[k]
    for k, v in hide.items():
        arr[f"hide_{k}"] = v
    np.savez_compressed(path, **arr)
    log(f"  {path}")
    return parts


if __name__ == "__main__":
    import sys

    from patterns.wardrobe import WEARS
    cid, pose, *names = sys.argv[1:]
    called_ = names.pop(names.index("--as") + 1) if "--as" in names else None
    names = [n for n in names if n != "--as"]
    outfit(cid, pose, names or WEARS.get(cid, []), called_)
