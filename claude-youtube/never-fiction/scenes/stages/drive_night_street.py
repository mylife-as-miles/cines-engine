"""The ground and the street of drive_night: a road that comes up from the south-west, bends right past the house and runs
on east to a turning head; kerbs, flagged footways, the concrete drive, plots, low walls, fences, the lamp, wires, leaves.

Along the road: s metres from the start of the bend, lat metres to the left of its middle (the house side).
"""
import math

import numpy as np

import drive_night_geo as g
import drive_night_mats as mt
from drive_night_geo import Frame, Noise, Parts, smooth
from drive_night_house import backing, brick_wall

U = np.array((0.5, math.sqrt(3) / 2))                     # the way the road comes
VX = np.array((-3.0, -10.5))                              # where its two straights would meet
R, TURN = 9.0, math.radians(60)
A0 = VX - U * R * math.tan(TURN / 2)                      # the bend begins
CC = A0 + R * np.array((U[1], -U[0]))                     # its centre
ARC = R * TURN
HALF, FOOT, KERB = 2.75, 1.80, 0.125
S0, S1 = -78.0, 50.0
N1, N2, N3 = Noise(4), Noise(9), Noise(21)


def at(s, lat=0.0):
    """Point on the road plan: (…, 2)."""
    s, lat = np.broadcast_arrays(np.asarray(s, float), np.asarray(lat, float))
    th = np.clip(s, 0, ARC) / R
    c, k = np.cos(th), np.sin(th)
    d = np.stack([U[0] * c + U[1] * k, U[1] * c - U[0] * k], -1)                      # heading, turned right by th
    n = np.stack([-d[..., 1], d[..., 0]], -1)
    p = np.where((s < ARC)[..., None], CC + n * R, CC + n * R + d * (s - ARC)[..., None])
    p = np.where((s < 0)[..., None], A0 + U * s[..., None], p)
    return p + n * lat[..., None]


def lane(x, y):
    """(s, lat) of points."""
    p = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)), -1)
    q = p - A0
    s1, l1 = q @ U, q @ np.array((-U[1], U[0]))
    v = p - CC
    r = np.hypot(v[..., 0], v[..., 1])
    n0 = np.array((-U[1], U[0]))
    th = np.arctan2(n0[0] * v[..., 1] - n0[1] * v[..., 0], v @ n0)                     # turned left of the first spoke
    s2, l2 = -th * R, r - R
    e = np.array((math.cos(math.atan2(U[1], U[0]) - TURN), math.sin(math.atan2(U[1], U[0]) - TURN)))
    pe = at(ARC)
    w = p - pe
    s3, l3 = ARC + w @ e, w @ np.array((-e[1], e[0]))
    s = np.where(s1 < 0, s1, np.where(s3 > ARC, s3, s2))
    lat = np.where(s1 < 0, l1, np.where(s3 > ARC, l3, l2))
    return s, lat


# dropped kerbs: (from, to) along the road on the house side and the far side
DROPS = {1: [(4.9, 11.2), (16.6, 20.0), (25.6, 29.4), (34.6, 38.2), (-13.5, -9.5), (-28, -24)], -1: [(13, 17), (28, 32), (42, 46), (-8, -5), (-20, -16), (-36, -32)]}


def crossing(s, side):
    """1 where a drive crosses the footway."""
    k = np.zeros(np.shape(s))
    for a, b in DROPS[side]:
        k = np.maximum(k, smooth(a - 0.9, a, s) * smooth(b + 0.9, b, s))
    return k


def road_z(s, lat):
    """The road's own surface: cambered, a little uneven, sunk in the wheel tracks."""
    a = np.abs(lat)
    z = -0.062 * (a / HALF) ** 1.8
    x, y = s * 1.0, lat
    z = z + (N1.fbm(x * 0.32, y * 0.45, 3) - 0.5) * 0.030 * smooth(0, 0.6, HALF - a + 0.3)
    z = z - 0.0055 * track(s, lat)
    return z


def track(s, lat):
    w = 0.10 * (N2.at(s * 0.11, 3.1) - 0.5)
    return sum(np.exp(-((lat - c - w) / 0.23) ** 2) for c in (-1.95, -0.55, 0.62, 2.02)) * (0.75 + 0.5 * N3.at(s * 0.2, lat))


