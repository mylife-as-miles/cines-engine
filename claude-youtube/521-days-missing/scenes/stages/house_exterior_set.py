"""The set for the house exterior: an anonymous single-storey frame house on a dry lot in a small high-desert town.

Plan (metres, Z up). The county road runs along X (asphalt y -3.4..3.4 with ragged, crumbling edges, 1.5 m gravel
shoulders), the house lot is north of it (+Y). The ground is a real mesh: fine (0.5 m) round the lot, coarser out to
3 km, gently uneven (0.1-0.3 m over 8-20 m) away from the road, the house and the drive, and the lot sits on a low
rise: the valley floor falls 1.4 m between 70 and 240 m from the house, so from far off the house stands up a little.
ground_z(x, y) gives the mesh height anywhere; everything placed on the ground uses it.

The house: footprint x -6..6, y 12..20, a raised board-formed concrete foundation (FOUND high) with ONE small
basement window at ground level in its front face (x 2.6..3.4, glass 0.14 m back in the reveal), lap-sided walls,
a low gable roof (ridge along X, 18 degrees) of three-tab shingles, a small shed-roofed porch over a concrete stoop
at the front door (x -2.45..-1.55), two front windows with closed blinds, corner boards and casings. Behind the
front door a narrow hall (1.2 m wide, 4 m deep, board floor, skirting) ends in a doorway to a dark room. Behind the
basement window a dark basement holds the only warm light of the stage: a phone's small amber screen propped on a
shelf 1.15 m in, one weak amber light beside it and a tiny amber spill just inside the glass. A dark vehicle
stands unlit at the end of a two-track dirt drive. Low fences of steel T-posts and wire run along the road;
wooden utility poles carry sagging lines down the road; the pole down the road carries a pale-gold streetlamp
(a lit drop glass, a wide pool on the road and a soft spill toward the house); the
next lamp along the road stands west of the wide lens, outside its frame. Two neighbours of other kinds (a
single-wide mobile home far behind, a metal shed far to the right) and a hip-roofed house down the road, three
layers of low bare hills (house_exterior_far.py), bunchgrass and sagebrush as geometry (house_exterior_veg.py).
No number, name, sign or text anywhere.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Vector

import setkit as sk
import house_exterior_mats as mt
import house_exterior_cars as cars
import house_exterior_veg as veg
import house_exterior_word as word

M = mt.M
OBJ = {}

# ---------------------------------------------------------------- dimensions
HX0, HX1, HY0, HY1 = -6.0, 6.0, 12.0, 20.0      # house footprint (front wall face at y = 12)
FOUND = 0.75                                      # floor level / top of foundation
WALL_T = 0.16
EAVE = FOUND + 2.45                               # top of the walls (3.2)
PITCH = math.radians(18.0)
RIDGE_Y = (HY0 + HY1) / 2
RIDGE = EAVE + (HY1 - HY0) / 2 * math.tan(PITCH)  # 4.5
OVER, RAKE = 0.45, 0.35
DOOR = (-2.45, -1.55, FOUND, FOUND + 2.03)        # x0, x1, z0, z1
WINDOWS = [(0.4, 1.6, FOUND + 0.85, FOUND + 2.05), (3.7, 4.9, FOUND + 0.85, FOUND + 2.05)]
SIDE_WINDOWS = [("L", 15.0, 16.2), ("R", 16.4, 17.6)]
BWIN = (2.6, 3.4, 0.12, 0.48)                     # the basement window in the foundation's front face
CAP_Z = 0.505                                     # top of the steel ledge over it
BGLASS_Y = HY0 + 0.1                              # glass plane: 0.14 m back from the foundation face (11.96)
STOOP = (-3.25, -0.75, 10.75, HY0)                # x0, x1, y0, y1
CAR = (9.2, 15.6)
DRIVE = (7.45, 10.95, 4.7, 19.4)                  # x0, x1, y0, y1
STREETLAMP_X = 21.0
POLES_X = (-26.0, STREETLAMP_X, 66.0)
POLE_Y = 5.4
WEST_LAMP = (-36.0, -5.6)                          # the lamp just outside the wide frame, on the south shoulder
ROAD_HW, SHOULDER = 3.4, 1.5
# the words that stand here (house_exterior_word): capitals' height (m), the middle (x, y), the turn from +X (degrees)
WORD_ARTICLES = ("THE ARTICLES", 0.50, (-16.88, -7.3), -50.0)     # in the grass of the south verge, before the wide lens
WORD_OCTOBER = ("OCTOBER 2026", 0.105, (3.0, 11.912), 0.0)        # on the steel ledge over the basement window
WIDE_EYE, WIDE_AIM = (-20.5, -12.2, 1.1), (1.9, 7.75)
NB_MOBILE = (41.0, 206.0)                          # the mobile home behind the lot
FENCE_N, FENCE_S = 6.6, -10.6                    # the south field fence stands back from the road
DROP = 1.4                                        # the lot's rise above the valley floor
NZ = veg.Noise2(5)
GRID = {}


# ---------------------------------------------------------------- helpers
def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bx(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    return sk.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=bevel)


def mesh_obj(name, verts, faces, mats, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return _link(bpy.data.objects.new(name, me))


def tube(name, p0, p1, r, m, verts=12):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = sk.cyl(name, r, d.length, (p0 + p1) / 2, m, verts=verts)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return ob


def wire(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, co in zip(sp.points, pts):
        p.co = (*co, 1.0)
    ob = _link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    return ob


def sag(a, b, droop, n=24):
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * t
    p[:, 2] -= droop * 4 * t[:, 0] * (1 - t[:, 0])
    return [tuple(v) for v in p]


def wall_pieces(prefix, u0, u1, z0, z1, holes, make):
    """Split a wall rectangle (u along the wall, z up) round rectangular holes; make(name, ua, ub, za, zb)."""
    cuts = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]})
    k = 0
    for ua, ub in zip(cuts[:-1], cuts[1:]):
        if ub - ua < 1e-6:
            continue
        mid = (ua + ub) / 2
        spans = sorted((h[2], h[3]) for h in holes if h[0] < mid < h[1])
        z = z0
        for (ha, hb) in spans:
            if ha > z + 1e-6:
                make(f"{prefix}_{k}", ua, ub, z, ha)
                k += 1
            z = max(z, hb)
        if z1 > z + 1e-6:
            make(f"{prefix}_{k}", ua, ub, z, z1)
            k += 1


def _aim(ob, d):
    """Point a light's -Z along direction d."""
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector(d).normalized())


# ---------------------------------------------------------------- terrain
def _rect_dist(x, y, x0, x1, y0, y1):
    dx = np.maximum(np.maximum(x0 - x, x - x1), 0.0)
    dy = np.maximum(np.maximum(y0 - y, y - y1), 0.0)
    return np.hypot(dx, dy)


