"""Geometry and lights for the map table (see map_table.py for the brief, the dials and the cameras).

World: metres, Z up, floor at z = 0. The table stands at the origin, its length along X; north is +Y. The map sheet
lies on a grey pinboard in the middle of the table, turned SHEET_TURN degrees, its top edge to the north (the map's
north). Sheet coordinates (lx, ly) are metres from the sheet's centre in its own plane; the brief's sheet fractions
(u from the left edge, v from the top edge) map to lx = (u - 0.5) * W, ly = (0.5 - v) * H.
"""
import math
import random

import bpy  # noqa: F401
import bmesh
from mathutils import Matrix, Vector

import setkit as sk
import map_table_mats as mt
import map_table_print as mp

TOP = 0.76                          # table top surface
TL, TW, TT = 2.4, 1.3, 0.045        # table length (x), depth (y), top thickness
BOARD = (1.23, 0.83, 0.010)         # the cork board under the map: a 1-2 cm margin round the sheet (see board())
SHEET_W, SHEET_H = 1.2, 0.8         # page_map
SHEET_C = (-0.05, 0.0)              # the sheet's centre on the table
SHEET_TURN = -3.5                   # degrees about Z (never square to the table or the lens)
PAPER_T = 0.00012                   # paper thickness
PAPER_BASE = TOP + BOARD[2] + 0.00004
PAPER_TOP = PAPER_BASE + PAPER_T    # the paper's top face where it lies flat (at the pins)
FOLDS_X = (-0.4, -0.2, 0.0, 0.2, 0.4)   # the map was folded accordion-wise in six 20 cm panels along its length ...
FOLDS_Y = (0.0,)                    # ... and once across
PINS = {"utah": (0.62, 0.62), "oregon": (0.18, 0.30)}   # sheet fractions (u from left, v from top), from the brief
PIN_LEAN = 4.0                      # degrees: each pin leans toward the other, pulled by the string
SHAFT_R, HEAD_R, HEAD_H = 0.00035, 0.005, 0.0155         # pin shaft radius, head radius (a 10 mm round-head map
                                                         # tack), head centre above paper
PAPER_RGB = (0.78, 0.71, 0.56)      # cream map paper gone a little yellow; most of it is under ink
STRING_RGB = (0.90, 0.86, 0.76)     # two plies of undyed cotton ...
STRING_RED = (0.56, 0.018, 0.022)   # ... and one dyed red
GLOW = 2.1                          # the span's emission: low enough that AgX keeps it deep orange, not peach
STRING_H = 0.006                    # the taut span's axis above the paper
STRING_PITCH = 0.0026               # 3-ply twist length
PLY_OFF, PLY_R = 0.00022, 0.00024   # ply centre offset and ply radius: a thread 0.92 mm across
THREAD_R = PLY_OFF + PLY_R
THREAD_D = 2 * THREAD_R
WRAP_R = SHAFT_R + THREAD_R         # one tight turn hugging the shaft
WRAP_PITCH = 0.0012                 # its turn drops 1.2 mm
WRAP_FACE = 115.0                   # degrees round the shaft (from where the span leaves it, in the winding's sense)
                                    # of the half hitch's crossing
LAMP_BASE = (1.02, 0.50)            # the task lamp at the table's north-east corner, out of both frames
LAMP_HEAD = (0.93, 0.425, TOP + 0.47)
LAMP_AIM = (-0.30, -0.14, TOP)      # beyond the sheet's centre: the cone's middle reaches the far (south-west) part,
                                    # its soft edge falls on the near corner, so the pool is even across the sheet
WINDOW = dict(x=-2.2, y0=0.55, y1=1.55, z0=1.10, z1=2.15)    # sill above string_low's frame

OBJ = {}
M = {}


# ---------------------------------------------------------------- helpers

def sheet_to_world(lx, ly, dz=0.0):
    c, s = math.cos(math.radians(SHEET_TURN)), math.sin(math.radians(SHEET_TURN))
    return Vector((SHEET_C[0] + c * lx - s * ly, SHEET_C[1] + s * lx + c * ly, PAPER_TOP + dz))


def frac_to_sheet(u, v):
    return ((u - 0.5) * SHEET_W, (0.5 - v) * SHEET_H)


def mesh_obj(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def bevelled(ob, width, segs=3, angle=40):
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = width, segs, "ANGLE"
    bv.angle_limit = math.radians(angle)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def add_box(bm, size, loc):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)))


def aim_rot(frm, to, up="Y"):
    return (Vector(to) - Vector(frm)).to_track_quat("-Z", up).to_euler()