def ground(x, y):
    """Height of the ground anywhere."""
    s, lat = lane(x, y)
    a, side = np.abs(lat), np.where(lat >= 0, 1, -1)
    cr = np.where(side > 0, crossing(s, 1), crossing(s, -1))
    kt = 0.045 - 0.078 * cr
    foot = kt + (0.090 - kt) * smooth(HALF, HALF + FOOT, a) ** 0.9
    plot = 0.090 + 0.080 * smooth(HALF + FOOT, HALF + FOOT + 6.0, a)
    z = np.where(a <= HALF, road_z(s, lat), np.where(a <= HALF + FOOT, foot, plot))
    return z


# ---------------------------------------------------------------- road, kerbs, footways
PUDDLES = (                                                # (x, y, half length, half width, turn, depth): water that stands in the low places
    (-4.15, -11.15, 1.25, 0.34, 58, 0.014), (-3.15, -9.75, 1.30, 0.20, 30, 0.012), (-2.2, -12.0, 0.75, 0.30, 62, 0.010), (0.6, -9.2, 1.9, 0.26, 8, 0.013),
    (3.3, -10.3, 1.5, 0.42, 4, 0.011), (-4.9, -12.7, 0.42, 0.16, 70, 0.007), (7.6, -8.5, 2.1, 0.32, 0, 0.012), (12.5, -9.9, 1.6, 0.5, 0, 0.010), (-9.8, -19.5, 1.5, 0.4, 62, 0.011),
    (-13.0, -27.8, 1.9, 0.5, 60, 0.011), (-15.8, -36.0, 1.6, 0.45, 60, 0.011), (-19.6, -40.6, 1.2, 0.35, 60, 0.010))


GULLIES = (6.3, -14.0)                                     # where along the road its drains lie, house side


def road(cam):
    """One mesh from end to end, finest where `cam` stands close."""
    c = np.array(cam[:2], float)
    ss = [S0]
    while ss[-1] < S1:
        d = np.linalg.norm(at(ss[-1]) - c)
        ss.append(ss[-1] + min(0.40, 0.045 + 0.010 * max(0.0, d - 4.0)))
    ss = np.array(ss)
    ll = np.linspace(-HALF, HALF, 125)
    S_, L_ = np.meshgrid(ss, ll, indexing="ij")
    P = at(S_, L_)
    z = road_z(S_, L_)
    a = np.abs(L_)
    x, y = P[..., 0], P[..., 1]
    # a trench dug for a pipe and filled again: along the road, then across to the house; a second square patch
    wob = 0.03 * (N3.fbm(S_ * 2.2, L_ * 2.2, 3) - 0.5)
    tr = np.maximum(smooth(0.30, 0.27, np.abs(L_ + 1.25 + wob)) * smooth(-30.0, -29.9, S_) * smooth(17.1, 17.0, S_),
                    smooth(0.28, 0.25, np.abs(S_ - 15.2 + wob)) * smooth(-1.1, -1.0, L_))
    tr = np.maximum(tr, smooth(0.62, 0.59, np.abs(S_ - 3.3 + wob)) * smooth(0.50, 0.47, np.abs(L_ - 1.55 + wob)))
    z = z + tr * (0.005 + 0.006 * (N2.fbm(x * 1.3, y * 1.3, 2) - 0.5))
    # water: in the channels, where the noise dips, and in the places chosen for it
    w = (N2.fbm(x * 0.55 + 7, y * 0.55, 3) - 0.70) * 0.050
    w = np.maximum(w, (smooth(0.34, 0.02, HALF - a) * (0.006 + 0.024 * (N1.fbm(S_ * 0.35, L_ * 0.0 + 3, 3) - 0.46))) - 0.0008)
    for px, py, hl, hw, tn, dep in PUDDLES:
        k = math.radians(tn)
        u, v = (x - px) * math.cos(k) + (y - py) * math.sin(k), -(x - px) * math.sin(k) + (y - py) * math.cos(k)
        q = np.hypot(u / hl, v / hw) + 0.55 * (N3.fbm(x * 1.5 + 5, y * 1.5, 3) - 0.5)
        w = np.maximum(w, dep * (1 - q * q))
    w = np.maximum(w, -0.020)
    low = np.maximum(smooth(0.46, 0.26, HALF - a), smooth(0.55, 0.95, track(S_, L_)))                        # water stays in the gutter and the wheel tracks
    w = np.where(low > 0, np.minimum(w, -0.006 + 0.020 * low), -0.020)
    edge = smooth(0.95, 0.12, HALF - a)
    fr = 0.24 + 0.50 * edge + 0.22 * smooth(0.55, 0.0, np.abs(L_)) - 0.30 * track(S_, L_) + 0.55 * (N1.fbm(x * 0.20, y * 0.20, 2) - 0.5)
    z = z - np.maximum(w, 0) * 0.20
    for s0 in GULLIES:                                                                     # the iron lies in the road, with its dark below it
        q = at(s0, HALF - 0.23)
        t = at(s0 + 0.01, HALF - 0.23) - q
        t = t / np.linalg.norm(t)
        u, v = (x - q[0]) * t[0] + (y - q[1]) * t[1], -(x - q[0]) * t[1] + (y - q[1]) * t[0]
        z = np.where((np.abs(u) < 0.222) & (np.abs(v) < 0.185), z - 0.075, z)
    V = np.concatenate([P, z[..., None]], -1).reshape(-1, 3)
    me = g.mesh("road", V, g.grid_quads(*S_.shape)[:, ::-1], mats=mt.road(), shade=True,
                attrs=dict(water=w.ravel(), frost=np.clip(fr, 0, 1).ravel(), patch=tr.ravel(), track=np.clip(track(S_, L_), 0, 1).ravel()))
    o = g.obj("road", me)
    # the turning head: a disc of the same road
    k = np.linspace(0, 2 * math.pi, 73)[:-1]
    rr = np.linspace(0.01, 8.2, 26)
    Kk, Rr = np.meshgrid(k, rr, indexing="ij")
    e = at(S1)
    X, Y = e[0] + 1.5 + Rr * np.cos(Kk), e[1] + Rr * np.sin(Kk)
    V = np.stack([X, Y, np.full(X.shape, -0.030)], -1).reshape(-1, 3)
    g.obj("turning_head", g.mesh("turning_head", V, g.grid_quads(72, 26, True), mats=mt.road(), shade=True,
                                 attrs=dict(water=np.full(len(V), -0.01), frost=np.full(len(V), 0.5), patch=np.zeros(len(V)), track=np.zeros(len(V)))))
    return o


