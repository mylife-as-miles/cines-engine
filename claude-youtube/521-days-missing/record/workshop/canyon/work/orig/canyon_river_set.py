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


def guardrail():
    """A W-beam on steel posts with blockouts, along the river side; each end turns down into the ground."""
    s0, s1 = RAIL_S
    ss = np.arange(s0, s1 + 0.01, 0.25)
    # W profile (lateral offset toward the road, height about the beam's centre)
    prof = np.array([(0.0, -0.160), (0.020, -0.150), (0.080, -0.105), (0.083, -0.080), (0.030, -0.012),
                     (0.030, 0.012), (0.083, 0.080), (0.080, 0.105), (0.020, 0.150), (0.0, 0.160)])
    centre = 4.445 + 0.62
    end = 7.5
    V, F = [], []
    for i, s in enumerate(ss):
        drop = 0.0
        if s - s0 < end:
            drop = (1 - (s - s0) / end) ** 1.4 * 0.72
        if s1 - s < end:
            drop = (1 - (s1 - s) / end) ** 1.4 * 0.72
        for (dt, dz) in prof:
            V.append(g.to_world(s, g.RAIL_T - 0.083 + dt, centre - drop + dz))
    n = len(prof)
    for i in range(len(ss) - 1):
        for j in range(n - 1):
            a, b = i * n + j, i * n + j + 1
            F.append((a, b, b + n, a + n))
    ob = _mesh("guardrail", np.array(V), F, mt.M["galvanised"])
    so = ob.modifiers.new("solid", "SOLIDIFY")
    so.thickness, so.offset = 0.0045, -1.0
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    OBJ["guardrail"] = ob
    # posts every 1.905 m (6 ft 3 in): W6 steel posts, a blockout between post and beam
    bm_p, bm_b = bmesh.new(), bmesh.new()
    for s in np.arange(s0 + 2.0, s1 - 1.0, 1.905):
        th = g.heading(s)
        rot = Matrix.Rotation(-th, 4, "Z")
        gz = 4.40
        p = Vector(g.to_world(s, g.POST_T, 4.395))
        m = Matrix.Translation(p) @ rot @ Matrix.Diagonal((0.152, 0.102, 1.59, 1))
        bmesh.ops.create_cube(bm_p, size=1.0, matrix=m)
        q = Vector(g.to_world(s, (g.POST_T + g.RAIL_T - 0.083) / 2 + 0.01, centre))
        m = Matrix.Translation(q) @ rot @ Matrix.Diagonal((0.15, 0.19, 0.30, 1))
        bmesh.ops.create_cube(bm_b, size=1.0, matrix=m)
    for name, bm, mat in (("rail_posts", bm_p, mt.M["post_steel"]), ("rail_blocks", bm_b, mt.M["blockout"])):
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = _link(bpy.data.objects.new(name, me))
        ob.data.materials.append(mat)
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments = 0.008, 3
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


def boulders():
    rs = np.random.RandomState(5)
    meshes = [_boulder_mesh(f"boulder_mesh_{i}", rs) for i in range(9)]
    n = 0
    # rip-rap on the bank below the rail, densest where the cameras look, and a few in and along the river
    places = []
    for s in np.arange(-170, 260, 0.85):
        for row in range(3):
            t = rs.uniform(8.2, 11.6) if row else rs.uniform(7.4, 8.6)
            places.append((s + rs.uniform(-0.4, 0.4), t, rs.uniform(0.35, 0.85) * (1.2 if row == 0 else 1.0)))
    for s in rs.uniform(-170, 260, 150):
        places.append((s, rs.uniform(-10.5, -6.8), rs.uniform(0.3, 1.2) * rs.choice([0.6, 1.0, 1.0, 1.6])))
    for s in rs.uniform(-150, 260, 26):
        places.append((s, rs.uniform(-6.5, 5.0), rs.uniform(0.5, 1.3)))
    # the far bank's top where the wide stands: rock and scree in its foreground
    for s in rs.uniform(-1.0, 34.0, 38):
        places.append((s, rs.uniform(-14.0, -10.4), rs.uniform(0.35, 1.0)))
    es, et = g.EDDY
    for (s, t, sc) in places:
        if (s - es) ** 2 + (t - et) ** 2 < 2.6 ** 2 and t < 8.0:
            continue          # the slack water where the rings spread stays open
        z = float(g.height(s, t))
        if t < 7.6:
            z = max(z, -0.9)
        ob = _link(bpy.data.objects.new(f"rock_{n}", meshes[rs.randint(len(meshes))]))
        p = g.to_world(s, t, z - sc * 0.12)          # bedded, not sitting on the ground
        ob.location = tuple(p)
        ob.scale = (sc, sc, sc)
        ob.rotation_euler = (rs.uniform(-0.25, 0.25), rs.uniform(-0.25, 0.25), rs.uniform(0, 6.28))
        n += 1
    print(f"CANYON boulders: {n}", flush=True)


