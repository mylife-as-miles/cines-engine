"""The set for the house exterior: an anonymous single-storey frame house on a dry lot in a small high-desert town.

Plan (metres, Z up, ground at 0). The county road runs along X (asphalt y -3.4..3.4, gravel shoulders to 4.6),
the house lot is north of it (+Y). The house: footprint x -6..6, y 12..20, a raised cast foundation (FOUND high)
with ONE small basement window at ground level in its front face (x 2.6..3.4), lap-sided walls, a low gable roof
(ridge along X, 18 degrees), a small shed-roofed porch over a concrete stoop at the front door (x -2.45..-1.55),
two front windows with closed blinds, corner boards and casings. Behind the basement window a dark basement
(concrete walls, joists overhead) holds the only warm light of the stage: a faint amber glow (the phone, never
seen). The door hangs on a hinge empty so TIME=afternoon can stand it open. A dark vehicle stands unlit on a
gravel pad beside the house. Low fences of steel T-posts and wire run along the road on both sides; wooden
utility poles carry sagging lines down the road and one service drop to the house; the pole down the road
carries the one cold streetlamp. Six far-apart houses, three layers of low bare hills (house_exterior_far.py), dry
grass and sage as geometry.
No number, name, sign or text anywhere.
"""
import math
import random

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import house_exterior_mats as mt
import house_exterior_cars as cars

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
STOOP = (-3.25, -0.75, 10.75, HY0)                # x0, x1, y0, y1
CAR = (9.2, 15.6)
STREETLAMP_X = 21.0
POLES_X = (-26.0, STREETLAMP_X, 66.0)
POLE_Y = 5.4
ROAD_HW, SHOULDER = 3.4, 1.2
FENCE_N, FENCE_S = 6.6, -10.6                    # the south field fence stands back from the road
TIME = "night"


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


# ---------------------------------------------------------------- ground and road
def ground():
    # a big flat lot with a hole inside the foundation, so the basement below grade is open to its own glow
    hx0, hx1, hy0, hy1 = HX0 + 0.1, HX1 - 0.1, HY0 + 0.1, HY1 - 0.1
    V = [(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0),
         (hx0, hy0, 0), (hx1, hy0, 0), (hx1, hy1, 0), (hx0, hy1, 0)]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    g = mesh_obj("ground", V, F, M["ground"])
    OBJ["ground"] = g
    # road: a slab 4 cm proud, bevelled edge, running far both ways
    road = bx("road", -1400, 1400, -ROAD_HW, ROAD_HW, -0.02, 0.035, M["asphalt"])
    bv = road.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.03, 2
    for sy in (-1, 1):
        y0, y1 = sorted((sy * ROAD_HW, sy * (ROAD_HW + SHOULDER)))
        sh = bx(f"shoulder{sy}", -1400, 1400, y0, y1, -0.02, 0.018, M["gravel"])
        b2 = sh.modifiers.new("bevel", "BEVEL")
        b2.width, b2.segments = 0.08, 2
    # driveway and pad beside the house, gravel, flush-ish with the ground
    bx("driveway", 7.4, 11.2, ROAD_HW + SHOULDER - 0.1, 19.5, -0.02, 0.012, M["gravel"]).modifiers.new("bevel", "BEVEL").width = 0.08
    # a worn dirt path from the drive to the stoop (just the ground darker: a low flat slab of ground material)
    bx("pad_path", -1.2, 7.4, 9.8, 10.9, -0.02, 0.004, M["gravel"])