def tube(name, a, b, r, m, verts=16):
    """A cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    ob = sk.cyl(name, r, (b - a).length, tuple((a + b) / 2), m, verts=verts)
    ob.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return ob


def materials():
    if M:
        return M
    holes = [frac_to_sheet(*uv) for uv in PINS.values()]
    M.update(
        wood=mt.worn_wood("table wood", TW / 4, -TW / 2, rings=((0.86, 0.36, 0.041), (-0.88, -0.44, 0.039)),
                          front_y=-TW / 2, light=(0.235, 0.110, 0.048), dark=(0.066, 0.026, 0.011), ring_contrast=0.6),
        leg=mt.worn_wood("table leg wood", 0.08, -0.04, rough=0.55, light=(0.16, 0.070, 0.030), dark=(0.05, 0.020, 0.009)),
        floor=mt.matte("floor", (0.075, 0.034, 0.018), 0.65),
        wall=mt.plaster("wall plaster"),
        frame=mt.enamel("window frame paint", (0.30, 0.26, 0.19), 0.5),
        slat=mt.matte("blind slats", (0.42, 0.30, 0.16), 0.6),
        night=mt.glow("night outside", mt.NIGHT, 0.32),
        paper=mt.map_paper("map paper", SHEET_W, SHEET_H, FOLDS_X, FOLDS_Y, holes, rgb=PAPER_RGB,
                           prints=[mp.image(f"map print {k}", a) for k, a in zip("AB", mp.fields(SHEET_W, SHEET_H, {k: frac_to_sheet(*uv) for k, uv in PINS.items()}))]),
        board=mt.pinboard("pinboard"),
        steel=mt.brass("pin brass shaft", rough=0.2),
        head=mt.brass("pin brass head"),
        spool=mt.pale_wood("spool wood"),
        lamp_out=mt.enamel("lamp enamel", (0.012, 0.085, 0.050), 0.32),
        lamp_in=mt.enamel("lamp reflector", (0.74, 0.68, 0.55), 0.28),
        lamp_metal=mt.brass("lamp joints"),
        bulb=mt.glow("lamp bulb", mt.LAMP, 30.0),
        pencil=mt.lacquer("pencil lacquer", (0.42, 0.016, 0.022)),
        pencil_wood=mt.pale_wood("pencil wood", (0.42, 0.32, 0.21), 0.7),
        graphite=mt.steel("graphite", (0.06, 0.06, 0.065), 0.45),
        flag=mt.matte("black flag", (0.01, 0.01, 0.01), 0.9),
    )
    return M


# ---------------------------------------------------------------- the room and the table

def table():
    """A heavy old table: four boards along X with hairline joints and rounded arrises, an apron, square legs."""
    m = materials()
    bm = bmesh.new()
    gap = 0.0012
    pw = TW / 4
    for i in range(4):
        y = -TW / 2 + pw * (i + 0.5)
        joint = (-0.52, 0.61, -0.71, 0.44)[i]
        for x0, x1 in ((-TL / 2, joint - gap / 2), (joint + gap / 2, TL / 2)):
            add_box(bm, (x1 - x0, pw - gap, TT), ((x0 + x1) / 2, y, 0.0))
    top = bevelled(mesh_obj("table_top", bm, m["wood"]), 0.0028, 3)
    top.location = (0.0, 0.0, TOP - TT / 2)
    bm = bmesh.new()
    ins, ah, at = 0.08, 0.1, 0.024
    add_box(bm, (TL - 2 * ins, at, ah), (0.0, -TW / 2 + ins, -ah / 2))
    add_box(bm, (TL - 2 * ins, at, ah), (0.0, TW / 2 - ins, -ah / 2))
    add_box(bm, (at, TW - 2 * ins, ah), (-TL / 2 + ins, 0.0, -ah / 2))
    add_box(bm, (at, TW - 2 * ins, ah), (TL / 2 - ins, 0.0, -ah / 2))
    lw = 0.085
    for sx in (-1, 1):
        for sy in (-1, 1):
            add_box(bm, (lw, lw, TOP - TT), (sx * (TL / 2 - ins), sy * (TW / 2 - ins), -(TOP - TT) / 2))
    frame = bevelled(mesh_obj("table_frame", bm, m["leg"]), 0.003, 2)
    frame.location = (0.0, 0.0, TOP - TT)
    sk.box("floor", (9.0, 9.0, 0.02), (0.0, 0.0, -0.01), m["floor"])
    OBJ["table_top"] = top
    return top


def room():
    """Old dark plaster walls round the table (west, north, east, south) up to 2.8 m, so every camera has a far plane
    falling off into deep shadow rather than a void; in the west wall, beyond the Oregon pin as string_low sees it,
    a window with a slatted blind and the cold night behind it (a soft, faint glow, out of focus in that frame)."""
    m = materials()
    H = 2.8
    W = WINDOW
    bm = bmesh.new()
    t = 0.1
    # west wall, in four pieces round the opening
    xw = W["x"] - t / 2
    for (y0, y1, z0, z1) in ((-2.0, W["y0"], 0.0, H), (W["y1"], 1.6, 0.0, H), (W["y0"], W["y1"], 0.0, W["z0"]),
                             (W["y0"], W["y1"], W["z1"], H)):
        add_box(bm, (t, y1 - y0, z1 - z0), (xw, (y0 + y1) / 2, (z0 + z1) / 2))
    add_box(bm, (4.5, t, H), (0.0, 1.6 + t / 2, H / 2))           # north
    add_box(bm, (t, 3.7, H), (2.2 + t / 2, -0.2, H / 2))           # east
    add_box(bm, (4.5, t, H), (0.0, -2.0 - t / 2, H / 2))          # south
    walls = mesh_obj("room_walls", bm, m["wall"], smooth=False)
    # the window: a painted frame and sill, the blind's slats tilted half open, the night beyond
    bm = bmesh.new()
    fw, fd = 0.05, 0.12
    xi = W["x"] + 0.01
    add_box(bm, (fd, fw, W["z1"] - W["z0"]), (xi - fd / 2 + 0.02, W["y0"] + fw / 2, (W["z0"] + W["z1"]) / 2))
    add_box(bm, (fd, fw, W["z1"] - W["z0"]), (xi - fd / 2 + 0.02, W["y1"] - fw / 2, (W["z0"] + W["z1"]) / 2))
    add_box(bm, (fd, W["y1"] - W["y0"], fw), (xi - fd / 2 + 0.02, (W["y0"] + W["y1"]) / 2, W["z1"] - fw / 2))
    add_box(bm, (fd + 0.06, W["y1"] - W["y0"] + 0.12, 0.03), (xi - fd / 2 + 0.05, (W["y0"] + W["y1"]) / 2, W["z0"] - 0.015))
    add_box(bm, (0.03, 0.03, W["z1"] - W["z0"] - 2 * fw), (xi - 0.06, (W["y0"] + W["y1"]) / 2, (W["z0"] + W["z1"]) / 2))
    bevelled(mesh_obj("window_frame", bm, m["frame"]), 0.003, 2)
    bm = bmesh.new()
    n = 30
    for i in range(n):
        z = W["z0"] + fw + (i + 0.5) * (W["z1"] - W["z0"] - 2 * fw) / n
        sl = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((xi - 0.03, (W["y0"] + W["y1"]) / 2, z))
                                   @ Matrix.Rotation(math.radians(-38.0), 4, "Y")
                                   @ Matrix.Diagonal((0.048, W["y1"] - W["y0"] - 2 * fw - 0.01, 0.0012, 1)))
    mesh_obj("window_blind", bm, m["slat"])
    night = sk.box("window_night", (0.02, W["y1"] - W["y0"] + 0.4, W["z1"] - W["z0"] + 0.4),
                   (W["x"] - 0.35, (W["y0"] + W["y1"]) / 2, (W["z0"] + W["z1"]) / 2), m["night"])
    night.visible_shadow = False
    li = sk.area_light("window_light", (W["x"] - 0.2, (W["y0"] + W["y1"]) / 2, (W["z0"] + W["z1"]) / 2),
                       (W["y1"] - W["y0"], W["z1"] - W["z0"]), 9.0, mt.NIGHT, spread_deg=120)
    li.rotation_euler = (0.0, math.radians(-90.0), 0.0)     # local -Z (its emitting side) turned to +X, into the room
    li.data.shape = "RECTANGLE"
    li.data.size, li.data.size_y = W["z1"] - W["z0"], W["y1"] - W["y0"]
    li.visible_camera = False
    li.visible_glossy = False
    OBJ.update(walls=walls, night=night, window_light=li)
    return walls


# ---------------------------------------------------------------- the sheet and the board

def board():
    """A cork board under the sheet, only 1.5 cm bigger all round and turned half a degree further than the paper,
    so its margin runs from about 1 to 2 cm: a sliver of brown cork, never a mount, a frame or a bezel."""
    m = materials()
    ob = sk.box("pinboard", BOARD, (SHEET_C[0] + 0.002, SHEET_C[1] - 0.001, TOP + BOARD[2] / 2), m["board"],
                bevel=0.0018, rot=(0.0, 0.0, math.radians(SHEET_TURN - 0.5)))
    OBJ["board"] = ob
    return ob


def _smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def paper_lift(lx, ly):
    """How far the unfolded paper stands off the board at (lx, ly): a flat accordion of six 20 cm panels along the
    length (mountain folds at x = 0 and +-0.4, valleys at +-0.2, the free ends down), the cross fold a soft ridge, a
    slow bow in the panels, the north-west corner curling up, and the paper held flat round each pin. Never below
    the board."""
    s = ((lx + 0.2) / 0.2) % 2.0
    z = 0.0013 * min(s, 2.0 - s)
    z += 0.0009 * max(0.0, 1.0 - abs(ly) / (SHEET_H / 2))
    # each crease keeps a sharp memory of the fold: a narrow ridge on the mountain folds (x = 0, +-0.4; y = 0) and a
    # narrow V on the valleys (x = +-0.2), so raking light finds them
    z += 0.0011 * sum(math.exp(-abs(lx - f) / 0.008) for f in (-0.4, 0.0, 0.4))
    z += 0.0009 * math.exp(-abs(ly) / 0.009)
    z += 0.0008 * min(1.0 - math.exp(-abs(lx - 0.2) / 0.008), 1.0 - math.exp(-abs(lx + 0.2) / 0.008))
    z += 0.00035 * math.sin(lx * 9.0 + 1.3) * math.sin(ly * 11.0 + 0.4) + 0.00025 * math.sin(lx * 23.0 - ly * 17.0)
    c = max(0.0, 1.0 - ((lx + SHEET_W / 2) + (SHEET_H / 2 - ly)) / 0.14)
    z += 0.009 * c ** 2.2
    c = max(0.0, 1.0 - ((SHEET_W / 2 - lx) + (ly + SHEET_H / 2)) / 0.08)
    z += 0.0018 * c ** 2.0
    for uv in PINS.values():
        px, py = frac_to_sheet(*uv)
        z *= _smooth(0.010, 0.055, math.hypot(lx - px, ly - py))
    return max(0.0, z)


def sheet():
    """page_map: the blank map sheet, 1.2 x 0.8 m, modelled in its own XY plane (x across, y north, origin at its
    centre), its base resting on the board and its folds standing off it by a millimetre or two; 0.12 mm thick."""
    m = materials()
    nx, ny = 300, 200
    verts, faces = [], []
    for j in range(ny + 1):
        ly = -SHEET_H / 2 + SHEET_H * j / ny
        for i in range(nx + 1):
            lx = -SHEET_W / 2 + SHEET_W * i / nx
            verts.append((lx, ly, paper_lift(lx, ly)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("page_map")
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("page_map", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m["paper"])
    ob.location = (SHEET_C[0], SHEET_C[1], PAPER_BASE)
    ob.rotation_euler = (0.0, 0.0, math.radians(SHEET_TURN))
    so = ob.modifiers.new("thickness", "SOLIDIFY")
    so.thickness, so.offset = PAPER_T, 1.0
    ob.pass_index = 1
    OBJ["page_map"] = ob
    return ob


# ---------------------------------------------------------------- the pins

def pin_axes():
    """Each pin: its point on the paper and its axis (leaning toward the other pin)."""
    pts = {k: sheet_to_world(*frac_to_sheet(*uv)) for k, uv in PINS.items()}
    out = {}
    for k, other in (("utah", "oregon"), ("oregon", "utah")):
        g = (pts[other] - pts[k])
        g.z = 0.0
        g.normalize()
        axis = (Vector((0, 0, 1)) + g * math.tan(math.radians(PIN_LEAN))).normalized()
        out[k] = (pts[k], axis)
    return out


def shaft_at(base, axis, h):
    """The point on a pin's axis at height h above the paper."""
    return base + axis * (h / axis.z)


