"""The valley round the house: three ridge layers of low bare hills, and what the long lens (road_far) looks across.

Hills: three separate rings of ridges round the lot (near ~0.6-1.1 km, middle ~1.3-2.1 km, far ~2.4-5 km), each with
its own skyline, so a long lens sees three hazed layers stacked behind each other; the hills material hazes by ray
length. The near ring opens toward the south-south-west: that is the valley the road_far camera looks up.

road_far: the camera crouches on a low rise (2 m above the valley floor) about 900 m south-south-west of the house,
eye 0.75 m above the ground, looking level up the valley with a 135 mm lens (lens shift puts the horizon low, so the
sky is two thirds of the frame and the poles stay vertical). The eye is low enough that the house straddles the
horizon and stands against the hazed foot of the near hills, so it reads as a speck by silhouette, not by light. In
front of the lens: soft dry grass along the bottom and an old ranch fence of wooden posts receding on the right
(out of focus); then the valley floor with sagebrush, junipers, two field fences, a gravel track, a far farmstead;
the county road's poles and the one streetlamp near the house; the house a third of the way in from the left.
Nothing here is lit except the house's own set.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import house_exterior_mats as mt

M = mt.M

# ---------------------------------------------------------------- the long-lens view
HOUSE_REF = (0.5, 12.0)                     # where the camera looks: the front wall, between door and basement window
FAR_AZ = math.radians(-112.0)               # azimuth from the house to the camera (south-south-west)
FAR_DIST = 900.0
BENCH_H = 2.0
EYE = 0.75
FAR_LENS = 135.0
CAM_XY = (HOUSE_REF[0] + FAR_DIST * math.cos(FAR_AZ), HOUSE_REF[1] + FAR_DIST * math.sin(FAR_AZ))
CAM_Z = BENCH_H + EYE
_V = Vector((HOUSE_REF[0] - CAM_XY[0], HOUSE_REF[1] - CAM_XY[1], 0.0)).normalized()   # forward (level)
_R = Vector((_V.y, -_V.x, 0.0))                                                      # right


def local(s, t, z=0.0):
    """Camera-local ground coords (s forward, t right of the view line) to world."""
    return (CAM_XY[0] + _V.x * s + _R.x * t, CAM_XY[1] + _V.y * s + _R.y * t, z)


def road_far_camera(third=1.0 / 3.0, horizon_from_bottom=0.15):
    """Level camera with the house `third` of the way in from the left and the horizon low via lens shift."""
    hfov = 2 * math.atan(18.0 / FAR_LENS)
    off = (third - 0.5) * hfov                       # house left of centre: turn the aim right by -off
    a = math.atan2(_V.y, _V.x) + off                 # rotating the aim counter-clockwise moves the house right
    aim = (CAM_XY[0] + 100 * math.cos(a), CAM_XY[1] + 100 * math.sin(a), CAM_Z)
    shift_y = (0.5 - horizon_from_bottom) * (36.0 * 9 / 16) / 36.0
    return dict(loc=(CAM_XY[0], CAM_XY[1], CAM_Z), aim=aim, lens=FAR_LENS, shift_y=shift_y, focus="wall_front_0",
                fstop=4.0)


# ---------------------------------------------------------------- helpers
def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mesh(name, V, F, m, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    me.update()
    me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return _link(bpy.data.objects.new(name, me))


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _profile(rng, na, freqs):
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    p = np.zeros(na)
    for f, a in freqs:
        p += a * np.sin(f * ang + rng.uniform(0, 2 * math.pi))
    return (p - p.min()) / (p.max() - p.min())


# ---------------------------------------------------------------- hills: three layers
LAYERS = [
    # r_in, r_crest, r_out, crest min, crest max, back (fraction of crest kept at r_out), seed, opens toward the camera
    # crests set so that from the road_far lens the three skylines stack in distinct bands (about 0-0.009,
    # 0.012-0.021 and 0.024-0.031 rad above its horizon), each a step paler in the haze
    (600.0, 820.0, 1150.0, 10.0, 24.0, 0.35, 21, True),
    (1300.0, 1650.0, 2150.0, 40.0, 62.0, 0.4, 22, False),
    (2400.0, 3250.0, 5200.0, 105.0, 135.0, 0.85, 23, False),
]


def hills_layers():
    na, nr = 900, 16
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    obs = []
    for k, (r0, rc, r1, hmin, hmax, back, seed, opens) in enumerate(LAYERS):
        rng = np.random.RandomState(seed)
        prof = _profile(rng, na, ((2, 1.0), (3, 0.8), (5, 0.55), (8, 0.4), (13, 0.28), (21, 0.16), (37, 0.08),
                                  (61, 0.04), (97, 0.02)))
        crest = hmin + (hmax - hmin) * prof ** 1.2
        if opens:
            d = np.abs((ang - (FAR_AZ % (2 * math.pi)) + math.pi) % (2 * math.pi) - math.pi)
            crest = crest * _smooth(math.radians(16), math.radians(38), d)
        # the crest line wanders in radius a little, so the ridges are not circles
        wob = _profile(np.random.RandomState(seed + 50), na, ((3, 1.0), (7, 0.6), (17, 0.3))) - 0.5
        rs = np.linspace(0, 1, nr)
        V, F = [], []
        for i, u in enumerate(rs):
            r = r0 + (r1 - r0) * u
            for j, a in enumerate(ang):
                rcj = rc + wob[j] * (rc - r0) * 0.5
                if r <= rcj:
                    sh = _smooth(r0, rcj, r)
                else:
                    sh = 1.0 - (1.0 - back) * _smooth(rcj, r1, r)
                h = crest[j] * sh * (1 + 0.06 * rng.uniform(-1, 1) * (0 < i < nr - 1)) - 1.0
                V.append((r * math.cos(a), r * math.sin(a), h))
        for i in range(nr - 1):
            for j in range(na):
                a, b = i * na + j, i * na + (j + 1) % na
                F.append((a, b, b + na, a + na))
        obs.append(_mesh(f"hills_{k}", V, F, M["hills"]))
    return obs


def hill_height(x, y):
    """Height of the hill layers at a ground point (max over layers), for placing junipers on the slopes."""
    r, a = math.hypot(x, y), math.atan2(y, x)
    best = 0.0
    for (r0, rc, r1, hmin, hmax, back, seed, opens) in LAYERS:
        if not r0 < r < r1:
            continue
        rng = np.random.RandomState(seed)
        prof = _profile(rng, 900, ((2, 1.0), (3, 0.8), (5, 0.55), (8, 0.4), (13, 0.28), (21, 0.16), (37, 0.08),
                                   (61, 0.04), (97, 0.02)))
        j = int(round((a % (2 * math.pi)) / (2 * math.pi) * 900)) % 900
        c = hmin + (hmax - hmin) * prof[j] ** 1.2
        if opens:
            d = abs((a - (FAR_AZ % (2 * math.pi)) + math.pi) % (2 * math.pi) - math.pi)
            c *= float(_smooth(math.radians(16), math.radians(38), d))
        wob = _profile(np.random.RandomState(seed + 50), 900, ((3, 1.0), (7, 0.6), (17, 0.3)))[j] - 0.5
        rcj = rc + wob * (rc - r0) * 0.5
        sh = float(_smooth(r0, rcj, r)) if r <= rcj else 1.0 - (1.0 - back) * float(_smooth(rcj, r1, r))
        best = max(best, c * sh - 1.0)
    return best


# ---------------------------------------------------------------- the bench the camera stands on
def bench():
    S = np.arange(-50.0, 170.0, 1.5)
    T = np.arange(-130.0, 130.0, 2.0)
    rng = np.random.RandomState(31)
    V = []
    for s in S:
        for t in T:
            edge = 26.0 + 6.0 * math.sin(t * 0.045) + 3.0 * math.sin(t * 0.13 + 1.0)
            h = BENCH_H * (1 - _smooth(edge, edge + 70.0, s)) * (1 - _smooth(85.0, 128.0, abs(t)))
            h += 0.12 * math.sin(s * 0.31 + t * 0.17) + 0.06 * rng.uniform(-1, 1)
            if s < 3.0 and abs(t) < 3.0:
                h = BENCH_H + 0.02 * rng.uniform(-1, 1)          # the camera stands on firm level ground
            V.append(local(s, t, h - 0.08))
    nt = len(T)
    F = [(i * nt + j, i * nt + j + 1, (i + 1) * nt + j + 1, (i + 1) * nt + j)
         for i in range(len(S) - 1) for j in range(nt - 1)]
    ob = _mesh("bench", V, F, M["ground"])
    return ob


def bench_z(s, t):
    edge = 26.0 + 6.0 * math.sin(t * 0.045) + 3.0 * math.sin(t * 0.13 + 1.0)
    return BENCH_H * (1 - float(_smooth(edge, edge + 70.0, s))) * (1 - float(_smooth(85.0, 128.0, abs(t)))) - 0.08


# ---------------------------------------------------------------- dressing
def _blobs(name, pts, m, seed, sub=1):
    """Low-poly shrubs/trees: jittered, squashed icospheres merged into one mesh. pts: (x, y, z, radius, height).
    One icosphere template, copied with numpy (one bmesh call per shrub was minutes for thousands)."""
    rng = np.random.RandomState(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    tv = np.array([v.co[:] for v in bm.verts])
    tf = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    if not pts:
        return None
    P = np.array(pts, float)
    n, k = len(P), len(tv)
    jit = 1.0 + 0.22 * rng.uniform(-1, 1, (n, k))
    hj = 0.9 + 0.2 * rng.uniform(size=(n, k))
    X = P[:, 0:1] + tv[None, :, 0] * P[:, 3:4] * jit
    Y = P[:, 1:2] + tv[None, :, 1] * P[:, 3:4] * jit
    Z = (tv[None, :, 2] * 0.5 + 0.5) * P[:, 4:5] * hj + P[:, 2:3] - 0.05 * P[:, 4:5]
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = np.array(tf, np.int64)[None, :, :] + (np.arange(n) * k)[:, None, None]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.reshape(-1, 3).tolist())
    me.update()
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return _link(bpy.data.objects.new(name, me))


def _juniper_pts(rng, xy, z, h):
    """A juniper: one egg-shaped mass with a smaller crown pushed off-centre and a low side lobe, overlapping deeply,
    so the silhouette is a ragged cone, never a stack of balls."""
    x, y = xy
    a = rng.uniform(0, 2 * math.pi)
    dx, dy = math.cos(a) * 0.12 * h, math.sin(a) * 0.12 * h
    return [(x, y, z, 0.36 * h * rng.uniform(0.9, 1.1), 0.8 * h),
            (x + dx, y + dy, z + 0.32 * h, 0.23 * h * rng.uniform(0.85, 1.1), 0.68 * h),
            (x - dx * 1.6, y - dy * 1.6, z, 0.26 * h, 0.45 * h * rng.uniform(0.8, 1.1))]


def valley(st):
    """Everything the long lens sees between the bench and the house, plus the bench edge itself."""
    rng = np.random.RandomState(41)
    M["sage_far"] = mt.pbr("sage far", (0.085, 0.09, 0.078), rough=(0.85, 0.95), nscale=0.05, cvar=0.25)
    M["juniper"] = mt.pbr("juniper", (0.028, 0.034, 0.03), rough=(0.85, 0.95), nscale=0.05, cvar=0.2)
    bench()
    scrub()
    hfov = 2 * math.atan(18.0 / FAR_LENS)

    def in_view(s, t, margin=1.25):
        return s > 0 and abs(t) < s * math.tan(hfov / 2) * margin + 6

    # sagebrush across the valley floor in the view wedge (s 120..1500), clumped by a noise of patches
    pts = []
    for _ in range(7000):
        s = rng.uniform(120.0, 1500.0)
        t = rng.uniform(-1, 1) * (s * math.tan(hfov / 2) * 1.3 + 8)
        x, y, _z = local(s, t)
        if 450.0 < s < 960.0 and abs(t) < 0.014 * s:          # keep the sightline to the house clear
            continue
        if s < 260.0 or (s < 420.0 and rng.uniform() < 0.6):    # the near floor stays open ground
            continue
        if abs(y) < 4.8 or (-7.5 < x < 7.5 and 11.5 < y < 20.5) or (6.5 < x < 12 and 4 < y < 20):
            continue
        if math.hypot(x - st.HX0, y - 16) < 30 and rng.uniform() < 0.7:
            continue
        patch = 0.5 + 0.5 * math.sin(x * 0.021 + 1.3) * math.sin(y * 0.017 + 0.4)
        if rng.uniform() > 0.25 + 0.75 * patch:
            continue
        r = rng.uniform(0.2, 0.45)
        z = max(0.0, bench_z(s, t)) if s < 140 else 0.0
        pts.append((x, y, z, r, rng.uniform(0.35, 0.8)))
    _blobs("sage_valley", pts, M["sage_far"], 5)
    # junipers: scattered on the floor and up the near hills, the scale cue at distance
    jp = []
    for _ in range(140):
        s = rng.uniform(200.0, 1250.0)
        t = rng.uniform(-1, 1) * (s * math.tan(hfov / 2) * 1.2 + 10)
        x, y, _z = local(s, t)
        if abs(y) < 8 or math.hypot(x, y - 14) < 45 or abs(t) < 0.035 * s:
            continue
        if rng.uniform() < 0.55:
            continue
        # nearer than 560 m the long lens made them big smooth eggs: such a tree is buried (kept in the list, so
        # the random stream and every other tree stay exactly as they were and paired renders still register)
        jp += _juniper_pts(rng, (x, y), 0.0 if s >= 560.0 else -60.0, rng.uniform(2.5, 5.5))
    for _ in range(900):                           # on the near and middle ridges in and around the view
        a = math.atan2(_V.y, _V.x) + rng.uniform(-0.22, 0.22)
        dist = rng.uniform(1350.0, 2700.0)
        x, y = CAM_XY[0] + dist * math.cos(a), CAM_XY[1] + dist * math.sin(a)
        z = hill_height(x, y)
        if z < 3.0 or rng.uniform() < 0.35:
            continue
        jp += _juniper_pts(rng, (x, y), z - 0.6, rng.uniform(3.0, 6.0))
    _blobs("junipers", jp, M["juniper"], 6)

    # a gravel track up the valley toward the county road, curving a little, left of the house
    pts = []
    for k in range(80):
        u = k / 79.0
        s = 150.0 + u * (FAR_DIST - 150.0 - 20.0)
        t = -14.0 - 38.0 * u * u + 9.0 * math.sin(u * 5.0)
        pts.append(local(s, t))
    pts[-1] = (pts[-1][0], -4.5, 0.0)
    V, F = [], []
    for k, p in enumerate(pts):
        q = pts[min(k + 1, len(pts) - 1)] if k < len(pts) - 1 else p
        pr = pts[k - 1] if k else p
        d = Vector((q[0] - pr[0], q[1] - pr[1], 0)).normalized()
        n = Vector((-d.y, d.x, 0))
        for sgn in (-1, 1):
            V.append((p[0] + n.x * 1.8 * sgn, p[1] + n.y * 1.8 * sgn, 0.012))
    F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(pts) - 1)]
    _mesh("track", V, F, M["gravel"], smooth=False)

    # two field fences crossing the valley (wooden posts every 5 m, three wires), and one along the track
    for k, (s0, s1, t0, t1) in enumerate(((380.0, 430.0, -160.0, 170.0), (640.0, 610.0, -190.0, 150.0))):
        n = int(math.hypot(s1 - s0, t1 - t0) / 5.0)
        tops = []
        for i in range(n + 1):
            u = i / n
            s, t = s0 + (s1 - s0) * u, t0 + (t1 - t0) * u
            x, y, _ = local(s, t)
            h = 1.15 + rng.uniform(-0.06, 0.06)
            ob = st.sk.cyl(f"vfence{k}_post", 0.06, h + 0.3, (x, y, h / 2 - 0.15), M["post_wood"], verts=8)
            ob.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0)
            tops.append((x, y, h))
        for wk, f in enumerate((0.35, 0.65, 0.92)):
            pts_w = []
            for i in range(len(tops) - 1):
                a = (tops[i][0], tops[i][1], f * tops[i][2])
                b = (tops[i + 1][0], tops[i + 1][1], f * tops[i + 1][2])
                seg = st.sag(a, b, 0.04, n=4)
                pts_w += seg if not pts_w else seg[1:]
            st.wire(f"vfence{k}_wire{wk}", pts_w, 0.003, M["wire"])

    # a far farmstead off to the right of the view: house, a metal barn, a dark yard (no light)
    fx, fy, _ = local(560.0, 95.0)
    st.far_house("farm_house", fx, fy, 11.0, 8.0, math.degrees(math.atan2(_V.y, _V.x)) + 160.0)
    bx, by, _ = local(585.0, 125.0)
    st.bx("farm_barn", bx - 9, bx + 9, by - 6, by + 6, 0.0, 5.5, M["galv"])
    st.bx("farm_barn_roof", bx - 9.4, bx + 9.4, by - 6.4, by + 6.4, 5.5, 6.6, M["roof"], bevel=0.05)
    jp = []
    for k in range(7):
        jp += _juniper_pts(rng, (fx + rng.uniform(-25, 25), fy + rng.uniform(8, 30)), 0.0, rng.uniform(4.0, 7.0))
    _blobs("farm_trees", jp, M["juniper"], 7)

    # the bench edge: dry grass in front of the camera (lower on the left where the house sits), and a sagging
    # wire fence on T-posts along the bench edge on the right, running away from the lens
    cen = []
    for _ in range(170):
        s = rng.uniform(7.0, 34.0)
        t = rng.uniform(-1, 1) * (s * math.tan(hfov / 2) * 1.15 + 1.0)
        cen.append((s, t))
    lo = [local(s, t)[:2] for s, t in cen if t < 0.15 * s * math.tan(hfov / 2)]
    hi = [local(s, t)[:2] for s, t in cen if t >= 0.15 * s * math.tan(hfov / 2)]
    for nm, cs, h, sd in (("grass_bench_lo", lo, (0.18, 0.42), 51), ("grass_bench_hi", hi, (0.3, 0.72), 52)):
        ob = st.tufts(nm, cs, M["grass"], per=(16, 30), h=h, spread=0.1, lean=0.8, seed=sd)
        if ob is not None:
            # lift each blade root onto the bench surface (the bench is gently uneven)
            me = ob.data
            co = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            for i in range(len(co)):
                d = Vector((co[i, 0] - CAM_XY[0], co[i, 1] - CAM_XY[1], 0))
                co[i, 2] += bench_z(d.dot(_V), d.dot(_R)) + 0.0
            me.vertices.foreach_set("co", co.ravel())
            me.update()
    sage_c = [local(s, t)[:2] for s, t in ((15.0, 3.4), (22.0, 5.2), (28.0, -4.6), (11.0, 2.4))]
    ob = st.tufts("sage_bench", sage_c, M["sage"], per=(50, 80), h=(0.3, 0.6), spread=0.2, lean=1.0, seed=53)
    if ob is not None:
        me = ob.data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        for i in range(len(co)):
            d = Vector((co[i, 0] - CAM_XY[0], co[i, 1] - CAM_XY[1], 0))
            co[i, 2] += bench_z(d.dot(_V), d.dot(_R))
        me.vertices.foreach_set("co", co.ravel())
        me.update()
    # fence: an old ranch fence of wooden posts along the bench, receding from the right edge of the frame toward
    # the valley (the posts cross the horizon, soft at 135 mm), three sagging wires
    tops = []
    for i in range(16):
        s = 17.0 + i * 4.4
        t = 0.4 + 0.085 * s
        x, y, _ = local(s, t)
        z0 = bench_z(s, t)
        h = 1.08 + rng.uniform(-0.08, 0.1)
        if i in (9, 15):
            ob = st.sk.cyl("bfence_post", 0.06 + rng.uniform(-0.01, 0.01), h + 0.3, (x, y, z0 + h / 2 - 0.15),
                           M["post_wood"], verts=10)
            ob.rotation_euler = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), rng.uniform(0, 3))
        else:
            ob = st.sk.box("bfence_tpost", (0.045, 0.04, h + 0.25), (x, y, z0 + h / 2 - 0.125), M["tpost"], bevel=0.004)
            ob.rotation_euler = (rng.uniform(-0.07, 0.07), rng.uniform(-0.07, 0.07), rng.uniform(0, 3))
        tops.append((x, y, z0 + h - 0.08, z0))
    for wk, f in enumerate((0.33, 0.62, 0.9)):
        pts_w = []
        for i in range(len(tops) - 1):
            a = (tops[i][0], tops[i][1], tops[i][3] + f * (tops[i][2] - tops[i][3]))
            b = (tops[i + 1][0], tops[i + 1][1], tops[i + 1][3] + f * (tops[i + 1][2] - tops[i + 1][3]))
            seg = st.sag(a, b, 0.06, n=6)
            pts_w += seg if not pts_w else seg[1:]
        st.wire(f"bfence_wire{wk}", pts_w, 0.004, M["wire"])
    # tall dry grass right in front of the lens (very soft): left and right of the frame, never over the house
    tall = []
    for _ in range(400):
        s = rng.uniform(4.0, 12.0)
        a = rng.uniform(-0.15, 0.15)
        house_a = (1.0 / 3.0 - 0.5) * hfov
        if abs(a - house_a) < 0.045 or len(tall) >= 30:
            continue
        tall.append((s, a * s))
    ob = st.tufts("grass_bench_tall", [local(s, t)[:2] for s, t in tall], M["grass"], per=(10, 18), h=(0.5, 0.95),
                  spread=0.08, lean=0.5, seed=54)
    if ob is not None:
        me = ob.data
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        for i in range(len(co)):
            d = Vector((co[i, 0] - CAM_XY[0], co[i, 1] - CAM_XY[1], 0))
            co[i, 2] += bench_z(d.dot(_V), d.dot(_R))
        me.vertices.foreach_set("co", co.ravel())
        me.update()


def scrub(wide_cam=(-20.5, -12.2)):
    """Sage around the lot as low clumps of three blobs, 25-170 m out: the texture of the ground seen from the high
    camera and beyond the house in the wide. Kept off the road, out of the wide camera's near field."""
    rng = np.random.RandomState(61)
    pts = []
    for _ in range(4000):
        a = rng.uniform(0, 2 * math.pi)
        r = math.sqrt(rng.uniform(25.0 ** 2, 170.0 ** 2))
        x, y = r * math.cos(a), 16.0 + r * math.sin(a)
        if abs(y) < 6.5 or math.hypot(x - wide_cam[0], y - wide_cam[1]) < 45.0:
            continue
        if rng.uniform() > 0.35 + 0.65 * (0.5 + 0.5 * math.sin(x * 0.11 + 0.7) * math.sin(y * 0.09 + 2.1)):
            continue
        for _k in range(3):
            rr = rng.uniform(0.2, 0.42)
            pts.append((x + rng.uniform(-0.4, 0.4), y + rng.uniform(-0.4, 0.4), 0.0, rr, rr * rng.uniform(1.1, 1.8)))
    return _blobs("scrub_lot", pts, M["sage_far"], 8, sub=1)
