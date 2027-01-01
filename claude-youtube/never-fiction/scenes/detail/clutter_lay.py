"""How a small thing comes to rest: on what is under it, against what is beside it, through nothing.

    a = Around("student_room", lo, hi)            everything solid between two corners, as trees to shoot rays at
    a.put(thing, at=(x, y, z), rz=40, ...)        lays a rigid thing down where it is stable: as low as its middle can come with no point of it under the ground
    a.line(path, r, z)                            the way a cable, a cord, a band lies: it follows the ground and climbs over itself
    a.bits(name, n, at, far, sizes, material)     crumbs, grit: small grains, fewer away from where they fell, one mesh for each thing they lie on
    a.soft(P, z)                                  lets a sheet of points down on what is there
Everything laid is marked with what it lies on (o["on"]) and takes over when that is there at all (o["only"]): README, rules 11 and 13.
Angles and places come from random numbers seeded by place and name, so they are the same every time.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

DOWN = Vector((0, 0, -1))
SKIN = 0.00002                                                                     # a fiftieth of a millimetre of air, so that two faces are never the same face
LAID = []                                                                          # the roots of everything laid down
FIBRES = ("mat",)                                                                  # brushes of hair that are ground


def triangles(o, dg, lo=None, hi=None):
    """Corner points (n, 3) and triangles (k, 3) of an object as it is rendered, in the world; only what touches the box."""
    if o.type == "CURVES":
        return fibres(o)
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    if me is None or not len(me.polygons):
        return None
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    W = np.array(ev.matrix_world, float)
    V = V.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    me.calc_loop_triangles()
    T = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", T)
    T = T.reshape(-1, 3)
    ev.to_mesh_clear()
    if lo is not None:
        P = V[T]
        T = T[((P.max(1) >= lo) & (P.min(1) <= hi)).all(1)]
        if not len(T):
            return None
        used, T = np.unique(T, return_inverse=True)
        V, T = V[used], T.reshape(-1, 3)
    return V, T


def fibres(o, cell=0.003, sink=0.0012):
    """The top of a brush of hairs, a door mat, as a surface: what falls on it sinks in a little between the tips."""
    P = np.empty(len(o.data.attributes["position"].data) * 3, np.float32)
    o.data.attributes["position"].data.foreach_get("vector", P)
    W = np.array(o.matrix_world, float)
    P = P.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    lo = P.min(0)
    i = ((P[:, :2] - lo[:2]) / cell).astype(int)
    nx, ny = i.max(0) + 1
    H = np.full((nx, ny), lo[2])
    np.maximum.at(H, (i[:, 0], i[:, 1]), P[:, 2] - sink)
    X, Y = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    V = np.column_stack([lo[0] + (X.ravel() + 0.5) * cell, lo[1] + (Y.ravel() + 0.5) * cell, H.ravel()])
    q = (X[:-1, :-1] * ny + Y[:-1, :-1]).ravel()
    return V, np.concatenate([np.column_stack([q, q + ny, q + ny + 1]), np.column_stack([q, q + ny + 1, q + 1])])


def boxed(o):
    B = np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
    return B.min(0), B.max(0)


def solid(o):
    return (o.type in ("MESH", "CURVE", "SURFACE", "FONT", "META") or o.type == "CURVES" and o.name in FIBRES) and (not o.hide_render or bool(o.get("only"))) and o.visible_camera and o.display_type != "WIRE"


def tree(V, T):
    return BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)


class Around:
    """there(o): is this thing of the place there at all (for places with states); skip: names, by how they begin, that are not ground (air, water);
    only: the state everything laid here belongs to, where it is not that of the thing it lies on; plane: the plane it is drawn in, likewise."""
    def __init__(self, place, lo, hi, there=None, skip=(), only=None, plane=None):
        self.place, self.lo, self.hi, self.only, self.plane = place, np.array(lo, float), np.array(hi, float), only, plane
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        Vs, Ts, owner, k = [], [], [], 0
        for o in bpy.context.scene.objects:
            if not solid(o) or (skip and o.name.startswith(tuple(skip))) or (there and o.get("only") and not there(o)):
                continue
            b0, b1 = boxed(o)
            if (b1 < self.lo).any() or (b0 > self.hi).any():
                continue
            g = triangles(o, dg, self.lo, self.hi)
            if g:
                Vs.append(g[0]); Ts.append(g[1] + k); k += len(g[0])
                owner += [o.name] * len(g[1])
        self.trees = [(tree(np.concatenate(Vs), np.concatenate(Ts)), owner)] if Vs else []

    def rng(self, name):
        return random.Random(f"{self.place}/{name}")

    # ------------------------------------------------ rays
    def under(self, x, y, z):
        """Height of the first thing below (x, y, z) and its name; far down if there is none."""
        best, who = -9.0, None
        for t, owner in self.trees:
            p, _, i, _ = t.ray_cast((x, y, z), DOWN, 9.0)
            if p is not None and p.z > best:
                best, who = p.z, owner if isinstance(owner, str) else owner[i]
        return best, who

    def walls(self, x, y, z, r):
        """Planes (nx, ny, d) that stand within r of a point, each: nx x + ny y <= d is free."""
        out = []
        for k in range(16):
            d = Vector((math.cos(k * math.pi / 8), math.sin(k * math.pi / 8), 0))
            for h in (0.002, 0.007):
                for t, _ in self.trees:
                    p, n, _, _ = t.ray_cast((x, y, z + h), d, r)
                    if p is not None and abs(n.z) < 0.5:
                        n = Vector((n.x, n.y, 0)).normalized() * (-1 if n.dot(d) < 0 else 1)
                        out.append((n.x, n.y, p.x * n.x + p.y * n.y - 0.0002))
        return out

    def heights(self, P, z):
        return np.array([self.under(float(x), float(y), z)[0] for x, y in np.asarray(P)[:, :2]])

    def meets(self, V, T, widen=0.0, lift=0.00006, joins=()):
        """Does a shape go through anything? widen: and is there this much room around it? joins: names of what it is fixed to."""
        V = np.array(V, float)
        if widen:
            c = (V.max(0) + V.min(0)) / 2
            half = np.maximum((V.max(0) - V.min(0)) / 2, 1e-5)
            V[:, :2] = c[:2] + (V[:, :2] - c[:2]) * (1 + widen / half[:2])
            lift = max(lift, 0.0004)
        V[:, 2] += lift
        t = tree(V, T)
        return any(t.overlap(u) for u, who in self.trees if not (isinstance(who, str) and who in joins))

    def mark(self, o, x, y, z, plane=None):
        """Write on a thing what it lies on, and when that is there."""
        who = self.under(x, y, z)[1]
        s = bpy.data.objects.get(who) if who else None
        plane = plane or self.plane
        for q in (o, *o.children_recursive):
            if plane:
                q["plane"] = plane
            if s is not None:
                q["on"] = s.get("on") or s.name
            tag = self.only or (s.get("only") if s is not None else None)
            if tag:
                q["only"] = tag
        LAID.append(o.name)
        return o

    def add(self, o):
        """From now on this is ground for others."""
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for q in (o, *o.children_recursive):
            g = triangles(q, dg) if q.type == "MESH" else None
            if g:
                self.trees.append((tree(*g), q.name))
        return o

    # ------------------------------------------------ rigid things
    def settle(self, V, x, y, rz, top, com=(0.0, 0.0), round_=False):
        """World matrix of a shape (its resting face down, at z = 0) let go at (x, y). None if it would fall off. round_: it lies along x like a
        stick and does not roll."""
        cell = np.round(V[:, :2] / 0.0012).astype(int)                              # the lowest point over each millimetre is all that can touch
        order = np.lexsort((V[:, 2], cell[:, 1], cell[:, 0]))
        c = cell[order]
        L = V[order][np.r_[True, (c[1:] != c[:-1]).any(1)]]
        L = L[:: len(L) // 700 + 1]
        c, s = math.cos(rz), math.sin(rz)
        A = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        for _ in range(4):
            P = L @ A.T + (x, y, 0)
            m = (A @ np.array([com[0], com[1], 0.0]))[:2] + (x, y)
            q, side = self.heights(P, top) - P[:, 2], A[:2, 1] * 0.006
            a, b, z = plane(np.concatenate([P[:, :2] - m + side, P[:, :2] - m - side]), np.r_[q, q]) if round_ else plane(P[:, :2] - m, q)
            if not math.isfinite(z) or math.hypot(a, b) > 1.0:
                return None
            A = np.array(Vector((0, 0, 1)).rotation_difference(Vector((-a, -b, 1.0))).to_matrix()) @ A
            if math.hypot(a, b) < 1e-4:
                break
        P = L @ A.T + (x, y, 0)
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = A, (x, y, float((self.heights(P, top) - P[:, 2]).max()) + SKIN)
        return M

    def put(self, thing, at, rz=None, reach=0.0, turn=None, lean=2.5, gap=0.003, tries=30, com=(0.0, 0.0), top=0.05, keep=(), along=None, plane=None, step=0.04, round_=False, joins=()):
        """Lay one thing (built at the origin, its resting face down) at `at`, z about the height of the ground. rz: its angle, `turn` degrees either way (any angle
        if None); reach: it may lie this far off, along: on a line (x, y) and not round a point; lean: how steep it may lie in degrees; gap: room around it, None if it
        may touch and lie over others; keep: ((x, y, r), ...) places to stay out of; step: how far off at[2] it may come to rest."""
        rng = self.rng(thing.name)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        W = np.linalg.inv(np.array(thing.matrix_world, float))
        Vs, Ts, k = [], [], 0
        for o in (thing, *thing.children_recursive):
            g = triangles(o, dg) if o.type == "MESH" else None
            if g:
                Vs.append(g[0] @ W[:3, :3].T + W[:3, 3]); Ts.append(g[1] + k); k += len(g[0])
        V, T = np.concatenate(Vs), np.concatenate(Ts)
        size = float(np.hypot(V[:, 0], V[:, 1]).max())
        turn = (180.0 if rz is None else 7.0) if turn is None else turn
        why = {}
        for i in range(tries):
            if along:
                d = rng.uniform(-1, 1) * reach
                x, y = at[0] + d * along[0], at[1] + d * along[1]
            else:
                d, a = reach * math.sqrt(rng.random()) * min(1.0, 0.35 + i / 12), rng.uniform(0, 2 * math.pi)
                x, y = at[0] + d * math.cos(a), at[1] + d * math.sin(a)
            r = math.radians((rz or 0.0) + rng.uniform(-turn, turn))
            m = None
            if any(math.hypot(x - kx, y - ky) < kr + size for kx, ky, kr in keep):
                no = "kept clear"
            else:
                m = self.settle(V, x, y, r, at[2] + top, com, round_)
                no = ("falls" if m is None else "leans" if math.degrees(math.acos(min(1.0, m[2, 2]))) > lean else "height" if abs(m[2, 3] - at[2]) > step else None)
            if no is None:
                P = V @ m[:3, :3].T + m[:3, 3]
                no = "goes through" if self.meets(P, T, joins=joins) else "crowded" if gap and self.meets(P, T, widen=gap) else None
            if no:
                why[no] = why.get(no, 0) + 1
                continue
            thing.matrix_world = Matrix(m.tolist())
            c = m[:3, :3] @ np.array([com[0], com[1], 0.0]) + m[:3, 3]
            self.mark(thing, c[0], c[1], c[2] + 0.001, plane)
            self.trees.append((tree(P, T), thing.name))
            return thing
        print(f"CLUTTER {self.place}: no room for {thing.name} near {tuple(round(v, 2) for v in at)}: {why}", flush=True)
        for o in (*thing.children_recursive, thing):
            bpy.data.objects.remove(o)
        return None

    # ------------------------------------------------ cables, cords, bands
    def line(self, path, r, z, closed=False, step=None, sag=5.0, top=0.05):
        """Points (n, 3) of a soft round thing of radius r laid along a plan path [(x, y)], the later part over the earlier where it crosses itself.
        sag: how fast it comes down again beside what it climbs over (metres per metre squared)."""
        P = even(np.array(path, float), step or max(1.3 * r, 0.0015), closed)
        S = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        total = S[-1] + (np.linalg.norm(P[0] - P[-1]) if closed else 0)
        T = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0)
        T /= np.maximum(np.linalg.norm(T, axis=1)[:, None], 1e-9)
        N = np.stack([-T[:, 1], T[:, 0]], 1)
        low = np.max([self.heights(P + N * (k * r), z + top) + r * math.sqrt(1 - k * k) for k in (-0.8, -0.4, 0.0, 0.4, 0.8)], 0)
        ds = np.abs(S[:, None] - S[None])
        if closed:
            ds = np.minimum(ds, total - ds)
        dxy = np.linalg.norm(P[:, None] - P[None], axis=2)
        cross = np.triu((dxy < 2 * r) & (ds > 6 * r), 1)                            # [earlier, later]
        room = np.sqrt(np.maximum((2 * r) ** 2 - dxy ** 2, 0)) * 1.02
        Z = low
        for _ in range(10):
            want = np.maximum(low, np.where(cross, Z[:, None] + room, -9).max(0))
            new = (want[None] - sag * ds ** 2).max(1)                               # the smoothest way over every hump
            if np.abs(new - Z).max() < 1e-5:
                break
            Z = new
        return np.column_stack([P, Z + SKIN])

    def soft(self, P, z, top=0.05, thick=0.0):
        """A sheet of points (h, w, 3), its z its own shape above the ground, which is at about z: put down so that it touches and never goes under."""
        Q = P.reshape(-1, 3).copy()
        Q[:, 2] = np.maximum(Q[:, 2], 0) + self.heights(Q, z + top) + thick / 2 + SKIN
        return Q.reshape(P.shape)

    # ------------------------------------------------ grains
    def bits(self, name, n, at, far, sizes, material, flat=0.6, top=0.03, inside=None, keep=(), rough=0.24, detail=1, long=1.0, fall=1.0, plane=None, step=0.02):
        """n grains about `at`, most of them near it, none past 2.2 times `far` (a distance, or (along x, along y)). sizes: smallest and largest across;
        flat: height against width; long: some are this much longer than wide; fall: under 1 spreads them, over 1 heaps them."""
        from hospital_bay_kit import mesh
        g = np.random.RandomState(self.rng(name).randrange(2 ** 31))
        fx, fy = far if isinstance(far, (tuple, list)) else (far, far)
        B, F = ball(detail)
        on, left, large = {}, n, []
        for _ in range(n * 8):
            if left <= 0:
                break
            d, a = abs(g.normal()) ** fall, g.uniform(0, 2 * math.pi)
            x, y = at[0] + fx * d * math.cos(a), at[1] + fy * d * math.sin(a)
            s = (sizes[0] + (sizes[1] - sizes[0]) * g.beta(1.0, 3.2)) / 2           # many small ones, few large
            u = B * (1 + rough * g.uniform(-1, 1, (len(B), 1))) * (long ** g.uniform(0, 1), g.uniform(0.65, 1.0), flat * g.uniform(0.7, 1.2))
            t = g.uniform(0, 2 * math.pi)
            c, q = math.cos(t), math.sin(t)
            if d > 2.2 or (inside and not inside(x, y)) or any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keep):
                continue
            if s > 0.002 and any(math.hypot(x - kx, y - ky) < 1.3 * (s + kr) for kx, ky, kr in large):      # dust may lie on dust, a splinter not inside a splinter
                continue
            u = s * np.column_stack([u[:, 0] * c - u[:, 1] * q, u[:, 0] * q + u[:, 1] * c, u[:, 2]]) + (x, y, 0)
            low = u[:, 2] < 0.2 * s
            h = self.heights(u[low], at[2] + top)
            if abs(h.min() - at[2]) > step or h.max() - h.min() > 1.6 * s:           # half over an edge, or up against a wall
                continue
            u[:, 2] += (h - u[low, 2]).max() + SKIN / 2
            on.setdefault(self.under(x, y, at[2] + top)[1], []).append(u)
            if s > 0.002:
                large.append((x, y, s))
            left -= 1
        out = []
        for who, us in on.items():
            k = len(B)
            o = mesh(name, np.concatenate(us), np.concatenate([F + k * i for i in range(len(us))]), material, smooth=50)
            x, y, _ = us[0].mean(0)
            out.append(self.mark(o, x, y, at[2] + top, plane))
        return out


# ---------------------------------------------------------------- arithmetic
def plane(P, q):
    """The plane z = z0 + a x + b y that is above every q at its P and lowest at the origin: how a stiff thing comes to lie. Returns a, b, z0."""
    far = 50.0
    W = [(far, 0.0, -60.0), (-far / 2, far * 0.87, -60.0), (-far / 2, -far * 0.87, -60.0)]
    i = int(np.argmax(q))
    W.append((P[i, 0], P[i, 1], q[i]))
    a, b, z0 = 0.0, 0.0, float(q.max())
    for _ in range(40):
        K = np.array(W)
        best, S = -1e9, None
        n = len(K)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    A, B, C = K[i], K[j], K[k]
                    det = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])
                    if abs(det) < 1e-12:
                        continue
                    u, v = (B[0] * C[1] - C[0] * B[1]) / det, (C[0] * A[1] - A[0] * C[1]) / det
                    w = 1 - u - v
                    z = u * A[2] + v * B[2] + w * C[2]
                    if min(u, v, w) > -1e-9 and z > best:
                        best, S = z, np.stack([A, B, C])
        if S is None:
            return 9.0, 9.0, math.nan
        a, b, z0 = np.linalg.solve(np.column_stack([S[:, :2], np.ones(3)]), S[:, 2])
        over = q - (z0 + P @ np.array([a, b]))
        i = int(np.argmax(over))
        if over[i] < 2e-6:
            break
        W = [tuple(r) for r in S] + [(P[i, 0], P[i, 1], q[i])]
    return float(a), float(b), float(z0)


def even(P, step, closed=False):
    if closed:
        P = np.vstack([P, P[:1]])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, d[-1], max(4, int(round(d[-1] / step))) + 1)
    Q = np.column_stack([np.interp(t, d, P[:, i]) for i in range(P.shape[1])])
    return Q[:-1] if closed else Q


def curve(P, n=14, closed=False):
    """A smooth way through the points (Catmull and Rom)."""
    P = np.array(P, float)
    K = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out, t = [], np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(1, len(K) - 2):
        a, b, c, d = K[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if closed else [P[-1:]]))


_BALL = {}


def ball(k):
    """A round grain: 12 points, or 42 with k = 1."""
    if k not in _BALL:
        p = (1 + 5 ** 0.5) / 2
        V = [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]
        F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
             (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
        V = [np.array(v) / np.linalg.norm(v) for v in V]
        for _ in range(k):
            mid, G = {}, []
            for a, b, c in F:
                m = []
                for e in ((a, b), (b, c), (c, a)):
                    e = tuple(sorted(e))
                    if e not in mid:
                        v = V[e[0]] + V[e[1]]
                        V.append(v / np.linalg.norm(v))
                        mid[e] = len(V) - 1
                    m.append(mid[e])
                G += [(a, m[0], m[2]), (b, m[1], m[0]), (c, m[2], m[1]), tuple(m)]
            F = G
        _BALL[k] = np.array(V), np.array(F, int)
    return _BALL[k]