def kerbs():
    """Kerbstones, 915 mm, each a little out of line with the next; dropped where drives cross."""
    rs = np.random.RandomState(12)
    B = Parts(41)
    for side in (1, -1):
        L = 0.915 * (1.0 if side > 0 else 1.0)
        rad = R + side * (HALF + KERB / 2)
        s = S0
        while s < S1 - 1:
            curved = -0.3 < s < ARC
            step = L * (R / rad if curved else 1.0)
            a, b = s + 0.006, s + step - 0.006
            s += step
            j = np.clip(rs.normal(0, 0.0012, 4), -0.0025, 0.0025)                               # in line: the lamp grazes their faces, and a few millimetres would make every other stone black
            kt = 0.045 - 0.078 * crossing(np.array((a, b)), side) + j[:2]
            q = [at(a, side * (HALF + j[2])), at(b, side * (HALF + j[3])), at(b, side * (HALF + KERB + j[3])), at(a, side * (HALF + KERB + j[2]))]
            z = (kt[0], kt[1], kt[1] + 0.004, kt[0] + 0.004)
            P = np.array([(*p, zz) for p, zz in zip(q, z)])
            if side < 0:
                P = P[::-1]
            B.slabs(P, 0.22, 0.013 + 0.004 * rs.uniform())
    return B.obj("kerbs", mt.concrete("#96928A", 0.28, True, "kerb", 0.70, 0.12), shade=False)


CRACKED = (132, 139)                                       # two that have gone, near where one stands