# ---------------------------------------------------------------- the house
def house():
    T = WALL_T
    # foundation: front face in pieces round the basement window, the other three sides whole
    def fnd(name, ua, ub, za, zb):
        bx(name, ua, ub, HY0 - 0.04, HY0 + 0.22, za, zb, M["concrete"])
    wall_pieces("found_front", HX0 - 0.04, HX1 + 0.04, -0.3, FOUND, [(BWIN[0], BWIN[1], BWIN[2], BWIN[3])], fnd)
    bx("found_back", HX0 - 0.04, HX1 + 0.04, HY1 - 0.22, HY1 + 0.04, -0.3, FOUND, M["concrete"])
    bx("found_l", HX0 - 0.04, HX0 + 0.22, HY0, HY1, -0.3, FOUND, M["concrete"])
    bx("found_r", HX1 - 0.22, HX1 + 0.04, HY0, HY1, -0.3, FOUND, M["concrete"])
    # sill plate / skirt board where the siding meets the concrete
    bx("skirt_front", HX0 - 0.06, HX1 + 0.06, HY0 - 0.07, HY0 + 0.02, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("skirt_back", HX0 - 0.06, HX1 + 0.06, HY1 - 0.02, HY1 + 0.07, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("skirt_l", HX0 - 0.07, HX0 + 0.02, HY0 - 0.06, HY1 + 0.06, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)
    bx("skirt_r", HX1 - 0.02, HX1 + 0.07, HY0 - 0.06, HY1 + 0.06, FOUND - 0.02, FOUND + 0.16, M["trim"], bevel=0.008)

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
    # gables (siding triangles) at x = HX0 and HX1
    for side, x in (("l", HX0), ("r", HX1)):
        xi = x + (T if side == "l" else -T)
        v = [(x, HY0, EAVE), (x, HY1, EAVE), (x, RIDGE_Y, RIDGE), (xi, HY0, EAVE), (xi, HY1, EAVE), (xi, RIDGE_Y, RIDGE)]
        mesh_obj(f"gable_{side}", v, [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], M["siding"])
        # gable vent: a louvred box, painted like the trim
        vb = bx(f"gable_vent_{side}", x - 0.03, x + 0.03, RIDGE_Y - 0.25, RIDGE_Y + 0.25, RIDGE - 0.85, RIDGE - 0.45, M["trim"], bevel=0.01)
        vb.location.x += (-0.02 if side == "l" else 0.02)
        for k in range(5):
            bx(f"louvre_{side}{k}", x - 0.05, x + 0.05, RIDGE_Y - 0.21, RIDGE_Y + 0.21, RIDGE - 0.81 + k * 0.07, RIDGE - 0.79 + k * 0.07, M["dark_metal"])
    # interior shells: a dark room behind the front door and the windows, so an open door shows a room
    bx("interior_floor", HX0 + T, HX1 - T, HY0 + T, HY1 - T, FOUND - 0.02, FOUND, M["floor_in"])
    bx("interior_ceiling", HX0 + T, HX1 - T, HY0 + T, HY1 - T, EAVE - 0.6, EAVE - 0.58, M["interior"])
    bx("interior_wall", -4.5, 0.5, 15.0, 15.1, FOUND, EAVE - 0.58, M["interior"])
    bx("interior_wall2", 0.5, 0.6, HY0 + T, 15.1, FOUND, EAVE - 0.58, M["interior"])
    bx("interior_wall3", -4.6, -4.5, HY0 + T, 15.1, FOUND, EAVE - 0.58, M["interior"])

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
        slab = sk.box(f"roof_{side}", (HX1 - HX0 + 2 * RAKE, slope_len, thick), (0, cy, cz), M["roof"], bevel=0.01,
                      rot=(sy * -PITCH * -1 if sy > 0 else PITCH, 0, 0))
        slab.rotation_euler = (PITCH if sy < 0 else -PITCH, 0, 0)
        ey = RIDGE_Y + sy * run
        ez = RIDGE - run * math.tan(PITCH)
        bx(f"fascia_{side}", HX0 - RAKE, HX1 + RAKE, ey - 0.03 if sy < 0 else ey - 0.02, ey + 0.02 if sy < 0 else ey + 0.03,
           ez - 0.2, ez + 0.03, M["trim"], bevel=0.006)
        # a plain gutter under the front and back eaves, with a downpipe at one end
        g = bx(f"gutter_{side}", HX0 - RAKE + 0.05, HX1 + RAKE - 0.05, ey - 0.13 if sy < 0 else ey + 0.03, ey - 0.03 if sy < 0 else ey + 0.13,
               ez - 0.2, ez - 0.08, M["galv"], bevel=0.01)
        dx = HX1 + 0.08
        tube(f"downpipe_{side}", (dx, ey - 0.08 * -sy, ez - 0.18), (dx, ey - 0.08 * -sy, 0.25), 0.035, M["galv"])
        tube(f"downpipe_shoe_{side}", (dx, ey - 0.08 * -sy, 0.27), (dx, ey - 0.08 * -sy + 0.25 * sy, 0.08), 0.035, M["galv"])
        # soffit underside, dark
        bx(f"soffit_{side}", HX0 - RAKE + 0.02, HX1 + RAKE - 0.02, min(ey, HY0 if sy < 0 else HY1), max(ey, HY0 if sy < 0 else HY1),
           ez - 0.04, ez - 0.0, M["trim"])
    for x, sx in ((HX0 - RAKE, -1), (HX1 + RAKE, 1)):
        for sy in (-1, 1):
            ln = slope_len
            rk = sk.box(f"rake_{x}_{sy}", (0.04, ln, 0.2), (x - 0.01 * sx, RIDGE_Y + sy * run / 2, RIDGE - run / 2 * math.tan(PITCH) - 0.02),
                        M["trim"], bevel=0.006)
            rk.rotation_euler = (PITCH if sy < 0 else -PITCH, 0, 0)
    bx("ridge_cap", HX0 - RAKE, HX1 + RAKE, RIDGE_Y - 0.14, RIDGE_Y + 0.14, RIDGE + 0.04, RIDGE + 0.1, M["roof"], bevel=0.02)
    sk.cyl("vent_pipe", 0.05, 0.6, (-3.2, RIDGE_Y + 1.6, RIDGE - 0.2), M["dark_metal"])
    sk.cyl("vent_cap", 0.09, 0.05, (-3.2, RIDGE_Y + 1.6, RIDGE + 0.12), M["dark_metal"])
    # a short brick-less metal flue on the back slope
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
    # raised panels: two tall over two short, as shallow proud boxes on the outside face
    for (a, b, c, d) in ((0.12, 0.40, 0.95, 1.85), (0.49, 0.77, 0.95, 1.85), (0.12, 0.40, 0.15, 0.8), (0.49, 0.77, 0.15, 0.8)):
        leaf.append(bx("door_panel", a, b, -0.03, -0.02, c, d, M["door"], bevel=0.008))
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
    # the porch roof is a low shed tied into the main slope above the eave (so there is headroom under it)
    yw = HY0 + 0.6
    pz_wall, pz_front = EAVE + 0.6 * math.tan(PITCH) + 0.03, EAVE - 0.2
    py0 = sy0 - 0.15
    for x in (sx0 + 0.1, sx1 - 0.1):
        bx(f"porch_post{x}", x - 0.045, x + 0.045, py0 + 0.1, py0 + 0.19, FOUND - 0.02, pz_front - 0.14, M["trim"], bevel=0.008)
    bx("porch_beam", sx0, sx1, py0 + 0.08, py0 + 0.21, pz_front - 0.16, pz_front - 0.03, M["trim"], bevel=0.008)
    dep = yw - py0
    ang = math.atan2(pz_wall - pz_front, dep)
    pr = sk.box("porch_roof", (sx1 - sx0 + 0.4, math.hypot(dep, pz_wall - pz_front) + 0.1, 0.07),
                ((sx0 + sx1) / 2, (py0 + yw) / 2 - 0.05, (pz_wall + pz_front) / 2 + 0.03), M["roof"], bevel=0.01)
    pr.rotation_euler = (ang, 0, 0)
    bx("porch_fascia", sx0 - 0.2, sx1 + 0.2, py0 - 0.17, py0 - 0.13, pz_front - 0.1, pz_front + 0.06, M["trim"], bevel=0.005)
    bx("porch_ceiling", sx0 - 0.15, sx1 + 0.15, py0 - 0.13, HY0, pz_front - 0.05, pz_front - 0.03, M["trim"])
    # a plain coir mat on the stoop (no pattern, no word)
    bx("door_mat", -2.42, -1.58, HY0 - 0.5, HY0 - 0.06, FOUND - 0.02, FOUND - 0.005, M["mat"], bevel=0.006)
    # porch light beside the door (off): a backplate, a short arm, a frosted globe
    lx = x1 + 0.32
    bx("porchlamp_plate", lx - 0.06, lx + 0.06, HY0 - 0.025, HY0, z0 + 1.55, z0 + 1.75, M["dark_metal"], bevel=0.006)
    sk.sphere("porchlamp_globe", 0.075, (lx, HY0 - 0.1, z0 + 1.62), M["porch_globe"])
    sk.cyl("porchlamp_cap", 0.05, 0.04, (lx, HY0 - 0.1, z0 + 1.71), M["dark_metal"])
    # an exterior meter/service mast on the right gable end (the drop lands here)
    tube("service_mast", (HX1 + 0.08, 17.2, 1.3), (HX1 + 0.08, 17.2, EAVE + 0.9), 0.03, M["galv"])
    bx("meter_box", HX1 + 0.02, HX1 + 0.16, 17.05, 17.35, 1.3, 1.75, M["galv"], bevel=0.01)
    sk.cyl("meter_glass", 0.08, 0.06, (HX1 + 0.19, 17.2, 1.6), M["porch_globe"], rot=(0, math.pi / 2, 0))
    # a hose bib and a crawlspace access panel on the left side
    bx("access_panel", HX0 - 0.06, HX0 - 0.03, 17.0, 17.6, 0.2, 0.55, M["dark_metal"], bevel=0.004)


def basement():
    """The window and what is behind it: dusty glass in a steel frame, a dark basement with joists, the glow."""
    x0, x1, z0, z1 = BWIN
    y = HY0 + 0.05
    fr = 0.03
    for (a, b, c, d) in ((x0, x1, z0, z0 + fr), (x0, x1, z1 - fr, z1), (x0, x0 + fr, z0, z1), (x1 - fr, x1, z0, z1),
                         ((x0 + x1) / 2 - 0.012, (x0 + x1) / 2 + 0.012, z0, z1)):
        bx("bwin_frame", a, b, y - 0.025, y + 0.025, c, d, M["dark_metal"], bevel=0.004)
    glass = bx("bwin_glass", x0 + fr, x1 - fr, y - 0.003, y + 0.003, z0 + fr, z1 - fr, M["bglass"])
    OBJ["bwin_glass"] = glass
    # the reveal (inside faces of the opening) catches the glow
    bx("bwin_sill_out", x0 - 0.04, x1 + 0.04, HY0 - 0.08, HY0 - 0.02, z0 - 0.03, z0, M["concrete"], bevel=0.008)
    # basement: walls, floor, joists, a duct, a pipe
    bxa, bxb, bya, byb, bza, bzb = 0.8, 5.8, HY0 + 0.22, 17.0, -1.6, FOUND - 0.2
    bx("base_floor", bxa, bxb, bya, byb, bza - 0.05, bza, M["base_dark"])
    bx("base_back", bxa, bxb, byb, byb + 0.05, bza, FOUND, M["base_dark"])
    bx("base_l", bxa - 0.05, bxa, bya, byb, bza, FOUND, M["base_dark"])
    bx("base_r", bxb, bxb + 0.05, bya, byb, bza, FOUND, M["base_dark"])
    bx("base_front_in", bxa, bxb, bya - 0.01, bya, bza, -0.3, M["base_dark"])
    bx("subfloor", bxa, bxb, bya, byb, FOUND - 0.2, FOUND - 0.16, M["joist"])
    for k in range(10):
        x = bxa + 0.25 + k * 0.4
        bx(f"joist{k}", x, x + 0.045, bya, byb, FOUND - 0.44, FOUND - 0.2, M["joist"])
    tube("base_pipe", (bxa, 13.2, FOUND - 0.5), (bxb, 13.2, FOUND - 0.5), 0.025, M["galv"])
    bx("base_duct", 4.2, 4.6, bya, byb, FOUND - 0.7, FOUND - 0.44, M["galv"], bevel=0.01)
    # the glow: the phone, never seen, lies low and to the left inside; a faint amber light, plus a weaker one near
    # the glass so a little of it falls out onto the ground in front
    li = bpy.data.lights.new("amber_glow", "POINT")
    li.energy, li.color, li.shadow_soft_size = 30.0, mt.AMBER, 0.12
    lo = _link(bpy.data.objects.new("amber_glow", li))
    lo.location = (2.2, 12.9, -1.35)
    l2 = bpy.data.lights.new("amber_spill", "POINT")
    l2.energy, l2.color, l2.shadow_soft_size = 9.0, mt.AMBER, 0.1
    lo2 = _link(bpy.data.objects.new("amber_spill", l2))
    lo2.location = (3.05, 12.42, 0.3)
    OBJ["amber"] = [lo, lo2]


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
            if k in (0, len(run) - 1):     # wooden end posts
                ob = sk.cyl(f"{name}_post", 0.065, 1.35, (x, yy, 0.6), M["post_wood"], verts=10)
                tops.append((x, yy, 1.2))
            else:                            # steel T-posts, a little out of true
                h = 1.1 + rng.uniform(-0.04, 0.04)
                ob = sk.box(f"{name}_tpost", (0.04, 0.035, h), (x, yy, h / 2 - 0.05), M["tpost"], bevel=0.004)
                ob.rotation_euler = (lean[1], lean[0], rng.uniform(-0.2, 0.2))
                tops.append((x + lean[0] * 0.5, yy, h - 0.1))
        for wk, hz in enumerate((0.3, 0.6, 0.9)):
            pts = []
            for k in range(len(tops) - 1):
                a = (tops[k][0], tops[k][1], hz * tops[k][2] / 1.0 + 0.0)
                b = (tops[k + 1][0], tops[k + 1][1], hz * tops[k + 1][2] / 1.0)
                seg = sag(a, b, 0.03 + 0.02 * rng.random(), n=6)
                pts += seg if not pts else seg[1:]
            wire(f"{name}_wire{r_i}_{wk}", pts, 0.0016, M["wire"])


def pole(name, x, y, lamp=False):
    h = 9.8
    sk.cyl(f"{name}", 0.14, h + 1.6, (x, y, h / 2 - 0.8), M["pole"], verts=16, r2=0.11)
    arm = bx(f"{name}_crossarm", x - 1.2, x + 1.2, y - 0.05, y + 0.05, h - 0.6, h - 0.5, M["post_wood"], bevel=0.008)
    tube(f"{name}_brace_a", (x - 0.7, y - 0.06, h - 0.58), (x, y - 0.06, h - 1.2), 0.012, M["galv"])
    tube(f"{name}_brace_b", (x + 0.7, y - 0.06, h - 0.58), (x, y - 0.06, h - 1.2), 0.012, M["galv"])
    tops = []
    for k, dx in enumerate((-1.05, -0.35, 0.95)):
        sk.cyl(f"{name}_ins{k}", 0.045, 0.14, (x + dx, y, h - 0.42), M["insulator"], verts=12)
        tops.append((x + dx, y, h - 0.34))
    tops.append((x, y, h + 0.65))            # a top pin
    sk.cyl(f"{name}_ins_top", 0.045, 0.14, (x, y, h + 0.57), M["insulator"], verts=12)
    # a pole-top transformer can on the house pole only: grey drum
    if lamp:
        sk.cyl(f"{name}_xfmr", 0.25, 0.75, (x, y - 0.36, h - 2.0), M["galv"], verts=20)
        sk.cyl(f"{name}_xfmr_lid", 0.27, 0.05, (x, y - 0.36, h - 1.6), M["galv"], verts=20)
        # the streetlamp: an arm reaching over the road and a cobra head, cold LED, pointed down
        z = h - 3.0
        tube(f"{name}_lamparm", (x, y - 0.12, z), (x, y - 2.3, z + 0.35), 0.035, M["galv"])
        tube(f"{name}_lampbrace", (x, y - 0.12, z - 0.5), (x, y - 1.3, z + 0.2), 0.02, M["galv"])
        head = sk.box(f"{name}_lamphead", (0.32, 0.62, 0.14), (x, y - 2.62, z + 0.36), M["galv"], bevel=0.04)
        head.rotation_euler = (math.radians(-6), 0, 0)
        lens = sk.box(f"{name}_lamplens", (0.24, 0.44, 0.012), (x, y - 2.65, z + 0.285), M["streetlens"], bevel=0.004)
        lens.rotation_euler = (math.radians(-6), 0, 0)
        sp = bpy.data.lights.new("streetlamp", "SPOT")
        sp.energy, sp.color = 2200.0, mt.COLD
        sp.spot_size, sp.spot_blend, sp.shadow_soft_size = math.radians(125), 0.55, 0.12
        so = _link(bpy.data.objects.new("streetlamp", sp))
        so.location = (x, y - 2.65, z + 0.26)
        so.rotation_euler = (math.radians(4), 0, 0)
        OBJ["streetlamp"] = so
    return tops


def lines():
    tops = {x: pole(f"pole_{int(x)}", x, POLE_Y, lamp=(x == STREETLAMP_X)) for x in POLES_X}
    # extend the line both ways to poles out of frame
    xs = [-66.0] + list(POLES_X) + [106.0, 146.0]
    for x in (-66.0, 106.0, 146.0):
        tops[x] = pole(f"pole_{int(x)}", x, POLE_Y)
    xs = sorted(xs)
    for k in range(4):
        for a, b in zip(xs[:-1], xs[1:]):
            wire(f"line_{k}_{int(a)}", sag(tops[a][k], tops[b][k], 0.55 + 0.1 * k, n=28), 0.007, M["line"])
    # service drop: from the house pole's lower insulator to the mast on the right gable, sagging
    a = (STREETLAMP_X - 0.2, POLE_Y + 0.05, 8.7)
    b = (HX1 + 0.08, 17.2, EAVE + 0.85)
    wire("service_drop", sag(a, b, 0.9, n=30), 0.009, M["line"])
    sk.cyl("drop_clamp", 0.05, 0.12, (STREETLAMP_X - 0.15, POLE_Y + 0.12, 8.7), M["insulator"])


def mailbox():
    """A plain blank mailbox on a post at the drive (no number, no name)."""
    x, y = 12.2, ROAD_HW + SHOULDER + 0.6
    bx("mailbox_post", x - 0.045, x + 0.045, y - 0.045, y + 0.045, -0.1, 1.0, M["post_wood"], bevel=0.008)
    bx("mailbox_arm", x - 0.05, x + 0.05, y - 0.3, y + 0.05, 0.93, 1.0, M["post_wood"], bevel=0.006)
    body = sk.box("mailbox", (0.2, 0.48, 0.2), (x, y - 0.25, 1.1), M["galv"], bevel=0.06)
    sk.box("mailbox_flag", (0.01, 0.05, 0.16), (x + 0.11, y - 0.12, 1.12), M["dark_metal"], bevel=0.003)


def propane_and_bits():
    """Restrained lot dressing: a propane tank behind the house, a bin, an old fence of the back lot."""
    sk.cyl("propane", 0.38, 1.6, (-8.2, 18.6, 0.55), M["galv"], rot=(0, math.pi / 2, 0), verts=32)
    for s in (-1, 1):
        sk.sphere(f"propane_end{s}", 0.38, (-8.2 + s * 0.8, 18.6, 0.55), M["galv"]).scale = (0.45, 1, 1)
        bx(f"propane_leg{s}", -8.2 + s * 0.5 - 0.05, -8.2 + s * 0.5 + 0.05, 18.35, 18.85, 0.0, 0.22, M["dark_metal"])
    sk.cyl("propane_dome", 0.12, 0.12, (-8.2, 18.6, 0.98), M["dark_metal"])
    bx("bin", 6.35, 6.95, 19.0, 19.6, 0.0, 1.05, M["plastic"] if "plastic" in M else M["dark_metal"], bevel=0.03)
    bx("bin_lid", 6.32, 6.98, 18.97, 19.66, 1.05, 1.1, M["plastic"], bevel=0.02)
    # back-lot fence
    fence("fence_back", -14.0, 16.0, 27.0, spacing=3.2, seed=7)


# ---------------------------------------------------------------- the town beyond: far houses, a cold far lamp
def far_house(name, x, y, w, d, heading, window=False):
    rot = math.radians(heading)
    holder = _link(bpy.data.objects.new(name, None))
    parts = [bx(f"{name}_found", -w / 2, w / 2, -d / 2, d / 2, 0, 0.6, M["concrete"]),
             bx(f"{name}_walls", -w / 2, w / 2, -d / 2, d / 2, 0.6, 3.0, M["siding_far"])]
    rz = 3.0 + d / 2 * math.tan(PITCH)
    v = [(-w / 2 - 0.3, -d / 2 - 0.4, 2.95), (w / 2 + 0.3, -d / 2 - 0.4, 2.95), (w / 2 + 0.3, 0, rz + 0.1), (-w / 2 - 0.3, 0, rz + 0.1),
         (-w / 2 - 0.3, d / 2 + 0.4, 2.95), (w / 2 + 0.3, d / 2 + 0.4, 2.95)]
    parts.append(mesh_obj(f"{name}_roof", v, [(0, 1, 2, 3), (3, 2, 5, 4)], M["roof"]))
    for sx in (-1, 1):
        parts.append(mesh_obj(f"{name}_gable{sx}", [(sx * w / 2, -d / 2, 3.0), (sx * w / 2, d / 2, 3.0), (sx * w / 2, 0, rz)], [(0, 1, 2)], M["siding_far"]))
    for k, u in enumerate((-w / 2 + 1.4, w / 2 - 2.6, w / 2 - 1.2 if w > 10 else None)):
        if u is None or (window and k == 0):
            continue
        parts.append(bx(f"{name}_pane{k}", u - 0.5, u + 0.5, -d / 2 - 0.03, -d / 2 + 0.01, 1.45, 2.4, M["pane"]))
        parts.append(bx(f"{name}_sill{k}", u - 0.6, u + 0.6, -d / 2 - 0.07, -d / 2 + 0.01, 1.38, 1.45, M["trim"]))
    parts.append(bx(f"{name}_door", -0.6, 0.35, -d / 2 - 0.03, -d / 2 + 0.01, 0.6, 2.6, M["door"]))
    for sx in (-1, 1):
        parts.append(bx(f"{name}_spane{sx}", sx * w / 2 - 0.03, sx * w / 2 + 0.03, -0.6, 0.6, 1.45, 2.4, M["pane"]))
    if window:
        parts.append(bx(f"{name}_win", -w / 2 + 0.9, -w / 2 + 1.9, -d / 2 - 0.02, -d / 2 + 0.01, 1.45, 2.4, M["far_window"]))
    for p in parts:
        p.parent = holder
    holder.location, holder.rotation_euler = (x, y, 0), (0, 0, rot)
    return holder


def town():
    far_house("far_a", -62.0, 22.0, 10.0, 8.0, 3)
    far_house("far_b", -128.0, 40.0, 12.0, 9.0, -4, window=True)
    far_house("far_c", 84.0, 60.0, 11.0, 8.0, 2)
    far_house("far_d", 160.0, 24.0, 9.0, 8.0, -2, window=True)
    far_house("far_e", -68.0, -72.0, 10.0, 8.0, 171)     # off the road_far sightline
    far_house("far_f", 110.0, -46.0, 12.0, 8.0, 181)
    # a sheet-metal shed behind far_a, and a far yard light on a pole (cold) by far_c
    bx("far_shed", -70.0, -63.0, 33.0, 39.0, 0.0, 3.4, M["galv"])
    sk.cyl("far_lamp_pole", 0.1, 7.0, (88.0, 22.0, 3.5), M["pole"], verts=10)
    sk.sphere("far_lamp", 0.16, (88.0, 22.0, 7.0), M["far_lamp"])
    fl = bpy.data.lights.new("far_yardlight", "POINT")
    fl.energy, fl.color, fl.shadow_soft_size = 320.0, mt.COLD, 0.15
    _link(bpy.data.objects.new("far_yardlight", fl)).location = (88.0, 21.7, 6.8)


# ---------------------------------------------------------------- hills, all the way round
def hills_ring():
    rng = np.random.RandomState(4)
    na, nr = 540, 9
    ang = np.linspace(0, 2 * math.pi, na, endpoint=False)
    radii = np.array([700, 900, 1150, 1450, 1800, 2200, 2650, 3100, 3500])
    prof = np.zeros(na)
    for f, a in ((2, 1.0), (3, 0.7), (5, 0.45), (9, 0.3), (17, 0.18), (31, 0.09), (57, 0.04)):
        prof += a * np.sin(f * ang + rng.uniform(0, 2 * math.pi))
    prof = (prof - prof.min()) / (prof.max() - prof.min())
    verts, faces = [], []
    for i, r in enumerate(radii):
        t = i / (nr - 1)
        env = math.sin(min(1.0, t * 1.4) * math.pi / 2) * (1 - 0.35 * max(0, t - 0.7) / 0.3)
        for j, a in enumerate(ang):
            h = env * (35 + 120 * prof[j]) + rng.uniform(-3, 3) * (i > 0)
            verts.append((r * math.cos(a), r * math.sin(a), h if i > 0 else -1.0))
    for i in range(nr - 1):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            faces.append((a, b, b + na, a + na))
    ob = mesh_obj("hills", verts, faces, M["hills"], smooth=True)
    OBJ["hills"] = ob


# ---------------------------------------------------------------- grass and sage, as geometry
def _blades(rng, centres, per, hmin, hmax, spread, lean):
    """Return verts, faces and per-face tone/root for tufts of tapered, curved blades."""
    V, F, tone, root = [], [], [], []
    for (cx, cy) in centres:
        n = rng.randint(per[0], per[1] + 1)
        t0 = rng.uniform(0, 1)
        for _ in range(n):
            ang = rng.uniform(0, 2 * math.pi)
            r = abs(rng.normal(0, spread))
            bx_, by_ = cx + r * math.cos(ang), cy + r * math.sin(ang)
            h = rng.uniform(hmin, hmax)
            w = rng.uniform(0.004, 0.009) * (1 + h)
            dirn = ang + rng.normal(0, 0.6)
            lx, ly = math.cos(dirn), math.sin(dirn)
            bend = rng.uniform(0.15, 0.6) * lean * h
            px, py = -ly, lx                                   # blade width across the lean
            k = len(V)
            pts = []
            for s in (0.0, 0.45, 0.8, 1.0):
                off = bend * s * s
                ww = w * (1 - s) ** 0.8 if s < 1 else 0.0
                x, y, z = bx_ + lx * off, by_ + ly * off, h * s - 0.02 * (s == 0)
                pts.append(((x - px * ww, y - py * ww, z), (x + px * ww, y + py * ww, z)))
            for a, b in pts[:-1]:
                V += [a, b]
            V.append(pts[-1][0])
            # faces: 3 quads... (0,1,3,2), (2,3,5,4), tip (4,5,6)
            F += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4), (k + 4, k + 5, k + 6)]
            tv = min(1.0, max(0.0, t0 + rng.normal(0, 0.18)))
            tone += [tv] * 3
            root += [1.0, 0.4, 0.0]
    return V, F, tone, root


