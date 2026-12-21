"""The set for Logan Canyon at the end of dusk: terrain, river, road, guardrail, rip-rap, conifers, the vehicle and
the phone under the water. Geometry comes from canyon_river_geo (s along the river, t across it); materials from
canyon_river_mats.
"""
import math

import bpy  # noqa: F401  (first)
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import canyon_river_geo as g
import canyon_river_mats as mt

OBJ = {}


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mesh(name, V, F, mat, uv=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        loops = np.zeros(len(me.loops), dtype=np.int64)
        me.loops.foreach_get("vertex_index", loops)
        lay.data.foreach_set("uv", np.asarray(uv, np.float32)[loops].ravel())
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    return _link(ob)


def _grid(name, s_vals, t_vals, zfun, mat, uv=True, lateral=None):
    S, T = np.meshgrid(s_vals, t_vals, indexing="ij")
    Z = zfun(S, T)
    Tl = T + (lateral(S, T, Z) if lateral else 0.0)
    P = g.to_world(S.ravel(), Tl.ravel(), Z.ravel())
    ns, nt = S.shape
    idx = np.arange(ns * nt).reshape(ns, nt)
    # (s, t) -> (s, t+1) -> (s+1, t+1) -> (s+1, t) runs counter-clockwise seen from above (x ~ t, y ~ s), so the
    # faces face up as written (the 4 Dec version reversed them: the river slab was extruded 3 m upward)
    F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    UV = np.stack([T.ravel(), S.ravel()], -1) if uv else None
    return _mesh(name, P, F, mat, UV)


# ---------------------------------------------------------------- terrain, water, road
def terrain():
    s_vals = np.arange(g.S0 + 10, g.S1 - 10, 1.5)

    def lateral(S, T, Z):
        # cliffs: break the vertical faces sideways with noise in (s, z)
        k = np.interp(T, [-330, -40, -20, 25.5, 33, 330], [1, 1, 0, 0, 1, 1])
        return k * 3.2 * g.fbm(S / 14.0, Z / 11.0, 3.3, octaves=4) * np.sign(T)
    ob = _grid("terrain", s_vals, g.T_SAMPLES, g.height, mt.M["limestone"], uv=True, lateral=lateral)
    OBJ["terrain"] = ob
    return ob


def water():
    """The river surface as the top of a closed slab 3 m deep, so its absorbing volume turns what lies under it black.
    Shadow rays ignore it (the bed and the phone still receive the sky's light, unrefracted)."""
    s_vals = np.arange(g.S0 + 10, g.S1 - 10, 1.0)
    t_vals = np.linspace(-9.6, 9.6, 49)
    ob = _grid("river", s_vals, t_vals, lambda S, T: 0.0 * S, mt.M["river"])
    so = ob.modifiers.new("slab", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim = 3.0, -1.0, True
    ob.visible_shadow = False
    OBJ["river"] = ob
    return ob


def far_ridges():
    """The ranges beyond the canyon's ends: a ring of hazed ridges 2.6 km out, so no line of sight leaves the model;
    up and down the canyon they stand as a pale layer under the last of the sky."""
    cx, cy, _ = g.to_world(250.0, 0.0, 0.0)
    n = 1440
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    R = 2600.0
    h = 330.0 + 170.0 * g.fbm(np.cos(th) * 6.0, np.sin(th) * 6.0, 2.0, octaves=6) \
        + 90.0 * g.fbm(np.cos(th) * 22.0, np.sin(th) * 22.0, 7.0, octaves=4)
    rows = [(R + 500.0, -40.0 + 0 * h), (R + 120.0, 0.55 * h), (R, h), (R - 260.0, 0.35 * h)]
    V = []
    for (rr, zz) in rows:
        V += list(zip(cx + rr * np.cos(th), cy + rr * np.sin(th), zz))
    F = []
    for k in range(len(rows) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            F.append((a, b, b + n, a + n))
    ob = _mesh("far_ridges", np.array(V), F, mt.M["limestone"])
    ob.visible_shadow = False
    OBJ["far_ridges"] = ob
    return ob


def road():
    s_vals = np.arange(-300, 800, 0.75)

    def crown(S, T):
        c = 1.0 - ((T - 16.95) / 3.7) ** 2
        return g.ROAD_Z + 0.07 * np.clip(c, 0, 1)
    OBJ["road"] = _grid("road", s_vals, np.linspace(g.LANE_T[0], g.LANE_T[2], 19), crown, mt.M["asphalt"])
    OBJ["shoulder_l"] = _grid("shoulder_river", s_vals, np.array([11.95, 12.35, 12.8, 13.27]),
                              lambda S, T: np.interp(T, [11.95, 12.35, 13.27], [4.36, 4.43, 4.445]) +
                              0.015 * g.fbm(S * 1.3, T * 3.0, 1.0, 3), mt.M["gravel"])
    OBJ["shoulder_r"] = _grid("shoulder_cut", s_vals, np.array([20.62, 21.1, 21.6, 22.05, 22.6]),
                              lambda S, T: np.interp(T, [20.62, 21.4, 22.05, 22.6], [4.445, 4.40, 4.24, 4.34]) +
                              0.02 * g.fbm(S * 1.3, T * 3.0, 2.0, 3), mt.M["gravel"])


# ---------------------------------------------------------------- guardrail
RAIL_S = (-150.0, 215.0)


def _w_profile():
    """The W-beam cross-section (AASHTO-style, 312 mm tall, 83 mm deep, two crests and a valley): (offset toward the
    road, height about the beam's centre)."""
    return np.array([(0.000, -0.156), (0.012, -0.150), (0.060, -0.118), (0.078, -0.097), (0.083, -0.084),
                     (0.083, -0.064), (0.064, -0.040), (0.040, -0.018), (0.031, -0.006), (0.031, 0.006),
                     (0.040, 0.018), (0.064, 0.040), (0.083, 0.064), (0.083, 0.084), (0.078, 0.097),
                     (0.060, 0.118), (0.012, 0.150), (0.000, 0.156)])


SPACER = dict(across=0.15, along=0.20, tall=0.36)


def guardrail():
    """A W-beam on steel posts along the river side, each post carrying a spacer block (0.15 x 0.20 x 0.36 m) bolted
    between it and the beam, a post bolt through the beam's valley; each end turns down into the ground."""
    s0, s1 = RAIL_S
    ss = np.arange(s0, s1 + 0.01, 0.25)
    prof = _w_profile()
    centre = 4.445 + 0.62
    end = 7.5
    back = g.RAIL_T - 0.083          # the beam's back (its flanges), toward the river
    V, F = [], []
    for i, s in enumerate(ss):
        drop = 0.0
        if s - s0 < end:
            drop = (1 - (s - s0) / end) ** 1.4 * 0.72
        if s1 - s < end:
            drop = (1 - (s1 - s) / end) ** 1.4 * 0.72
        for (dt, dz) in prof:
            V.append(g.to_world(s, back + dt, centre - drop + dz))
    n = len(prof)
    for i in range(len(ss) - 1):
        for j in range(n - 1):
            a, b = i * n + j, i * n + j + 1
            F.append((a, b, b + n, a + n))
    ob = _mesh("guardrail", np.array(V), F, mt.M["galvanised"])
    so = ob.modifiers.new("solid", "SOLIDIFY")
    so.thickness, so.offset = 0.004, -1.0
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    OBJ["guardrail"] = ob
    # posts every 1.905 m (6 ft 3 in): W6 steel posts; the spacer fills the gap between the post's road face and the
    # beam's back exactly, so nothing hangs loose
    post_w = 0.152
    post_face = g.POST_T + post_w / 2
    sp_c = 0.5 * (post_face + back + 0.031)          # spacer centre: from the post face to the beam's valley
    sp_across = (back + 0.031) - post_face
    bm_p, bm_b, bm_bolt = bmesh.new(), bmesh.new(), bmesh.new()
    for s in np.arange(s0 + 2.0, s1 - 1.0, 1.905):
        th = g.heading(s)
        rot = Matrix.Rotation(-th, 4, "Z")
        p = Vector(g.to_world(s, g.POST_T, 4.39))
        m = Matrix.Translation(p) @ rot @ Matrix.Diagonal((post_w, 0.102, 1.58, 1))
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=m)
        q = Vector(g.to_world(s, sp_c, centre))
        m = Matrix.Translation(q) @ rot @ Matrix.Diagonal((sp_across, SPACER["along"], SPACER["tall"], 1))
        bmesh.ops.create_cube(bm_b, size=1.0, matrix=m)
        # the post bolt's button head and nut in the valley
        hb = Vector(g.to_world(s, back + 0.031 + 0.006, centre))
        m = Matrix.Translation(hb) @ rot @ Matrix.Rotation(math.pi / 2, 4, "Y")
        bmesh.ops.create_cone(bm_bolt, cap_ends=True, segments=10, radius1=0.016, radius2=0.011, depth=0.012,
                              matrix=m)
    for name, bm, mat, bev in (("rail_posts", bm_p, mt.M["post_steel"], 0.008),
                               ("rail_blocks", bm_b, mt.M["blockout"], 0.010),
                               ("rail_bolts", bm_bolt, mt.M["post_steel"], 0.0)):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = _link(bpy.data.objects.new(name, me))
        ob.data.materials.append(mat)
        if bev:
            bv = ob.modifiers.new("bevel", "BEVEL")
            bv.width, bv.segments = bev, 3
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        for p in me.polygons:
            p.use_smooth = True
        OBJ[name] = ob


def delineators():
    """White flexible delineator posts on the cut side, with a blank reflective band."""
    for i, s in enumerate(np.arange(-140, 330, 48.0)):
        th = g.heading(s)
        p = g.to_world(s, 21.75, 4.40 + 0.6)
        post = _cyl(f"delin_post_{i}", 0.04, 1.2, p, mt.M["delineator"], verts=10)
        post.rotation_euler = (math.radians(1.5 * ((i % 3) - 1)), 0, -th)
        _cyl(f"delin_band_{i}", 0.043, 0.16, (p[0], p[1], p[2] + 0.38), mt.M["reflector"], verts=10)


def _cyl(name, r, depth, loc, mat, verts=16, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = _link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = tuple(loc), rot
    ob.data.materials.append(mat)
    return ob


# ---------------------------------------------------------------- boulders
def _boulder_mesh(name, rs):
    """Quarried rip-rap: the convex hull of jittered points on a squat ellipsoid (flat fractured faces), its edges
    bevelled so they catch the sky."""
    bm = bmesh.new()
    sx, sy, sz = rs.uniform(0.8, 1.25), rs.uniform(0.65, 1.0), rs.uniform(0.45, 0.7)
    pts = []
    for k in range(rs.randint(16, 24)):
        v = rs.normal(size=3)
        v /= np.linalg.norm(v)
        k_ = rs.uniform(0.82, 1.0)
        pts.append(bm.verts.new((v[0] * sx * k_, v[1] * sy * k_, max(v[2] * sz * k_, -0.5 * sz))))
    bmesh.ops.convex_hull(bm, input=pts)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.035, segments=2, affect="EDGES", profile=0.6,
                    clamp_overlap=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(mt.M["boulder"])
    return me


def _bank_rot(s, t, rs, lean=True):
    """A rotation that beds a stone on the slope at (s, t): yawed at random, tilted with the ground."""
    eps = 0.4
    dz = (float(g.height(s, t + eps)) - float(g.height(s, t - eps))) / (2 * eps)
    slope = math.atan(dz) if lean else 0.0
    th = g.heading(s)
    R = Matrix.Rotation(-th, 3, "Z") @ Matrix.Rotation(-slope + rs.uniform(-0.15, 0.15), 3, "Y") @ \
        Matrix.Rotation(rs.uniform(-0.12, 0.12), 3, "X") @ Matrix.Rotation(rs.uniform(0, 6.283), 3, "Z")
    return R


def boulders():
    """Rip-rap: a continuous blanket of quarried stone on the road-side embankment (stone against stone, half bedded,
    bigger stones along the toe in the water); on the far bank talus fans at the foot of the gullies, graded from big
    blocks at the waterline to small stones up the fan; a few stones in the current. The slack water where the phone
    went in stays open."""
    rs = np.random.RandomState(5)
    meshes = [_boulder_mesh(f"boulder_mesh_{i}", rs) for i in range(9)]
    places = []                                   # (s, t, scale, sink fraction, lean with the slope)
    # the blanket: a jittered lattice up the embankment, densest where the cameras look
    toe = g.BANK_TOE_T
    for s in np.arange(-170, 262, 0.72):
        dense = -20.0 < s < 130.0
        if not dense and rs.rand() < 0.35:
            continue
        rows = np.arange(toe - 0.35, 11.85, 0.62)
        for k, t in enumerate(rows):
            tt = t + rs.uniform(-0.22, 0.22)
            ss = s + rs.uniform(-0.28, 0.28) + (0.36 if k % 2 else 0.0)
            big = tt < toe + 0.6
            sc = rs.uniform(0.52, 0.82) if big else rs.uniform(0.34, 0.58)
            places.append((ss, tt, sc, 0.30, True))
    # talus fans on the far bank: at gully feet, big blocks at the water, smaller up the fan
    for c in (-34.0, -8.0, 21.0, 44.0, 71.0, 96.0, 123.0, 150.0):
        cs = c + rs.uniform(-6, 6)
        n = rs.randint(28, 52)
        for k in range(n):
            up = rs.rand() ** 1.6                       # 0 at the waterline, 1 at the fan's head
            t = -8.6 - up * rs.uniform(4.0, 9.0)
            half = 1.0 + 4.5 * (1.0 - up)               # the fan widens toward the water
            ss = cs + rs.uniform(-half, half)
            size = (0.75 - 0.6 * up) * rs.uniform(0.6, 1.25)
            places.append((ss, t, float(np.clip(size, 0.10, 0.85)), 0.38, True))
    # a few single stones between the fans and along the far waterline
    for s in rs.uniform(-170, 260, 60):
        places.append((s, rs.uniform(-9.6, -7.2), rs.uniform(0.2, 0.7), 0.35, True))
    # stones in the current
    for s in rs.uniform(-150, 260, 18):
        places.append((s, rs.uniform(-6.0, 4.0), rs.uniform(0.5, 1.1), 0.45, False))
    # scree at the wide camera's feet on the far bank top
    for k in range(34):
        places.append((rs.uniform(-8.0, 30.0) if k > 6 else rs.uniform(-2.0, 6.0), rs.uniform(-14.5, -10.4),
                       rs.uniform(0.15, 0.6), 0.35, True))
    es, et = g.EDDY
    n = 0
    for (s, t, sc, sink, lean) in places:
        if (s - es) ** 2 + (t - et) ** 2 < 2.4 ** 2 and t < toe - 0.2:
            continue          # the slack water where the rings spread stays open
        z = float(g.height(s, t))
        if t < toe:
            z = max(z, -0.9)
        ob = _link(bpy.data.objects.new(f"rock_{n}", meshes[rs.randint(len(meshes))]))
        R = _bank_rot(s, t, rs, lean)
        p = g.to_world(s, t, z - sc * 0.55 * sink * 2.0 * 0.5)      # bedded by `sink` of its height
        ob.location = tuple(p)
        ob.rotation_euler = R.to_euler()
        ob.scale = (sc, sc * rs.uniform(0.85, 1.1), sc)
        n += 1
    print(f"CANYON boulders: {n}", flush=True)


# ---------------------------------------------------------------- conifers
def _tree_mesh(name, rs, h=1.0):
    """A spruce/fir at unit height: a dark inner core and whorls of drooping branch fans of uneven length (some
    whorls thin, some missing on one side), a narrow spire at the top, so the silhouette reads as branches rather than
    stacked cones."""
    bm = bmesh.new()
    R = 0.2 * rs.uniform(0.85, 1.15)
    spire = rs.uniform(0.90, 0.97)
    # the core: a narrow, slightly irregular cone that gives the crown its mass
    core_pts = []
    for k in range(9):
        a = k * 2 * math.pi / 9
        rr = R * 0.42 * rs.uniform(0.8, 1.15)
        core_pts.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), 0.10)))
    top = bm.verts.new((rs.uniform(-0.006, 0.006), rs.uniform(-0.006, 0.006), spire))
    for k in range(9):
        bm.faces.new((core_pts[k], core_pts[(k + 1) % 9], top))
    whorls = rs.randint(16, 23)
    lean_side = rs.uniform(0, 6.283)
    for k in range(whorls):
        f = k / whorls
        z0 = 0.09 + f * (spire - 0.12)
        nb = rs.randint(5, 9)
        rot = rs.uniform(0, 6.283)
        thin = rs.rand() < 0.18
        for j in range(nb):
            a = rot + j * 2 * math.pi / nb + rs.uniform(-0.25, 0.25)
            # a lopsided crown: shorter branches on one side, now and then a gap
            side = 0.82 + 0.18 * math.cos(a - lean_side)
            if thin and rs.rand() < 0.5:
                continue
            L = R * (1 - f) ** 0.92 * rs.uniform(0.6, 1.2) * side + 0.01
            droop = L * rs.uniform(0.18, 0.40)
            wdt = rs.uniform(0.22, 0.36)
            ca, sa = math.cos(a), math.sin(a)
            base_t = bm.verts.new((0.0, 0.0, z0 + 0.012))
            base_b = bm.verts.new((0.0, 0.0, z0 - 0.02))
            tip = bm.verts.new((L * ca, L * sa, z0 - droop))
            s1 = bm.verts.new((0.6 * L * math.cos(a + wdt), 0.6 * L * math.sin(a + wdt), z0 - 0.45 * droop))
            s2 = bm.verts.new((0.6 * L * math.cos(a - wdt), 0.6 * L * math.sin(a - wdt), z0 - 0.45 * droop))
            for face in ((base_t, s1, tip), (base_t, tip, s2), (base_b, tip, s1), (base_b, s2, tip)):
                bm.faces.new(face)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mt.M["conifer"])
    for p in me.polygons:
        p.use_smooth = False
    trunk = bpy.data.meshes.new(name + "_trunk")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=7, radius1=0.018, radius2=0.004, depth=1.0,
                          matrix=Matrix.Translation((0, 0, 0.5)))
    bm.to_mesh(trunk)
    bm.free()
    trunk.materials.append(mt.M["bark"])
    return me, trunk


