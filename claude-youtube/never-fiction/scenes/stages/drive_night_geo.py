"""Geometry for the three places of this lane (drive_night, shared_hall, plain_room): fast meshes from arrays, thousands of
small bevelled parts in one object (bricks, tiles, kerbs, planks), smooth sheets that can be cut along any outline and get a
rolled edge (car panels, glass, lamps), tubes, hair curves, and the small helpers.

Metres, z up. Parts carry "rnd" (four random numbers a part) that their materials read, so no two bricks, tiles or leaves are
alike. Nothing here knows about a scene.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

UP = np.array((0.0, 0.0, 1.0))


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def rotz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1.0)))


# ---------------------------------------------------------------- noise in numpy (for heights and masks)
class Noise:
    """Smooth value noise in two dimensions, and its sums over octaves (0..1)."""
    def __init__(self, seed=0, n=256):
        self.g, self.n = np.random.RandomState(seed).uniform(0, 1, (n, n)), n

    def at(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
        g, n = self.g, self.n
        a, b = g[xi % n, yi % n], g[(xi + 1) % n, yi % n]
        c, d = g[xi % n, (yi + 1) % n], g[(xi + 1) % n, (yi + 1) % n]
        return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

    def fbm(self, x, y, octaves=4, gain=0.5):
        s, k, t = 0.0, 1.0, 0.0
        for o in range(octaves):
            s = s + k * self.at(np.asarray(x) * 2 ** o + 17.3 * o, np.asarray(y) * 2 ** o + 9.1 * o)
            t += k
            k *= gain
        return s / t


# ---------------------------------------------------------------- meshes from arrays
def mesh(name, V, quads=None, tris=None, polys=None, mats=None, mi=None, attrs=None, uv=None, shade=False, normals=None, sharp=None):
    """quads (n,4), tris (n,3), polys: list of tuples. mi: one material index, or arrays in the order quads, tris, polys.
    attrs: {name: array of (nv,), (nv,3) or (nv,4)} on points. normals: (nv,3) custom normals."""
    V = np.asarray(V, np.float32).reshape(-1, 3)
    loops, starts, n0 = [], [], 0
    for F in (quads, tris):
        if F is not None and len(F):
            F = np.asarray(F, np.int32)
            loops.append(F.ravel())
            starts.append(np.arange(len(F), dtype=np.int32) * F.shape[1] + n0)
            n0 += F.size
    if polys:
        ln = np.array([len(f) for f in polys], np.int32)
        loops.append(np.fromiter((i for f in polys for i in f), np.int32, int(ln.sum())))
        starts.append(np.concatenate(([0], np.cumsum(ln)[:-1])).astype(np.int32) + n0)
    L, S = np.concatenate(loops), np.concatenate(starts).astype(np.int32)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(len(L))
    me.loops.foreach_set("vertex_index", L)
    me.polygons.add(len(S))
    me.polygons.foreach_set("loop_start", S)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if mi is not None:
        me.polygons.foreach_set("material_index", np.broadcast_to(np.asarray(mi, np.int32), len(S)).copy())
    me.update(calc_edges=True)
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        kind = "FLOAT" if a.ndim == 1 else {3: "FLOAT_VECTOR", 4: "FLOAT_COLOR"}[a.shape[1]]
        at = me.attributes.new(k, kind, "POINT")
        at.data.foreach_set({"FLOAT": "value", "FLOAT_VECTOR": "vector", "FLOAT_COLOR": "color"}[kind], a.ravel())
    if uv is not None:
        ul = me.uv_layers.new(name="UVMap")
        ul.data.foreach_set("uv", np.asarray(uv, np.float32)[L].ravel())
    me.shade_smooth()
    if sharp is None and not shade and normals is None:
        sharp = 35                                                                # faces are smooth unless told otherwise: without this every slab, brick and board is shaded like a cushion
    if sharp is not None:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    if normals is not None:
        n = np.asarray(normals, np.float32)
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        me.normals_split_custom_set_from_vertices(n)
    return me


def obj(name, me, loc=None, rot=None, parent=None):
    ob = link(bpy.data.objects.new(name, me))
    if loc is not None:
        ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    if parent is not None:
        ob.parent = parent
    return ob


_C = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)


def _box_faces():
    """Indices of the 24-point chamfered box: point 3 * corner + axis lies on the face across that axis."""
    idx = lambda s: int(np.where((_C == s).all(1))[0][0])
    Q, T = [], []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            r = []
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = np.zeros(3)
                v[a], v[b], v[c] = s, p, q
                r.append(3 * idx(v) + a)
            Q.append(r if s > 0 else r[::-1])
    for c in range(3):                                             # the twelve edges, along axis c, between faces a and b
        a, b = (c + 1) % 3, (c + 2) % 3
        for sa in (-1, 1):
            for sb in (-1, 1):
                v0, v1 = np.zeros(3), np.zeros(3)
                v0[a], v0[b], v0[c] = sa, sb, -1
                v1[a], v1[b], v1[c] = sa, sb, 1
                i, j = idx(v0), idx(v1)
                r = [3 * i + a, 3 * i + b, 3 * j + b, 3 * j + a]
                Q.append(r if sa * sb > 0 else r[::-1])
    for i, s in enumerate(_C):
        r = [3 * i, 3 * i + 1, 3 * i + 2]
        T.append(r if s.prod() > 0 else r[::-1])
    return np.array(Q), np.array(T)


_BQ, _BT = _box_faces()


class Parts:
    """Many small parts gathered into one object. Every part has four random numbers ("rnd") and a material slot."""
    def __init__(self, seed=0):
        self.rs = np.random.RandomState(seed)
        self.V, self.Q, self.T, self.R, self.mq, self.mt, self.n = [], [], [], [], [], [], 0
        self.UV = []

    def _add(self, V, Q, T, R, mq, mt, uv=None):
        self.V.append(V)
        self.UV.append(np.zeros((len(V), 2)) if uv is None else uv)
        if Q is not None and len(Q):
            self.Q.append(np.asarray(Q) + self.n)
            self.mq.append(np.broadcast_to(np.asarray(mq), len(Q)))
        if T is not None and len(T):
            self.T.append(np.asarray(T) + self.n)
            self.mt.append(np.broadcast_to(np.asarray(mt), len(T)))
        self.R.append(R)
        self.n += len(V)

    def boxes(self, C, H, m=0, c=0.003, R=None, rnd=None):
        """n chamfered boxes: centres C, half sizes H, rotations R (n,3,3) or one (3,3)."""
        C = np.atleast_2d(np.asarray(C, float))
        n = len(C)
        H = np.broadcast_to(np.atleast_2d(np.asarray(H, float)), (n, 3))
        ch = np.minimum(np.broadcast_to(np.asarray(c, float), n), H.min(1) * 0.49)
        P = np.repeat((_C[None] * H[:, None])[:, :, None, :], 3, axis=2)                       # n, 8, 3, 3
        cut = _C[None, :, None, :] * ch[:, None, None, None] * (1 - np.eye(3))[None, None]
        P = (P - cut).reshape(n, 24, 3)
        if R is not None:
            R = np.broadcast_to(np.asarray(R, float), (n, 3, 3))
            P = np.einsum("nij,nkj->nki", R, P)
        P = P + C[:, None]
        o = (np.arange(n) * 24)[:, None, None]
        rn = self.rs.uniform(0, 1, (n, 4)) if rnd is None else np.broadcast_to(np.asarray(rnd, float), (n, 4))
        m = np.broadcast_to(np.asarray(m), n)
        self._add(P.reshape(-1, 3), (_BQ[None] + o).reshape(-1, 4), (_BT[None] + o).reshape(-1, 3), np.repeat(rn, 24, 0),
                  np.repeat(m, len(_BQ)), np.repeat(m, len(_BT)))

    def box(self, a, b, m=0, c=0.003, fr=None, rnd=None):
        """One box from corner a to corner b, in a frame (see Frame) or in the world."""
        a, b = np.minimum(a, b), np.maximum(a, b)
        C, H = (a + b) / 2, (b - a) / 2
        if fr is None:
            self.boxes([C], [H], m, c, rnd=rnd)
        else:
            self.boxes([fr(*C)], [H], m, c, R=fr.M, rnd=rnd)

    def beam(self, p0, p1, w, h, m=0, c=0.002, up=UP, rnd=None):
        """A square stick from p0 to p1: w across, h along `up`."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        t = p1 - p0
        L = np.linalg.norm(t)
        t = t / L
        s = np.cross(up, t)
        s = s / np.linalg.norm(s)
        self.boxes([(p0 + p1) / 2], [(L / 2, w / 2, h / 2)], m, c, R=np.stack([t, s, np.cross(t, s)], 1), rnd=rnd)

    def rod(self, p0, p1, r0, r1=None, m=0, n=12, caps=True, rnd=None):
        r1 = r0 if r1 is None else r1
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        t = (p1 - p0) / np.linalg.norm(p1 - p0)
        s = np.cross(t, UP if abs(t[2]) < 0.9 else (1.0, 0, 0))
        s /= np.linalg.norm(s)
        q = np.cross(t, s)
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        ring = np.outer(np.cos(a), s) + np.outer(np.sin(a), q)
        V = [p0 + ring * r0, p1 + ring * r1]
        i = np.arange(n)
        j = (i + 1) % n
        Q = np.stack([i, j, n + j, n + i], 1)
        T = None
        if caps:
            V += [p0[None], p1[None]]
            T = np.concatenate([np.stack([j, i, np.full(n, 2 * n)], 1), np.stack([n + i, n + j, np.full(n, 2 * n + 1)], 1)])
        V = np.concatenate(V)
        rn = self.rs.uniform(0, 1, (1, 4)) if rnd is None else np.atleast_2d(rnd)
        self._add(V, Q, T, np.repeat(rn, len(V), 0), m, m)

    def sheet(self, V, Q, m=0, rnd=None, uv=None):
        V = np.asarray(V, float).reshape(-1, 3)
        rn = self.rs.uniform(0, 1, (1, 4)) if rnd is None else np.atleast_2d(rnd)
        self._add(V, np.asarray(Q), None, np.repeat(rn, len(V), 0) if len(rn) == 1 else rn, m, m, uv)

    def fan(self, ring, m=0, flip=False, tip=None):
        """Close a ring of points with a fan (to `tip`, or its middle)."""
        r = np.asarray(ring, float)
        k = len(r)
        i, j = np.arange(k), (np.arange(k) + 1) % k
        V = np.concatenate([r, (r.mean(0) if tip is None else np.asarray(tip, float))[None]])
        T = np.stack([j, i, np.full(k, k)] if flip else [i, j, np.full(k, k)], 1)
        self._add(V, None, T, np.repeat(self.rs.uniform(0, 1, (1, 4)), k + 1, 0), m, m)

    def loft(self, rings, m=0, caps=(True, True)):
        """A skin through closed rings of equal length."""
        k = len(rings[0])
        V = np.concatenate([np.asarray(r, float) for r in rings])
        i, j = np.meshgrid(np.arange(len(rings) - 1), np.arange(k), indexing="ij")
        jn = (j + 1) % k
        self.sheet(V, np.stack([i * k + j, i * k + jn, (i + 1) * k + jn, (i + 1) * k + j], -1).reshape(-1, 4), m)
        if caps[0]:
            self.fan(rings[0], m, True)
        if caps[1]:
            self.fan(rings[-1], m)

    def slabs(self, P, t, c=0.006, m=0, rnd=None):
        """n six-sided stones from the four corners of their tops (n, 4, 3), thickness t, worn upper edges of width c."""
        P = np.asarray(P, float).reshape(-1, 4, 3)
        n = len(P)
        ctr = P.mean(1, keepdims=True)
        d = ctr - P
        d = d / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)
        c = np.broadcast_to(np.asarray(c, float), n)[:, None, None]
        top = P + d * c * 1.4
        mid = P - np.array((0, 0, 1.0)) * c * 0.8
        low = P - np.array((0, 0, 1.0)) * t
        V = np.concatenate([top, mid, low], 1)                                # n, 12, 3
        Q = [(0, 1, 2, 3)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)] + [(8 + i, 8 + (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
        Q = (np.array(Q)[None] + (np.arange(n) * 12)[:, None, None]).reshape(-1, 4)
        rn = self.rs.uniform(0, 1, (n, 4)) if rnd is None else rnd
        self._add(V.reshape(-1, 3), Q, None, np.repeat(rn, 12, 0), m, m)

    def obj(self, name, mats, shade=False, sharp=30, parent=None, extra=None):
        V = np.concatenate(self.V)
        Q = np.concatenate(self.Q) if self.Q else None
        T = np.concatenate(self.T) if self.T else None
        mi = np.concatenate(self.mq + self.mt)
        at = {"rnd": np.concatenate(self.R)}
        if extra:
            at.update(extra(V))
        me = mesh(name, V, Q, T, mats=mats, mi=mi, attrs=at, uv=np.concatenate(self.UV), shade=shade, sharp=sharp if shade else None)
        return obj(name, me, parent=parent)


class Frame:
    """A frame on a wall: u along it, d out of it, z up, from the origin o. Called with (u, d, z)."""
    def __init__(self, o, u, d):
        self.o, self.u, self.d = np.array(o, float), np.array(u, float), np.array(d, float)
        self.M = np.stack([self.u, self.d, UP], 1)                  # columns: may be left-handed, boxes do not mind

    def __call__(self, u, d, z):
        return self.o + self.u * u + self.d * d + UP * z

    def pts(self, P):
        return self.o + np.asarray(P, float) @ self.M.T


# ---------------------------------------------------------------- grids, sheets, cutting
def grid_quads(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu if wrap else nu - 1), np.arange(nv - 1), indexing="ij")
    a, b = i * nv + j, ((i + 1) % nu) * nv + j
    return np.stack([a, b, b + 1, a + 1], -1).reshape(-1, 4)


class Sheet:
    """A surface as points, normals and faces with attributes: made from a grid, cut by signed distances, given rolled edges."""
    def __init__(self, V, N, F, A=None):
        self.V, self.N = np.asarray(V, float), np.asarray(N, float)
        self.F = [tuple(int(i) for i in f) for f in F] if not isinstance(F, np.ndarray) else F
        self.A = {k: np.asarray(a, float) for k, a in (A or {}).items()}
        self.edge = []                                              # boundary edges made by the last cut

    def copy(self):
        return Sheet(self.V.copy(), self.N.copy(), self.F if isinstance(self.F, np.ndarray) else list(self.F), {k: a.copy() for k, a in self.A.items()})

    def faces(self):
        return [tuple(f) for f in self.F.tolist()] if isinstance(self.F, np.ndarray) else self.F

    def cut(self, s, keep_inside=True):
        """Keep the part where the signed distance s (one value a point) is below 0 (inside) or above it. Faces across the
        line are cut at it exactly, and the new border is kept in .edge as directed edges (the kept face on their left)."""
        s = np.asarray(s, float) * (1.0 if keep_inside else -1.0)
        s = np.where(np.abs(s) < 1e-7, -1e-7, s)
        inside = s < 0
        new, VV, NN = {}, [], []
        AA = {k: [] for k in self.A}
        n0 = len(self.V)

        def cross(i, j):
            k = (i, j) if i < j else (j, i)
            if k not in new:
                i, j = k
                t = s[i] / (s[i] - s[j])
                new[k] = n0 + len(VV)
                VV.append(self.V[i] * (1 - t) + self.V[j] * t)
                NN.append(self.N[i] * (1 - t) + self.N[j] * t)
                for a in self.A:
                    AA[a].append(self.A[a][i] * (1 - t) + self.A[a][j] * t)
            return new[k]

        out, border = [], []
        F = self.faces()
        flags = [inside[list(f)] for f in F] if not isinstance(self.F, np.ndarray) else inside[self.F]
        for f, fl in zip(F, flags):
            if fl.all():
                out.append(f)
            elif fl.any():
                poly, ins = [], []
                m = len(f)
                for a in range(m):
                    i, j = f[a], f[(a + 1) % m]
                    if inside[i]:
                        poly.append(i)
                        ins.append(False)
                    if inside[i] != inside[j]:
                        poly.append(cross(i, j))
                        ins.append(True)
                if len(poly) >= 3:
                    out.append(tuple(poly))
                    for a in range(len(poly)):
                        b = (a + 1) % len(poly)
                        if ins[a] and ins[b]:
                            border.append((poly[a], poly[b]))
        V = np.concatenate([self.V, np.array(VV).reshape(-1, 3)])
        N = np.concatenate([self.N, np.array(NN).reshape(-1, 3)])
        A = {k: np.concatenate([a, np.array(AA[k]).reshape((-1,) + a.shape[1:])]) for k, a in self.A.items()}
        r = Sheet(V, N, out, A).compact(border)
        return r

    def compact(self, border=()):
        F = self.faces()
        used = np.zeros(len(self.V), bool)
        for f in F:
            used[list(f)] = True
        k = np.cumsum(used) - 1
        r = Sheet(self.V[used], self.N[used], [tuple(int(k[i]) for i in f) for f in F], {a: v[used] for a, v in self.A.items()})
        r.edge = [(int(k[a]), int(k[b])) for a, b in border if used[a] and used[b]]
        return r

    def loops(self, edges=None):
        """Chain directed border edges into loops: (list of point indices, closed)."""
        nxt = {}
        for a, b in (self.edge if edges is None else edges):
            nxt.setdefault(a, []).append(b)
        starts = set(nxt) - {b for v in nxt.values() for b in v}
        out = []
        for closed, pool in ((False, starts), (True, None)):
            while (pool if pool is not None else nxt):
                a = pool.pop() if pool is not None else next(iter(nxt))
                lp, cur = [a], a
                while cur in nxt:
                    b = nxt[cur].pop()
                    if not nxt[cur]:
                        del nxt[cur]
                    if b == a:
                        break
                    lp.append(b)
                    cur = b
                if len(lp) > 2:
                    out.append((lp, closed))
        return out

    def roll(self, profile, edges=None, mark=None, min_len=8):
        """Give the border a rolled edge: profile = [(out along the surface, down into it), ...] from the border on. Its points
        are added with their own normals, so the edge catches light like pressed steel. `mark`: {attribute: value} on it."""
        V, N = [self.V], [self.N]
        A = {k: [a] for k, a in self.A.items()}
        F = list(self.faces())
        n = len(self.V)
        pr = np.array([(0.0, 0.0)] + list(profile), float)
        d = np.gradient(pr, axis=0)
        for lp, closed in self.loops(edges):
            if len(lp) < min_len:
                continue
            P, Nn = self.V[lp], self.N[lp] / np.maximum(np.linalg.norm(self.N[lp], axis=1, keepdims=True), 1e-9)
            if closed:
                T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
            else:
                T = np.gradient(P, axis=0)
            T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
            O = np.cross(T, Nn)                                         # out of the kept side
            O /= np.maximum(np.linalg.norm(O, axis=1, keepdims=True), 1e-9)
            if closed and len(P) > 12:                                  # even out the little steps of the grid
                for _ in range(2):
                    O = (np.roll(O, 1, 0) + 2 * O + np.roll(O, -1, 0)) / 4
                O /= np.maximum(np.linalg.norm(O, axis=1, keepdims=True), 1e-9)
            m = len(lp)
            prev = np.array(lp)
            for k in range(1, len(pr)):
                o, h = pr[k]
                ang = math.atan2(d[k][1], max(d[k][0], 1e-9) if abs(d[k][0]) > 1e-9 else 1e-9)
                V.append(P + O * o - Nn * h)
                N.append(Nn * math.cos(ang) + O * math.sin(ang))
                for a in A:
                    v = self.A[a][lp]
                    A[a].append(np.full_like(v, mark[a]) if mark and a in mark else v)
                cur = n + np.arange(m)
                n += m
                for i in range(m if closed else m - 1):
                    j = (i + 1) % m
                    F.append((int(prev[j]), int(prev[i]), int(cur[i]), int(cur[j])))
                prev = cur
        r = Sheet(np.concatenate(V), np.concatenate(N), F, {k: np.concatenate(v) for k, v in A.items()})
        return r

    def pushed(self, d):
        """The same sheet moved along its normals."""
        r = self.copy()
        nn = r.N / np.maximum(np.linalg.norm(r.N, axis=1, keepdims=True), 1e-9)
        r.V = r.V + nn * np.asarray(d, float).reshape(-1, 1)
        return r

    def obj(self, name, mats, parent=None, mi=None):
        F = self.faces()
        q = [f for f in F if len(f) == 4]
        p = [f for f in F if len(f) != 4]
        me = mesh(name, self.V, np.array(q) if q else None, None, p or None, mats=mats, attrs=self.A, normals=self.N, mi=mi)
        return obj(name, me, parent=parent)


def grid_normals(P, wrap=False, flip=False):
    """Normals of a (nu, nv, 3) grid of points."""
    if wrap:
        du = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        du = np.gradient(P, axis=0)
    dv = np.gradient(P, axis=1)
    N = np.cross(du, dv)
    ln = np.linalg.norm(N, axis=2, keepdims=True)
    N = N / np.maximum(ln, 1e-12)
    bad = ln[..., 0] < 1e-10
    if bad.any():                                                   # where the grid closes to a point, take the next row's
        for j in range(P.shape[1]):
            for k in (1, -1, 2, -2):
                jj = j + k
                if 0 <= jj < P.shape[1]:
                    N[:, j][bad[:, j] & ~bad[:, jj]] = N[:, jj][bad[:, j] & ~bad[:, jj]]
                    bad[:, j] &= bad[:, jj]
    return -N if flip else N


# ---------------------------------------------------------------- outlines and their signed distances
def outline(pts, closed=True, step=0.004):
    """A polygon [(x, y, corner radius), ...] as a dense line with true arcs at its corners."""
    P = np.array([p[:2] for p in pts], float)
    R = [p[2] if len(p) > 2 else 0.0 for p in pts]
    n = len(P)
    out = []
    for i in range(n):
        p, a, b = P[i], P[(i - 1) % n], P[(i + 1) % n]
        if R[i] <= 0 or (not closed and i in (0, n - 1)):
            out.append(p[None])
            continue
        u, v = (a - p) / np.linalg.norm(a - p), (b - p) / np.linalg.norm(b - p)
        ang = math.acos(np.clip(u @ v, -1, 1))
        if ang > math.pi - 1e-3:
            out.append(p[None])
            continue
        t = min(R[i] / math.tan(ang / 2), 0.48 * np.linalg.norm(a - p), 0.48 * np.linalg.norm(b - p))
        r = t * math.tan(ang / 2)
        c = p + (u + v) / np.linalg.norm(u + v) * (r / math.sin(ang / 2))
        p0, p1 = p + u * t - c, p + v * t - c
        a0, da = math.atan2(p0[1], p0[0]), None
        a1 = math.atan2(p1[1], p1[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        k = max(3, int(abs(da) * r / step) + 1)
        th = a0 + np.linspace(0, 1, k) * da
        out.append(np.stack([c[0] + r * np.cos(th), c[1] + r * np.sin(th)], 1))
    return np.concatenate(out)


def spline(pts, n=12, closed=True):
    """A smooth closed line through points (centripetal Catmull-Rom)."""
    P = np.asarray(pts, float)
    m = len(P)
    out = []
    for i in range(m if closed else m - 1):
        p = [P[(i + k) % m] if closed else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2)]
        t = [0.0]
        for a, b in zip(p[:-1], p[1:]):
            t.append(t[-1] + max(np.linalg.norm(b - a), 1e-6) ** 0.5)
        x = np.linspace(t[1], t[2], n, endpoint=False)[:, None]
        A1 = (t[1] - x) / (t[1] - t[0]) * p[0] + (x - t[0]) / (t[1] - t[0]) * p[1]
        A2 = (t[2] - x) / (t[2] - t[1]) * p[1] + (x - t[1]) / (t[2] - t[1]) * p[2]
        A3 = (t[3] - x) / (t[3] - t[2]) * p[2] + (x - t[2]) / (t[3] - t[2]) * p[3]
        B1 = (t[2] - x) / (t[2] - t[0]) * A1 + (x - t[0]) / (t[2] - t[0]) * A2
        B2 = (t[3] - x) / (t[3] - t[1]) * A2 + (x - t[1]) / (t[3] - t[1]) * A3
        out.append((t[2] - x) / (t[2] - t[1]) * B1 + (x - t[1]) / (t[2] - t[1]) * B2)
    if not closed:
        out.append(P[-1:])
    return np.concatenate(out)


def sdf(X, Y, line):
    """Signed distance (negative inside) of points to a closed dense line."""
    X, Y = np.asarray(X, float).ravel(), np.asarray(Y, float).ravel()
    A, B = line, np.roll(line, -1, 0)
    best = np.full(len(X), 1e9)
    odd = np.zeros(len(X), bool)
    lo, hi = line.min(0) - 0.25, line.max(0) + 0.25
    near = (X > lo[0]) & (X < hi[0]) & (Y > lo[1]) & (Y < hi[1])
    x, y = X[near], Y[near]
    b, o = np.full(len(x), 1e9), np.zeros(len(x), bool)
    for (ax, ay), (bx, by) in zip(A, B):
        ex, ey = bx - ax, by - ay
        L = ex * ex + ey * ey
        if L < 1e-14:
            continue
        t = np.clip(((x - ax) * ex + (y - ay) * ey) / L, 0, 1)
        b = np.minimum(b, (x - ax - ex * t) ** 2 + (y - ay - ey * t) ** 2)
        c = (ay > y) != (by > y)
        if c.any():
            xi = ax + (y - ay) / (ey if abs(ey) > 1e-12 else 1e-12) * ex
            o ^= c & (x < xi)
    d = np.sqrt(b)
    best[near] = np.where(o, -d, d)
    best[~near] = 0.25
    return best


def line_dist(X, Y, line):
    """Signed side distance to an open line: positive on its left (used for strips and borders)."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    best, sg = np.full(X.shape, 1e9), np.ones(X.shape)
    for (ax, ay), (bx, by) in zip(line[:-1], line[1:]):
        ex, ey = bx - ax, by - ay
        L = ex * ex + ey * ey
        if L < 1e-14:
            continue
        t = np.clip(((X - ax) * ex + (Y - ay) * ey) / L, 0, 1)
        d = np.hypot(X - ax - ex * t, Y - ay - ey * t)
        c = ex * (Y - ay) - ey * (X - ax)
        k = d < best - 1e-9
        best = np.where(k, d, best)
        sg = np.where(k, np.sign(c) + (c == 0), sg)
    return best * sg


# ---------------------------------------------------------------- splines over control rows (for car bodies)
def bspline_rows(C, n, clamp=True):
    """Cubic B-spline across the first axis of C (rows, ..., 3), clamped at its ends: n samples each span. Returns the
    points and the row number (float) of each sample."""
    C = np.asarray(C, float)
    if clamp:
        C = np.concatenate([2 * C[:1] - C[1:2], C, 2 * C[-1:] - C[-2:-1]])
    K = len(C) - 3
    out, rows = [], []
    for k in range(K):
        t = np.linspace(0, 1, n, endpoint=(k == K - 1))
        for x in t:
            b = ((1 - x) ** 3 / 6, (3 * x ** 3 - 6 * x ** 2 + 4) / 6, (-3 * x ** 3 + 3 * x ** 2 + 3 * x + 1) / 6, x ** 3 / 6)
            out.append(sum(b[i] * C[k + i] for i in range(4)))
            rows.append(k + x)
    return np.stack(out), np.array(rows)


def pchip(xk, yk, x):
    """Monotone cubic through points: smooth and never wavy."""
    xk, yk = np.asarray(xk, float), np.asarray(yk, float)
    h = np.diff(xk)
    d = np.diff(yk) / h
    m = np.zeros_like(yk)
    for k in range(1, len(xk) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    m[0], m[-1] = d[0], d[-1]
    x = np.clip(np.asarray(x, float), xk[0], xk[-1])
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)
    t = (x - xk[i]) / h[i]
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * yk[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * yk[i + 1] + (t3 - t2) * h[i] * m[i + 1]


# ---------------------------------------------------------------- turned shapes, tubes, hair
def lathe(name, prof, m, n=48, loc=(0, 0, 0), axis="z", mi=None, parent=None, sharp=35, arc=None):
    """Turn a profile [(r, h), ...] about an axis; mi: material index for each span of the profile."""
    prof = np.asarray(prof, float)
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    k = len(prof)
    c, s = np.cos(a)[None], np.sin(a)[None]
    r, h = prof[:, :1], np.repeat(prof[:, 1:2], n, 1)
    V = {"z": np.stack([r * c, r * s, h], -1), "y": np.stack([r * s, h, r * c], -1), "x": np.stack([h, r * c, r * s], -1)}[axis].reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing="ij")
    jn = (j + 1) % n
    Q = np.stack([i * n + j, i * n + jn, (i + 1) * n + jn, (i + 1) * n + j], -1).reshape(-1, 4)
    me = mesh(name, V, Q, mats=m, mi=None if mi is None else np.repeat(np.asarray(mi), n), attrs={"rnd": np.full((len(V), 4), 0.5)}, shade=True, sharp=sharp)
    ob = obj(name, me, loc, parent=parent)
    return ob


def tube(name, pts, r, m, closed=False, res=3, taper=None, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, res
    cu.use_fill_caps = True
    lines = [pts] if not (isinstance(pts, list) and np.ndim(pts[0]) == 2) else pts
    for ln in lines:
        sp = cu.splines.new("POLY")
        sp.points.add(len(ln) - 1)
        co = np.ones((len(ln), 4))
        co[:, :3] = np.asarray(ln)
        sp.points.foreach_set("co", co.ravel())
        if taper is not None:
            sp.points.foreach_set("radius", np.asarray(taper, float))
        sp.use_cyclic_u = closed
    ob = link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    if parent is not None:
        ob.parent = parent
    return ob


def sag(a, b, drop, n=24):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n + 1)
    p = a + (b - a) * t[:, None]
    p[:, 2] -= drop * 4 * t * (1 - t)
    return p


def hair(name, sizes, P, R, m, rnd=None):
    """Hair curves: sizes (points a curve), P (all points), R (radius a point), rnd (one number a curve)."""
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([int(s) for s in sizes])
    hc.attributes["position"].data.foreach_set("vector", np.asarray(P, np.float32).ravel())
    at = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT")
    at.data.foreach_set("value", np.asarray(R, np.float32))
    if rnd is not None:
        at = hc.attributes.new("tone", "FLOAT", "CURVE")
        at.data.foreach_set("value", np.asarray(rnd, np.float32))
    hc.materials.append(m)
    return link(bpy.data.objects.new(name, hc))


# ---------------------------------------------------------------- lights
def area(name, loc, size, power, colour, toward, spread=180, camera=False, glossy=True):
    li = bpy.data.lights.new(name, "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", size[0], size[1]
    li.energy, li.color, li.spread = power, colour, math.radians(spread)
    ob = link(bpy.data.objects.new(name, li))
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(toward) - Vector(loc)).to_track_quat("-Z", "Y")
    ob.visible_camera, ob.visible_glossy = camera, glossy
    return ob


def spot(name, loc, power, colour, toward, cone=120, blend=0.5, r=0.05, camera=False):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color = power, colour
    li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(cone), blend, r
    ob = link(bpy.data.objects.new(name, li))
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(toward) - Vector(loc)).to_track_quat("-Z", "Y")
    ob.visible_camera = camera
    return ob


def point(name, loc, power, colour, r=0.05, camera=False):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = power, colour, r
    ob = link(bpy.data.objects.new(name, li))
    ob.location = loc
    ob.visible_camera = camera
    return ob


def only_on(light, objects, name):
    """The light falls on these objects alone."""
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for o in objects:
        if o.name not in col.objects:
            col.objects.link(o)
    light.light_linking.receiver_collection = col
    return col


def blocked_by(light, objects, name):
    """Only these objects cast a shadow in the light."""
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    for o in objects:
        if o.name not in col.objects:
            col.objects.link(o)
    light.light_linking.blocker_collection = col
    return col


def empty(name, loc=(0, 0, 0), parent=None):
    ob = link(bpy.data.objects.new(name, None))
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return ob


def look_matrix(loc, aim):
    return Matrix.Translation(loc) @ (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
