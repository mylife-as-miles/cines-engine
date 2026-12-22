"""The valley round the house: three ridge layers of low bare hills, and what the long lens (road_far) looks across.

Hills: three separate rings of ridges round the lot, their crests about 2, 6 and 12-15 km from the road_far lens,
each with its own skyline and its own aerial haze (camera rays mix toward that layer's air colour: the near ridge
0.3 at the crest to 0.6 at its foot, the middle 0.55-0.78, the far 0.78-0.9), so a long lens sees three layers
stepping paler behind each other. The near ring opens toward the south-south-west: that is the valley the road_far
camera looks up. The rings' bases sit under the valley floor.

road_far: the camera crouches on a low bench (2 m above the house's ground, about 3.4 m above the valley floor)
about 520 m south-south-west of the house, eye 0.75 m above the bench, looking level up the valley with a 135 mm
lens (lens shift puts the horizon low, so the sky is two thirds of the frame and the poles stay vertical). The
house stands on its low rise (house_exterior_set.terrain), straddling the horizon against the hazed foot of the
near hills, small and pale yellow a third of the way in, the lit streetlamp on its pole beside it. In front of the lens: soft dry bunchgrass along the bottom and one
old fence line of four wooden posts 3 m apart receding diagonally on the right with two slack wires (all out of
focus); then the valley floor with irregular sagebrush clumps, two field fences, a gravel track; the county road's
poles; two neighbours of other kinds well off the house's line (a single-
wide mobile home far behind on the left, a metal shed on the right); junipers only on the near ridge.
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import house_exterior_mats as mt
import house_exterior_veg as veg

M = mt.M

# ---------------------------------------------------------------- the long-lens view
HOUSE_REF = (0.5, 12.0)                     # where the camera looks: the front wall, between door and basement window
FAR_AZ = math.radians(-112.0)               # azimuth from the house to the camera (south-south-west)
FAR_DIST = 520.0                            # 900 m until the colour pass: the house is 1.7 times larger in the frame now
BENCH_H = 2.0
EYE = 0.75
FAR_LENS = 135.0
CAM_XY = (HOUSE_REF[0] + FAR_DIST * math.cos(FAR_AZ), HOUSE_REF[1] + FAR_DIST * math.sin(FAR_AZ))
CAM_Z = BENCH_H + EYE
_V = Vector((HOUSE_REF[0] - CAM_XY[0], HOUSE_REF[1] - CAM_XY[1], 0.0)).normalized()   # forward (level)
_R = Vector((_V.y, -_V.x, 0.0))                                                      # right
HFOV = 2 * math.atan(18.0 / FAR_LENS)
A_LO, A_HI = -HFOV / 3.0, HFOV * 2.0 / 3.0  # the frame in angle from the house line (house a third in from the left)
ROAD_CLEAR = 5.2


def local(s, t, z=0.0):
    """Camera-local ground coords (s forward, t right of the view line) to world."""
    return (CAM_XY[0] + _V.x * s + _R.x * t, CAM_XY[1] + _V.y * s + _R.y * t, z)


def local_np(s, t):
    s = np.asarray(s, float)
    t = np.asarray(t, float)
    return CAM_XY[0] + _V.x * s + _R.x * t, CAM_XY[1] + _V.y * s + _R.y * t


def to_local(x, y):
    dx, dy = np.asarray(x, float) - CAM_XY[0], np.asarray(y, float) - CAM_XY[1]
    return dx * _V.x + dy * _V.y, dx * _R.x + dy * _R.y


def road_far_camera(third=1.0 / 3.0, horizon_from_bottom=0.15):
    """Level camera with the house `third` of the way in from the left and the horizon low via lens shift."""
    off = (third - 0.5) * HFOV                       # house left of centre: turn the aim right by -off
    a = math.atan2(_V.y, _V.x) + off                 # rotating the aim counter-clockwise moves the house right
    aim = (CAM_XY[0] + 100 * math.cos(a), CAM_XY[1] + 100 * math.sin(a), CAM_Z)
    shift_y = (0.5 - horizon_from_bottom) * (36.0 * 9 / 16) / 36.0
    return dict(loc=(CAM_XY[0], CAM_XY[1], CAM_Z), aim=aim, lens=FAR_LENS, shift_y=shift_y, focus="wall_front_0",
                fstop=4.0)


# ---------------------------------------------------------------- hills: three layers
BASE = -2.6
LAYERS = [
    # r_in, r_crest, r_out (from the house), crest min, max, back (crest fraction kept at r_out), seed, opens toward
    # the camera, haze at the crest, haze at the foot
    (700.0, 1150.0, 1900.0, 12.0, 36.0, 0.3, 21, True, 0.30, 0.60),
    (3000.0, 4600.0, 6500.0, 55.0, 118.0, 0.5, 22, False, 0.55, 0.78),
    (9000.0, 12500.0, 17000.0, 330.0, 500.0, 0.8, 23, False, 0.78, 0.90),
]
NA, NR = 2880, 30
_CREST = {}


def _profile(rng, na, freqs):
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    p = np.zeros(na)
    for f, a in freqs:
        p += a * np.sin(f * ang + rng.uniform(0, 2 * math.pi))
    return (p - p.min()) / (p.max() - p.min())


def _layer(k):
    """Crest height and crest radius per angle for one ring (cached)."""
    if k in _CREST:
        return _CREST[k]
    r0, rc, r1, hmin, hmax, back, seed, opens, _kt, _kf = LAYERS[k]
    ang = np.linspace(0, 2 * math.pi, NA, endpoint=False)
    rng = np.random.RandomState(seed)
    prof = _profile(rng, NA, ((2, 1.0), (3, 0.8), (5, 0.55), (8, 0.4), (13, 0.28), (21, 0.16), (37, 0.09),
                              (61, 0.05), (97, 0.03), (151, 0.018), (233, 0.011), (377, 0.006)))
    # skyline relief at the scale a long lens sees: ridged noise round the ring (peaks and saddles a few degrees
    # apart), so each layer's skyline rises and dips across the frame instead of running flat
    Nk = veg.Noise2(seed + 7)
    R = {0: 9.0, 1: 13.0, 2: 18.0}[k]
    ridged = 1.0 - np.abs(2.0 * Nk.fbm(np.cos(ang) * R + 50.0, np.sin(ang) * R + 50.0, 4) - 1.0)
    crest = hmin + (hmax - hmin) * (0.45 * prof ** 1.2 + 0.55 * ridged ** 1.6)
    if opens:
        d = np.abs((ang - (FAR_AZ % (2 * math.pi)) + math.pi) % (2 * math.pi) - math.pi)
        crest = crest * veg.smooth(math.radians(16), math.radians(38), d)
    wob = _profile(np.random.RandomState(seed + 50), NA, ((3, 1.0), (7, 0.6), (17, 0.3), (41, 0.12))) - 0.5
    rcj = rc + wob * (rc - r0) * 0.5
    _CREST[k] = (ang, crest, rcj)
    return _CREST[k]


def _shape(k, r, j):
    r0, rc, r1, hmin, hmax, back, *_ = LAYERS[k]
    ang, crest, rcj = _layer(k)
    c, rcv = crest[j], rcj[j]
    up = veg.smooth(r0, rcv, r)
    down = 1.0 - (1.0 - back) * veg.smooth(rcv, r1, r)
    sh = np.where(r <= rcv, up, down)
    sh = sh * (1.0 - veg.smooth(r1 - 0.15 * (r1 - r0), r1, r))     # the back rim sinks under the valley floor
    return c * sh


def hills_layers():
    """The three rings. Each carries its own share of air; mt.set_time() gives each layer's air its colour (violet near,
    blue and paler behind)."""
    N = veg.Noise2(77)
    obs = []
    for k, (r0, rc, r1, hmin, hmax, back, seed, opens, k_top, k_foot) in enumerate(LAYERS):
        ang, crest, rcj = _layer(k)
        R = r0 + (r1 - r0) * np.linspace(0, 1, NR)
        RR, J = np.meshgrid(R, np.arange(NA), indexing="ij")
        H = _shape(k, RR, J)
        A = ang[J]
        X, Y = RR * np.cos(A), RR * np.sin(A)
        # gullies and spurs: a little noise on the slopes (none at the rim rows, so the rings stay closed)
        inner = (np.arange(NR)[:, None] > 0) & (np.arange(NR)[:, None] < NR - 1)
        H = H * (1.0 + 0.12 * (N.fbm(X / (rc * 0.05), Y / (rc * 0.05), 4) - 0.5) * inner)
        Z = H + BASE
        V = np.stack([X, Y, Z], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(NR - 1), np.arange(NA), indexing="ij")
        a = i * NA + j
        b = i * NA + (j + 1) % NA
        quads = np.stack([a, b, b + NA, a + NA], -1).reshape(-1, 4)
        m = mt.hills(f"hills {k}", mt.HILL)
        mt.hills_haze(m, (0.0, 0.0, 0.0), k_top, k_foot, BASE + 0.05 * hmax, BASE + 0.9 * hmax)
        M[f"hills{k}"] = m
        obs.append(veg.mesh(f"hills_{k}", V, [quads], m))
    return obs


def hill_height(x, y):
    """Height of the hill layers at ground points (max over layers), for placing junipers on the slopes."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    r = np.hypot(x, y)
    j = (np.round((np.arctan2(y, x) % (2 * math.pi)) / (2 * math.pi) * NA).astype(int)) % NA
    best = np.full(r.shape, -10.0)
    for k, L in enumerate(LAYERS):
        inside = (r > L[0]) & (r < L[2])
        h = np.where(inside, _shape(k, r, j) + BASE, -10.0)
        best = np.maximum(best, h)
    return best