def _snag_mesh(name, rs):
    """A dead conifer: a bare grey trunk broken off below the top, with a few short stubs of branch."""
    bm = bmesh.new()
    hgt = rs.uniform(0.62, 0.86)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.022, radius2=0.007, depth=hgt,
                          matrix=Matrix.Translation((0, 0, hgt / 2)))
    for k in range(rs.randint(6, 12)):
        z = rs.uniform(0.25, hgt - 0.05)
        L = rs.uniform(0.03, 0.10) * (1.1 - z)
        a = rs.uniform(0, 6.283)
        m = Matrix.Translation((0.5 * L * math.cos(a), 0.5 * L * math.sin(a), z - 0.2 * L)) @ \
            Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(70 + rs.uniform(0, 25)), 4, "Y")
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.004, radius2=0.0015, depth=L, matrix=m)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mt.M["snag"])
    for p in me.polygons:
        p.use_smooth = True
    return me


def _in_view(p, rad, h, views):
    """True if a tree at world point p (crown radius rad, height h) would reach into one of the views' frustums
    nearer than its clear distance, or stands right beside the camera."""
    for (C, A, lens, dmax) in views:
        f = np.asarray(A, float) - C
        f /= np.linalg.norm(f)
        r = np.cross(f, (0.0, 0.0, 1.0))
        r /= np.linalg.norm(r)
        d = np.asarray(p, float) - C
        if np.hypot(d[0], d[1]) < rad + 4.0:
            return True
        z = d @ f
        if -rad < z < dmax + rad and abs(d @ r) - rad < max(z, 0.0) * 18.0 / lens * 1.12 + 0.5:
            return True
    return False


