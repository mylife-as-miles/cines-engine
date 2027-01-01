"""Tools of the shape part: they change the outline of things that are already built. Metres, z up.

An object made of many parts (bricks, slabs, boards) is one mesh of separate islands; Edit takes it apart by island, so that a
single brick can be cut, and puts it back under the same name with its materials and its random numbers a part.
"""
import math
import sys
import zlib

import bpy
import numpy as np


def rng(*names):
    """Random numbers that are the same every time for a place and a name."""
    return np.random.RandomState(zlib.crc32("/".join(str(n) for n in names).encode()) & 0x7FFFFFFF)


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


class Noise3:
    """Smooth value noise in space, about -1 .. 1."""
    def __init__(self, seed=0, n=32):
        self.g, self.n = np.random.RandomState(seed).uniform(-1, 1, (n, n, n)), n

    def at(self, P, scale=1.0):
        P = np.asarray(P, float) * scale
        i = np.floor(P).astype(int)
        f = P - i
        f = f * f * (3 - 2 * f)
        o = 0.0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                    o = o + w * self.g[(i[..., 0] + a) % self.n, (i[..., 1] + b) % self.n, (i[..., 2] + c) % self.n]
        return o

    def sum(self, P, scale, octaves=3, gain=0.5):
        return sum(gain ** k * self.at(np.asarray(P) + 7.7 * k, scale * 2 ** k) for k in range(octaves))


N3 = Noise3(5)


# ---------------------------------------------------------------- cameras
class Eyes:
    """Where the cameras of this picture stand: how far a point is, and how many pixels (at 1920) a millimetre there takes."""
    def __init__(self, stage, cam=None, default=()):
        C = sys.modules[stage].CAMERAS
        names = [n for n in (cam or "").split(",") if n in C] or [n for n in default if n in C] or list(C)
        self.names, self.c = names, [C[n] for n in names]

    def _each(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        for c in self.c:
            loc = np.array(c["loc"], float)
            d = np.array(c["aim"], float) - loc
            d /= np.linalg.norm(d)
            r = np.cross(d, (0.0, 0.0, 1.0))
            r /= max(np.linalg.norm(r), 1e-9)
            u = np.cross(r, d)
            q, hw = P - loc, 18.0 / c.get("lens", 35)
            z = q @ d
            zz = np.maximum(z, 0.02)
            x, y = (q @ r) / zz / hw, ((q @ u) / zz - c.get("shift_y", 0.0) * 2 * hw) / (hw * 9 / 16)
            yield z, (z > 0.02) & (np.abs(x) < 1.08) & (np.abs(y) < 1.12), 0.96 / hw / zz

    def screen(self, P):
        """Where points lie in the first camera's picture, 0..1 from its top left corner (nan behind it)."""
        c, P = self.c[0], np.atleast_2d(np.asarray(P, float)) - np.array(self.c[0]["loc"], float)
        d = np.array(c["aim"], float) - np.array(c["loc"], float)
        d /= np.linalg.norm(d)
        r = np.cross(d, (0.0, 0.0, 1.0))
        r /= np.linalg.norm(r)
        z = np.where(P @ d > 0.02, P @ d, np.nan)
        hw = 18.0 / c.get("lens", 35)
        return np.stack([0.5 + P @ r / z / hw / 2, 0.5 - (P @ np.cross(r, d) / z / hw / 2 - c.get("shift_y", 0.0)) * 16 / 9], 1)

    def scale(self, P):
        """Pixels a millimetre (at 1920 wide) in the closest view; 0 where no camera looks."""
        return np.max([np.where(k, s, 0.0) for _, k, s in self._each(P)], axis=0)


# ---------------------------------------------------------------- reading and writing meshes
def world(ob):
    return np.array(ob.matrix_world, float)


def points(ob):
    V = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", V)
    return V.reshape(-1, 3).astype(float)


def put(ob, V):
    ob.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    ob.data.update()


def objects(*stems):
    """Mesh objects by name, with or without Blender's number behind it."""
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] in stems]