# ---------------------------------------------------------------- the bench the camera stands on
_BN = veg.Noise2(91)


def _bench_profile(s, t):
    edge = 26.0 + 6.0 * np.sin(t * 0.045) + 3.0 * np.sin(t * 0.13 + 1.0)
    p = (1.0 - veg.smooth(edge, edge + 70.0, s)) * (1.0 - veg.smooth(85.0, 118.0, np.abs(t)))
    return p * (1.0 - veg.smooth(-25.0, -60.0, s))


def bench_z(s, t, st):
    s = np.asarray(s, float)
    t = np.asarray(t, float)
    x, y = local_np(s, t)
    gz = st.ground_z(x, y)
    p = _bench_profile(s, t)
    lump = 0.08 * (_BN.fbm(x / 6.0, y / 6.0, 3) - 0.5) + 0.02 * (_BN(x / 0.9, y / 0.9) - 0.5)
    return gz + (BENCH_H - gz) * p - 0.15 * (1.0 - p) + lump * p


def bench(st):
    S = np.unique(np.concatenate([np.arange(-70.0, -10.0, 5.0), np.arange(-10.0, 40.0, 0.5), np.arange(40.0, 201.0, 2.0)]))
    T = np.unique(np.concatenate([np.arange(-124.0, -20.0, 4.0), np.arange(-20.0, 30.0, 0.5), np.arange(30.0, 125.0, 4.0)]))
    SS, TT = np.meshgrid(S, T, indexing="ij")
    Z = bench_z(SS, TT, st)
    X, Y = local_np(SS, TT)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    ns, nt = len(S), len(T)
    i, j = np.meshgrid(np.arange(ns - 1), np.arange(nt - 1), indexing="ij")
    a = i * nt + j
    quads = np.stack([a, a + 1, a + nt + 1, a + nt], -1).reshape(-1, 4)
    return veg.mesh("bench", V, [quads], M["ground"])


