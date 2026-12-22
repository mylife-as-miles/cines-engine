"""The set of gamer_room: the other family's home at night, three small zones, each built round the origin and shown one
at a time (gamer_room.py hides the others per camera). Metres, Z up, floor at z = 0.

kitchen  the parent's kitchen table exactly where the seated figure was draped (she faces -Y). Beyond it, on the wall
         she faces, sage-green cabinets, a cream tiled splash under a pale-gold strip hidden by the cabinets' light rail, and
         over the sink a window that is only blue night; behind her a doorway to the terracotta-pink hall.
hall     a narrow hallway along Y: the standing parent at the origin, a console with a lamp, a low bench, and a peg rail at hip
         to chest height (a jacket hung limp from its loop, a scarf, a bag: hung higher or wider they read as a second person),
         doors on the other wall, a door ajar at the far end and a blue window beyond it.
den      an indigo room: a desk against the +Y wall with the monitor, a violet-to-cyan light strip along the desk's back edge, an
         office chair pulled out, a shelf of coloured books, a curtain drawn over the window.

Nothing here can place the house: no window shows an outside, there are no pictures, no calendar, no words, no badges on
the appliances, no regional fittings (the wall plates are blank squares).
"""
import math
from contextlib import contextmanager

import bpy  # noqa: F401  (first)
import bmesh
from mathutils import Vector

import gamer_room_mats as mt
import setkit as sk

LIGHTS = {}
ZONES = {}
M = mt.M
GOLD = (1.0, 0.74, 0.44)          # the house's own lamps: pale gold, never the signal's orange
NIGHT = (0.20, 0.42, 1.0)         # the night at a window
SHADE = (0.42, 0.62, 1.0)         # what that blue is once it has gone round a room
AMBER = (1.0, 0.30, 0.03)         # the signal: reserved for the phone
VIOLET, CYAN = (0.55, 0.06, 1.0), (0.02, 0.66, 1.0)      # the two ends of the den's light strip
WASH = (1.0, 0.05, 0.95), (0.0, 1.0, 0.82)               # what those ends throw: pushed apart, because an indigo wall drinks both


@contextmanager
def zone(name):
    """Everything made inside belongs to one zone (hidden for the other zones' cameras)."""
    before = set(bpy.data.objects)
    yield
    ZONES.setdefault(name, []).extend(o for o in bpy.data.objects if o not in before)


# ---------------------------------------------------------------- primitives (copies of girl_room_set.py's)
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


def point(name, loc, energy, colour, radius):
    li = bpy.data.lights.new(name, "POINT")
    li.energy, li.color, li.shadow_soft_size = energy, colour, radius
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.visible_camera = False
    LIGHTS[name] = ob
    return ob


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
CEIL = 2.44


def rods(name, segs, r, m, verts=8):
    """One mesh of round rods, one per segment: wirework, spindles."""
    from mathutils import Matrix
    bm = bmesh.new()
    for a, b in segs:
        a, b = Vector(a), Vector(b)
        q = Vector((0, 0, 1)).rotation_difference((b - a).normalized())
        bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=(b - a).length,
                              matrix=Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4())
    ob = link_bm(name, bm, m)
    return _finish(ob, 40.0)


