"""The girl's bedroom in the family home in Utah, kept as it was, and the hall outside its door. Metres, Z up, floor
at z = 0.

Room   x 0 .. 3.5, y 0 .. 3.6, ceiling 2.44 (8 ft). Drywall in a pale grey, white satin trim, oak-look strip floor.
       Door in the near (-Y) wall at its right end (x 2.38 .. 3.2), hinged on the right, swinging into the room.
       A single-hung window centred in the far (+Y) wall over the bed, a fabric roller shade a third of the way down,
       the end of dusk outside (a far range under a cold blue sky, a neighbour's dark roofline).
       The bed (full size, a channel-tufted upholstered headboard) against the far wall under the window, a small
       nightstand right of it; the desk in the far-left corner with its task lamp; a painted chair pulled out from it;
       bifold closet doors on the left wall; a low-pile rug between the bed and the desk.
Hall   y -1.24 .. -0.14, x -0.8 .. 5.2, the same finishes, a frosted flush ceiling light near the door.

No photographs, no posters, no names, no text anywhere: book covers and spines are plain cloth.
Every edge that catches light is bevelled; mouldings are real profiles run along the walls.
"""
import math

import bpy  # noqa: F401  (first)
import bmesh
from mathutils import Matrix, Vector

import girl_room_mats as mt
import setkit as sk

LIGHTS = {}
M = mt.M

R = dict(x0=0.0, x1=3.5, y0=0.0, y1=3.6, h=2.44)
HALL = dict(x0=-0.8, x1=5.2, y0=-1.24, y1=-0.14)
WALL_T = 0.14
DOOR = dict(x0=2.38, x1=3.2, h=2.03)          # jamb faces of the bedroom door
PIVOT = (3.198, -0.002)                       # its hinge axis (room-side face, right jamb)
WIN = dict(cx=2.25, w=1.1, z0=1.1, z1=2.1)    # far-wall window opening
SHADE_Z = 1.74                                # the roller shade's bottom bar
BED = dict(x0=1.525, x1=2.975, y0=1.55, y1=3.495)   # frame footprint (head at +Y)
MATTRESS = dict(x0=1.565, x1=2.935, y0=1.57, y1=3.49, z0=0.36, z1=0.6)
HEADBOARD = dict(x0=1.5, x1=3.0, y0=3.5, y1=3.575, z1=0.98)
STAND = dict(x0=3.06, x1=3.46, y0=3.17, y1=3.56, h=0.56)
DESK = dict(x0=0.12, x1=1.22, y0=3.03, y1=3.585, top=0.76)
CHAIR = (0.74, 2.6, 7.0)                      # seat centre x, y and turn (deg); the chair faces +Y (the desk)
RUG = dict(cx=0.93, cy=2.2, sx=1.2, sy=1.62, t=0.009)   # 20 Dec round 1: 7 cm right, clear of the hamper
CLOSET = dict(y0=0.42, y1=1.98, h=2.03)       # bifold doors on the left wall
LAMP_BASE = (0.36, 3.43)
LAMP_HEAD = Vector((0.6, 3.3, 1.16))          # centre of the shade's mouth plane, roughly
LAMP_AIM = Vector((0.92, 3.22, DESK["top"]))  # where the lamp points: the pool's centre (round 1: toward the
                                              # phone's place, so the plug and the empty spot sit inside the pool)
PHONE_SPOT = (1.06, 3.2)                      # the empty place where a phone would lie (nothing is there)
HALL_LIGHT = (2.5, -1.0)                      # the hall's ceiling dome, behind the doorway camera (20 Dec)
COOL = (0.9, 0.94, 1.0)                       # the lamp and the hall light: cold white LEDs (never warm)
SHELF = dict(x0=0.2, x1=1.0, y0=3.4, y1=3.6, z=1.45, t=0.032)   # the floating shelf over the desk (top at z)
ROD = dict(x0=1.22, x1=3.28, y=3.505, z=2.245)                  # the curtain rod over the window
DUSK = (0.5, 0.64, 1.0)


# ---------------------------------------------------------------- primitives
def box(name, size, loc, m, bevel=0.0, rot=(0, 0, 0), seg=3, parent=None):
    ob = sk.box(name, size, loc, m, bevel=bevel, rot=rot)
    if bevel:
        bv = ob.modifiers["bevel"]
        bv.segments = seg
        bv.limit_method = "ANGLE"
    if parent is not None:
        ob.parent = parent
    return ob


def span(name, x, y, z, m, bevel=0.0, parent=None, seg=3):
    """A box from ranges (x0, x1), (y0, y1), (z0, z1)."""
    return box(name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2),
               m, bevel=bevel, parent=parent, seg=seg)


def cyl(name, r, depth, loc, m, rot=(0, 0, 0), verts=32, r2=None, bevel=0.0, parent=None):
    ob = sk.cyl(name, r, depth, loc, m, rot=rot, verts=verts, r2=r2)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "ANGLE"
        ob.modifiers.new("smooth", "WEIGHTED_NORMAL")
    if parent is not None:
        ob.parent = parent
    return ob


def _finish(ob, smooth_angle=35.0, subsurf=0):
    me = ob.data
    for p in me.polygons:
        p.use_smooth = True
    es = ob.modifiers.new("split", "EDGE_SPLIT")
    es.split_angle = math.radians(smooth_angle)
    if subsurf:
        ob.modifiers.new("sub", "SUBSURF").levels = subsurf
    return ob


def link_bm(name, bm, m):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if m is not None:
        ob.data.materials.append(m)
    return ob