def terrain(x, y):
    """Design height of the land: the lot's low rise, small undulations off the road, house and drive, and a broad
    roll across the valley floor."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    r = np.hypot(x, y - 16.0)
    rise = -DROP * veg.smooth(70.0, 240.0, r)
    ay = np.abs(y)
    edge = ROAD_HW + SHOULDER
    w = veg.smooth(edge + 0.3, edge + 2.8, ay)
    w = w * veg.smooth(0.8, 4.0, _rect_dist(x, y, HX0 - 0.2, HX1 + 0.2, STOOP[2] - 0.8, HY1 + 0.2))
    w = w * veg.smooth(0.3, 2.5, _rect_dist(x, y, *DRIVE))
    small = 0.5 * (NZ.fbm(x / 12.0, y / 12.0, 3) - 0.5) + 0.06 * (NZ(x / 2.2 + 50.0, y / 2.2) - 0.5)
    broad = 1.0 * (NZ.fbm(x / 170.0 + 40.0, y / 170.0 - 20.0, 2) - 0.5) * veg.smooth(40.0, 160.0, r) * veg.smooth(6.0, 25.0, ay)
    return rise + small * w + broad


def _axis(lo, hi, step, ext, extra, grow=1.17):
    fine = np.arange(lo, hi + 1e-9, step)
    pos, d, p = [], step, hi
    while p < ext:
        d *= grow
        p = min(p + d, ext)
        pos.append(p)
    neg, d, p = [], step, lo
    while p > -ext:
        d *= grow
        p = max(p - d, -ext)
        neg.append(p)
    return np.unique(np.round(np.concatenate([neg, fine, pos, extra]), 4))


def ground_z(x, y):
    """Height of the ground mesh at any point: the same two triangles per grid cell as the mesh (split along the
    (i, j)-(i+1, j+1) diagonal), so anything placed with it sits exactly on the rendered surface."""
    xs, ys, Z = GRID["xs"], GRID["ys"], GRID["Z"]
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    j = np.clip(np.searchsorted(ys, y) - 1, 0, len(ys) - 2)
    tx = np.clip((x - xs[i]) / (xs[i + 1] - xs[i]), 0, 1)
    ty = np.clip((y - ys[j]) / (ys[j + 1] - ys[j]), 0, 1)
    z00, z10, z01, z11 = Z[i, j], Z[i + 1, j], Z[i, j + 1], Z[i + 1, j + 1]
    lower = z00 + tx * (z10 - z00) + ty * (z11 - z10)
    upper = z00 + ty * (z01 - z00) + tx * (z11 - z01)
    return np.where(tx >= ty, lower, upper)


def gzf(x, y):
    return float(ground_z(x, y))


def ground():
    h = (HX0 + 0.1, HX1 - 0.1, HY0 + 0.1, HY1 - 0.1)
    xs = _axis(-72.0, 72.0, 0.5, 3200.0, [h[0], h[1]])
    ys = _axis(-40.0, 72.0, 0.5, 3200.0, [h[2], h[3]])
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    Z = terrain(X, Y)
    GRID.update(xs=xs, ys=ys, Z=Z)
    nx, ny = len(xs), len(ys)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij")
    a = i * ny + j
    cx = ((xs[:-1] + xs[1:]) / 2)[:, None] * np.ones(ny - 1)[None, :]
    cy = ((ys[:-1] + ys[1:]) / 2)[None, :] * np.ones(nx - 1)[:, None]
    keep = ~((cx > h[0]) & (cx < h[1]) & (cy > h[2]) & (cy < h[3])).ravel()
    a = a.ravel()[keep]
    t1 = np.stack([a, a + ny, a + ny + 1], -1)
    t2 = np.stack([a, a + ny + 1, a + 1], -1)
    g = veg.mesh("ground", V, [np.concatenate([t1, t2])], M["ground"])
    OBJ["ground"] = g
    print(f"HOUSE ground: {len(V)} verts", flush=True)


def _strip(name, xs, cols, m, smooth=True):
    """A strip along X: cols is a list of (y_array, z_array) across it, in order."""
    nx, nc = len(xs), len(cols)
    V = np.zeros((nx, nc, 3))
    for c, (yy, zz) in enumerate(cols):
        V[:, c, 0], V[:, c, 1], V[:, c, 2] = xs, yy, zz
    i, c = np.meshgrid(np.arange(nx - 1), np.arange(nc - 1), indexing="ij")
    a = i * nc + c
    quads = np.stack([a, a + nc, a + nc + 1, a + 1], -1).reshape(-1, 4)
    return veg.mesh(name, V.reshape(-1, 3), [quads], m, smooth=smooth)


def road():
    xs = GRID["xs"]
    xs = xs[(xs >= -1400) & (xs <= 1400)]
    jl = 0.11 * (NZ.fbm(xs / 1.6 + 11.0, 3.0, 3) - 0.5) * 2 + 0.05 * (NZ(xs / 0.35, 9.0) - 0.5)
    jr = 0.11 * (NZ.fbm(xs / 1.6 - 7.0, 21.0, 3) - 0.5) * 2 + 0.05 * (NZ(xs / 0.35, 31.0) - 0.5)
    yl, yr = -ROAD_HW - jl, ROAD_HW + jr
    cols = []

    def col(yv, lift):
        zz = ground_z(xs, yv) + lift
        cols.append((yv, zz))
    col(yl - 0.05, -0.01)
    col(yl, 0.03)
    for yv in (-2.55, -1.7, -0.85, 0.0, 0.85, 1.7, 2.55):
        col(np.full(len(xs), yv), 0.035 + 0.025 * (1 - (yv / ROAD_HW) ** 2))
    col(yr, 0.03)
    col(yr + 0.05, -0.01)
    _strip("road", xs, cols, M["asphalt"])
    # shoulders: gravel from under the asphalt's edge out 1.5 m, the outer edge ragged, sinking into the dirt
    for sgn, nm, seed in ((-1, "shoulder_s", 41.0), (1, "shoulder_n", 63.0)):
        out = ROAD_HW + SHOULDER + 0.28 * (NZ.fbm(xs / 2.3 + seed, seed, 3) - 0.5) * 2
        cols = []
        for frac, lift in ((-0.2, 0.012), (0.3, 0.016), (0.75, 0.012), (1.0, -0.012)):
            yv = sgn * (ROAD_HW + frac * (out - ROAD_HW))
            cols.append((yv, ground_z(xs, yv) + lift))
        if sgn < 0:
            cols = cols[::-1]
        _strip(nm, xs, cols, M["gravel"])


def drive_and_path():
    # the drive: dirt with ruts, edges wandering, laid a few mm over the ground
    ys = np.arange(DRIVE[2], DRIVE[3] + 1e-6, 0.25)
    jl = 0.15 * (NZ.fbm(ys / 1.1, 77.0, 3) - 0.5) * 2
    jr = 0.15 * (NZ.fbm(ys / 1.1, 91.0, 3) - 0.5) * 2
    xa, xb = DRIVE[0] + jl, DRIVE[1] + jr
    cols = []
    for fr in (0.0, 0.08, 0.3, 0.5, 0.7, 0.92, 1.0):
        xv = xa + (xb - xa) * fr
        lift = -0.01 if fr in (0.0, 1.0) else 0.006
        cols.append((xv, ground_z(xv, ys) + lift))
    nx, nc = len(ys), len(cols)
    V = np.zeros((nx, nc, 3))
    for c, (xv, zz) in enumerate(cols):
        V[:, c, 0], V[:, c, 1], V[:, c, 2] = xv, ys, zz
    i, c = np.meshgrid(np.arange(nx - 1), np.arange(nc - 1), indexing="ij")
    a = i * nc + c
    quads = np.stack([a, a + 1, a + nc + 1, a + nc], -1).reshape(-1, 4)
    veg.mesh("drive", V.reshape(-1, 3), [quads], M["drive"])
    # a worn path from the drive to the stoop
    xs = np.arange(-1.2, DRIVE[0] + 0.3, 0.25)
    j0 = 0.12 * (NZ.fbm(xs / 0.9, 5.0, 3) - 0.5) * 2
    j1 = 0.12 * (NZ.fbm(xs / 0.9, 15.0, 3) - 0.5) * 2
    cols = []
    for yv, lift in ((9.9 + j0, -0.01), (10.05 + j0, 0.004), (10.7 + j1, 0.004), (10.85 + j1, -0.01)):
        cols.append((yv, ground_z(xs, yv) + lift))
    _strip("path", xs, cols, M["drive"])


# ---------------------------------------------------------------- the house
def house():
    T = WALL_T
    # foundation: front face in pieces round the basement window, the other three sides whole; bevelled arrises

    def fnd(name, ua, ub, za, zb):
        # unbevelled, flat-shaded: coplanar pieces read as one cast wall (bevelled ones shaded as separate panels)
        bx(name, ua, ub, HY0 - 0.04, HY0 + 0.22, za, zb, M["concrete"])
    wall_pieces("found_front", HX0 - 0.04, HX1 + 0.04, -0.3, FOUND, [(BWIN[0], BWIN[1], BWIN[2], BWIN[3])], fnd)
    bx("found_back", HX0 - 0.04, HX1 + 0.04, HY1 - 0.22, HY1 + 0.04, -0.3, FOUND, M["concrete"], bevel=0.012)
    bx("found_l", HX0 - 0.04, HX0 + 0.22, HY0, HY1, -0.3, FOUND, M["concrete"], bevel=0.012)
    bx("found_r", HX1 - 0.22, HX1 + 0.04, HY0, HY1, -0.3, FOUND, M["concrete"], bevel=0.012)
    # sill plate / skirt board where the siding meets the concrete, with a metal drip flashing under it
    bx("skirt_front", HX0 - 0.06, HX1 + 0.06, HY0 - 0.07, HY0 + 0.02, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("skirt_back", HX0 - 0.06, HX1 + 0.06, HY1 - 0.02, HY1 + 0.07, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("skirt_l", HX0 - 0.07, HX0 + 0.02, HY0 - 0.06, HY1 + 0.06, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("skirt_r", HX1 - 0.02, HX1 + 0.07, HY0 - 0.06, HY1 + 0.06, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("flashing_front", HX0 - 0.07, HX1 + 0.07, HY0 - 0.085, HY0 - 0.04, FOUND - 0.035, FOUND - 0.015, M["galv"], bevel=0.003)

    # walls
    def front(name, ua, ub, za, zb):
        bx(name, ua, ub, HY0, HY0 + T, za, zb, M["siding"])
    wall_pieces("wall_front", HX0, HX1, FOUND + 0.14, EAVE, [DOOR] + WINDOWS, front)
    bx("wall_back", HX0, HX1, HY1 - T, HY1, FOUND + 0.14, EAVE, M["siding"])

    def side_l(name, ua, ub, za, zb):
        bx(name, HX0, HX0 + T, ua, ub, za, zb, M["siding"])

    def side_r(name, ua, ub, za, zb):
        bx(name, HX1 - T, HX1, ua, ub, za, zb, M["siding"])
    wz0, wz1 = FOUND + 0.85, FOUND + 2.05
    wall_pieces("wall_l", HY0 + T, HY1 - T, FOUND + 0.14, EAVE, [(15.0, 16.2, wz0, wz1)], side_l)
    wall_pieces("wall_r", HY0 + T, HY1 - T, FOUND + 0.14, EAVE, [(16.4, 17.6, wz0, wz1)], side_r)
    for side, x in (("l", HX0), ("r", HX1)):
        xi = x + (T if side == "l" else -T)
        v = [(x, HY0, EAVE), (x, HY1, EAVE), (x, RIDGE_Y, RIDGE), (xi, HY0, EAVE), (xi, HY1, EAVE), (xi, RIDGE_Y, RIDGE)]
        mesh_obj(f"gable_{side}", v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M["siding"])
        vb = bx(f"gable_vent_{side}", x - 0.03, x + 0.03, RIDGE_Y - 0.25, RIDGE_Y + 0.25, RIDGE - 0.85, RIDGE - 0.45, M["trim"], bevel=0.01)
        vb.location.x += (-0.02 if side == "l" else 0.02)
        for k in range(5):
            bx(f"louvre_{side}{k}", x - 0.05, x + 0.05, RIDGE_Y - 0.21, RIDGE_Y + 0.21, RIDGE - 0.81 + k * 0.07, RIDGE - 0.79 + k * 0.07, M["dark_metal"])
    # interior: a board floor, a ceiling above the door head, and behind the front door a narrow hall to a doorway
    bx("interior_floor", HX0 + T, HX1 - T, HY0 + T, HY1 - T, FOUND - 0.02, FOUND, M["floor_in"])
    bx("interior_ceiling", HX0 + T, HX1 - T, HY0 + T, HY1 - T, FOUND + 2.15, FOUND + 2.17, M["interior"])
    hx0, hx1, hy1 = -2.6, -1.4, 16.2
    hz = FOUND + 2.15
    bx("hall_wall_l", hx0 - 0.1, hx0, HY0 + T, hy1 + 0.1, FOUND, hz, M["interior"])
    bx("hall_wall_r", hx1, hx1 + 0.1, HY0 + T, hy1 + 0.1, FOUND, hz, M["interior"])
    dx0, dx1 = -2.25, -1.55                          # the doorway in the far wall, a little right of centre
    bx("hall_end_a", hx0, dx0, hy1, hy1 + 0.1, FOUND, hz, M["interior"])
    bx("hall_end_b", dx1, hx1, hy1, hy1 + 0.1, FOUND, hz, M["interior"])
    bx("hall_end_head", dx0, dx1, hy1, hy1 + 0.1, FOUND + 2.0, hz, M["interior"])
    for s, xx in (("l", dx0 - 0.06), ("r", dx1)):
        bx(f"hall_casing_{s}", xx, xx + 0.06, hy1 - 0.015, hy1, FOUND, FOUND + 2.06, M["trim"], bevel=0.004)
    bx("hall_casing_t", dx0 - 0.06, dx1 + 0.06, hy1 - 0.015, hy1, FOUND + 2.0, FOUND + 2.06, M["trim"], bevel=0.004)
    for nm, a, b, c, d in (("skirt_hl", hx0, hx0 + 0.015, HY0 + T, hy1, ), ("skirt_hr", hx1 - 0.015, hx1, HY0 + T, hy1),
                           ("skirt_ea", hx0, dx0 - 0.06, hy1 - 0.015, hy1), ("skirt_eb", dx1 + 0.06, hx1, hy1 - 0.015, hy1)):
        bx(nm, a, b, c, d, FOUND, FOUND + 0.09, M["trim"], bevel=0.003)
    # the dark room beyond the hall's doorway
    bx("room_back", -4.5, 0.4, 19.0, 19.1, FOUND, hz, M["interior"])
    bx("room_l", -4.6, -4.5, hy1, 19.0, FOUND, hz, M["interior"])
    bx("room_r", 0.4, 0.5, hy1, 19.0, FOUND, hz, M["interior"])
    bx("room_front_l", -4.5, hx0 - 0.1, hy1, hy1 + 0.1, FOUND, hz, M["interior"])
    bx("room_front_r", hx1 + 0.1, 0.4, hy1, hy1 + 0.1, FOUND, hz, M["interior"])

    # corner boards, frieze board under the eaves
    for x in (HX0, HX1):
        for y in (HY0, HY1):
            sx = -1 if x < 0 else 1
            sy = -1 if y < RIDGE_Y else 1
            xa, xb = sorted((x - sx * 0.1, x + sx * 0.03))
            ya, yb = sorted((y, y + sy * 0.03))
            bx(f"corner_{x}_{y}_a", xa, xb, ya, yb, FOUND + 0.1, EAVE, M["trim"], bevel=0.006)
            xa, xb = sorted((x, x + sx * 0.03))
            ya, yb = sorted((y - sy * 0.1, y))
            bx(f"corner_{x}_{y}_b", xa, xb, ya, yb, FOUND + 0.1, EAVE, M["trim"], bevel=0.006)
    bx("frieze_front", HX0 - 0.03, HX1 + 0.03, HY0 - 0.03, HY0 + 0.01, EAVE - 0.18, EAVE, M["trim"], bevel=0.005)
    bx("frieze_back", HX0 - 0.03, HX1 + 0.03, HY1 - 0.01, HY1 + 0.03, EAVE - 0.18, EAVE, M["trim"], bevel=0.005)

    # roof: two slabs, fascia, rake boards, ridge cap, a vent pipe
    run = (HY1 - HY0) / 2 + OVER
    slope_len = run / math.cos(PITCH) + 0.02
    thick = 0.09
    for side, sy in (("front", -1), ("back", 1)):
        cy = RIDGE_Y + sy * run / 2
        cz = RIDGE - run / 2 * math.tan(PITCH) + thick / 2 / math.cos(PITCH) + 0.02
        slab = sk.box(f"roof_{side}", (HX1 - HX0 + 2 * RAKE, slope_len, thick), (0, cy, cz), M["roof"], bevel=0.01)
        slab.rotation_euler = (PITCH if sy < 0 else -PITCH, 0, 0)
        ey = RIDGE_Y + sy * run
        ez = RIDGE - run * math.tan(PITCH)
        bx(f"fascia_{side}", HX0 - RAKE, HX1 + RAKE, ey - 0.03 if sy < 0 else ey - 0.02, ey + 0.02 if sy < 0 else ey + 0.03,
           ez - 0.2, ez + 0.03, M["trim"], bevel=0.006)
        bx(f"gutter_{side}", HX0 - RAKE + 0.05, HX1 + RAKE - 0.05, ey - 0.13 if sy < 0 else ey + 0.03, ey - 0.03 if sy < 0 else ey + 0.13,
           ez - 0.2, ez - 0.08, M["galv"], bevel=0.01)
        dx = HX1 + 0.08
        tube(f"downpipe_{side}", (dx, ey - 0.08 * -sy, ez - 0.18), (dx, ey - 0.08 * -sy, 0.25), 0.035, M["galv"])
        tube(f"downpipe_shoe_{side}", (dx, ey - 0.08 * -sy, 0.27), (dx, ey - 0.08 * -sy + 0.25 * sy, 0.08), 0.035, M["galv"])
        bx(f"soffit_{side}", HX0 - RAKE + 0.02, HX1 + RAKE - 0.02, min(ey, HY0 if sy < 0 else HY1), max(ey, HY0 if sy < 0 else HY1),
           ez - 0.04, ez - 0.0, M["trim"])
    for x, sx in ((HX0 - RAKE, -1), (HX1 + RAKE, 1)):
        for sy in (-1, 1):
            rk = sk.box(f"rake_{x}_{sy}", (0.04, slope_len, 0.2), (x - 0.01 * sx, RIDGE_Y + sy * run / 2, RIDGE - run / 2 * math.tan(PITCH) - 0.02),
                        M["trim"], bevel=0.006)
            rk.rotation_euler = (PITCH if sy < 0 else -PITCH, 0, 0)
    bx("ridge_cap", HX0 - RAKE, HX1 + RAKE, RIDGE_Y - 0.14, RIDGE_Y + 0.14, RIDGE + 0.04, RIDGE + 0.1, M["ridge"], bevel=0.02)
    sk.cyl("vent_pipe", 0.05, 0.6, (-3.2, RIDGE_Y + 1.6, RIDGE - 0.2), M["dark_metal"])
    sk.cyl("vent_cap", 0.09, 0.05, (-3.2, RIDGE_Y + 1.6, RIDGE + 0.12), M["dark_metal"])
    sk.cyl("flue", 0.1, 1.0, (2.5, RIDGE_Y + 1.2, RIDGE + 0.05), M["galv"])
    sk.cyl("flue_cap", 0.17, 0.08, (2.5, RIDGE_Y + 1.2, RIDGE + 0.6), M["galv"], r2=0.04)

    # front windows: casing, sill, dark pane, closed blinds behind
    for k, (x0, x1, z0, z1) in enumerate(WINDOWS):
        bx(f"win{k}_head", x0 - 0.1, x1 + 0.1, HY0 - 0.05, HY0 + 0.01, z1, z1 + 0.12, M["trim"], bevel=0.008)
        bx(f"win{k}_sill", x0 - 0.12, x1 + 0.12, HY0 - 0.08, HY0 + 0.02, z0 - 0.06, z0, M["trim"], bevel=0.008)
        for s, xx in (("l", x0 - 0.1), ("r", x1)):
            bx(f"win{k}_jamb{s}", xx, xx + 0.1, HY0 - 0.05, HY0 + 0.01, z0, z1, M["trim"], bevel=0.008)
        bx(f"win{k}_sash", x0, x1, HY0 + 0.04, HY0 + 0.07, (z0 + z1) / 2 - 0.025, (z0 + z1) / 2 + 0.025, M["trim"], bevel=0.005)
        bx(f"win{k}_pane", x0, x1, HY0 + 0.07, HY0 + 0.075, z0, z1, M["pane"])
        bx(f"win{k}_blind", x0, x1, HY0 + 0.14, HY0 + 0.15, z0, z1, M["blinds"])
    for side, y0, y1 in SIDE_WINDOWS:
        x = HX0 if side == "L" else HX1
        s = -1 if side == "L" else 1
        bx(f"swin{side}_pane", x - 0.08 * s - 0.003, x - 0.08 * s + 0.003, y0, y1, wz0, wz1, M["pane"])
        bx(f"swin{side}_blind", x - 0.14 * s - 0.005, x - 0.14 * s + 0.005, y0, y1, wz0, wz1, M["blinds"])
        bx(f"swin{side}_head", x - 0.01 if s > 0 else x - 0.05, x + 0.05 if s > 0 else x + 0.01, y0 - 0.1, y1 + 0.1, wz1, wz1 + 0.12, M["trim"], bevel=0.008)
        bx(f"swin{side}_sill", x - 0.02 if s > 0 else x - 0.08, x + 0.08 if s > 0 else x + 0.02, y0 - 0.12, y1 + 0.12, wz0 - 0.06, wz0, M["trim"], bevel=0.008)
        for yy in (y0 - 0.1, y1):
            bx(f"swin{side}_jamb{yy}", x - 0.01 if s > 0 else x - 0.05, x + 0.05 if s > 0 else x + 0.01, yy, yy + 0.1, wz0, wz1, M["trim"], bevel=0.008)

    # front door: casing, threshold, the leaf on a hinge empty (hinge at x0, opens inward)
    x0, x1, z0, z1 = DOOR
    bx("door_head", x0 - 0.1, x1 + 0.1, HY0 - 0.05, HY0 + 0.01, z1, z1 + 0.12, M["trim"], bevel=0.008)
    for s, xx in (("l", x0 - 0.1), ("r", x1)):
        bx(f"door_jamb{s}", xx, xx + 0.1, HY0 - 0.05, HY0 + 0.01, z0, z1, M["trim"], bevel=0.008)
    bx("door_jamb_in_l", x0 - 0.01, x0, HY0, HY0 + T, z0, z1, M["trim"])
    bx("door_jamb_in_r", x1, x1 + 0.01, HY0, HY0 + T, z0, z1, M["trim"])
    bx("door_jamb_in_t", x0, x1, HY0, HY0 + T, z1, z1 + 0.01, M["trim"])
    bx("threshold", x0 - 0.02, x1 + 0.02, HY0 - 0.06, HY0 + T, z0 - 0.01, z0 + 0.015, M["galv"], bevel=0.004)
    hinge = _link(bpy.data.objects.new("door_hinge", None))
    hinge.location = (x0 + 0.005, HY0 + 0.07, z0)
    w = x1 - x0 - 0.01
    leaf = [bx("door_leaf", 0, w, -0.022, 0.022, 0.01, z1 - z0 - 0.005, M["door"], bevel=0.004)]
    for (a, b, c, d) in ((0.12, 0.40, 0.95, 1.85), (0.49, 0.77, 0.95, 1.85), (0.12, 0.40, 0.15, 0.8), (0.49, 0.77, 0.15, 0.8)):
        leaf.append(bx("door_panel", a, b, -0.03, -0.02, c, d, M["door_panel"], bevel=0.008))
    leaf.append(sk.cyl("door_knob", 0.03, 0.07, (w - 0.08, -0.055, 0.92), M["galv"], rot=(math.pi / 2, 0, 0)))
    leaf.append(sk.box("door_rose", (0.06, 0.012, 0.06), (w - 0.08, -0.028, 0.92), M["galv"], bevel=0.005))
    leaf.append(sk.box("deadbolt", (0.06, 0.012, 0.06), (w - 0.08, -0.028, 1.08), M["galv"], bevel=0.005))
    for p in leaf:
        p.parent = hinge
    OBJ["door_hinge"] = hinge
    OBJ["door_leaf"] = leaf[0]

    # stoop, steps, porch roof on two posts, the porch light (off)
    sx0, sx1, sy0, sy1 = STOOP
    bx("stoop", sx0, sx1, sy0, sy1, -0.05, FOUND - 0.02, M["stoop"], bevel=0.025)
    for k, h in enumerate((0.5, 0.25)):
        bx(f"step{k}", sx0 + 0.25, sx1 - 0.25, sy0 - 0.3 * (k + 1), sy0 - 0.3 * k, -0.05, h - 0.02, M["stoop"], bevel=0.025)
    yw = HY0 + 0.6
    pz_wall, pz_front = EAVE + 0.6 * math.tan(PITCH) + 0.03, EAVE - 0.2
    py0 = sy0 - 0.15
    for x in (sx0 + 0.1, sx1 - 0.1):
        bx(f"porch_post{x}", x - 0.045, x + 0.045, py0 + 0.1, py0 + 0.19, FOUND - 0.02, pz_front - 0.14, M["post_paint"], bevel=0.006)
    bx("porch_beam", sx0, sx1, py0 + 0.08, py0 + 0.21, pz_front - 0.16, pz_front - 0.03, M["trim"], bevel=0.008)
    dep = yw - py0
    ang = math.atan2(pz_wall - pz_front, dep)
    pr = sk.box("porch_roof", (sx1 - sx0 + 0.4, math.hypot(dep, pz_wall - pz_front) + 0.1, 0.07),
                ((sx0 + sx1) / 2, (py0 + yw) / 2 - 0.05, (pz_wall + pz_front) / 2 + 0.03), M["roof"], bevel=0.01)
    pr.rotation_euler = (ang, 0, 0)
    bx("porch_fascia", sx0 - 0.2, sx1 + 0.2, py0 - 0.17, py0 - 0.13, pz_front - 0.1, pz_front + 0.06, M["trim"], bevel=0.005)
    bx("porch_ceiling", sx0 - 0.15, sx1 + 0.15, py0 - 0.13, HY0, pz_front - 0.05, pz_front - 0.03, M["trim"])
    door_mat()
    lx = x1 + 0.32
    bx("porchlamp_plate", lx - 0.06, lx + 0.06, HY0 - 0.025, HY0, z0 + 1.55, z0 + 1.75, M["dark_metal"], bevel=0.006)
    sk.sphere("porchlamp_globe", 0.075, (lx, HY0 - 0.1, z0 + 1.62), M["porch_globe"])
    sk.cyl("porchlamp_cap", 0.05, 0.04, (lx, HY0 - 0.1, z0 + 1.71), M["dark_metal"])
    tube("service_mast", (HX1 + 0.08, 17.2, 1.3), (HX1 + 0.08, 17.2, EAVE + 0.9), 0.03, M["galv"])
    bx("meter_box", HX1 + 0.02, HX1 + 0.16, 17.05, 17.35, 1.3, 1.75, M["galv"], bevel=0.01)
    sk.cyl("meter_glass", 0.08, 0.06, (HX1 + 0.19, 17.2, 1.6), M["porch_globe"], rot=(0, math.pi / 2, 0))
    bx("access_panel", HX0 - 0.06, HX0 - 0.03, 17.0, 17.6, 0.2, 0.55, M["dark_metal"], bevel=0.004)


def door_mat():
    """A plain coir mat (no pattern, no word): a thin slab whose outline frays a little."""
    rng = np.random.RandomState(8)
    nx, ny = 22, 12
    u = np.linspace(-0.42, 0.42, nx)
    v = np.linspace(-0.22, 0.22, ny)
    U, Vv = np.meshgrid(u, v, indexing="ij")
    edge = (np.abs(U) > 0.41) | (np.abs(Vv) > 0.21)
    U = U + edge * rng.uniform(-0.008, 0.008, U.shape)
    Vv = Vv + edge * rng.uniform(-0.008, 0.008, U.shape)
    top = np.stack([U - 2.0, Vv + HY0 - 0.28, np.full(U.shape, FOUND - 0.005) - edge * 0.004], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij")
    a = i * ny + j
    quads = np.stack([a, a + ny, a + ny + 1, a + 1], -1).reshape(-1, 4)
    ob = veg.mesh("door_mat", top, [quads], M["mat"], smooth=False)
    so = ob.modifiers.new("solid", "SOLIDIFY")
    so.thickness = 0.014
    so.offset = -1.0


def basement():
    """The window and what is behind it: dusty glass in a steel frame set 0.14 m back in its reveal, a dark basement
    with joists, and the phone: a small amber screen propped on a shelf 1.15 m in, low and a little left."""
    x0, x1, z0, z1 = BWIN
    y = BGLASS_Y
    fr = 0.03
    for (a, b, c, d) in ((x0, x1, z0, z0 + fr), (x0, x1, z1 - fr, z1), (x0, x0 + fr, z0, z1), (x1 - fr, x1, z0, z1),
                         ((x0 + x1) / 2 - 0.012, (x0 + x1) / 2 + 0.012, z0, z1)):
        bx("bwin_frame", a, b, y - 0.025, y + 0.025, c, d, M["dark_metal"], bevel=0.004)
    glass = bx("bwin_glass", x0 + fr, x1 - fr, y - 0.003, y + 0.003, z0 + fr, z1 - fr, M["bglass"])
    glass.visible_shadow = False            # light passes the glass (no refractive caustics otherwise)
    OBJ["bwin_glass"] = glass
    bx("bwin_sill_out", x0 - 0.04, x1 + 0.04, HY0 - 0.08, HY0 - 0.02, z0 - 0.03, z0, M["concrete"], bevel=0.008)
    bx("bwin_flash", x0 - 0.05, x1 + 0.05, HY0 - 0.095, HY0 - 0.075, z0 - 0.035, z0 - 0.02, M["galv"], bevel=0.002)
    bx("bwin_cap", x0 - 0.28, x1 + 0.28, HY0 - 0.094, HY0 - 0.03, CAP_Z - 0.012, CAP_Z, M["dark_metal"], bevel=0.002)
    # basement: walls, floor, joists, one pipe (matt, so no highlight floats in the glass)
    bxa, bxb, bya, byb, bza = 0.8, 5.8, HY0 + 0.22, 17.0, -1.6
    bx("base_floor", bxa, bxb, bya, byb, bza - 0.05, bza, M["base_dark"])
    bx("base_back", bxa, bxb, byb, byb + 0.05, bza, FOUND, M["base_dark"])
    bx("base_l", bxa - 0.05, bxa, bya, byb, bza, FOUND, M["base_dark"])
    bx("base_r", bxb, bxb + 0.05, bya, byb, bza, FOUND, M["base_dark"])
    bx("base_front_in", bxa, bxb, bya - 0.01, bya, bza, -0.3, M["base_dark"])
    bx("subfloor", bxa, bxb, bya, byb, FOUND - 0.2, FOUND - 0.16, M["joist"])
    for k in range(10):
        x = bxa + 0.25 + k * 0.4
        bx(f"joist{k}", x, x + 0.045, bya, byb, FOUND - 0.44, FOUND - 0.2, M["joist"])
    tube("base_pipe", (bxa, 13.6, FOUND - 0.52), (bxb, 13.6, FOUND - 0.52), 0.025, M["base_dark"])
    # a plain shelf unit along the wall 1 m in; the phone stands propped on it, screen toward the window
    sy0, sy1, sz = 13.05, 13.45, 0.1
    bx("shelf_top", 1.9, 4.1, sy0, sy1, sz - 0.025, sz, M["joist"], bevel=0.004)
    bx("shelf_mid", 1.9, 4.1, sy0, sy1, sz - 0.6, sz - 0.575, M["joist"], bevel=0.004)
    for xx in (1.9, 4.07):
        for yy in (sy0, sy1 - 0.03):
            bx("shelf_leg", xx, xx + 0.03, yy, yy + 0.03, bza, sz - 0.025, M["joist"])
    px, py, pz = 2.84, 13.17, sz
    tilt = math.radians(68.0)
    ph = _link(bpy.data.objects.new("phone", None))
    ph.location = (px, py, pz)
    ph.rotation_euler = (-(math.pi / 2 - tilt), 0.0, math.radians(8.0))
    body = sk.box("phone_body", (0.074, 0.008, 0.152), (0.0, 0.0, 0.076), M["phone_body"], bevel=0.003)
    scr = sk.box("phone_screen", (0.066, 0.001, 0.142), (0.0, -0.0045, 0.076), M["phone_screen"])
    body.parent = scr.parent = ph
    OBJ["phone_screen"] = scr
    # the glow: a weak amber area light the size of the screen, facing the window, and a tiny amber spill just
    # inside the glass, aimed out and down, so the sill and the nearest grass pick up a little amber
    li = bpy.data.lights.new("amber_glow", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", 0.07, 0.15
    li.energy, li.color = 5.0, mt.AMBER
    lo = _link(bpy.data.objects.new("amber_glow", li))
    lo.location = (px, py - 0.03, pz + 0.08)
    _aim(lo, (0.05, -1.0, 0.25))
    lo.visible_camera = lo.visible_glossy = lo.visible_transmission = False
    l2 = bpy.data.lights.new("amber_spill", "AREA")
    l2.shape, l2.size, l2.size_y = "RECTANGLE", 0.3, 0.05
    l2.energy, l2.color = 1.1, mt.AMBER
    lo2 = _link(bpy.data.objects.new("amber_spill", l2))
    lo2.location = ((x0 + x1) / 2, y + 0.04, z1 - 0.07)
    _aim(lo2, (0.0, -1.0, -0.75))
    lo2.visible_camera = lo2.visible_glossy = lo2.visible_transmission = False
    # and what the lit sill and the ground before it throw back up: onto the ledge, the undersides and the lower faces
    # of whatever stands on it
    l3 = bpy.data.lights.new("amber_up", "AREA")
    l3.shape, l3.size, l3.size_y = "RECTANGLE", 0.72, 0.03
    l3.energy, l3.color = 1.2, mt.AMBER
    lo3 = _link(bpy.data.objects.new("amber_up", l3))
    lo3.location = ((x0 + x1) / 2, HY0 - 0.185, z0 + 0.02)
    _aim(lo3, (0.0, 0.26, 1.0))
    lo3.visible_camera = lo3.visible_glossy = lo3.visible_transmission = False
    OBJ["amber"] = [lo, lo2, lo3]


def car():
    v = cars.vehicle("parked_vehicle", "suv", (CAR[0], CAR[1], 0.0), 92.0, M, paint="car_dark")
    OBJ["car"] = v


# ---------------------------------------------------------------- fences, poles, lamp
def fence(name, xa, xb, y, gaps=(), spacing=3.0, seed=1):
    rng = random.Random(seed)
    xs = list(np.arange(xa, xb + 0.01, spacing))
    runs, cur = [], []
    for x in xs:
        if any(g0 <= x <= g1 for g0, g1 in gaps):
            if len(cur) > 1:
                runs.append(cur)
            cur = []
            continue
        cur.append(x)
    if len(cur) > 1:
        runs.append(cur)
    for r_i, run in enumerate(runs):
        tops = []
        for k, x in enumerate(run):
            lean = (rng.uniform(-0.04, 0.04), rng.uniform(-0.05, 0.05))
            yy = y + rng.uniform(-0.05, 0.05)
            z0 = gzf(x, yy)
            if k in (0, len(run) - 1):     # wooden end posts
                sk.cyl(f"{name}_post", 0.065, 1.35, (x, yy, z0 + 0.6), M["post_wood"], verts=10)
                tops.append((x, yy, 1.2, z0))
            else:                            # steel T-posts, a little out of true
                h = 1.1 + rng.uniform(-0.04, 0.04)
                ob = sk.box(f"{name}_tpost", (0.04, 0.035, h), (x, yy, z0 + h / 2 - 0.05), M["tpost"], bevel=0.004)
                ob.rotation_euler = (lean[1], lean[0], rng.uniform(-0.2, 0.2))
                tops.append((x + lean[0] * 0.5, yy, h - 0.1, z0))
        for wk, hz in enumerate((0.3, 0.6, 0.9)):
            pts = []
            for k in range(len(tops) - 1):
                a = (tops[k][0], tops[k][1], tops[k][3] + hz * tops[k][2])
                b = (tops[k + 1][0], tops[k + 1][1], tops[k + 1][3] + hz * tops[k + 1][2])
                seg = sag(a, b, 0.03 + 0.02 * rng.random(), n=6)
                pts += seg if not pts else seg[1:]
            wire(f"{name}_wire{r_i}_{wk}", pts, 0.0016, M["wire"])


def street_lamp(name, x, y, z, side, power, house=0.0, cone=158.0, blend=0.45, soft=0.22):
    """A cobra head on an arm over the road (side: -1 or +1 along Y) with an old pale-gold lamp in a drop glass, so the
    lamp itself is seen from the road and from the valley. Its light: a wide pool that is clear under the lamp and thins
    out over 15 m (cone, blend), and (house) what it throws toward the front of the house. soft: the radius of the lit
    glass, so the softness of its shadows. Its halo: a card of dusty air."""
    parts = [tube(f"{name}_lamparm", (x, y + 0.12 * side, z), (x, y + 2.3 * side, z + 0.35), 0.035, M["galv"]),
             tube(f"{name}_lampbrace", (x, y + 0.12 * side, z - 0.5), (x, y + 1.3 * side, z + 0.2), 0.02, M["galv"])]
    head = sk.box(f"{name}_lamphead", (0.32, 0.66, 0.13), (x, y + 2.62 * side, z + 0.37), M["galv"], bevel=0.045)
    head.rotation_euler = (math.radians(6.0 * side), 0, 0)
    glass = sk.sphere(f"{name}_lamplens", 0.15, (x, y + 2.68 * side, z + 0.31), M["streetlens"])
    glass.scale = (0.92, 1.45, 1.05)
    glass.visible_shadow = False
    parts += [head, glass]
    at = (x, y + 2.68 * side, z + 0.24)
    lights = []

    def spot(nm, w, cone, blend, soft, d):
        li = bpy.data.lights.new(nm, "SPOT")
        li.energy, li.color = w, mt.LAMP
        li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(cone), blend, soft
        ob = _link(bpy.data.objects.new(nm, li))
        ob.location = at
        ob["base_energy"] = w
        _aim(ob, d)
        lights.append(ob)
    spot(f"{name}_pool", power, cone, blend, soft, (0.0, 0.0, -1.0))
    if house:
        spot(f"{name}_house", house, 58.0, 1.0, 0.22, (0.0 - x, 13.0 - at[1], 1.4 - at[2]))
    a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
    card = mesh_obj(f"{name}_halo", [(math.cos(t), math.sin(t), 0.0) for t in a], [tuple(range(48))], M["halo"])
    card.location = (at[0], at[1], at[2] + 0.06)
    for k in ("diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(card, f"visible_{k}", False)
    return dict(parts=parts, lights=lights, halo=card, glass=glass)


def pole(name, x, y, lamp=False):
    h = 9.8
    z0 = gzf(x, y)
    sk.cyl(f"{name}", 0.14, h + 1.6, (x, y, z0 + h / 2 - 0.8), M["pole"], verts=16, r2=0.11)
    bx(f"{name}_crossarm", x - 1.2, x + 1.2, y - 0.05, y + 0.05, z0 + h - 0.6, z0 + h - 0.5, M["post_wood"], bevel=0.008)
    tube(f"{name}_brace_a", (x - 0.7, y - 0.06, z0 + h - 0.58), (x, y - 0.06, z0 + h - 1.2), 0.012, M["galv"])
    tube(f"{name}_brace_b", (x + 0.7, y - 0.06, z0 + h - 0.58), (x, y - 0.06, z0 + h - 1.2), 0.012, M["galv"])
    tops = []
    for k, dx in enumerate((-1.05, -0.35, 0.95)):
        sk.cyl(f"{name}_ins{k}", 0.045, 0.14, (x + dx, y, z0 + h - 0.42), M["insulator"], verts=12)
        tops.append((x + dx, y, z0 + h - 0.34))
    tops.append((x, y, z0 + h + 0.65))
    sk.cyl(f"{name}_ins_top", 0.045, 0.14, (x, y, z0 + h + 0.57), M["insulator"], verts=12)
    if lamp:
        sk.cyl(f"{name}_xfmr", 0.25, 0.75, (x, y - 0.36, z0 + h - 2.0), M["galv"], verts=20)
        sk.cyl(f"{name}_xfmr_lid", 0.27, 0.05, (x, y - 0.36, z0 + h - 1.6), M["galv"], verts=20)
        OBJ["lamp_east"] = street_lamp(name, x, y, z0 + h - 3.0, -1.0, 16000.0, house=8600.0)
    return tops


def lines():
    tops = {x: pole(f"pole_{int(x)}", x, POLE_Y, lamp=(x == STREETLAMP_X)) for x in POLES_X}
    xs = [-66.0] + list(POLES_X) + [106.0, 146.0, 186.0, 226.0]
    for x in (-66.0, 106.0, 146.0, 186.0, 226.0):
        tops[x] = pole(f"pole_{int(x)}", x, POLE_Y)
    xs = sorted(xs)
    for k in range(4):
        for a, b in zip(xs[:-1], xs[1:]):
            wire(f"line_{k}_{int(a)}", sag(tops[a][k], tops[b][k], 0.55 + 0.1 * k, n=28), 0.010, M["line"])
    z0 = gzf(STREETLAMP_X, POLE_Y)
    a = (STREETLAMP_X - 0.2, POLE_Y + 0.05, z0 + 8.7)
    b = (HX1 + 0.08, 17.2, EAVE + 0.85)
    wire("service_drop", sag(a, b, 0.9, n=30), 0.009, M["line"])
    sk.cyl("drop_clamp", 0.05, 0.12, (STREETLAMP_X - 0.15, POLE_Y + 0.12, z0 + 8.7), M["insulator"])


def west_lamp():
    """The next street lamp along the road, on its own pole at the south shoulder a few metres outside the wide frame's
    left edge: its pool comes into that frame over the road and the verge, on the word's faces and thinly on the gable."""
    x, y = WEST_LAMP
    z0 = gzf(x, y)
    p = sk.cyl("lamp_west_pole", 0.10, 9.4, (x, y, z0 + 3.9), M["pole"], verts=16, r2=0.075)
    OBJ["lamp_west"] = street_lamp("lamp_west", x, y, z0 + 6.9, 1.0, 30000.0, cone=170.0, blend=0.30, soft=0.45)
    OBJ["lamp_west"]["parts"].append(p)


