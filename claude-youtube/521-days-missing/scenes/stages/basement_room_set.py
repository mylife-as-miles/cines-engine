"""Geometry for the basement room: the poured shell with its one high window, joists, the drain pipe, the slab's
grit, the crate, the folded blanket (a real 1.4 x 2.0 m cloth, doubled and folded in four), the slab phone.

Metres, the slab's top at z = 0. The window is in the wall y = WY, high up: the same 0.80 x 0.36 m two-pane steel window
as house_exterior's, seen from the other side (its outside ground is 1.68 m above this floor)."""
import math
import random

import bpy  # first
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import setkit as sk
import basement_room_mats as mt

WX0, WX1, WY, YB = -2.9, 3.0, -2.1, 6.4            # inner faces of the walls
TOP = 2.34                                         # the walls' top, the joists' underside
WIN = (-1.95, -1.15, 1.80, 2.16)
THICK, GLASS_IN = 0.30, 0.22                       # wall thickness; the glass sits this far back from the inner face
CRATE = (-1.42, -0.72, 0.44, 0.32, 0.25, 26.0)     # x, y, size x, y, z, turn (in front of her, clear of the moon's shaft in the frame)
BLANKET = (-2.505, -1.06, 4.0)                     # centre x, y, turn
CLOTH = (1.40, 2.00)
FOOT = (0.70, 0.472)                               # the folded blanket
PLY, ROLL, WOOL = 0.0064, 0.0226, 0.0090                         # half the way from ply to ply inside a doubled layer; height from one layer to the next; the cloth's own thickness
PHONE = dict(w=0.0750, l=0.1550, d=0.0080, r=0.0095, disp_w=0.0690, disp_l=0.1490)     # canyon_river_set.PHONE
PHONE_LOCAL = (0.425, 0.232)                       # where it lies on the blanket (the folded cloth's own x, y)
DISPLAY_Z = 0.0935                                 # the display's height as it lies there (checked in phone())
COLUMN = (-0.35, 3.30)
OBJ = {}


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mesh(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(f) for f in faces])
    me.materials.append(m)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return _link(bpy.data.objects.new(name, me))


def bx(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    return sk.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=bevel)


def tube(name, p0, p1, r, m, verts=40):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    ob = sk.cyl(name, r, d.length, (p0 + p1) / 2, m, verts=verts)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return ob


def _box_into(bm, x0, x1, y0, y1, z0, z1):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
                          @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1.0)))


# ---------------------------------------------------------------- the shell

def _panels(name, axis, at, side, a0, a1, m, hole=None, seed=1):
    """The cast face of one wall: a plate per form panel (the joints are the material's: mats.PANEL, JOINT_Z), each
    standing 0 to 2.5 mm proud of the next, so the light along the wall finds real edges. axis: the wall runs along 'x'
    or 'y'; side: +1 if the room is on the plus side."""
    rnd = random.Random(seed)
    bm = bmesh.new()
    first = mt.PANEL_U0 - at                                          # joints fall where x + y = PANEL_U0 + k PANEL
    k = math.ceil((a0 - first) / mt.PANEL)
    cuts = [a0]
    while first + k * mt.PANEL < a1:
        cuts.append(first + k * mt.PANEL)
        k += 1
    cuts.append(a1)
    for s0, s1 in zip(cuts, cuts[1:]):
        for z0, z1 in ((0.0, mt.JOINT_Z), (mt.JOINT_Z, TOP)):
            out = rnd.uniform(0.0, 0.0025) * side
            b0, b1 = sorted((at - 0.006 * side, at + out))
            if hole and s0 < hole[0] and hole[1] < s1 and z0 < hole[2]:
                parts = [(s0, hole[0], z0, z1), (hole[1], s1, z0, z1), (hole[0], hole[1], z0, hole[2]), (hole[0], hole[1], hole[3], z1)]
            else:
                parts = [(s0, s1, z0, z1)]
            for p0, p1, q0, q1 in parts if not (hole and z1 <= hole[2]) else [(s0, s1, z0, z1)]:
                _box_into(bm, *((p0, p1, b0, b1) if axis == "x" else (b0, b1, p0, p1)), q0, q1)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    return _link(bpy.data.objects.new(name, me))


