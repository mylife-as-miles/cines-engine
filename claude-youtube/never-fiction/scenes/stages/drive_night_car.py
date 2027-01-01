"""A small, ordinary five-door hatchback, invented: no make, no badge, no number, blank plates, lamps off, nobody in it.

Built at the origin facing +X (+Y is the car's left, z = 0 the ground), at a real supermini's size, all parts under one
empty. The body is one smooth skin: control lines round the car (sill, bumper, waist, shoulder, bonnet, glass base) with a
cubic B-spline through them, sampled about every 9 mm. Panels, glass, lamps and wheel arches are then cut out of that skin
along drawn outlines and given rolled edges, so the gaps are real gaps and reflections run on across them.

    car(name, spec, mats)     spec: HERS (pale blue, a few years old) | RED (a little shorter and rounder)
"""
import math

import bpy
import numpy as np

import drive_night_geo as g
from drive_night_geo import Parts, Sheet, bspline_rows, grid_normals, grid_quads, outline, pchip, sdf, smooth

HERS = dict(
    L=3.72, hw=0.830, axf=1.165, axr=-1.265, r=0.292, tw=0.172, arch=0.338, archz=0.305,
    # shoulder height and lower edge along the car
    zs=([-1.80, -1.60, -1.20, -0.60, 0.0, 0.60, 0.90, 1.20, 1.50, 1.72], [1.005, 1.000, 0.985, 0.965, 0.948, 0.932, 0.912, 0.868, 0.800, 0.742]),
    zb=([-1.80, -1.50, -1.00, 0.0, 1.0, 1.5, 1.8], [0.275, 0.255, 0.205, 0.188, 0.192, 0.198, 0.195]),
    # rows of the skin from the lower lip to the shoulder: height 0..1, front end, rear end, half width
    v=[-0.05, 0.00, 0.10, 0.28, 0.45, 0.62, 0.80, 0.92, 1.00],
    xf=[1.640, 1.735, 1.805, 1.850, 1.862, 1.846, 1.800, 1.748, 1.680],
    xr=[-1.640, -1.720, -1.790, -1.848, -1.860, -1.842, -1.806, -1.788, -1.770],
    w=[0.680, 0.748, 0.790, 0.812, 0.824, 0.831, 0.826, 0.812, 0.788],
    # bonnet and ledge rows from the shoulder in to the glass base: 0 shoulder .. 1 glass base
    ledge=[0.16, 0.50, 0.85, 1.0], bonnet_crown=0.034,
    base=dict(xf=1.015, xr=-1.722, w=0.716, zf=0.957, zr=1.012), top=dict(xf=0.215, xr=-1.470, w=0.583, zf=1.428, zr=1.418, zm=1.436),
    roof=1.522, glass_bow=0.020,
)
RED = dict(HERS, L=3.60, hw=0.815,
           zs=([-1.80, -1.60, -1.20, -0.60, 0.0, 0.60, 0.90, 1.20, 1.50, 1.72], [1.000, 0.998, 0.985, 0.966, 0.950, 0.934, 0.920, 0.888, 0.832, 0.780]),
           xf=[1.580, 1.660, 1.725, 1.780, 1.798, 1.788, 1.752, 1.706, 1.640], xr=[-1.600, -1.670, -1.735, -1.790, -1.802, -1.788, -1.752, -1.730, -1.706],
           axf=1.130, axr=-1.215,
           w=[0.665, 0.735, 0.776, 0.798, 0.810, 0.816, 0.811, 0.796, 0.770],
           base=dict(xf=0.985, xr=-1.655, w=0.700, zf=0.965, zr=1.010), top=dict(xf=0.200, xr=-1.370, w=0.560, zf=1.415, zr=1.400, zm=1.428), roof=1.510)

NF, NS, NR = 92, 250, 84                 # samples of half a ring: front end, side, rear end


def _ring(xf, xr, w, af=0.74, ar=0.56, nf=2.75, nr=3.1, barrel=0.012):
    """Half a ring in plan from the front centre round the left side to the rear centre: (NF + NS + NR, 2)."""
    def end(a, n, k):
        t = np.linspace(0, math.pi / 2, 900)
        x, y = a * np.cos(t) ** (2 / n), w * np.sin(t) ** (2 / n)
        s = np.concatenate(([0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))))
        q = np.linspace(0, s[-1], k)
        return np.interp(q, s, x), np.interp(q, s, y)
    fx, fy = end(af, nf, NF + 1)
    rx, ry = end(ar, nr, NR + 1)
    x0, x1 = xf - af, xr + ar
    sx = np.linspace(x0, x1, NS)
    m = (x0 + x1) / 2
    sy = np.full(NS, w)
    X = np.concatenate([x0 + fx[:-1], sx, (x1 - rx[::-1])[1:]])
    Y = np.concatenate([fy[:-1], sy, ry[::-1][1:]])
    Y = Y * (1 + barrel * (1 - ((X - m) / (xf - m)) ** 2) - barrel)
    Y[0] = Y[-1] = 0.0
    return X, Y


def _full(P):
    """Half rings (rows, n, 3) to whole rings: left side, then the right side back to the front."""
    Q = P[:, -2:0:-1].copy()
    Q[..., 1] *= -1
    return np.concatenate([P, Q], 1)


def skin(s):
    """The body skin: (rows, ring, 3) points, with the arcs from the front and the rear centre line."""
    C = []
    zs = lambda x: pchip(*s["zs"], x)
    zb = lambda x: pchip(*s["zb"], x)
    for v, xf, xr, w in zip(s["v"], s["xf"], s["xr"], s["w"]):
        X, Y = _ring(xf, xr, w)
        z = zb(X) + v * (zs(X) - zb(X))
        C.append(np.stack([X, Y, z], -1))
    sh = C[-1]
    b = s["base"]
    bx, by = _ring(b["xf"], b["xr"], b["w"], af=0.44, ar=0.30, nf=2.5, nr=3.2)
    bz = np.interp(bx, [b["xr"], b["xf"]], [b["zr"], b["zf"]]) * 0 + np.maximum(zs(np.minimum(bx, 0.62)) + 0.010, 0)
    bz = np.where(bx > 0.62, np.interp(bx, [0.62, b["xf"]], [float(zs(np.array([0.62]))[0]) + 0.010, b["zf"]]), bz)
    base = np.stack([bx, by, bz], -1)
    for t in s["ledge"]:
        P = sh * (1 - t) + base * t
        front = smooth(0.62, 1.05, sh[:, 0])
        P[:, 2] += s["bonnet_crown"] * 4 * t * (1 - t) * front * 0.9
        C.append(P)
    return _full(np.stack(C)), _full(base[None])[0]