def footways(near):
    """Flags, 600 x 900 (three across), sunk and tipped here and there, a broken one, one place made good with tarmac."""
    rs = np.random.RandomState(33)
    B = Parts(42)
    w = (FOOT - KERB) / 2
    for side in (1, -1):
        s, k = S0, 0
        while s < S1 - 1:
            rad = R + side * (HALF + FOOT / 2)
            step = 0.605 * (R / rad if 0 < s < ARC else 1.0)
            k += 1
            for c in range(2):
                l0 = HALF + KERB + c * w + 0.0035
                l1 = l0 + w - 0.007
                off = step * 0.5 * (c % 2)
                a, b = s + off + 0.0035, s + off + step - 0.0035
                q = [at(a, side * l0), at(b, side * l0), at(b, side * l1), at(a, side * l1)]
                z = [float(ground(*p)) for p in q]
                tip = np.clip(rs.normal(0, 0.0006, 2), -0.0012, 0.0012)                        # almost level: a step of 3 mm is a lot on a pavement
                sink = -min(abs(rs.normal(0, 0.0008)) + (0.0015 if rs.uniform() > 0.955 else 0), 0.0022)
                P = np.array([(*p, zz + sink + t) for p, zz, t in zip(q, z, (-tip[0] - tip[1], tip[0] - tip[1], tip[0] + tip[1], -tip[0] + tip[1]))])
                if rs.uniform() > 0.94 or (side > 0 and c == 1 and k in CRACKED):                                                       # cracked across
                    t0, t1 = rs.uniform(0.3, 0.7, 2)
                    m0, m1 = P[0] + (P[1] - P[0]) * t0, P[3] + (P[2] - P[3]) * t1
                    e = (P[1] - P[0]) / np.linalg.norm(P[1] - P[0]) * 0.003
                    dz = np.array((0, 0, rs.normal(0, 0.0008)))
                    r = rs.uniform(0, 1, (1, 4))
                    for q4 in ((P[0], m0 - e, m1 - e, P[3]), (m0 + e + dz, P[1] + dz, P[2] + dz, m1 + e + dz)):
                        q4 = np.array(q4)
                        B.slabs(q4 if side > 0 else q4[::-1], 0.05, 0.0016, rnd=r)
                else:
                    B.slabs(P if side > 0 else P[::-1], 0.05, 0.0014 + 0.0012 * rs.uniform())
            s += step
    B.obj("flags", mt.concrete("#8F8A80", 0.24, True, "flags", 0.62, 0.10, stains=1.0), shade=False)
    # what shows in the joints, and the land beyond
    for side in (1, -1):
        ss = np.linspace(S0, S1, 420)
        V = [(*at(q, side * l), float(ground(*at(q, side * l))) - 0.0045) for q in ss for l in (HALF + 0.05, HALF + 0.9, HALF + FOOT + 0.02)]
        F = g.grid_quads(420, 3)
        g.obj("joint_bed", g.mesh("joint_bed", V, F, mats=mt.joint_dirt(), shade=True))


def plots(hole):
    """The gardens' soil and the land further off, left open under the drive."""
    xs = np.concatenate([np.linspace(-90, -14, 24), np.linspace(-13.5, 16, 148), np.linspace(17, 90, 46)])
    ys = np.concatenate([np.linspace(-90, -30, 20), np.linspace(-29, -14, 24), np.linspace(-13.6, 2, 105), np.linspace(3, 90, 40)])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    s, lat = lane(X, Y)
    Z = ground(X, Y)
    Z = np.where(np.abs(lat) < HALF + FOOT + 0.03, np.minimum(Z, 0) - 0.20, Z - 0.012 + 0.035 * (N1.fbm(X * 1.1, Y * 1.1, 4) - 0.5))
    F = g.grid_quads(len(xs), len(ys))
    c = np.stack([X, Y], -1).reshape(-1, 2)[F].mean(1)
    keep = ~((c[:, 0] > hole[0] + 0.1) & (c[:, 0] < hole[1] - 0.1) & (c[:, 1] > hole[2]) & (c[:, 1] < hole[3]))
    return g.obj("plots", g.mesh("plots", np.stack([X, Y, Z], -1), F[keep], mats=mt.soil(), shade=True))


CARS = []                                                  # (x, y) of each car on the drive: no frost under it


