"""Flat pattern pieces: outlines drawn as named edges, meshed at a set spacing, sewn edge to edge.

Lengths are metres. A piece's own axes are x across the grain and y along it (up the body). Every edge is a dense
polyline; seams join two edges (or runs of edges) point for point, so both sides of a seam get the same number of mesh
points and the longer side is eased in evenly, as it is on a machine.
"""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay, cKDTree


def line(*pts, n=24):
    """Straight segments through the points."""
    P = np.asarray(pts, float)
    out = [np.linspace(a, b, n, endpoint=False) for a, b in zip(P[:-1], P[1:])]
    return np.vstack(out + [P[-1:]])


def curve(*pts, start=None, end=None, n=60):
    """A smooth curve through the points; start and end are optional tangent directions."""
    P = np.asarray(pts, float)
    t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]   # centripetal
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1) / np.diff(t)
    bc = []
    for d, s in ((start, seg[0]), (end, seg[-1])):
        if d is None:
            bc.append((2, np.zeros(2)))
        else:
            d = np.asarray(d, float)
            bc.append((1, d / np.linalg.norm(d) * s))
    return CubicSpline(t, P, bc_type=tuple(bc))(np.linspace(0, t[-1], n))


def length(P):
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def resample(P, n):
    """n+1 points at equal arc length."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(q, s, P[:, k]) for k in range(P.shape[1])], 1)


def split(P, *fractions):
    """Cut a polyline at arc-length fractions."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    cuts = [0.0, *[f * s[-1] for f in fractions], s[-1]]
    out = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        inner = P[(s > a + 1e-9) & (s < b - 1e-9)]
        ends = [np.stack([np.interp(q, s, P[:, k]) for k in range(P.shape[1])]) for q in (a, b)]
        out.append(np.vstack([ends[0], inner, ends[1]]))
    return out