def trees(clear_views=(), extra=()):
    """Conifers on the slopes. `clear_views` is a list of (camera, aim, lens, distance): trees standing in that
    frustum nearer than the distance are left out, so a camera on the wooded bank sees past its feet. `extra` adds
    placed trees ((x, y, z), height, radius, variant): a framing silhouette for one camera."""
    rs = np.random.RandomState(3)
    variants = [_tree_mesh(f"conifer_{i}", rs) for i in range(8)]
    snags = [_snag_mesh(f"snag_{i}", rs) for i in range(2)]
    slots = g.tree_slots()
    views = [(np.asarray(C, float), A, lens, d) for (C, A, lens, d) in clear_views]
    n = 0
    for i, (s, t, z, h, r, var) in enumerate(slots):
        p = g.to_world(s, t, z)
        # lean up to about 5 degrees; height 0.6-1.4 of the slot's, so no two neighbours match
        lean = np.clip(rs.normal(0.0, 0.035, 2), -0.087, 0.087)
        rot = (float(lean[0]), float(lean[1]), rs.uniform(0, 6.28))
        h = h * rs.uniform(0.6, 1.4) ** 0.6
        snag = rs.rand() < 0.035
        if views and _in_view(p, r, h, views):
            continue
        me, tr = variants[(var + i) % len(variants)]
        parts = ((snags[i % 2], "k"),) if snag else ((me, "c"), (tr, "k"))
        for mesh, tag in parts:
            ob = _link(bpy.data.objects.new(f"tree{tag}_{i}", mesh))
            ob.location = tuple(p)
            ob.scale = (5.0 * r, 5.0 * r, h)
            ob.rotation_euler = rot
        n += 1
    for j, (p, h, r, var) in enumerate(extra):
        me, tr = variants[var % len(variants)]
        for mesh, tag in ((me, "c"), (tr, "k")):
            ob = _link(bpy.data.objects.new(f"tree_frame{tag}_{j}", mesh))
            ob.location = tuple(p)
            ob.scale = (5.0 * r, 5.0 * r, h)
            ob.rotation_euler = (0.0, 0.0, 0.7 + j)
    print(f"CANYON trees: {n} of {len(slots)} (+{len(extra)} placed)", flush=True)