KIND = {"FLOAT": ("value", 1), "FLOAT_VECTOR": ("vector", 3), "FLOAT_COLOR": ("color", 4)}


def build(name, V, L, S, mi, mats, attrs=None, uv=None, sharp=35, sharp_edges=None):
    """A mesh from flat arrays: loops L, where each face starts S, its material mi."""
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    me.loops.add(len(L))
    me.loops.foreach_set("vertex_index", np.asarray(L, np.int32))
    me.polygons.add(len(S))
    me.polygons.foreach_set("loop_start", np.asarray(S, np.int32))
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    me.update(calc_edges=True)
    for k, (kind, a) in (attrs or {}).items():
        at = me.attributes.new(k, kind, "POINT")
        at.data.foreach_set(KIND[kind][0], np.asarray(a, np.float32).ravel())
    if uv is not None:
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    me.shade_smooth()
    if sharp is not None:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    return me


class Edit:
    """An object's mesh taken apart into its islands."""
    def __init__(self, ob):
        self.ob, me = ob, ob.data
        self.V = points(ob)
        n, m = len(me.loops), len(me.polygons)
        self.L, self.S, self.mi = np.empty(n, np.int32), np.empty(m, np.int32), np.empty(m, np.int32)
        me.loops.foreach_get("vertex_index", self.L)
        me.polygons.foreach_get("loop_start", self.S)
        me.polygons.foreach_get("material_index", self.mi)
        self.T = np.diff(np.append(self.S, n))
        self.A = {}
        for a in me.attributes:
            if a.domain == "POINT" and a.data_type in KIND and a.name != "position":
                f, w = KIND[a.data_type]
                d = np.empty(len(self.V) * w, np.float32)
                a.data.foreach_get(f, d)
                self.A[a.name] = (a.data_type, d.reshape(-1, w))
        self.uv = None
        if me.uv_layers:
            self.uv = np.empty(n * 2, np.float32)
            me.uv_layers[0].data.foreach_get("uv", self.uv)
            self.uv = self.uv.reshape(-1, 2)
        lab = np.arange(len(self.V))
        while True:                                                                        # every face pulls its points to the lowest number among them
            low = np.minimum.reduceat(lab[self.L], self.S)
            new = lab.copy()
            np.minimum.at(new, self.L, np.repeat(low, self.T))
            new = new[new]
            if (new == lab).all():
                break
            lab = new
        u, self.isl, self.count = np.unique(lab, return_inverse=True, return_counts=True)
        self.order = np.argsort(self.isl, kind="stable")
        self.at = np.concatenate([[0], np.cumsum(self.count)])
        self.mat = np.zeros(len(u), int)
        self.mat[self.isl[self.L[self.S]]] = self.mi
        self.gone, self.new = np.zeros(len(u), bool), []

    def ids(self, i):
        return self.order[self.at[i]:self.at[i + 1]]

    def of(self, count, mats=None):
        """Numbers of the islands with this many points (and of these material slots)."""
        k = self.count == count
        if mats is not None:
            k &= np.isin(self.mat, mats)
        return np.where(k)[0]

    def stack(self, which, count):
        """Points of these islands as (n, count, 3) and the numbers of the points."""
        q = self.order[self.at[which][:, None] + np.arange(count)]
        return self.V[q], q

    def add(self, V, Q, m=0, like=None, rnd=None):
        """A new piece of quads; its random numbers come from island `like`, or are given."""
        self.new.append((np.asarray(V, float), np.asarray(Q), m, None if like is None else int(self.ids(like)[0]), rnd))

    def done(self, sharp=35):
        keep = ~self.gone[self.isl]
        kf = keep[self.L[self.S]]
        kl = np.repeat(kf, self.T)
        k = np.cumsum(keep) - 1
        V, L, T, mi = [self.V[keep]], [k[self.L[kl]]], [self.T[kf]], [self.mi[kf]]
        A = {a: [d[keep]] for a, (_, d) in self.A.items()}
        n, loops = int(keep.sum()), 0
        for v, q, m, like, rnd in self.new:
            V.append(v)
            L.append(q.ravel() + n)
            T.append(np.full(len(q), 4))
            mi.append(np.full(len(q), m))
            for a, (kind, d) in self.A.items():
                row = np.full(d.shape[1], 0.5, np.float32) if like is None else d[like]
                if a == "rnd" and rnd is not None:
                    row = np.asarray(rnd, np.float32)
                A[a].append(np.broadcast_to(row, (len(v), d.shape[1])))
            n += len(v)
            loops += q.size
        uv = None if self.uv is None else np.concatenate([self.uv[kl], np.zeros((loops, 2), np.float32)])
        T = np.concatenate(T)
        old = self.ob.data
        me = build(old.name, np.concatenate(V), np.concatenate(L), np.concatenate([[0], np.cumsum(T)[:-1]]), np.concatenate(mi),
                   list(old.materials), {a: (self.A[a][0], np.concatenate(q)) for a, q in A.items()}, uv, sharp)
        self.ob.data = me
        name = old.name
        if not old.users:
            bpy.data.meshes.remove(old)
            me.name = name
        return self.ob