# ---------------------------------------------------------------- dressing
def valley(st):
    """Everything the long lens sees between the bench and the house, plus the bench edge itself."""
    rng = np.random.RandomState(41)
    N = veg.Noise2(43)
    bench(st)
    scrub(st)

    # sagebrush across the valley floor in and around the view: irregular clumps 0.3-1.2 m, in drifts (noise mask),
    # bare openings between; kept clear of the sightline to the house near the house
    n = 150000
    s = 105.0 + 1300.0 * rng.uniform(0, 1, n) ** 1.6                    # denser near, where each plant is bigger
    a = rng.uniform(A_LO * 1.3, A_HI * 1.3, n)
    t = a * s
    x, y = local_np(s, t)
    patch = veg.smooth(0.35, 0.62, N.fbm(x / 70.0, y / 70.0, 4))
    fine = veg.smooth(0.3, 0.7, N(x / 9.0 + 100.0, y / 9.0))
    keep = rng.uniform(size=n) < (0.1 + 0.7 * patch) * (0.45 + 0.55 * fine) * 0.6
    keep &= ~((s > FAR_DIST - 260.0) & (s < FAR_DIST + 100.0) & (np.abs(t) < 16.0))      # the house's line stays open
    keep &= np.hypot(x, y - 16.0) > 48.0                                 # the lot's own plants are the set's
    keep &= np.abs(y) > ROAD_CLEAR
    x, y = x[keep], y[keep]
    m = len(x)
    w = np.clip(rng.lognormal(math.log(0.5), 0.35, m), 0.3, 1.2)
    h = w * rng.uniform(0.55, 0.85, m)
    z = st.ground_z(x, y)
    gold = (N.fbm(x / 40.0 + 60.0, y / 40.0, 3) > 0.56) & (rng.uniform(size=m) < 0.65)      # rabbitbrush, in drifts
    for nm, sel, mm, sd in (("sage_valley", ~gold, "sage_far", 5), ("rabbit_valley", gold, "rabbit_far", 15)):
        veg.shrubs(nm, np.column_stack([x, y, z, w, h])[sel], M[mm], seed=sd, lumps=(3, 5), sub=1)
    print(f"HOUSE far: {m} valley sage", flush=True)

    # junipers: only on the near ridge, in and around the view, thicker in the draws (noise)
    n = 9000
    ca = math.atan2(_V.y, _V.x)
    aa = ca + rng.uniform(-0.2, 0.25, n)
    dist = rng.uniform(FAR_DIST + 600.0, FAR_DIST + 2000.0, n)
    jx, jy = CAM_XY[0] + dist * np.cos(aa), CAM_XY[1] + dist * np.sin(aa)
    jz = hill_height(jx, jy)
    rr = np.hypot(jx, jy)
    ok = (jz > BASE + 3.0) & (rr > LAYERS[0][0]) & (rr < LAYERS[0][2])
    ok &= rng.uniform(size=n) < 0.02 + 0.16 * veg.smooth(0.5, 0.7, N.fbm(jx / 60.0, jy / 60.0, 3))
    jx, jy, jz = jx[ok], jy[ok], jz[ok]
    hh = rng.uniform(2.5, 4.5, len(jx))
    veg.shrubs("junipers", np.column_stack([jx, jy, jz - 0.4, hh * rng.uniform(0.8, 1.1, len(jx)), hh]), M["juniper"],
               seed=6, lumps=(5, 8), sub=1, shape="juniper", jitter=0.25)
    print(f"HOUSE far: {len(jx)} junipers", flush=True)

    # a gravel track up the valley toward the county road, curving a little, left of the house
    u = np.linspace(0.0, 1.0, 120)
    s = 110.0 + u * (FAR_DIST - 110.0 - 22.0)
    t = -9.0 - 30.0 * u * u + 6.0 * np.sin(u * 5.0)
    px, py = local_np(s, t)
    px[-1], py[-1] = px[-2], -4.6
    d = np.gradient(np.stack([px, py], -1), axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    nx_, ny_ = -d[:, 1], d[:, 0]
    V = []
    for sgn in (-1.0, 1.0):
        vx, vy = px + nx_ * 1.7 * sgn, py + ny_ * 1.7 * sgn
        V.append(np.column_stack([vx, vy, st.ground_z(vx, vy) + 0.05]))
    V = np.stack(V, 1).reshape(-1, 3)
    k = np.arange(len(u) - 1)
    veg.mesh("track", V, [np.stack([2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2], -1)], M["gravel"], smooth=False)

    # two field fences crossing the valley (wooden posts every 5 m, three wires)
    for kf, (s0, s1, t0, t1) in enumerate(((216.0, 246.0, -100.0, 110.0), (372.0, 352.0, -120.0, 100.0))):
        n = int(math.hypot(s1 - s0, t1 - t0) / 5.0)
        tops = []
        for i in range(n + 1):
            uu = i / n
            ss, tt = s0 + (s1 - s0) * uu, t0 + (t1 - t0) * uu
            x, y, _ = local(ss, tt)
            z0 = st.gzf(x, y)
            h = 1.15 + rng.uniform(-0.06, 0.06)
            ob = st.sk.cyl(f"vfence{kf}_post", 0.06, h + 0.3, (x, y, z0 + h / 2 - 0.15), M["post_wood"], verts=8)
            ob.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0)
            tops.append((x, y, h, z0))
        for wk, f in enumerate((0.35, 0.65, 0.92)):
            pts_w = []
            for i in range(len(tops) - 1):
                p0 = (tops[i][0], tops[i][1], tops[i][3] + f * tops[i][2])
                p1 = (tops[i + 1][0], tops[i + 1][1], tops[i + 1][3] + f * tops[i + 1][2])
                seg = st.sag(p0, p1, 0.04, n=4)
                pts_w += seg if not pts_w else seg[1:]
            st.wire(f"vfence{kf}_wire{wk}", pts_w, 0.003, M["wire"])

    foreground(st, rng)