def tufts(name, centres, m, per=(10, 22), h=(0.15, 0.5), spread=0.06, lean=0.6, seed=1):
    rng = np.random.RandomState(seed)
    V, F, tone, root = _blades(rng, centres, per, h[0], h[1], spread, lean)
    if not F:
        return None
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    at = me.attributes.new("tone", "FLOAT", "FACE")
    at.data.foreach_set("value", np.array(tone, np.float32))
    rt = me.attributes.new("root", "FLOAT", "FACE")
    rt.data.foreach_set("value", np.array(root, np.float32))
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    ob = _link(bpy.data.objects.new(name, me))
    return ob


def _scatter(rng, x0, x1, y0, y1, density, avoid=()):
    n = int((x1 - x0) * (y1 - y0) * density)
    pts = np.column_stack((rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)))
    keep = np.ones(n, bool)
    for (a, b, c, d) in avoid:
        keep &= ~((pts[:, 0] > a) & (pts[:, 0] < b) & (pts[:, 1] > c) & (pts[:, 1] < d))
    return [tuple(p) for p in pts[keep]]


def _scatter_soft(rng, x0, x1, y0, y1, density, centre, radius, avoid=()):
    """Like _scatter, but kept in patches whose density falls off away from `centre` (radius in metres), so no
    planting edge reads as a ruled line from above."""
    pts = _scatter(rng, x0, x1, y0, y1, density, avoid)
    out = []
    for (x, y) in pts:
        near = math.exp(-math.hypot(x - centre[0], y - centre[1]) / radius)
        patch = 0.5 + 0.5 * math.sin(x * 0.37 + 1.1) * math.sin(y * 0.53 + 0.4) * math.cos(x * 0.13 - y * 0.21)
        edge = min(1.0, (y1 - y) / 1.2, (y - y0) / 6.0)          # the far side fades over 6 m
        if rng.uniform() < max(0.0, edge) * (0.12 + 0.88 * near) * (0.35 + 0.65 * patch) * 1.6:
            out.append((x, y))
    return out