# ---------------------------------------------------------------- reading parts back
_C = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)


def boxes_back(P):
    """Centres (n,3), half sizes (n,3) and axes (n,3,3: columns) of chamfered boxes of 24 points (point 3 * corner + axis)."""
    P = P.reshape(len(P), 8, 3, 3)
    c = P.mean((1, 2))
    H, R = np.zeros((len(P), 3)), np.zeros((len(P), 3, 3))
    for a in range(3):
        d = P[:, _C[:, a] > 0, a].mean(1) - P[:, _C[:, a] < 0, a].mean(1)
        n = np.linalg.norm(d, axis=1)
        H[:, a], R[:, :, a] = n / 2, d / np.maximum(n[:, None], 1e-9)
    return c, H, R


def slabs_back(P):
    """The four top corners of slabs of 12 points, and their thickness."""
    top = P[:, 4:8].copy()
    top[:, :, 2] = P[:, 0:4, 2]
    return top, (P[:, 0:4, 2] - P[:, 8:12, 2]).mean(1)


# ---------------------------------------------------------------- one stone, fine enough to be broken
def ticks(h, r, fine, band, coarse):
    """Places of grid lines from -h to h: three round an edge of radius r, close together within `band` of it, wide apart between."""
    r = min(r, h * 0.45)
    e = [0.0, 0.3 * r, r]
    band = min(band, h)
    e += list(np.linspace(r, band, max(1, int(round((band - r) / fine))) + 1)[1:]) if band > r + 1e-6 else []
    e = np.array(e)
    mid = 2 * (h - e[-1])
    m = np.linspace(-h + e[-1], h - e[-1], max(1, int(round(mid / coarse))) + 1)[1:-1] if mid > 1e-6 else []
    t = np.concatenate([-h + e, m, (h - e)[::-1]])
    return t[np.concatenate([[True], np.diff(t) > 1e-7])]


