"""Geometry for the quiet hospital room (safe_room): a plain two-tone room a little too large for its one bed, a window with a
half-drawn blind over a ribbed radiator, a pleated curtain on a ceiling rail half drawn round the bed, the bed with a folded
blanket, a bedside cabinet with one small lamp, a table on wheels with a glass of water, a tube-steel chair with a hooded
jacket over its back. Metres; x to the picture's right, y into it, z up; the floor's top at z = 0.

No name plate, no chart, no screen, no drip, no letters: nothing here tells what happened, only that somebody is looked after."""
import math

import bpy  # first
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import safe_room_mats as mt
import setkit as sk
from basement_room_set import _link, bx, mesh, tube

X0, X1, Y0, YB, TOP = -4.6, 3.3, -8.2, 1.35, 2.85                      # inner faces: left, right, behind the camera, the far wall, ceiling
WIN = (-3.62, -2.12, 0.98, 2.28)
BED = (-0.10, 0.82, -0.72, 1.24, 0.60)                                 # x, x, y, y, top of the sheet
LAMP = Vector((1.26, 1.06, 1.075))                                     # the middle of its shade
RAIL_Z, CUR_Z, CUR_TOP = 2.33, 0.37, 2.29                              # the curtain's rail; the cloth's lower and upper edge
FRONT, SIDE, ROUND, EDGE, RIGHT = -1.05, -0.92, 0.28, 0.78, 1.78       # the rail: front line, left line, its corners' radius; where the cloth ends; right line
CHAIR = (-0.50, -1.74, 24.0)                                           # x, y, turn (its back to the room)
OBJ = {}


def _wave(seed, *terms):
    r = np.random.RandomState(seed)
    return r.uniform(0, 2 * math.pi, terms[0] if terms else 8)


# ---------------------------------------------------------------- the room

def shell():
    w, t = mt.M["wall"], 0.2
    bx("floor", X0 - t, X1 + t, Y0 - t, YB + 0.6, -0.1, 0.0, mt.M["lino"])
    bx("ceiling", X0 - t, X1 + t, Y0 - t, YB + 0.6, TOP, TOP + 0.1, mt.M["ceiling"])
    x0, x1, z0, z1 = WIN
    for nm, a, b, lo, hi in (("l", X0 - t, x0, 0, TOP), ("r", x1, X1 + t, 0, TOP), ("u", x0, x1, 0, z0), ("o", x0, x1, z1, TOP)):
        bx(f"wall_far_{nm}", a, b, YB, YB + 0.32, lo, hi, w)
    bx("wall_left", X0 - t, X0, Y0, YB, 0, TOP, w)
    bx("wall_right", X1, X1 + t, Y0, YB, 0, TOP, w)
    bx("wall_near", X0, X1, Y0 - t, Y0, 0, TOP, w)
    # the lino runs a hand up the wall; a wooden rail keeps the beds off the paint
    for a, b in ((X0, X1),):
        bx("cove_far", a, b, YB - 0.012, YB, 0.0, 0.10, mt.M["cove"], bevel=0.004)
    bx("cove_right", X1 - 0.012, X1, Y0, YB, 0.0, 0.10, mt.M["cove"], bevel=0.004)
    for nm, a, b in (("rail_a", X0, WIN[0] - 0.10), ("rail_b", WIN[1] + 0.10, X1)):
        bx(nm, a, b, YB - 0.030, YB, 0.86, 0.99, mt.M["rail wood"], bevel=0.008)
    # the panel over the bed's head: two blank covers, the call button on its cord
    bx("head_panel", -0.35, 1.72, YB - 0.055, YB, 1.40, 1.545, mt.M["panel"], bevel=0.012)
    for k, x in enumerate((-0.05, 0.62, 1.36)):
        bx(f"panel_cover_{k}", x - 0.045, x + 0.045, YB - 0.060, YB - 0.050, 1.43, 1.515, mt.M["enamel"], bevel=0.004)
    pts = [(1.02, YB - 0.055, 1.41), (1.03, YB - 0.075, 1.25), (1.00, YB - 0.085, 1.10), (0.965, YB - 0.10, 1.005)]
    curve("call_cord", pts, 0.0032, mt.M["cord"])
    sk.box("call_button", (0.022, 0.016, 0.062), (0.96, YB - 0.10, 0.975), mt.M["enamel"], bevel=0.006)