def mailbox():
    """A plain blank mailbox on a post at the drive (no number, no name)."""
    x, y = 12.2, ROAD_HW + SHOULDER + 0.6
    z0 = gzf(x, y)
    bx("mailbox_post", x - 0.045, x + 0.045, y - 0.045, y + 0.045, z0 - 0.1, z0 + 1.0, M["post_wood"], bevel=0.008)
    bx("mailbox_arm", x - 0.05, x + 0.05, y - 0.3, y + 0.05, z0 + 0.93, z0 + 1.0, M["post_wood"], bevel=0.006)
    sk.box("mailbox", (0.2, 0.48, 0.2), (x, y - 0.25, z0 + 1.1), M["galv"], bevel=0.06)
    sk.box("mailbox_flag", (0.01, 0.05, 0.16), (x + 0.11, y - 0.12, z0 + 1.12), M["dark_metal"], bevel=0.003)


def propane_and_bits():
    """Restrained lot dressing: a pale propane tank beside the house, a metal trash can by the vehicle, the back fence."""
    tx, ty = -8.2, 18.6
    z0 = gzf(tx, ty)
    sk.cyl("propane", 0.38, 1.6, (tx, ty, z0 + 0.6), M["tank"], rot=(0, math.pi / 2, 0), verts=40)
    for s in (-1, 1):
        sk.sphere(f"propane_end{s}", 0.38, (tx + s * 0.8, ty, z0 + 0.6), M["tank"]).scale = (0.45, 1, 1)
        bx(f"propane_leg{s}", tx + s * 0.5 - 0.06, tx + s * 0.5 + 0.06, ty - 0.28, ty + 0.28, z0 - 0.02, z0 + 0.27, M["dark_metal"], bevel=0.008)
    sk.cyl("propane_dome", 0.13, 0.16, (tx, ty, z0 + 1.02), M["tank"], r2=0.12)
    sk.cyl("propane_dome_lid", 0.135, 0.02, (tx, ty, z0 + 1.11), M["dark_metal"])
    for k, (dx, dy) in enumerate(((-0.6, -0.35), (0.5, -0.4), (0.1, 0.45))):
        bx(f"propane_block{k}", tx + dx - 0.2, tx + dx + 0.2, ty + dy - 0.1, ty + dy + 0.1, z0 - 0.05, z0 + 0.04, M["concrete_far"], bevel=0.01)
    # a galvanised trash can with its lid, two handles and rolled ribs
    cx, cy = 11.35, 18.35
    sk.cyl("trash_can", 0.27, 0.72, (cx, cy, 0.36), M["can"], verts=32, r2=0.29)
    sk.cyl("trash_lid", 0.31, 0.05, (cx, cy, 0.745), M["can"], verts=32, r2=0.27)
    sk.cyl("trash_lid_handle", 0.05, 0.03, (cx, cy, 0.785), M["galv"], verts=12)
    for zz in (0.18, 0.5):
        sk.cyl("trash_rib", 0.285, 0.025, (cx, cy, zz), M["can"], verts=32)
    for s in (-1, 1):
        bx("trash_handle", cx + s * 0.29, cx + s * 0.31, cy - 0.06, cy + 0.06, 0.6, 0.63, M["galv"], bevel=0.004)
    fence("fence_back", -14.0, 16.0, 27.0, spacing=3.2, seed=7)