def block(H, r=0.003, fine=0.006, band=None, coarse=0.03, cuts=(), rough=0.0, seed=0, more=()):
    """A box with rounded edges as one welded skin of quads, round its middle. cuts: see `flake` and `bite`. rough: how far its
    skin wanders. more: [(axis, middle, half width), ...], places along a long side that need fine lines too."""
    H = np.asarray(H, float)
    X = [ticks(h, r, fine, h if band is None else min(band, h), coarse) for h in H]
    for a, c, w in more:
        x = np.linspace(c - w, c + w, max(3, int(round(2 * w / fine)) + 1))
        x = np.concatenate([X[a][(X[a] < c - w) | (X[a] > c + w)], x[(x > -H[a] + r) & (x < H[a] - r)]])
        e = np.array([-H[a], -H[a] + min(r, H[a] * 0.45), H[a] - min(r, H[a] * 0.45), H[a]])
        x = np.unique(np.round(np.concatenate([x, e]), 6))
        X[a] = x[np.concatenate([[True], np.diff(x) > 1e-5])]
    n = [len(x) for x in X]
    I, Q, k = [], [], 0
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        i, j = np.meshgrid(np.arange(n[b]), np.arange(n[c]), indexing="ij")
        q = (np.arange(n[b] * n[c]).reshape(n[b], n[c]))
        q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4)
        for s in (0, n[a] - 1):
            t = np.zeros((i.size, 3), int)
            t[:, a], t[:, b], t[:, c] = s, i.ravel(), j.ravel()
            I.append(t)
            Q.append((q if s else q[:, ::-1]) + k)
            k += i.size
    I, Q = np.concatenate(I), np.concatenate(Q)
    code = (I[:, 0] * n[1] + I[:, 1]) * n[2] + I[:, 2]
    _, first, inv = np.unique(code, return_index=True, return_inverse=True)
    I, Q = I[first], inv.ravel()[Q]
    P = np.stack([X[a][I[:, a]] for a in range(3)], 1)
    rr = np.minimum(r, H * 0.45)
    core = np.clip(P, -(H - rr), H - rr)
    d = (P - core) / rr
    P = core + rr * d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1.0)
    if rough:
        nn = P / H
        nn = np.sign(nn) * np.abs(nn) ** 6
        P = P + nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9) * (N3.sum(P + seed * 1.37, 28.0, 3) * rough)[:, None]
    for cut in cuts:
        P = cut(P)
    return P, Q


def flake(c, n, rough=0.0012, seed=0, scale=90.0):
    """Break off all that lies beyond a rough plane through c with outward normal n."""
    c, n = np.asarray(c, float), np.asarray(n, float)
    n = n / np.linalg.norm(n)

    def cut(P):
        s = (P - c) @ n + N3.sum(P + seed * 3.1, scale, 2) * rough
        return P - n * np.maximum(s, 0)[:, None]
    return cut


def bite(c, rad, rough=0.10, seed=0, scale=70.0):
    """Scoop out a shell-shaped hollow: an ellipsoid with its middle c just outside the stone."""
    c, rad = np.asarray(c, float), np.broadcast_to(np.asarray(rad, float), 3)

    def cut(P):
        q = (P - c) / rad
        l = np.maximum(np.linalg.norm(q, axis=1), 1e-6)
        t = 1.0 + N3.sum(P + seed * 2.3, scale, 2) * rough
        return np.where((l < t)[:, None], c + rad * q / l[:, None] * t[:, None], P)
    return cut


def onto_box(P, Q, c, R):
    return P @ R.T + c, (Q if np.linalg.det(R) > 0 else Q[:, ::-1])


def onto_quad(P, H, top):
    """Lay a block of half size H under the four corners of its top: x runs 0 -> 1, y runs 0 -> 3."""
    u, v = (P[:, 0] / H[0] + 1) / 2, (P[:, 1] / H[1] + 1) / 2
    w = np.stack([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v], 1)
    V = w @ top
    V[:, 2] += P[:, 2] - H[2]
    return V


# ---------------------------------------------------------------- damage that bricks and stones really have
def worn(H, rs, k=1.0):
    """Cuts for one brick or coping: now and then a corner gone, an arris flaked, a face burst by frost. k: how much.
    Returns the cuts and the places along the long side that need fine lines (for `block`)."""
    H = np.asarray(H, float)
    out, more, seed = [], [], int(rs.randint(1000))
    for _ in range(1 + (rs.uniform() < 0.35)):
        s = rs.choice((-1.0, 1.0), 3)
        d = rs.uniform(0.010, 0.028) * k                                                   # how much of the corner is missing along each edge
        n = s / np.array((rs.uniform(0.7, 1.6), rs.uniform(0.7, 1.4), rs.uniform(0.7, 1.4)))
        n /= np.linalg.norm(n)
        out.append(flake(s * H - n * d * 0.62, n, 0.0016, seed))
    if rs.uniform() < 0.6:                                                                 # a shell off one long edge
        s = rs.choice((-1.0, 1.0), 2)
        a = rs.uniform(0.018, 0.045) * k
        c = np.array((rs.uniform(-0.7, 0.7) * H[0], s[0] * (H[1] + 0.35 * a * 0.4), s[1] * (H[2] + 0.35 * a * 0.4)))
        out.append(bite(c, (a, a * 0.55, a * 0.55), 0.10, seed + 1))
        more.append((0, c[0], a * 1.2))
    return out, more