def vegetation():
    rng = np.random.RandomState(11)
    house_r = (HX0 - 0.3, HX1 + 0.3, HY0 - 0.2, HY1 + 0.3)
    drive = (7.2, 11.4, 3.0, 20.0)
    road = (-1e4, 1e4, -ROAD_HW - SHOULDER - 0.2, ROAD_HW + SHOULDER + 0.2)
    stoop = (STOOP[0] - 0.2, STOOP[1] + 0.2, STOOP[2] - 0.8, HY0)
    path = (-1.2, 7.4, 9.8, 10.9)
    tank = (-9.3, -7.1, 18.0, 19.2)
    av = (house_r, drive, road, stoop, path, tank)
    # the lot and its neighbours: sparse dry bunchgrass and sage
    lot = _scatter(rng, -40, 40, 4.6, 45, 0.7, av)
    tufts("grass_lot", lot, M["grass"], per=(8, 18), h=(0.12, 0.42), spread=0.07, seed=2)
    sage = _scatter(rng, -40, 40, 5.0, 45, 0.06, av)
    tufts("sage_lot", sage, M["sage"], per=(40, 70), h=(0.25, 0.6), spread=0.16, lean=1.0, seed=3)
    # along the foundation: a fringe of dry grass against the concrete, and a little clump at the basement window
    edge = [(x, HY0 - rng.uniform(0.08, 0.6)) for x in rng.uniform(HX0, HX1, 80)
            if not (STOOP[0] - 0.3 < x < STOOP[1] + 0.3) and not (BWIN[0] - 0.7 < x < BWIN[1] + 0.9)]
    tufts("grass_found", edge, M["grass"], per=(8, 16), h=(0.1, 0.35), spread=0.05, seed=4)
    # in front of the basement window: a few tufts in shade, read as blades against the glass (not a curtain)
    win = [(x, HY0 - rng.uniform(0.2, 1.0)) for x in rng.uniform(BWIN[0] - 0.7, BWIN[1] + 0.9, 15)]
    tufts("grass_window", win, M["grass_dark"], per=(6, 12), h=(0.12, 0.36), spread=0.05, seed=5)
    # the near verge across the road (the wide camera's foreground) and the verge on the house side
    south = _scatter_soft(rng, -70, 45, -24, -ROAD_HW - SHOULDER - 0.1, 1.1, (-14.0, -8.0), 22.0, (road,))
    tufts("grass_south", south, M["grass"], per=(10, 22), h=(0.15, 0.5), spread=0.07, seed=6)
    sage_s = _scatter(rng, -60, 40, -16, -5.0, 0.07)
    tufts("sage_south", sage_s, M["sage"], per=(40, 70), h=(0.3, 0.65), spread=0.16, lean=1.0, seed=7)
    north_verge = _scatter_soft(rng, -60, 60, ROAD_HW + SHOULDER + 0.1, 7.6, 1.2, (0.0, 6.0), 30.0, (drive,))
    tufts("grass_verge", north_verge, M["grass"], per=(8, 18), h=(0.12, 0.4), spread=0.06, seed=8)
    # tall foreground clumps right in front of the wide camera
    fg = [(-19.0 + rng.uniform(-4.0, 4.0), rng.uniform(-11.6, -9.4)) for _ in range(34)]
    tufts("grass_fg", fg, M["grass"], per=(20, 34), h=(0.3, 0.75), spread=0.09, lean=0.8, seed=9)


def build(time="night"):
    global TIME
    TIME = time
    OBJ.clear()
    mt.materials(time)
    ground()
    house()
    basement()
    car()
    fence("fence_north_a", -14.0, 1.0, FENCE_N, spacing=3.0, seed=1)
    fence("fence_north_b", 11.6, 30.0, FENCE_N, spacing=3.0, seed=2)
    fence("fence_south", -45.0, 40.0, FENCE_S, spacing=3.1, seed=3)
    lines()
    mailbox()
    propane_and_bits()
    town()
    import house_exterior_far as far
    OBJ["hills"] = far.hills_layers()
    far.valley(__import__(__name__))
    vegetation()
    mt.haze_all(time)
    print(f"HOUSE set ({time}): {len(bpy.data.objects)} objects", flush=True)