def boxes(name, spans, m):
    """One mesh of several boxes given as ((x0, x1), (y0, y1), (z0, z1)), origin at the world's, so that a pattern in object space runs
    on from one to the next."""
    bm = bmesh.new()
    for x, y, z in spans:
        v = [bm.verts.new((a, b_, c)) for a in x for b_ in y for c in z]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            bm.faces.new([v[k] for k in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return link_bm(name, bm, m)


def window(p, x0, x1, z0, z1, wall, pane, muntins=(), rails=(), sill=0.0):
    """A window in a wall along X that faces +Y: `wall` = (outer y, inner y). A cream frame, glazing bars and a flat pane of `pane`
    (no view: only the night's colour)."""
    tm = M["trim"]
    yo, yi = wall
    cw, ct = 0.06, 0.016
    for n, u, z in (("L", (x0 - cw + 0.01, x0 + 0.01), (z0 - 0.0, z1 + cw - 0.01)), ("R", (x1 - 0.01, x1 + cw - 0.01), (z0 - 0.0, z1 + cw - 0.01)), ("T", (x0 + 0.01, x1 - 0.01), (z1 - 0.01, z1 + cw - 0.01))):
        span(f"{p}_cas{n}", u, (yi, yi + ct), z, tm, bevel=0.004)
    f = 0.034
    yf = (yi - 0.075, yi - 0.045)
    for n, u, z in (("L", (x0, x0 + f), (z0, z1)), ("R", (x1 - f, x1), (z0, z1)), ("B", (x0 + f, x1 - f), (z0, z0 + f)), ("T", (x0 + f, x1 - f), (z1 - f, z1))):
        span(f"{p}_fr{n}", u, yf, z, tm, bevel=0.003)
    for i, x in enumerate(muntins):
        span(f"{p}_mun{i}", (x - 0.010, x + 0.010), (yf[0] + 0.004, yf[1] - 0.002), (z0 + f, z1 - f), tm, bevel=0.003)
    for i, z in enumerate(rails):
        span(f"{p}_rail{i}", (x0 + f, x1 - f), (yf[0] + 0.004, yf[1] - 0.002), (z - 0.012, z + 0.012), tm, bevel=0.003)
    boxes(f"{p}_reveal", [((x0 - 0.002, x0), (yo, yi), (z0, z1)), ((x1, x1 + 0.002), (yo, yi), (z0, z1)), ((x0, x1), (yo, yi), (z1, z1 + 0.002)), ((x0, x1), (yo, yi), (z0 - 0.002, z0))], tm)
    boxes(f"{p}_pane", [((x0 + 0.004, x1 - 0.004), (yf[0] - 0.006, yf[0] - 0.003), (z0 + 0.004, z1 - 0.004))], pane)
    if sill:
        span(f"{p}_sill", (x0 - cw, x1 + cw), (yi - 0.05, yi + sill), (z0 - 0.024, z0), tm, bevel=0.006)


def plate(name, at, n, z, w=0.08, h=0.08, paddle=True):
    """A blank square wall plate (a switch: one rocker) on a wall face at `at` = (x, y) with normal n."""
    x, y = at
    for k, (ww, hh, t0, t1) in enumerate(((w, h, 0.0, 0.006), (w * 0.5, h * 0.62, 0.006, 0.0095))):
        if k and not paddle:
            break
        if n[1]:
            span(f"{name}_{k}", (x - ww / 2, x + ww / 2), sorted((y + n[1] * t0, y + n[1] * t1)), (z - hh / 2, z + hh / 2),
                 M["plastic_white"], bevel=0.0018)
        else:
            span(f"{name}_{k}", sorted((x + n[0] * t0, x + n[0] * t1)), (y - ww / 2, y + ww / 2), (z - hh / 2, z + hh / 2),
                 M["plastic_white"], bevel=0.0018)


def casing(p, axis, u0, u1, h, faces, wall):
    """Jambs and casings of an opening in a wall. axis 'x': the wall runs along X, u is x, `wall` = (y0, y1);
    axis 'y': the wall runs along Y. faces = the wall faces that get a casing, as (coordinate, outward sign)."""
    tm = M["trim"]
    cw, ct = 0.07, 0.016

    def sp(n, u, w, z, bevel):
        if axis == "x":
            span(n, u, sorted(w), z, tm, bevel=bevel)
        else:
            span(n, sorted(w), u, z, tm, bevel=bevel)
    sp(f"{p}_jambA", (u0, u0 + 0.02), wall, (0.0, h), 0.002)
    sp(f"{p}_jambB", (u1 - 0.02, u1), wall, (0.0, h), 0.002)
    sp(f"{p}_jambT", (u0, u1), wall, (h - 0.02, h), 0.002)
    for i, (c, s) in enumerate(faces):
        w = (c, c + s * ct)
        sp(f"{p}_casA{i}", (u0 - cw + 0.014, u0 + 0.014), w, (0.0, h + cw - 0.014), 0.004)
        sp(f"{p}_casB{i}", (u1 - 0.014, u1 + cw - 0.014), w, (0.0, h + cw - 0.014), 0.004)
        sp(f"{p}_casT{i}", (u0 + 0.014, u1 - 0.014), w, (h - 0.014, h + cw - 0.014), 0.004)


def leaf(p, w, h, loc, turn, handle_side=1):
    """A two-panel door leaf hung on an empty at its hinge edge (local x 0..w, thickness -0.035..0 in y), a lever
    handle on both faces."""
    piv = holder(f"{p}_hinge", loc, turn)
    dm = M["door"]
    span(f"{p}_leaf", (0.002, w), (-0.035, 0.0), (0.008, h), dm, bevel=0.003, parent=piv)
    s, tr, mr, br = 0.11, 0.11, 0.15, 0.2
    for f, (ya, yb) in (("a", (0.0, 0.005)), ("b", (-0.04, -0.035))):
        span(f"{p}_{f}L", (0.002, s), (ya, yb), (0.008, h), dm, bevel=0.0025, parent=piv)
        span(f"{p}_{f}R", (w - s, w), (ya, yb), (0.008, h), dm, bevel=0.0025, parent=piv)
        span(f"{p}_{f}T", (s - 0.002, w - s + 0.002), (ya, yb), (h - tr, h), dm, bevel=0.0025, parent=piv)
        span(f"{p}_{f}M", (s - 0.002, w - s + 0.002), (ya, yb), (0.86, 0.86 + mr), dm, bevel=0.0025, parent=piv)
        span(f"{p}_{f}B", (s - 0.002, w - s + 0.002), (ya, yb), (0.008, 0.008 + br), dm, bevel=0.0025, parent=piv)
    for f, y, d in (("a", 0.005, 1), ("b", -0.04, -1)):
        x = w - 0.06
        cyl(f"{p}_rose{f}", 0.026, 0.008, (x, y + d * 0.004, 0.98), M["brass"], rot=(math.pi / 2, 0, 0), verts=32, bevel=0.002, parent=piv)
        cyl(f"{p}_neck{f}", 0.009, 0.045, (x, y + d * 0.026, 0.98), M["brass"], rot=(math.pi / 2, 0, 0), verts=20, parent=piv)
        tube(f"{p}_lever{f}", [(x + 0.004, y + d * 0.048, 0.98), (x - 0.05, y + d * 0.05, 0.981), (x - 0.115, y + d * 0.046, 0.978)],
             0.0085, M["brass"], parent=piv)
    return piv


# ---------------------------------------------------------------- materials
def turn_pattern(name, deg):
    """Turn an object-space pattern about Z (a floor's strips along Y instead of X)."""
    nt = M[name].node_tree
    for tc in [n for n in nt.nodes if n.type == "TEX_COORD"]:
        old = [ln.to_socket for ln in nt.links if ln.from_node == tc and ln.from_socket.name == "Object"]
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(deg))
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        for s in old:
            nt.links.new(mp.outputs["Vector"], s)


def materials():
    M.clear()
    # shared: white paint is cream here, metal is brass
    mt.wall_paint("ceiling", (0.60, 0.52, 0.40), rough=0.92, grime=0.12)
    mt.enamel("trim", (0.66, 0.57, 0.42))
    mt.enamel("door", (0.62, 0.53, 0.39), rough=0.38)
    oak = dict(light=(0.40, 0.265, 0.135), dark=(0.190, 0.112, 0.050))      # honey, yellower than the signal even under a gold lamp
    mt.oak_floor("floor", **oak)
    mt.oak_floor("floor_y", **oak)                         # strips along the hall
    turn_pattern("floor_y", 90.0)
    mt.metal("brass", (0.72, 0.45, 0.15), rough=0.28)
    mt.metal("nickel", (0.44, 0.47, 0.56), rough=0.3)
    mt.chrome("chrome", (0.58, 0.62, 0.66))
    mt.metal("steel", (0.44, 0.48, 0.53), rough=0.36)
    mt.plastic("plastic_white", (0.62, 0.55, 0.43), rough=0.38)
    mt.plastic("plastic_black", (0.014, 0.017, 0.028), rough=0.45)
    mt.plastic("plastic_grey", (0.050, 0.060, 0.095), rough=0.5)
    mt.powder("powder_dark", (0.022, 0.026, 0.048))
    mt.paper("envelope", (0.60, 0.50, 0.34))
    mt.paper("envelope_b", (0.20, 0.33, 0.50))
    mt.paper("pages", (0.60, 0.51, 0.36), pages=True)
    # kitchen
    mt.wall_paint("k_wall", (0.55, 0.45, 0.29))
    mt.enamel("cab", (0.240, 0.350, 0.200), rough=0.42)
    mt.laminate_counter("counter", (0.40, 0.31, 0.20))
    mt.wall_tile("tile")
    mt.enamel("fridge", (0.23, 0.40, 0.47), rough=0.3, grime=0.2)
    mt.enamel("kettle_red", (0.46, 0.012, 0.018), rough=0.2, grime=0.2)
    mt.ceramic("mug", (0.66, 0.56, 0.40), speck=0.25, dip=(0.035, 0.12, 0.36))
    mt.ceramic("tea", (0.10, 0.040, 0.014))
    mt.ceramic("glaze_blue", (0.022, 0.085, 0.29))
    mt.ceramic("plate", (0.62, 0.54, 0.40))
    mt.ceramic("plate_b", (0.055, 0.17, 0.40))
    mt.ceramic("jar", (0.62, 0.52, 0.36), rough=0.3, dip=(0.045, 0.20, 0.23), dip_z=0.075)
    mt.ceramic("bowl", (0.62, 0.54, 0.40), dip=(0.035, 0.12, 0.36), dip_z=0.05)
    mt.fruit_skin("lemon", (0.78, 0.56, 0.035), (0.70, 0.58, 0.075), pit=0.35)
    mt.fruit_skin("apple", (0.42, 0.012, 0.016), (0.46, 0.17, 0.035), rough=0.25, streak=1.0)
    mt.plastic("stem", (0.09, 0.05, 0.02))
    mt.fabric("leaf", (0.075, 0.250, 0.040), pitch=0.004, sheen=0.1, bump=0.1, cvar=0.35, rough=0.5)
    mt.plastic("soap", (0.03, 0.27, 0.22), rough=0.25)
    mt.paper("towel_paper", (0.68, 0.60, 0.46))
    mt.striped_cloth("tea_towel", (0.64, 0.56, 0.42), (0.030, 0.105, 0.38), [(-0.93 + 0.028 * k, 0.0065) for k in range(7)])
    mt.striped_cloth("blind", (0.60, 0.51, 0.36), (0.05, 0.15, 0.40), [(-1.13 + 0.06 * k, 0.010) for k in range(12)])
    mt.night_pane("k_pane", (0.060, 0.170, 0.58), (0.014, 0.045, 0.25), 1.04, 1.62, 1.0)
    mt.chair_wood("chair_wood", (0.27, 0.155, 0.070))
    # the table's top: local origin = the centre of the top; the near edge (where she sits) is +Y
    mt.oak_top("table_top", light=(0.52, 0.335, 0.165), dark=(0.255, 0.145, 0.060),
               rings=((-0.36, 0.13, 0.041, 0.55), (-0.30, 0.19, 0.041, 0.35), (0.43, -0.16, 0.044, 0.4)))
    mt.chair_wood("table_leg", (0.30, 0.175, 0.080))
    mt.phone_back("phone_back", (0.010, 0.014, 0.030))
    mt.metal("phone_frame", (0.10, 0.12, 0.17), rough=0.32)
    mt.lit_face("phone_edge", AMBER, 2.4)
    # hall
    mt.wall_paint("h_wall", (0.51, 0.220, 0.205))
    mt.wall_paint("far_wall", (0.30, 0.40, 0.52))
    mt.night_pane("h_pane", (0.090, 0.26, 0.86), (0.030, 0.10, 0.48), 0.9, 2.1, 1.25)
    mt.runner("runner")
    mt.veneer("console", (0.30, 0.140, 0.052), (0.165, 0.070, 0.025), rough=0.42)
    mt.shade_fabric("lamp_shade", (1.0, 0.76, 0.47), 3.0, z0=0.0, z1=0.17)
    mt.canvas("canvas", (0.56, 0.47, 0.31), twill=1500.0)
    mt.canvas("jacket", (0.050, 0.150, 0.058), twill=1500.0)
    mt.fabric("mustard", (0.47, 0.295, 0.030), pitch=0.0034, sheen=0.6, bump=0.5, cvar=0.2, rough=0.95)
    mt.fabric("blanket", (0.10, 0.20, 0.42), pitch=0.0016)
    mt.fabric("wicker", (0.33, 0.20, 0.085), pitch=0.006, bump=0.6, cvar=0.25)
    mt.canvas("shoe_red", (0.30, 0.028, 0.030))
    # den: magenta and cyan against indigo, nothing orange
    mt.wall_paint("d_wall", (0.105, 0.110, 0.290))
    mt.veneer("desk_top", (0.36, 0.34, 0.46), (0.27, 0.25, 0.37), rough=0.42)
    mt.enamel("unit", (0.050, 0.180, 0.300), rough=0.42)
    mt.fabric("chair_cloth", (0.300, 0.034, 0.170), pitch=0.0021, sheen=0.5, bump=0.4, cvar=0.3)
    mt.fabric("curtain", (0.070, 0.115, 0.36), pitch=0.0012, sheen=0.4)
    mt.fabric("headset_pad", (0.050, 0.026, 0.110), pitch=0.0012, bump=0.2)
    mt.ceramic("mug_cyan", (0.030, 0.32, 0.42), speck=0.2)
    mt.strip_glow("d_strip", VIOLET, CYAN, -0.95, 0.60, 1.4)
    mt.soft_picture("monitor_picture")
    for i, c in enumerate(((0.42, 0.030, 0.150), (0.030, 0.110, 0.420), (0.58, 0.53, 0.56), (0.022, 0.270, 0.280), (0.190, 0.050, 0.400),
                           (0.035, 0.230, 0.095), (0.50, 0.170, 0.330), (0.090, 0.340, 0.520))):
        mt.fabric(f"book{i}", c, pitch=0.0009, cvar=0.14)


# ---------------------------------------------------------------- kitchen
KIT = dict(x0=-2.15, x1=1.95, y0=-2.6, y1=1.42)       # inner faces
KDOOR = dict(x0=-0.80, x1=0.58, h=2.05)               # a wide cased opening in the +Y wall, behind her
CTR = dict(top=0.90, front=-1.98, x0=-2.15, x1=0.98)  # worktop
UP = dict(z0=1.40, z1=2.14, y=-2.27)                  # wall cabinets: underside, top, front face
SINK_X = (-1.12, -0.56)
KWIN = dict(x0=-1.13, x1=-0.47, z0=1.06, z1=2.02)     # the window over the sink
SLOT = (-1.25, -0.35)                                 # the gap in the wall cabinets round it


def shaker(p, x0, x1, z0, z1, y, m, rail=0.055, knob=None):
    """A framed cabinet front in the X-Z plane, its face toward +Y at y."""
    w, h = x1 - x0, z1 - z0
    r = min(rail, h / 3.4)
    span(f"{p}_pan", (x0 + 0.002, x1 - 0.002), (y - 0.018, y), (z0 + 0.002, z1 - 0.002), m, bevel=0.002)
    span(f"{p}_sL", (x0 + 0.002, x0 + r), (y - 0.002, y + 0.007), (z0 + 0.002, z1 - 0.002), m, bevel=0.0022)
    span(f"{p}_sR", (x1 - r, x1 - 0.002), (y - 0.002, y + 0.007), (z0 + 0.002, z1 - 0.002), m, bevel=0.0022)
    span(f"{p}_rT", (x0 + r - 0.001, x1 - r + 0.001), (y - 0.002, y + 0.007), (z1 - r, z1 - 0.002), m, bevel=0.0022)
    span(f"{p}_rB", (x0 + r - 0.001, x1 - r + 0.001), (y - 0.002, y + 0.007), (z0 + 0.002, z0 + r), m, bevel=0.0022)
    if knob:
        (kx, kz), bar = knob
        ob = lathe(f"{p}_knob", [(0, 0), (0.007, 0), (0.0055, 0.011), (0.0125, 0.018), (0.014, 0.024), (0.0105, 0.029), (0, 0.03)],
                   (kx, y + 0.006, kz), M["brass"], segs=24)
        ob.rotation_euler = (-math.pi / 2, 0, 0)


def kitchen_shell():
    R, t, h = KIT, 0.12, CEIL
    w = M["k_wall"]
    wall_run("k_far", "x", R["x0"] - t, R["x1"] + t, R["y0"] - t, R["y0"], h, [(KWIN["x0"], KWIN["x1"], KWIN["z0"], KWIN["z1"])], w)
    wall_run("k_near", "x", R["x0"] - t, R["x1"] + t, R["y1"], R["y1"] + t, h, [(KDOOR["x0"], KDOOR["x1"], 0.0, KDOOR["h"])], w)
    wall_run("k_left", "y", R["y0"], R["y1"], R["x0"] - t, R["x0"], h, [], w)
    wall_run("k_right", "y", R["y0"], R["y1"], R["x1"], R["x1"] + t, h, [], w)
    span("k_floor", (R["x0"] - 1.0, R["x1"] + 1.0), (R["y0"] - t, 3.3), (-0.08, 0.0), M["floor"])
    span("k_ceiling", (R["x0"] - 1.0, R["x1"] + 1.0), (R["y0"] - t, 3.3), (h, h + 0.08), M["ceiling"])
    casing("k_door", "x", KDOOR["x0"], KDOOR["x1"], KDOOR["h"], [(R["y1"], -1), (R["y1"] + t, 1)], (R["y1"], R["y1"] + t))
    tm = M["trim"]
    run("k_base0", (R["x0"], R["y1"]), (KDOOR["x0"] - 0.056, R["y1"]), (0, -1), BASE, tm)
    run("k_base1", (KDOOR["x1"] + 0.056, R["y1"]), (R["x1"], R["y1"]), (0, -1), BASE, tm)
    run("k_base2", (R["x1"], R["y0"]), (R["x1"], R["y1"]), (-1, 0), BASE, tm)
    plate("k_switch", (KDOOR["x1"] + 0.17, R["y1"]), (0, -1), 1.12)
    # the piece of hall beyond the doorway (where the call's camera stands): a wall, a skirting, a closed door's edge
    wall_run("k_hall_far", "x", R["x0"] - 1.0, R["x1"] + 1.0, 2.86, 2.98, h, [], M["h_wall"])
    run("k_hall_base", (R["x0"] - 1.0, 2.86), (R["x1"] + 1.0, 2.86), (0, -1), BASE, tm)
    casing("k_hdoor", "x", 0.62, 1.40, 2.04, [(2.86, -1)], (2.85, 2.86))
    span("k_hdoor_leaf", (0.64, 1.38), (2.845, 2.853), (0.008, 2.02), M["door"], bevel=0.003)


def kitchen_units():
    c, u, yb = CTR, UP, KIT["y0"]
    m, yf = M["cab"], CTR["front"] - 0.03
    span("k_toe", (c["x0"], c["x1"]), (yb, yf - 0.06), (0.0, 0.1), M["plastic_black"])
    span("k_carcass", (c["x0"], c["x1"]), (yb, yf - 0.019), (0.1, 0.865), m)
    span("k_end", (c["x1"] - 0.018, c["x1"]), (yb, yf), (0.0, 0.865), m, bevel=0.002)
    xs = [-2.15, -1.63, -1.12, -0.84, -0.56, -0.05, 0.46, 0.96]
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        sinkdoor = SINK_X[0] - 0.01 <= a < SINK_X[1] - 0.01
        kx = b - 0.035 if i % 2 == 0 else a + 0.035
        shaker(f"k_dw{i}", a, b, 0.712, 0.86, yf, m, rail=0.04, knob=None if sinkdoor else (((a + b) / 2, 0.786), 0))
        shaker(f"k_bd{i}", a, b, 0.105, 0.706, yf, m, knob=((kx, 0.64), 0))
    # worktop in three pieces round the sink, its front edge rolled
    z0, z1, yy = 0.865, c["top"], (yb, c["front"])
    ct = M["counter"]
    span("k_topA", (c["x0"], SINK_X[0]), yy, (z0, z1), ct, bevel=0.006)
    span("k_topB", (SINK_X[1], c["x1"]), yy, (z0, z1), ct, bevel=0.006)
    span("k_topC", (SINK_X[0] - 0.004, SINK_X[1] + 0.004), (c["front"] - 0.075, c["front"]), (z0, z1), ct, bevel=0.006)
    span("k_topD", (SINK_X[0] - 0.004, SINK_X[1] + 0.004), (yb, yb + 0.12), (z0, z1), ct, bevel=0.006)
    st_ = M["steel"]
    sx, sy = SINK_X, (yb + 0.12, c["front"] - 0.075)
    span("k_sinkF", (sx[0], sx[1]), (sy[0], sy[1]), (0.70, 0.712), st_)
    for nm, a, b in (("L", (sx[0], sx[0] + 0.006), sy), ("R", (sx[1] - 0.006, sx[1]), sy), ("N", sx, (sy[1] - 0.006, sy[1])), ("B", sx, (sy[0], sy[0] + 0.006))):
        span(f"k_sink{nm}", a, b, (0.70, 0.902), st_)
    xf, yt = (sx[0] + sx[1]) / 2, yb + 0.07
    cyl("k_tapBase", 0.024, 0.04, (xf, yt, z1 + 0.02), M["chrome"], bevel=0.004)
    tube("k_tap", [(xf, yt, z1 + 0.03), (xf, yt, z1 + 0.25), (xf, yt + 0.075, z1 + 0.33), (xf, yt + 0.16, z1 + 0.27), (xf, yt + 0.165, z1 + 0.22)],
         0.011, M["chrome"])
    tube("k_tapLever", [(xf + 0.02, yt, z1 + 0.055), (xf + 0.06, yt + 0.01, z1 + 0.085), (xf + 0.095, yt + 0.02, z1 + 0.11)], 0.006, M["chrome"])
    # splash and wall cabinets; the light rail in front hides the LED strip under them
    a, b = SLOT
    ty, tz = (yb, yb + 0.009), (z1, u["z0"] + 0.02)
    boxes("k_splash", [((c["x0"], a), ty, tz), ((b, c["x1"]), ty, tz), ((a, KWIN["x0"] - 0.05), ty, (z1, u["z1"])), ((KWIN["x1"] + 0.05, b), ty, (z1, u["z1"])),
                       ((KWIN["x0"] - 0.05, KWIN["x1"] + 0.05), ty, (z1, KWIN["z0"] - 0.024))], M["tile"])
    window("k_win", KWIN["x0"], KWIN["x1"], KWIN["z0"], KWIN["z1"], (yb - 0.12, yb + 0.009), M["k_pane"], muntins=((KWIN["x0"] + KWIN["x1"]) / 2,), rails=(1.30,), sill=0.075)
    # a roller blind part way down, its hem bar and a slight belly
    bx = (KWIN["x0"] + 0.012, KWIN["x1"] - 0.012)
    boxes("k_blind", [(bx, (yb - 0.022, yb - 0.020), (1.475, KWIN["z1"]))], M["blind"])
    span("k_blindbar", bx, (yb - 0.027, yb - 0.015), (1.462, 1.478), M["trim"], bevel=0.003)
    k = 0
    for g, ux in enumerate(((c["x0"], -1.70, a), (b, 0.10, 0.54, c["x1"]))):
        lo, hi = ux[0], ux[-1]
        span(f"k_upper{g}", (lo, hi), (yb, u["y"] - 0.018), (u["z0"], u["z1"]), m, bevel=0.002)
        for p, q in zip(ux, ux[1:]):
            shaker(f"k_ud{k}", p, q, u["z0"] + 0.002, u["z1"] - 0.002, u["y"], m, knob=(((q - 0.035) if k % 2 == 0 else (p + 0.035), u["z0"] + 0.07), 0))
            k += 1
        span(f"k_lightrail{g}", (lo, hi), (u["y"] - 0.016, u["y"] + 0.004), (u["z0"] - 0.035, u["z0"] + 0.002), m, bevel=0.003)
        span(f"k_cornice{g}", (lo - 0.0, hi + (0.02 if g else 0.0)), (yb, u["y"] + 0.025), (u["z1"], u["z1"] + 0.05), m, bevel=0.008)
        span(f"k_ledbar{g}", (lo + 0.08, hi - 0.08), (u["y"] - 0.06, u["y"] - 0.03), (u["z0"] - 0.012, u["z0"]), M["plastic_white"], bevel=0.002)
    plate("k_socketA", (0.30, yb + 0.009), (0, 1), 1.12, paddle=False)
    plate("k_socketB", (-1.42, yb + 0.009), (0, 1), 1.12, paddle=False)


def fridge():
    """A fridge in the slot past the worktop: two doors, a shadow gap, bar handles, no badge."""
    x0, x1, yb, yf, h, zs = 1.02, 1.70, KIT["y0"] + 0.03, -1.93, 1.80, 1.16
    fm = M["fridge"]
    span("k_fr_body", (x0, x1), (yb, yf - 0.055), (0.02, h), M["plastic_grey"], bevel=0.01)
    span("k_fr_lo", (x0, x1), (yf - 0.05, yf), (0.07, zs - 0.004), fm, bevel=0.012)
    span("k_fr_hi", (x0, x1), (yf - 0.05, yf), (zs + 0.004, h), fm, bevel=0.012)
    span("k_fr_toe", (x0 + 0.02, x1 - 0.02), (yf - 0.09, yf - 0.06), (0.0, 0.065), M["plastic_black"])
    for nm, a, b in (("lo", zs - 0.42, zs - 0.06), ("hi", zs + 0.06, zs + 0.34)):
        cyl(f"k_fr_bar_{nm}", 0.0105, b - a, (x0 + 0.055, yf + 0.042, (a + b) / 2), M["brass"], verts=20, bevel=0.003)
        for z in (a + 0.03, b - 0.03):
            cyl(f"k_fr_post_{nm}{z:.2f}", 0.007, 0.042, (x0 + 0.055, yf + 0.021, z), M["brass"], rot=(math.pi / 2, 0, 0), verts=14)


def table(tab):
    """The kitchen table at the size and place the seated figure was draped against. `tab` = (min, max) of its top's box,
    legs to the floor. Returns the top's centre and z."""
    (x0, y0, z0), (x1, y1, z1) = tab
    top = box("k_table_top", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), M["table_top"], bevel=0.005)
    lm = M["table_leg"]
    s, ins = 0.045, 0.022
    for i, (x, y) in enumerate(((x0 + ins, y0 + ins), (x1 - ins - s, y0 + ins), (x0 + ins, y1 - ins - s), (x1 - ins - s, y1 - ins - s))):
        span(f"k_table_leg{i}", (x, x + s), (y, y + s), (0.0, z0), lm, bevel=0.004)
    a = 0.05                               # aprons, short of where her knees go
    span("k_table_apF", (x0 + ins + s, x1 - ins - s), (y0 + 0.03, y0 + 0.05), (z0 - a, z0), lm, bevel=0.002)
    for n, x in (("L", x0 + 0.03), ("R", x1 - 0.05)):
        span(f"k_table_ap{n}", (x, x + 0.02), (y0 + ins + s, y1 - ins - s), (z0 - a, z0), lm, bevel=0.002)
    return top