def curve(name, pts, r, m, res=8):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 4, res
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, q in zip(sp.bezier_points, pts):
        p.co, p.handle_left_type, p.handle_right_type = q, "AUTO", "AUTO"
    cu.materials.append(m)
    return _link(bpy.data.objects.new(name, cu))


def window():
    x0, x1, z0, z1 = WIN
    p, y = mt.M["window paint"], YB + 0.20
    f = 0.055
    for nm, a, b, lo, hi in (("b", x0, x1, z0, z0 + f), ("t", x0, x1, z1 - f, z1), ("l", x0, x0 + f, z0, z1), ("r", x1 - f, x1, z0, z1),
                             ("m", (x0 + x1) / 2 - 0.035, (x0 + x1) / 2 + 0.035, z0, z1)):
        bx(f"win_{nm}", a, b, y - 0.03, y + 0.03, lo, hi, p, bevel=0.006)
    bx("win_fan", x0 + f, x1 - f, y - 0.025, y + 0.025, z1 - 0.43, z1 - 0.385, p, bevel=0.005)
    bx("sill", x0 - 0.05, x1 + 0.05, YB - 0.075, YB + 0.18, z0 - 0.035, z0, p, bevel=0.008)
    g = bx("win_pane", x0 + f, x1 - f, y - 0.002, y + 0.002, z0 + f, z1 - f, mt.M["window pane"])
    g.visible_shadow = g.visible_diffuse = False
    # the evening: a wide sheet some way outside, seen by the camera and by reflections; the light it sheds is a lamp in the opening
    e = bx("evening", x0 - 7.0, x1 + 4.0, YB + 6.0, YB + 6.01, -1.5, 7.0, mt.M["evening"])
    e.visible_shadow = e.visible_diffuse = False
    OBJ["evening"] = e
    # a plain roller blind, a third down, its bar a little crooked
    b = bx("blind", x0 + 0.04, x1 - 0.04, YB + 0.115, YB + 0.118, z1 - 0.40, z1 - 0.02, mt.M["blind"])
    b.rotation_euler.y = math.radians(0.7)
    k = bx("blind_bar", x0 + 0.04, x1 - 0.04, YB + 0.105, YB + 0.128, z1 - 0.418, z1 - 0.395, mt.M["window paint"], bevel=0.006)
    k.rotation_euler.y = math.radians(0.7)
    curve("blind_cord", [(x1 - 0.16, YB + 0.10, z1 - 0.40), (x1 - 0.158, YB + 0.095, z1 - 0.62), (x1 - 0.163, YB + 0.095, z1 - 0.80)], 0.0018, mt.M["cord"])
    # the radiator under it: ribs on two headers
    r, zr0, zr1 = mt.M["radiator"], 0.14, 0.80
    for k in range(24):
        x = x0 + 0.10 + k * 0.056
        o = sk.box(f"rib_{k}", (0.040, 0.085, zr1 - zr0), (x, YB - 0.095, (zr0 + zr1) / 2), r, bevel=0.018)
        o.visible_shadow = True
    for z in (zr0 + 0.05, zr1 - 0.05):
        tube("rad_header", (x0 + 0.08, YB - 0.095, z), (x0 + 0.10 + 23 * 0.056 + 0.02, YB - 0.095, z), 0.022, r, verts=20)
    tube("rad_pipe", (x0 + 0.10 + 23 * 0.056 + 0.05, YB - 0.095, zr0 + 0.05), (x0 + 0.10 + 23 * 0.056 + 0.05, YB - 0.095, 0.0), 0.011, r, verts=16)
    tube("rad_tap", (x0 + 0.10 + 23 * 0.056, YB - 0.095, zr0 + 0.05), (x0 + 0.10 + 23 * 0.056 + 0.05, YB - 0.095, zr0 + 0.05), 0.013, mt.M["steel"], verts=16)