def pin(name, base, axis, m):
    sh = tube(f"{name}_shaft", base - axis * 0.007, base + axis * (HEAD_H / axis.z), SHAFT_R, m["steel"], verts=16)
    hd = sk.sphere(f"{name}_head", HEAD_R, tuple(shaft_at(base, axis, HEAD_H)), m["head"], segs=40)
    hd.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    hd.scale = (1.0, 1.0, 0.96)
    return [sh, hd]


def pins():
    m = materials()
    obs = []
    for k, (base, axis) in pin_axes().items():
        obs += pin(f"pin_{k}", base, axis, m)
    return obs


# ---------------------------------------------------------------- the string

def _bezier(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(p0 * (1 - t) ** 3 + p1 * 3 * (1 - t) ** 2 * t + p2 * 3 * (1 - t) * t ** 2 + p3 * t ** 3)
    return out


def _smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _wrap(base, axis, th, sense, tail_deg, tail_len=0.012, face=WRAP_FACE, tag=None):
    """The thread's end at one pin, outward from the span: one tight turn hugging the shaft (dropping WRAP_PITCH), a
    little more below it to reach the front, then a single half hitch: the end rides back up diagonally over the
    turn, a thread's width out, where it locks. With tag (metres) the end is trimmed there: a short frayed tag end
    standing out of the hitch, drooping a little. Without it the end peels off down onto the paper, where it lies
    flat for about `tail_len` toward the direction `tail_deg` (degrees in the plane, measured like th).
    th is the angle round the shaft where the span leaves it; sense +1 winds anticlockwise (seen from above).
    Returns the points, outward from the span."""
    H, p, d = STRING_H, WRAP_PITCH, THREAD_D

    def at(alpha, h, r):
        a = th + sense * math.radians(alpha)
        return shaft_at(base, axis, h) + Vector((math.cos(a), math.sin(a), 0.0)) * r

    pts = []
    a_b = 360.0 + face - 55.0                 # the turn and the short stacked part below it
    n = int(a_b / 4.0)
    for i in range(n + 1):
        al = a_b * i / n
        pts.append(at(al, H - p * al / 360.0, WRAP_R))
    h0 = H - p * a_b / 360.0
    h1 = H - p * (face + 55.0) / 360.0        # the turn's height where the rider ends, just outside it
    n = 28
    for i in range(1, n + 1):
        t = i / n
        al = a_b + 110.0 * t
        r = WRAP_R + d * _smoothstep(t / 0.5)
        pts.append(at(al, h0 + (h1 - h0) * _smoothstep(t * 0.8 + 0.1), r))
    end_dir = Vector((math.cos(math.radians(tail_deg)), math.sin(math.radians(tail_deg)), 0.0))
    start = pts[-1]
    t_out = (pts[-1] - pts[-2]).normalized()
    rz = PAPER_TOP + THREAD_R
    foot = Vector((base.x, base.y, 0.0))
    radial = Vector((start.x - foot.x, start.y - foot.y, 0.0)).normalized()
    if tag:
        # the trimmed tag: out of the hitch partly along it, mostly outward, drooping about 1 mm over its length
        dirn = (Vector((t_out.x, t_out.y, 0.0)).normalized() * 0.55 + radial * 0.8 + end_dir * 0.25).normalized()
        end = start + dirn * tag - Vector((0.0, 0.0, 0.0011))
        tg = _bezier(start, start + t_out * 0.0010, end - dirn * 0.0018 + Vector((0.0, 0.0, 0.0004)), end, 24)
        for q in tg:
            q.z = max(q.z, rz)
        return pts + tg[1:]
    # peel off: out and down to the paper, then flat along it
    touch = foot + (radial * 0.4 + end_dir * 0.6).normalized() * 0.0045
    touch.z = rz
    tip = foot + end_dir * tail_len + Vector((-end_dir.y, end_dir.x, 0.0)) * 0.0015 * sense
    tip.z = rz + 0.00012
    inward = Vector((foot.x - touch.x, foot.y - touch.y, 0.0)).normalized()
    drop = _bezier(start, start + t_out * 0.0016 + radial * 0.0008, touch + inward * 0.0012
                   + Vector((0.0, 0.0, 0.0018)), touch, 40)
    lay = _bezier(touch, touch + (touch - drop[-2]).normalized() * 0.003, tip - end_dir * 0.003, tip, 40)
    for q in drop[1:] + lay[1:]:
        q.z = max(q.z, rz)
    return pts + drop[1:] + lay[1:]


def string_path():
    """The whole thread as one polyline: Utah's loose end lying on the paper, its half hitch and one tight turn
    round the Utah shaft, the taut span (tangent to both shafts, on their north side), the turn and half hitch round
    the Oregon shaft, and its loose end. Returns (points, (index of the span's Utah end, index of its Oregon end),
    (span start, span end))."""
    ax = pin_axes()
    bu, au = ax["utah"]
    bo, ao = ax["oregon"]
    g = bo - bu
    g.z = 0.0
    g.normalize()
    th = math.atan2(-g.x, g.y)                  # the point on the shaft where a tangent runs along g (north side)
    gdeg = math.degrees(math.atan2(g.y, g.x))
    # Utah: wound clockwise outward from the span. string_low sees this shaft from about 245 degrees round from
    # where the span leaves it (clockwise 115), so the hitch crosses at the back (295) and its trimmed tag points
    # behind and to the right: from the lens only the neat turn shows in front. Both ends are cut to a 5 mm tag:
    # any end long enough to reach the paper from the hitch stood beside the shaft at string_low's height as a
    # second leg (an A-frame strut), however it was laid (tested in two previews)
    wu = _wrap(bu, au, th, -1, gdeg - 55.0, face=295.0, tag=0.005)
    # Oregon: anticlockwise; its tag points west, beyond the pin
    wo = _wrap(bo, ao, th, +1, gdeg + 40.0, tag=0.005)
    a, b = wu[0], wo[0]
    n = int((b - a).length / 0.00022)
    span = [a + (b - a) * (i / n) for i in range(1, n)]
    pts = wu[::-1] + span + wo
    i0 = len(wu) - 1
    return pts, (i0, i0 + len(span) + 1), (a, b)


def _resample(pts, step):
    out = [pts[0]]
    acc = 0.0
    for p, q in zip(pts, pts[1:]):
        d = (q - p).length
        if d == 0:
            continue
        acc += d
        while acc >= step:
            acc -= step
            out.append(q - (q - p) * (acc / d))
    if (out[-1] - pts[-1]).length > step * 0.3:
        out.append(pts[-1])
    return out


def arc_lengths(pts):
    out = [0.0]
    for p, q in zip(pts, pts[1:]):
        out.append(out[-1] + (q - p).length)
    return out


def ply_mesh(name, pts, m, seed=1, fray=(True, True), ring=8, span_s=None, m_span=None, m_red=None, m_red_span=None):
    """Three twisted plies along a polyline (parallel-transport frames), each a tube with UVs (u: metres along the
    thread, v: round the ply) for the fibre texture; the plies open out and thin at a cut end. With span_s=(s0, s1)
    (metres along the thread) the faces of that stretch take a second material slot, m_span (the dial's). With m_red one
    ply of the three is dyed (slots 2 and 3: its ends and its span)."""
    pts = _resample(pts, 0.00022)
    n = len(pts)
    tang = [(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = [(ref - tang[0] * ref.dot(tang[0])).normalized()]
    for i in range(1, n):
        v = nrm[-1] - tang[i] * nrm[-1].dot(tang[i])
        nrm.append(v.normalized() if v.length > 1e-9 else nrm[-1])
    s_acc = [0.0]
    for i in range(1, n):
        s_acc.append(s_acc[-1] + (pts[i] - pts[i - 1]).length)
    total = s_acc[-1]
    rnd = random.Random(seed)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    for k in range(3):
        rings = []
        for i in range(n):
            s = s_acc[i]
            t, nn = tang[i], nrm[i]
            bn = t.cross(nn)
            phi = 2 * math.pi * s / STRING_PITCH + 2 * math.pi * k / 3
            near_end = min(s if fray[0] else 1.0, (total - s) if fray[1] else 1.0)
            open_ = 1.0 + 0.9 * max(0.0, 1.0 - near_end / 0.004) ** 2
            thin = 1.0 - 0.45 * max(0.0, 1.0 - near_end / 0.0025)
            centre = pts[i] + (nn * math.cos(phi) + bn * math.sin(phi)) * PLY_OFF * open_
            r = PLY_R * thin * (1.0 + 0.04 * math.sin(s * 900.0 + k * 2.0 + rnd.random() * 0.2))
            rings.append([bm.verts.new(centre + (nn * math.cos(2 * math.pi * j / ring) + bn * math.sin(2 * math.pi * j / ring)) * r)
                          for j in range(ring)])
        for i in range(n - 1):
            mid = 0.5 * (s_acc[i] + s_acc[i + 1])
            idx = 1 if span_s is not None and span_s[0] <= mid <= span_s[1] else 0
            for j in range(ring):
                j2 = (j + 1) % ring
                f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                f.material_index = idx + (2 if k == 0 and m_red is not None else 0)
                for loop, (uu, vv) in zip(f.loops, ((s_acc[i], j / ring), (s_acc[i], (j + 1) / ring),
                                                    (s_acc[i + 1], (j + 1) / ring), (s_acc[i + 1], j / ring))):
                    loop[uvl].uv = (uu, vv)
        for cap in (rings[0], rings[-1][::-1]):
            bm.faces.new(cap).material_index = 2 if k == 0 and m_red is not None else 0
    ob = mesh_obj(name, bm, m)
    if span_s is not None or m_red is not None:
        ob.data.materials.append(m_span or m)
    if m_red is not None:
        ob.data.materials.append(m_red)
        ob.data.materials.append(m_red_span or m_red)
    return ob


def fuzz(name, pts, m, count, seed=7):
    """Loose fibres standing off the thread (they catch the light against the dark): short thin curves."""
    pts = _resample(pts, 0.0005)
    rnd = random.Random(seed)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = 0.000009, 0
    n = len(pts)
    for _ in range(count):
        i = rnd.randrange(1, n - 1)
        t = (pts[i + 1] - pts[i - 1]).normalized()
        a = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        radial = (a - t * a.dot(t)).normalized()
        root = pts[i] + radial * (PLY_OFF + PLY_R * 0.8)
        ln = rnd.uniform(0.0002, 0.0009)
        d = (radial * rnd.uniform(0.5, 1.0) + t * rnd.uniform(-0.9, 0.9)).normalized()
        bend = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * 0.25
        sp = cu.splines.new("POLY")
        sp.points.add(2)
        for p, co in zip(sp.points, (root - d * 0.0001, root + d * ln * 0.5 + bend * ln * 0.2, root + (d + bend).normalized() * ln)):
            p.co = (*co, 1.0)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def string(state):
    """The thread between the pins. state 'cold': red-and-white twist (one dyed ply of three), unlit. 'amber': the taut
    span alone (never the turns, hitches or tails) glows the film's reserved orange, and a thin line light just under
    the span lays that glow on the paper beneath it (the thread's own light, sampled cheaply)."""
    pts, (i0, i1), (a, b) = string_path()
    sl = arc_lengths(pts)
    span_s = (sl[i0], sl[i1])
    M["string_cold"] = mt.cotton("cotton string cold", rgb=STRING_RGB)
    M["string_amber"] = mt.cotton("cotton string amber", rgb=STRING_RGB, glow=GLOW, span=span_s)
    M["red_cold"] = mt.cotton("cotton string red", rgb=STRING_RED)
    M["red_amber"] = mt.cotton("cotton string red amber", rgb=STRING_RED, glow=GLOW * 0.62, span=span_s)
    M["fuzz_amber"] = mt.cotton("cotton fuzz amber", rgb=STRING_RGB, glow=GLOW * 0.4)
    M["fuzz_cold"] = M["string_cold"]
    M["string"] = M["string_" + state]
    thread = ply_mesh("map_string", pts, M["string_cold"], fray=(True, True), span_s=span_s, m_span=M["string"],
                      m_red=M["red_cold"], m_red_span=M["red_" + state])
    fz_span = fuzz("map_string_fuzz", pts[i0:i1 + 1], M["fuzz_" + state], 1500)
    fz_ends = [fuzz("map_string_fuzz_utah", pts[:i0 + 1], M["string_cold"], 70, seed=11),
               fuzz("map_string_fuzz_oregon", pts[i1:], M["string_cold"], 60, seed=13)]
    mid = (a + b) / 2
    ln = (b - a).length
    li = sk.area_light("string_line_light", tuple(mid - Vector((0, 0, THREAD_R + 0.0004))), (ln * 0.97, 0.0009), 0.030,
                       mt.AMBER, spread_deg=120)
    li.rotation_euler = (0.0, 0.0, math.atan2((b - a).y, (b - a).x))
    li.visible_camera = False
    li.visible_glossy = False
    li.visible_volume_scatter = False
    li.data.shadow_soft_size = 0.0
    li.hide_render = state != "amber"
    OBJ.update(string=thread, fuzz=fz_span, fuzz_ends=fz_ends, line_light=li, span=(a, b), span_s=span_s,
               string_state=state)
    return [thread, fz_span] + fz_ends


def set_string(state):
    """Turn the dial on a built set: the span's material, its fibres' and the amber line light, nothing else (so a
    cold and an amber frame of one camera register to the pixel)."""
    M["string"] = M["string_" + state]
    OBJ["string"].data.materials[1] = M["string"]
    OBJ["string"].data.materials[3] = M["red_" + state]
    fz = OBJ["fuzz"]
    fz.data.materials.clear()
    fz.data.materials.append(M["fuzz_" + state])
    OBJ["line_light"].hide_render = state != "amber"
    OBJ["string_state"] = state


# ---------------------------------------------------------------- the lamp

LAMP_MARKS = {
    # the sheet: low at the table's north-east corner, the head 55 cm up and about 40 cm out from the sheet's
    # north-east corner, pointed down across the sheet toward its south-west part. A raking key: the pool is
    # brightest at the north-east corner and falls off about two stops to the south-west one, the accordion folds
    # take it (mountain folds a lit edge, valleys a soft shadow), and it spills onto the wood and the dressing past
    # the sheet's east edge
    "sheet": dict(base=(0.99, 0.50), head=(0.86, 0.60, TOP + 0.55), aim=(-0.14, -0.09, TOP), energy=125.0, cone=90.0,
                  blend=1.0, glow=3.0, rim=3.0),
    # string_low: moved for the set-up (a cheat between cuts) to the table's south edge, south of the span and to
    # the left of the lens, its head 24 cm up: a raking key about 25 degrees above the paper and square to the
    # thread, so the raised thread and the pin heads take it on their sides while the paper's tooth and folds show;
    # the thread throws a fine shadow about 1 cm north of it and the Utah pin's shadow ends inside the frame. A
    # black flag below the shade's lip (a horizontal card, out of frame) cuts the light steeper than about 33
    # degrees, so the paper within about 39 cm of the lamp (the foreground nearest the lens) falls off into shadow
    # while the pins and the thread stay lit; the window-side wash (rim) is up for this set-up
    # in colour: the foreground the flag shades is lit blue by the window (room_bounce, room_rim), so the frame holds
    # the lamp's gold and the night's blue
    "string_low": dict(base=(-0.16, -0.555), head=(-0.06, -0.50, TOP + 0.24), aim=(-0.07, 0.0, TOP), energy=40.0,
                       cone=78.0, blend=0.6, glow=0.4, rim=46.0, bounce=24.0, soft=0.018,
                       flag=dict(drop=0.125, near=0.10, far=0.192, width=0.30, az=64.0)),
}


def lamp(mark="sheet"):
    """The one practical: a plain task lamp (heavy round base, two arms, a conical shade with a pale reflector and
    an LED bulb) standing at a mark on the table (LAMP_MARKS), out of frame in every camera; its spot is the key and
    its shade defines the cone. Rebuilt at another mark for each camera by the render hook (map_table.install_hook)."""
    for ob in OBJ.get("lamp_all", []):
        bpy.data.objects.remove(ob)
    mk = LAMP_MARKS[mark]
    m = materials()
    bx, by = mk["base"]
    head = Vector(mk["head"])
    aim = Vector(mk["aim"])
    axis = (aim - head).normalized()
    obs = []
    base = sk.cyl("lamp_base", 0.085, 0.024, (bx, by, TOP + 0.012), m["lamp_out"], verts=48)
    bevelled(base, 0.004, 3, 30)
    obs.append(base)
    j1 = Vector((bx, by, TOP + 0.04))
    pivot = head - axis * 0.045 + Vector((0, 0, 0.035))
    j2 = (j1 + pivot) / 2 + Vector((0.0, 0.0, 0.16)) + (Vector((bx, by, 0)) - Vector((head.x, head.y, 0))) * 0.6
    obs.append(tube("lamp_arm_lo", j1, j2, 0.0065, m["lamp_out"]))
    obs.append(tube("lamp_arm_hi", j2, pivot, 0.0058, m["lamp_out"]))
    obs.append(sk.sphere("lamp_knuckle", 0.012, tuple(j2), m["lamp_metal"], segs=24))
    obs.append(sk.sphere("lamp_pivot", 0.011, tuple(pivot), m["lamp_metal"], segs=24))
    obs.append(sk.cyl("lamp_foot", 0.014, 0.022, tuple(j1), m["lamp_metal"]))
    # the shade: a cone shell, mouth 72 mm radius, 120 mm long, open at the front
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.072, radius2=0.03, depth=0.12)
    shade = mesh_obj("lamp_shade", bm, m["lamp_out"])
    shade.data.materials.append(m["lamp_in"])
    so = shade.modifiers.new("shell", "SOLIDIFY")
    so.thickness, so.offset, so.material_offset = 0.0012, -1.0, 1   # grows inward: the new inner faces are the reflector
    shade.modifiers.new("wn", "WEIGHTED_NORMAL")
    # the cone's wide end is at local -Z: point local -Z along the axis
    shade.matrix_world = Matrix.Translation(head) @ axis.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    obs.append(shade)
    back = head - axis * 0.06
    cap = sk.cyl("lamp_cap", 0.031, 0.02, tuple(back - axis * 0.004), m["lamp_out"])
    cap.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    obs.append(cap)
    bulb_at = head - axis * 0.035
    bulb = sk.sphere("lamp_bulb", 0.02, tuple(bulb_at), m["bulb"], segs=24)
    bulb.visible_shadow = False
    bulb.visible_diffuse = False
    obs.append(bulb)
    li = bpy.data.lights.new("lamp_spot", "SPOT")
    li.energy, li.color = mk["energy"], mt.LAMP
    li.spot_size, li.spot_blend = math.radians(mk["cone"]), mk["blend"]
    li.shadow_soft_size = mk.get("soft", 0.016)          # a smaller bulb gives the flag a harder cut
    spot = bpy.data.objects.new("lamp_spot", li)
    bpy.context.scene.collection.objects.link(spot)
    spot.matrix_world = Matrix.Translation(bulb_at + axis * 0.004) @ axis.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    pl = bpy.data.lights.new("lamp_glow", "POINT")
    pl.energy, pl.color, pl.shadow_soft_size = mk.get("glow", 0.6), mt.LAMP, 0.01
    gl = bpy.data.objects.new("lamp_glow", pl)
    bpy.context.scene.collection.objects.link(gl)
    gl.location = bulb_at + axis * 0.01
    fl = mk.get("flag")
    if fl:
        # a black card on its own stand (out of frame): horizontal, `drop` below the bulb, from `near` to `far` out
        # along the azimuth `az`; with the shade's lower lip it stops every ray steeper than atan(drop / far)
        az = math.radians(fl["az"])
        d_h = Vector((math.cos(az), math.sin(az), 0.0))
        c = bulb_at + d_h * ((fl["near"] + fl["far"]) / 2) - Vector((0.0, 0.0, fl["drop"]))
        card = sk.box("lamp_flag", (fl["far"] - fl["near"], fl["width"], 0.002), tuple(c), m["flag"],
                      rot=(0.0, 0.0, az))
        obs.append(card)
    if OBJ.get("rim") is not None:
        OBJ["rim"].data.energy = mk.get("rim", 4.0)
    if OBJ.get("bounce") is not None:
        OBJ["bounce"].data.energy = mk.get("bounce", 9.0)
    OBJ.update(lamp=obs, lamp_spot=spot, lamp_glow=gl, lamp_bulb=bulb, lamp_all=obs + [spot, gl], lamp_mark=mark)
    bpy.context.view_layer.update()
    return obs


def room_bounce(power=9.0):
    """The night in the room: a broad, weak, blue panel high over the table that only diffuse rays see, so the table
    beyond the pool and the walls stay deep but readable blue shade."""
    li = sk.area_light("room_bounce", (0.1, 0.1, TOP + 1.7), (2.6, 1.8), power, mt.NIGHT, spread_deg=170)
    li.visible_camera = False
    li.visible_glossy = False
    li.visible_transmission = False
    li.visible_volume_scatter = False
    OBJ["bounce"] = li
    return li


def room_rim(power=4.0):
    """The window's blue light inside the room: a soft panel just inside the west window, turned toward the north
    wall and the table's far edge, so the room string_low sees beyond the paper (the far wall, the table's edge
    and the floor) grades to a deep but readable cold grey instead of black, falling off away from the window. Its
    power is set per camera by the lamp mark (strong for string_low, a whisper for the sheet). Not seen by the
    camera."""
    W = WINDOW
    at = (W["x"] + 0.15, (W["y0"] + W["y1"]) / 2 + 0.05, W["z0"] + 0.45)
    li = sk.area_light("room_rim", at, (0.9, 0.9), power, mt.NIGHT, spread_deg=160)
    li.rotation_euler = aim_rot(at, (-0.95, 1.55, 0.85))
    li.visible_camera = False
    li.visible_transmission = False
    OBJ["rim"] = li
    # a second lamp somewhere north-east in the room, never seen: a warm stain on the far wall and along the table's
    # far edge, so the dark over the map runs from blue at the window to gold at the right
    w = sk.area_light("room_glow", (-0.55, 1.35, 0.95), (0.35, 0.35), 3.2, mt.LAMP, spread_deg=150)
    w.rotation_euler = aim_rot((-0.55, 1.35, 0.95), (-1.35, 1.75, 1.15))
    w.visible_camera = False
    w.visible_transmission = False
    w.visible_volume_scatter = False
    OBJ["room_glow"] = w
    return li


# ---------------------------------------------------------------- dressing

def spool(x, y, turn):
    """A wooden spool of the same cotton string standing on the wood, its loose end trailing toward the sheet."""
    m = materials()
    obs = []
    for z in (0.0025, 0.0475):
        f = sk.cyl("spool_flange", 0.024, 0.005, (x, y, TOP + z), m["spool"], verts=48)
        bevelled(f, 0.0012, 2, 30)
        obs.append(f)
    wound = sk.cyl("spool_wound", 0.0195, 0.04, (x, y, TOP + 0.025), mt.wound("wound string", (0.80, 0.42, 0.36)), verts=64)
    obs.append(wound)
    hole = sk.cyl("spool_hole", 0.0042, 0.0505, (x, y, TOP + 0.025), mt.matte("spool hole", (0.01, 0.009, 0.008), 0.9))
    obs.append(hole)
    # the loose end: off the spool's side, down to the wood, a gentle curve toward the sheet
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    d = Vector((c, s, 0.0))
    side = Vector((-s, c, 0.0))
    rz = PLY_OFF + PLY_R
    p0 = Vector((x, y, TOP + 0.03)) + d * 0.0205
    p3 = Vector((x, y, TOP + rz)) + d * 0.075 + side * 0.022
    pts = _bezier(p0, p0 + d * 0.01 - Vector((0, 0, 0.02)), p3 - d * 0.03 - side * 0.02, p3, 120)
    pts = [Vector((p.x, p.y, max(p.z, TOP + rz))) for p in pts]
    obs.append(ply_mesh("spool_end", pts, M["string_cold"], seed=3, fray=(False, True), m_red=M["red_cold"]))   # never the signal
    return obs


def spare_pin(name, x, y, turn, roll=0.0):
    """A map pin lying on the wood: the head down, the shaft resting on its tip."""
    m = materials()
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    head = Vector((x, y, TOP + HEAD_R * 0.96))
    tip = head + Vector((c, s, 0.0)) * 0.0158
    tip.z = TOP + SHAFT_R * 0.6
    sh = tube(f"{name}_shaft", head, tip, SHAFT_R, m["steel"], verts=12)
    hd = sk.sphere(f"{name}_head", HEAD_R, tuple(head), m["head"], segs=32)
    return [sh, hd]


def pencil(x, y, turn, tilt=0.0):
    """A plain dark pencil, sharpened, lying on one of its flats (no marks, no maker). tilt (degrees) raises its
    point: its butt end rests on the wood and the body leans across the edge of the cork board."""
    m = materials()
    L, af = 0.148, 0.0036                  # body length, apothem (7.2 mm across flats)
    rc = af / math.cos(math.radians(30))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rc, radius2=rc, depth=L)
    body = mesh_obj("pencil_body", bm, m["pencil"], smooth=False)
    bevelled(body, 0.0004, 2, 30)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rc, radius2=0.0011, depth=0.019)
    cone = mesh_obj("pencil_cone", bm, m["pencil_wood"], smooth=True)
    tip = sk.cyl("pencil_lead", 0.0011, 0.004, (0, 0, 0), m["graphite"], r2=0.0002, verts=16)
    rot = Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(90 - tilt), 4, "Y")
    roll = Matrix.Rotation(math.radians(30), 4, "Z")      # a flat, not an edge, on the wood
    ta = math.radians(tilt)
    base = Vector((x, y, TOP + af / math.cos(ta) + (L / 2) * math.sin(ta)))
    body.matrix_world = Matrix.Translation(base) @ rot @ roll
    fwd = (rot @ Vector((0, 0, 1, 0))).to_3d()
    cone.matrix_world = Matrix.Translation(base + fwd * (L / 2 + 0.0095)) @ rot @ roll
    tip.matrix_world = Matrix.Translation(base + fwd * (L / 2 + 0.019 + 0.0015)) @ rot
    return [body, cone, tip]