def shell():
    c, f, p = mt.M["wall concrete"], mt.M["floor concrete"], mt.M["wall mint"]
    bx("floor", WX0 - THICK, WX1 + THICK, WY - THICK, YB + THICK, -0.12, 0.0, f)
    x0, x1, z0, z1 = WIN
    s = 0.005                                                       # the slab starts just behind the boards
    ya, yb = WY - THICK, WY - s
    for nm, a, b, lo, hi in (("l", WX0 - THICK, x0, 0, TOP), ("r", x1, WX1 + THICK, 0, TOP), ("u", x0, x1, 0, z0), ("o", x0, x1, z1, TOP)):
        bx(f"wall_win_{nm}", a, b, ya, yb, lo, hi, c)
    _panels("wall_win_face", "x", WY, 1, WX0, WX1, c, hole=WIN, seed=3)
    bx("wall_left", WX0 - THICK, WX0 - s, WY - THICK, YB + THICK, 0, TOP, p)
    _panels("wall_left_face", "y", WX0, 1, WY, YB, p, seed=8)                                  # the painted one
    bx("wall_right", WX1 + s, WX1 + THICK, WY - THICK, YB + THICK, 0, TOP, c)
    _panels("wall_right_face", "y", WX1, -1, WY, YB, c, seed=5)
    bx("wall_back", WX0 - THICK, WX1 + THICK, YB, YB + THICK, 0, TOP, c)
    # joists, the boards of the floor above, the sill plate on the wall
    j = mt.M["joist pine"]
    bx("sill_plate", WX0 - THICK, WX1 + THICK, WY - THICK, WY - 0.02, TOP, TOP + 0.04, j, bevel=0.003)
    n = 0
    x = WX0 + 0.12
    while x < WX1:
        o = sk.box(f"joist_{n}", (YB - WY + 0.2, 0.045, 0.19), (x, (WY + YB) / 2 + 0.1, TOP + 0.04 + 0.095), j, bevel=0.003, rot=(0, 0, math.pi / 2))
        o.location.x += random.Random(n).uniform(-0.006, 0.006)
        n += 1
        x += 0.406
    # the band board that closes the joists' ends (without it the moon lit their last few centimetres outside the wall, and
    # each gap showed as a bright slit)
    bx("band_board", WX0 - THICK, WX1 + THICK, WY - 0.045, WY - 0.004, TOP + 0.04, TOP + 0.23, j, bevel=0.002)
    y = WY - THICK
    k = 0
    while y < YB + THICK:                                           # board subfloor, laid across the joists
        w = 0.142
        sk.box(f"sub_{k}", (WX1 - WX0 + 2 * THICK, w - 0.003, 0.02), ((WX0 + WX1) / 2, y + w / 2, TOP + 0.24), j)
        k += 1
        y += w
    bx("lid", WX0 - THICK, WX1 + THICK, WY - THICK, YB + THICK, TOP + 0.26, TOP + 0.30, j)


def window():
    x0, x1, z0, z1 = WIN
    st, y = mt.M["window steel"], WY - GLASS_IN
    fr, d = 0.03, 0.022
    for nm, a, b, lo, hi in (("b", x0, x1, z0, z0 + fr), ("t", x0, x1, z1 - fr, z1), ("l", x0, x0 + fr, z0, z1), ("r", x1 - fr, x1, z0, z1),
                             ("m", (x0 + x1) / 2 - 0.012, (x0 + x1) / 2 + 0.012, z0, z1)):
        bx(f"win_{nm}", a, b, y - d, y + d, lo, hi, st, bevel=0.004)
    g = bx("win_glass", x0 + fr, x1 - fr, y - 0.003, y + 0.003, z0 + fr, z1 - fr, mt.M["window glass"])
    g.visible_shadow = False                 # the moon's light passes; the pane's own glow is a light just inside it
    g.visible_diffuse = False
    OBJ["glass"] = g
    # what shapes the moonlight: a sheet inside the wall with the window's opening and its middle bar cut from it. The
    # moon is told to be stopped by this and by the things in the room, not by the deep reveal (which would shave the
    # patch to a sliver)
    e, yy, bar = 0.004, WY - 0.05, 0.024
    parts = [bx(f"gobo_{i}", *b, mt.M["cast iron"]) for i, b in enumerate((
        (WX0 - 6, x0 - e, yy - 0.002, yy + 0.002, -6, TOP + 8), (x1 + e, WX1 + 6, yy - 0.002, yy + 0.002, -6, TOP + 8),
        (x0 - e, x1 + e, yy - 0.002, yy + 0.002, -6, z0 - e), (x0 - e, x1 + e, yy - 0.002, yy + 0.002, z1 + e, TOP + 8),
        ((x0 + x1) / 2 - bar, (x0 + x1) / 2 + bar, yy - 0.002, yy + 0.002, z0 - e, z1 + 0.6)))]      # (the bar runs up behind the top sheet, which can be raised)
    for o in parts:
        for k in ("camera", "diffuse", "glossy", "transmission", "volume_scatter"):
            setattr(o, f"visible_{k}", False)
    OBJ["gobo"], OBJ["gobo_top"] = parts, parts[3]