# ---------------------------------------------------------------- hallway
HAL = dict(x0=-0.80, x1=0.50, y0=-3.3, y1=3.4)
HEND = dict(x0=-0.70, x1=0.06, h=2.04)                 # the door ajar in the far (-Y) wall


HWIN = dict(x0=-1.30, x1=-0.42, z0=0.82, z1=2.02, bars=(-0.86,))   # in the room beyond, seen through that door's gap


def hall_shell():
    R, t, h = HAL, 0.12, CEIL
    w = M["h_wall"]
    dr = [(-1.95, -1.15, 0.0, 2.04), (0.75, 1.55, 0.0, 2.04)]          # doors on the +X wall
    wall_run("h_left", "y", R["y0"] - t, R["y1"], R["x1"], R["x1"] + t, h, dr, w)
    wall_run("h_right", "y", R["y0"] - t, R["y1"], R["x0"] - t, R["x0"], h, [(1.36, 2.14, 0.0, 2.04)], w)
    casing("h_d2", "y", 1.36, 2.14, 2.04, [(R["x0"], 1)], (R["x0"] - t, R["x0"]))
    leaf("h_door2", 0.735, 2.012, (R["x0"] - 0.045, 2.118, 0.0), -90)
    wall_run("h_near", "x", R["x0"] - t, R["x1"] + t, R["y1"], R["y1"] + t, h, [], w)
    wall_run("h_end", "x", R["x0"], R["x1"], R["y0"] - t, R["y0"], h, [(HEND["x0"], HEND["x1"], 0.0, HEND["h"])], w)
    span("h_floor", (R["x0"] - 1.6, R["x1"] + 1.6), (R["y0"] - 2.2, R["y1"] + t), (-0.08, 0.0), M["floor_y"])
    span("h_ceiling", (R["x0"] - 1.6, R["x1"] + 1.6), (R["y0"] - 2.2, R["y1"] + t), (h, h + 0.08), M["ceiling"])
    casing("h_endc", "x", HEND["x0"], HEND["x1"], HEND["h"], [(R["y0"], 1)], (R["y0"] - t, R["y0"]))
    tm = M["trim"]
    # the room beyond the ajar door: pale blue walls and a window with the night in it
    fw, yw = M["far_wall"], R["y0"] - 1.5
    wall_run("h_beyond", "x", R["x0"] - 1.6, R["x1"] + 1.6, yw - 0.1, yw, h, [(HWIN["x0"], HWIN["x1"], HWIN["z0"], HWIN["z1"])], fw)
    window("h_win", HWIN["x0"], HWIN["x1"], HWIN["z0"], HWIN["z1"], (yw - 0.1, yw), M["h_pane"], muntins=HWIN["bars"], rails=(1.42,), sill=0.05)
    wall_run("h_beyondL", "y", yw, R["y0"] - t, R["x0"] - 1.0, R["x0"] - 0.9, h, [], fw)
    wall_run("h_beyondR", "y", yw, R["y0"] - t, R["x1"] + 0.9, R["x1"] + 1.0, h, [], fw)
    leaf("h_enddoor", HEND["x1"] - HEND["x0"] - 0.045, HEND["h"] - 0.028, (HEND["x1"] - 0.022, R["y0"] - 0.03, 0.0), 180 + 38)
    for i, (a, b, _, z) in enumerate(dr):
        casing(f"h_d{i}", "y", a, b, z, [(R["x1"], -1)], (R["x1"], R["x1"] + t))
        leaf(f"h_door{i}", b - a - 0.045, z - 0.028, (R["x1"] + 0.045, a + 0.022, 0.0), 90)
    run("h_baseR", (R["x0"], R["y0"]), (R["x0"], 1.304), (1, 0), BASE, tm)
    ys = [R["y0"], dr[0][0] - 0.056, dr[0][1] + 0.056, dr[1][0] - 0.056, dr[1][1] + 0.056, R["y1"]]
    for i in (0, 2, 4):
        run(f"h_baseL{i}", (R["x1"], ys[i]), (R["x1"], ys[i + 1]), (-1, 0), BASE, tm)
    run("h_baseE", (HEND["x1"] + 0.056, R["y0"]), (R["x1"], R["y0"]), (0, 1), BASE, tm)
    plate("h_switch", (R["x1"], 0.55), (-1, 0), 1.12)
    # the runner, lying a little askew
    rg = box("h_runner", (0.66, 3.9, 0.008), (-0.13, -0.75, 0.004), M["runner"], bevel=0.003, rot=(0, 0, math.radians(0.8)))
    return rg