def board(H, rs, r=0.003, fine=0.003, knocks=2, size=(0.004, 0.012), where=None, rough=0.0003, seed=0, sides=None, long_=None):
    """A painted board with rounded arrises and a few knocks along them. where: (from, to) along its length, 0..1, for the
    knocks; sides: the signs of the arrises that can be hit, [(a, b), ...] for the two axes across."""
    H = np.asarray(H, float)
    a = int(np.argmax(H)) if long_ is None else long_
    b, c = [q for q in range(3) if q != a]
    cuts, more = [], []
    for j in range(knocks):
        s = (sides or [(-1, -1), (-1, 1), (1, -1), (1, 1)])[rs.randint(len(sides) if sides else 4)]
        d = rs.uniform(*size)
        lo, hi = where or (0.03, 0.97)
        q = np.zeros(3)
        q[a], q[b], q[c] = (2 * rs.uniform(lo, hi) - 1) * H[a], s[0] * H[b], s[1] * H[c]
        rad = np.full(3, d * 0.55)
        rad[a] = d * rs.uniform(1.0, 2.6)
        rad = np.minimum(rad, (9.0 if a == 0 else 1.0, 9.0 if a == 1 else 1.0, 9.0 if a == 2 else 1.0))
        cuts.append(bite(q + np.sign(q) * (np.arange(3) != a) * rad * 0.35, rad, 0.20, seed + j, 260.0))
        more.append((a, q[a], rad[a] * 1.3))
    return block(H, r, fine, max(r * 2.2, 0.010), 0.045, cuts, rough, seed, more)