# the fence line's posts: (distance, angle right of the house line), 3 m apart, all right of the shed (~0.12 rad)
FENCE_POSTS = ((11.0, 0.168), (14.0, 0.157), (17.0, 0.148), (20.0, 0.141))


def foreground(st, rng):
    """The bench edge in front of the lens: dry bunchgrass along the bottom (low on the left where the house sits,
    taller on the right), a few sage on the lip, and one old fence line of four wooden posts 3 m apart receding
    diagonally from the right edge, two slack wires catching the sky. All far out of focus at 135 mm."""
    n = 2600
    s = rng.uniform(5.0, 36.0, n)
    a = rng.uniform(A_LO * 1.1, A_HI * 1.1, n)
    t = a * s
    x, y = local_np(s, t)
    N = veg.Noise2(57)
    dens = 0.25 + 0.75 * veg.smooth(0.35, 0.6, N.fbm(x / 4.0, y / 4.0, 3))
    keep = rng.uniform(size=n) < dens * 0.5
    x, y, a = x[keep], y[keep], a[keep]
    lo = a < 0.055
    for nm, sel, hgt, sc, sd in (("grass_bench_lo", lo, (0.16, 0.36), (0.7, 1.15), 51),
                                 ("grass_bench_hi", ~lo, (0.25, 0.55), (0.85, 1.45), 52)):
        xs, ys = x[sel], y[sel]
        ss, tt = to_local(xs, ys)
        C = np.column_stack([xs, ys, bench_z(ss, tt, st)])
        veg.bunchgrass(nm, C, M["grass"], scale=sc, blades=(30, 70), height=hgt, seed=sd)
    # a few big soft clumps right at the lens, only at the two edges (never over the house or the neighbours)
    ss = np.array([4.2, 5.0, 6.1, 4.6, 5.6])
    aa = np.array([0.168, 0.15, 0.172, -0.083, -0.078])
    xs, ys = local_np(ss, aa * ss)
    veg.bunchgrass("grass_bench_tall", np.column_stack([xs, ys, bench_z(ss, aa * ss, st)]), M["grass"],
                   scale=(1.2, 1.6), blades=(50, 80), height=(0.4, 0.6), seed=54)
    sg = np.array([(14.0, 0.24), (21.0, 0.19), (31.0, 0.175)])
    xs, ys = local_np(sg[:, 0], sg[:, 0] * sg[:, 1])
    zs = bench_z(sg[:, 0], sg[:, 0] * sg[:, 1], st)
    w = np.array([0.9, 1.1, 1.0])
    veg.shrubs("sage_bench", np.column_stack([xs, ys, zs, w, w * 0.75]), M["sage"], seed=53, lumps=(5, 7), sub=2)
    # the fence line: four weathered wooden posts, 1.2 m, 3 m apart, receding toward the house's side
    tops = []
    for s0, a0 in FENCE_POSTS:
        t0 = a0 * s0
        x, y, _ = local(s0, t0)
        z0 = float(bench_z(s0, t0, st))
        h = 1.2 + rng.uniform(-0.05, 0.05)
        r = 0.065 + rng.uniform(-0.01, 0.01)
        ob = st.sk.cyl("ffence_post", r, h + 0.35, (x, y, z0 + h / 2 - 0.175), M["post_wood"], verts=12)
        ob.rotation_euler = (rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), rng.uniform(0, 3))
        tops.append((x, y, z0))
    for wk, (hz, droop) in enumerate(((1.05, 0.05), (0.55, 0.09))):
        pts_w = []
        x, y, _ = local(7.0, 0.19 * 7.0)                        # the wire runs on out of frame toward the lens
        seq = [(x, y, tops[0][2] + hz + 0.03)] + [(p[0], p[1], p[2] + hz) for p in tops]
        for i in range(len(seq) - 1):
            seg = st.sag(seq[i], seq[i + 1], droop, n=10)
            pts_w += seg if not pts_w else seg[1:]
        if wk == 1:                                             # the lower wire hangs slack past the last post
            x, y, _ = local(24.0, 0.136 * 24.0)
            end = (x, y, float(bench_z(24.0, 0.136 * 24.0, st)) + 0.05)
            pts_w += st.sag(seq[-1], end, 0.12, n=10)[1:]
        st.wire(f"ffence_wire{wk}", pts_w, 0.0035, M["wire"])