# ---------------------------------------------------------------- conifers
def _tree_mesh(name, rs, h=1.0):
    """A spruce/fir at unit height: a thin trunk and jagged overlapping tiers, so the silhouette reads as branches."""
    bm = bmesh.new()
    tiers = rs.randint(11, 16)
    R = 0.2
    top = 1.0
    for k in range(tiers):
        f = k / tiers
        z0 = 0.08 + f * 0.86
        r = R * (1 - f) ** 0.85 * rs.uniform(0.85, 1.12) + 0.008
        hgt = (0.86 / tiers) * rs.uniform(1.8, 2.4)
        pts = 11
        ring = []
        rot = rs.uniform(0, 6.28)
        for i in range(pts * 2):
            a = rot + i * math.pi / pts
            rr = r * (1.0 if i % 2 == 0 else rs.uniform(0.35, 0.6))
            droop = -0.02 * (1 if i % 2 == 0 else 0)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z0 + droop)))
        apex = bm.verts.new((rs.uniform(-0.01, 0.01), rs.uniform(-0.01, 0.01), min(top, z0 + hgt)))
        under = bm.verts.new((0, 0, z0 + hgt * 0.12))
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            bm.faces.new((a, b, apex))
            bm.faces.new((b, a, under))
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
    variants = [_tree_mesh(f"conifer_{i}", rs) for i in range(6)]
    slots = g.tree_slots()
    views = [(np.asarray(C, float), A, lens, d) for (C, A, lens, d) in clear_views]
    n = 0
    for i, (s, t, z, h, r, var) in enumerate(slots):
        p = g.to_world(s, t, z)
        rot = (rs.uniform(-0.03, 0.03), rs.uniform(-0.03, 0.03), rs.uniform(0, 6.28))
        if views and _in_view(p, r, h, views):
            continue
        me, tr = variants[var % len(variants)]
        for mesh, tag in ((me, "c"), (tr, "k")):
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
        parts.append(_box(f"veh_tail_{sx}", (0.42, 0.04, 0.085), (sx * 0.64, -2.37, 0.96), mt.M["tail_lamp"],
                          bevel=0.012))
        parts.append(_box(f"veh_tailwrap_{sx}", (0.04, 0.20, 0.085), (sx * 0.905, -2.25, 0.96), mt.M["tail_lamp"],
                          bevel=0.012))
        parts.append(_box(f"veh_head_{sx}", (0.34, 0.04, 0.09), (sx * 0.64, 2.37, 0.80), mt.M["head_lamp"],
                          bevel=0.012))
        for sy in (-1, 1):
            w = _cyl(f"veh_wheel_{sx}_{sy}", 0.37, 0.25, (sx * 0.80, sy * 1.42, 0.37), mt.M["tyre"], verts=24,
                     rot=(0, math.pi / 2, 0))
            parts.append(w)
            parts.append(_cyl(f"veh_hub_{sx}_{sy}", 0.22, 0.02, (sx * 0.93, sy * 1.42, 0.37), mt.M["trim"], verts=16,
                              rot=(0, math.pi / 2, 0)))
    # the lamps' light: tail glow on the road behind, headlight beams ahead
    li = bpy.data.lights.new("tail_glow", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", 1.6, 0.12
    li.energy, li.color = 3.0, (0.62, 0.48, 0.46)
    lo = _link(bpy.data.objects.new("tail_glow", li))
    lo.location, lo.rotation_euler = (0, -2.45, 0.96), (math.radians(-80), 0, 0)
    parts.append(lo)
    for sx in (-1, 1):
        li = bpy.data.lights.new(f"headlight_{sx}", "SPOT")
        li.energy, li.color = 70000.0, (0.88, 0.92, 1.0)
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


def place_vehicle(s, lane_t=18.75):
    root = OBJ["vehicle"]
    p = g.to_world(s, lane_t, g.ROAD_Z + 0.06)
    root.location = tuple(p)
    root.rotation_euler = (0, 0, -g.heading(s))


# ---------------------------------------------------------------- the phone under the water
PHONE = dict(w=0.0742, l=0.1522, d=0.0080, r=0.0095, disp_w=0.0682, disp_l=0.1462, disp_r=0.0068)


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
    bv.width, bv.segments, bv.limit_method = 0.0016, 4, "ANGLE"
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
    for o in (body, scr):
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
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40.0)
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