def drive(x0, x1, y1, cars):
    """The drive in four bays with a joint between them, cracked at one corner, oil where the red car always stands."""
    xs = np.linspace(x0, x1, 190)
    k = np.linspace(0, 1, 230)
    X = np.repeat(xs[:, None], 230, 1)
    yb = np.array([_back_edge(x) for x in xs])
    Y = yb[:, None] + (y1 - yb[:, None]) * k[None]
    Z = ground(X, Y) + 0.004 * (N1.fbm(X * 1.6, Y * 1.6, 3) - 0.5)
    lines = [[(0.12, -9.0), (0.12, 0.2)], [(x0, -3.15), (x1, -3.12)], [(0.12, -1.9), (0.5, -2.1), (0.82, -1.95), (1.3, -2.45), (1.75, -2.52), (2.1, -3.12)],
             [(-2.6, -5.0), (-2.1, -4.85), (-1.7, -5.2), (-1.35, -5.1), (-0.9, -5.6), (-0.55, -6.3), (-0.6, -7.2)], [(-1.35, -5.1), (-1.1, -4.3), (-1.28, -3.14)]]
    d = np.full(X.shape, 1.0)
    for i, ln in enumerate(lines):
        ln = np.array(ln, float)
        if i > 1:
            ln = g.spline(ln, 10, False)
            ln = ln + 0.020 * np.stack([N2.fbm(ln[:, 0] * 9, ln[:, 1] * 9, 3) - 0.5, N3.fbm(ln[:, 0] * 9, ln[:, 1] * 9, 3) - 0.5], 1)
        d = np.minimum(d, np.abs(g.line_dist(X, Y, ln)) - (0.004 if i < 2 else 0.0))
    Z = Z - 0.006 * smooth(0.016, 0.004, d)
    Z = Z + 0.003 * ((X > 0.12) * 1.0 - 0.5) * (Y > -3.13) - 0.002 * (X < 0.12) * (Y < -3.13)
    oil = np.zeros(X.shape)
    for px, py, r in ((1.75, -1.9, 0.30), (1.62, -2.1, 0.20), (-0.5, -2.6, 0.17), (1.9, -3.9, 0.15), (-0.8, -5.3, 0.13)):
        oil = np.maximum(oil, smooth(1.3, 0.3, np.hypot(X - px, (Y - py) * 0.8) / r + 0.8 * (N3.fbm(X * 4, Y * 4, 3) - 0.5)))
    fr = 0.60 + 0.35 * (N2.fbm(X * 0.5, Y * 0.5, 3) - 0.5)
    for cx, cy in cars:
        q = np.maximum(np.abs(X - cx) / 0.86, np.abs(Y - cy) / 1.92)
        fr = fr * smooth(0.86, 1.20, q + 0.25 * (N1.fbm(X * 1.7, Y * 1.7, 3) - 0.5))
    for cx, _ in cars[:1]:                                                                  # the last car in: its tyres pressed the frost down
        for o in (-0.70, 0.70):
            fr = fr - 0.34 * np.exp(-((X - cx - o) / 0.085) ** 2) * smooth(-4.2, -5.6, Y)
    fr = fr + 0.25 * smooth(0.0, -0.5, Y - y1) * 0
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    o = g.obj("drive", g.mesh("drive", V, g.grid_quads(190, 230), mats=mt.drive(), shade=True,
                              attrs=dict(frost=np.clip(fr, 0, 1).ravel(), oil=oil.ravel(), crack=np.maximum(d, 0).ravel())))
    B = Parts(44)                                                                          # the edging at its sides
    for x, sg in ((x0 - 0.03, -1), (x1 + 0.03, 1)):
        y = _back_edge(x) + 0.02
        while y < y1 - 0.3:
            n = min(y + 0.91, y1)
            z = float(ground(x, (y + n) / 2)) + 0.030
            B.box((x - 0.025, y + 0.003, z - 0.15), (x + 0.025, n - 0.003, z), 0, 0.006)
            y = n
    B.obj("edging", mt.concrete("#7C7972", 0.50, True, "edging"))
    return o


def _back_edge(x):
    """y of the back of the footway on the house side at x."""
    ss = np.linspace(-2.0, 25.0, 1400)
    p = at(ss, HALF + FOOT)
    return float(np.interp(x, p[:, 0], p[:, 1]))


def gully(s, side=1):
    """A road gully in the channel: frame, bars, black water."""
    p, q = at(s, side * (HALF - 0.23)), at(s + 0.01, side * (HALF - 0.23))
    t = (q - p) / np.linalg.norm(q - p)
    zz = lambda ds, dl: float(road_z(np.array(s + ds), np.array(side * (HALF - 0.23 + dl))))         # it lies in the plane of the road: along it, and with its fall
    a, b = (zz(0.24, 0) - zz(-0.24, 0)) / 0.48, (zz(0, 0.20) - zz(0, -0.20)) / 0.40
    fr = Frame((*p, zz(0, 0) - 0.001), (t[0], t[1], a), (-t[1] * side, t[0] * side, b))
    B = Parts(45)
    for a, b in (((-0.24, -0.20, -0.05), (0.24, -0.165, 0.0)), ((-0.24, 0.165, -0.05), (0.24, 0.20, 0.0)), ((-0.24, -0.165, -0.05), (-0.20, 0.165, 0.0)), ((0.20, -0.165, -0.05), (0.24, 0.165, 0.0))):
        B.box(a, b, 0, 0.004, fr)
    for u in np.linspace(-0.168, 0.168, 8):
        B.box((u - 0.011, -0.165, -0.04), (u + 0.011, 0.165, -0.003), 0, 0.003, fr)
    B.box((-0.2, -0.012, -0.035), (0.2, 0.012, -0.006), 0, 0.002, fr)
    B.box((-0.2, -0.165, -0.06), (0.2, 0.165, -0.05), 1, 0.001, fr)
    return B.obj("gully", [mt.cast_iron(), mt.dark(0.001)])