# ---------------------------------------------------------------- the curtain

def _rail_way(s):
    """The rail from the far wall down the left side, round the corner, along the front, round, and back up the right side:
    (x, y, tangent x, tangent y) at `s` metres."""
    left, q = YB - 0.02 - (FRONT + ROUND), ROUND * math.pi / 2
    front = (RIGHT - ROUND) - (SIDE + ROUND)
    if s < left:
        return SIDE, YB - 0.02 - s, 0.0, -1.0
    s -= left
    if s < q:
        a = s / ROUND
        return SIDE + ROUND - ROUND * math.cos(a), FRONT + ROUND - ROUND * math.sin(a), math.sin(a), -math.cos(a)
    s -= q
    if s < front:
        return SIDE + ROUND + s, FRONT, 1.0, 0.0
    s -= front
    if s < q:
        a = s / ROUND
        return RIGHT - ROUND + ROUND * math.sin(a), FRONT + ROUND - ROUND * math.cos(a), math.cos(a), math.sin(a)
    return RIGHT, FRONT + ROUND + (s - q), 0.0, 1.0


def rail_at_front(x):
    """How far along the rail its front line reaches x."""
    return YB - 0.02 - (FRONT + ROUND) + ROUND * math.pi / 2 + (x - SIDE - ROUND)


def curtain():
    """Pleats pressed in at the heading, opening as they fall, no two alike; the last hand's breadth pushed together where
    somebody left it. The net at the top belongs to the material."""
    end = rail_at_front(EDGE)
    ds, dz = 0.0085, 0.040
    s = np.arange(0.0, end + 1e-6, ds)
    z = np.linspace(0.0, 1.0, int((CUR_TOP - CUR_Z) / dz) + 1)
    r = np.random.RandomState(11)
    # pleats: their width along the rail, wandering, narrow in the gathered end
    gather = np.clip((s - (end - 0.30)) / 0.22, 0, 1)
    lam = 0.150 + 0.028 * np.sin(s * 2.1 + 0.7) + 0.022 * np.sin(s * 5.3 + 2.0)
    lam = lam * (1 - gather) + 0.062 * gather
    th = np.cumsum(2 * math.pi * ds / lam)
    amp = 0.040 * (1 + 0.28 * np.sin(s * 3.1 + 1.0) + 0.22 * np.sin(s * 7.7 + 0.4)) * (1 - gather) + 0.050 * gather
    way = np.array([_rail_way(v) for v in s])
    P, UV = [], []
    ph = r.uniform(0, 6.28, 8)
    for k, v in enumerate(z):                                              # v: 0 at the hem, 1 at the hooks
        fall = 1 - v
        a = amp * (0.62 + 0.55 * fall)
        sway = 0.35 * np.sin(s * 1.9 + fall * 1.7 + ph[0]) * fall + 0.22 * np.sin(s * 4.3 - fall * 2.6 + ph[1]) * fall
        t = th + sway + 0.25 * np.sin(fall * 2.4 + s * 0.8)
        off = a * (np.sin(t) + (0.22 - 0.10 * fall) * np.sin(2 * t + ph[2]) + 0.10 * np.sin(3 * t + ph[3] + fall * 2.0) * (1 - 0.5 * fall))
        off = off + fall * (0.016 * np.sin(s * 1.25 + ph[4]) + 0.010 * np.sin(s * 2.9 + ph[5])) - 0.012 * gather * fall
        slip = 0.30 * a * np.sin(2 * t + 0.6)                               # the folds lean over
        x, y = way[:, 0] - way[:, 3] * off + way[:, 2] * slip, way[:, 1] + way[:, 2] * off + way[:, 3] * slip
        y = np.minimum(y, YB - 0.015)
        hem = 0.006 * np.sin(s * 3.7 + ph[6]) + 0.004 * np.sin(t)
        P.append(np.stack([x, y, np.full_like(x, CUR_Z + v * (CUR_TOP - CUR_Z)) + hem * fall], 1))
        UV.append(np.stack([s * 1.75, np.full_like(s, v * (CUR_TOP - CUR_Z))], 1))
    ob = grid("curtain", np.array(P), np.array(UV), mt.M["curtain"], sub=1)
    OBJ["curtain"] = ob
    # its rail, hung from the ceiling, and the gliders
    path = [_rail_way(v)[:2] for v in np.linspace(0, rail_at_front(RIGHT - ROUND) + ROUND * math.pi / 2 + (YB - 0.02 - FRONT - ROUND), 90)]
    cu = curve("curtain_rail", [(x, y, RAIL_Z) for x, y in path], 0.0135, mt.M["alu"], res=2)
    for x, y in ((SIDE, YB - 0.9), (SIDE + ROUND, FRONT), (0.45, FRONT), (RIGHT - ROUND, FRONT), (RIGHT, YB - 0.9)):
        tube("rail_rod", (x, y, RAIL_Z), (x, y, TOP), 0.0065, mt.M["alu"], verts=12)
    for v in np.arange(0.06, end, 0.148):
        x, y, tx, ty = _rail_way(float(v))
        bx("glider", x - 0.004, x + 0.004, y - 0.004, y + 0.004, CUR_TOP - 0.006, RAIL_Z - 0.008, mt.M["enamel"])
    for v in rail_at_front(EDGE) + np.array([0.10, 0.22, 0.31, 0.55, 0.60]):  # a few empty gliders left along the rail
        x, y, tx, ty = _rail_way(float(v))
        bx("glider", x - 0.004, x + 0.004, y - 0.004, y + 0.004, RAIL_Z - 0.038, RAIL_Z - 0.008, mt.M["enamel"])
    return ob