def lathe(name, profile, loc, m, segs=48, smooth_angle=40.0, subsurf=0, parent=None):
    """Spin a profile [(r, z)] about the Z axis."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), steps=segs, angle=2 * math.pi)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = link_bm(name, bm, m)
    ob.location = loc
    if parent is not None:
        ob.parent = parent
    return _finish(ob, smooth_angle, subsurf)


def tube(name, pts, r, m, res=6, closed=False, parent=None, handles="AUTO"):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, res
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, co in zip(sp.bezier_points, pts):
        p.co = co
        p.handle_left_type = p.handle_right_type = handles
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    if parent is not None:
        ob.parent = parent
    return ob


def run(name, a, b, n, profile, m):
    """A moulding: the closed profile [(d, z)] (d out from the wall face along the unit normal n) extruded along
    the wall face from a to b (x, y)."""
    bm = bmesh.new()
    rows = []
    for (px, py) in (a, b):
        rows.append([bm.verts.new((px + n[0] * d, py + n[1] * d, z)) for d, z in profile])
    k = len(profile)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(link_bm(name, bm, m))


def holder(name, loc=(0, 0, 0), rot_z=0.0):
    h = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(h)
    h.location = loc
    h.rotation_euler = (0, 0, math.radians(rot_z))
    return h


def area(name, loc, size, energy, colour, spread=180, aim=None):
    li = sk.area_light(name, loc, size, energy, colour, spread_deg=spread)
    if aim is not None:
        li.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    li.visible_camera = False
    li.visible_glossy = False
    LIGHTS[name] = li
    return li


def spot(name, loc, aim, energy, colour, size_deg, blend, radius):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color = energy, colour
    li.spot_size, li.spot_blend = math.radians(size_deg), blend
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    ob.visible_camera = False
    LIGHTS[name] = ob
    return ob


def point(name, loc, energy, colour, radius):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, colour, radius
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = False
    LIGHTS[name] = ob
    return ob


# ---------------------------------------------------------------- materials
def materials():
    M.clear()
    mt.wall_paint("wall", (0.46, 0.465, 0.47))
    mt.wall_paint("ceiling", (0.55, 0.55, 0.545), rough=0.92, grime=0.12)
    mt.enamel("trim", (0.62, 0.62, 0.6))
    mt.enamel("door", (0.6, 0.6, 0.585), rough=0.36)
    mt.oak_floor("floor")
    mt.glass("glass")
    mt.metal("nickel", (0.56, 0.56, 0.55), rough=0.28)
    M["chrome"] = M["nickel"]
    mt.metal("hinge", (0.4, 0.39, 0.37), rough=0.38)
    mt.plastic("switch", (0.6, 0.6, 0.58), rough=0.35)
    mt.plastic("vinyl", (0.58, 0.58, 0.57), rough=0.4)
    mt.curtain("shade", (0.42, 0.43, 0.44), trans=0.45)
    mt.curtain("curtain", (0.36, 0.38, 0.41), trans=0.4)
    # the far range low (its crest 0.5 m below to 2 m above the yard at 34 m), so the lower pane, seen from the
    # room's eye lines, holds the horizon's pale blue above a dark ridge rather than the ridge alone
    mt.dusk("dusk", strength=1.0, ridge_base=-0.5, ridge_amp=2.5)
    mt.pbr("night_ground", (0.02, 0.022, 0.025), rough=(0.85, 0.95), cvar=0.2)
    mt.roof_dark("neighbour", ridge_z=3.0)
    mt.roof_dark("pole_wood", rgb=(0.025, 0.024, 0.024), body=0.012, rim=0.0)
    mt.fabric("upholstery", (0.15, 0.155, 0.16), rough=0.9, pitch=0.0011, bump=0.18, sheen=0.4)
    mt.fabric("mattress", (0.5, 0.5, 0.49), rough=0.85)
    mt.quilt("comforter", (0.5, 0.515, 0.53))
    mt.fabric("pillowcase", (0.58, 0.585, 0.585), rough=0.8, pitch=0.0005, bump=0.05, sheen=0.35, slub=0.05)
    mt.knit("throw", (0.1, 0.115, 0.135), uv=True)
    mt.rug("rug", size=(RUG["sx"], RUG["sy"]))
    mt.veneer("desk_top")
    mt.enamel("desk_white", (0.58, 0.58, 0.565), rough=0.38)
    mt.enamel("chair_paint", (0.3, 0.31, 0.315), rough=0.42, grime=0.35)
    mt.pbr("bed_foot", (0.03, 0.025, 0.02), rough=(0.4, 0.55))
    mt.powder("lamp_body", (0.03, 0.031, 0.033))
    mt.pbr("lamp_inner", (0.7, 0.7, 0.69), rough=(0.5, 0.6), spec=0.3)
    mt.glow("lamp_bulb", COOL, 9.0)       # round 1: was 18, the shade's mouth clipped while its pool stayed weak
    mt.frosted("hall_dome", COOL, 9.0)
    mt.pbr("room_dome", (0.62, 0.62, 0.62), rough=(0.25, 0.35), spec=0.5)
    mt.pbr("cord_dark", (0.02, 0.02, 0.021), rough=(0.45, 0.55))
    mt.contact("contact_soft", 1.0, alpha=0.5)


# ---------------------------------------------------------------- shell
def wall_run(name, axis, lo, hi, a, b, h, openings, m):
    """A wall along `axis` ('x' or 'y') from lo to hi, occupying a..b across it, full height h, with openings
    [(u0, u1, z0, z1)] along it."""
    pieces = []
    cur = lo
    k = 0

    def piece(u0, u1, z0, z1):
        nonlocal k
        if u1 - u0 < 1e-4 or z1 - z0 < 1e-4:
            return
        if axis == "x":
            pieces.append(span(f"{name}_{k}", (u0, u1), (a, b), (z0, z1), m))
        else:
            pieces.append(span(f"{name}_{k}", (a, b), (u0, u1), (z0, z1), m))
        k += 1
    for (u0, u1, z0, z1) in sorted(openings):
        piece(cur, u0, 0.0, h)
        piece(u0, u1, 0.0, z0)
        piece(u0, u1, z1, h)
        cur = u1
    piece(cur, hi, 0.0, h)
    return pieces


BASE = [(0, 0), (0.014, 0), (0.014, 0.085), (0.011, 0.093), (0.008, 0.099), (0.004, 0.103), (0, 0.105)]


def shell():
    h, t = R["h"], WALL_T
    w = M["wall"]
    # the bedroom's four walls; the near one runs the whole hall and carries the door opening
    wall_run("wall_near", "x", HALL["x0"] - t, HALL["x1"] + t, -t, 0.0, h,
             [(DOOR["x0"] - 0.02, DOOR["x1"] + 0.02, 0.0, DOOR["h"] + 0.02)], w)
    wall_run("wall_far", "x", R["x0"] - t, R["x1"] + t, R["y1"], R["y1"] + t, h,
             [(WIN["cx"] - WIN["w"] / 2, WIN["cx"] + WIN["w"] / 2, WIN["z0"], WIN["z1"])], w)
    wall_run("wall_left", "y", R["y0"], R["y1"], R["x0"] - t, R["x0"], h, [], w)
    wall_run("wall_right", "y", R["y0"], R["y1"], R["x1"], R["x1"] + t, h, [], w)
    # the hall
    wall_run("hall_back", "x", HALL["x0"] - t, HALL["x1"] + t, HALL["y0"] - t, HALL["y0"], h, [], w)
    wall_run("hall_endL", "y", HALL["y0"], HALL["y1"], HALL["x0"] - t, HALL["x0"], h, [], w)
    wall_run("hall_endR", "y", HALL["y0"], HALL["y1"], HALL["x1"], HALL["x1"] + t, h, [], w)
    span("floor", (HALL["x0"] - t, HALL["x1"] + t), (HALL["y0"] - t, R["y1"] + t), (-0.1, 0.0), M["floor"])
    span("ceiling", (HALL["x0"] - t, HALL["x1"] + t), (HALL["y0"] - t, R["y1"] + t), (h, h + 0.1), M["ceiling"])
    # baseboards, stopped at the door and closet casings
    tm = M["trim"]
    cas = 0.073
    runs = [
        ("base_near0", (R["x0"] - 0.015, 0.0), (DOOR["x0"] - cas + 0.003, 0.0), (0, 1)),
        ("base_near1", (DOOR["x1"] + cas - 0.003, 0.0), (R["x1"] + 0.015, 0.0), (0, 1)),
        ("base_far", (R["x0"] - 0.015, R["y1"]), (R["x1"] + 0.015, R["y1"]), (0, -1)),
        ("base_left0", (0.0, R["y0"] - 0.015), (0.0, CLOSET["y0"] - cas + 0.003), (1, 0)),
        ("base_left1", (0.0, CLOSET["y1"] + cas - 0.003), (0.0, R["y1"] + 0.015), (1, 0)),
        ("base_right", (R["x1"], R["y0"] - 0.015), (R["x1"], R["y1"] + 0.015), (-1, 0)),
        ("hall_base0", (HALL["x0"], HALL["y1"]), (DOOR["x0"] - cas + 0.003, HALL["y1"]), (0, -1)),
        ("hall_base1", (DOOR["x1"] + cas - 0.003, HALL["y1"]), (HALL["x1"], HALL["y1"]), (0, -1)),
        ("hall_base2", (HALL["x0"], HALL["y0"]), (HALL["x1"], HALL["y0"]), (0, 1)),
    ]
    for name, a, b, n in runs:
        run(name, a, b, n, BASE, tm)
    # switch plates by the door (room and hall side) and a few outlets
    for name, y, s in (("switch_room", 0.0, 1), ("switch_hall", HALL["y1"], -1)):
        span(name, (DOOR["x0"] - 0.19, DOOR["x0"] - 0.12), sorted((y, y + s * 0.006)), (1.16, 1.275), M["switch"], bevel=0.0015)
        # a single paddle (round 1: the double rocker's two gaps read as a letter when enlarged)
        span(name + "_paddle", (DOOR["x0"] - 0.17, DOOR["x0"] - 0.14), sorted((y + s * 0.006, y + s * 0.011)), (1.1875, 1.2475),
             M["switch"], bevel=0.002)
    outlet((0.98, R["y1"]), (0, -1), 0.3)
    outlet((R["x1"], 2.4), (-1, 0), 0.3)
    outlet((0.0, 2.65), (1, 0), 0.3)


def outlet(at, n, z):
    """A duplex outlet's plate and two receptacle faces, on a wall face at `at` with normal n."""
    x, y = at
    w, hgt, t = 0.07, 0.115, 0.005
    if n[1] != 0:
        ys = sorted((y, y + n[1] * t))
        span(f"outlet_{x:.2f}_{y:.2f}", (x - w / 2, x + w / 2), ys, (z - hgt / 2, z + hgt / 2), M["switch"], bevel=0.0015)
        for dz in (-0.022, 0.022):
            span(f"outlet_{x:.2f}_{y:.2f}_{dz}", (x - 0.017, x + 0.017), sorted((y + n[1] * t, y + n[1] * (t + 0.003))),
                 (z + dz - 0.0175, z + dz + 0.0175), M["switch"], bevel=0.002)
    else:
        xs = sorted((x, x + n[0] * t))
        span(f"outlet_{x:.2f}_{y:.2f}", xs, (y - w / 2, y + w / 2), (z - hgt / 2, z + hgt / 2), M["switch"], bevel=0.0015)
        for dz in (-0.022, 0.022):
            span(f"outlet_{x:.2f}_{y:.2f}_{dz}", sorted((x + n[0] * t, x + n[0] * (t + 0.003))), (y - 0.017, y + 0.017),
                 (z + dz - 0.0175, z + dz + 0.0175), M["switch"], bevel=0.002)