# ---------------------------------------------------------------- the neighbours: three different kinds
def _holder(name, x, y, heading, sink=0.12):
    h = _link(bpy.data.objects.new(name, None))
    h.location = (x, y, gzf(x, y) - sink)
    h.rotation_euler = (0, 0, math.radians(heading))
    return h


def _parent(parts, h):
    for p in parts:
        p.parent = h


def mobile_home(name, x, y, heading):
    """A single-wide mobile home, 4.3 x 20 m: ribbed skin, dark skirting, a low shallow roof, small dark windows,
    a door with a plain step. Built along its local X."""
    L, W = 20.0, 4.3
    h = _holder(name, x, y, heading, sink=0.3)
    P = [bx(f"{name}_skirt", -L / 2 + 0.1, L / 2 - 0.1, -W / 2 + 0.08, W / 2 - 0.08, 0.0, 1.0, M["skirting"]),
         bx(f"{name}_body", -L / 2, L / 2, -W / 2, W / 2, 1.0, 3.55, M["mobile"], bevel=0.05)]
    v = [(-L / 2 - 0.08, -W / 2 - 0.08, 3.55), (L / 2 + 0.08, -W / 2 - 0.08, 3.55), (L / 2 + 0.08, 0, 3.8),
         (-L / 2 - 0.08, 0, 3.8), (-L / 2 - 0.08, W / 2 + 0.08, 3.55), (L / 2 + 0.08, W / 2 + 0.08, 3.55)]
    P.append(mesh_obj(f"{name}_roof", v, [(0, 1, 2, 3), (3, 2, 5, 4)], M["galv"]))
    for k, u in enumerate((-7.5, -3.2, 2.5, 6.8)):
        for sy in (-1, 1):
            P.append(bx(f"{name}_win", u - 0.5, u + 0.5, sy * W / 2 - 0.02, sy * W / 2 + 0.02, 2.0, 2.85, M["pane"]))
    P.append(bx(f"{name}_door", -0.4, 0.45, -W / 2 - 0.03, -W / 2 + 0.01, 1.05, 3.05, M["door_far"]))
    P.append(bx(f"{name}_step", -0.6, 0.65, -W / 2 - 1.0, -W / 2 - 0.05, 0.0, 0.95, M["concrete_far"], bevel=0.02))
    _parent(P, h)
    return h