def pipe():
    ir = mt.M["cast iron"]
    y, z, r = -1.46, TOP - 0.062, 0.030
    parts = [tube("pipe_run", (WX0 - 0.02, y, z), (2.28, y, z), r, ir)]
    for x in (-2.05, -0.10, 1.62):                                   # couplings
        parts += [tube("pipe_hub", (x - 0.036, y, z), (x + 0.036, y, z), r + 0.0075, ir),
                  tube("pipe_lip", (x + 0.030, y, z), (x + 0.040, y, z), r + 0.011, ir)]
    for x in (-1.17, 0.86):                                          # strap hangers up to a joist's side
        parts += [tube("strap", (x - 0.009, y, z), (x + 0.009, y, z), r + 0.0022, ir),
                  bx("strap_up", x - 0.009, x + 0.009, y - r - 0.003, y - r - 0.0005, z, TOP + 0.09, ir)]
    parts += [sk.sphere("pipe_elbow", 0.044, (2.28, y, z), ir, segs=40),
              tube("stack", (2.28, y, 0.0), (2.28, y, z), 0.040, ir),
              tube("stack_hub", (2.28, y, 0.92), (2.28, y, 1.02), 0.051, ir),
              tube("stack_foot", (2.28, y, 0.0), (2.28, y, 0.05), 0.054, ir)]
    for o in parts:
        if o.name.startswith(("pipe_hub", "pipe_lip", "stack_hub", "stack_foot")):
            b = o.modifiers.new("bevel", "BEVEL")
            b.width, b.segments, b.limit_method = 0.003, 3, "ANGLE"
            o.modifiers.new("wn", "WEIGHTED_NORMAL")
    OBJ["pipe"] = parts


def column():
    """One steel post under the joists: the wide camera's near object. Hidden from the others."""
    ir = mt.M["cast iron"]
    x, y = COLUMN
    ps = [tube("post", (x, y, 0.008), (x, y, TOP - 0.010), 0.046, ir, verts=56),
          bx("post_foot", x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0.0, 0.010, ir, bevel=0.003),
          bx("post_cap", x - 0.09, x + 0.09, y - 0.09, y + 0.09, TOP - 0.012, TOP + 0.0395, ir, bevel=0.003)]
    OBJ["column"] = ps


def grit(clear):
    """Loose sand and chips on the slab, thick along the walls, thin in the open; none inside the `clear` rectangles."""
    rnd = random.Random(21)
    bm = bmesh.new()

    def chip(x, y, r):
        geom = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        S = Matrix.Diagonal((rnd.uniform(0.7, 1.3), rnd.uniform(0.6, 1.1), rnd.uniform(0.45, 0.8), 1.0))
        R = Matrix.Rotation(rnd.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(rnd.uniform(-0.5, 0.5), 4, "X")
        T = Matrix.Translation((x, y, r * 0.42))
        for v in geom["verts"]:
            v.co = T @ R @ S @ (v.co * rnd.uniform(0.82, 1.15))
    n = 0
    while n < 2300:
        q = rnd.random()
        if q < 0.36:
            x, y = rnd.uniform(WX0, WX1), WY + abs(rnd.gauss(0, 0.07)) + 0.004
        elif q < 0.62:
            x, y = WX0 + abs(rnd.gauss(0, 0.07)) + 0.004, rnd.uniform(WY, 2.5)
        else:
            x, y = rnd.uniform(WX0, WX1), rnd.uniform(WY, 5.0)
        if any(a <= x <= b and c <= y <= d for a, b, c, d in clear):
            continue
        chip(x, y, min(0.0052, 0.0009 + rnd.expovariate(1 / 0.0009)))
        n += 1
    me = bpy.data.meshes.new("grit")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mt.M["grit"])
    return _link(bpy.data.objects.new("grit", me))