# ---------------------------------------------------------------- the vehicle (a generic dark crossover, no make)
def _hull(name, pts, mat, bevel=0.0, segs=3):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = bevel, segs
        bv.limit_method = "ANGLE"
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    return ob


def _box(name, size, loc, mat, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)))
    bm.to_mesh(me)
    bm.free()
    ob = _link(bpy.data.objects.new(name, me))
    ob.data.materials.append(mat)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = bevel, 3
        ob.modifiers.new("wn", "WEIGHTED_NORMAL")
        for p in me.polygons:
            p.use_smooth = True
    return ob


def vehicle():
    """Built at the origin facing +Y, parented to the empty `vehicle`, which is placed per camera."""
    root = _link(bpy.data.objects.new("vehicle", None))
    parts = []
    body = []
    for sx in (-1, 1):
        body += [(sx * 0.90, -2.33, 0.34), (sx * 0.93, -2.38, 0.62), (sx * 0.91, -2.30, 1.04),
                 (sx * 0.90, 2.27, 0.34), (sx * 0.91, 2.38, 0.62), (sx * 0.88, 2.18, 0.90),
                 (sx * 0.93, 1.00, 1.00), (sx * 0.94, -0.6, 1.04), (sx * 0.93, 0.0, 0.30)]
    parts.append(_hull("veh_body", body, mt.M["paint"], bevel=0.06))
    OBJ["veh_body"] = parts[-1]
    cabin = []
    for sx in (-1, 1):
        cabin += [(sx * 0.86, -2.22, 1.03), (sx * 0.86, 1.05, 1.0), (sx * 0.72, -1.98, 1.62), (sx * 0.72, 0.05, 1.64)]
    parts.append(_hull("veh_cabin", cabin, mt.M["glass_dark"], bevel=0.04))
    roof = []
    for sx in (-1, 1):
        roof += [(sx * 0.73, -2.0, 1.60), (sx * 0.73, 0.06, 1.62), (sx * 0.70, -1.95, 1.68), (sx * 0.70, 0.0, 1.69)]
    parts.append(_hull("veh_roof", roof, mt.M["paint"], bevel=0.02))
    # pillars: the C pillar and the tailgate frame, painted
    for sx in (-1, 1):
        parts.append(_hull(f"veh_cpillar_{sx}", [(sx * 0.87, -2.24, 1.03), (sx * 0.87, -1.75, 1.03),
                                                  (sx * 0.73, -1.97, 1.61), (sx * 0.73, -1.70, 1.62),
                                                  (sx * 0.83, -2.24, 1.03), (sx * 0.70, -1.97, 1.61)],
                           mt.M["paint"], bevel=0.01))
    parts.append(_box("veh_bumper", (1.86, 0.12, 0.22), (0, -2.36, 0.42), mt.M["trim"], bevel=0.03))
    parts.append(_box("veh_plate", (0.31, 0.012, 0.155), (0, -2.405, 0.66), mt.M["plate"], bevel=0.004))
    for sx in (-1, 1):
        # (fix round 1) two small lamp lenses 1.3 m apart in dark housings, dull warm grey, not bars
        parts.append(_box(f"veh_tailhouse_{sx}", (0.31, 0.05, 0.12), (sx * 0.65, -2.33, 0.96), mt.M["trim"],
                          bevel=0.012))
        parts.append(_box(f"veh_tail_{sx}", (0.25, 0.02, 0.08), (sx * 0.65, -2.36, 0.96), mt.M["tail_lamp"],
                          bevel=0.008))
        parts.append(_box(f"veh_head_{sx}", (0.34, 0.04, 0.09), (sx * 0.64, 2.37, 0.80), mt.M["head_lamp"],
                          bevel=0.012))
        for sy in (-1, 1):
            w = _cyl(f"veh_wheel_{sx}_{sy}", 0.37, 0.25, (sx * 0.80, sy * 1.42, 0.37), mt.M["tyre"], verts=24,
                     rot=(0, math.pi / 2, 0))
            parts.append(w)
            parts.append(_cyl(f"veh_hub_{sx}_{sy}", 0.22, 0.02, (sx * 0.93, sy * 1.42, 0.37), mt.M["trim"], verts=16,
                              rot=(0, math.pi / 2, 0)))
    # the lamps' light: a weak point behind each tail lamp that spills on the wet road; headlight beams ahead
    for sx in (-1, 1):
        li = bpy.data.lights.new(f"tail_light_{sx}", "POINT")
        li.energy, li.color, li.shadow_soft_size = 5.0, (0.78, 0.64, 0.60), 0.04
        lo = _link(bpy.data.objects.new(f"tail_light_{sx}", li))
        lo.location = (sx * 0.65, -2.43, 0.96)
        lo.visible_camera = False
        parts.append(lo)
    for sx in (-1, 1):
        li = bpy.data.lights.new(f"headlight_{sx}", "SPOT")
        li.energy, li.color = 70000.0, (0.88, 0.92, 1.0)
        li["base_energy"] = 70000.0
        li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(42), 0.45, 0.06
        lo = _link(bpy.data.objects.new(f"headlight_{sx}", li))
        # a spot shines along its local -Z: turn it to point along +Y, a little down
        lo.location, lo.rotation_euler = (sx * 0.64, 2.42, 0.80), (math.radians(87.0), 0, 0)
        parts.append(lo)
    for p in parts:
        p.parent = root
    OBJ["vehicle"] = root
    # air round the vehicle so its beams show: only the lamps scatter in it (the world is kept out of volumes)
    hm = bpy.data.materials.new("beam_haze")
    hm.use_nodes = True
    nt = hm.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = 0.012
    pv.inputs["Anisotropy"].default_value = 0.55
    pv.inputs["Color"].default_value = (0.85, 0.88, 0.92, 1)
    nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    haze = _box("beam_haze", (34.0, 44.0, 14.0), (0, 18.0, 6.0), hm)
    haze.visible_shadow = False
    haze.parent = root
    OBJ["beam_haze"] = haze
    return root