def shed(name, x, y, heading, w=8.0, d=11.0, wall=3.6, pitch=22.0):
    """A corrugated metal shed: steep-ish gable roof, a big sliding door on the gable end."""
    h = _holder(name, x, y, heading)
    t = math.tan(math.radians(pitch))
    rz = wall + w / 2 * t
    P = [bx(f"{name}_walls", -w / 2, w / 2, -d / 2, d / 2, 0.0, wall, M["corrugated"])]
    for sx in (-1, 1):
        P.append(mesh_obj(f"{name}_gable", [(-w / 2, sx * d / 2, wall), (w / 2, sx * d / 2, wall), (0, sx * d / 2, rz)],
                          [(0, 1, 2)], M["corrugated"]))
    o = 0.3
    v = [(-w / 2 - o, -d / 2 - o, wall - o * t), (0, -d / 2 - o, rz + 0.05), (0, d / 2 + o, rz + 0.05),
         (-w / 2 - o, d / 2 + o, wall - o * t), (w / 2 + o, -d / 2 - o, wall - o * t), (w / 2 + o, d / 2 + o, wall - o * t)]
    P.append(mesh_obj(f"{name}_roof", v, [(0, 1, 2, 3), (1, 4, 5, 2)], M["galv"]))
    P.append(bx(f"{name}_slider", -1.8, 1.6, -d / 2 - 0.06, -d / 2 - 0.01, 0.0, 3.1, M["dark_metal"]))
    P.append(bx(f"{name}_track", -3.2, 3.2, -d / 2 - 0.08, -d / 2 - 0.02, 3.1, 3.2, M["dark_metal"]))
    _parent(P, h)
    return h