# ---------------------------------------------------------------- small built things
def screw(c, n, up, r=0.0035, turn=0.4):
    """A countersunk screw head seen from outside, and its slot: two pieces (points, quads) at c, facing n."""
    c, n, up = (np.asarray(q, float) for q in (c, n, up))
    u = np.cross(up, n)
    M = np.stack([u * math.cos(turn) + up * math.sin(turn), -u * math.sin(turn) + up * math.cos(turn), n], 1)
    a = np.linspace(0, 2 * math.pi, 16, endpoint=False)
    rings = np.array([(1.0, -0.0006), (1.0, 0.0002), (0.86, 0.0005), (0.02, 0.00075)])
    V = np.stack([np.outer(rings[:, 0], np.cos(a)) * r, np.outer(rings[:, 0], np.sin(a)) * r, np.repeat(rings[:, 1:], 16, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(3), np.arange(16), indexing="ij")
    jn = (j + 1) % 16
    Q = np.stack([i * 16 + j, i * 16 + jn, (i + 1) * 16 + jn, (i + 1) * 16 + j], -1).reshape(-1, 4)
    S, SQ = block((r * 0.78, r * 0.13, 0.0003), 0.0001, 1.0)
    return (V @ M.T + c, Q), (S @ M.T + c + n * 0.0006, SQ)


def tubes(name, lines, r, mats, mi=0, sides=6, attrs=None):
    """Round strings along point lists; r one number or one a point. Returns arrays for `build`."""
    V, Q, n = [], [], 0
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    for k, P in enumerate(lines):
        P = np.asarray(P, float)
        t = np.gradient(P, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        ref = np.array((0.0, 0.0, 1.0)) if abs(t[:, 2]).mean() < 0.8 else np.array((1.0, 0.0, 0.0))
        s = np.cross(t, ref)
        s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
        b = np.cross(t, s)
        rr = np.broadcast_to(np.asarray(r[k] if isinstance(r, list) else r, float), len(P))
        V.append((P[:, None] + rr[:, None, None] * (np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * b[:, None])).reshape(-1, 3))
        i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(sides), indexing="ij")
        jn = (j + 1) % sides
        Q.append(np.stack([i * sides + j, i * sides + jn, (i + 1) * sides + jn, (i + 1) * sides + j], -1).reshape(-1, 4) + n)
        n += len(P) * sides
    return np.concatenate(V), np.concatenate(Q)


def new_object(name, V, Q, mats, mi=0, attrs=None, sharp=35, like=None, tris=None, flat_uv=False):
    """A new object of quads (and triangles); `like`: it lies on this one and shares its lamps and its state. flat_uv: its
    pattern lies on the floor, metres east and north."""
    parts = [np.asarray(Q)] + ([np.asarray(tris)] if tris is not None else [])
    L = np.concatenate([p.ravel() for p in parts])
    T = np.concatenate([np.full(len(p), p.shape[1]) for p in parts])
    me = build(name, V, L, np.concatenate([[0], np.cumsum(T)[:-1]]), np.broadcast_to(np.asarray(mi), len(T)), mats, attrs, np.asarray(V)[L][:, :2] if flat_uv else None, sharp)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if like is not None:
        belongs(ob, like)
    return ob


def belongs(ob, like):
    """ob is a piece of `like`: the same state, the same plane, hidden when it is hidden, lit by the same lamps."""
    for k in ("only", "plane"):
        if k in like:
            ob[k] = like[k]
    ob["on"] = like.name
    ob.hide_render = like.hide_render
    for lamp in bpy.data.objects:
        link = getattr(lamp, "light_linking", None)
        col = link.receiver_collection if link else None
        if col is not None and like.name in col.objects and ob.name not in col.objects:
            col.objects.link(ob)


def leaves(P, T, N, size, rs):
    """Folded leaves that start at P and grow along T with their faces to N: points, triangles, the `edge` and `rnd` their
    material reads (seven points a leaf)."""
    n = len(P)
    T = T / np.linalg.norm(T, axis=1, keepdims=True)
    N = N - (N * T).sum(1, keepdims=True) * T
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    b = np.cross(N, T)
    L = np.broadcast_to(size, n)[:, None] * rs.uniform(0.8, 1.2, (n, 1))
    W, f, c = L * 0.24, L * rs.uniform(0.03, 0.09, (n, 1)), rs.uniform(-0.22, 0.02, (n, 1)) * L
    V = np.stack([P, P + T * L * 0.28 + b * W * 0.9 + N * f, P + T * L * 0.68 + b * W * 0.8 + N * (f + c * 0.5), P + T * L + N * c,
                  P + T * L * 0.68 - b * W * 0.8 + N * (f + c * 0.5), P + T * L * 0.28 - b * W * 0.9 + N * f, P + T * L * 0.5 + N * c * 0.3], 1)
    F = np.array([(0, 1, 6), (1, 2, 6), (2, 3, 6), (6, 3, 4), (6, 4, 5), (0, 6, 5)])
    return (V.reshape(-1, 3), (F[None] + (np.arange(n) * 7)[:, None, None]).reshape(-1, 3),
            np.tile((0.6, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0), n), np.repeat(rs.uniform(0, 1, (n, 4)), 7, 0))


def clear(p, r, ignore=(), high=0.05):
    """Nothing stands within r of the place p on a table or a floor (boxes round the objects, `ignore`: stems that do not count)."""
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.split(".")[0].startswith(tuple(ignore)) or o.hide_render:
            continue
        M, B = world(o), np.array(o.bound_box)
        B = B @ M[:3, :3].T + M[:3, 3]
        a, b = B.min(0), B.max(0)
        if b[2] > p[2] + 0.002 and a[2] < p[2] + high and a[0] - r < p[0] < b[0] + r and a[1] - r < p[1] < b[1] + r and (b - a)[:2].max() < 1.2:
            return False
    return True


def grid(n, m, flip=False):
    """Quads over n rows of m points."""
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    q = np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], -1).reshape(-1, 4)
    return q[:, ::-1] if flip else q