# ---------------------------------------------------------------- the crate

def crate():
    """A low slatted crate standing on its open side: four boards on top, three a side, corner posts, nail heads.
    No mark on it."""
    x, y, sx, sy, sz, turn = CRATE
    w, nl = mt.M["crate pine"], mt.M["nail"]
    rnd = random.Random(4)
    root = _link(bpy.data.objects.new("crate", None))
    t = 0.0115
    parts = []

    def slat(size, loc, rot=(0, 0, 0)):
        o = sk.box("crate_slat", size, loc, w, bevel=0.0016, rot=(rot[0] + rnd.gauss(0, 0.004), rot[1], rot[2] + rnd.gauss(0, 0.005)))
        parts.append(o)

    def nails(pts, rot):
        for p in pts:
            parts.append(sk.cyl("crate_nail", 0.0027, 0.0016, p, nl, rot=rot, verts=14))
    h = sz - t
    for px in (-1, 1):
        for py in (-1, 1):
            o = sk.box("crate_post", (h - 0.004, 0.030, 0.030), (px * (sx / 2 - t - 0.016), py * (sy / 2 - t - 0.016), h / 2 + 0.001), w, bevel=0.002,
                       rot=(0, math.pi / 2, 0))
            parts.append(o)
    bw, n = 0.071, 3
    zs = [0.004 + bw / 2 + k * ((h - 0.006 - bw) / (n - 1)) for k in range(n)]
    for z in zs:
        for py in (-1, 1):
            slat((sx, t, bw), (rnd.gauss(0, 0.002), py * (sy / 2 - t / 2), z + rnd.gauss(0, 0.0015)))
            nails([(px * (sx / 2 - 0.028 + rnd.gauss(0, 0.002)), py * (sy / 2 + 0.0002), z + dz) for px in (-1, 1) for dz in (-0.019, 0.019)], (math.pi / 2, 0, 0))
        for px in (-1, 1):
            slat((sy - 2 * t, t, bw), (px * (sx / 2 - t / 2), 0.0, z + rnd.gauss(0, 0.0015)), (0, 0, math.pi / 2))
            nails([(px * (sx / 2 + 0.0002), py * (sy / 2 - 0.030), z + dz) for py in (-1, 1) for dz in (-0.018, 0.018)], (0, math.pi / 2, 0))
    m = 4
    tw = (sy - 3 * 0.007) / m
    for k in range(m):
        yy = -sy / 2 + tw / 2 + k * (tw + 0.007)
        slat((sx + 0.004, tw, t), (rnd.gauss(0, 0.003), yy, h + t / 2 + 0.0005))
        nails([(px * (sx / 2 - 0.022 + rnd.gauss(0, 0.002)), yy + dy, sz + 0.0008) for px in (-1, 1) for dy in (-0.018, 0.018)], (0, 0, 0))
    for o in parts:
        o.parent = root
    root.location, root.rotation_euler = (x, y, 0.0), (0, 0, math.radians(turn))
    OBJ["crate"] = parts
    return root


# ---------------------------------------------------------------- the blanket

def _waves(x, y, seed, scale, n=9):
    """A smooth wander in -1..1 (a few sines in random directions)."""
    r = np.random.RandomState(seed)
    out = 0.0
    for _ in range(n):
        a, k, ph = r.uniform(0, 2 * math.pi), (2 * math.pi / scale) * r.uniform(0.6, 1.7), r.uniform(0, 6.28)
        out = out + np.sin((x * math.cos(a) + y * math.sin(a)) * k + ph)
    return out / math.sqrt(n) / 1.6