# ---------------------------------------------------------------- door
def door():
    """Jamb, stops, casings on both faces, and a two-panel moulded leaf on its hinges with round knobs. The leaf
    hangs from the empty `door_pivot` (rotated per camera; 0 = closed)."""
    tm = M["trim"]
    x0, x1, hh = DOOR["x0"], DOOR["x1"], DOOR["h"]
    t = WALL_T
    span("jamb_L", (x0 - 0.02, x0), (-t, 0.0), (0.0, hh + 0.02), tm, bevel=0.002)
    span("jamb_R", (x1, x1 + 0.02), (-t, 0.0), (0.0, hh + 0.02), tm, bevel=0.002)
    span("jamb_T", (x0 - 0.02, x1 + 0.02), (-t, 0.0), (hh, hh + 0.02), tm, bevel=0.002)
    span("stop_L", (x0, x0 + 0.012), (-0.052, -0.04), (0.0, hh), tm, bevel=0.002)
    span("stop_R", (x1 - 0.012, x1), (-0.052, -0.04), (0.0, hh), tm, bevel=0.002)
    span("stop_T", (x0, x1), (-0.052, -0.04), (hh - 0.012, hh), tm, bevel=0.002)
    cw, ct = 0.073, 0.016
    for side, (ya, yb) in (("room", (0.0, ct)), ("hall", (-t - ct, -t))):
        span(f"casing_{side}_L", (x0 - cw + 0.003, x0 + 0.003), (ya, yb), (0.0, hh + cw), tm, bevel=0.004)
        span(f"casing_{side}_R", (x1 - 0.003, x1 + cw - 0.003), (ya, yb), (0.0, hh + cw), tm, bevel=0.004)
        span(f"casing_{side}_T", (x0 - cw + 0.003, x1 + cw - 0.003), (ya, yb), (hh + 0.003, hh + cw + 0.003), tm, bevel=0.004)
    piv = holder("door_pivot", (PIVOT[0], PIVOT[1], 0.0))
    dm = M["door"]
    lw = PIVOT[0] - x0 - 0.003           # leaf width
    lx0, lx1 = -lw, -0.002
    span("door_leaf", (lx0, lx1), (-0.035, 0.0), (0.008, hh - 0.003), dm, bevel=0.003, parent=piv)
    # moulded frame on both faces: stiles, top, lock and bottom rails (the recessed panels are the slab between)
    st, top_r, mid_r, bot_r = 0.115, 0.115, 0.16, 0.2
    zt = hh - 0.003
    for face, (ya, yb) in (("r", (0.0, 0.004)), ("h", (-0.039, -0.035))):
        span(f"door_{face}_stileL", (lx0, lx0 + st), (ya, yb), (0.008, zt), dm, bevel=0.0025, parent=piv)
        span(f"door_{face}_stileR", (lx1 - st, lx1), (ya, yb), (0.008, zt), dm, bevel=0.0025, parent=piv)
        span(f"door_{face}_top", (lx0 + st - 0.002, lx1 - st + 0.002), (ya, yb), (zt - top_r, zt), dm, bevel=0.0025, parent=piv)
        span(f"door_{face}_mid", (lx0 + st - 0.002, lx1 - st + 0.002), (ya, yb), (0.86, 0.86 + mid_r), dm, bevel=0.0025, parent=piv)
        span(f"door_{face}_bot", (lx0 + st - 0.002, lx1 - st + 0.002), (ya, yb), (0.008, 0.008 + bot_r), dm, bevel=0.0025, parent=piv)
    # knobs on both faces
    kx = lx0 + 0.062
    knob = [(0.0, 0.0), (0.027, 0.0), (0.028, 0.004), (0.026, 0.008), (0.009, 0.012), (0.008, 0.03), (0.022, 0.04),
            (0.028, 0.05), (0.027, 0.058), (0.02, 0.064), (0.0, 0.066)]
    for face, y, s in (("r", 0.004, 1), ("h", -0.039, -1)):
        k = lathe(f"door_knob_{face}", knob, (kx, y, 0.92), M["nickel"], segs=40, parent=piv)
        k.rotation_euler = (math.radians(-90 * s), 0, 0)
    for i, z in enumerate((0.2, 1.0, 1.8)):
        span(f"door_hinge_{i}", (-0.004, 0.0), (-0.03, 0.002), (z - 0.045, z + 0.045), M["hinge"], parent=piv)
        cyl(f"door_knuckle_{i}", 0.0065, 0.09, (0.0, 0.002, z), M["hinge"], verts=16, parent=piv)
    return piv


