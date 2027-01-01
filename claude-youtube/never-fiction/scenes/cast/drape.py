"""Sew flat pattern pieces round a body and drape them with NeDO, the cloth solver Beyond Engine uses.

Runs in the editor's solver environment (no Blender):

    BE=/home/user/BeyondEngine/Runtimes/cloth-bake
    PYTHONPATH=$BE/source:$BE/metal/src nice -n 15 $BE/venv/bin/python -B make_clothes.py ...

assemble() pulls the pieces together on the still A-pose body (a small position solver: flat edge lengths, seams
closing to nothing, the body in the way), then the seams are welded. Cloth carries the welded garment: gravity,
friction, stretch measured against the flat pattern, bending, cloth against cloth, and a body that moves from the A
pose into the film pose with its seat and table. World axes here are Blender's (z up, facing -y); the solver's are y up.
"""
import contextlib
import os
import sys
import time

import numpy as np

BEYOND = os.environ.get("BEYOND_ENGINE", "/home/user/beyond-engine")
sys.path.insert(0, os.path.join(BEYOND, "scripts", "cloth-bake"))
import warp as wp  # noqa: E402

wp.config.quiet = True
with contextlib.redirect_stdout(sys.stderr):
    wp.init()
import garment as nedo  # noqa: E402  (scripts/cloth-bake/garment.py)

wp.set_module_options({"enable_backward": False})
to_solver = lambda P: np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1).astype(np.float32)  # noqa: E731
to_world = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)  # noqa: E731


# ------------------------------------------------------------------------------------------------ mesh helpers
def vertex_normals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    N = np.zeros_like(P)
    for k in range(3):
        np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def hinges(T):
    """(left, right, a, b) for every inner edge a-b."""
    adj = {}
    for t in T.tolist():
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            adj.setdefault((min(t[i], t[j]), max(t[i], t[j])), []).append(t[k])
    if any(len(v) > 2 for v in adj.values()):
        bad = [e for e, v in adj.items() if len(v) > 2]
        raise ValueError(f"{len(bad)} edges shared by more than two triangles, e.g. {bad[:4]}")
    return np.array(list(adj)), np.array([(*v, *e) for e, v in adj.items() if len(v) == 2])