def hip_house(name, x, y, heading, w=11.0, d=8.5):
    """A plain hip-roofed house, its front (local -Y) to the road."""
    h = _holder(name, x, y, heading)
    wall = 3.0
    rise = d / 2 * math.tan(math.radians(22))
    P = [bx(f"{name}_found", -w / 2, w / 2, -d / 2, d / 2, 0.0, 0.55, M["concrete_far"]),
         bx(f"{name}_walls", -w / 2, w / 2, -d / 2, d / 2, 0.55, wall, M["siding_far2"])]
    o = 0.45
    ex, ey, rx = w / 2 + o, d / 2 + o, w / 2 - d / 2
    zt = wall + rise
    v = [(-ex, -ey, wall - 0.12), (ex, -ey, wall - 0.12), (ex, ey, wall - 0.12), (-ex, ey, wall - 0.12),
         (-rx, 0, zt), (rx, 0, zt)]
    P.append(mesh_obj(f"{name}_roof", v, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], M["roof"]))
    for u in (-3.4, 2.6):
        P.append(bx(f"{name}_pane", u - 0.6, u + 0.6, -d / 2 - 0.03, -d / 2 + 0.01, 1.35, 2.35, M["pane"]))
        P.append(bx(f"{name}_sill", u - 0.7, u + 0.7, -d / 2 - 0.07, -d / 2 + 0.01, 1.28, 1.35, M["trim"]))
    P.append(bx(f"{name}_door", -1.0, -0.1, -d / 2 - 0.03, -d / 2 + 0.01, 0.55, 2.6, M["door_far"]))
    P.append(bx(f"{name}_garage", 3.6, 5.2, -d / 2 - 0.03, -d / 2 + 0.01, 0.4, 2.5, M["trim"]))
    _parent(P, h)
    return h