def manhole(s, lat):
    """An iron cover with a pattern of studs, in its worn frame."""
    p = at(s, lat)
    z = float(road_z(np.array(s), np.array(lat))) + 0.003
    o = g.lathe("manhole", [(0.001, 0.0), (0.285, 0.0), (0.288, -0.008), (0.293, -0.008), (0.296, 0.001), (0.338, 0.001), (0.342, -0.02)], mt.cast_iron(), 72, (*p, z))
    B = Parts(46)
    C, H = [], []
    for i in range(-9, 10):
        for j in range(-9, 10):
            x, y = i * 0.029 + (j % 2) * 0.0145, j * 0.0255
            if math.hypot(x, y) < 0.262:
                C.append((p[0] + x, p[1] + y, z + 0.001))
                H.append((0.0095, 0.0095, 0.0035))
    B.boxes(C, H, 0, 0.002, R=g.rotz(0.6))
    B.obj("manhole_studs", mt.cast_iron())
    return o


# ---------------------------------------------------------------- walls and fences
def low_wall(path, h, kind="red", seed=5, coping="edge", pier=()):
    """A half-brick-thick garden wall along a path [(x, y), ...], bricks on both faces, a coping, piers at some corners."""
    B = Parts(seed)
    for i, (a, b) in enumerate(zip(path[:-1], path[1:])):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        t = (b - a) / L
        n = np.array((-t[1], t[0]))
        z = min(float(ground(*a)), float(ground(*b))) - 0.10
        hh = h + 0.10
        k = int(round(hh / 0.075)) * 0.075
        for sg in (1, -1):
            o = a + n * sg * 0.055
            f = Frame((*o, z), (t[0], t[1], 0), (n[0] * sg, n[1] * sg, 0))
            brick_wall(B, f, 0, L, 0, k, m=0, seed=seed + i + sg)
            backing(B, f, 0, L, 0, k, m=1)
        f = Frame((*a, z), (t[0], t[1], 0), (n[0], n[1], 0))
        for e in (0.0, L):
            B.box((e - 0.004, -0.05, 0), (e + 0.004, 0.05, k), 1, 0.002, f)
        rs = np.random.RandomState(seed + 70 + i)
        if coping == "edge":                                                                  # bricks on edge
            m = int(round(L / 0.075))
            C = [f((q + 0.5) * L / m, rs.normal(0, 0.0015), k + 0.055 + rs.normal(0, 0.0015)) for q in range(m)]
            B.boxes(C, [(L / m / 2 - 0.005, 0.108, 0.052)], 0, rs.uniform(0.003, 0.006, m), R=f.M)
            B.box((0, -0.10, k), (L, 0.10, k + 0.092), 1, 0.001, f)
        else:                                                                                 # cast slabs with a fall
            m = max(1, int(round(L / 0.6)))
            for q in range(m):
                B.box((q * L / m + 0.004, -0.095, k + 0.008), ((q + 1) * L / m - 0.004, 0.095, k + 0.055), 2, 0.010, f)
    for (x, y), hp in pier:
        z = float(ground(x, y)) - 0.1
        k = int(round((hp + 0.1) / 0.075)) * 0.075
        for d, u, L in (((0, -1), (1, 0), 0.3375), ((0, 1), (1, 0), 0.3375), ((1, 0), (0, 1), 0.3375), ((-1, 0), (0, 1), 0.3375)):
            o = np.array((x, y)) + np.array(d) * 0.16875 - np.array(u) * L / 2
            f = Frame((*o, z), (*u, 0), (*d, 0))
            brick_wall(B, f, 0, L, 0, k, m=0, seed=seed + 31 + int(d[0] * 2 + d[1]))
            backing(B, f, 0, L, 0, k, m=1)
        B.box((x - 0.205, y - 0.205, z + k), (x + 0.205, y + 0.205, z + k + 0.05), 2, 0.014)
        B.box((x - 0.15, y - 0.15, z + k + 0.05), (x + 0.15, y + 0.15, z + k + 0.068), 2, 0.016)
    return B.obj("low_wall", [mt.brick(kind), mt.mortar(), mt.concrete("#8B877E", 0.55, True, "sill")])