def _stack(v):
    """The way along the cloth's length, folded in four like a concertina: (y, height, normal y, normal height) of the
    doubled cloth's middle. It starts and ends at the near edge (y = FOOT[1])."""
    r, flat = ROLL / 2, (CLOTH[1] - 3 * math.pi * ROLL / 2) / 4
    y0, y1 = r, r + flat
    y, h, ny, nh = (np.zeros_like(v) for _ in range(4))
    for k in range(4):
        s = v - k * (flat + math.pi * r)
        d = -1.0 if k % 2 == 0 else 1.0                               # the first layer runs away from the room
        on = (s >= (0 if k else -1)) & (s <= flat + (1 if k == 3 else 0))
        start = y1 if d < 0 else y0
        y, h = np.where(on, start + d * s, y), np.where(on, k * ROLL, h)
        ny, nh = np.where(on, 0.0, ny), np.where(on, -d, nh)
        if k < 3:                                                     # the turn into the next layer
            t = (s - flat) / r
            on = (t > 0) & (t < math.pi)
            y = np.where(on, start + d * flat + d * r * np.sin(t), y)
            h = np.where(on, k * ROLL + r * (1 - np.cos(t)), h)
            ny, nh = np.where(on, np.sin(t), ny), np.where(on, -d * np.cos(t), nh)
    return y, h, ny, nh


def _double(u):
    """Across the cloth, folded once: (x, offset from the doubled cloth's middle)."""
    half, r = CLOTH[0] / 2, PLY
    a = half - math.pi * r / 2
    t = np.clip((u - a) / r, 0.0, math.pi)
    x = np.where(u <= a, u, np.where(t < math.pi, a + r * np.sin(t), 2 * a + math.pi * r - u))
    return x, -r * np.cos(t)


# soft ridges left in the cloth: (x, y) to (x, y) in the folded blanket, half width, height
CREASES = [((0.72, 0.12), (0.52, 0.05), 0.024, 0.0070), ((0.30, 0.49), (0.24, 0.30), 0.026, 0.0085), ((0.05, 0.40), (0.24, 0.25), 0.030, 0.0080),
           ((0.14, -0.02), (0.20, 0.15), 0.024, 0.0070), ((0.46, -0.02), (0.44, 0.09), 0.018, 0.0050), ((-0.02, 0.16), (0.16, 0.12), 0.022, 0.0065),
           ((0.72, 0.26), (0.55, 0.24), 0.020, 0.0060)]