def set_door(open_deg):
    piv = bpy.data.objects["door_pivot"]
    piv.rotation_euler = (0, 0, -math.radians(open_deg))


# ---------------------------------------------------------------- window
def _sash(p, x0, x1, z0, z1, y, depth=0.042, stile=0.05, bottom=0.07, top=0.05):
    tm = M["vinyl"]
    yc = y + depth / 2
    w = x1 - x0
    box(f"{p}_stileL", (stile, depth, z1 - z0), (x0 + stile / 2, yc, (z0 + z1) / 2), tm, bevel=0.004)
    box(f"{p}_stileR", (stile, depth, z1 - z0), (x1 - stile / 2, yc, (z0 + z1) / 2), tm, bevel=0.004)
    box(f"{p}_railB", (w - 2 * stile + 0.004, depth, bottom), ((x0 + x1) / 2, yc, z0 + bottom / 2), tm, bevel=0.004)
    box(f"{p}_railT", (w - 2 * stile + 0.004, depth, top), ((x0 + x1) / 2, yc, z1 - top / 2), tm, bevel=0.004)
    box(f"{p}_glass", (w - 2 * stile + 0.01, 0.004, z1 - z0 - bottom - top + 0.01),
        ((x0 + x1) / 2, yc + 0.006, (z0 + bottom + z1 - top) / 2), M["glass"])


def window():
    """A single-hung vinyl window in the far wall: jamb liners, the lower and upper sashes, a sash lock, the room-side
    casing with its head, the stool and apron, and an inside-mounted fabric roller shade a third of the way down."""
    tm = M["trim"]
    t = WALL_T
    cx, w, z0, z1 = WIN["cx"], WIN["w"], WIN["z0"], WIN["z1"]
    yw = R["y1"]
    x0, x1 = cx - w / 2, cx + w / 2
    yj = yw + t / 2
    box("win_jambL", (0.02, t, z1 - z0), (x0 + 0.01, yj, (z0 + z1) / 2), tm, bevel=0.002)
    box("win_jambR", (0.02, t, z1 - z0), (x1 - 0.01, yj, (z0 + z1) / 2), tm, bevel=0.002)
    box("win_jambT", (w, t, 0.02), (cx, yj, z1 - 0.01), tm, bevel=0.002)
    box("win_sillJ", (w, t, 0.02), (cx, yj, z0 + 0.01), tm, bevel=0.002)
    ux0, ux1 = x0 + 0.02, x1 - 0.02
    zm = (z0 + z1) / 2 + 0.02
    ys = yw + 0.065
    _sash("win_lower", ux0, ux1, z0 + 0.02, zm + 0.02, ys)
    _sash("win_upper", ux0, ux1, zm - 0.02, z1 - 0.02, ys + 0.046)
    box("win_lock", (0.06, 0.02, 0.014), (cx, ys - 0.005, zm + 0.028), M["vinyl"], bevel=0.003)
    cw, ct = 0.073, 0.016
    yc = yw - ct / 2
    box("win_casL", (cw, ct, z1 - z0 + cw), (x0 - cw / 2 + 0.004, yc, (z0 + z1 + cw) / 2), tm, bevel=0.004)
    box("win_casR", (cw, ct, z1 - z0 + cw), (x1 + cw / 2 - 0.004, yc, (z0 + z1 + cw) / 2), tm, bevel=0.004)
    box("win_head", (w + 2 * cw - 0.008, ct, cw), (cx, yc, z1 + cw / 2), tm, bevel=0.004)
    box("win_stool", (w + 2 * cw + 0.05, 0.1, 0.024), (cx, yw - 0.03, z0 - 0.012), tm, bevel=0.006)
    box("win_apron", (w + 2 * cw - 0.01, ct, 0.07), (cx, yc, z0 - 0.024 - 0.035), tm, bevel=0.004)
    # roller shade, inside the opening, in front of the lower sash
    ry = yw + 0.032
    cyl("shade_roller", 0.019, w - 0.05, (cx, ry, z1 - 0.04), M["vinyl"], rot=(0, math.radians(90), 0), verts=24)
    for s in (-1, 1):
        span(f"shade_bracket{s}", (cx + s * (w / 2 - 0.025) - 0.005, cx + s * (w / 2 - 0.025) + 0.005),
             (ry - 0.025, yw + 0.06), (z1 - 0.07, z1 - 0.02), M["vinyl"], bevel=0.002)
    sw = w - 0.07
    bm = bmesh.new()
    nz = 24
    top_z = z1 - 0.04
    for i in range(nz + 1):
        z = SHADE_Z + (top_z - SHADE_Z) * i / nz
        wave = 0.0015 * math.sin(i * 1.7)
        for xx in (-sw / 2, -sw / 6, sw / 6, sw / 2):
            bm.verts.new((cx + xx, ry - 0.02 + wave, z))
    bm.verts.ensure_lookup_table()
    for i in range(nz):
        for j in range(3):
            a = i * 4 + j
            bm.faces.new((bm.verts[a], bm.verts[a + 1], bm.verts[a + 5], bm.verts[a + 4]))
    fab = link_bm("shade_fabric", bm, M["shade"])
    fab.modifiers.new("solid", "SOLIDIFY").thickness = 0.0008
    box("shade_bar", (sw + 0.004, 0.012, 0.022), (cx, ry - 0.02, SHADE_Z - 0.006), M["vinyl"], bevel=0.003)
    tube("shade_pull", [(cx, ry - 0.022, SHADE_Z - 0.017), (cx - 0.004, ry - 0.023, SHADE_Z - 0.05),
                        (cx, ry - 0.022, SHADE_Z - 0.08)], 0.0012, M["cord_dark"])
    cyl("shade_pull_knob", 0.006, 0.022, (cx, ry - 0.022, SHADE_Z - 0.09), M["vinyl"], verts=16, r2=0.004)
    return fab