def reflect(P, a, b):
    """Mirror points across the line a-b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    r = np.asarray(P, float) - a
    return a + 2 * (r @ d)[..., None] * d - r


def inside(P, poly):
    x, y = P[:, 0], P[:, 1]
    c = np.zeros(len(P), bool)
    a, b = poly, np.roll(poly, -1, 0)
    for (x1, y1), (x2, y2) in zip(a, b):
        hit = ((y1 > y) != (y2 > y))
        with np.errstate(divide="ignore", invalid="ignore"):
            c ^= hit & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return c


PROPERTIES = dict(weight=300, warp=80, weft=80, shear=60, bend=8, stretch=1.0)      # g/m2, 0-100, solver factors


class Piece:
    """One pattern piece. edges: ordered {name: polyline}, end to start, going round the outline.
    lines: {name: polyline} style lines meshed into the piece (a fold, a pocket mouth, a crease).
    place: (n x 2 points) -> (n x 3 world points), the arrangement round the body before sewing.
    layer: (n x 2 points) -> (extra gap from the body, greatest gap), for laps that must lie over or under."""

    def __init__(self, name, edges, place, lines=None, layer=None, **cloth):
        self.name, self.place, self.lines, self.layer = name, place, dict(lines or {}), layer
        self.edges = {k: np.asarray(v, float) for k, v in edges.items()}
        names = list(self.edges)
        for a, b in zip(names, names[1:] + names[:1]):
            gap = np.linalg.norm(self.edges[a][-1] - self.edges[b][0])
            if gap > 1e-4:
                raise ValueError(f"{name}: edge {a} ends {gap * 1000:.1f} mm from the start of {b}")
        self.cloth = cloth        # weight g/m2, bend, warp, weft, shear
        self.count = {}

    def cut_edge(self, name, fractions):
        """Divide an outline edge at arc-length fractions; returns the new names (name.0, name.1 ...)."""
        if not fractions:
            return [name]
        parts, out, names = split(self.edges[name], *fractions), {}, [f"{name}.{i}" for i in range(len(fractions) + 1)]
        for k, v in self.edges.items():
            if k == name:
                out.update(zip(names, parts))
            else:
                out[k] = v
        self.edges = out
        return names

    def flipped(self, name, place):
        """The mirrored piece for the other side of the body (x reversed, edges renamed the same)."""
        f = lambda P: P * [-1, 1]  # noqa: E731
        edges = {k: f(v)[::-1] for k, v in reversed(list(self.edges.items()))}
        return Piece(name, edges, place, {k: f(v) for k, v in self.lines.items()}, **self.cloth)


def mesh(piece, h, rounds=25):
    """Triangulate: boundary points from the edge counts, interior points on a hex grid relaxed by Lloyd steps.
    Returns points, triangles, {edge: indices}, {line: indices}."""
    B, index, start = [], {}, 0
    for k, P in piece.edges.items():
        n = piece.count.get(k) or max(1, int(round(length(P) / h)))
        R = resample(P, n)
        B.append(R[:-1])
        index[k] = np.arange(start, start + n + 1)
        start += n
    B = np.vstack(B)
    for k in index:
        index[k] = index[k] % len(B)
    L, lidx, s = [], {}, len(B)
    btree = cKDTree(B)
    for k, P in piece.lines.items():
        R = resample(P, max(2, int(round(length(P) / h))))
        ids = np.empty(len(R), int)
        for i, q in enumerate(R):
            d, j = btree.query(q)
            if d < 0.6 * h and (i in (0, len(R) - 1) or d < 1e-6):
                ids[i] = j
            else:
                ids[i] = s
                L.append(q)
                s += 1
        lidx[k] = ids
    fixed = np.vstack([B] + ([np.array(L)] if L else []))
    lo, hi = B.min(0), B.max(0)
    ys = np.arange(lo[1], hi[1], h * 0.866)
    G = np.vstack([np.stack([np.arange(lo[0] + (i % 2) * h / 2, hi[0], h), np.full(len(np.arange(lo[0] + (i % 2) * h / 2, hi[0], h)), y)], 1)
                   for i, y in enumerate(ys)])
    ftree = cKDTree(fixed)
    G = G[inside(G, B) & (ftree.query(G)[0] > 0.62 * h)]

    def tri(X):
        T = Delaunay(X).simplices
        c = X[T].mean(1)
        a, b, d = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
        area = (b - a)[:, 0] * (d - a)[:, 1] - (b - a)[:, 1] * (d - a)[:, 0]
        T = np.where((area < 0)[:, None], T[:, ::-1], T)
        return T[inside(c, B) & (np.abs(area) > 1e-3 * h * h)]
    m = len(fixed)
    for _ in range(rounds if len(G) else 0):
        X = np.vstack([fixed, G])
        T = tri(X)
        a, b, d = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
        area = np.abs((b - a)[:, 0] * (d - a)[:, 1] - (b - a)[:, 1] * (d - a)[:, 0])
        c = (a + b + d) / 3
        num, den = np.zeros_like(X), np.zeros(len(X))
        for k in range(3):
            np.add.at(num, T[:, k], c * area[:, None])
            np.add.at(den, T[:, k], area)
        N = num[m:] / np.maximum(den[m:, None], 1e-12)
        ok = inside(N, B) & (ftree.query(N)[0] > 0.4 * h)
        G = np.where(ok[:, None], N, G)
    X = np.vstack([fixed, G])
    T = tri(X)
    used = np.zeros(len(X), bool)
    used[T] = True
    if not used[:len(B)].all():
        raise ValueError(f"{piece.name}: {int((~used[:len(B)]).sum())} outline points fell out of the mesh")
    if not used.all():
        idx = np.cumsum(used) - 1
        X, T = X[used], idx[T]
        lidx = {k: idx[v] for k, v in lidx.items()}
    # every outline edge must be a mesh edge
    E = {tuple(sorted(e)) for t in T for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    miss = [i for i in range(len(B)) if tuple(sorted((i, (i + 1) % len(B)))) not in E]
    if miss:
        raise ValueError(f"{piece.name}: outline broken at {B[miss[:3]]}")
    return X, T, index, lidx


class Garment:
    """Pieces and the seams between them. A seam is (side a, side b), each a list of (piece, edge, forward?)."""

    def __init__(self, name, spacing=0.011):
        self.name, self.h = name, spacing
        self.pieces, self.seams, self.pins, self.hold, self.laps = {}, [], [], [], []

    def add(self, piece):
        self.pieces[piece.name] = piece
        return piece

    def sew(self, a, b):
        norm = lambda s: [t if len(t) == 3 else (*t, True) for t in ([s] if isinstance(s, tuple) else s)]  # noqa: E731
        self.seams.append((norm(a), norm(b)))

    def sew_runs(self, a, b):
        """Sew one run of edges to another of any make-up: both are measured end to end, and every edge is cut where
        the other side has a corner, so the two lie together by proportion."""
        norm = lambda s: [t if len(t) == 3 else (*t, True) for t in ([s] if isinstance(s, tuple) else s)]  # noqa: E731
        a, b = norm(a), norm(b)

        def marks(side):
            L = [length(self.pieces[p].edges[e]) for p, e, _ in side]
            return np.r_[0, np.cumsum(L)] / sum(L)
        ma, mb = marks(a), marks(b)
        snap = 0.35 * self.h / max(sum(length(self.pieces[p].edges[e]) for p, e, _ in a), 1e-9)
        allm = sorted(set(ma) | set(mb))
        keep = [allm[0]]
        for m in allm[1:]:
            if m - keep[-1] > snap:
                keep.append(m)
        keep[-1] = 1.0
        out = []
        for side, marks_ in ((a, ma), (b, mb)):
            names = []
            for (p, e, f), lo, hi in zip(side, marks_[:-1], marks_[1:]):
                fr = [(m - lo) / (hi - lo) for m in keep if lo + snap < m < hi - snap]
                fr = fr if f else sorted(1 - q for q in fr)
                parts = self.pieces[p].cut_edge(e, fr)
                names += [(p, n, f) for n in (parts if f else parts[::-1])]
            out.append(names)
        if len(out[0]) != len(out[1]):
            raise ValueError(f"runs do not match: {out}")
        self.seams.append((out[0], out[1]))

    def ids(self, piece, edge):
        """Mesh indices (before welding) along an edge, whole even if it was cut into parts."""
        at = self.at[piece]
        if edge in at:
            return at[edge]
        parts = [at[k] for k in at if k.rsplit(".", 1)[0] == edge and k != edge]
        return np.concatenate([p[:-1] for p in parts[:-1]] + [parts[-1]])

    def run(self, side):
        """The joined polyline of one side of a seam, each edge in its own direction."""
        return [self.pieces[p].edges[e] if f else self.pieces[p].edges[e][::-1] for p, e, f in side]

    def counts(self):
        """Give the edges of every seam matching point counts. One-to-one seams share a count; a run of edges against
        one edge splits that edge's count by length (the single edge must then be cut at the same places: use split)."""
        for a, b in self.seams:
            if len(a) != len(b):
                raise ValueError("split the longer edge so both sides of a seam have the same number of edges")
            for (pa, ea, _), (pb, eb, _) in zip(a, b):
                A, B = self.pieces[pa], self.pieces[pb]
                n = A.count.get(ea) or B.count.get(eb) or \
                    max(1, int(round((length(A.edges[ea]) + length(B.edges[eb])) / 2 / self.h)))
                for q, e in ((A, ea), (B, eb)):
                    if q.count.get(e, n) != n:
                        raise ValueError(f"{q.name}.{e} is sewn twice with different counts")
                    q.count[e] = n

    def build(self):
        """Mesh every piece and join them: a dict of flat arrays for drape.py."""
        self.counts()
        X, T, U, owner, base, at, lines, G, prop = [], [], [], [], 0, {}, {}, [], []
        for i, (name, p) in enumerate(self.pieces.items()):
            x, t, e, l = mesh(p, p.cloth.get("spacing", self.h))
            X.append(p.place(x))
            U.append(x)
            lo, hi = p.layer(x) if p.layer else (np.zeros(len(x)), np.ones(len(x)))
            G.append(np.stack([lo, hi], 1))
            prop.append([p.cloth.get(k, d) for k, d in PROPERTIES.items()])
            T.append(t + base)
            owner.append(np.full(len(x), i))
            at[name] = {k: v + base for k, v in e.items()}
            lines[name] = {k: v + base for k, v in l.items()}
            base += len(x)
        X, U, T, owner = np.vstack(X), np.vstack(U), np.vstack(T), np.concatenate(owner)
        pairs = []
        for a, b in self.seams:
            for (pa, ea, fa), (pb, eb, fb) in zip(a, b):
                ia, ib = at[pa][ea], at[pb][eb]
                pairs.append(np.stack([ia if fa else ia[::-1], ib if fb else ib[::-1]], 1))
        pairs = np.vstack(pairs) if pairs else np.zeros((0, 2), int)
        self.at, self.lines_at = at, lines
        return dict(x=X, uv=U, tri=T, owner=owner, seams=pairs[pairs[:, 0] != pairs[:, 1]], names=list(self.pieces),
                    gap=np.vstack(G), cloth=np.array(prop, float))