def fence(path, h=1.80, bay=1.83, seed=8, boards=True, base=True):
    """Concrete posts, gravel boards, feather-edge boards with a capping rail."""
    rs = np.random.RandomState(seed)
    B = Parts(seed)
    for a, b in zip(path[:-1], path[1:]):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        t = (b - a) / L
        n = np.array((-t[1], t[0]))
        m = max(1, int(round(L / bay)))
        for i in range(m + 1):
            p = a + t * L * i / m
            f = Frame((*p, float(ground(*p))), (*t, 0), (*n, 0))
            lean = rs.normal(0, 0.006)
            B.beam(f(0, 0, -0.1), f(lean, 0, h + 0.09), 0.095, 0.105, 1, c=0.012, up=(n[0], n[1], 0))
            if i == m:
                break
            z1 = h + rs.normal(0, 0.012)
            x0, x1 = 0.055, L / m - 0.055
            B.box((x0, -0.022, 0.0), (x1, 0.022, 0.15), 1, 0.005, f)
            k = int((x1 - x0) / 0.106)
            w = (x1 - x0) / k
            u = x0 + (np.arange(k) + 0.5) * w
            C = [f(q, 0.012 + rs.normal(0, 0.0015), (0.155 + z1) / 2 + rs.normal(0, 0.004)) for q in u]
            ang = rs.normal(0.085, 0.012, k)
            Rm = np.stack([np.array(((math.cos(q), -math.sin(q), 0), (math.sin(q), math.cos(q), 0), (0, 0, 1))) for q in ang])
            B.boxes(C, [(w / 2 + 0.010, 0.0065, (z1 - 0.155) / 2)], 0, 0.002, R=f.M @ Rm)
            for z in (0.40, 1.0, h - 0.18):
                B.box((x0, -0.055, z - 0.035), (x1, -0.012, z + 0.035), 0, 0.005, f)
            B.box((x0 - 0.02, -0.035, z1), (x1 + 0.02, 0.045, z1 + 0.028), 0, 0.006, f)
    return B.obj("fence", [mt.timber(), mt.concrete("#85817A", 0.52, True, "post")])


def gate(x, y0, w=1.15, h=1.75, seed=4):
    """A ledged side gate between the house and the fence."""
    B = Parts(seed)
    f = Frame((x, y0, float(ground(x, y0))), (1, 0, 0), (0, -1, 0))
    for u in (-0.05, w + 0.05):
        B.beam(f(u, 0, -0.05), f(u, 0, h + 0.12), 0.09, 0.09, 0, c=0.008, up=(0, 1, 0))
    k = 11
    for i in range(k):
        B.box((i * w / k + 0.003, 0.0, 0.06), ((i + 1) * w / k - 0.003, 0.018, h + B.rs.normal(0, 0.003)), 0, 0.003, f)
    for z in (0.25, h / 2, h - 0.2):
        B.box((0.03, -0.03, z - 0.05), (w - 0.03, 0.0, z + 0.05), 0, 0.004, f)
    B.rod(f(w - 0.10, 0.02, 1.0), f(w - 0.10, 0.045, 1.0), 0.030, None, 1, 18)
    B.boxes([f(w - 0.10, 0.05, 1.0)], [(0.05, 0.008, 0.010)], 1, c=0.003)
    for z in (0.35, h - 0.35):
        B.box((0.0, 0.018, z - 0.016), (0.40, 0.024, z + 0.016), 1, 0.002, f)
    return B.obj("gate", [mt.timber("#564A3E"), mt.metal_painted()])


# ---------------------------------------------------------------- the lamp, poles, wires
def lamp(x, y, toward, h=5.45, number=0):
    """A street lamp: a tube with a wider foot and its little door, a short arm, a flat lantern. Returns where its light is."""
    z = float(ground(x, y)) - 0.02
    t = np.array(toward, float)
    t = t / np.linalg.norm(t)
    B = Parts(50 + number)
    B.rod((x, y, z - 0.05), (x, y, z + 1.25), 0.070, 0.070, 0, 26)
    B.rod((x, y, z + 1.25), (x, y, z + 1.32), 0.070, 0.040, 0, 26)
    B.rod((x, y, z + 1.32), (x + t[0] * 0.02, y + t[1] * 0.02, z + h - 0.06), 0.040, 0.034, 0, 22)
    f = Frame((x, y, z), (-t[1], t[0], 0), (t[0], t[1], 0))
    B.box((-0.042, 0.055, 0.45), (0.042, 0.073, 0.98), 0, 0.006, f)                                # the door, its lock
    B.rod(f(0, 0.073, 0.90), f(0, 0.079, 0.90), 0.010, None, 1, 12)
    arm = [(x + t[0] * d, y + t[1] * d, z + h + q) for d, q in ((0.02, -0.10), (0.05, 0.0), (0.16, 0.055), (0.34, 0.075), (0.62, 0.085))]
    g.tube("lamp_arm", g.spline(arm, 8, False), 0.024, mt.galvanised())
    c = np.array((x + t[0] * 0.86, y + t[1] * 0.86, z + h + 0.085))
    fl = Frame(c, (t[0], t[1], 0), (-t[1], t[0], 0))
    k = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    sg = lambda v, e: np.sign(v) * np.abs(v) ** e
    rings = [np.stack([0.30 * q * sg(np.cos(k), 0.55), 0.125 * q * sg(np.sin(k), 0.62), np.full(40, zz)], 1) for q, zz in ((0.97, -0.030), (1.0, -0.018), (0.98, 0.012), (0.82, 0.042), (0.40, 0.058))]
    B.loft([fl.pts(r) for r in rings], 0, (False, True))
    B.loft([fl.pts(np.stack([0.30 * q * sg(np.cos(k), 0.55), 0.125 * q * sg(np.sin(k), 0.62), np.full(40, zz)], 1)) for q, zz in ((0.95, -0.030), (0.88, -0.024), (0.84, -0.012))], 1, (False, False))
    B.obj("lamp_post", [mt.galvanised(), mt.metal_painted("#2A2D31", 0.4)], shade=True, sharp=35)
    return c + (0, 0, -0.022), fl