def outside():
    """The end of dusk beyond the far wall: a far range under a cold blue sky (an emitting backdrop), the dark yard,
    a neighbour's dark roofline. Nothing lit, nothing warm."""
    yb = R["y1"] + WALL_T
    me = bpy.data.meshes.new("dusk_backdrop")
    me.from_pydata([(-40, yb + 34, -6), (45, yb + 34, -6), (45, yb + 34, 40), (-40, yb + 34, 40)], [], [(0, 1, 2, 3)])
    sky = bpy.data.objects.new("dusk_backdrop", me)
    bpy.context.scene.collection.objects.link(sky)
    sky.data.materials.append(M["dusk"])
    sky.visible_shadow = False
    span("yard", (-30, 35), (yb, yb + 33.9), (-0.5, -0.4), M["night_ground"])
    # the neighbour's house across the side yard, well off to the right: a low dark gable that shows only at the
    # window's right edge from the room's eye lines (20 Dec: square behind the window it filled the pane and read
    # black; round 1: at x 10-18 with a 3.9 m ridge it was a pure-black trapezoid that read as a hole in the window
    # insert, so it moves to x 15-22, its ridge drops to 3.0 m, and its material holds a value above black with a
    # faint sky rim along the ridge)
    x0, x1, y0, y1 = 15.0, 22.0, yb + 19.0, yb + 26.0
    span("neighbour_wall", (x0, x1), (y0, y1), (-0.4, 1.9), M["neighbour"])
    ridge = bmesh.new()
    v = [ridge.verts.new(c) for c in ((x0 - 0.4, y0 - 0.4, 1.9), (x1 + 0.4, y0 - 0.4, 1.9), (x1 + 0.4, (y0 + y1) / 2, 3.0),
                                      (x0 - 0.4, (y0 + y1) / 2, 3.0), (x0 - 0.4, y1 + 0.4, 1.9), (x1 + 0.4, y1 + 0.4, 1.9))]
    ridge.faces.new((v[0], v[1], v[2], v[3]))
    ridge.faces.new((v[3], v[2], v[5], v[4]))
    ridge.faces.new((v[0], v[3], v[4]))
    ridge.faces.new((v[1], v[5], v[2]))
    link_bm("neighbour_roof", ridge, M["neighbour"])
    # a fence line along the yard
    span("fence", (-6, 12), (yb + 7.5, yb + 7.6), (-0.4, 1.4), M["neighbour"])
    # a wooden utility pole in the side yard, off the window's centre, with its crossarm and three slack lines
    # (depth in the pane; season-neutral, where a bare tree would contradict late May)
    px, py, base = 8.5, yb + 12.5, -0.45
    cyl("pole", 0.13, 9.2, (px, py, base + 4.6), M["pole_wood"], verts=20, r2=0.1)
    span("pole_arm", (px - 1.1, px + 1.1), (py - 0.06, py + 0.06), (base + 8.55, base + 8.67), M["pole_wood"])
    for i, ax in enumerate((-0.95, 0.0, 0.95)):
        za = base + 8.72 if ax else base + 9.15
        cyl(f"pole_insulator{i}", 0.035, 0.12, (px + ax, py, za - 0.05), M["pole_wood"], verts=12)
        pts = []
        for k in range(13):
            t = k / 12
            xx = -26.0 + (px + ax + 26.0) * t
            pts.append((xx, py - 3.0 * (1 - t), za - 1.6 * 4 * t * (1 - t)))
        pts2 = []
        for k in range(13):
            t = k / 12
            pts2.append((px + ax + (40.0 - px - ax) * t, py + 4.0 * t, za - 1.3 * 4 * t * (1 - t)))
        tube(f"pole_line{i}a", pts, 0.012, M["pole_wood"], res=2)
        tube(f"pole_line{i}b", pts2, 0.012, M["pole_wood"], res=2)
    return sky


# ---------------------------------------------------------------- furniture
def bed():
    """Upholstered frame and channel-tufted headboard, the mattress (the comforter, pillows and throw are cloth,
    in girl_room_props)."""
    up = M["upholstery"]
    span("bed_frame", (BED["x0"], BED["x1"]), (BED["y0"], BED["y1"]), (0.1, 0.36), up, bevel=0.02, seg=4)
    for i, (fx, fy) in enumerate(((BED["x0"] + 0.07, BED["y0"] + 0.07), (BED["x1"] - 0.07, BED["y0"] + 0.07),
                                  (BED["x0"] + 0.07, BED["y1"] - 0.07), (BED["x1"] - 0.07, BED["y1"] - 0.07))):
        cyl(f"bed_foot{i}", 0.022, 0.1, (fx, fy, 0.05), M["bed_foot"], verts=20, r2=0.018, bevel=0.003)
    hb = HEADBOARD
    span("headboard_back", (hb["x0"], hb["x1"]), (hb["y0"] + 0.03, hb["y1"]), (0.1, hb["z1"] - 0.01), up, bevel=0.01)
    n = 11
    cw = (hb["x1"] - hb["x0"]) / n
    for i in range(n):
        xa = hb["x0"] + i * cw
        span(f"headboard_ch{i}", (xa + 0.002, xa + cw - 0.002), (hb["y0"], hb["y0"] + 0.045), (0.36, hb["z1"]), up,
             bevel=0.019, seg=5)
    for i, (fx,) in enumerate(((hb["x0"] + 0.06,), (hb["x1"] - 0.06,))):
        span(f"headboard_leg{i}", (fx - 0.025, fx + 0.025), (hb["y0"] + 0.03, hb["y1"]), (0.0, 0.1), M["bed_foot"], bevel=0.003)
    mt_ = MATTRESS
    span("mattress", (mt_["x0"], mt_["x1"]), (mt_["y0"], mt_["y1"]), (mt_["z0"], mt_["z1"]), M["mattress"], bevel=0.04, seg=5)


def nightstand():
    s = STAND
    dw = M["desk_white"]
    span("stand_top", (s["x0"], s["x1"]), (s["y0"], s["y1"]), (s["h"] - 0.022, s["h"]), dw, bevel=0.004)
    span("stand_body", (s["x0"] + 0.01, s["x1"] - 0.01), (s["y0"] + 0.012, s["y1"]), (0.08, s["h"] - 0.022), dw, bevel=0.003)
    span("stand_drawer", (s["x0"] + 0.025, s["x1"] - 0.025), (s["y0"] + 0.002, s["y0"] + 0.016), (0.37, s["h"] - 0.04), dw,
         bevel=0.003)
    span("stand_shelf_back", (s["x0"] + 0.02, s["x1"] - 0.02), (s["y1"] - 0.03, s["y1"] - 0.012), (0.1, 0.33), M["trim"])
    lathe("stand_knob", [(0.0, 0.0), (0.008, 0.0), (0.007, 0.01), (0.012, 0.018), (0.012, 0.024), (0.0, 0.026)],
          ((s["x0"] + s["x1"]) / 2, s["y0"] + 0.002, 0.46), M["nickel"], segs=24).rotation_euler = (math.radians(90), 0, 0)
    for i, (fx, fy) in enumerate(((s["x0"] + 0.03, s["y0"] + 0.03), (s["x1"] - 0.03, s["y0"] + 0.03),
                                  (s["x0"] + 0.03, s["y1"] - 0.03), (s["x1"] - 0.03, s["y1"] - 0.03))):
        cyl(f"stand_leg{i}", 0.014, 0.08, (fx, fy, 0.04), dw, verts=16, r2=0.011)