def scrub(st):
    """Sage round the lot 30-230 m out (beyond the set's own plants): irregular clumps in drifts, the texture of the
    ground in the high camera and beyond the house in the wide. Kept off the road and the set's planted areas."""
    rng = np.random.RandomState(61)
    N = veg.Noise2(63)

    def mask(x, y):
        r = np.hypot(x, y - 16.0)
        inner = ((x > -45) & (x < 45) & (y > 5.0) & (y < 46.0)) | ((x > -80) & (x < 50) & (y > -32.0) & (y < -4.5))
        m = 0.08 + 0.92 * veg.smooth(0.38, 0.62, N.fbm(x / 25.0, y / 25.0, 4))
        m = m * (r > 30.0) * (r < 230.0) * ~inner * (np.abs(y) > ROAD_CLEAR)
        for (cx, cy, rad) in ((197.8, 148.0, 8.0), (*st.NB_MOBILE, 12.0), (235.0, 38.0, 9.0)):
            m = m * veg.smooth(1.0, 6.0, np.hypot(x - cx, y - cy) - rad)
        return m * 0.9 * st._sight(x, y, 1.5)
    x, y = veg.scatter(rng, (-240.0, 240.0, -220.0, 250.0), 0.075, mask)
    n = len(x)
    w = np.clip(rng.lognormal(math.log(0.5), 0.36, n), 0.3, 1.2)
    P = np.column_stack([x, y, st.ground_z(x, y), w, w * rng.uniform(0.6, 0.95, n)])
    gold = (N.fbm(x / 18.0 + 60.0, y / 18.0, 3) > 0.55) & (rng.uniform(size=n) < 0.7)
    veg.shrubs("scrub_lot", P[~gold], M["sage_far"], seed=8, lumps=(3, 6), sub=1)
    veg.shrubs("scrub_rabbit", P[gold], M["rabbit_far"], seed=18, lumps=(4, 7), sub=1)
    # bunchgrass between them, nearer the lot only (the high camera)
    gx, gy = veg.scatter(rng, (-90.0, 90.0, -70.0, 110.0), 0.9,
                         lambda x, y: mask(x, y) * veg.smooth(110.0, 50.0, np.hypot(x, y - 16.0)))
    veg.bunchgrass("grass_scrub", np.column_stack([gx, gy, st.ground_z(gx, gy) - 0.01]), M["grass"], blades=(25, 50),
                   seed=19)
    print(f"HOUSE far: {n} scrub sage, {len(gx)} scrub grass", flush=True)