def pole(x, y, h=8.2, seed=2):
    """A wooden pole with its ring of drop wires and steps."""
    z = float(ground(x, y))
    B = Parts(seed)
    lean = np.array((0.05, -0.02))
    top = np.array((x + lean[0], y + lean[1], z + h))
    B.rod((x, y, z - 0.2), top, 0.135, 0.095, 0, 20)
    B.rod(top, top + (0, 0, 0.03), 0.10, 0.06, 0, 20)
    for i in range(7):
        zz = 2.6 + i * 0.45
        s = 1 if i % 2 else -1
        p = np.array((x, y, z)) + (top - (x, y, z)) * zz / h
        B.rod(p + (0, s * 0.10, 0), p + (0, s * 0.27, 0.01), 0.008, None, 1, 8)
    k = top - (0, 0, 0.30)
    for a in np.linspace(0, 2 * math.pi, 8, endpoint=False):
        B.rod(k + (0.11 * math.cos(a), 0.11 * math.sin(a), 0), k + (0.19 * math.cos(a), 0.19 * math.sin(a), 0.02), 0.011, None, 1, 8)
    B.boxes([(x + 0.12, y - 0.02, z + 3.4)], [(0.05, 0.10, 0.16)], 1, c=0.012)
    B.obj("pole", [mt.timber("#3F342A", (30, 30, 1.2), 0.5), mt.galvanised("#6E7378")], shade=True, sharp=40)
    return k


def wires(pairs, r=0.0042):
    """Drop wires: [(from, to, sag), ...]."""
    m = mt.plastic("#17181B", 0.55, 0.80)
    g.tube("wires", [g.sag(a, b, d, 30) for a, b, d in pairs], r, m, res=1)


# ---------------------------------------------------------------- leaves on the ground
def leaves(spots, seed=6):
    """Dead leaves, curled, frozen where they lie: [(x, y, spread, count), ...]."""
    rs = np.random.RandomState(seed)
    u = np.linspace(-1, 1, 7)
    half = np.array((0.02, 0.40, 0.78, 1.0, 0.86, 0.50, 0.03))
    V, Q, Rn, E = [], [], [], []
    n = 0
    for x, y, sp, cnt in spots:
        for _ in range(cnt):
            px, py = rs.normal(x, sp), rs.normal(y, sp)
            sz = rs.uniform(0.020, 0.042)
            a, curl, tilt = rs.uniform(0, 2 * math.pi), rs.uniform(0.15, 1.1), rs.normal(0, 0.35, 2)
            P = []
            for uu, w in zip(u, half):
                for s in (-1, 0, 1):
                    yy = s * w * 0.50
                    P.append((uu * sz, yy * sz, sz * (0.34 * curl * uu * uu + 0.55 * curl * abs(yy) ** 1.5 * 2)))
            P = np.array(P)
            c, k = math.cos(a), math.sin(a)
            P[:, 2] += P[:, 0] * tilt[0] * 0.5 + P[:, 1] * tilt[1] * 0.5
            P = P @ np.array(((c, k, 0), (-k, c, 0), (0, 0, 1)))
            P[:, 2] -= P[:, 2].min()
            P += (px, py, float(ground(px, py)) + 0.0015)
            V.append(P)
            Q += [(n + i * 3 + j, n + (i + 1) * 3 + j, n + (i + 1) * 3 + j + 1, n + i * 3 + j + 1) for i in range(6) for j in range(2)]
            Rn.append(np.repeat(rs.uniform(0, 1, (1, 4)), 21, 0))
            E.append(np.tile((1.0, 0.0, 1.0), 7))
            n += 21
    me = g.mesh("leaves", np.concatenate(V), np.array(Q), mats=mt.leaf("dead"), attrs={"rnd": np.concatenate(Rn), "edge": np.concatenate(E)}, shade=True)
    return g.obj("leaves", me)