def desk():
    d = DESK
    top = d["top"]
    span("desk_top", (d["x0"], d["x1"]), (d["y0"], d["y1"]), (top - 0.025, top), M["desk_top"], bevel=0.003)
    dw = M["desk_white"]
    for i, (fx, fy) in enumerate(((d["x0"] + 0.035, d["y0"] + 0.035), (d["x1"] - 0.035, d["y0"] + 0.035),
                                  (d["x0"] + 0.035, d["y1"] - 0.035), (d["x1"] - 0.035, d["y1"] - 0.035))):
        span(f"desk_leg{i}", (fx - 0.02, fx + 0.02), (fy - 0.02, fy + 0.02), (0.0, top - 0.025), dw, bevel=0.003)
    span("desk_apron_front", (d["x0"] + 0.055, d["x1"] - 0.055), (d["y0"] + 0.02, d["y0"] + 0.038), (top - 0.125, top - 0.025),
         dw, bevel=0.002)
    span("desk_apron_back", (d["x0"] + 0.055, d["x1"] - 0.055), (d["y1"] - 0.035, d["y1"] - 0.017), (top - 0.125, top - 0.025),
         dw, bevel=0.002)
    for s, x in (("L", d["x0"] + 0.025), ("R", d["x1"] - 0.025)):
        span(f"desk_apron_{s}", (x - 0.009, x + 0.009), (d["y0"] + 0.055, d["y1"] - 0.055), (top - 0.125, top - 0.025), dw,
             bevel=0.002)
    cx = (d["x0"] + d["x1"]) / 2
    span("desk_drawer", (cx - 0.24, cx + 0.24), (d["y0"] + 0.012, d["y0"] + 0.03), (top - 0.118, top - 0.032), dw, bevel=0.003)
    lathe("desk_knob", [(0.0, 0.0), (0.007, 0.0), (0.006, 0.01), (0.011, 0.017), (0.011, 0.022), (0.0, 0.024)],
          (cx, d["y0"] + 0.012, top - 0.075), M["nickel"], segs=24).rotation_euler = (math.radians(90), 0, 0)