def glasshouse(s, base):
    """The glasshouse and roof skin above the glass base."""
    t, half = s["top"], base[:len(base) // 2 + 1]
    tx, ty = _ring(t["xf"], t["xr"], t["w"], af=0.26, ar=0.24, nf=2.7, nr=3.0)
    tz = pchip([t["xr"], t["xr"] + 0.5, -0.35, t["xf"] - 0.3, t["xf"]], [t["zr"], t["zm"] + 0.002, t["zm"] + 0.006, t["zm"], t["zf"]], tx)
    top = np.stack([tx, ty, tz], -1)
    C = [half + np.array((0, 0, -0.02)), half]
    N = np.stack([np.zeros_like(tx), np.ones_like(tx), np.zeros_like(tx)], -1)
    out = top - half
    for k in (0.25, 0.5, 0.75, 0.92):
        P = half + out * k
        bow = s["glass_bow"] * 4 * k * (1 - k)
        ahead = smooth(0.15, 0.75, half[:, 0])
        P = P + np.stack([bow * ahead * 0.9, N[:, 1] * bow * (1 - ahead) * np.minimum(1, half[:, 1] / 0.5), bow * ahead * 0.7], -1)
        C.append(P)
    C.append(top)
    spine_x = np.clip(tx, t["xr"] + 0.20, t["xf"] - 0.16)
    zroof = lambda x: pchip([t["xr"], t["xr"] + 0.25, -0.85, -0.30, t["xf"] - 0.22, t["xf"]],
                            [t["zr"] + 0.030, s["roof"] - 0.040, s["roof"] - 0.008, s["roof"], s["roof"] - 0.036, t["zf"] + 0.030], x)
    spine = np.stack([spine_x, np.zeros_like(tx), np.zeros_like(tx)], -1)
    for k, dz in ((0.945, None), (0.86, None), (0.62, None), (0.30, None), (0.0, None)):
        P = spine * (1 - k) + top * k
        edge = np.clip(np.hypot(P[:, 1] / t["w"], np.maximum(np.abs(P[:, 0] - spine_x) / 0.24, 0) * 0), 0, 1)
        z = zroof(P[:, 0]) - 0.040 * edge ** 2.4
        ends = smooth(0.0, 0.10, np.minimum(t["xf"] - P[:, 0], P[:, 0] - t["xr"]))
        P[:, 2] = np.where(k > 0.9, np.maximum(top[:, 2] + 0.024, z * 0 + top[:, 2] + 0.024), z * ends + (1 - ends) * np.minimum(z, top[:, 2] + 0.03))
        C.append(P)
    return _full(np.stack(C))


def _sheet(C, n, z_arc=None):
    """Sample control rows into a Sheet with its coordinates as attributes."""
    P, row = bspline_rows(C, n)
    G = np.transpose(P, (1, 0, 2))                                       # (ring, rows, 3)
    N = grid_normals(G, wrap=True)
    ctr = G.reshape(-1, 3).mean(0)
    if ((G - ctr) * N).sum(-1).mean() < 0:
        N = -N
        F = grid_quads(G.shape[0], G.shape[1], wrap=True)[:, ::-1]
    else:
        F = grid_quads(G.shape[0], G.shape[1], wrap=True)
    # make the faces turn the same way as the normals
    a, b, c = G.reshape(-1, 3)[F[:, 0]], G.reshape(-1, 3)[F[:, 1]], G.reshape(-1, 3)[F[:, 2]]
    fn = np.cross(b - a, c - a)
    if (fn * N.reshape(-1, 3)[F[:, 0]]).sum(1).mean() < 0:
        F = F[:, ::-1]
    return G, N, F, row


def _arcs(G, r):
    """Distance along row r of the ring from the front centre and from the rear centre, signed (+ left), one value a point."""
    R = G[:, r]
    half = len(R) // 2
    d = np.linalg.norm(np.diff(R[:half + 1], axis=0), axis=1)
    f = np.concatenate(([0], np.cumsum(d)))
    full_f = np.concatenate([f, -f[-2:0:-1]])
    full_r = np.concatenate([f[-1] - f, -(f[-1] - f[-2:0:-1])])
    full_r[half] = 0.0
    return np.repeat(full_f[:, None], G.shape[1], 1), np.repeat(full_r[:, None], G.shape[1], 1)


ROLL = [(0.0009, 0.0003), (0.0017, 0.0011), (0.0021, 0.0022), (0.0021, 0.014)]            # a pressed panel edge
LIP = [(0.0012, 0.0004), (0.0022, 0.0016), (0.0024, 0.0035), (0.0024, 0.024)]
GAP = 0.0094                                                                               # between two cut panels; the rolled edges take 0.0042 of it back


def _far(n):
    return np.full(n, 0.25)


class Car:
    def __init__(self, name, s, M):
        self.name, self.s, self.M = name, s, M
        self.root = g.empty(name)
        self.parts = []
        self.exterior = []
        self.glass = []
        self.build()

    def add(self, ob, kind="exterior"):
        ob.parent = self.root
        self.parts.append(ob)
        if kind == "exterior":
            self.exterior.append(ob)
        elif kind == "glass":
            self.glass.append(ob)
        return ob

    def put(self, sheet, name, m, kind="exterior"):
        return self.add(sheet.obj(f"{self.name}_{name}", m), kind)

    # ------------------------------------------------------------ the body
    def build(self):
        s = self.s
        C, base = skin(s)
        G, N, F, row = _sheet(C, 11)
        # wheel arch flares: the skin swells toward each arch
        ax, az, R = (s["axf"], s["axr"]), s["archz"], s["arch"]
        side = smooth(0.55, 0.72, np.abs(G[..., 1]))
        for a in ax:
            d = np.hypot(G[..., 0] - a, G[..., 2] - az) - R
            G[..., 1] += np.sign(G[..., 1]) * side * 0.0125 * np.exp(-(np.maximum(d, 0) / 0.036) ** 2) * (d > -0.09)
        # a soft crease along the doors, and the cups behind the door handles
        zc = 0.775 + 0.03 * (-(G[..., 0]) / 1.5)
        along = smooth(-1.55, -1.1, G[..., 0]) * smooth(1.25, 0.8, G[..., 0])
        q = G[..., 2] - zc
        G[..., 1] -= np.sign(G[..., 1]) * side * along * 0.0065 * np.where(q < 0, np.exp(-(q / 0.060) ** 2), np.exp(-(q / 0.012) ** 2))
        self.handles = [(-0.255, 0.872), (-0.955, 0.892)]
        for hx, hz in self.handles:
            e = np.hypot((G[..., 0] - hx) / 0.098, (G[..., 2] - hz) / 0.036)
            G[..., 1] -= np.sign(G[..., 1]) * side * 0.016 * smooth(1.0, 0.45, e)
        N = grid_normals(G, wrap=True)
        if (N[..., 1] * np.sign(G[..., 1]) * side).mean() < 0:
            N = -N
        af, ar = _arcs(G, int(np.argmin(np.abs(row - 7))))
        V = G.reshape(-1, 3)
        sh = Sheet(V, N.reshape(-1, 3), F, dict(af=af.ravel(), ar=ar.ravel()))
        self.skin = sh
        x, y, z = V.T
        af, ar = sh.A["af"], sh.A["ar"]
        L, Rr = np.abs(y) > 0.45, x < -1.0
        n = len(V)

        def sideview(pts, left=True, right=True, xr=(-9, 9)):
            d = _far(n)
            k = L & (x > xr[0]) & (x < xr[1]) & ((y > 0) & left | (y < 0) & right)
            d[k] = sdf(x[k], z[k], outline(pts))
            return d

        arch = np.minimum(*(np.where(L & (np.abs(x - a) < 0.6), np.hypot(x - a, z - az) - R, 0.25) for a in ax))
        # front door, rear door (side view), closed at the top above the skin's edge
        door_f = [(0.775, 0.300, 0.05), (-0.395, 0.300, 0.012), (-0.395, 1.20), (0.760, 1.20), (0.775, 0.86)]
        door_r = [(-0.405, 0.300, 0.012), (-0.800, 0.300, 0.10), (-0.905, 0.480, 0.16), (-1.045, 0.672, 0.10), (-1.120, 0.80, 0.08), (-1.118, 1.20), (-0.405, 1.20)]
        dF, dR = sideview(door_f), sideview(door_r)
        # bumpers: everything below a line round each end, back to the arch
        zfb = np.interp(np.abs(af), [0, 0.45, 0.80, 1.02, 1.3], [0.600, 0.598, 0.590, 0.575, 0.560])
        fb = np.maximum(z - zfb, (s["axf"] + 0.02) - x)
        zrb = np.interp(np.abs(ar), [0, 0.60, 0.85, 1.05, 1.4], [0.662, 0.662, 0.655, 0.640, 0.620])
        rb = np.maximum(z - zrb, x - (s["axr"] - 0.02))
        # bonnet (plan), tailgate (rear view)
        bon = _far(n)
        k = (x > 0.6) & (z > 0.66)
        bon[k] = sdf(x[k], y[k], outline([(1.690, -0.50, 0.16), (1.690, 0.50, 0.16), (1.40, 0.640, 0.15), (0.95, 0.672, 0.04), (0.60, 0.672), (0.60, -0.672), (0.95, -0.672, 0.04), (1.40, -0.640, 0.15)]))
        tail = _far(n)
        k = x < -1.5
        tail[k] = sdf(ar[k], z[k], outline([(-0.560, 0.664, 0.03), (0.560, 0.664, 0.03), (0.590, 0.80, 0.10), (0.578, 1.30), (-0.578, 1.30), (-0.590, 0.80, 0.10)]))
        # lamps: outlines on the unrolled ends
        tl = _far(n)
        k = x < -1.2
        tl[k] = np.minimum(*(sdf(sg * ar[k], z[k], outline([(0.606, 0.720, 0.045), (0.800, 0.700, 0.05), (0.935, 0.770, 0.07), (0.975, 0.930, 0.05), (0.900, 0.985, 0.03), (0.606, 0.985, 0.03)])) for sg in (1, -1)))
        hl = _far(n)
        k = x > 1.1
        hl[k] = np.minimum(*(sdf(sg * af[k], z[k], outline([(0.330, 0.632, 0.03), (0.72, 0.622, 0.06), (1.000, 0.690, 0.06), (1.075, 0.800, 0.03), (0.86, 0.792, 0.08), (0.40, 0.715, 0.05)])) for sg in (1, -1)))
        flap = _far(n)
        k = (y > 0.4) & (x < -1.05)
        flap[k] = sdf(x[k], z[k], outline([(-1.425, 0.765, 0.022), (-1.285, 0.765, 0.022), (-1.285, 0.905, 0.022), (-1.425, 0.905, 0.022)]))
        rub = sideview([(0.755, 0.498, 0.012), (0.755, 0.552, 0.012), (-0.905, 0.552, 0.012), (-0.885, 0.498, 0.012)])
        sh.A.update(arch=arch, dF=dF, dR=dR, fb=fb, rb=rb, bon=bon, tail=tail, tl=tl, hl=hl, flap=flap)

        def panel(name, keep, mat, roll=ROLL, push=0.0, gap=GAP / 2, extra=None):
            """Cut a panel: keep = [(attribute, inside?), ...]; each border is held back by half a gap."""
            p = self.skin.pushed(push) if push else self.skin.copy()
            for a, ins in keep:
                p = self._cut(p, a, ins, gap)
            return self.put(p.roll(roll, edges=self._border(p)), name, mat)

        M = self.M
        panel("door_f", [("dF", True)], M["paint"])
        panel("door_r", [("dR", True), ("arch", False)], M["paint"])
        panel("bumper_f", [("fb", True), ("arch", False), ("hl", False)], M["paint_low"], push=0.004)
        panel("bumper_r", [("rb", True), ("arch", False)], M["paint_low"], push=0.007)
        panel("bonnet", [("bon", True), ("hl", False)], M["paint"])
        panel("tailgate", [("tail", True)], M["paint"])
        panel("flap", [("flap", True)], M["paint"], gap=0.0036)
        # what is left: wings, sills, rear quarters
        rest = self.skin.copy()
        for a in ("dF", "dR", "fb", "rb", "bon", "tail", "tl", "hl", "arch"):
            rest = self._cut(rest, a, False, GAP / 2 if a not in ("tl", "hl") else 0.0015)
        q = self._cut(rest, "flap", False, 0.0036)
        self.put(q.roll(ROLL, edges=self._border(q)), "wings", M["paint"])
        # black behind every gap: the same skin, sunk
        inner = self.skin.pushed(-0.013)
        inner = self._cut(inner, "arch", False, 0.004)
        self.put(inner, "gap_black", M["void"], None)
        self.arches()
        # rub strips
        p = self.skin.pushed(0.0065)
        p.A["rub"] = rub
        p = self._cut(p, "rub", True, 0.0)
        for a in ("dF", "dR"):
            pass
        for nm, a in (("f", "dF"), ("r", "dR")):
            qq = self._cut(p, a, True, 0.004)
            self.put(qq.roll([(0.002, 0.0006), (0.0034, 0.0025), (0.0036, 0.0085)], edges=self._border(qq)), f"rub_{nm}", M["black"])
        self.house(base)
        self.lamps()
        self.rear()
        self.front()
        self.wheels()
        self.cabin()

    def _cut(self, p, a, inside, gap):
        d = p.A[a]
        before = p.edge
        r = p.cut(d + gap if inside else d - gap, inside)
        r.keep_edges = True
        return r

    @staticmethod
    def _border(p):
        """All open border edges of the piece (directed, the kept face on the left)."""
        seen = {}
        for f in p.faces():
            m = len(f)
            for i in range(m):
                a, b = f[i], f[(i + 1) % m]
                if (b, a) in seen:
                    del seen[(b, a)]
                else:
                    seen[(a, b)] = True
        return list(seen)

    # ------------------------------------------------------------ lamps on the corners
    def lamps(self):
        M = self.M
        for nm, a, lens in (("tail", "tl", M["lamp_red"]), ("head", "hl", M["lamp_clear"])):
            p = self._cut(self.skin.pushed(0.0025), a, True, 0.0015)
            self.put(p.roll([(0.001, 0.0005), (0.0022, 0.0022), (0.0024, 0.012)], edges=self._border(p)), f"{nm}_lens", lens)
            b = self._cut(self.skin.pushed(-0.030), a, True, 0.006)
            self.put(b, f"{nm}_bowl", M["lamp_bowl_red"] if nm == "tail" else M["lamp_bowl"], None)
            w = self._cut(self.skin.copy(), a, True, 0.0002)
            e = self._border(w)
            loops = w.loops(e)
            B = Parts(3)
            for lp, closed in loops:
                P, Nn = w.V[lp], w.N[lp]
                m = len(lp)
                V = np.concatenate([P - Nn * 0.002, P - Nn * 0.034])
                i = np.arange(m)
                j = (i + 1) % m
                B.sheet(V, np.stack([i, j, m + j, m + i], 1), 0)
            self.add(B.obj(f"{self.name}_{nm}_wall", M["black"], shade=True), None)
            for sy in (-1, 1):
                for zz, rr in (((0.905, 0.050), (0.795, 0.030)) if nm == "tail" else ((0.700, 0.055), (0.705, 0.040))):
                    d = (1, 0, 0) if nm == "tail" else (-1, 0, 0)
                    yy = 0.715 if nm == "tail" else (0.50 if rr > 0.05 else 0.66)
                    h = self.hit((-3 if nm == "tail" else 3, sy * yy, zz), d)
                    a = np.linspace(0, math.pi / 2, 9)
                    k = -1.0 if nm == "tail" else 1.0
                    o = g.lathe(f"{self.name}_{nm}_dish", [(rr * math.sin(q) + 1e-4, -k * (0.026 + 0.022 * math.cos(q) - 0.014)) for q in a], M["lamp_bowl"], n=40, axis="x", loc=tuple(h[0]))
                    self.add(o, None)

    def arches(self):
        """Dark liners in the arches, the floor pan, mud flaps, the exhaust."""
        s, M = self.s, self.M
        B = Parts(5)
        R, az = s["arch"], s["archz"]
        for a in (s["axf"], s["axr"]):
            for sy in (-1, 1):
                th = np.linspace(math.radians(-25), math.radians(205), 40)
                y0, y1 = sy * 0.52, sy * (s["hw"] - 0.018)
                ring = np.stack([a + (R + 0.006) * np.cos(th), np.zeros(40), az + (R + 0.006) * np.sin(th)], 1)
                V = np.concatenate([ring + (0, y0, 0), ring + (0, y1, 0)])
                i = np.arange(39)
                B.sheet(V, np.stack([i, i + 1, 41 + i, 40 + i], 1), 0)
                disc = np.concatenate([[(a, y0, az)], ring + (0, y0, 0)])
                B.sheet(disc, np.stack([np.zeros(39, int), i + 1, i + 2, i + 2], 1)[:, :3].repeat([1, 1, 2], axis=1), 0)
        B.boxes([(0.0, 0, 0.215)], [(1.55, 0.66, 0.02)], 0)
        B.boxes([(s["axr"] - 0.28, 0.0, 0.262)], [(0.16, 0.50, 0.03)], 0, c=0.02)
        B.rod((s["axr"] - 0.25, -0.46, 0.235), (s["xr"][0] - 0.10, -0.46, 0.232), 0.022, 0.022, 1, n=20, caps=False)
        self.add(B.obj(f"{self.name}_under", [M["void"], M["steel"]], shade=True), None)

    # ------------------------------------------------------------ glasshouse
    def house(self, base):
        s, M = self.s, self.M
        C = glasshouse(s, base)
        G, N, F, row = _sheet(C, 9)
        V = G.reshape(-1, 3)
        up = Sheet(V, N.reshape(-1, 3), F, {})
        x, y, z = V.T
        nx, ny, nz = up.N.T
        n = len(V)
        b, t = s["base"], s["top"]
        zs = lambda q: pchip(*s["zs"], q)
        bl = lambda q: float(zs(np.array([q]))[0]) + 0.046                    # the glass line over the doors
        zt = t["zm"] - 0.030
        # the side glass as one opening, with its three panes
        open_s = [(0.560, bl(0.56), 0.03), (-0.50, bl(-0.5), 0), (-1.440, bl(-1.44) + 0.004, 0.045), (-1.345, zt - 0.026, 0.06), (-0.80, zt + 0.004, 0.3), (-0.10, zt, 0.10)]
        d_side = _far(n)
        k = (np.abs(ny) > 0.35) & (z < 1.47)
        d_side[k] = sdf(x[k], z[k], outline(open_s))
        # windscreen and rear glass, in front and rear view
        d_ws = _far(n)
        k = (nx > 0.15) & (x > 0.05)
        ws = [(-0.610, b["zf"] - 0.010, 0.05), (0.610, b["zf"] - 0.010, 0.05), (0.535, t["zf"] - 0.022, 0.07), (-0.535, t["zf"] - 0.022, 0.07)]
        d_ws[k] = sdf(y[k], z[k], outline(ws))
        d_rg = _far(n)
        k = (nx < -0.15) & (x < -1.2)
        rg = [(-0.575, b["zr"] + 0.036, 0.06), (0.575, b["zr"] + 0.036, 0.06), (0.500, t["zr"] - 0.030, 0.07), (-0.500, t["zr"] - 0.030, 0.07)]
        d_rg[k] = sdf(y[k], z[k], outline(rg))
        d_tg = _far(n)                                                        # the tailgate goes on up round the rear glass
        k = (x < -1.15)
        d_tg[k] = np.maximum(np.abs(y[k]) - np.interp(z[k], [b["zr"], t["zr"]], [0.640, 0.545]), x[k] - (t["xr"] + 0.045 - 0.18 * np.maximum(0, z[k] - t["zr"]) * 0))
        d_dr = _far(n)                                                        # the doors' frames: up to just under the roof edge
        k = (np.abs(ny) > 0.2) & (z < 1.475)
        zd = t["zm"] + 0.004
        d_dr[k] = sdf(x[k], z[k], outline([(0.735, 0.90), (0.690, 0.965, 0.05), (0.060, zd, 0.10), (-1.02, zd + 0.004, 0.08), (-1.128, 1.05, 0.1), (-1.118, 0.90)]))
        up.A.update(ws=d_ws, rg=d_rg, side=d_side, tg=d_tg, dr=d_dr)
        sh = up
        # painted roof, pillars, tailgate frame, door frames
        roof = sh.copy()
        for a in ("ws", "rg", "side", "tg", "dr"):
            roof = self._cut(roof, a, False, GAP / 2)
        self.put(roof.roll(ROLL, edges=self._border(roof)), "roof", M["paint"])
        for nm, a, holes in (("tail_frame", "tg", ("rg",)), ("door_frames", "dr", ("side", "ws"))):
            p = self._cut(sh.copy(), a, True, GAP / 2)
            for h in holes:
                p = self._cut(p, h, False, 0.0)
            if nm == "door_frames":
                p = self._seam_x(p, -0.400)
            self.put(p.roll(ROLL, edges=self._border(p)), nm, M["paint"])
        inner = sh.pushed(-0.012)
        for a in ("ws", "rg", "side"):
            inner = self._cut(inner, a, False, -0.016)
        self.put(inner, "house_lining", M["void"], None)
        # rubbers, then glass
        for a, rub, push in (("ws", 0.016, -0.002), ("rg", 0.014, -0.002), ("side", 0.013, -0.004)):
            r = sh.pushed(push - 0.001)
            r = self._cut(self._cut(r, a, True, -0.003), a, False, -rub)
            self.put(r.roll([(0.0015, 0.0006), (0.0025, 0.0030)], edges=self._border(r)), f"rubber_{a}", M["rubber"])
            gl = self._cut(sh.pushed(push - 0.0025), a, True, 0.004)
            if a == "side":
                # the black pillars between the panes
                for px, w, lean in ((-0.400, 0.052, 0.02), (-1.075, 0.020, 0.10)):
                    d = np.abs(gl.V[:, 0] - (px + lean * (gl.V[:, 2] - 1.0))) - w
                    gl.A["pil"] = d
                    post = self._cut(gl.copy(), "pil", True, 0.0).pushed(0.0022)
                    if w > 0.03:
                        post = self._seam_x(post, px)
                    self.put(post.roll([(0.0010, 0.0006), (0.0018, 0.0022)], edges=self._border(post)), f"post{int(-px * 100)}", M["black_gloss"])
                self.put(gl, "glass_side", M["glass_side"], "glass")
            else:
                self.put(gl, f"glass_{a}", M["glass_rear"] if a == "rg" else M["glass_front"], "glass")
        self.up = sh
        # the channel strips along the roof
        for sy in (-1, 1):
            xs = np.linspace(t["xf"] - 0.10, t["xr"] + 0.050, 96)
            pts = [self.drop(q, sy * (t["w"] - 0.030 - 0.012 * abs(q + 0.6) ** 2)) for q in xs]
            P = np.array(pts) + (0, 0, 0.0012)
            self.add(self.strip(f"{self.name}_ditch{sy}", P, 0.0075, 0.0035, M["rubber"]))

    def _seam_x(self, p, x0, w=0.0024):
        """A shut line across a piece at a fixed x: two halves with rolled edges."""
        p.A["sx"] = np.abs(p.V[:, 0] - x0) - w
        return self._cut(p, "sx", False, 0.0)

    def _bvh(self):
        if not hasattr(self, "_tree"):
            from mathutils.bvhtree import BVHTree
            V = np.concatenate([self.skin.V, self.up.V])
            F = [tuple(f) for f in self.skin.F.tolist()] + [tuple(f) for f in (self.up.F + len(self.skin.V)).tolist()]
            self._tree = BVHTree.FromPolygons([tuple(v) for v in V], F)
        return self._tree

    def hit(self, o, d):
        from mathutils import Vector
        p, n, _, _ = self._bvh().ray_cast(Vector(o), Vector(d).normalized(), 60.0)
        if p is None:
            return None
        n = np.array(n)
        return np.array(p), n if n @ np.array(d) < 0 else -n

    def drop(self, x, y):
        h = self.hit((x, y, 3.0), (0, 0, -1))
        return h[0]

    def strip(self, name, P, w, h, m):
        """A low half-round strip laid along points on the skin."""
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        Nn = np.array([self.hit(p + (0, 0, 0.3), (0, 0, -1))[1] for p in P])
        S = np.cross(T, Nn)
        S /= np.linalg.norm(S, axis=1, keepdims=True)
        a = np.linspace(0, math.pi, 7)
        V = np.stack([P + S * w * math.cos(t) + Nn * h * math.sin(t) for t in a], 1)
        N = np.stack([S * math.cos(t) + Nn * math.sin(t) for t in a], 1)
        return g.obj(name, g.mesh(name, V.reshape(-1, 3), grid_quads(len(P), 7), mats=m, normals=N.reshape(-1, 3), attrs={"rnd": np.full((V.size // 3, 4), 0.5)}))

    # ------------------------------------------------------------ rear and front details
    def _seat(self, o, d):
        """A frame on the skin where a ray lands: origin, and the matrix (along, up, out)."""
        p, n = self.hit(o, d)
        u = np.cross(g.UP, n)
        u /= np.linalg.norm(u)
        return p, np.stack([u, np.cross(n, u), n], 1)

    def rear(self):
        s, M = self.s, self.M
        B = Parts(9)
        # the blank plate in its shallow frame, a dark bar with the tailgate's catch over it, number plate lamps
        p, R = self._seat((-3, 0, 0.760), (1, 0, 0))
        B.boxes([p + R @ (0, 0, 0.003)], [(0.268, 0.064, 0.004)], 0, c=0.003, R=R)
        B.boxes([p + R @ (0, 0, 0.0085)], [(0.260, 0.0555, 0.0014)], 1, c=0.001, R=R)
        p, R = self._seat((-3, 0, 0.860), (1, 0, 0))
        B.boxes([p + R @ (0, 0, 0.006)], [(0.300, 0.020, 0.012)], 2, c=0.008, R=R)
        # lower bumper: black lip, two reflectors, a tow cap
        for sy in (-1, 1):
            p, R = self._seat((-3, sy * 0.52, 0.420), (1, 0, 0))
            B.boxes([p + R @ (0, 0, 0.004)], [(0.070, 0.016, 0.005)], 3, c=0.004, R=R)
        # the wiper: pivot, arm, blade lying along the foot of the glass
        p, R = self._seat((-3, 0.02, s["base"]["zr"] + 0.012), (1, 0, 0))
        B.boxes([p + R @ (0, 0, 0.012)], [(0.026, 0.020, 0.016)], 2, c=0.009, R=R)
        a = p + R @ (0, 0, 0.026)
        q1, n1 = self.hit((-3, -0.34, s["base"]["zr"] + 0.060), (1, 0, 0))
        B.beam(a, q1 + n1 * 0.022, 0.012, 0.006, 2, c=0.002, up=n1)
        pts = [self.hit((-3, yy, s["base"]["zr"] + 0.060 + 0.006 * (yy + 0.2)), (1, 0, 0)) for yy in np.linspace(-0.02, -0.44, 16)]
        P = [h[0] + h[1] * 0.008 for h in pts]
        for a_, b_ in zip(P[:-1], P[1:]):
            B.beam(a_, b_, 0.007, 0.010, 2, c=0.001, up=pts[0][1])
        # handles
        for sy in (-1, 1):
            for hx, hz in self.handles:
                h = self.hit((hx, sy * 2.0, hz + 0.055), (0, -sy, 0))
                y0 = h[0][1]
                u = np.linspace(-1, 1, 18)
                sec = np.linspace(0, 2 * math.pi, 14, endpoint=False)
                V = []
                for t in u:
                    off = 0.012 + 0.017 * (1 - t ** 4)
                    rz, ry = 0.0125 * (1 - 0.55 * t ** 6), 0.0070 * (1 - 0.45 * t ** 6)
                    V.append(np.stack([np.full(14, hx + 0.088 * t), np.full(14, y0 + sy * (off - 0.006)) + ry * np.sin(sec), hz + 0.004 + rz * np.cos(sec)], 1))
                V = np.concatenate(V)
                i, j = np.meshgrid(np.arange(17), np.arange(14), indexing="ij")
                jn = (j + 1) % 14
                Q = np.stack([i * 14 + j, i * 14 + jn, (i + 1) * 14 + jn, (i + 1) * 14 + j], -1).reshape(-1, 4)
                B.sheet(V, Q if sy < 0 else Q[:, ::-1], 4)
                for e in (0, 17):
                    B.sheet(V[e * 14:(e + 1) * 14], np.array([(0, 1, 2, 3), (0, 3, 4, 5), (0, 5, 6, 7), (0, 7, 8, 9), (0, 9, 10, 11), (0, 11, 12, 13)]), 4)
        # aerial on the roof's rear edge
        q = self.drop(s["top"]["xr"] + 0.13, 0.0)
        B.rod(q - (0, 0, 0.002), q + (0, 0, 0.014), 0.017, 0.010, 2, n=20)
        B.rod(q + (0, 0, 0.012), q + (-0.115, 0, 0.215), 0.0032, 0.0018, 2, n=8)
        self.add(B.obj(f"{self.name}_rear_parts", [M["black"], M["plate_rear"], M["black"], M["reflector"], M["paint"]], shade=True, sharp=40))
        self.spoiler()
        self.mirrors()

    def spoiler(self):
        """A small lip over the rear glass, with the high brake lamp under it."""
        s, M = self.s, self.M
        t = s["top"]
        ys = np.linspace(-0.525, 0.525, 61)
        rows = []
        for yy in ys:
            k = 1 - (abs(yy) / 0.5251) ** 5                                     # 1 in the middle, 0 at the ends
            back, lift = 0.030 + 0.062 * k, 0.15 + 0.85 * k
            x0 = t["xr"] + 0.085 - 0.05 * (yy / 0.525) ** 2
            a = self.drop(x0 + 0.075, yy)
            b = self.drop(x0 + 0.02, yy)
            sl = (b[2] - a[2]) / (b[0] - a[0])
            tip = np.array((b[0] - back - 0.012, yy, b[2] - (0.75 + 0.5 * (1 - k)) * sl * (back + 0.012) - 0.002 - 0.010 * (1 - k)))
            rows.append([a + (0, 0, 0.0005), a * 0.5 + b * 0.5 + (0, 0, 0.0035 * lift), b + (0, 0, 0.005 * lift), (b + tip) / 2 + (0, 0, 0.0075 * lift), tip + (0.006, 0, 0.0035 * lift),
                         tip + (-0.001, 0, -0.004 * lift), tip + (0.010, 0, -0.014 * lift), (b + tip) / 2 + (0.0, 0, -0.022 * lift), b + (0.015, 0, -0.030 * lift)])
        C = np.transpose(np.array(rows), (1, 0, 2))
        P, _ = bspline_rows(C, 5)
        Gd = np.transpose(P, (1, 0, 2))
        N = grid_normals(Gd)
        if N[30, 8, 2] < 0:
            N = -N
        F = grid_quads(*Gd.shape[:2])
        Vv = Gd.reshape(-1, 3)
        fn = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
        if (fn * N.reshape(-1, 3)[F[:, 0]]).sum() < 0:
            F = F[:, ::-1]
        self.put(Sheet(Vv, N.reshape(-1, 3), F, {}), "spoiler", M["paint"])
        B = Parts(2)
        p = Gd[30, -12]
        B.boxes([p + (-0.004, 0, -0.006)], [(0.010, 0.085, 0.006)], 0, c=0.003)
        self.add(B.obj(f"{self.name}_high_lamp", M["lamp_red"], shade=True))

    def mirrors(self):
        s, M = self.s, self.M
        for sy in (-1, 1):
            c = np.array((0.520, sy * (s["hw"] + 0.075), 1.000))
            # a rounded shell: a squared egg, flat at the back where the glass sits
            th, ph = np.linspace(0, math.pi, 30), np.linspace(0, 2 * math.pi, 48, endpoint=False)
            T, Ph = np.meshgrid(th, ph, indexing="ij")
            sg = lambda v, e: np.sign(v) * np.abs(v) ** e
            X = 0.066 * sg(np.cos(T), 0.8)
            Y = 0.098 * sg(np.sin(T), 0.62) * sg(np.cos(Ph), 0.72)
            Z = 0.066 * sg(np.sin(T), 0.62) * sg(np.sin(Ph), 0.72)
            X = np.where(X < -0.028, -0.028 + (X + 0.028) * 0.05, X)
            Y = Y * (1 - 0.16 * smooth(0.0, 0.066, X))
            V = np.stack([X, Y, Z], -1) + c
            Gd = V
            N = np.cross(np.gradient(Gd, axis=0), np.roll(Gd, -1, 1) - np.roll(Gd, 1, 1))
            N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
            if (N * (Gd - c)).sum() < 0:
                N = -N
            i, j = np.meshgrid(np.arange(29), np.arange(48), indexing="ij")
            jn = (j + 1) % 48
            F = np.stack([i * 48 + j, i * 48 + jn, (i + 1) * 48 + jn, (i + 1) * 48 + j], -1).reshape(-1, 4)
            Vv = Gd.reshape(-1, 3)
            fn = np.cross(Vv[F[:, 1]] - Vv[F[:, 0]], Vv[F[:, 2]] - Vv[F[:, 0]])
            if (fn * N.reshape(-1, 3)[F[:, 0]]).sum() < 0:
                F = F[:, ::-1]
            self.put(Sheet(Vv, N.reshape(-1, 3), F, {}), f"mirror{sy}", M["paint"])
            B = Parts(4)
            B.boxes([c + (-0.0305, 0, 0)], [(0.0014, 0.086, 0.054)], 0, c=0.0012, R=g.rotz(sy * 0.10))
            B.beam((0.560, sy * (s["hw"] - 0.075), 0.962), c + (0.012, -sy * 0.060, -0.040), 0.055, 0.026, 1, c=0.010)
            self.add(B.obj(f"{self.name}_mirror_parts{sy}", [M["mirror"], M["black"]], shade=True))

    def front(self):
        """The front is hardly seen in this film: a grille, a low intake, the plate, wipers."""
        s, M = self.s, self.M
        B = Parts(11)
        for zz, w, h in ((0.655, 0.28, 0.026), (0.335, 0.50, 0.048)):
            n = 15
            for yy in np.linspace(-w, w, n):
                p, R = self._seat((3, yy, zz), (-1, 0, 0))
                B.boxes([p + R @ (0, 0, 0.001)], [(w / n * 1.05, h, 0.004)], 0, c=0.002, R=R)
        p, R = self._seat((3, 0, 0.470), (-1, 0, 0))
        B.boxes([p + R @ (0, 0, 0.006)], [(0.260, 0.0555, 0.003)], 1, c=0.001, R=R)
        for y0, y1 in ((-0.50, 0.06), (0.02, 0.56)):
            a = self.hit((3, y0, s["base"]["zf"] + 0.02), (-1, 0, -0.02))
            b = self.hit((3, y1, s["base"]["zf"] + 0.055), (-1, 0, -0.02))
            if a and b:
                B.beam(a[0] + a[1] * 0.012, b[0] + b[1] * 0.012, 0.012, 0.012, 0, up=a[1])
        self.add(B.obj(f"{self.name}_front_parts", [M["black"], M["plate_front"]], shade=True, sharp=40))

    # ------------------------------------------------------------ wheels
    def wheels(self):
        s, M = self.s, self.M
        r, w = s["r"], s["tw"]
        rim = 0.182
        prof = [(rim - 0.004, -w / 2 + 0.020), (rim + 0.004, -w / 2 + 0.007), (rim + 0.010, -w / 2 - 0.002), (rim + 0.016, -w / 2 - 0.003), (rim + 0.019, -w / 2 + 0.000), (rim + 0.034, -w / 2 - 0.003),
                (rim + 0.036, -w / 2 - 0.0042), (rim + 0.039, -w / 2 - 0.0042), (rim + 0.041, -w / 2 - 0.003), (r - 0.046, -w / 2 - 0.005), (r - 0.034, -w / 2 - 0.0035), (r - 0.032, -w / 2 - 0.005),
                (r - 0.028, -w / 2 - 0.0045), (r - 0.026, -w / 2 - 0.002), (r - 0.018, -w / 2 + 0.003), (r - 0.007, -w / 2 + 0.014),
                (r - 0.001, -w / 2 + 0.030)]
        for k in (-0.045, -0.015, 0.015, 0.045):                          # four grooves round the tread
            prof += [(r, k - 0.0045), (r - 0.007, k - 0.0035), (r - 0.007, k + 0.0035), (r, k + 0.0045)]
        prof += [(a, -b) for a, b in prof[16::-1]]
        # the plastic trim: a dished disc with nine windows, cut from a polar sheet
        nr, na = 46, 288
        rr = np.linspace(0.0005, rim + 0.007, nr)
        aa = np.linspace(0, 2 * math.pi, na, endpoint=False)
        A, Rr = np.meshgrid(aa, rr, indexing="ij")
        dish = pchip([0, 0.030, 0.048, 0.085, 0.130, 0.165, 0.182, 0.190], [0.006, 0.006, 0.001, 0.004, 0.010, 0.012, 0.010, 0.002], Rr)
        ph = (A * 9 / (2 * math.pi)) % 1 - 0.5
        dish = dish + 0.0032 * np.exp(-((np.abs(ph) - 0.5) / 0.16) ** 2) * smooth(0.055, 0.09, Rr) * smooth(0.17, 0.15, Rr)
        P = np.stack([Rr * np.sin(A), dish, Rr * np.cos(A)], -1)
        N = grid_normals(P, wrap=True)
        N *= np.sign(N[..., 1:2].mean())
        F = grid_quads(na, nr, wrap=True)
        V = P.reshape(-1, 3)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        if fn[:, 1].mean() < 0:
            F = F[:, ::-1]
        hole = np.maximum(np.maximum(0.088 - Rr, Rr - 0.157), (np.abs(ph) * 2 * math.pi / 9 * Rr) - np.interp(Rr, [0.088, 0.157], [0.0095, 0.030]))
        trim = Sheet(V, N.reshape(-1, 3), F, dict(hole=hole.ravel()))
        trim = self._cut(trim, "hole", False, 0.0)
        trim = trim.roll([(0.0008, 0.0006), (0.0016, 0.0022), (0.0018, 0.010)], edges=self._border(trim), min_len=6)
        tr_me = None
        for a, steer in ((s["axf"], 0.10), (s["axr"], 0.0)):
            for sy in (-1, 1):
                e = g.empty(f"{self.name}_wheel", (a, sy * (s["hw"] - 0.020 - w / 2), r - 0.004), self.root)
                e.rotation_euler = (0, 0.37 * a + sy, 0)
                self.parts.append(e)
                t = g.lathe(f"{self.name}_tyre", prof, M["tyre"], n=72, axis="y", parent=e, sharp=40)
                d = g.lathe(f"{self.name}_drum", [(0.001, 0.0), (0.110, 0.0), (0.118, -0.008), (0.120, -0.045), (rim, -0.05), (rim + 0.002, -0.07)], M["void"], n=48, axis="y", parent=e)
                if tr_me is None:
                    o = trim.obj(f"{self.name}_trim", M["trim"], parent=e)
                    tr_me = o.data
                else:
                    o = g.obj(f"{self.name}_trim", tr_me, parent=e)
                o.location = (0, sy * (w / 2 - 0.016), 0)
                o.rotation_euler = (0, 0, 0 if sy > 0 else math.pi)
                d.location = (0, sy * (w / 2 - 0.030), 0)
                d.rotation_euler = (0, 0, 0 if sy > 0 else math.pi)
                self.parts += [t, d, o]
                self.exterior += [t, o]

    # ------------------------------------------------------------ inside: nobody
    def cabin(self):
        """Seats with their head rests, a wheel on the right, a dash, the parcel shelf: enough to see that it is empty."""
        s, M = self.s, self.M
        B = Parts(21)

        def cushion(c, h, rot=0.0, m=0, k=0.05, e=3.2):
            """A stuffed block: a superellipsoid turned about y."""
            th, ph = np.linspace(0, math.pi, 18), np.linspace(0, 2 * math.pi, 32, endpoint=False)
            T, Ph = np.meshgrid(th, ph, indexing="ij")
            sg = lambda v: np.sign(v) * np.abs(v) ** (2 / e)
            P = np.stack([h[0] * sg(np.sin(T)) * sg(np.cos(Ph)), h[1] * sg(np.sin(T)) * sg(np.sin(Ph)), h[2] * sg(np.cos(T))], -1).reshape(-1, 3)
            c_, s_ = math.cos(rot), math.sin(rot)
            P = P @ np.array(((c_, 0, -s_), (0, 1, 0), (s_, 0, c_))) + np.asarray(c, float)
            i, j = np.meshgrid(np.arange(17), np.arange(32), indexing="ij")
            jn = (j + 1) % 32
            B.sheet(P, np.stack([i * 32 + j, (i + 1) * 32 + j, (i + 1) * 32 + jn, i * 32 + jn], -1).reshape(-1, 4), m)
        for sy in (-1, 1):
            cushion((0.02, sy * 0.335, 0.500), (0.245, 0.235, 0.080), 0.10)
            cushion((-0.235, sy * 0.335, 0.805), (0.065, 0.225, 0.305), 0.22)
            cushion((-0.325, sy * 0.335, 1.195), (0.042, 0.130, 0.082), 0.20)
            for k in (-1, 1):
                B.rod((-0.300, sy * 0.335 + k * 0.055, 1.06), (-0.322, sy * 0.335 + k * 0.055, 1.17), 0.006, None, 2, n=8)
            cushion((-1.235, sy * 0.330, 1.075), (0.034, 0.120, 0.050), 0.25)
        cushion((-0.86, 0, 0.520), (0.24, 0.60, 0.075), 0.08)
        cushion((-1.155, 0, 0.790), (0.065, 0.60, 0.255), 0.28)
        B.boxes([(-1.465, 0, 1.000)], [(0.205, 0.56, 0.008)], 1, c=0.006)                                      # parcel shelf
        cushion((0.74, 0, 0.885), (0.28, 0.66, 0.085), 0.0, 1, e=4)
        cushion((0.56, -0.335, 0.945), (0.10, 0.17, 0.050), 0.0, 1, e=3)
        B.boxes([(0.0, 0.0, 0.300)], [(1.0, 0.62, 0.01)], 1)
        for sy in (-1, 1):
            B.boxes([(-0.30, sy * 0.705, 0.66)], [(0.95, 0.012, 0.28)], 1, c=0.01)
        tc = np.array((0.395, -0.335, 0.905))                                                                    # the steering wheel
        a, b = np.linspace(0, 2 * math.pi, 40, endpoint=False), np.linspace(0, 2 * math.pi, 10, endpoint=False)
        A, Bb = np.meshgrid(a, b, indexing="ij")
        rr = 0.180 + 0.014 * np.cos(Bb)
        P = np.stack([0.014 * np.sin(Bb), rr * np.cos(A), rr * np.sin(A)], -1).reshape(-1, 3)
        q = math.radians(-24)
        Ry = np.array(((math.cos(q), 0, math.sin(q)), (0, 1, 0), (-math.sin(q), 0, math.cos(q))))
        P = P @ Ry.T + tc
        i, j = np.meshgrid(np.arange(40), np.arange(10), indexing="ij")
        ii, jn = (i + 1) % 40, (j + 1) % 10
        B.sheet(P, np.stack([i * 10 + j, ii * 10 + j, ii * 10 + jn, i * 10 + jn], -1).reshape(-1, 4), 1)
        for t in (0.0, math.pi, -math.pi / 2):
            B.beam(tc, tc + Ry @ np.array((0, 0.17 * math.cos(t), 0.17 * math.sin(t))), 0.034, 0.016, 1, up=Ry @ np.array((1.0, 0, 0)))
        cushion(tc + (0.01, 0, 0), (0.030, 0.062, 0.050), q, 1)
        B.rod(tc, tc + Ry @ np.array((0.24, 0, 0)), 0.03, None, 1)
        m = self.hit((3, 0, s["top"]["zf"] - 0.055), (-1, 0, 0))
        if m:
            B.boxes([m[0] - (0.075, 0, 0.012)], [(0.012, 0.105, 0.028)], 1, c=0.010)                            # the inside mirror
        self.add(B.obj(f"{self.name}_cabin", [M["cloth"], M["cabin"], M["steel"]], shade=True, sharp=50), None)


def car(name, spec, mats):
    return Car(name, spec, mats)


def place(c, x, y, heading, ground, settle=0.006):
    """Stand the car on the ground: height, pitch and roll from the ground under its four wheels."""
    s = c.s
    h = math.radians(heading)
    f, l = np.array((math.cos(h), math.sin(h))), np.array((-math.sin(h), math.cos(h)))
    yw = s["hw"] - 0.020 - s["tw"] / 2
    z = {(a, sy): float(ground(*(np.array((x, y)) + f * a + l * sy * yw))) for a in (s["axf"], s["axr"]) for sy in (-1, 1)}
    zf, zr = (z[s["axf"], 1] + z[s["axf"], -1]) / 2, (z[s["axr"], 1] + z[s["axr"], -1]) / 2
    zl, zt = (z[s["axf"], 1] + z[s["axr"], 1]) / 2, (z[s["axf"], -1] + z[s["axr"], -1]) / 2
    wb = s["axf"] - s["axr"]
    pitch, roll = math.atan2(zf - zr, wb), math.atan2(zl - zt, 2 * yw)
    c.root.rotation_euler = (roll, -pitch, h)
    c.root.location = (x, y, zr - s["axr"] * math.sin(pitch) - settle)
    bpy.context.view_layer.update()