# ---------------------------------------------------------------- den
DEN = dict(x0=-1.75, x1=1.75, y0=-3.75, y1=1.12)
DESK = dict(x0=-1.02, x1=0.62, y0=0.44, y1=1.10, top=0.735)


def den_shell():
    R, t, h = DEN, 0.12, CEIL
    w = M["d_wall"]
    wall_run("d_far", "x", R["x0"] - t, R["x1"] + t, R["y1"], R["y1"] + t, h, [], w)
    wall_run("d_near", "x", R["x0"] - t, R["x1"] + t, R["y0"] - t, R["y0"], h, [], w)
    wall_run("d_left", "y", R["y0"], R["y1"], R["x0"] - t, R["x0"], h, [], w)
    wall_run("d_right", "y", R["y0"], R["y1"], R["x1"], R["x1"] + t, h, [], w)
    span("d_floor", (R["x0"] - t, R["x1"] + t), (R["y0"] - t, R["y1"] + t), (-0.08, 0.0), M["floor"])
    span("d_ceiling", (R["x0"] - t, R["x1"] + t), (R["y0"] - t, R["y1"] + t), (h, h + 0.08), M["ceiling"])
    tm = M["trim"]
    run("d_baseF", (R["x0"], R["y1"]), (R["x1"], R["y1"]), (0, -1), BASE, tm)
    run("d_baseR", (R["x1"], R["y0"]), (R["x1"], R["y1"]), (-1, 0), BASE, tm)
    run("d_baseL", (R["x0"], R["y0"]), (R["x0"], R["y1"]), (1, 0), BASE, tm)
    plate("d_socket", (0.98, R["y1"]), (0, -1), 0.96, paddle=False)