def box(lo, hi):
    """A closed box, triangles outward."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    V = np.array([[(lo, hi)[(i >> k) & 1][k] for k in range(3)] for i in range(8)])
    Q = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    # finer than one quad a side, so contacts near its edges stay even
    return V, np.array([t for a, b, c, d in Q for t in ((a, b, c), (a, c, d))])


def colour(C, n):
    """Greedy graph colouring of constraints that share points."""
    used = [0] * n
    out = np.empty(len(C), int)
    for i, c in enumerate(C.tolist()):
        m = 0
        for v in c:
            m |= used[v]
        k = 0
        while m >> k & 1:
            k += 1
        out[i] = k
        for v in c:
            used[v] |= 1 << k
    return [np.flatnonzero(out == k) for k in range(out.max() + 1)]


# ------------------------------------------------------------------------------------------------ assembling
@wp.kernel
def _pull(x: wp.array(dtype=wp.vec3), w: wp.array(dtype=float), ids: wp.array2d(dtype=int), rest: wp.array(dtype=float),
          k: wp.array(dtype=float), scale: float):
    t = wp.tid()
    a, b = ids[t, 0], ids[t, 1]
    d = x[a] - x[b]
    s = w[a] + w[b]
    n = wp.length(d)
    if n > 1.0e-9 and s > 0.0:
        c = k[t] * scale * (n - rest[t]) / (n * s)
        x[a] = x[a] - w[a] * c * d
        x[b] = x[b] + w[b] * c * d


@wp.kernel
def _planes(x: wp.array(dtype=wp.vec3), mesh: wp.uint64, reach: float, p: wp.array(dtype=wp.vec3), n: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    q = wp.mesh_query_point_sign_parity(mesh, x[i], reach)
    if q.result:
        c = wp.mesh_eval_position(mesh, q.face, q.u, q.v)
        d = x[i] - c
        m = wp.mesh_eval_face_normal(mesh, q.face)
        if wp.length(d) > 1.0e-6:
            m = q.sign * wp.normalize(d)
        p[i] = c
        n[i] = m
    else:
        n[i] = wp.vec3(0.0)


@wp.kernel
def _keep_out(x: wp.array(dtype=wp.vec3), w: wp.array(dtype=float), p: wp.array(dtype=wp.vec3), n: wp.array(dtype=wp.vec3), gap: float,
              lay: wp.array(dtype=wp.vec2), most: float, puff: float):
    i = wp.tid()
    if wp.length_sq(n[i]) < 0.5 or w[i] == 0.0:
        return
    x[i] = x[i] + n[i] * puff
    h = wp.dot(x[i] - p[i], n[i])
    if h < gap + lay[i][0]:
        x[i] = x[i] + n[i] * wp.min(gap + lay[i][0] - h, most)
    elif h > gap + lay[i][1]:
        x[i] = x[i] - n[i] * wp.min(h - gap - lay[i][1], 0.3 * most)


def assemble(g, body, faces, gap=0.006, rounds=450, bend=0.12, hold=None, near=(), folds=(), puff=0.00002, droop=0.00003, log=print):
    """Pull the pieces of a built garment (cloth.Garment.build()) together on a still body. near: extra pairs to draw
    together to a distance ((i, j, metres), ...) such as a button through its hole. hold: vertices that stay put.
    puff: metres a round that every point is blown off the body meanwhile, so spare width bellies out, not in.
    droop: metres a round that everything sinks, so skirts hang while they are sewn."""
    x0, uv, T = g["x"], g["uv"], g["tri"]
    E, H = hinges(T)
    rest = np.linalg.norm(uv[E[:, 0]] - uv[E[:, 1]], axis=1)
    crest = np.linalg.norm(uv[H[:, 0]] - uv[H[:, 1]], axis=1)
    kb = np.full(len(H), bend)
    for path, angle in folds:                       # pieces cut to be folded are sewn folded
        on = {tuple(sorted(p)) for p in zip(path[:-1].tolist(), path[1:].tolist())}
        for i in np.flatnonzero([tuple(sorted(h)) in on for h in H[:, 2:].tolist()]):
            l, r, a, b = uv[H[i]]
            ax = (b - a) / np.linalg.norm(b - a)
            hl, hr = np.linalg.norm(l - a - (l - a) @ ax * ax), np.linalg.norm(r - a - (r - a) @ ax * ax)
            dz = (l - r) @ ax
            t = np.pi - np.radians(angle)
            crest[i] = np.sqrt(dz * dz + hl * hl + hr * hr - 2 * hl * hr * np.cos(t))
            kb[i] = 0.6
    S = g["seams"]
    N = np.array([(i, j) for i, j, _ in near], int).reshape(-1, 2)
    nr = np.array([r for *_, r in near])
    C = np.vstack([E, H[:, :2], S, N])
    R = np.r_[rest, crest, np.zeros(len(S)), nr]
    K = np.r_[np.full(len(E), 0.9), kb, np.full(len(S), 1.0), np.full(len(N), 0.6)]
    is_seam = np.r_[np.zeros(len(E) + len(H), bool), np.ones(len(S) + len(N), bool)]
    groups = []
    for sel in (~is_seam, is_seam):
        ids = np.flatnonzero(sel)
        if len(ids):
            groups.append([ids[c] for c in colour(C[ids], len(x0))])
        else:
            groups.append([])
    mesh = wp.Mesh(wp.array(body, dtype=wp.vec3), wp.array(faces.ravel(), dtype=int))
    x = wp.array(x0.astype(np.float32), dtype=wp.vec3)
    v = np.zeros_like(x0, np.float32)
    w = np.ones(len(x0), np.float32)
    if hold is not None:
        w[hold] = 0
    still = w == 0
    w = wp.array(w)
    lay = wp.array(g["gap"].astype(np.float32), dtype=wp.vec2)
    P, M = wp.zeros(len(x0), dtype=wp.vec3), wp.zeros(len(x0), dtype=wp.vec3)
    arr = [[(wp.array(C[c], dtype=int), wp.array(R[c], dtype=float), wp.array(K[c], dtype=float), len(c)) for c in gr]
           for gr in groups]
    t0 = time.time()
    for it in range(rounds):
        close = min(1.0, 0.01 + (it / (0.6 * rounds)) ** 2)           # seams draw in gently, then hold
        prev = x.numpy()
        step = 0.88 * v - [0, 0, droop]
        step[still] = 0
        x = wp.array((prev + step).astype(np.float32), dtype=wp.vec3)
        wp.launch(_planes, len(x0), inputs=[x, mesh.id, 0.25, P, M])
        for _ in range(6):
            for ids, r, k, n in arr[0]:
                wp.launch(_pull, n, inputs=[x, w, ids, r, k, 1.0])
            for ids, r, k, n in arr[1]:
                wp.launch(_pull, n, inputs=[x, w, ids, r, k, close])
            wp.launch(_keep_out, len(x0), inputs=[x, w, P, M, gap, lay, 0.004, puff / 6.0 if 0.15 < it / rounds < 0.85 else 0.0])
        now = x.numpy()
        v = now - prev
        top = np.linalg.norm(v, axis=1).max()
        if top > 0.03:
            v *= 0.03 / top
    xn = x.numpy().astype(float)
    sew = np.linalg.norm(xn[S[:, 0]] - xn[S[:, 1]], axis=1) if len(S) else np.zeros(1)
    le = np.linalg.norm(xn[E[:, 0]] - xn[E[:, 1]], axis=1) / rest
    log(f"  assembled in {time.time() - t0:.1f}s: seams open {sew.mean() * 1000:.1f} mm mean, {sew.max() * 1000:.1f} max; "
        f"edge strain 2-98% {np.percentile(le, 2) - 1:+.3f} {np.percentile(le, 98) - 1:+.3f}")
    return xn


def weld(g, x):
    """Join sewn points. Returns the welded positions, triangles, and old -> new index."""
    par = np.arange(len(x))

    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    for a, b in g["seams"].tolist():
        ra, rb = find(a), find(b)
        if ra != rb:
            par[max(ra, rb)] = min(ra, rb)
    root = np.array([find(i) for i in range(len(x))])
    uni, new = np.unique(root, return_inverse=True)
    X = np.zeros((len(uni), 3))
    np.add.at(X, new, x)
    X /= np.bincount(new)[:, None]
    T = new[g["tri"]]
    if (np.diff(np.sort(T, 1), axis=1) == 0).any():
        raise ValueError("a seam folded a triangle shut: two edges of one triangle were sewn together")
    return X, T, new


# ------------------------------------------------------------------------------------------------ the solver
def follow(points, body0, faces, frames):
    """Points that ride on the body: each keeps its place in the frame of its nearest body triangle."""
    from body import Body
    gap, foot, _ = Body(body0.astype(np.float32), faces).closest(points.astype(np.float32), 0.5)
    c = body0[faces].mean(1)
    from scipy.spatial import cKDTree
    k = cKDTree(c).query(foot)[1]

    def frame(P):
        a, b, d = P[faces[k, 0]], P[faces[k, 1]], P[faces[k, 2]]
        t = (b - a) / np.linalg.norm(b - a, axis=1, keepdims=True)
        n = np.cross(t, d - a)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        return (a + b + d) / 3, np.stack([t, np.cross(n, t), n], 1)
    o, R = frame(body0)
    local = np.einsum("nij,nj->ni", R, points - o)
    out = []
    for P in frames:
        o, R = frame(P)
        out.append(o + np.einsum("nij,ni->nj", R, local))
    return np.array(out)


def opened(x, T, least=4e-10):
    """No triangle without an area: the solver refuses them. A point of one that has shut goes a hair towards its neighbours."""
    for _ in range(20):
        shut = np.linalg.norm(np.cross(x[T[:, 1]] - x[T[:, 0]], x[T[:, 2]] - x[T[:, 0]]), axis=1) < least
        if not shut.any():
            break
        s, n = np.zeros_like(x), np.zeros(len(x))
        for a in range(3):
            np.add.at(s, T[:, a], x[T].sum(1) - x[T[:, a]])
            np.add.at(n, T[:, a], 2)
        q = np.unique(T[shut])
        x = x.copy()
        x[q] += 0.15 * (s[q] / n[q][:, None] - x[q])
    return x


class Cloth:
    """One welded garment (or several layers in one scene) on a moving body."""

    def __init__(self, x, tri, rest, body, faces, fabric, grain=None, pins=None, folds=None, tacks=None, log=print):
        """rest: per triangle 3 flat points (n x 3 x 2), the pattern. fabric: per triangle dict arrays weight (g/m2),
        warp, weft, shear (0-100); per vertex bend and stretch factors, damping. folds: (left, right, a, b, angle,
        strength). tacks: (a, b, length, N/m)."""
        self.log = log
        x = opened(np.asarray(x, float), tri)
        self.x = to_solver(x)
        self.tri = tri.astype(np.int32)
        n = len(x)
        e1, e2 = rest[:, 1] - rest[:, 0], rest[:, 2] - rest[:, 0]
        rows = np.concatenate([np.arange(len(tri))[:, None], e1, e2, fabric["warp"][:, None], fabric["weft"][:, None],
                               fabric["shear"][:, None], fabric["weight"][:, None]], 1).astype("<f4")
        import base64
        mat = nedo.MaterialSpace({"version": 1, "rows": base64.b64encode(rows.tobytes()).decode()}, self.tri)
        per = np.stack([np.full(n, 250.0), fabric["bend"], fabric["stretch"], np.full(n, fabric.get("damping", 1.0))], 1)
        self.mask = np.zeros(n, bool)
        self.pins = np.asarray(pins if pins is not None else [], int)
        self.mask[self.pins] = True
        self.body = to_solver(body)
        with contextlib.redirect_stdout(sys.stderr):
            self.step, self.device = nedo.prepare("cpu", self.x, self.tri, self.mask, self.body[None],
                                                  faces.astype(np.int32), per.astype(np.float32),
                                                  None if folds is None else np.asarray(folds, np.float32),
                                                  None if tacks is None else np.asarray(tacks, np.float32), mat, still=True)
        self.targets = self.x[self.mask]

    def run(self, bodies, steps, targets=None, label="", quiet=None):
        """Move through body frames (first one is where the body is now) in `steps` solver steps of 1/300 s.
        targets: pinned positions per frame, in self.pins order. quiet: stop early once the cloth moves less than this
        many mm (95th percentile) in a tenth of a second."""
        t0 = time.time()
        if os.environ.get("QUICK"):                                # a rehearsal of the whole chain: a handful of steps, no result
            steps = min(steps, int(os.environ["QUICK"]))
        B = [to_solver(b) for b in bodies] or [self.body]
        order = np.argsort(self.pins)
        G = [to_solver(t[order]) for t in targets] if targets is not None else None
        prev, last, moved, s = self.body, self.x.copy(), 0.0, 0
        kept = [self.x.copy()] * 2
        for s in range(1, steps + 1):
            u = s / steps * (len(B) - 1)
            i = min(int(u), max(len(B) - 2, 0))
            f = np.float32(u - i)
            nxt = B[i] + f * (B[i + 1] - B[i]) if len(B) > 1 else B[0]
            pin = self.targets
            if G is not None:
                pin = G[i] + f * (G[i + 1] - G[i]) if len(G) > 1 else G[0]
            self.x = self.step(self.x, prev, nxt, pin)
            self.targets, prev = pin, nxt
            if not np.isfinite(self.x).all() or np.abs(self.x).max() > 20:
                if quiet and s > 60:                             # nearly at rest: take it as it was a moment before
                    self.x = kept[0]
                    self.log(f"  {label}: came apart at step {s}, kept as it was at step {(s // 30 - 1) * 30}")
                    break
                raise ValueError(f"unstable at step {s}")
            if s % 30 == 0:
                moved = float(np.percentile(np.linalg.norm(self.x - last, axis=1), 95) * 1000)
                last = self.x.copy()
                kept = [kept[1], last]
                if quiet and s >= 90 and moved < quiet:
                    break
        self.body = prev
        self.log(f"  {label}: {s} steps in {time.time() - t0:.1f}s, last tenth of a second moved {moved:.1f} mm")
        return to_world(self.x)


# ------------------------------------------------------------------------------------------------ from pattern to cloth
def orient(T, x, outward):
    """Give every triangle of a sewn sheet the same side out. outward: per triangle direction hint."""
    adj = {}
    for i, t in enumerate(T.tolist()):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            adj.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    nb = [[] for _ in T]
    for v in adj.values():
        if len(v) == 2:
            (i, s), (j, r) = v
            nb[i].append((j, s == r))
            nb[j].append((i, s == r))
    flip = np.full(len(T), -1)
    n = np.cross(x[T[:, 1]] - x[T[:, 0]], x[T[:, 2]] - x[T[:, 0]])
    score = (n * outward).sum(1)
    for s in range(len(T)):
        if flip[s] >= 0:
            continue
        flip[s], stack, comp = 0, [s], [s]
        while stack:
            i = stack.pop()
            for j, differs in nb[i]:
                if flip[j] < 0:
                    flip[j] = flip[i] ^ int(differs)
                    stack.append(j)
                    comp.append(j)
        c = np.array(comp)
        if (score[c] * (1 - 2 * flip[c])).sum() < 0:
            flip[c] ^= 1
    return np.where(flip[:, None] == 1, T[:, ::-1], T), flip == 1


def dihedral(x, F):
    """Signed fold angle of (left, right, a, b) hinges, 0 when flat: the solver's own convention."""
    l, r, a, b = (x[F[:, k]] for k in range(4))
    e = b - a
    ax = e / np.linalg.norm(e, axis=1, keepdims=True)
    u = l - a - ((l - a) * ax).sum(1, keepdims=True) * ax
    v = r - a - ((r - a) * ax).sum(1, keepdims=True) * ax
    return np.arctan2(-(ax * np.cross(u, v)).sum(1), -(u * v).sum(1))