def grid(name, P, UV, m, sub=0, close=False, thick=0.0):
    """A cloth from rows of points: P (rows, columns, 3), UV (rows, columns, 2)."""
    h, w = P.shape[:2]
    me = bpy.data.meshes.new(name)
    idx = np.arange(h * w).reshape(h, w)
    right = np.roll(idx, -1, 1) if close else idx[:, 1:]
    left = idx if close else idx[:, :-1]
    F = np.stack([left[:-1], right[:-1], right[1:], left[1:]], -1).reshape(-1, 4)
    me.vertices.add(h * w)
    me.vertices.foreach_set("co", P.reshape(-1).astype(np.float32))
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    lay = me.uv_layers.new(name="UVMap")
    lay.data.foreach_set("uv", UV.reshape(-1, 2)[F.ravel()].astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.validate()
    me.materials.append(m)
    ob = _link(bpy.data.objects.new(name, me))
    if thick:
        so = ob.modifiers.new("cloth", "SOLIDIFY")
        so.thickness, so.offset = thick, 0.0
    if sub:
        q = ob.modifiers.new("soft", "SUBSURF")
        q.levels = q.render_levels = sub
    return ob


# ---------------------------------------------------------------- the bed and what stands by it

def _waves(x, y, seed, scale, n=9):
    r = np.random.RandomState(seed)
    out = 0.0
    for _ in range(n):
        a, k, ph = r.uniform(0, 2 * math.pi), (2 * math.pi / scale) * r.uniform(0.6, 1.7), r.uniform(0, 6.28)
        out = out + np.sin((x * math.cos(a) + y * math.sin(a)) * k + ph)
    return out / math.sqrt(n) / 1.6


def bed():
    x0, x1, y0, y1, zt = BED
    e, s = mt.M["enamel"], mt.M["steel"]
    xm = (x0 + x1) / 2
    bx("bed_platform", x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.02, 0.355, 0.415, e, bevel=0.012)
    m = bx("mattress", x0 + 0.015, x1 - 0.015, y0 + 0.02, y1 - 0.01, 0.415, zt - 0.012, mt.M["mattress"], bevel=0.045)
    # the undercarriage: a base frame on four castors, two crossing arms
    for x in (x0 + 0.10, x1 - 0.10):
        tube("bed_base", (x, y0 + 0.14, 0.165), (x, y1 - 0.14, 0.165), 0.019, e, verts=20)
        tube("bed_arm", (x + 0.03, y0 + 0.26, 0.175), (x + 0.03, y1 - 0.42, 0.352), 0.015, e, verts=16)
        for y in (y0 + 0.16, y1 - 0.16):
            tube("castor_stem", (x, y, 0.10), (x, y, 0.165), 0.013, s, verts=16)
            sk.cyl("castor", 0.060, 0.026, (x, y + 0.012, 0.060), mt.M["rubber"], rot=(0, math.pi / 2, 0), verts=36)
            bx("castor_fork", x - 0.021, x + 0.021, y - 0.012, y + 0.030, 0.075, 0.115, s, bevel=0.006)
    for y in (y0 + 0.14, y1 - 0.14):
        tube("bed_cross", (x0 + 0.10, y, 0.165), (x1 - 0.10, y, 0.165), 0.016, e, verts=16)
    # its head: a laminate board in a steel bow
    bx("head_board", x0 + 0.04, x1 - 0.04, y1 + 0.005, y1 + 0.030, 0.46, 0.98, mt.M["laminate"], bevel=0.010)
    curve("head_bow", [(x0 + 0.015, y1 + 0.018, 0.30), (x0 + 0.015, y1 + 0.018, 0.92), (x0 + 0.08, y1 + 0.018, 1.02), (x1 - 0.08, y1 + 0.018, 1.02),
                       (x1 - 0.015, y1 + 0.018, 0.92), (x1 - 0.015, y1 + 0.018, 0.30)], 0.0145, s)
    # the guard rail on the open side, let down
    for z in (0.225, 0.330, 0.435):
        tube("guard", (x1 + 0.035, -0.18, z), (x1 + 0.035, 0.80, z), 0.0095, s, verts=16)
    for y in (-0.10, 0.30, 0.72):
        tube("guard_post", (x1 + 0.035, y, 0.215), (x1 + 0.035, y, 0.445), 0.0085, s, verts=16)
    sheet()
    pillow()
    OBJ["mattress"] = m


def sheet():
    """The upper sheet: smoothed by hand, creased where somebody sits and where it was folded, hanging over the open side."""
    x0, x1, y0, y1, zt = BED
    step = 0.014
    drop, rc = 0.235, 0.035
    w = (x1 - x0)
    u = np.arange(-drop - 0.02, w + drop + 0.02, step)                      # across, unrolled
    v = np.arange(-0.18, (y1 - y0) - 0.02, step)                            # along, from the foot
    U, V = np.meshgrid(u, v, indexing="ij")
    X, Y, Z = np.clip(U, 0, w), np.maximum(V, 0.0), np.full_like(U, zt)
    over_l, over_r, foot = np.maximum(-U, 0), np.maximum(U - w, 0), np.maximum(-V, 0)
    lie = 0.0026 * (1 + _waves(U, V, 3, 0.22)) + 0.0015 * (1 + _waves(U, V, 4, 0.085))
    # where the mattress gives under her, folds run to it
    sx, sy = 0.38, 0.33
    d = np.hypot(U - sx, V - sy)
    an = np.arctan2(V - sy, U - sx)
    ray = np.sin(an * 7 + 1.3 * np.sin(d * 9)) ** 2
    lie = lie + 0.013 * ray * np.exp(-((d - 0.42) / 0.17) ** 2) - 0.030 * np.exp(-(d / 0.24) ** 2)
    # the lines of its folding in the linen room
    for at, ax in ((0.31, U), (0.62, U), (0.60, V), (1.18, V)):
        lie = lie + 0.0028 * np.exp(-((ax - at) / 0.007) ** 2)
    Z = Z + lie * np.exp(-(over_l + over_r + foot) / 0.03)

    def hang(over, seed, along):
        """Over the edge: a round shoulder, then straight down with loose folds that open toward the hem."""
        a = np.minimum(over / rc, math.pi / 2)
        out = rc * np.sin(a)
        down = rc * (1 - np.cos(a)) + np.maximum(over - rc * math.pi / 2, 0)
        k = np.clip(over / drop, 0, 1)
        out = out + k * (0.010 + 0.016 * _waves(along, over * 0.6, seed, 0.17) + 0.007 * _waves(along, over, seed + 1, 0.06))
        return out, down
    o, dn = hang(over_r, 21, V)
    X, Z = X + o * (over_r > 0), Z - dn
    o, dn = hang(over_l, 23, V)
    X, Z = X - o * (over_l > 0), Z - dn
    o, dn = hang(foot, 25, U)
    Y, Z = Y - o * (foot > 0), Z - dn
    P = np.stack([x0 + X, y0 + Y, Z], -1)
    ob = grid("sheet", P, np.stack([U, V], -1), mt.M["sheet"], sub=1, thick=0.0012)
    OBJ["sheet"] = ob


def pillow():
    x0, x1, y0, y1, zt = BED
    nu, nv = 34, 26
    a, b, t = 0.335, 0.225, 0.155
    P = []
    for s in (1, -1):
        U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        h = t / 2 * np.maximum(0, 1 - np.abs(U) ** 3.4) ** 0.55 * np.maximum(0, 1 - np.abs(V) ** 3.4) ** 0.55
        if s > 0:                                                          # somebody's head has been in it
            h = h * (1 - 0.40 * np.exp(-((U - 0.08) / 0.40) ** 2 - ((V + 0.05) / 0.48) ** 2))
            h = h + (0.006 * _waves(U * a, V * b, 7, 0.10) + 0.004 * _waves(U * a, V * b, 8, 0.045)) * np.minimum(1, h / 0.03)
        X, Y = a * U * (1 - 0.05 * (1 - V * V)), b * V * (1 - 0.07 * (1 - U * U))
        P.append((X, Y, s * h * (1.0 if s > 0 else 0.55)))
    obs = []
    for k, (X, Y, Z) in enumerate(P):
        obs.append(grid(f"pillow_{k}", np.stack([X, Y, Z], -1), np.stack([X, Y], -1), mt.M["pillowcase"], sub=1))
    R = Matrix.Translation(((x0 + x1) / 2 + 0.05, y1 - 0.27, zt + 0.062)) @ Matrix.Rotation(math.radians(-4), 4, "Z") @ Matrix.Rotation(math.radians(13), 4, "X")
    for o in obs:
        o.matrix_world = R
    OBJ["pillow"] = obs


def folded_blanket():
    """basement_room's folded blanket, clean and pale here: the same cloth folded the same way, laid on the end of the bed."""
    import basement_room_mats as bm
    import basement_room_set as bs
    had = bm.M.get("wool")
    bm.M["wool"] = mt.M["hospital blanket"]
    try:
        ob = bs.blanket()
    finally:
        if had is None:
            bm.M.pop("wool", None)
        else:
            bm.M["wool"] = had
    ob.name = "blanket_clean"
    ob.scale = (0.66, 0.66, 0.72)
    ob.location, ob.rotation_euler = (0.585, 0.17, BED[4] + 0.001), (0, 0, math.radians(94))
    OBJ["blanket"] = ob
    return ob


def cabinet():
    x0, x1, y0, y1 = 1.02, 1.48, 0.86, 1.30
    l, k = mt.M["laminate"], mt.M["laminate edge"]
    bx("cab_body", x0, x1, y0, y1, 0.09, 0.735, l, bevel=0.005)
    bx("cab_top", x0 - 0.012, x1 + 0.012, y0 - 0.014, y1, 0.735, 0.760, mt.M["panel"], bevel=0.006)
    bx("cab_plinth", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0.055, 0.09, k)
    bx("cab_drawer", x0 + 0.014, x1 - 0.014, y0 - 0.016, y0, 0.575, 0.722, l, bevel=0.004)
    bx("cab_door", x0 + 0.014, x1 - 0.014, y0 - 0.016, y0, 0.105, 0.562, l, bevel=0.004)
    for z in (0.65, 0.50):
        tube("cab_pull", (x0 + 0.17, y0 - 0.032, z), (x1 - 0.17, y0 - 0.032, z), 0.0055, mt.M["steel"], verts=14)
        for x in (x0 + 0.17, x1 - 0.17):
            tube("cab_pull_foot", (x, y0 - 0.032, z), (x, y0 - 0.012, z), 0.0045, mt.M["steel"], verts=10)
    for x in (x0 + 0.05, x1 - 0.05):
        for y in (y0 + 0.05, y1 - 0.05):
            sk.cyl("cab_wheel", 0.027, 0.018, (x, y, 0.027), mt.M["rubber"], rot=(0, math.pi / 2, 0), verts=24)


def lamp():
    x, y, z = LAMP
    b = mt.M["lamp base"]
    sk.cyl("lamp_foot", 0.066, 0.018, (x, y, 0.769), b, verts=48)
    tube("lamp_stem", (x, y, 0.775), (x, y, z - 0.03), 0.0085, b, verts=20)
    # a small paper shade on a wire, dented at one side
    n, h = 72, 10
    P, UV = [], []
    for j in range(h + 1):
        t = j / h
        r = 0.112 * (1 - t) + 0.074 * t
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        rr = r * (1 + 0.004 * np.sin(5 * a)) - 0.006 * np.exp(-((np.angle(np.exp(1j * (a - 3.9)))) / 0.28) ** 2) * math.sin(math.pi * t)
        P.append(np.stack([rr * np.cos(a), rr * np.sin(a), np.full_like(a, (t - 0.5) * 0.165)], 1))
        UV.append(np.stack([a * 0.1, np.full_like(a, t * 0.165)], 1))
    sh = grid("lamp_shade", np.array(P), np.array(UV), mt.M["lamp shade"], sub=1, close=True, thick=0.0008)
    sh.location, sh.rotation_euler = (x, y, z), (math.radians(1.5), math.radians(-2.0), 0)
    sh.visible_shadow = False                                               # (the lamp in it is a soft ball the size of the shade)
    OBJ["shade"] = sh
    curve("lamp_cord", [(x + 0.05, y + 0.04, 0.765), (x + 0.12, y + 0.12, 0.764), (x + 0.15, y + 0.23, 0.74), (x + 0.15, y + 0.25, 0.40)], 0.0026, mt.M["cord"])


def table():
    """The table on wheels that goes over a bed, pushed aside: a glass of water, half drunk."""
    cx, cy, z, turn = 1.03, -0.46, 0.855, math.radians(-7)
    parts = [sk.box("tab_top", (0.76, 0.40, 0.020), (0, 0, z), mt.M["laminate"], bevel=0.006),
             sk.box("tab_lip", (0.78, 0.42, 0.012), (0, 0, z - 0.014), mt.M["laminate edge"], bevel=0.005),
             sk.box("tab_post", (0.052, 0.034, z - 0.10), (0.335, 0.0, (z + 0.06) / 2), mt.M["enamel"], bevel=0.008),
             sk.box("tab_foot_a", (0.72, 0.040, 0.028), (0.0, -0.155, 0.072), mt.M["enamel"], bevel=0.008),
             sk.box("tab_foot_b", (0.72, 0.040, 0.028), (0.0, 0.155, 0.072), mt.M["enamel"], bevel=0.008),
             sk.box("tab_foot_c", (0.046, 0.35, 0.028), (0.335, 0.0, 0.072), mt.M["enamel"], bevel=0.008)]
    for x in (-0.33, 0.33):
        for y in (-0.155, 0.155):
            parts.append(sk.cyl("tab_wheel", 0.027, 0.018, (x, y, 0.027), mt.M["rubber"], rot=(0, math.pi / 2, 0), verts=24))
    R = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(turn, 4, "Z")
    bpy.context.view_layer.update()
    for o in parts:
        o.matrix_world = R @ o.matrix_world
    at = R @ Vector((0.11, -0.03, z + 0.010))
    OBJ["glass_at"] = at
    lathe("tumbler", [(0.0, 0.0), (0.0275, 0.0), (0.0290, 0.0025), (0.0345, 0.118), (0.0336, 0.1188), (0.0327, 0.118), (0.0276, 0.0085), (0.0, 0.0080)], at, mt.M["glass"])
    k = 0.062
    r = 0.0276 + (0.0327 - 0.0276) * (k - 0.0085) / (0.118 - 0.0085)
    lathe("water", [(0.0, 0.0082), (0.0274, 0.0087), (r - 0.0001, k), (r - 0.0010, k - 0.0006), (0.0, k - 0.0008)], at, mt.M["water"])


def lathe(name, prof, at, m, n=56):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    P = np.array([np.stack([r * np.cos(a), r * np.sin(a), np.full_like(a, z)], 1) for r, z in [(max(r, 1e-5), z) for r, z in prof]])
    ob = grid(name, P, np.zeros((*P.shape[:2], 2)), m, close=True)
    ob.location = at
    ob.data.update()
    bm_ = bmesh.new()
    bm_.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=3e-5)
    bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
    bm_.to_mesh(ob.data)
    bm_.free()
    return ob