def town():
    # far behind the lot, a little left in the long lens (rendered for road_far only): end-on-ish, low and hazed
    mobile_home("nb_mobile", *NB_MOBILE, 86.0)
    # far right in the long lens; the far shed in the middle of the wide
    shed("nb_shed", 197.8, 148.0, 18.0)
    # down the road on the north side: the wide's far right only (outside the long lens)
    hip_house("nb_hip", 235.0, 38.0, 2.0)


# ---------------------------------------------------------------- vegetation, as geometry
def _excl(x, y):
    """0 where nothing grows: the house, stoop, drive (ruts only; the crown has its own grass), road and shoulders,
    the path, the tank, the bare ground under the streetlamp pole."""
    k = np.ones_like(x)
    k *= _rect_dist(x, y, HX0 - 0.12, HX1 + 0.12, HY0 - 0.08, HY1 + 0.12) > 0.0
    k *= _rect_dist(x, y, STOOP[0] - 0.2, STOOP[1] + 0.2, STOOP[2] - 0.75, HY0) > 0.0
    k *= _rect_dist(x, y, *DRIVE) > 0.15
    k *= np.abs(y) > ROAD_HW + SHOULDER + 0.15
    k *= _rect_dist(x, y, -1.2, DRIVE[0], 9.85, 10.9) > 0.05
    k *= _rect_dist(x, y, -9.3, -7.1, 18.0, 19.2) > 0.0
    k *= veg.smooth(0.6, 2.4, np.hypot(x - STREETLAMP_X, y - POLE_Y))
    return k


def _z(x, y):
    return ground_z(x, y) - 0.01


def _below_word(x, y, k, height, pad=0.05):
    """Clump scales k limited so that nothing between the wide lens and the place of its word rises above the foot of
    the letters (the grass gets shorter toward them), nor between the west lamp and them, so no blade shades a letter's
    face; in every plate, with the word or without."""
    text, size, (cx, cy), yaw = WORD_ARTICLES
    half = word.layout(text)[1] * size / 2
    a = math.radians(yaw)
    ends = [(cx + s * half * math.cos(a), cy + s * half * math.sin(a)) for s in (-1.0, 1.0)]
    x, y = np.asarray(x, float), np.asarray(y, float)
    for (ex, ey, ez), (ax, ay) in ((WIDE_EYE, WIDE_AIM[:2]), ((WEST_LAMP[0], WEST_LAMP[1] + 2.68, 7.1), (cx, cy))):
        n = math.hypot(ax - ex, ay - ey)
        fx, fy = (ax - ex) / n, (ay - ey) / n

        def seen(px, py):
            return (px - ex) * fx + (py - ey) * fy, (px - ex) * fy - (py - ey) * fx
        (d0, t0), (d1, t1) = sorted((seen(*e) for e in ends), key=lambda e: e[1] / e[0])
        d, t = seen(x, y)
        u = t / np.maximum(d, 0.05)
        # the depth of the word's line along each ray t = u d
        m = (d1 - d0) / (t1 - t0)
        dw = (d0 - m * t0) / np.maximum(1.0 - m * u, 1e-3)
        inside = (d > 0.0) & (u > t0 / d0 - pad) & (u < t1 / d1 + pad) & (d < dw + 0.12)
        room = np.maximum(ez * (1.0 - d / dw) + 0.015, 0.0) / (height * 1.47)
        k = np.where(inside, np.minimum(k, room), k)
    return k


def _pool_view(x, y):
    """0 on the south verge between the wide lens and the east lamp's pool on the road, where nothing tall may stand."""
    a = np.arctan2(np.asarray(y, float) - WIDE_EYE[1], np.asarray(x, float) - WIDE_EYE[0])
    d = np.hypot(np.asarray(x, float) - WIDE_EYE[0], np.asarray(y, float) - WIDE_EYE[1])
    return 1.0 - ((a > math.radians(11.5)) & (a < math.radians(24.5)) & (np.asarray(y) < -ROAD_HW) & (d > 9.0))


def _sight(x, y, lat, d1=180.0):
    """1 outside, 0 inside the narrow corridors from the basement window toward the road_far lens and the wide lens, so
    nothing tall stands between them and the window's amber point (its line runs 0.3-0.8 m above the ground here)."""
    import house_exterior_far as far
    cx, cy = (BWIN[0] + BWIN[1]) / 2, HY0
    dx, dy = np.asarray(x, float) - cx, np.asarray(y, float) - cy
    out = np.ones(np.shape(dx))
    for eye, reach in ((far.CAM_XY, d1), (WIDE_EYE, 12.0)):
        d = np.array([eye[0] - cx, eye[1] - cy])
        d /= np.linalg.norm(d)
        along = dx * d[0] + dy * d[1]
        out = out * (1.0 - ((along > 0.25) & (along < reach) & (np.abs(dx * d[1] - dy * d[0]) < lat)))
    return out