def fold_hinges(T, path, x):
    """Hinges lying on a mesh line, and the way they are folded now."""
    on = {tuple(sorted(p)) for p in zip(path[:-1].tolist(), path[1:].tolist())}
    _, H = hinges(T)
    H = np.array([h for h in H if tuple(sorted(h[2:].tolist())) in on])
    return H, dihedral(x, H) if len(H) else np.zeros(0)


def crossings(x, T):
    """How many cloth edges pass through a cloth triangle they do not touch."""
    E, _ = hinges(T)
    mesh = wp.Mesh(wp.array(x.astype(np.float32), dtype=wp.vec3), wp.array(T.ravel().astype(np.int32), dtype=int))
    hit = wp.zeros(len(E), dtype=int)
    wp.launch(_edge_hits, len(E), inputs=[wp.array(x.astype(np.float32), dtype=wp.vec3), wp.array(E.astype(np.int32), dtype=int),
                                          wp.array(T.astype(np.int32), dtype=int), mesh.id, hit])
    h = hit.numpy() > 0
    return E[h]


@wp.kernel
def _edge_hits(x: wp.array(dtype=wp.vec3), e: wp.array2d(dtype=int), t: wp.array2d(dtype=int), mesh: wp.uint64,
               hit: wp.array(dtype=int)):
    i = wp.tid()
    a, b = x[e[i, 0]], x[e[i, 1]]
    d = b - a
    L = wp.length(d)
    d = d / L
    q = wp.mesh_query_aabb(mesh, wp.min(a, b), wp.max(a, b))
    f = int(0)
    while wp.mesh_query_aabb_next(q, f):
        j, k, m = t[f, 0], t[f, 1], t[f, 2]
        if j == e[i, 0] or k == e[i, 0] or m == e[i, 0] or j == e[i, 1] or k == e[i, 1] or m == e[i, 1]:
            continue
        p0, p1, p2 = x[j], x[k], x[m]
        n = wp.cross(p1 - p0, p2 - p0)
        da, db = wp.dot(a - p0, n), wp.dot(b - p0, n)
        if da * db >= 0.0:
            continue
        p = a + (b - a) * (da / (da - db))
        nn = wp.length_sq(n)
        w = wp.dot(wp.cross(p1 - p0, p - p0), n) / nn
        v = wp.dot(wp.cross(p - p0, p2 - p0), n) / nn
        if v > 0.0 and w > 0.0 and v + w < 1.0:
            hit[i] = 1