# ---------------------------------------------------------------- the chair and the jacket

def chair():
    """Tube steel, a vinyl seat and back: the kind that stacks. It faces the bed; the jacket hangs over its back."""
    x, y, turn = CHAIR
    s, v = mt.M["steel"], mt.M["seat vinyl"]
    W, B = 0.215, -0.205                                                   # half width of the frame; how far back the back stands
    c = [sk.box("ch_seat", (0.42, 0.41, 0.040), (0, 0.0, 0.452), v, bevel=0.016), sk.box("ch_back", (0.385, 0.030, 0.205), (0, B - 0.034, 0.715), v, bevel=0.013)]
    c[1].rotation_euler.x = math.radians(9)
    for sx in (-1, 1):
        c.append(curve("ch_side", [(sx * W, 0.235, 0.012), (sx * W, 0.205, 0.300), (sx * W, 0.180, 0.425), (sx * W, 0.120, 0.438), (sx * W, -0.120, 0.438),
                                   (sx * W, B + 0.010, 0.470), (sx * W, B - 0.030, 0.660), (sx * (W - 0.012), B - 0.058, 0.826)], 0.0105, s))
        c.append(curve("ch_leg", [(sx * W, -0.110, 0.432), (sx * W, -0.185, 0.220), (sx * W, -0.250, 0.012)], 0.0105, s))
        for yy in (0.235, -0.250):
            c.append(sk.cyl("ch_ferrule", 0.0135, 0.024, (sx * W, yy, 0.012), mt.M["rubber"], verts=20))
    c.append(tube("ch_cross", (-W, -0.185, 0.220), (W, -0.185, 0.220), 0.0085, s, verts=16))
    R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    bpy.context.view_layer.update()
    for o in c:
        o.matrix_world = R @ o.matrix_world
    OBJ["chair"] = c
    return R, B


def build():
    import safe_room_jacket as jk
    mt.build()
    shell()
    window()
    curtain()
    bed()
    folded_blanket()
    cabinet()
    lamp()
    table()
    R, B = chair()
    OBJ["jacket"] = jk.build(R, B - 0.056)
    return OBJ