def place_vehicle(s, lane_t=18.75, yaw_deg=0.0):
    """On the up-canyon lane at s, following the road; `yaw_deg` turns it further into the bend (to the right)."""
    root = OBJ["vehicle"]
    p = g.to_world(s, lane_t, g.ROAD_Z + 0.06)
    root.location = tuple(p)
    root.rotation_euler = (0, 0, -g.heading(s) - math.radians(yaw_deg))


def set_beams(headlights=1.0, haze=1.0):
    """Scale the headlights and the air round the vehicle that shows their beams."""
    for ob in OBJ["vehicle"].children:
        if ob.type == "LIGHT" and "base_energy" in ob.data.keys():
            ob.data.energy = ob.data["base_energy"] * headlights
    pv = [n for n in OBJ["beam_haze"].active_material.node_tree.nodes if n.bl_idname == "ShaderNodeVolumePrincipled"][0]
    pv.inputs["Density"].default_value = 0.012 * haze
    OBJ["beam_haze"].hide_render = haze <= 0.0 or OBJ["vehicle"].children[0].hide_render


def vehicle_clear_of(names, samples=6):
    """BVH overlap test: does the vehicle's body volume intersect the named objects (the terrain)? Returns a list of
    the names it touches."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    body = OBJ.get("veh_body")
    if body is None:
        return []
    bt = BVHTree.FromObject(body, dg)
    hits = []
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        # the terrain is huge: build its tree only in a box round the vehicle
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        c = OBJ["vehicle"].matrix_world.translation
        verts = [mw @ v.co for v in me.vertices]
        keep = {i for i, v in enumerate(verts) if (v - c).length < 12.0}
        polys = [list(p.vertices) for p in me.polygons if all(i in keep for i in p.vertices)]
        idx = sorted({i for p in polys for i in p})
        remap = {i: k for k, i in enumerate(idx)}
        tt = BVHTree.FromPolygons([verts[i] for i in idx], [[remap[i] for i in p] for p in polys])
        ev.to_mesh_clear()
        bt2 = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
                                   [list(p.vertices) for p in body.data.polygons])
        if bt2.overlap(tt):
            hits.append(nm)
    return hits


# ---------------------------------------------------------------- the phone under the water
PHONE = dict(w=0.0750, l=0.1550, d=0.0080, r=0.0095, disp_w=0.0690, disp_l=0.1490, disp_r=0.0068)


def _rounded_rect(w, l, r, seg=8):
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180),
                         (w / 2 - r, -l / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def phone():
    """A generic slab phone (no brand, no buttons that read): a rounded satin frame, a black glass face, the display
    a separate flat rectangle `screen_phone` 0.1 mm proud of the glass (local XY, facing +Z) so its corners can be
    projected. Built at the origin face up, long axis along local Y; parented to the empty `phone`, placed per camera.
    The amber point light sits just in front of the display; the halo volume is placed round it per camera."""
    P = PHONE
    root = _link(bpy.data.objects.new("phone", None))
    bm = bmesh.new()
    ring = _rounded_rect(P["w"], P["l"], P["r"])
    bot = [bm.verts.new((x, y, -P["d"] / 2)) for (x, y) in ring]
    top = [bm.verts.new((x, y, P["d"] / 2)) for (x, y) in ring]
    bm.faces.new(bot[::-1])
    ft = bm.faces.new(top)
    ft.material_index = 1
    n = len(ring)
    for i in range(n):
        bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
    me = bpy.data.meshes.new("phone_body")
    bm.to_mesh(me)
    bm.free()
    body = _link(bpy.data.objects.new("phone_body", me))
    me.materials.append(mt.M["phone_body"])
    me.materials.append(mt.M["phone_bezel"])
    bv = body.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.0024, 5, "ANGLE"
    bv.angle_limit = math.radians(50)
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    # the display: a flat rectangle (the corners the graphics need), its own glass and glow
    me = bpy.data.meshes.new("screen_phone")
    hw, hl = P["disp_w"] / 2, P["disp_l"] / 2
    me.from_pydata([(-hw, -hl, 0), (hw, -hl, 0), (hw, hl, 0), (-hw, hl, 0)], [], [(0, 1, 2, 3)])
    lay = me.uv_layers.new(name="UVMap")
    for k, uv in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        lay.data[k].uv = uv
    scr = _link(bpy.data.objects.new("screen_phone", me))
    scr.location = (0, 0, P["d"] / 2 + 0.0001)
    me.materials.append(mt.M["phone_screen"])
    # side buttons (generic: one on the right, two on the left), so the slab reads as a phone
    btns = []
    for (sx, y, ln) in ((1, 0.022, 0.020), (-1, 0.030, 0.012), (-1, 0.047, 0.012)):
        bt = _box(f"phone_btn_{len(btns)}", (0.0016, ln, 0.0030), (sx * (P["w"] / 2 + 0.0005), y, 0.0),
                  mt.M["phone_button"], bevel=0.0006)
        btns.append(bt)
    for o in [body, scr] + btns:
        o.parent = root
    # the display's light into the water: an area the size of the display just in front of it, facing out
    li = bpy.data.lights.new("phone_light", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", P["disp_w"], P["disp_l"]
    li.energy, li.color = 0.9, (1.0, 0.52, 0.17)
    lo = _link(bpy.data.objects.new("phone_light", li))
    lo.location, lo.rotation_euler = (0, 0, P["d"] / 2 + 0.004), (math.pi, 0, 0)
    lo.parent = root
    # the light only lights: what the camera sees of the display is its own glass and glow
    lo.visible_camera = lo.visible_glossy = lo.visible_transmission = False
    vol = _box("phone_halo", (1.6, 1.6, 0.8), (0, 0, 0), mt.M["glow_water"])
    vol.visible_shadow = False
    OBJ["phone"], OBJ["phone_light"], OBJ["phone_halo"], OBJ["screen_phone"] = root, lo, vol, scr
    OBJ["phone_body"] = body
    return root


def water_lights():
    """For the cameras that look straight down into the water: the sky card (the open sky as the water mirrors it;
    glossy and transmission rays only) and a soft cold key from the open sky above, for the close shot, placed off to
    the side so its mirror image falls outside the frame. Both hidden unless a camera turns them on."""
    me = bpy.data.meshes.new("sky_card")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=200.0)
    bm.to_mesh(me)
    bm.free()
    card = _link(bpy.data.objects.new("sky_card", me))
    me.materials.append(mt.M["sky_card"])
    card.visible_camera = False
    card.visible_diffuse = False
    card.visible_shadow = False
    card.visible_volume_scatter = False
    card.hide_render = True
    li = bpy.data.lights.new("water_key", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", 3.0, 1.5
    li.energy, li.color = 40.0, (0.70, 0.80, 1.0)
    key = _link(bpy.data.objects.new("water_key", li))
    key.hide_render = True
    OBJ["sky_card"], OBJ["water_key"] = card, key


RIM = dict(azimuth=35.0, elevation=30.0, angle=10.0, strength=7.0, colour=(0.60, 0.72, 1.0))


def aim_canyon_light(azimuth=None, elevation=None):
    ob = OBJ["canyon_light"]
    az = math.radians(RIM["azimuth"] if azimuth is None else azimuth)
    el = math.radians(RIM["elevation"] if elevation is None else elevation)
    d = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el)))
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def canyon_light():
    """The last light from the canyon's opening up the road: a broad cold sun (16 degrees across, low over the far
    end), so ridge tops, tree tips and the rail's top crest take a cool rim while the wall bases fall off into the
    shadow of the bends. Its strength is set per camera."""
    li = bpy.data.lights.new("canyon_light", "SUN")
    li.angle = math.radians(RIM["angle"])
    li.energy, li.color = RIM["strength"], RIM["colour"]
    ob = _link(bpy.data.objects.new("canyon_light", li))
    # it lights surfaces only: in the headlight haze it would light the haze box's straight edges
    ob.visible_volume_scatter = False
    OBJ["canyon_light"] = ob
    aim_canyon_light()
    return ob


def close_extras(centre, cam_loc, rs=None):
    """For water_close: motes in the water between the camera and the phone (0.5-1.5 mm matte specks), a black floor
    far below (the depth falls off into the water's own cold haze, no bed), and a cool spot from above whose Voronoi
    gobo throws a faint caustic net on the phone. All hidden unless the close camera turns them on."""
    rs = rs or np.random.RandomState(17)
    c = np.asarray(centre, float)
    C = np.asarray(cam_loc, float)
    bm = bmesh.new()
    n = 0
    while n < 480:
        # along the line of sight, from just under the surface to a little below the phone, inside a cone round it
        k = rs.uniform(0.0, 1.0)
        depth = rs.uniform(0.004, 0.32)
        axis = C + (c - C) * (1.0 - 0.08 * k)
        spread = 0.04 + 0.30 * rs.rand()
        p = np.array([axis[0], axis[1], 0.0]) + np.array([rs.normal(0, spread), rs.normal(0, spread), -depth])
        if p[2] > -0.003:
            continue
        r = rs.uniform(0.00025, 0.00075)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(Vector(p)))
        n += 1
    me = bpy.data.meshes.new("motes")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mt.M["mote"])
    motes = _link(bpy.data.objects.new("motes", me))
    motes.hide_render = True
    floor = _box("deep_floor", (24.0, 24.0, 0.02), (float(c[0]), float(c[1]), -2.85), mt.M["deep_black"])
    floor.hide_render = True
    li = bpy.data.lights.new("caustic_spot", "SPOT")
    # (preview 2) the spot sits in the water a little under the surface, above the phone: a light above the
    # surface cannot reach through it (refractive caustics are off), so the first try threw nothing
    li.energy, li.color = 1.5, (0.70, 0.80, 1.0)
    li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(70.0), 0.5, 0.002
    li.use_nodes = True
    nt = li.node_tree
    em = nt.nodes["Emission"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (8.0, 8.0, 8.0)
    nt.links.new(tc.outputs["Normal"], mp.inputs["Vector"])
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    vo.inputs["Scale"].default_value = 1.0
    nt.links.new(mp.outputs["Vector"], vo.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.08
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.18
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], em.inputs["Strength"])
    spot = _link(bpy.data.objects.new("caustic_spot", li))
    spot.visible_camera = spot.visible_glossy = spot.visible_transmission = False
    spot.visible_volume_scatter = False
    sp = np.array([c[0] + 0.02, c[1] - 0.015, -0.02])
    spot.location = tuple(sp)
    spot.rotation_euler = Vector(tuple(c - sp)).to_track_quat("-Z", "Y").to_euler()
    spot.hide_render = True
    OBJ["motes"], OBJ["deep_floor"], OBJ["caustic_spot"] = motes, floor, spot


def build(clear_views=(), extra_trees=()):
    OBJ.clear()
    mt.build_all()
    mt.phone_glass("phone_bezel")
    mt.water(g.EDDY)
    terrain()
    far_ridges()
    water()
    road()
    guardrail()
    delineators()
    boulders()
    trees(clear_views, extra_trees)
    vehicle()
    phone()
    water_lights()
    canyon_light()