def chair():
    """A painted wooden side chair facing +Y, its holder at the seat's footprint centre on the rug. Returns the
    holder and the parts that the jacket may rest on (top rail, posts, spindles, seat)."""
    cx, cy, turn = CHAIR
    h = holder("chair", (cx, cy, RUG["t"]), turn)
    pm = M["chair_paint"]
    parts = []
    seat = span("chair_seat", (-0.21, 0.21), (-0.19, 0.2), (0.425, 0.455), pm, bevel=0.008, parent=h)
    parts.append(seat)
    legs = [(-0.175, 0.165), (0.175, 0.165), (-0.175, -0.155), (0.175, -0.155)]
    for i, (lx, ly) in enumerate(legs):
        cyl(f"chair_leg{i}", 0.0175, 0.425, (lx, ly, 0.2125), pm, verts=20, r2=0.0135, parent=h)
    for i, (lx,) in enumerate(((-0.175,), (0.175,))):
        cyl(f"chair_str_side{i}", 0.008, 0.32, (lx, 0.005, 0.15), pm, rot=(math.radians(90), 0, 0), verts=12, parent=h)
    cyl("chair_str_front", 0.008, 0.35, (0.0, 0.165, 0.2), pm, rot=(0, math.radians(90), 0), verts=12, parent=h)
    rake = math.radians(9.0)
    post_h = 0.43
    for i, (lx,) in enumerate(((-0.172,), (0.172,))):
        p = cyl(f"chair_post{i}", 0.0155, post_h, (lx, -0.165 - math.sin(rake) * post_h / 2, 0.455 + math.cos(rake) * post_h / 2),
                pm, rot=(rake, 0, 0), verts=20, r2=0.013, parent=h)
        parts.append(p)
    top_z = 0.455 + math.cos(rake) * post_h
    top_y = -0.165 - math.sin(rake) * post_h
    # the top rail: a board curved in plan (ends forward), tilted with the rake
    bm = bmesh.new()
    nx = 16
    w, th, hh = 0.39, 0.024, 0.075
    rows = []
    for i in range(nx + 1):
        x = -w / 2 + w * i / nx
        dy = 0.028 * (x / (w / 2)) ** 2
        rows.append([bm.verts.new((x, dy + yy, zz)) for yy, zz in ((-th / 2, -hh), (th / 2, -hh), (th / 2, 0.0), (-th / 2, 0.0))])
    for i in range(nx):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new((rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    rail = link_bm("chair_toprail", bm, pm)
    rail.parent = h
    rail.location = (0.0, top_y, top_z + 0.004)
    rail.rotation_euler = (rake, 0, 0)
    bv = rail.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.006, 3, "ANGLE"
    for p in rail.data.polygons:
        p.use_smooth = True
    rail.modifiers.new("wn", "WEIGHTED_NORMAL")
    parts.append(rail)
    for i, sx in enumerate((-0.075, 0.0, 0.075)):
        ln = top_z - 0.075 - 0.455
        sp_ = cyl(f"chair_spindle{i}", 0.0075, ln, (sx, -0.165 - math.sin(rake) * ln / 2 + 0.028 * (sx / 0.195) ** 2,
                                                  0.455 + math.cos(rake) * ln / 2), pm, rot=(rake, 0, 0), verts=12, parent=h)
        parts.append(sp_)
    return h, parts


def closet():
    """Two pairs of bifold doors on the left wall, closed, with a casing round the opening."""
    tm = M["trim"]
    dm = M["door"]
    y0, y1, hh = CLOSET["y0"], CLOSET["y1"], CLOSET["h"]
    cw, ct = 0.073, 0.016
    span("closet_casL", (0.0, ct), (y0 - cw, y0), (0.0, hh + cw), tm, bevel=0.004)
    span("closet_casR", (0.0, ct), (y1, y1 + cw), (0.0, hh + cw), tm, bevel=0.004)
    span("closet_casT", (0.0, ct), (y0 - cw, y1 + cw), (hh, hh + cw), tm, bevel=0.004)
    pw = (y1 - y0) / 4
    for i in range(4):
        ya, yb = y0 + i * pw + 0.002, y0 + (i + 1) * pw - 0.002
        span(f"closet_panel{i}", (0.004, 0.032), (ya, yb), (0.012, hh - 0.004), dm, bevel=0.003)
        st = 0.075
        # the rails run between the stiles (20 Dec: run under them, the coincident faces rendered as black squares
        # at every joint once the wide's fill reached the closet)
        for nm, (za, zb) in (("top", (hh - 0.004 - st, hh - 0.004)), ("mid", (0.95, 1.08)), ("bot", (0.012, 0.012 + 0.15))):
            span(f"closet_p{i}_{nm}", (0.032, 0.036), (ya + st, yb - st), (za, zb), dm, bevel=0.002)
        for s, yy in (("a", ya), ("b", yb - st)):
            span(f"closet_p{i}_st{s}", (0.032, 0.036), (yy, yy + st), (0.012, hh - 0.004), dm, bevel=0.002)
    for i, yy in enumerate((y0 + pw * 2 - 0.035, y0 + pw * 2 + 0.035)):
        k = lathe(f"closet_knob{i}", [(0.0, 0.0), (0.008, 0.0), (0.007, 0.012), (0.012, 0.02), (0.012, 0.026), (0.0, 0.028)],
                  (0.036, yy, 1.0), M["nickel"], segs=24)
        k.rotation_euler = (0, math.radians(90), 0)


def rug():
    r = RUG
    span("rug", (r["cx"] - r["sx"] / 2, r["cx"] + r["sx"] / 2), (r["cy"] - r["sy"] / 2, r["cy"] + r["sy"] / 2), (0.0, r["t"]),
         M["rug"], bevel=0.004)
    ob = bpy.data.objects["rug"]
    # the rug material works in object space centred on the rug
    return ob


# ---------------------------------------------------------------- lamp
def lamp():
    """A two-arm task lamp in dark powder-coated steel on a weighted round base, its conical shade aimed down into
    a pool on the desk; a cold-white LED bulb in the shade, a spot along the shade's axis (the shade's mouth cuts
    the pool's edge), a faint glow point, and its cord down behind the desk."""
    bx, by = LAMP_BASE
    top = DESK["top"]
    pm = M["lamp_body"]
    lathe("lamp_base", [(0.0, 0.0), (0.07, 0.0), (0.0715, 0.003), (0.07, 0.016), (0.062, 0.022), (0.02, 0.026),
                        (0.014, 0.03), (0.0, 0.03)], (bx, by, top), pm, segs=56)
    j0 = Vector((bx, by, top + 0.04))
    cyl("lamp_j0", 0.011, 0.028, tuple(j0), pm, rot=(0, math.radians(90), 0), verts=20)
    cyl("lamp_stem", 0.008, 0.02, (bx, by, top + 0.03), pm, verts=16)
    elbow = Vector((bx + 0.04, by - 0.025, top + 0.39))
    head_j = LAMP_HEAD + (LAMP_HEAD - LAMP_AIM).normalized() * 0.12 + Vector((0, 0, 0.02))
    for s in (-1, 1):
        off = Vector((0.0, 0.0, 0.0))
        d = (elbow - j0)
        side = d.cross(Vector((0, 0, 1))).normalized() * 0.009 * s if d.cross(Vector((0, 0, 1))).length > 1e-6 else Vector((0.009 * s, 0, 0))
        tube(f"lamp_arm_lo{s}", [tuple(j0 + side + off), tuple(elbow + side + off)], 0.0042, pm, res=4, handles="VECTOR")
        d2 = head_j - elbow
        side2 = d2.cross(Vector((0, 0, 1))).normalized() * 0.009 * s
        tube(f"lamp_arm_hi{s}", [tuple(elbow + side2), tuple(head_j + side2)], 0.0042, pm, res=4, handles="VECTOR")
    ej = cyl("lamp_elbow", 0.013, 0.03, tuple(elbow), pm, verts=20)
    ej.rotation_euler = (elbow - j0).cross(head_j - elbow).normalized().to_track_quat("Z", "Y").to_euler()
    hj = cyl("lamp_head_j", 0.011, 0.028, tuple(head_j), pm, verts=20)
    hj.rotation_euler = (head_j - elbow).cross(Vector((0, 0, 1))).normalized().to_track_quat("Z", "Y").to_euler()
    # the shade: a cone along the aim, thin walled, open at the mouth; a pale enamel lining inside
    axis = (LAMP_AIM - head_j).normalized()
    outer = [(0.0, 0.0), (0.02, 0.0), (0.024, 0.006), (0.027, 0.03), (0.045, 0.075), (0.066, 0.13), (0.07, 0.137),
             (0.0695, 0.14), (0.066, 0.14)]
    inner = [(0.064, 0.137), (0.043, 0.08), (0.025, 0.034), (0.02, 0.012), (0.0, 0.012)]
    shade = lathe("lamp_shade", outer + inner, tuple(head_j - axis * 0.005), pm, segs=64)
    shade.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    lining = lathe("lamp_lining", [(0.0, 0.013), (0.02, 0.0125), (0.025, 0.035), (0.0428, 0.0802), (0.0638, 0.1365)],
                   tuple(head_j - axis * 0.005 + axis * 0.0004), M["lamp_inner"], segs=64)
    lining.rotation_euler = shade.rotation_euler
    lining.visible_shadow = False
    bulb_at = head_j + axis * 0.05
    b = sk.sphere("lamp_bulb", 0.017, tuple(bulb_at), M["lamp_bulb"], segs=24)
    b.visible_shadow = False
    b.visible_diffuse = False
    src = head_j + axis * 0.062
    # round 1: the energy cut from the bulb goes into the spot (14 W at 120 deg before), a tighter cone with a harder
    # edge, so the pool is an island with the cable and the phone's place inside it
    spot("lamp_spot", tuple(src), tuple(src + axis), 30.0, COOL, 55.0, 0.15, 0.02)
    # the lit desk's bounce: a small weak panel just over the pool facing up (and a little to the wall), so the wall
    # behind the desk and the lamp's arm get a gradient up from the desk, not a blob
    area("lamp_bounce", (LAMP_AIM.x, LAMP_AIM.y + 0.06, DESK["top"] + 0.012), (0.15, 0.15), 2.5, (0.86, 0.88, 0.9), spread=160,
         aim=(LAMP_AIM.x, LAMP_AIM.y + 0.6, DESK["top"] + 1.0))
    point("lamp_glow", tuple(head_j + axis * 0.035), 0.15, COOL, 0.01)
    # the cord: from the base's back, over the desk's back edge and down behind it
    tube("lamp_cord", [(bx - 0.01, by + 0.068, top + 0.004), (bx - 0.02, by + 0.11, top + 0.004),
                       (bx - 0.03, DESK["y1"] - 0.004, top + 0.002), (bx - 0.035, DESK["y1"] + 0.006, top - 0.03),
                       (bx - 0.04, DESK["y1"] + 0.007, 0.35)], 0.0022, M["cord_dark"], res=4)
    return src, axis


# ---------------------------------------------------------------- the hall light and the room's dark fixture
def fixtures():
    hx, hy = HALL_LIGHT
    h = R["h"]
    span("hall_canopy", (hx - 0.12, hx + 0.12), (hy - 0.12, hy + 0.12), (h - 0.012, h), M["trim"], bevel=0.004)
    dome = lathe("hall_dome", [(0.0, -0.075), (0.05, -0.072), (0.1, -0.06), (0.135, -0.035), (0.15, -0.01), (0.15, 0.0),
                               (0.0, 0.0)], (hx, hy, h - 0.012), M["hall_dome"], segs=48)
    dome.visible_shadow = False
    area("hall_light", (hx, hy, h - 0.1), (0.22, 0.22), 55.0, COOL)
    # the same dome's light on the bedroom floor through the half-open door: spots from the dome's own place, so
    # their edges are the jamb's and the door's shadows, aimed from the threshold to the bed's foot (not the hall
    # floor, whose bounce lit the door's face); the stage links one to the floor and one to the bed's foot and lights
    # them for the doorway camera, where the dome itself lit the door's face into a slab brighter than the room (and
    # the dark oak needs more than the white bed to read)
    for nm in ("hall_wedge", "hall_wedge_bed"):
        spot(nm, (hx, hy, h - 0.1), (2.42, 0.96, 0.0), 0.0, COOL, 40.0, 0.25, 0.08)
    span("room_canopy", (1.67, 1.83), (1.72, 1.88), (h - 0.012, h), M["trim"], bevel=0.003)
    lathe("room_dome", [(0.0, -0.06), (0.06, -0.057), (0.1, -0.045), (0.125, -0.02), (0.13, 0.0), (0.0, 0.0)],
          (1.75, 1.8, h - 0.012), M["room_dome"], segs=48)


def lights():
    """The dusk through the window (an area light the size of the opening just outside it, angled down into the room),
    and a weak cold fill from the ceiling that stands for the sky's bounce, so the shadows stay readable."""
    cx = WIN["cx"]
    yo = R["y1"] + WALL_T + 0.35
    # round 1: 32 -> 55 W, aimed lower and to the left, so a soft cold pool lies across the comforter and the floor
    # beside the bed (the room was lifted by the ceiling fill before)
    area("dusk_window", (cx, yo, (WIN["z0"] + WIN["z1"]) / 2 + 0.25), (WIN["w"] + 0.1, WIN["z1"] - WIN["z0"] + 0.1), 55.0, DUSK,
         spread=140, aim=(cx - 0.55, 1.75, 0.2))
    area("room_fill", (1.75, 1.8, R["h"] - 0.05), (2.4, 2.4), 3.0, (0.62, 0.72, 1.0))
    area("hall_fill", (2.0, -0.7, R["h"] - 0.05), (3.0, 0.8), 1.5, COOL)
    # the dusk from the window's left half that reaches the floor between the bed and the desk (the backpack's
    # corner): built dark, lit per camera by the stage (CAM_LIGHTS), since from the doorway it would only lift the bed
    area("window_spill", (1.7, 3.2, 1.2), (0.45, 0.4), 0.0, DUSK, spread=70, aim=(1.04, 2.6, 0.42))


# ---------------------------------------------------------------- shelf and curtains (round 1)
def shelf():
    """A floating shelf over the desk: one thick painted board on a hidden bracket, its front edge rounded."""
    f = SHELF
    span("shelf", (f["x0"], f["x1"]), (f["y0"], f["y1"] - 0.002), (f["z"] - f["t"], f["z"]), M["desk_white"], bevel=0.004)
    return f


def curtains():
    """A plain rod over the window on two brackets with round finials, and two cotton panels gathered open at its
    sides (0.6 m of cloth each, gathered to about a third of a metre): soft vertical folds whose depth grows a little
    toward the hem, a header pleated onto rings, hems just above the headboard. Translucent: the dusk glows through
    the cloth's edge nearest the glass."""
    r = ROD
    cyl("curtain_rod", 0.0095, r["x1"] - r["x0"], ((r["x0"] + r["x1"]) / 2, r["y"], r["z"]), M["nickel"],
        rot=(0, math.radians(90), 0), verts=20)
    for i, x in enumerate((r["x0"], r["x1"])):
        sphere = lathe(f"curtain_finial{i}", [(0.0, -0.022), (0.012, -0.02), (0.019, -0.008), (0.02, 0.0), (0.016, 0.012),
                                               (0.008, 0.018), (0.0, 0.019)], (x, r["y"], r["z"]), M["nickel"], segs=24)
        sphere.rotation_euler = (0, math.radians(90 if i else -90), 0)
    for i, x in enumerate((r["x0"] + 0.1, r["x1"] - 0.1)):
        span(f"curtain_bracket{i}", (x - 0.008, x + 0.008), (r["y"], R["y1"]), (r["z"] - 0.012, r["z"] + 0.006), M["nickel"],
             bevel=0.002)
        span(f"curtain_plate{i}", (x - 0.015, x + 0.015), (R["y1"] - 0.006, R["y1"]), (r["z"] - 0.04, r["z"] + 0.02),
             M["nickel"], bevel=0.002)
    out = []
    z_top, z_bot = r["z"] - 0.03, 1.035
    for side, (xa, xb) in (("L", (r["x0"] + 0.13, WIN["cx"] - WIN["w"] / 2 + 0.02)),
                           ("R", (WIN["cx"] + WIN["w"] / 2 - 0.02, r["x1"] - 0.13))):
        bm = bmesh.new()
        nu, nv = 72, 46
        lam = (xb - xa) / 4.0
        rows = []
        seed = 0.7 if side == "L" else 2.1
        for j in range(nv + 1):
            t = j / nv
            z = z_top - (z_top - z_bot) * t
            row = []
            for i in range(nu + 1):
                u = i / nu
                x = xa + (xb - xa) * u
                ph = 2 * math.pi * (x - xa) / lam
                amp = 0.024 * (1.0 + 0.35 * t) * (0.85 + 0.15 * math.sin(u * 7.0 + seed))
                yy = r["y"] - amp * math.sin(ph + 0.4 * t * math.sin(u * 3.0 + seed)) - 0.006 * t
                yy -= 0.004 * math.sin(u * 19.0 + t * 5.0 + seed)
                # the header's pleats pinch toward the rings at the top
                yy = r["y"] + (yy - r["y"]) * (0.55 + 0.45 * min(1.0, t / 0.06))
                row.append(bm.verts.new((x, yy, z - 0.012 * math.sin(math.pi * u) * t)))
            rows.append(row)
        for j in range(nv):
            for i in range(nu):
                bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = link_bm(f"curtain_{side}", bm, M["curtain"])
        sd = ob.modifiers.new("solid", "SOLIDIFY")
        sd.thickness, sd.offset = 0.0025, 0.0
        ob.modifiers.new("sub", "SUBSURF").levels = 1
        for p in ob.data.polygons:
            p.use_smooth = True
        out.append(ob)
        for k in range(5):
            x = xa + (xb - xa) * (k + 0.5) / 5
            cyl(f"curtain_ring{side}{k}", 0.016, 0.004, (x, r["y"], r["z"]), M["nickel"], rot=(0, math.radians(90), 0),
                verts=16)
            span(f"curtain_clip{side}{k}", (x - 0.004, x + 0.004), (r["y"] - 0.003, r["y"] + 0.003), (z_top - 0.005, r["z"] - 0.014),
                 M["nickel"], bevel=0.001)
    return out