def desk():
    d = DESK
    span("d_top", (d["x0"], d["x1"]), (d["y0"], d["y1"]), (d["top"] - 0.026, d["top"]), M["desk_top"], bevel=0.003)
    f = M["powder_dark"]
    for x in (d["x0"] + 0.07, d["x1"] - 0.07):
        for y in (d["y0"] + 0.06, d["y1"] - 0.06):
            span(f"d_leg{x:.2f}{y:.2f}", (x - 0.02, x + 0.02), (y - 0.02, y + 0.02), (0.0, d["top"] - 0.026), f, bevel=0.003)
        span(f"d_rail{x:.2f}", (x - 0.015, x + 0.015), (d["y0"] + 0.08, d["y1"] - 0.08), (d["top"] - 0.066, d["top"] - 0.026), f, bevel=0.003)
    # the light strip in its channel along the desk's back edge
    span("d_stripch", (d["x0"] + 0.03, d["x1"] - 0.03), (d["y1"] - 0.018, d["y1"] - 0.002), (d["top"], d["top"] + 0.007), M["powder_dark"], bevel=0.0015)
    boxes("d_strip", [((d["x0"] + 0.035, d["x1"] - 0.035), (d["y1"] - 0.016, d["y1"] - 0.004), (d["top"] + 0.007, d["top"] + 0.016))], M["d_strip"])
    span("d_railB", (d["x0"] + 0.09, d["x1"] - 0.09), (d["y1"] - 0.075, d["y1"] - 0.045), (d["top"] - 0.066, d["top"] - 0.026), f, bevel=0.003)


# ---------------------------------------------------------------- light linking
def link_light(name, objs):
    """Make a light touch only `objs`."""
    c = bpy.data.collections.new(f"{name} receivers")
    for o in objs:
        c.objects.link(o)
    LIGHTS[name].light_linking.receiver_collection = c


def no_shadow_from(name, objs):
    """Keep `objs` from casting a shadow of this one light."""
    c = bpy.data.collections.new(f"{name} blockers")
    for o in objs:
        c.objects.link(o)
    for co in c.collection_objects:
        co.light_linking.link_state = "EXCLUDE"
    LIGHTS[name].light_linking.blocker_collection = c