def split_mesh(T, pick):
    """Divide the picked triangles in four and the ones beside them in two, so that no point hangs on an edge. Returns
    the new triangles as corners (each corner a pair of old points, halfway between which it lies), the triangle every new
    one comes from, and for the pairs that are divided the number of their new point."""
    n = int(T.max()) + 1
    E = np.sort(np.stack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1), 2).astype(np.int64)
    u, inv = np.unique(E[..., 0] * n + E[..., 1], return_inverse=True)
    inv, red = inv.reshape(-1, 3), np.array(pick, bool)
    while True:
        cut = np.zeros(len(u), bool)
        cut[inv[red]] = True
        k = cut[inv].sum(1)
        more = ~red & (k >= 2)
        if not more.any():
            break
        red |= more
    ids = np.flatnonzero(cut)
    mid = {(int(c // n), int(c % n)): n + i for i, c in enumerate(u[ids])}
    out, of = [], []
    for i in np.flatnonzero(~red & (k == 0)):
        out.append([(0, 0), (1, 1), (2, 2)])
        of.append(i)
    for i in np.flatnonzero(red):
        out += [[(0, 0), (0, 1), (0, 2)], [(0, 1), (1, 1), (1, 2)], [(0, 2), (1, 2), (2, 2)], [(0, 1), (1, 2), (0, 2)]]
        of += [i] * 4
    for i in np.flatnonzero(~red & (k == 1)):
        a = int(np.flatnonzero(cut[inv[i]])[0])
        b, c = (a + 1) % 3, (a + 2) % 3
        out += [[(a, a), (a, b), (c, c)], [(a, b), (b, b), (c, c)]]
        of += [i] * 2
    return np.array(out), np.array(of), mid


def _whole_edges(piece, whole):
    out = {}
    for k, v in piece.edges.items():
        out.setdefault(whole(k), []).append(v)
    return out


class Sewn:
    """A garment sewn on the A-pose body and ready to drape."""

    def __init__(self, g, body, faces, near=(), log=print, rounds=450, gap=0.006):
        b = g.build()
        self.g, self.names, self.log = g, b["names"], log
        self.body, self.faces = body, faces
        own, uv = b["owner"], b["uv"]
        self.near = [(self.at(b, *p), self.at(b, *q), r, k) for p, q, r, k in near]
        folds = [(g.lines_at[p][l], a) for p, l, a, *_ in getattr(g, "fold_lines", [])]
        x = assemble(b, body, faces, near=[n[:3] for n in self.near], log=log, rounds=rounds, gap=gap,
                     folds=[f for f in folds if f[1] > 90],
                     hold=self.held(b) if g.hold else None)
        X, T, new = weld(b, x)
        from body import Body
        c = X[T].mean(1)
        _, foot, _ = Body(body.astype(np.float32), faces).closest(c.astype(np.float32), 0.5)
        T, flip = orient(T, X, c - foot)
        T0 = np.where(flip[:, None], b["tri"][:, ::-1], b["tri"])
        self.x, self.tri, self.new, self.flat = X, T, new, uv[T0]
        self.piece = own[T0[:, 0]]
        for over, under, where in g.laps:
            self.lap(b, over, under, where)
        X = self.x
        first = np.unique(new, return_index=True)[1]
        self.vert_uv, self.vert_piece = uv[first], own[first]
        cl = b["cloth"][self.piece]
        self.tri_cloth = dict(weight=cl[:, 0], warp=cl[:, 1], weft=cl[:, 2], shear=cl[:, 3])
        n = len(X)
        bs = np.zeros((n, 2))
        cnt = np.zeros(n)
        for k in range(3):
            np.add.at(bs, T[:, k], cl[:, 4:6])
            np.add.at(cnt, T[:, k], 1)
        self.vert_cloth = bs / cnt[:, None]
        self.folds = None
        rows = []
        for (p, l, a, *s), (path, _) in zip(getattr(g, "fold_lines", []), folds):
            H, now = fold_hinges(T, new[path], X)
            if len(H):
                sg = np.sign(np.median(now)) or 1.0
                if len(s) > 1:                          # a pressed crease: say which way it stands
                    lift = X.copy()
                    lift[new[path]] += vertex_normals(X, T)[new[path]] * (0.004 if s[1] == "out" else -0.004)
                    sg = np.sign(dihedral(lift, H) - now)
                rows.append(np.column_stack([H, np.full(len(H), sg * np.radians(a)), np.full(len(H), s[0] if s else 1.0)]))
        if rows:
            self.folds = np.vstack(rows)
        self.tacks = [(new[i], new[j], r, k) for i, j, r, k in self.near] or None
        P = [new[g.ids(p, e)] for p, e in g.pins] + ([new[self.held(b)]] if g.hold else [])
        self.pins = np.unique(np.concatenate(P)) if P else np.zeros(0, int)
        self.guided = np.unique(np.concatenate([new[self.held(b, [q])] for q in g.guides])) if getattr(g, "guides", None) else np.zeros(0, int)
        cr = crossings(X, T)
        log(f"  sewn: {n} points, {len(T)} triangles, {len(cr)} edges crossing"
            + (f" in {sorted({self.names[k] for k in self.vert_piece[np.unique(cr)]})}" if len(cr) else ""))

    def held(self, b, which=None):
        """Points kept where the pattern puts them: g.hold lists pieces, or (piece, which of its flat points). (g.guides,
        in the same form, are led along with the body while it moves, as a hand would lay a skirt, and then let go.)"""
        m = np.zeros(len(b["owner"]), bool)
        for p in self.g.hold if which is None else which:
            p, where = p if isinstance(p, tuple) else (p, None)
            i = np.flatnonzero(b["owner"] == b["names"].index(p))
            m[i if where is None else i[where(b["uv"][i])]] = True
        return np.flatnonzero(m)

    def lap(self, b, over, under, where, gap=0.0035, rounds=30):
        """Lay one piece's edge cleanly over another's: sewing does not know which of two free edges is on top."""
        from finish import Solid
        own, uv = b["owner"], b["uv"]
        i, j = self.names.index(over), self.names.index(under)
        ids = np.unique(self.new[np.flatnonzero(own == i)[where(uv[own == i])]])
        tri = self.tri[self.piece == j]
        E, _ = hinges(self.tri)
        cnt = np.bincount(E.ravel(), minlength=len(self.x))[:, None]
        move = np.zeros_like(self.x)
        only = np.zeros(len(self.x), bool)
        only[np.unique(self.tri[self.piece == i])] = True
        only[np.unique(tri)] = False
        S = Solid(self.x, tri)
        for _ in range(rounds):
            f, n, h, ok = S.closest(self.x[ids] + move[ids], 0.05)
            move[ids] += n * np.where(ok, np.clip(gap - h, 0, 0.01), 0)[:, None]
            s = np.zeros_like(move)
            np.add.at(s, E[:, 0], move[E[:, 1]])
            np.add.at(s, E[:, 1], move[E[:, 0]])
            m = 0.6 * move + 0.4 * s / np.maximum(cnt, 1)
            m[ids] = np.where((np.linalg.norm(move[ids], axis=1) > np.linalg.norm(m[ids], axis=1))[:, None], move[ids], m[ids])
            m[~only] = 0
            move = m
        self.x = self.x + move

    def at(self, b, piece, s, y):
        i = np.flatnonzero(b["owner"] == b["names"].index(piece))
        return int(i[np.argmin(np.hypot(b["uv"][i, 0] - s, b["uv"][i, 1] - y))])

    def finer(self, x, where, bend=1.0):
        """Halve the net where the folds are to be fine. where(piece name, flat points) -> which; bend: how much of its
        stiffness the cloth keeps there. What is kept by number (pins, tacks) stays as it is; seams get the new points."""
        c = self.flat.mean(1)
        pick = np.zeros(len(self.tri), bool)
        for i, n in enumerate(self.names):
            m = self.piece == i
            pick[m] = where(n, c[m])
        corner, of, mid = split_mesh(self.tri, pick)
        n0 = len(x)
        a, b = self.tri[of[:, None], corner[..., 0]], self.tri[of[:, None], corner[..., 1]]
        T = np.array([[p if p == q else mid[(min(p, q), max(p, q))] for p, q in zip(r, s)] for r, s in zip(a.tolist(), b.tolist())])
        flat = 0.5 * (self.flat[of[:, None], corner[..., 0]] + self.flat[of[:, None], corner[..., 1]])
        ends = np.array(list(mid), int)
        half = lambda v: np.concatenate([v, 0.5 * (v[ends[:, 0]] + v[ends[:, 1]])])      # noqa: E731
        soft = self.vert_cloth.copy()
        inner = np.zeros(n0, bool)
        inner[self.tri[pick]] = True
        soft[inner, 0] *= bend
        self.vert_cloth = half(soft)
        self.x, self.tri, self.flat, self.piece = half(x), T, flat, self.piece[of]
        uv = half(self.vert_uv)
        uv[T.ravel()[::-1]] = flat.reshape(-1, 2)[::-1]              # on a seam the middle of one side, not of both
        uv[:n0] = self.vert_uv
        self.vert_uv, self.vert_piece = uv, np.r_[self.vert_piece, self.vert_piece[ends[:, 0]]]
        self.tri_cloth = {k: v[of] for k, v in self.tri_cloth.items()}
        self.mid = {**getattr(self, "mid", {}), **mid}
        self.log(f"  finer: {n0} -> {len(self.x)} points, {len(T)} triangles")

    def cloth(self, damping=1.0, folds=True, guided=False, also=()):
        f = dict(self.tri_cloth, bend=self.vert_cloth[:, 0], stretch=self.vert_cloth[:, 1], damping=damping)
        pins = np.union1d(np.union1d(self.pins, self.guided) if guided else self.pins, also).astype(int)
        return Cloth(self.x, self.tri, self.flat, self.body, self.faces, f, pins=pins,
                     folds=self.folds if folds else None, tacks=self.tacks, log=self.log)

    def edge(self, piece, name):
        """Welded points along a piece's edge."""
        return self.along(self.new[self.g.ids(piece, name)])

    def along(self, path):
        """A path of points with the ones that finer() put between them."""
        mid, out = getattr(self, "mid", None), [int(path[0])]
        for p, q in zip(path[:-1].tolist(), path[1:].tolist()):
            m = mid.get((min(p, q), max(p, q))) if mid else None
            out += [q] if m is None else [m, q]
        return np.array(out)

    def save(self, path, x, **more):
        whole = lambda k: k.rsplit(".", 1)[0] if k.rsplit(".", 1)[-1].isdigit() else k  # noqa: E731
        edges = {f"{p}:{e}": self.edge(p, e) for p in self.names for e in {whole(k) for k in self.g.at[p]}}
        self.g.info["cut"] = {f"{p}:{e}": np.vstack([v[:-1] for v in P] + [P[-1][-1:]]).tolist()
                              for p, q in self.g.pieces.items()
                              for e, P in _whole_edges(q, whole).items()}
        lines = {f"{p}:{l}": self.along(self.new[v]) for p in self.names for l, v in self.g.lines_at[p].items()}
        import json
        np.savez_compressed(path, x=x.astype(np.float32), tri=self.tri.astype(np.int32), flat=self.flat.astype(np.float32),
                            piece=self.piece.astype(np.int16), names=np.array(self.names),
                            info=json.dumps(getattr(self.g, "info", {}), default=float),
                            edges=json.dumps({k: v.tolist() for k, v in edges.items()}),
                            lines=json.dumps({k: v.tolist() for k, v in lines.items()}), **more)