PENCIL_C = (0.615, -0.115)          # the pencil's middle, on the wood east of the sheet


def _pencil_rest():
    return PENCIL_C


def _pencil_tilt(turn=196.0, L=0.148, af=0.0036):
    """The angle at which the pencil, its butt on the wood, rests on the cork board's raised east edge."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    fwd = Vector((c, s, 0.0))
    # walk from the pencil's middle toward its point until the board's footprint is reached
    rot = Matrix.Rotation(math.radians(SHEET_TURN - 0.5), 3, "Z")
    ctr = Vector((SHEET_C[0] + 0.002, SHEET_C[1] - 0.001, 0.0))
    se = None
    for i in range(400):
        d = i * 0.0005
        p = Vector((PENCIL_C[0], PENCIL_C[1], 0.0)) + fwd * d
        q = rot.inverted() @ (p - ctr)
        if abs(q.x) <= BOARD[0] / 2 and abs(q.y) <= BOARD[1] / 2:
            se = d
            break
    if se is None:
        return 0.0
    return math.degrees(math.atan2(BOARD[2], se + L / 2))


def haze(density=0.006):
    hz = sk.haze((4.3, 3.5, 2.3), (-0.05, -0.2, 1.16), density, colour=(0.80, 0.86, 1.0))
    hz.name = "room_air"
    hz.visible_shadow = False
    OBJ["haze"] = hz
    return hz


def build(state="cold"):
    OBJ.clear()
    M.clear()
    materials()
    table()
    room()
    board()
    sheet()
    pins()
    string(state)
    lamp()
    room_bounce()
    room_rim(LAMP_MARKS[OBJ["lamp_mark"]].get("rim", 4.0))
    # the dressing within the pool's spill past the sheet's east edge (never on the paper, save the pencil's point)
    spool(0.70, 0.235, 230.0)
    spare_pin("spare_pin_a", 0.655, 0.075, 148.0)
    spare_pin("spare_pin_b", 0.682, 0.035, 63.0)
    pencil(*_pencil_rest(), 196.0, _pencil_tilt())
    haze()