def _lift(x, y):
    """How far the top of the stack rises over its creases and unevenness, flat where the phone lies."""
    w = 0.0022 * (1 + _waves(x, y, 5, 0.19)) + 0.0009 * (1 + _waves(x, y, 6, 0.070))
    wx, wy = x + 0.014 * _waves(x, y, 7, 0.18), y + 0.014 * _waves(x, y, 8, 0.18)
    for (ax, ay), (bx_, by), hw, h in CREASES:
        dx, dy = bx_ - ax, by - ay
        t = np.clip(((wx - ax) * dx + (wy - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        q = ((wx - ax) * dy - (wy - ay) * dx) / math.hypot(dx, dy)                    # signed: one flank steeper
        d = np.hypot(wx - (ax + t * dx), wy - (ay + t * dy)) * np.where(q > 0, 1.45, 0.85)
        w = w + h * (1 - 0.94 * t ** 1.4) * np.exp(-(d / (hw * (1 + 0.5 * t))) ** 2)
    px, py = PHONE_LOCAL
    d = np.hypot(np.maximum(np.abs(x - px) - 0.042, 0), np.maximum(np.abs(y - py) - 0.080, 0))
    keep = np.clip(d / 0.060, 0, 1)
    keep = keep * keep * (3 - 2 * keep)
    return w * keep


CORNER = ((0.70, 0.472), 0.150, 0.0155, math.radians(39))       # the corner turned back: where, how far in, the roll's radius, the crease's turn


def folded(u, v):
    """Cloth coordinates (metres) to the folded blanket: doubled across its width, then in four along its length, by hand:
    soft full turns, sagging in the middle, no layer square on the next, the top one's near corner turned back."""
    x, o = _double(u)
    y, h, ny, nh = _stack(v)
    flat = (CLOTH[1] - 3 * math.pi * ROLL / 2) / 4
    last = np.clip((v - (CLOTH[1] - flat)) / 0.02, 0, 1)               # 1 in the top layer
    # the top layer's near corner, rolled up and back over itself about a slanting crease
    (cx, cy), depth, rho, turn = CORNER
    ex, ey = math.cos(turn), math.sin(turn)
    q = (x - cx) * ex + (y - cy) * ey + depth
    t = np.clip(q / rho, 0.0, math.pi) * last
    over = np.maximum(q - math.pi * rho, 0.0) * last
    go = np.where(t > 0, rho * np.sin(t) - over - q, 0.0) * last
    x, y = x + ex * go, y + ey * go
    rise = np.where(t > 0, rho * (1 - np.cos(t)), 0.0)
    off_h, off_q = o * nh * np.cos(t), -o * nh * np.sin(t)
    hh = h + rise + off_h
    y = y + o * ny
    x, y = x + ex * off_q, y + ey * off_q
    # the whole stack: air in the turns, weight in the middle
    edge = np.exp(-((0.70 - x) / 0.050) ** 2) + np.exp(-((FOOT[1] - y) / 0.045) ** 2) + np.exp(-(y / 0.045) ** 2)
    puff = 0.94 + 0.07 * np.minimum(edge, 1.3) + 0.06 * _waves(x, y, 9, 0.30)
    k = np.clip(h / (3 * ROLL), 0, 1)
    z = 0.0024 + (hh + PLY) * puff + _lift(x, y) * (0.12 + 0.88 * k)
    # thick cloth has no sharp corner: the plan's corners are drawn in to an arc
    X, Y, rc = x - 0.35, y - 0.236, 0.060
    px, py = np.clip((np.abs(X) - 0.35 + rc) / rc, 0, 1.2), np.clip((np.abs(Y) - 0.236 + rc) / rc, 0, 1.2)
    sx, sy = np.sqrt(1 - 0.5 * np.minimum(py, 1) ** 2), np.sqrt(1 - 0.5 * np.minimum(px, 1) ** 2)
    x, y = x - np.sign(X) * rc * px * (1 - sx), y - np.sign(Y) * rc * py * (1 - sy)
    # no layer lies square on the next, and no edge is straight
    a = 0.020 * np.sin(5.1 * k + 0.6)
    X, Y = x - 0.35, y - 0.236
    x, y = x - a * Y + 0.008 * np.sin(7.3 * k + 1.0), y + a * X + 0.006 * np.sin(6.1 * k + 2.2)
    x = x + 0.0065 * _waves(y, k * 0.35, 11, 0.34) + 0.0030 * _waves(y, k * 0.35, 12, 0.12)
    y = y + 0.0065 * _waves(x, k * 0.35, 13, 0.34) + 0.0030 * _waves(x, k * 0.35, 14, 0.12)
    return x, y, z


def _finer(length, at, step, fine, width):
    """Samples along the cloth: `step` apart, `fine` apart within `width` of the turns."""
    out, s = [0.0], 0.0
    while s < length:
        s += fine if any(abs(s - a) < width for a in at) else step
        out.append(min(s, length))
    return np.unique(np.array(out))


def blanket():
    turn = math.pi * ROLL / 2
    flat = (CLOTH[1] - 3 * turn) / 4
    us = _finer(CLOTH[0], [CLOTH[0] / 2], 0.0060, 0.0018, 0.013)
    vs = _finer(CLOTH[1], [flat + turn / 2 + k * (flat + turn) for k in range(3)], 0.0060, 0.0030, 0.026)
    nu, nv = len(us), len(vs)
    U, V = np.meshgrid(us, vs, indexing="ij")
    X, Y, Z = folded(U.ravel(), V.ravel())
    P = np.stack([X - FOOT[0] / 2, Y - FOOT[1] / 2, Z], 1).astype(np.float32)
    idx = np.arange(nu * nv).reshape(nu, nv)
    F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("blanket")
    me.vertices.add(len(P))
    me.vertices.foreach_set("co", P.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    lay = me.uv_layers.new(name="UVMap")
    uv = np.stack([U.ravel(), V.ravel()], 1)[F.ravel()].astype(np.float32)
    lay.data.foreach_set("uv", uv.ravel())
    me.update(calc_edges=True)
    me.validate()
    me.materials.append(mt.M["wool"])
    ob = _link(bpy.data.objects.new("blanket", me))
    so = ob.modifiers.new("cloth", "SOLIDIFY")
    so.thickness, so.offset = WOOL, 0.0
    sub = ob.modifiers.new("soft", "SUBSURF")
    sub.levels = sub.render_levels = 1
    bx_, by, turn = BLANKET
    ob.location, ob.rotation_euler = (bx_, by, 0.0), (0, 0, math.radians(turn))
    bpy.context.view_layer.update()
    OBJ["blanket"] = ob
    return ob


def blanket_world(lx, ly, z=0.0):
    """A point of the folded cloth's own x, y (its corner at the wall at 0, 0) in the world."""
    a = math.radians(BLANKET[2])
    x, y = lx - FOOT[0] / 2, ly - FOOT[1] / 2
    return Vector((BLANKET[0] + x * math.cos(a) - y * math.sin(a), BLANKET[1] + x * math.sin(a) + y * math.cos(a), z))


def _top_z(at, r=0.05):
    ob = OBJ["blanket"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ob.to_mesh()
    P = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3)
    M = np.array(ob.matrix_world)
    P = P @ M[:3, :3].T + M[:3, 3]
    k = np.hypot(P[:, 0] - at.x, P[:, 1] - at.y) < r
    ob.to_mesh_clear()
    return float(np.percentile(P[k, 2], 99.5))


def fibres(centre, half=(0.46, 0.30), n=210000, seed=2):
    """The blanket's nap near the phone: short loose wool fibres lying mostly flat, thicker along the folds' edges."""
    ob = OBJ["blanket"].evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ob.to_mesh()
    nf = len(me.polygons)
    C, N, A = (np.empty(nf * k, np.float32) for k in (3, 3, 1))
    me.polygons.foreach_get("center", C)
    me.polygons.foreach_get("normal", N)
    me.polygons.foreach_get("area", A)
    first, uv = np.empty(nf, np.int32), np.empty(len(me.loops) * 2, np.float32)
    me.polygons.foreach_get("loop_start", first)
    me.uv_layers["UVMap"].data.foreach_get("uv", uv)
    along = uv.reshape(-1, 2)[first, 1]                                          # each face's way along the cloth, for the stripe
    C, N = C.reshape(-1, 3), N.reshape(-1, 3)
    ob.to_mesh_clear()
    M = np.array(ob.matrix_world)
    C, N = C @ M[:3, :3].T + M[:3, 3], N @ M[:3, :3].T
    k = (np.abs(C[:, 0] - centre.x) < half[0]) & (np.abs(C[:, 1] - centre.y) < half[1]) & (N[:, 2] > -0.35) & (C[:, 2] > 0.004)
    # the outermost surface only: the highest faces of each 6 mm cell, and everything steep (the folded edges)
    cell = np.floor(C[:, :2] / 0.006).astype(np.int64)
    key = cell[:, 0] * 100003 + cell[:, 1]
    uk, inv = np.unique(key[k], return_inverse=True)
    top = np.full(len(uk), -1.0, np.float32)
    np.maximum.at(top, inv, C[k, 2])
    near = C[k, 2] > top[inv] - 0.0030
    I = np.nonzero(k)[0][near]
    r = np.random.RandomState(seed)
    pick = r.choice(I, n, p=A[I] / A[I].sum())
    root = C[pick] + r.normal(0, 0.0016, (n, 3)) * (1 - np.abs(N[pick]) * 0.9)
    nn = N[pick]
    t = r.normal(size=(n, 3))
    t -= (t * nn).sum(1, keepdims=True) * nn
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    t2 = np.cross(nn, t)
    ln = r.gamma(3.0, 0.0011, (n, 1)) + 0.0012
    up = np.abs(r.normal(0.16, 0.20, (n, 1)))
    curl = r.normal(0, 0.5, (n, 1))
    pts = np.stack([root, root + (t + nn * up * 1.6) * ln * 0.34, root + (t * 0.95 + nn * up * 1.5 + t2 * curl * 0.5) * ln * 0.70,
                    root + (t * 0.85 + nn * up + t2 * curl) * ln], 1).astype(np.float32)
    cu = bpy.data.hair_curves.new("wool_fibres")
    cu.add_curves([4] * n)
    cu.attributes["position"].data.foreach_set("vector", pts.reshape(-1))
    rad = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    rr = np.repeat(r.uniform(0.000022, 0.000040, n), 4) * np.tile([1.0, 0.95, 0.8, 0.4], n)
    rad.data.foreach_set("value", rr.astype(np.float32))
    end = np.minimum(along[pick], CLOTH[1] - along[pick])
    red = np.max([np.abs(end - at) < half for at, half in mt.STRIPES], axis=0)
    cu.attributes.new("red", "FLOAT", "CURVE").data.foreach_set("value", red.astype(np.float32))
    cu.materials.append(mt.M["wool fibre"])
    o = _link(bpy.data.objects.new("wool_fibres", cu))
    OBJ["fibres"] = o
    return o


# ---------------------------------------------------------------- the phone

def _rounded(w, l, r, seg=8):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, l / 2 - r, 0), (-w / 2 + r, l / 2 - r, 90), (-w / 2 + r, -l / 2 + r, 180), (w / 2 - r, -l / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def phone(yaw):
    """The same generic slab as canyon_river's (its sizes): satin frame, black glass, the display a flat rectangle
    `screen_phone` in local XY facing +Z, no mark, no button that reads. Lies face up on the blanket."""
    P = PHONE
    root = _link(bpy.data.objects.new("phone", None))
    ring = _rounded(P["w"], P["l"], P["r"], seg=10)
    n = len(ring)
    verts = [(x, y, -P["d"] / 2) for x, y in ring] + [(x, y, P["d"] / 2) for x, y in ring]
    faces = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    body = mesh("phone_body", verts, faces, mt.M["phone body"])
    body.data.materials.append(mt.M["phone bezel"])
    body.data.polygons[1].material_index = 1
    b = body.modifiers.new("bevel", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = 0.0021, 5, "ANGLE", math.radians(50)
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    hw, hl = P["disp_w"] / 2, P["disp_l"] / 2
    scr = mesh("screen_phone", [(-hw, -hl, 0), (hw, -hl, 0), (hw, hl, 0), (-hw, hl, 0)], [(0, 1, 2, 3)], mt.M["phone screen"], smooth=False)
    scr.location = (0, 0, P["d"] / 2 + 0.0001)
    parts = [body, scr]
    for k, (sx, y, ln) in enumerate(((1, 0.022, 0.020), (-1, 0.030, 0.012), (-1, 0.047, 0.012))):
        parts.append(sk.box(f"phone_btn_{k}", (0.0016, ln, 0.0030), (sx * (P["w"] / 2 + 0.0004), y, 0.0), mt.M["phone body"], bevel=0.0006))
    li = bpy.data.lights.new("phone_light", "AREA")
    li.shape, li.size, li.size_y, li.energy = "RECTANGLE", P["disp_w"], P["disp_l"], 0.0
    lo = _link(bpy.data.objects.new("phone_light", li))
    lo.location, lo.rotation_euler = (0, 0, P["d"] / 2 + 0.0035), (math.pi, 0, 0)
    lo.visible_camera = lo.visible_glossy = lo.visible_transmission = False
    for o in parts + [lo]:
        o.parent = root
    at = blanket_world(*PHONE_LOCAL)
    rest = _top_z(at) + P["d"] - 0.0008                                        # it presses its weight into the nap
    if abs(rest - DISPLAY_Z) > 0.0008:
        raise ValueError(f"the phone's glass would lie at {rest:.4f} m, not DISPLAY_Z: set it, or the frame misses its mark")
    root.location = (at.x, at.y, DISPLAY_Z - P["d"] / 2 - 0.0001)
    root.rotation_euler = (0, 0, yaw)
    OBJ["phone"], OBJ["phone_light"], OBJ["screen"] = parts, lo, scr
    return root


def build(yaw):
    mt.build()
    shell()
    window()
    pipe()
    column()
    crate()
    blanket()
    phone(yaw)
    bx0, by, _ = BLANKET
    x, y, sx, sy, *_ = CRATE
    grit([(bx0 - 0.37, bx0 + 0.39, by - 0.27, by + 0.29), (x - 0.27, x + 0.27, y - 0.27, y + 0.27)])
    return OBJ