def thread(p, d, length, rs, step=0.0012, curl=60.0, z=None):
    """A loose end of yarn that lies down where it leaves the cloth: it starts at p along d and curls as it likes."""
    P, a = [np.asarray(p, float)], math.atan2(d[1], d[0])
    k, n = rs.uniform(-curl, curl), max(4, int(length / step))
    for i in range(n):
        k = 0.86 * k + rs.normal(0, curl * 0.55)
        a += k * step
        q = P[-1] + np.array((math.cos(a), math.sin(a), 0.0)) * step
        if z is not None:
            q[2] += (z - q[2]) * 0.35
        P.append(q)
    return np.array(P)


def seen_arrises(c, H, R, a, eyes):
    """Signs (for the two axes across) of those long edges of a box that turn to a camera."""
    b, d = [q for q in range(3) if q != a]
    out = []
    for s in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        p = c + R[:, b] * s[0] * H[b] + R[:, d] * s[1] * H[d]
        q = p + np.linspace(-0.9, 0.9, 7)[:, None] * H[a] * R[:, a]
        ok = eyes.scale(q) > 0
        for e in eyes.c:
            w = np.asarray(e["loc"], float) - p
            if ok.any() and (w @ R[:, b] * s[0] > 0 or w @ R[:, d] * s[1] > 0):
                out.append(s)
                break
    return out


def reboard(ob, rs, eyes, r, knocks, size=(0.003, 0.008), where=None, axis=None, rough=0.0003, least=0.25, ends=False):
    """A plain box made by a builder (eight points and a bevel), once more with a few knocks along the edges one sees. It keeps
    its name, its place and its size. ends: the short edges get their share too."""
    me = ob.data
    if len(me.vertices) != 8 or me.uv_layers:
        return False
    V, M = points(ob), world(ob)
    H, mid = (V.max(0) - V.min(0)) / 2, (V.max(0) + V.min(0)) / 2
    R = M[:3, :3]
    c = R @ mid + M[:3, 3]
    a = int(np.argmax(H)) if axis is None else axis
    s = eyes.scale(c + np.linspace(-0.95, 0.95, 9)[:, None] * H[a] * R[:, a]).max()
    sides = seen_arrises(c, H, R, a, eyes)
    if s < least or not sides or min(H) < 0.002:
        return False
    fine = float(np.clip(1.6 / s / 1000, 0.0011, 0.004))
    cuts, more = [], []
    for k in range(2 if ends else 1):
        q = a if k == 0 else int(np.argsort(H)[1])
        sd = sides if k == 0 else seen_arrises(c, H, R, q, eyes)
        if not sd:
            continue
        b, d = [i for i in range(3) if i != q]
        for j in range(knocks if k == 0 else max(1, knocks // 3)):
            g, w = sd[rs.randint(len(sd))], rs.uniform(*size)
            lo, hi = (where or (0.03, 0.97)) if k == 0 else (0.05, 0.95)
            p, rad = np.zeros(3), np.full(3, w * 0.55)
            p[q], p[b], p[d] = (2 * rs.uniform(lo, hi) - 1) * H[q], g[0] * H[b], g[1] * H[d]
            rad[q] = w * rs.uniform(1.0, 2.6)
            off = np.sign(p) * (np.arange(3) != q) * rad * 0.35
            cuts.append(bite(p + off, rad, 0.20, int(rs.randint(900)), 260.0))
            more.append((q, p[q], rad[q] * 1.3))
    P, Q = block(H, min(r, H.min() * 0.6), fine, max(r * 2.2, 0.010), 0.045, cuts, rough, int(rs.randint(900)), more)
    ob.data = build(me.name, P + mid, Q.ravel(), np.arange(len(Q)) * 4, np.zeros(len(Q), int), list(me.materials), None, None, 34)
    for m in [m for m in ob.modifiers if m.type in ("BEVEL", "WEIGHTED_NORMAL")]:
        ob.modifiers.remove(m)
    return True