def vegetation():
    rng = np.random.RandomState(11)
    N = veg.Noise2(17)

    def clump(x, y):
        return veg.smooth(0.36, 0.66, N.fbm(x / 6.0, y / 6.0, 3))

    def fence_boost(x, y):
        return 1.0 + 1.6 * np.maximum(veg.smooth(0.9, 0.15, np.abs(y - FENCE_N)), veg.smooth(0.9, 0.15, np.abs(y - FENCE_S)))

    def lot_mask(x, y):
        base = (0.12 + 0.88 * clump(x, y)) * fence_boost(x, y)
        found = 1.0 + 1.5 * veg.smooth(1.4, 0.3, _rect_dist(x, y, HX0, HX1, HY0, HY1))
        return _excl(x, y) * base * found * 0.55 * _sight(x, y, 0.9)

    def pts(xs, ys):
        return np.column_stack([xs, ys, _z(xs, ys)])

    gx, gy = veg.scatter(rng, (-45.0, 45.0, ROAD_HW + SHOULDER, 46.0), 2.2, lot_mask)
    winbox = (BWIN[0] - 0.9, BWIN[1] + 1.0, HY0 - 1.6, HY0)
    keep = _rect_dist(gx, gy, *winbox) > 0.0
    veg.bunchgrass("grass_lot", pts(gx[keep], gy[keep]), M["grass"], blades=(45, 100), seed=2)

    wide_cam = (-20.5, -12.2)

    def south_mask(x, y):
        near = 0.35 + 0.65 * veg.smooth(60.0, 8.0, np.hypot(x - wide_cam[0], y - wide_cam[1]))
        cam = veg.smooth(0.6, 2.0, np.hypot(x - wide_cam[0], y - wide_cam[1]))
        return _excl(x, y) * (0.12 + 0.88 * clump(x, y)) * fence_boost(x, y) * near * cam * 0.6 * _sight(x, y, 0.9)
    sx, sy = veg.scatter(rng, (-80.0, 50.0, -32.0, -ROAD_HW - SHOULDER), 2.2, south_mask)
    k = _below_word(sx, sy, rng.uniform(0.5, 1.5, len(sx)), 0.6)
    k = np.where(_pool_view(sx, sy) > 0.5, k, np.minimum(k, 0.55))
    veg.bunchgrass("grass_south", pts(sx, sy)[k > 0.3], M["grass"], blades=(45, 100), size=k[k > 0.3], seed=6)
    # the wide's foreground: a few big clumps right in front of the lens (left and right of the house's line)
    fx = -19.0 + rng.uniform(-4.5, 4.5, 30)
    fy = rng.uniform(-11.7, -9.2, 30)
    k = _below_word(fx, fy, rng.uniform(1.0, 1.6, 30), 0.85, pad=0.16)
    veg.bunchgrass("grass_fg", pts(fx, fy)[k > 0.3], M["grass"], blades=(80, 150), height=(0.26, 0.60), heads=0.22, size=k[k > 0.3], seed=9)

    # cheatgrass: a low loose rust-red and straw carpet between the bunches, in drifts, thickest along the fences, the
    # road's edge and near the wide lens
    def cheat_mask(x, y):
        drift = veg.smooth(0.40, 0.60, N.fbm(x / 9.0 + 40.0, y / 9.0 - 12.0, 4))
        verge = veg.smooth(3.0, 0.4, np.abs(np.abs(y) - ROAD_HW - SHOULDER - 0.6))
        return _excl(x, y) * np.clip(0.06 + 0.94 * drift + 0.5 * verge, 0.0, 1.0) * _sight(x, y, 0.5)
    qx, qy = veg.scatter(rng, (-42.0, 40.0, ROAD_HW + SHOULDER, 34.0), 4.5, cheat_mask)
    keep = _rect_dist(qx, qy, BWIN[0] - 0.5, BWIN[1] + 0.6, HY0 - 2.6, HY0) > 0.0
    veg.bunchgrass("cheat_lot", pts(qx[keep], qy[keep]), M["cheat"], scale=(0.5, 1.1), blades=(9, 20), height=(0.08, 0.22),
                   heads=0.5, spread=3.0, lean=1.4, seed=31)
    qx, qy = veg.scatter(rng, (-34.0, 22.0, -13.5, -ROAD_HW - SHOULDER), 16.0,
                         lambda x, y: cheat_mask(x, y) * veg.smooth(46.0, 6.0, np.hypot(x - wide_cam[0], y - wide_cam[1]))
                         * veg.smooth(0.7, 1.4, np.hypot(x - wide_cam[0], y - wide_cam[1])))
    k = _below_word(qx, qy, rng.uniform(0.5, 1.2, len(qx)), 0.24)
    veg.bunchgrass("cheat_south", pts(qx, qy)[k > 0.08], M["cheat"], blades=(12, 26), height=(0.08, 0.24),
                   heads=0.5, spread=3.0, lean=1.4, size=k[k > 0.08], seed=32)

    # fallen straw and small stones on the bare dirt before the wide lens
    qx, qy = veg.scatter(rng, (-33.0, -5.0, -14.0, -ROAD_HW - SHOULDER + 0.6), 34.0,
                         lambda x, y: veg.smooth(17.0, 4.0, np.hypot(x - wide_cam[0], y - wide_cam[1])) * (0.25 + 0.75 * clump(x * 2.3, y * 2.3)))
    veg.bunchgrass("straw_south", pts(qx, qy), M["cheat"], scale=(0.6, 1.3), blades=(4, 9), height=(0.05, 0.13), heads=0.2, spread=4.0,
                   lean=3.2, seed=37)
    qx, qy = veg.scatter(rng, (-33.0, -5.0, -14.0, -ROAD_HW - SHOULDER), 16.0,
                         lambda x, y: veg.smooth(18.0, 3.0, np.hypot(x - wide_cam[0], y - wide_cam[1])))
    veg.stones("pebbles_south", np.column_stack([qx, qy, ground_z(qx, qy) + 0.003, 0.012 + 0.05 * rng.uniform(0, 1, len(qx)) ** 3]),
               M["stone"], seed=22)

    # rabbitbrush: rounded domes of old-gold flower heads, along the verges, the fences and here and there in the lot
    def rabbit_mask(x, y):
        edge = np.maximum(veg.smooth(2.2, 0.4, np.abs(np.abs(y) - ROAD_HW - SHOULDER - 1.4)), veg.smooth(1.4, 0.3, np.abs(y - FENCE_N)))
        near = veg.smooth(2.6, 4.0, np.hypot(x - wide_cam[0], y - wide_cam[1]))
        return _excl(x, y) * (0.10 + 0.5 * edge) * veg.smooth(0.42, 0.62, N.fbm(x / 7.0 - 25.0, y / 7.0, 3)) * _sight(x, y, 1.6) * near
    qx, qy = veg.scatter(rng, (-45.0, 45.0, -14.0, 40.0), 0.9, rabbit_mask)
    keep = (_rect_dist(qx, qy, *winbox) > 1.2) & (_rect_dist(qx, qy, HX0, HX1, HY0, HY1) > 1.0) & (np.abs(qx - CAR[0]) > 2.4) \
        & (_below_word(qx, qy, np.full(len(qx), 1.45), 0.52) > 1.4) & (_pool_view(qx, qy) > 0.5)
    qx, qy = qx[keep], qy[keep]
    veg.bunchgrass("rabbit_lot", pts(qx, qy), M["rabbit"], scale=(0.75, 1.45), blades=(150, 230), height=(0.30, 0.52), heads=0.62,
                   spread=1.6, lean=1.15, seed=33)
    # along the front foundation, kept clear of the basement window's view; a few low clumps beside it
    ex = rng.uniform(HX0 + 0.1, HX1 - 0.1, 70)
    ey = HY0 - 0.06 - np.abs(rng.normal(0, 0.35, 70))
    ok = ~((ex > STOOP[0] - 0.3) & (ex < STOOP[1] + 0.3)) & ~((ex > BWIN[0] - 0.35) & (ex < BWIN[1] + 0.35))
    veg.bunchgrass("grass_found", pts(ex[ok], ey[ok]), M["grass"], scale=(0.5, 1.1), seed=4)
    # in front of the basement window: low clumps under the sill line, so blades cross the glass without a curtain
    wx = np.array([2.35, 2.62, 3.05, 3.42, 3.7, 2.8, 3.3])
    wy = HY0 - np.array([0.12, 0.3, 0.2, 0.35, 0.15, 0.55, 0.7])
    veg.bunchgrass("grass_window", pts(wx, wy), M["grass_dark"], scale=(0.55, 0.85), blades=(30, 50), height=(0.18, 0.38), seed=5)
    # the window camera's own foreground (very soft): two low clumps, one tall on the right edge
    cx = np.array([3.05, 3.3, 4.12])
    cy = np.array([10.35, 10.0, 10.62])
    veg.bunchgrass("grass_window_fg", pts(cx, cy), M["grass"], size=np.array([0.42, 0.40, 1.0]), blades=(40, 60), height=(0.28, 0.48), seed=12)
    # sparse grass down the crown of the drive, between the ruts
    dy = np.linspace(DRIVE[2] + 0.6, CAR[1] - 2.8, 18) + rng.uniform(-0.2, 0.2, 18)
    dx = CAR[0] + rng.normal(0, 0.12, 18)
    veg.bunchgrass("grass_drive", pts(dx, dy), M["grass_dark"], scale=(0.35, 0.7), blades=(20, 35), seed=13)

    # sagebrush, 20-30 % of the plants: irregular mounds of small silver leaves, clustered; fewer, wider leaves far off
    def leafage(x, y):
        d = np.minimum(np.hypot(x - wide_cam[0], y - wide_cam[1]), np.hypot(x - 9.0, y - 3.6) + 6.0)
        return M["sprig"], 9000.0, np.clip(d / 9.0, 1.0, 5.0)

    def sage_mask(x, y):
        return _excl(x, y) * (0.05 + 0.95 * clump(x + 31.0, y - 17.0)) * 0.9 * _sight(x, y, 1.5)
    ax_, ay_ = veg.scatter(rng, (-45.0, 45.0, 5.6, 46.0), 0.2, sage_mask)
    keep = (_rect_dist(ax_, ay_, *winbox) > 0.5) & (_rect_dist(ax_, ay_, HX0, HX1, HY0, HY1) > 1.2)
    ax_, ay_ = ax_[keep], ay_[keep]
    n = len(ax_)
    wsz = asz = rng.uniform(0.35, 1.2, n)
    veg.shrubs("sage_lot", np.column_stack([ax_, ay_, _z(ax_, ay_), wsz, wsz * rng.uniform(0.7, 1.0, n)]), M["sage"], seed=3, sub=2,
               lumps=(7, 11), jitter=0.4, leaves=leafage(ax_, ay_))
    bx_, by_ = veg.scatter(rng, (-75.0, 45.0, -30.0, -6.2), 0.2, lambda x, y: sage_mask(x, y) * _pool_view(x, y) * veg.smooth(9.0, 14.0, np.hypot(x - wide_cam[0], y - wide_cam[1])))
    n = len(bx_)
    wsz = rng.uniform(0.35, 1.2, n)
    veg.shrubs("sage_south", np.column_stack([bx_, by_, _z(bx_, by_), wsz, wsz * rng.uniform(0.7, 1.0, n)]), M["sage"], seed=7, sub=2,
               lumps=(7, 11), jitter=0.4, leaves=leafage(bx_, by_))
    # small stones: along both shoulders and a few in the lot
    st = []
    for sgn in (-1, 1):
        n = 260
        xs = rng.uniform(-60.0, 45.0, n)
        ys = sgn * (ROAD_HW + rng.uniform(0.1, SHOULDER + 0.4, n))
        st.append(np.column_stack([xs, ys, ground_z(xs, ys) + 0.012, rng.uniform(0.035, 0.13, n)]))
    lx_, ly_ = veg.scatter(rng, (-30.0, 30.0, 5.0, 30.0), 0.03, _excl)
    st.append(np.column_stack([lx_, ly_, ground_z(lx_, ly_), rng.uniform(0.05, 0.2, len(lx_))]))
    veg.stones("stones", np.concatenate(st), M["stone"], seed=21)


def build():
    """The whole set, for every time of day: mt.set_time() and house_exterior.set_state() switch it."""
    OBJ.clear()
    mt.materials()
    ground()
    road()
    drive_and_path()
    house()
    basement()
    car()
    fence("fence_north_a", -16.0, -3.5, FENCE_N, spacing=3.0, seed=1)
    fence("fence_north_b", 11.6, 30.0, FENCE_N, spacing=3.0, seed=2)
    fence("fence_south", -45.0, 40.0, FENCE_S, spacing=3.1, seed=3, gaps=((-20.5, -19.9),))      # an open gateway by the lens
    lines()
    west_lamp()
    mailbox()
    propane_and_bits()
    town()
    import house_exterior_far as far
    OBJ["hills"] = far.hills_layers()
    OBJ["word"] = {"wide": word.build("word_articles", *WORD_ARTICLES, gzf, seed=5),
                   "window": word.build("word_october", *WORD_OCTOBER, lambda x, y: CAP_Z, seed=8, sink=0.0, tilt=0.6,
                                        material=word.paint("word paint small", size=0.105))}
    far.valley(__import__(__name__))
    vegetation()
    mt.haze_all()
    print(f"HOUSE set: {len(bpy.data.objects)} objects", flush=True)
