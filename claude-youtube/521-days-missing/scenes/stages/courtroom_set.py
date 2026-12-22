"""The courtroom set for '521 Days Missing' (Ch 10 'What the Court Record Says'): a generic US federal district
courtroom on a weekday, empty, its overhead lights mostly off, warm late sun coming through tall windows.

IN COLOUR since 22 Dec 2026: mahogany panelling, honey-oak millwork, cream plaster, burgundy carpet, green leather,
brass rail, sconces and green-shaded desk lamps; the sun is gold, the sky's light in every shade is blue, dust hangs in
the shafts. Where the notes below still say smoked oak, dark walnut, cool or cold, they are history.

Rebuilt from the last film's courtroom_set.py (read-only there): its helpers, boards, pews, bar, doors and bench are
kept; its dock, its three-judge bench, its facing counsel desks and the blank emblem field (all of which read as a
foreign court) are gone. Nothing here carries a seal, a flag, a name, a number or any text.

World layout (metres, Z up, floor z = 0). The room runs along Y: the judge's bench across the far end (+Y), the well
in front of it, the bar and the public gallery toward the near end (-Y). Windows are on the right wall (+X) only.

    shell()      loop-carpet-tiled floor, painted plaster walls over a smoked-oak wainscot, wood pilasters, a perimeter
                 soffit and a plaster ceiling with recessed downlights (only those over the bench burn, low); three
                 tall steel-framed windows (thick bars, twelve panes each a little apart) on the right wall in deep
                 reveals, roller shades part-lowered; outside, bare trees and a low roofline against a pale sky
    back_wall()  dark smoked-oak boarding behind the bench, a taller centre section between two pilasters (plain
                 boards: no emblem field), the door to chambers
    dais(), bench()   one judge: a raised walnut bench with a stepped-forward centre, its cap, one tall empty chair
                 and a microphone; the witness box at its right end
    jury_box()   two tiers of empty chairs behind a panelled front, along the right wall
    tables()     two counsel tables facing the bench (defence on the left, prosecution on the right), their chairs
                 empty (one at the defence table pulled out), the lectern between them
    bar(), gallery()  the rail with its pair of gates closed on the centre aisle, four rows of public benches
    dressing()   the clerk's desk at the foot of the bench (closed laptop, folder, a switched-off monitor on an arm, a
                 document camera, empty chair), a second dark monitor at the bench's right end, a carafe and a glass on
                 the bench cap, cable grommets in the counsel tables, a darker runner down the gallery aisle, a CCTV
                 dome, speakers high on the back wall, a vent grille; every chair in dark leather
    lights       the sun (cold, 12 degrees up, azimuth 28, a 0.4 degree disc: its window grid lies across the defence
                 table, the well, the bench fascia and the boarding behind the judge's chair), a weak sky fill behind
                 each window, recessed downlights over the bench, a washer grazing the panelling behind it, and three
                 weak cool fills (a glint along the pew rails, a bounce on the left wall, a rim behind the pulled-out
                 defence chair), each used by one camera
"""
import math

import bpy
import bmesh
from mathutils import Matrix, Vector

import props
import setkit as sk
import courtroom_mats as mt

XW = 6.0            # half width (side walls' room faces at x = +-XW)
Y0, Y1 = -8.6, 7.4  # gallery end wall, bench wall
H = 5.4             # ceiling
BULK, BULK_W = 4.95, 0.75   # perimeter soffit: underside, width
T = 0.35            # wall thickness (deep window reveals)

BENCH_Y = 4.6       # the bench wings' fascia face; the centre section stands CENTRE_OUT further forward
CENTRE_X, CENTRE_OUT = 0.95, 0.14
BENCH_X = 2.5       # half length
DAIS_X = 3.0
DAIS_Z = 0.55
DESK_Z = DAIS_Z + 0.76      # the judge's work surface
CAP_Z = DESK_Z + 0.12       # top of the fascia cap
JUDGE = (0.0, BENCH_Y + 1.3)
JUDGE_H = 1.42              # the judge's chair (a tall back: it rises well clear of the cap)

TABLE_Z = 0.76
DEF = (-3.15, -0.95, -0.4, 0.55)      # the defence table: x0, x1, y0, y1 (left of the aisle, facing the bench)
PRO = (0.95, 3.15, -0.4, 0.55)        # the prosecution table (right, nearer the jury)
LECTERN = (0.95, 2.0)                 # toward the prosecution side and the bench (on the centre line it stood in front of the
                                      # judge's chair from the table camera)
# the defence chairs (name, (x, y), turn): one pushed in under the table, one pulled out and turned toward the aisle
DEF_SEATS = (("def0", (-2.55, DEF[2] - 0.4), 90 + 3.0), ("def1", (-1.35, DEF[2] - 0.75), 90 - 22.0))
CLERK = (1.85, 3.27)                  # the clerk's desk at the foot of the bench, right of centre
WITNESS = (2.9, 3.9, 3.7, 4.55)       # the witness box: x0, x1, y0, y1
JURY = (4.05, -0.5, 3.3)              # the jury box's front face (x) and its y range

BAR_Y = -2.3
ROWS = (-3.45, -4.55, -5.65, -6.75)
PEW_X = (-1.85, -4.0, 1.85, 4.0)
PEW_L = 2.1

WIN_Y = (-4.2, 1.5, 4.0)    # windows (right wall) centres: with the sun at azimuth 28 their beams land on the
                            # defence table (0), the bench fascia (1) and the back boarding behind the judge's chair (2)
WIN_W = 1.7
WIN_Z = (1.4, 4.7)
WIN_G = (-6.75, 1.0)        # a fourth window beside the gallery (out of every frame), its shade fully down: a soft
                            # cold fill so the public benches read (the gallery was black)
GALLERY_FILL = 0.7          # its fill through the shade, against an open window's
SHADE = (0.18, 0.1, 0.06)   # how far each roller shade is lowered (fraction of the window's height): no lower, or
                            # it cuts off the high part of the beam that reaches across the well (window 2's top row
                            # throws the pane behind the judge's chair)
MULLION = 0.07              # the steel glazing bars: thick enough that the 3 x 4 grid prints across the room

GOLD = (1.0, 0.80, 0.54)    # every lamp in the room: pale gold (never the signal's orange)
DAY = (0.24, 0.46, 1.0)     # sky light: blue, in every shade (on cream plaster it reads as slate blue)
SUN_RGB = (1.0, 0.82, 0.58) # the late sun, low and gold (redder, it turned the oak into the signal's orange)
BOUNCE = (1.0, 0.76, 0.50)  # what the sun sends back up off the oak and the carpet
WALNUT = (0.335, 0.215, 0.105)    # the millwork (bench, tables, rails, public benches): honey oak, more yellow than orange
PANEL = (0.135, 0.036, 0.020)     # the panelling (back and side walls, the bar's and boxes' insets): polished mahogany,
                                  # darker and redder than the millwork, so the bench and the rails stand off the wall
                                  # and pale text can lie on it
CREAM = (0.70, 0.59, 0.41)        # the painted walls

SUN_AIR = 62.0              # what the haze sees of the sun (see sun())
SUN = dict(strength=18.0, elev=12.0, azim=28.0, angle=0.4)   # azim: degrees the beam turns from -X toward +Y; a
                            # small disc (0.4 deg) so the window bars print; low enough that window 2's top panes land
                            # above the bench cap on the boarding behind the judge's chair
WIN_FILL = 260.0            # sky fill behind each window (W)
# the sky seen through the glass, from the horizon up: straw, rose, blue
SKY = ((0.0, (2.90, 2.05, 1.15)), (0.22, (2.60, 1.75, 1.20)), (0.48, (1.35, 1.45, 1.75)), (1.0, (0.36, 0.72, 1.70)))
SKY_X = 46.0                # the sky plane, far out; bare trees and a low roofline stand in front of it
GALLERY_CANS = {-2.8: (0.46, 0.26, 0.26, 0.20), -5.0: (0.52, 0.24, 0.22, 0.14), -7.2: (0.0, 0.10, 0.10, 0.06)}
CAN_W = 1600.0              # a lit downlight (spot, W)
# the walnut's figure: soft streaks 2-5 cm across, stretched 20:1 along each board, soft wandering latewood lines,
# per-board tone 15 % (the old 11 mm rings aliased into fine vertical streaks on the bench fascia), a satin lacquer
WOOD = dict(contrast=0.6, rough=(0.28, 0.46), coat=0.38, tone_var=0.15, figure=0.035, stretch=20.0)
TOP_ROUGH = (0.30, 0.50)    # the table and desk tops: worn satin driven by the grain, faint lacquer scratches
TOP = dict(WOOD, rough=TOP_ROUGH, kick=0.0, grain_rough=True, scratch=1.0)
OAK = dict(contrast=0.62, rough=(0.30, 0.48), coat=0.30, tone_var=0.15, figure=0.03, stretch=20.0)

M = {}
LIGHTS = {}
LENS = {}           # light name -> the downlight lens material it shines through
CEILING = []


# ---------------------------------------------------------------- helpers
def materials():
    if M:
        return M
    M.update(
        wal=mt.veneer("honey oak", WALNUT, "Z", **WOOD),
        wal_h=mt.veneer("honey oak along", WALNUT, "X", **WOOD),
        wal_y=mt.veneer("honey oak across", WALNUT, "Y", **WOOD),
        top=mt.veneer("honey oak top", tuple(c * 1.08 for c in WALNUT), "X", **TOP),
        top_y=mt.veneer("honey oak top across", tuple(c * 1.08 for c in WALNUT), "Y", **TOP),
        oak=mt.veneer("mahogany", PANEL, "Z", **OAK),
        oak_h=mt.veneer("mahogany along", PANEL, "X", **OAK),
        oak_y=mt.veneer("mahogany across", PANEL, "Y", **OAK),
        leaf=mt.veneer("mahogany leaves", PANEL, "Z", **dict(OAK, tone_var=0.06)),
        backing=mt.satin("reveal black", (0.018, 0.008, 0.005), rough=(0.6, 0.75)),
        plinth=mt.satin("plinth", (0.045, 0.016, 0.009), rough=(0.45, 0.6), grime=0.3),
        wall=mt.plaster("wall plaster", CREAM),
        jamb=mt.plaster("jamb plaster", (0.76, 0.66, 0.48), grime=0.12, bump=0.03),
        ceil=mt.plaster("ceiling plaster", (0.72, 0.62, 0.45), grime=0.15, bump=0.03),
        carpet=mt.carpet("well carpet", (0.245, 0.021, 0.034)),
        runner=mt.carpet("aisle runner", (0.205, 0.015, 0.032), tile=0.6),
        dais_carpet=mt.carpet("dais carpet", (0.150, 0.012, 0.026)),
        grille=mt.dark_metal("grille"),
        speaker=mt.satin("speaker", (0.085, 0.040, 0.022), rough=(0.5, 0.65)),
        laptop=mt.satin("laptop shell", (0.09, 0.092, 0.095), rough=(0.32, 0.45), metal=0.7),
        tumbler=mt.clear_glass("clear glass", 1.5, 0.02),
        water=mt.clear_glass("water", 1.33, 0.0),
        leather=mt.leather("chair leather"),
        screen=mt.screen_off("screen off"),
        kit=mt.satin("kit plastic", (0.022, 0.022, 0.024), rough=(0.4, 0.55), spec=0.4),
        silhouette=mt.matte("outside brick", (0.05, 0.02, 0.015), air=(0.30, 0.135, 0.120)),
        branch=mt.matte("outside branches", (0.03, 0.02, 0.015), air=(0.135, 0.070, 0.062)),
        card=mt.satin("folder card", (0.030, 0.075, 0.230), rough=(0.7, 0.85), spec=0.25),
        bronze=mt.dark_metal("bronze"),
        frame=mt.satin("window frame", (0.060, 0.034, 0.020), rough=(0.3, 0.45), metal=0.6),
        sill=mt.blank_panel("stone sill", (0.52, 0.42, 0.28)),
        trim=mt.dark_metal("downlight trim"),
        bezel=mt.satin("bezel", (0.012, 0.012, 0.013), rough=(0.4, 0.55)),
        lens_off=mt.satin("downlight lens off", (0.16, 0.12, 0.07), rough=(0.25, 0.35)),
        dome=mt.glass("dome glass", (0.25, 0.26, 0.28)),
        white=mt.satin("white plastic", (0.62, 0.55, 0.42), rough=(0.4, 0.5)),
        pane=mt.glass("window glass", (0.9, 0.93, 0.95), refl=0.06, vary=0.14),
        shade=mt.shade("roller shade"),
        paper=mt.blank_panel("blank pad", (0.76, 0.64, 0.40)),
        green_glass=mt.lamp_glass("green lamp glass", (0.05, 0.62, 0.17), 1.7),
        globe=mt.glow("lamp globe", GOLD, 5.5),
    )
    return M


def box(name, size, loc, m, bevel=0.0, rot=(0, 0, 0), segs=3, parent=None):
    ob = sk.box(name, size, loc, m, bevel=bevel, rot=rot)
    if bevel:
        bv = ob.modifiers["bevel"]
        bv.segments, bv.limit_method = segs, "ANGLE"
        bv.angle_limit = math.radians(40)
        bv.harden_normals = True
    if parent is not None:
        ob.parent = parent
    return ob


def span(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0, segs=3):
    """A box given by its extents."""
    return box(name, (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m,
               bevel=bevel, segs=segs)


def mesh_obj(name, bm, m, smooth=False):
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


def area(name, loc, size, energy, colour=GOLD, spread=180, rot=(0, 0, 0), camera=False):
    li = sk.area_light(name, loc, size, energy, colour, spread_deg=spread, rot=rot)
    li.visible_camera = camera
    LIGHTS[name] = li
    return li


def aim_rot(frm, to):
    """Rotation that points a light's -Z from `frm` toward `to`."""
    return (Vector(to) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()


def spot(name, loc, target, energy, colour, size_deg, blend, radius=0.1):
    li = bpy.data.lights.new(name, "SPOT")
    li.energy, li.color = energy, colour
    li.spot_size, li.spot_blend = math.radians(size_deg), blend
    li.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler = loc, aim_rot(loc, target)
    ob.visible_camera = False
    LIGHTS[name] = ob
    return ob


def instance(src, name, loc, turn_deg):
    """A linked copy of a loaded prop (its holder and meshes; the mesh data and textures are shared)."""
    objs = [src] + list(src.children_recursive)
    copies = {}
    for o in objs:
        c = o.copy()
        c.name = f"{name}_{o.name}"
        bpy.context.scene.collection.objects.link(c)
        copies[o] = c
    for o, c in copies.items():
        if o.parent in copies:
            c.parent = copies[o.parent]
            c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    h = copies[src]
    h.location = loc
    h.rotation_euler = (0, 0, math.radians(turn_deg))
    return h


def boards(prefix, x0, x1, yf, z0, z1, m, width=0.56, thick=0.035, gap=0.008, axis="x", sign=-1, bevel=0.003):
    """A run of vertical boards whose show face is the plane `yf` (axis "x": boards along X, facing `sign`*Y) or
    x = `yf` (axis "y": along Y, facing `sign`*X), between a0 = x0 and a1 = x1, from z0 to z1; separated by reveals
    (the backing behind shows through). Returns the boards."""
    n = max(1, round((x1 - x0) / width))
    w = (x1 - x0) / n
    out = []
    for i in range(n):
        a = x0 + w * (i + 0.5)
        c = yf - sign * thick / 2
        if axis == "x":
            out.append(box(f"{prefix}{i}", (w - gap, thick, z1 - z0), (a, c, (z0 + z1) / 2), m, bevel=bevel))
        else:
            out.append(box(f"{prefix}{i}", (thick, w - gap, z1 - z0), (c, a, (z0 + z1) / 2), m, bevel=bevel))
    return out


def frame_panel(prefix, a0, a1, fixed, z0, z1, axis, m_panel, m_rail, post=0.07, cap=0.1, cap_t=0.045, cap_off=0.0,
                cap_len=None):
    """A frame-and-panel run along `axis` ("x": from x=a0 to a1 at y=fixed; "y": along Y at x=fixed): a dark kick, a
    bottom rail, a recessed panel, and a bevelled cap rail on top. Posts are built separately."""
    parts = []
    L = a1 - a0
    c = (a0 + a1) / 2

    def bx(n, along, across, zz0, zz1, m, bev, off=0.0):
        if axis == "x":
            return box(n, (along, across, zz1 - zz0), (c, fixed + off, (zz0 + zz1) / 2), m, bevel=bev)
        return box(n, (across, along, zz1 - zz0), (fixed + off, c, (zz0 + zz1) / 2), m, bevel=bev)
    parts.append(bx(f"{prefix}_kick", L, 0.03, z0, z0 + 0.07, materials()["plinth"], 0.003))
    parts.append(bx(f"{prefix}_rail", L, 0.045, z0 + 0.07, z0 + 0.14, m_rail, 0.005))
    parts.append(bx(f"{prefix}_panel", L, 0.025, z0 + 0.14, z1 - cap_t - 0.06, m_panel, 0.004))
    parts.append(bx(f"{prefix}_toprail", L, 0.045, z1 - cap_t - 0.06, z1 - cap_t, m_rail, 0.005))
    parts.append(bx(f"{prefix}_cap", cap_len or L + 0.02, cap, z1 - cap_t, z1, m_rail, 0.013, off=cap_off))
    return parts


# ---------------------------------------------------------------- shell
def shell():
    m = materials()
    # floor and ceiling overlap into the walls (no seam for the sun to leak through)
    span("floor", -XW - T, XW + T, Y0 - T, Y1 + T, -0.1, 0.0, m["carpet"])
    span("wall_back", -XW - T, XW + T, Y1, Y1 + T, -0.1, H + 0.1, m["wall"])
    span("wall_front", -XW - T, XW + T, Y0 - T, Y0, -0.1, H + 0.1, m["wall"])
    span("wall_l", -XW - T, -XW, Y0, Y1, -0.1, H + 0.1, m["wall"])
    # the right wall built round the windows
    xa, xb = XW, XW + T
    span("wall_r_low", xa, xb, Y0, Y1, -0.1, WIN_Z[0], m["wall"])
    span("wall_r_high", xa, xb, Y0, Y1, WIN_Z[1], H + 0.1, m["wall"])
    ys = sorted(WIN_Y + (WIN_G[0],))
    edges = [Y0] + [v for y in ys for v in (y - WIN_W / 2, y + WIN_W / 2)] + [Y1]
    for i in range(0, len(edges), 2):
        span(f"wall_r_pier{i}", xa, xb, edges[i], edges[i + 1], WIN_Z[0], WIN_Z[1], m["wall"])
    for j, y in enumerate(WIN_Y):
        window(f"win{j}", y, SHADE[j])
    window("win_g", *WIN_G)
    # the sky the windows look onto: one tall plane far outside the right wall, brightest at the horizon, seen only by
    # the camera and in reflections (it lights nothing and casts no shadow: the sun and the sky fills do the lighting)
    sky = box("sky", (0.01, 220.0, 70.0), (SKY_X, 60.0, 30.0), mt.sky("sky", SKY, 1.0, 15.0))
    outside_only(sky)
    outside()
    ceiling()
    wainscot()
    pilasters()
    sun()


def outside_only(ob):
    """Something outside the windows: seen by the camera, never lighting or shadowing the room."""
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_volume_scatter = False
    return ob


def tree(name, base, height, seed, m):
    """A bare November tree as one dark mesh: a trunk splitting into tapering branches, five generations deep."""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()

    def limb(p, d, length, r, gen):
        q = p + d * length
        rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mat = rot.copy()
        mat.translation = (p + q) / 2
        bmesh.ops.create_cone(bm, cap_ends=False, segments=6, radius1=r, radius2=r * 0.68, depth=length, matrix=mat)
        if gen >= 5 or r < 0.012:
            return
        n = 2 if gen < 2 else rnd.choice((2, 3))
        for _ in range(n):
            ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.0)).normalized()
            ang = math.radians(rnd.uniform(22, 48))
            nd = (d * math.cos(ang) + ax * math.sin(ang)).normalized()
            nd.z = max(nd.z, 0.15)
            limb(q, nd.normalized(), length * rnd.uniform(0.62, 0.8), r * 0.68, gen + 1)
    limb(Vector(base), Vector((0.0, 0.0, 1.0)), height * 0.32, 0.32, 0)
    return outside_only(mesh_obj(name, bm, m))


def outside():
    """What the windows look onto, in silhouette against the sky: two bare trees across the street and the long low
    roofline of a building beyond them, with a plain cornice band (no signs, nothing legible). They stand where the
    wide's view through the windows goes (toward +X and +Y), not across the sun's path (toward +X and -Y)."""
    m = materials()["silhouette"]
    outside_only(span("out_roof", 30.0, 44.0, 4.0, 90.0, -1.0, 3.6, m))
    outside_only(span("out_cornice", 29.6, 44.0, 4.0, 90.0, 3.6, 3.95, m))
    outside_only(span("out_parapet", 30.2, 44.0, 4.0, 90.0, 3.95, 4.25, m))
    b = materials()["branch"]
    tree("out_tree0", (18.0, 10.5, 0.0), 13.0, 3, b)
    tree("out_tree1", (21.0, 21.0, 0.0), 11.5, 11, b)


def sun():
    """The low November sun, late and gold: from outside the right wall, the beam turned SUN['azim'] degrees from -X toward +Y,
    SUN['elev'] degrees down. It reaches the room only through the windows."""
    e, a = math.radians(SUN["elev"]), math.radians(SUN["azim"])
    d = Vector((-math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), -math.sin(e)))
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color = SUN["strength"], SUN_RGB
    li.angle = math.radians(SUN["angle"])
    ob = bpy.data.objects.new("sun", li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (XW + 6.0, 0.0, 6.0)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    LIGHTS["sun"] = ob
    # the same sun once more for the air alone (it lights no surface), stronger: the shafts stand out in the dusty air while
    # the patches on the oak stay below the glare that turned them orange
    air = bpy.data.lights.new("sun_air", "SUN")
    air.energy, air.color, air.angle = SUN_AIR, (1.0, 0.80, 0.53), li.angle
    oa = bpy.data.objects.new("sun_air", air)
    bpy.context.scene.collection.objects.link(oa)
    oa.location, oa.rotation_euler = ob.location, ob.rotation_euler
    ob.visible_volume_scatter = False
    oa.visible_diffuse = oa.visible_glossy = oa.visible_transmission = False
    LIGHTS["sun_air"] = oa
    return ob


def window(name, y, shade_frac):
    """A tall window in the right wall: clear glass near the outer face at the end of a 0.35 m reveal lined in paler
    plaster, a slim dark steel frame of three lights by four (its bars throw the grid of shadows across the room), an
    interior stone sill, and a roller shade part-lowered inside the head. Its light: the sun through the glass, and a
    weak sky fill just outside it."""
    m = materials()
    z0, z1 = WIN_Z
    h = z1 - z0
    xg = XW + T - 0.06
    f = MULLION   # outer frame
    bar = MULLION   # glazing bars
    inner = WIN_W - 0.02 - 2 * f
    # twelve panes, each its own sheet (a little apart in tint and reflection)
    pw, ph = inner / 3, (h - 2 * f) / 4
    for i in range(3):
        for k in range(4):
            g = box(f"{name}_glass{i}{k}", (0.008, pw, ph), (xg, y - inner / 2 + pw * (i + 0.5),
                                                              z0 + f + ph * (k + 0.5)), m["pane"],
                    rot=(0, math.radians(((i * 5 + k * 3) % 7 - 3) * 0.12),
                         math.radians(((i * 3 + k * 5) % 7 - 3) * 0.15)))   # old glass, each pane a hair askew
            g.visible_shadow = False
    xa, xb = XW, XW + T - 0.065
    for k, yy in enumerate((y - WIN_W / 2 + 0.005, y + WIN_W / 2 - 0.005)):
        span(f"{name}_jamb{k}", xa, xb, yy - 0.005, yy + 0.005, z0, z1, m["jamb"])
    span(f"{name}_head", xa, xb, y - WIN_W / 2, y + WIN_W / 2, z1 - 0.01, z1, m["jamb"])
    xf = xg - 0.035
    members = [(f, h, y - WIN_W / 2 + 0.01 + f / 2, (z0 + z1) / 2), (f, h, y + WIN_W / 2 - 0.01 - f / 2, (z0 + z1) / 2),
               (WIN_W - 0.02, f, y, z0 + f / 2), (WIN_W - 0.02, f, y, z1 - 0.01 - f / 2)]
    for k in (1, 2):                                      # two mullions: three lights across
        members.append((bar, h, y - inner / 2 + inner * k / 3, (z0 + z1) / 2))
    for k in (1, 2, 3):                                   # three transoms: four lights up
        members.append((WIN_W - 0.02, bar, y, z0 + f + (h - 2 * f) * k / 4))
    for k, (sy, sz, cy, cz) in enumerate(members):
        box(f"{name}_frame{k}", (0.05, sy, sz), (xf, cy, cz), m["frame"], bevel=0.004, segs=2)
    box(f"{name}_sill", (T + 0.06, WIN_W + 0.1, 0.05), (XW + T / 2 - 0.03, y, z0 - 0.02), m["sill"], bevel=0.01)
    # the roller shade: a fabric sheet hanging inside the reveal from a head box, a dark bottom bar
    if shade_frac > 0:
        sh = h * shade_frac
        xs = XW + 0.06
        shade = box(f"{name}_shade", (0.004, WIN_W - 0.04, sh), (xs, y, z1 - sh / 2), m["shade"])
        if shade_frac >= 1.0:
            shade.visible_shadow = False      # its fill stands just inside it
        box(f"{name}_shade_bar", (0.022, WIN_W - 0.03, 0.03), (xs, y, z1 - sh - 0.012), m["frame"], bevel=0.006)
        box(f"{name}_shade_box", (0.09, WIN_W + 0.02, 0.1), (XW + 0.05, y, z1 - 0.045), m["frame"], bevel=0.008)
    # the sky's light: a weak, broad fill just outside the glass, into the room (a window whose shade is fully down:
    # the light through the shade, a softer fill just inside it)
    if shade_frac >= 1.0:
        src = (XW - 0.02, y, (z0 + z1) / 2)
        area(f"{name}_sky", src, (WIN_W - 0.1, h - 0.1), WIN_FILL * GALLERY_FILL, DAY, spread=160,
             rot=aim_rot(src, (-10.0, y + 1.0, (z0 + z1) / 2 - 2.5)))
    else:
        src = (XW + T + 0.12, y, (z0 + z1) / 2)
        area(f"{name}_sky", src, (WIN_W - 0.1, h - 0.1), WIN_FILL, DAY, spread=150,
             rot=aim_rot(src, (-10.0, y, (z0 + z1) / 2 - 1.5)))


def aim_sun(elev=None):
    """Turn both suns to `elev` degrees (SUN['elev'] if None): the wide's stands a little higher, so its patches stay under the
    oak rail and the plain wall above it is lit by the room's lamps alone."""
    e, a = math.radians(SUN["elev"] if elev is None else elev), math.radians(SUN["azim"])
    d = Vector((-math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), -math.sin(e)))
    for n in ("sun", "sun_air"):
        LIGHTS[n].rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def ceiling():
    m = materials()
    c = span("ceiling", -XW - T, XW + T, Y0 - T, Y1 + T, H, H + 0.12, m["ceil"])
    CEILING.append(c)
    for n, (x0, x1, y0, y1) in (("bulk_l", (-XW, -XW + BULK_W, Y0, Y1)), ("bulk_r", (XW - BULK_W, XW, Y0, Y1)),
                                ("bulk_f", (-XW + BULK_W, XW - BULK_W, Y0, Y0 + BULK_W))):
        CEILING.append(span(n, x0, x1, y0, y1, BULK, H, m["ceil"], bevel=0.012))
    # recessed downlights: a grid over the room; only the pair in front of the bench burns full, the rest are off
    lit = {(-1.2, 3.75): 1.0, (1.2, 3.75): 1.0}
    # and, dimmed, those over the public benches: warm pools down the rows against the blue walls
    lit.update({(x, y): w for y, row in GALLERY_CANS.items() for x, w in zip((-3.6, -1.2, 1.2, 3.6), row)})
    for y in (-7.2, -5.0, -2.8, -0.6, 1.6, 3.75, 6.0):
        for x in (-3.6, -1.2, 1.2, 3.6):
            level = lit.get((x, y), 0.0)
            downlight(f"can_{x:+.1f}_{y:+.1f}", x, y, level)
    # a linear wall-washer: a slot in the ceiling WASH_Y in front of the bench wall. It lights the plain mahogany evenly from
    # its top to the rail, at about 30 degrees, so the letters that stand on it are lit on their faces and shade the wood
    slot = box("washer_slot", (9.6, 0.05, 0.012), (0, Y1 - WASH_Y, H - 0.004), mt.glow("washer lens", GOLD, 1.6))
    CEILING.append(slot)
    src = (0, Y1 - WASH_Y, H - 0.03)
    area("washer", src, (9.4, 0.05), WASHER, GOLD, spread=120, rot=aim_rot(src, (0, Y1, 2.7)))


def downlight(name, x, y, level, size_deg=56, blend=0.65):
    """A recessed round downlight: a satin trim ring, a lens (glowing when lit, dark glass when off) and, when lit, its
    spot straight down (tipped a little toward the bench)."""
    m = materials()
    ring = sk.cyl(f"{name}_trim", 0.095, 0.02, (x, y, H - 0.01), m["trim"], verts=48)
    if level > 0:
        lens_m = mt.glow(f"{name} lens", GOLD, 18.0 * level)
    else:
        lens_m = m["lens_off"]
    lens = sk.cyl(f"{name}_lens", 0.072, 0.01, (x, y, H - 0.017), lens_m, verts=48)
    CEILING.extend([ring, lens])
    if level > 0:
        li = spot(name, (x, y, H - 0.04), (x * 0.9, y + 0.5, 0.0), CAN_W * level, GOLD, size_deg, blend, radius=0.06)
        LENS[name] = lens_m
        return li
    return None


def wainscot():
    """Smoked-oak boards to 1.1 m on the side and gallery walls, a cap rail, a dark skirting. The right wall's runs stop
    at the jamb of the jury-room door."""
    m = materials()
    top = 1.1
    for s, side in ((-1, "l"), (1, "r")):
        runs = [(Y0 + 0.02, SIDE_DOOR_Y - 0.6), (SIDE_DOOR_Y + 0.6, Y1 - 0.02)] if s > 0 else [(Y0 + 0.02, Y1 - 0.02)]
        for k, (a0, a1) in enumerate(runs):
            if a1 - a0 < 0.1:
                continue
            xf = s * (XW - 0.03)
            span(f"wain_{side}{k}_back", s * XW, s * (XW - 0.01), a0, a1, 0.0, top, m["backing"])
            boards(f"wain_{side}{k}_b", a0, a1, xf, 0.12, top - 0.04, m["oak"], width=0.9, thick=0.02, axis="y", sign=-s)
            xa, xb = sorted((s * XW, s * (XW - 0.045)))
            span(f"wain_{side}{k}_cap", xa, xb, a0, a1, top - 0.04, top, m["oak_y"], bevel=0.008)
            xa, xb = sorted((s * XW, s * (XW - 0.028)))
            span(f"wain_{side}{k}_skirt", xa, xb, a0, a1, 0.0, 0.12, m["plinth"], bevel=0.003)
    span("wain_f_back", -XW, XW, Y0, Y0 + 0.01, 0.0, top, m["backing"])
    boards("wain_f_b", -XW + 0.02, XW - 0.02, Y0 + 0.03, 0.12, top - 0.04, m["oak"], width=0.9, thick=0.02, sign=1)
    span("wain_f_cap", -XW, XW, Y0, Y0 + 0.045, top - 0.04, top, m["oak_h"], bevel=0.008)
    span("wain_f_skirt", -XW, XW, Y0, Y0 + 0.028, 0.0, 0.12, m["plinth"], bevel=0.003)


PIL_L = (-7.0, -3.8, -0.6, 2.6, 5.8)      # pilasters on the left wall (y)
PIL_R = (-8.1, -5.47, -0.55, 2.75)         # and on the right wall, between the windows


def pilasters():
    """Shallow smoked-oak pilasters from the wainscot cap to the soffit, a plain capital block under it, so the long
    side walls read in bays (and the sun's patches fall across their edges)."""
    m = materials()
    for s, ys in ((-1, PIL_L), (1, PIL_R)):
        for k, y in enumerate(ys):
            xa, xb = sorted((s * XW, s * (XW - 0.07)))
            span(f"pil_{s:+d}{k}", xa, xb, y - 0.16, y + 0.16, 1.1, BULK - 0.14, m["oak"], bevel=0.008)
            xa, xb = sorted((s * XW, s * (XW - 0.1)))
            span(f"pil_{s:+d}{k}_cap", xa, xb, y - 0.2, y + 0.2, BULK - 0.14, BULK, m["oak_y"], bevel=0.01)
    # the cornice under the soffit along both side walls
    for s, side in ((-1, "l"), (1, "r")):
        xa, xb = sorted((s * XW, s * (XW - 0.04)))
        span(f"cornice_{side}", xa, xb, Y0, Y1, BULK - 0.1, BULK, m["oak_y"], bevel=0.006)


# ---------------------------------------------------------------- the bench end
SIDE_DOOR_Y = 6.45      # the jury-room door in the right wall, behind the jury box


RAIL_Z = (2.40, 2.50)       # the oak rail across the bench wall, over the doors and the judge's chair
LEAF_Y = Y1 - 0.075         # the show face of the plain wall above it


def back_wall():
    """The bench wall in two storeys. Below the oak rail: mahogany boards, the centre section behind the judge a little proud
    between two oak pilasters, the door to chambers on the left. Above it, wall to wall and up to the ceiling: broad plain
    mahogany leaves, no emblem and no field for one, the calmest and darkest surface of the room (the wide's words stand here,
    words_on_wall())."""
    m = materials()
    yb = Y1 - 0.01
    z1 = RAIL_Z[0]
    span("bw_backing", -XW, XW, Y1 - 0.012, Y1, 0, H, m["backing"])
    door_x = (-4.95, -4.0)
    boards("bw_bl", -XW + 0.02, door_x[0] - 0.12, yb - 0.003, 0.0, z1, m["oak"], width=0.6, thick=0.03)
    boards("bw_bm", door_x[1] + 0.12, -2.75, yb - 0.003, 0.0, z1, m["oak"], width=0.6, thick=0.03)
    boards("bw_br", 2.75, XW - 0.02, yb - 0.003, 0.0, z1, m["oak"], width=0.6, thick=0.03)
    span("bw_lintel", door_x[0] - 0.12, door_x[1] + 0.12, yb - 0.033, yb, 2.33, z1, m["oak"], bevel=0.003)
    # the centre section
    span("feat_back", -2.75, 2.75, yb - 0.04, yb, 0.0, z1, m["backing"])
    boards("feat_b", -2.45, 2.45, yb - 0.09, 0.0, z1, m["oak"], width=0.49, thick=0.035)
    for k, (x0, x1) in enumerate(((-2.75, -2.45), (2.45, 2.75))):
        span(f"feat_pilaster{k}", x0, x1, yb - 0.14, yb, 0.0, z1, m["wal"], bevel=0.01)
    # the rail, a brass line let into it, and the plain wall above under a slim oak cornice
    span("bw_rail", -XW, XW, yb - 0.175, yb, z1, RAIL_Z[1], m["wal_h"], bevel=0.012)
    span("bw_rail_line", -XW, XW, yb - 0.179, yb - 0.17, z1 + 0.030, z1 + 0.042, m["bronze"], bevel=0.002)
    boards("bw_leaf", -XW + 0.004, XW - 0.004, LEAF_Y, RAIL_Z[1], H - 0.10, m["leaf"], width=1.2, thick=0.04, gap=0.0035, bevel=0.0015)
    span("bw_cornice", -XW + BULK_W, XW - BULK_W, yb - 0.13, yb, H - 0.10, H, m["wal_h"], bevel=0.010)
    judges_door(door_x)


WORDS_AT = (-3.0, 5.0)      # the top left corner of the words on the plain wall (x, z)
WORDS = (("NOVEMBER 10, 2026", 0.58), ("Indicted on one count:", 0.338, 0.690), ("transportation of a minor with intent", 0.338, 0.495),
         ("to engage in criminal sexual activity", 0.338, 0.495))     # capital height, metres down from the line above


def words_on_wall():
    """The day and the charge in cast letters on the plain mahogany over the bench: the date, and under it, smaller, the
    count, broken where a reader pauses. Hidden until the camera `wide_word` asks for them (words.show)."""
    import words
    return words.wall("court_words", WORDS, (WORDS_AT[0], LEAF_Y, WORDS_AT[1]), (1, 0, 0), (0, 0, 1), depth=0.10, bevel=0.012, gap=0.085,
                      material=mt.letter_enamel())


def door_leaf(name, cx, cy, w, h, facing, m_leaf, m_frame):
    """A flush door with a slim architrave, a lever handle and a kick plate. `facing`: the room direction ('-y' or
    '-x')."""
    m = materials()
    if facing == "-y":
        span(f"{name}_leaf", cx - w / 2, cx + w / 2, cy - 0.045, cy, 0.0, h, m_leaf, bevel=0.004)
        for k, (x0, x1, z0, z1) in enumerate(((cx - w / 2 - 0.07, cx - w / 2, 0, h + 0.07),
                                              (cx + w / 2, cx + w / 2 + 0.07, 0, h + 0.07),
                                              (cx - w / 2 - 0.07, cx + w / 2 + 0.07, h, h + 0.07))):
            span(f"{name}_arch{k}", x0, x1, cy - 0.07, cy, z0, z1, m_frame, bevel=0.006)
        hx, hy = cx + w / 2 - 0.09, cy - 0.06
        sk.cyl(f"{name}_rose", 0.026, 0.012, (hx, cy - 0.051, 1.02), m["bronze"], rot=(math.pi / 2, 0, 0), verts=32)
        box(f"{name}_lever", (0.13, 0.018, 0.018), (hx - 0.055, hy - 0.01, 1.02), m["bronze"], bevel=0.007)
        span(f"{name}_kick", cx - w / 2 + 0.02, cx + w / 2 - 0.02, cy - 0.05, cy - 0.044, 0.02, 0.24, m["bronze"],
             bevel=0.002)
    else:
        s = 1 if cx > 0 else -1
        span(f"{name}_leaf", cx - s * 0.045, cx, cy - w / 2, cy + w / 2, 0.0, h, m_leaf, bevel=0.004)
        for k, (y0, y1, z0, z1) in enumerate(((cy - w / 2 - 0.07, cy - w / 2, 0, h + 0.07),
                                              (cy + w / 2, cy + w / 2 + 0.07, 0, h + 0.07),
                                              (cy - w / 2 - 0.07, cy + w / 2 + 0.07, h, h + 0.07))):
            span(f"{name}_arch{k}", cx - s * 0.07, cx, y0, y1, z0, z1, m_frame, bevel=0.006)
        hy = cy + w / 2 - 0.09
        sk.cyl(f"{name}_rose", 0.026, 0.012, (cx - s * 0.051, hy, 1.02), m["bronze"], rot=(0, math.pi / 2, 0), verts=32)
        box(f"{name}_lever", (0.018, 0.13, 0.018), (cx - s * 0.07, hy - 0.055, 1.02), m["bronze"], bevel=0.007)
        span(f"{name}_kick", cx - s * 0.05, cx - s * 0.044, cy - w / 2 + 0.02, cy + w / 2 - 0.02, 0.02, 0.24,
             m["bronze"], bevel=0.002)


def judges_door(door_x):
    m = materials()
    cx, w = (door_x[0] + door_x[1]) / 2, door_x[1] - door_x[0]
    door_leaf("judges_door", cx, Y1 - 0.01, w, 2.25, "-y", m["oak"], m["oak"])


def dais():
    """The judge's platform across the bench end, carpeted, a walnut riser and nose; two steps up at its left end
    (from the door to chambers)."""
    m = materials()
    x = DAIS_X
    yf = BENCH_Y + 0.02
    span("dais_body", -x - 0.6, x, yf, Y1, 0.0, DAIS_Z - 0.012, m["plinth"])
    span("dais_carpet", -x - 0.6, x, yf, Y1 - 0.01, DAIS_Z - 0.012, DAIS_Z, m["dais_carpet"], bevel=0.004)
    for s in (-1, 1):
        a0, a1 = sorted((s * BENCH_X, s * x if s > 0 else -x - 0.6))
        span(f"dais_riser{s:+d}", a0, a1, yf - 0.02, yf, 0.0, DAIS_Z - 0.012, m["wal"], bevel=0.004)
        span(f"dais_nose{s:+d}", a0, a1, yf - 0.035, yf + 0.03, DAIS_Z - 0.03, DAIS_Z, m["wal_h"], bevel=0.008)
    # the steps at the left end, running back toward the wall
    for k in range(2):
        z = 0.185 * (k + 1)
        span(f"dais_step{k}", -x - 0.6 - 0.62 + k * 0.31, -x - 0.6, yf + 0.3, yf + 1.5, 0.0, z - 0.012, m["wal"],
             bevel=0.004)
        span(f"dais_tread{k}", -x - 0.6 - 0.635 + k * 0.31, -x - 0.6, yf + 0.3, yf + 1.5, z - 0.03, z, m["wal_y"],
             bevel=0.008)
    span("dais_end", -x - 0.62, -x - 0.6, yf, Y1, 0.0, DAIS_Z - 0.012, m["wal"], bevel=0.003)


def bench():
    """The judge's bench: wings and a centre section that steps forward, each a boarded walnut fascia over a dark
    recessed plinth, with a thick bevelled cap; end returns; the work surface behind the cap, a step lower."""
    m = materials()
    segs = [(-BENCH_X, -CENTRE_X, BENCH_Y), (-CENTRE_X, CENTRE_X, BENCH_Y - CENTRE_OUT), (CENTRE_X, BENCH_X, BENCH_Y)]
    top = CAP_Z - 0.06
    stile = 0.05
    for i, (x0, x1, yf) in enumerate(segs):
        span(f"bench_back{i}", x0, x1, yf + 0.035, yf + 0.06, 0.0, top, m["backing"])
        span(f"bench_plinth{i}", x0, x1, yf + 0.035, yf + 0.08, 0.0, 0.1, m["plinth"])
        b0 = x0 + stile if i == 1 else (x0 if i == 0 else x0 - 0.004)
        b1 = x1 - stile if i == 1 else (x1 + 0.004 if i == 0 else x1)
        boards(f"bench_b{i}_", b0, b1, yf, 0.1, top - 0.1, m["wal"], width=0.42 if i == 1 else 0.52, thick=0.035,
               bevel=0.0035)
        # a frieze rail under the cap, the boards stop under it
        span(f"bench_frieze{i}", x0 + (stile if i == 1 else 0.0), x1 - (stile if i == 1 else 0.0), yf - 0.012, yf + 0.04,
             top - 0.1, top, m["wal_h"], bevel=0.005)
        ox0 = x0 - 0.025 if i in (0, 1) else x0
        ox1 = x1 + 0.025 if i in (1, 2) else x1
        span(f"bench_cap{i}", ox0, ox1, yf - 0.03, yf + 0.34, top, CAP_Z + (0.004 if i == 1 else 0.0), m["top"],
             bevel=0.012)
        span(f"bench_line{i}", x0, x1, yf - 0.016, yf + 0.01, top - 0.022, top - 0.012, m["bronze"], bevel=0.002)
    for s in (-1, 1):
        xa, xb = sorted((s * CENTRE_X, s * (CENTRE_X - stile)))
        span(f"bench_ret{s:+d}", xa, xb, BENCH_Y - CENTRE_OUT - 0.012, BENCH_Y + 0.03, 0.1, top, m["wal"], bevel=0.006)
        span(f"bench_retplinth{s:+d}", xa + 0.01 * (s < 0), xb - 0.01 * (s > 0), BENCH_Y - CENTRE_OUT + 0.035,
             BENCH_Y + 0.03, 0.0, 0.1, m["plinth"])
        xa, xb = sorted((s * BENCH_X, s * (BENCH_X - 0.04)))
        span(f"bench_end{s:+d}", xa, xb, BENCH_Y, BENCH_Y + 0.9, 0.1, top, m["wal"], bevel=0.004)
        span(f"bench_endplinth{s:+d}", xa, xb, BENCH_Y + 0.04, BENCH_Y + 0.9, 0.0, 0.1, m["plinth"])
        xa, xb = sorted((s * (BENCH_X + 0.025), s * (BENCH_X - 0.06)))
        span(f"bench_endcap{s:+d}", xa, xb, BENCH_Y + 0.3, BENCH_Y + 0.92, top, CAP_Z, m["top_y"], bevel=0.012)
    span("bench_desk", -BENCH_X + 0.03, BENCH_X - 0.03, BENCH_Y + 0.3, BENCH_Y + 0.92, DESK_Z - 0.035, DESK_Z,
         m["top"], bevel=0.006)


def judge_chair_and_mic():
    """One tall judge's chair, empty, turned a few degrees off square; a gooseneck microphone on the desk to its
    right, its head toward the chair. The chair prop faces +X in its file: turn -90 faces the room (-Y). The
    microphone at turn 0 points its head toward +Y."""
    chair = props.load("judge-chair", size=JUDGE_H, axis="z", loc=(JUDGE[0], JUDGE[1], DAIS_Z), turn_deg=-90 - 4.0,
                       sat=0.5, val=0.6, rough_add=0.2)
    leather_chair(chair)
    mic = props.load("microphone", size=0.45, axis="z", loc=(JUDGE[0] + 0.3, BENCH_Y + 0.5, DESK_Z), turn_deg=-10,
                     sat=0.5, rough_add=0.1)
    return chair, mic


def leather_chair(holder):
    """Re-surface the chair prop's upholstery as dark leather (value 0.05, roughness 0.55): the jury chairs under the
    windows read as white plastic. Its metal parts (a material whose base is metallic) keep their own surface. The
    instances share these materials, so every chair in the room follows."""
    lea = materials()["leather"]
    seen = {}
    for o in [holder] + list(holder.children_recursive):
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            mat = slot.material
            if mat is None:
                continue
            if mat.name not in seen:
                b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.use_nodes else None
                metal = b is not None and not b.inputs["Metallic"].is_linked and b.inputs["Metallic"].default_value > 0.5
                seen[mat.name] = mat if metal else lea
                print(f"COURT chair material {mat.name}: {'kept (metal)' if metal else 'leather'}", flush=True)
            slot.material = seen[mat.name]


def witness_box(chair_src, mic_src):
    """The witness box at the bench's right end, a step up: a panelled front and side with a cap and a narrow ledge, an
    empty chair inside turned toward the well, a microphone on the ledge."""
    m = materials()
    x0, x1, y0, y1 = WITNESS
    z = 0.3
    span("wit_plat", x0, x1, y0, y1, 0.0, z, m["wal_h"], bevel=0.008)
    span("wit_platkick", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, -0.01, 0.03, m["plinth"])
    p = 0.07
    for k, (x, y) in enumerate(((x0 + p / 2, y0 + p / 2), (x1 - p / 2, y0 + p / 2), (x0 + p / 2, y1 - p / 2))):
        box(f"wit_post{k}", (p, p, 1.06), (x, y, z + 0.53), m["wal"], bevel=0.007)
    frame_panel("wit_front", x0 + p, x1 - p, y0 + p / 2, z, z + 1.05, "x", m["oak"], m["wal_h"], cap=0.16, cap_off=0.03)
    frame_panel("wit_side", y0 + p, y1 - p, x0 + p / 2, z, z + 1.05, "y", m["oak"], m["wal_y"], cap=0.1)
    ch = instance(chair_src, "witness_chair", (x0 + 0.55, y0 + 0.55, z), 180 + 32)
    ch.scale = tuple(v * 0.72 for v in ch.scale)
    instance(mic_src, "witness_mic", (x0 + 0.32, y0 + 0.08, z + 1.05), 90 + 40)


def jury_box(chair_src):
    """The jury box along the right wall: a front tier and a raised back tier, a panelled front to the well with a
    cap, panelled ends, twelve empty chairs in two rows facing the well."""
    m = materials()
    xf, ya, yb = JURY
    xw = XW - 0.02
    span("jury_tier0", xf, xw, ya, yb, 0.0, 0.12, m["dais_carpet"], bevel=0.004)
    span("jury_tier1", xf + 0.9, xw, ya, yb, 0.0, 0.42, m["dais_carpet"], bevel=0.004)
    span("jury_riser", xf + 0.9 - 0.02, xf + 0.9, ya, yb, 0.12, 0.42, m["wal"], bevel=0.003)
    p = 0.08
    for k, y in enumerate((ya + p / 2, yb - p / 2)):
        box(f"jury_post{k}", (p, p, 1.08), (xf + p / 2, y, 0.54), m["wal"], bevel=0.007)
    frame_panel("jury_front", ya + p, yb - p, xf + 0.02, 0.0, 1.05, "y", m["oak"], m["wal_y"], cap=0.14, cap_off=0.03)
    for k, y in enumerate((ya + 0.02, yb - 0.02)):
        frame_panel(f"jury_end{k}", xf + p, xw, y, 0.0, 1.05, "x", m["wal"], m["wal_h"])
    k = 0
    for row, (x, z) in enumerate(((xf + 0.5, 0.12), (xf + 1.38, 0.42))):
        for i in range(6):
            y = ya + 0.36 + i * (yb - ya - 0.72) / 5
            t = 180 + ((i * 7 + row * 3) % 5 - 2) * 2.5        # a few degrees out of line, as chairs are left
            ch = instance(chair_src, f"jury_chair{k}", (x + ((i + row) % 3 - 1) * 0.02, y, z), t)
            ch.scale = tuple(v * 0.72 for v in ch.scale)
            k += 1


def table(prefix, x0, x1, y0, y1, m):
    """A counsel table facing the bench: a thick bevelled walnut top, a boarded modesty panel on its bench side, two
    slab ends standing on dark plinths (the side toward the chairs open for the knees)."""
    z = TABLE_Z
    span(f"{prefix}_top", x0, x1, y0, y1, z - 0.045, z, m["top"], bevel=0.01)
    boards(f"{prefix}_front", x0 + 0.08, x1 - 0.08, y1 - 0.012, 0.12, z - 0.045, m["wal"], width=0.55, thick=0.025,
           sign=1, bevel=0.003)
    span(f"{prefix}_frontback", x0 + 0.08, x1 - 0.08, y1 - 0.06, y1 - 0.037, 0.12, z - 0.045, m["backing"])
    span(f"{prefix}_apron", x0 + 0.08, x1 - 0.08, y0 + 0.06, y0 + 0.085, z - 0.13, z - 0.045, m["wal_h"], bevel=0.003)
    for k, x in enumerate((x0 + 0.06, x1 - 0.06)):
        span(f"{prefix}_end{k}", x - 0.03, x + 0.03, y0 + 0.05, y1 - 0.04, 0.05, z - 0.045, m["wal"], bevel=0.006)
        span(f"{prefix}_foot{k}", x - 0.035, x + 0.035, y0 + 0.07, y1 - 0.06, 0.0, 0.05, m["plinth"], bevel=0.003)
    span(f"{prefix}_plinth", x0 + 0.1, x1 - 0.1, y1 - 0.08, y1 - 0.05, 0.0, 0.12, m["plinth"])


def lectern(mic_src):
    """The lectern between the counsel tables, facing the bench: a panelled walnut pedestal on a dark plinth, a flat
    rail across its far edge carrying a gooseneck microphone, and a reading board sloping down from it toward the
    speaker's side (-Y), with a lip at its front edge."""
    m = materials()
    cx, cy = LECTERN
    w, d = 0.56, 0.44
    span("lect_plinth", cx - w / 2 + 0.02, cx + w / 2 - 0.02, cy - d / 2 + 0.02, cy + d / 2 - 0.02, 0.0, 0.08, m["plinth"],
         bevel=0.004)
    span("lect_body", cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, 0.08, 0.98, m["wal"], bevel=0.012)
    for k, (x0, x1, y0, y1) in enumerate(((cx - w / 2 + 0.06, cx + w / 2 - 0.06, cy - d / 2 - 0.006, cy - d / 2 + 0.002),
                                          (cx - w / 2 + 0.06, cx + w / 2 - 0.06, cy + d / 2 - 0.002, cy + d / 2 + 0.006))):
        span(f"lect_inset{k}", x0, x1, y0, y1, 0.2, 0.86, m["wal_h"], bevel=0.003)
    yr0, yr1 = cy + d / 2 - 0.1, cy + d / 2 + 0.04
    span("lect_rail", cx - w / 2 - 0.04, cx + w / 2 + 0.04, yr0, yr1, 0.98, 1.13, m["wal_h"], bevel=0.008)
    yf = cy - d / 2 - 0.05                 # the board's front edge
    zf, zr = 1.02, 1.12                    # its top surface at the front and where it meets the rail
    run = yr0 - yf
    tilt = math.atan2(zr - zf, run)
    ln = math.hypot(run, zr - zf)
    t = 0.035
    top = box("lect_top", (w + 0.08, ln, t), (cx, (yf + yr0) / 2, (zf + zr) / 2 - t / 2 * math.cos(tilt)), m["top_y"],
              bevel=0.006, rot=(tilt, 0, 0))
    box("lect_lip", (w + 0.06, 0.02, 0.028), (cx, yf + 0.012, zf + 0.008), m["wal_h"], bevel=0.004, rot=(tilt, 0, 0))
    instance(mic_src, "lect_mic", (cx + 0.15, yr1 - 0.06, 1.13), 180 + 8)
    return top


def tables(chair_src, mic_src):
    """The two counsel tables and their chairs (counsel chairs a size down from the judge's), the defence table's
    microphone, a closed folder and a glass of water; the prosecution table bare but for its microphone and a closed
    pad; the lectern between them. One defence chair is pushed in, the other pulled out and turned toward the aisle."""
    m = materials()
    table("def", *DEF, m)
    table("pro", *PRO, m)
    lectern(mic_src)
    seats = DEF_SEATS + (("pro0", (1.55, PRO[2] - 0.4), 90 + 2.0), ("pro1", (2.55, PRO[2] - 0.44), 90 - 4.0))
    out = {}
    for n, (x, y), t in seats:
        ch = instance(chair_src, f"chair_{n}", (x, y, 0.0), t)
        ch.scale = tuple(v * 0.8 for v in ch.scale)
        out[n] = ch
    instance(mic_src, "def_mic", (-1.75, 0.25, TABLE_Z), 180 - 12)
    instance(mic_src, "pro_mic", (1.9, 0.22, TABLE_Z), 180 + 10)
    tumbler("def_glass", (-1.24, 0.04, TABLE_Z))
    folder_and_pen("def_case", (-1.55, -0.14, TABLE_Z), 7.0)
    for k, (x, y) in enumerate(((-2.4, 0.42), (-1.45, 0.42), (1.7, 0.42), (2.65, 0.42))):
        grommet(f"grommet{k}", x, y, TABLE_Z)
    # a blank legal pad on the prosecution table, square to its edge (nothing written)
    box("pro_pad", (0.216, 0.297, 0.006), (2.35, 0.02, TABLE_Z + 0.003), m["paper"], bevel=0.0015,
        rot=(0, 0, math.radians(3)))
    return out


def lathe(name, profile, loc, m, segs=48):
    """A solid of revolution round Z from a closed (r, z) profile (outer wall up, inner wall down), smooth shaded."""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    edges = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.spin(bm, geom=vs + edges, cent=(0, 0, 0), axis=(0, 0, 1), steps=segs, angle=math.radians(360),
                   use_merge=True, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, m, smooth=True)
    ob.location = loc
    return ob


def tumbler(name, loc):
    """A plain glass tumbler, a third full of water: a hollow wall 3 mm thick, a 9 mm base, a rounded lip; the water
    a hair inside the wall."""
    m = materials()
    prof = [(0.0, 0.0), (0.031, 0.0), (0.0335, 0.004), (0.0345, 0.104), (0.0335, 0.1055), (0.0315, 0.104),
            (0.0305, 0.009), (0.0, 0.009)]
    lathe(f"{name}_glass", prof, loc, m["tumbler"])
    x, y, z = loc
    sk.cyl(f"{name}_water", 0.0298, 0.032, (x, y, z + 0.0095 + 0.016), m["water"], verts=40, r2=0.0301)


def carafe(name, loc):
    """A plain glass water carafe, half full: a rounded body narrowing to a neck with a small lip."""
    m = materials()
    t = 0.0025
    outer = [(0.0, 0.0), (0.052, 0.0), (0.058, 0.01), (0.06, 0.1), (0.05, 0.15), (0.032, 0.185), (0.028, 0.225),
             (0.031, 0.235)]
    inner = [(0.031 - t, 0.235), (0.028 - t, 0.225), (0.032 - t, 0.185), (0.05 - t, 0.15), (0.06 - t, 0.1),
             (0.058 - t, 0.012), (0.052 - t, 0.006), (0.0, 0.006)]
    lathe(f"{name}_glass", outer + inner, loc, m["tumbler"])
    x, y, z = loc
    sk.cyl(f"{name}_water", 0.0565, 0.09, (x, y, z + 0.0065 + 0.045), m["water"], verts=48)


def folder_and_pen(name, loc, turn_deg):
    """A closed blank case folder (dark card covers, the paper inside showing only as a pale edge) and a pen lying
    beside it. Nothing written, nothing printed."""
    m = materials()
    x, y, z = loc
    rot = (0, 0, math.radians(turn_deg))
    c, s_ = math.cos(rot[2]), math.sin(rot[2])
    w, d = 0.31, 0.24
    box(f"{name}_back", (w, d, 0.0015), (x, y, z + 0.00075), m["card"], bevel=0.0006, rot=rot)
    box(f"{name}_paper", (w - 0.012, d - 0.01, 0.009), (x - 0.002 * c, y - 0.002 * s_, z + 0.006), m["paper"],
        bevel=0.0015, rot=rot)
    box(f"{name}_front", (w - 0.004, d, 0.0015), (x + 0.002 * c, y + 0.002 * s_, z + 0.0113), m["card"], bevel=0.0006,
        rot=(math.radians(0.4), 0, rot[2]))
    # the pen: a slim dark barrel with a satin clip end, lying at an angle beside the folder
    px, py = x + 0.21 * c - 0.03 * s_, y + 0.21 * s_ + 0.03 * c
    pr = (0, math.radians(90), math.radians(turn_deg + 78))
    sk.cyl(f"{name}_pen", 0.0048, 0.138, (px, py, z + 0.0048), m["kit"], rot=pr, verts=20)
    ca, sa = math.cos(pr[2]), math.sin(pr[2])
    sk.cyl(f"{name}_pen_cap", 0.0052, 0.04, (px + 0.05 * ca, py + 0.05 * sa, z + 0.0052), m["bronze"], rot=pr, verts=20)


def grommet(name, x, y, z):
    """A cable grommet let into a table top: a dark ring, flush, its cap closed."""
    m = materials()
    sk.cyl(f"{name}_ring", 0.032, 0.004, (x, y, z + 0.0008), m["kit"], verts=40)
    sk.cyl(f"{name}_cap", 0.025, 0.004, (x, y, z + 0.0012), m["plinth"], verts=40)


# ---------------------------------------------------------------- bar and gallery
def bar():
    """The bar between the well and the public: frame-and-panel runs on posts from the walls to the aisle, and a pair
    of low gates across the aisle, closed."""
    m = materials()
    z0, z1 = 0.0, 0.95
    p = 0.08
    for s in (-1, 1):
        a_in, a_out = 0.8, XW
        xs = [a_in + p / 2]
        n = math.ceil((a_out - a_in) / 1.3)
        step = (a_out - p / 2 - xs[0]) / n
        xs += [xs[0] + step * (k + 1) for k in range(n)]
        for k, x in enumerate(xs):
            box(f"bar_post{s:+d}{k}", (p, p, z1 + 0.03), (s * x, BAR_Y, (z1 + 0.03) / 2), m["wal"], bevel=0.007)
            box(f"bar_finial{s:+d}{k}", (p + 0.014, p + 0.014, 0.025), (s * x, BAR_Y, z1 + 0.0425), m["wal_h"],
                bevel=0.008)
        for k, (xa, xb) in enumerate(zip(xs, xs[1:])):
            a0, a1 = sorted((s * (xa + p / 2), s * (xb - p / 2)))
            frame_panel(f"bar_run{s:+d}{k}", a0, a1, BAR_Y, z0, z1, "x", m["oak"], m["wal_h"])
        # a brass rail over the bar's cap, on a short bracket at each post
        rail = sk.cyl(f"bar_brass{s:+d}", 0.013, xs[-1] - xs[0], (s * (xs[0] + xs[-1]) / 2, BAR_Y, z1 + 0.125), m["bronze"],
                      rot=(0, math.pi / 2, 0), verts=24)
        for k, x in enumerate(xs):
            sk.cyl(f"bar_bracket{s:+d}{k}", 0.008, 0.075, (s * x, BAR_Y, z1 + 0.09), m["bronze"], verts=16)
            sk.sphere(f"bar_ball{s:+d}{k}", 0.021, (s * x, BAR_Y, z1 + 0.125), m["bronze"], segs=24)
        # the gate leaf on this side of the aisle, closed (a hair open on the right)
        g0, g1 = sorted((s * 0.012, s * (0.8 - 0.008)))
        leaf = []
        for k, (x0, x1, zz0, zz1) in enumerate(((g0, g0 + 0.06, 0.05, z1 - 0.06), (g1 - 0.06, g1, 0.05, z1 - 0.06),
                                                (g0 + 0.06, g1 - 0.06, 0.05, 0.15),
                                                (g0 + 0.06, g1 - 0.06, z1 - 0.14, z1 - 0.06))):
            leaf.append(span(f"bar_gate{s:+d}_frame{k}", x0, x1, BAR_Y - 0.022, BAR_Y + 0.022, zz0, zz1, m["wal"],
                             bevel=0.005))
        leaf.append(span(f"bar_gate{s:+d}_panel", g0 + 0.06, g1 - 0.06, BAR_Y - 0.012, BAR_Y + 0.012, 0.15, z1 - 0.14,
                         m["oak"], bevel=0.003))
        hx = s * (0.8 - 0.012)
        pivot = bpy.data.objects.new(f"bar_gate{s:+d}_hinge", None)
        bpy.context.scene.collection.objects.link(pivot)
        pivot.location = (hx, BAR_Y, 0.0)
        bpy.context.view_layer.update()
        for o in leaf:
            o.parent = pivot
            o.matrix_parent_inverse = pivot.matrix_world.inverted()
        pivot.rotation_euler.z = math.radians(-s * (6.0 if s > 0 else 0.0))
        for k, z in enumerate((0.25, z1 - 0.2)):
            sk.cyl(f"bar_hinge{s:+d}{k}", 0.011, 0.09, (hx, BAR_Y - 0.026, z), m["bronze"], verts=20)


# the end panels' profile (y, z) in the pew's frame: the seat's end covered to 0.48 m, then a straight slope up to
# the top of the back
END_PROFILE = ((-0.33, 0.04), (0.22, 0.04), (0.22, 0.48), (-0.19, 0.915), (-0.33, 0.915))


def end_panel(name, x, m):
    """One 30 mm end panel with the sloped profile, bevelled 6 mm all round."""
    bm = bmesh.new()
    t = 0.015
    a = [bm.verts.new((x - t, y, z)) for y, z in END_PROFILE]
    b = [bm.verts.new((x + t, y, z)) for y, z in END_PROFILE]
    n = len(END_PROFILE)
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, m)
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.006, 3, "ANGLE"
    bv.angle_limit = math.radians(30)
    bv.harden_normals = True
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def pew(name, cx, cy, m_end, m_slat, turn=0.0):
    """A public bench (from the last film): plain 30 mm end panels on a dark plinth with 6 mm bevels and a softened
    top, a centre support, a seat of three slats at 0.45 m, a front apron, a back of two slats reclined 10 deg up to
    0.88 m, a rail along the foot of the back. Faces +Y (the bench); built round its own empty."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (cx, cy, 0.0)
    root.rotation_euler.z = math.radians(turn)
    parts = []
    L = PEW_L
    for k, x in enumerate((-L / 2 + 0.015, L / 2 - 0.015)):
        parts.append(end_panel(f"{name}_end{k}", x, m_end))
        parts.append(box(f"{name}_foot{k}", (0.026, 0.54, 0.04), (x, -0.05, 0.02), materials()["plinth"], bevel=0.002))
    parts.append(box(f"{name}_mid", (0.03, 0.4, 0.38), (0.0, -0.01, 0.06 + 0.19), m_end, bevel=0.005))
    parts.append(box(f"{name}_midfoot", (0.026, 0.38, 0.06), (0.0, -0.01, 0.03), materials()["plinth"], bevel=0.002))
    for k, y in enumerate((0.14, 0.006, -0.128)):
        parts.append(box(f"{name}_seat{k}", (L - 0.03, 0.12, 0.03), (0.0, y, 0.435), m_slat, bevel=0.004))
    parts.append(box(f"{name}_apron", (L - 0.03, 0.022, 0.07), (0.0, 0.185, 0.385), m_slat, bevel=0.003))
    parts.append(box(f"{name}_rail", (L - 0.03, 0.025, 0.06), (0.0, -0.22, 0.12), m_slat, bevel=0.003))
    tilt = math.radians(10)
    for k, zc in enumerate((0.62, 0.79)):
        y = -0.2 - (zc - 0.47) * math.tan(tilt)
        parts.append(box(f"{name}_back{k}", (L - 0.03, 0.025, 0.14), (0.0, y, zc), m_slat, bevel=0.004,
                         rot=(tilt, 0, 0)))
    parts.append(box(f"{name}_backrail", (L - 0.03, 0.03, 0.035), (0.0, -0.2 - 0.41 * math.tan(tilt), 0.885),
                     m_slat, bevel=0.008, rot=(tilt, 0, 0)))
    for o in parts:
        o.parent = root
    return root


PEW_TONE = (1.0, 0.95, 0.9, 0.85)   # per row, front to back: the rows nearest the wide camera a shade darker


def gallery():
    """The public benches: two blocks of two either side of the centre aisle, four rows deep, empty."""
    for r, tone in enumerate(PEW_TONE):
        M[f"pew_end{r}"] = mt.veneer(f"honey oak row{r}", tuple(c * tone for c in WALNUT), "Z", **WOOD)
        M[f"pew_slat{r}"] = mt.veneer(f"honey oak along row{r}", tuple(c * tone for c in WALNUT), "X", **WOOD)
    k = 0
    for r, y in enumerate(ROWS):
        for c, x in enumerate(PEW_X):
            jitter = ((r * 7 + c * 3) % 5 - 2) * 0.35
            pew(f"pew{k}", x + ((r + c) % 3 - 1) * 0.008, y + ((r * 3 + c) % 4 - 1.5) * 0.008,
                M[f"pew_end{r}"], M[f"pew_slat{r}"], jitter)
            k += 1


# ---------------------------------------------------------------- fills
RIM_GALLERY = 170.0     # W: the blue glint along the pew rails and seat noses in the wide
LEFT_BOUNCE = 8.0      # W: the sky's bounce on the left wall (it was a black band in the wide)
RIM_CHAIR = 15.0        # W: behind the pulled-out defence chair, so its backrest outline reads in the table close
SUN_BOUNCE = 105.0      # W: the sun's patches sent back up from the floor and the oak: warm on the ceiling and walls
GALLERY_BACK = 270.0    # W: the lamps by the rear doors and the cream rear wall, on the backs of the public benches
WASHER, WASH_Y = 270.0, 2.5    # W, and how far in front of the bench wall the washer's slot runs (m)


def fills():
    """What the windows and the sun give the room by bounce, each fill placed for one job: blue from the sky, warm from the
    sun's patches. Invisible to the camera; the stage turns each one off for the cameras it does not serve."""
    src = (5.45, -5.4, 2.4)
    area("rim_gallery", src, (0.6, 3.0), RIM_GALLERY, DAY, spread=120, rot=aim_rot(src, (-4.0, -5.9, 0.7)))
    src = (-4.2, -3.6, 2.9)
    area("left_bounce", src, (1.0, 3.0), LEFT_BOUNCE, DAY, spread=150, rot=aim_rot(src, (-XW, -3.6, 1.9)))
    src = (-1.62, -0.72, 1.18)
    area("rim_chair", src, (0.3, 1.0), RIM_CHAIR, DAY, spread=110, rot=aim_rot(src, (-1.15, -1.6, 0.85)))
    src = (-0.6, 1.6, 1.35)
    area("sun_bounce", src, (5.0, 4.0), SUN_BOUNCE, BOUNCE, spread=170, rot=aim_rot(src, (-0.2, 1.7, 9.0)))
    src = (0.6, -8.2, 2.9)
    area("gallery_back", src, (7.0, 1.6), GALLERY_BACK, (1.0, 0.80, 0.58), spread=150, rot=aim_rot(src, (0.6, -4.6, 0.6)))
    for n in ("rim_gallery", "left_bounce", "rim_chair", "sun_bounce", "gallery_back"):
        LIGHTS[n].visible_glossy = n == "rim_gallery"
        LIGHTS[n].visible_volume_scatter = False
    # the plaster of the left wall faces the windows and nothing warm: kept out of the warm fills, so it stays blue shade
    # (blue and gold in equal parts cancel to grey on cream paint)
    for n in ("sun_bounce", "gallery_back"):
        leave_out(LIGHTS[n], ("wall_l", "bulk_l"))


def leave_out(light, names):
    """The light does not reach these objects (light linking, all others stay lit)."""
    c = bpy.data.collections.new(f"{light.name} leaves out")
    for n in names:
        c.objects.link(bpy.data.objects[n])
    light.light_linking.receiver_collection = c
    for k in range(len(c.objects)):
        c.collection_objects[k].light_linking.link_state = "EXCLUDE"


# ---------------------------------------------------------------- brass lamps and the dust in the sun
def bench_lamp(name, loc, turn_deg, watts=5.0):
    """A brass desk lamp with a green glass shade: a round foot, a column, a long half-round shade glowing from inside."""
    m = materials()
    x, y, z = loc
    t = math.radians(turn_deg)
    prof = [(0.0, 0.0), (0.082, 0.0), (0.085, 0.006), (0.078, 0.014), (0.040, 0.022), (0.016, 0.040), (0.0, 0.044)]
    lathe(f"{name}_foot", prof, loc, m["bronze"])
    sk.cyl(f"{name}_column", 0.009, 0.30, (x, y, z + 0.18), m["bronze"], verts=20)
    bm = bmesh.new()
    rows = []
    L, W, Hh = 0.27, 0.15, 0.085
    for i in range(33):
        u = -1 + i / 16
        k = 0.12 + 0.88 * max(0.0, 1 - abs(u) ** 5) ** 0.42
        rows.append([bm.verts.new((u * L / 2, W / 2 * math.sin(v), Hh * math.cos(v) * k)) for v in
                     (math.radians(-88 + 11 * j) for j in range(17))])
    for a, b in zip(rows, rows[1:]):
        for j in range(16):
            bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
    sh = mesh_obj(f"{name}_shade", bm, m["green_glass"], smooth=True)
    sh.location, sh.rotation_euler = (x, y, z + 0.315), (math.radians(-6), 0, t)
    so = sh.modifiers.new("shell", "SOLIDIFY")
    so.thickness = 0.003
    sk.sphere(f"{name}_knob", 0.012, (x, y, z + 0.315 + Hh + 0.008), m["bronze"], segs=20)
    li = bpy.data.lights.new(f"{name}_light", "POINT")
    li.energy, li.color, li.shadow_soft_size = watts, GOLD, 0.02
    ob = bpy.data.objects.new(f"{name}_light", li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (x, y, z + 0.325)
    ob.visible_camera = False
    LIGHTS[f"{name}_light"] = ob
    return sh


def sconce(name, loc, normal, watts=9.0):
    """A brass wall lamp: a back plate, a short arm, a cup and a round opal globe burning pale gold."""
    m = materials()
    p, n = Vector(loc), Vector(normal)
    q = n.to_track_quat("Z", "Y").to_euler()
    sk.cyl(f"{name}_plate", 0.058, 0.014, tuple(p + n * 0.007), m["bronze"], rot=q, verts=40)
    sk.cyl(f"{name}_arm", 0.010, 0.15, tuple(p + n * 0.08), m["bronze"], rot=q, verts=20)
    c = p + n * 0.155
    lathe(f"{name}_cup", [(0.0, -0.012), (0.018, -0.012), (0.045, 0.030), (0.041, 0.030), (0.0, 0.004)], tuple(c), m["bronze"])
    g = sk.sphere(f"{name}_globe", 0.078, tuple(c + Vector((0, 0, 0.092))), m["globe"], segs=40)
    g.visible_shadow = False
    li = bpy.data.lights.new(f"{name}_light", "POINT")
    li.energy, li.color, li.shadow_soft_size = watts, GOLD, 0.078
    ob = bpy.data.objects.new(f"{name}_light", li)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = c + Vector((0, 0, 0.092))
    ob.visible_camera = False
    LIGHTS[f"{name}_light"] = ob
    return g


def brass_lamps():
    bench_lamp("bench_lamp", (2.24, BENCH_Y + 0.15, CAP_Z), -4.0)
    bench_lamp("clerk_lamp", (CLERK[0] - 0.02, CLERK[1] - 0.18, TABLE_Z), 6.0, 3.0)
    sconce("sconce_back", (4.6, Y1 - 0.045, 1.80), (0.0, -1.0, 0.0))
    sconce("sconce_left", (-3.32, Y1 - 0.045, 1.80), (0.0, -1.0, 0.0))
    sconce("sconce_pier", (XW - 0.005, 5.38, 2.55), (-1.0, 0.0, 0.0))


def dust(count=1500, seed=5):
    """Dust hanging in the room: motes of 2-4 mm in one mesh; only those in the sun's shafts light up."""
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    for _ in range(count):
        p = Vector((rnd.uniform(-5.4, 5.6), rnd.uniform(-3.4, 7.0), rnd.uniform(0.7, 4.4)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rnd.choice((0.0012, 0.0014, 0.0017, 0.0022)), matrix=Matrix.Translation(p))
    ob = mesh_obj("dust", bm, mt.satin("dust", (0.80, 0.70, 0.52), rough=(0.8, 0.9)), smooth=True)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return ob


# ---------------------------------------------------------------- dressing
def cctv(name, xyz):
    m = materials()
    x, y, z = xyz
    b = sk.cyl(name + "_base", 0.075, 0.022, (x, y, z - 0.011), m["white"], verts=40)
    sk.sphere(name + "_dome", 0.058, (x, y, z - 0.022), m["dome"], segs=40)
    sk.sphere(name + "_eye", 0.03, (x, y, z - 0.04), m["bezel"], segs=24)
    return b


def clerk_desk(chair_src):
    """The clerk's desk on the floor at the foot of the bench, facing the room: a boarded walnut front over a dark
    plinth, ends, a bevelled top; a closed laptop and a closed folder; the clerk's empty chair behind it."""
    m = materials()
    cx, cy = CLERK
    w, d, z = 1.7, 0.66, TABLE_Z
    y0, y1 = cy - d / 2, cy + d / 2
    boards("clerk_b", cx - w / 2 + 0.03, cx + w / 2 - 0.03, y0 + 0.02, 0.1, z - 0.035, m["wal"], width=0.56, thick=0.03)
    span("clerk_back", cx - w / 2 + 0.03, cx + w / 2 - 0.03, y0 + 0.05, y0 + 0.07, 0.0, z - 0.035, m["backing"])
    span("clerk_plinth", cx - w / 2 + 0.03, cx + w / 2 - 0.03, y0 + 0.05, y0 + 0.09, 0.0, 0.1, m["plinth"])
    for s in (-1, 1):
        xa, xb = sorted((cx + s * w / 2, cx + s * (w / 2 - 0.03)))
        span(f"clerk_end{s:+d}", xa, xb, y0 + 0.02, y1 - 0.02, 0.0, z - 0.035, m["wal"], bevel=0.004)
    span("clerk_top", cx - w / 2 - 0.01, cx + w / 2 + 0.01, y0, y1, z - 0.035, z, m["top"], bevel=0.008)
    lx, ly = cx - 0.42, cy + 0.06
    box("laptop_base", (0.33, 0.23, 0.011), (lx, ly, z + 0.0055), m["laptop"], bevel=0.004, rot=(0, 0, math.radians(-6)))
    box("laptop_lid", (0.328, 0.226, 0.006), (lx, ly, z + 0.0145), m["laptop"], bevel=0.0025,
        rot=(0, 0, math.radians(-6)))
    if chair_src is not None:
        ch = instance(chair_src, "clerk_chair", (cx - 0.1, cy + 0.62, 0.0), -90 - 8.0)
        ch.scale = tuple(v * 0.74 for v in ch.scale)


def monitor(name, loc, turn_deg, w=0.5, h=0.3, arm=0.22):
    """A thin flat monitor, switched off, on an articulated arm clamped to the back edge of a desk: a clamp and post,
    two arm links, a small VESA plate; the screen black glass in a 12 mm bezel, its back a dark shell. `loc` is the
    clamp on the desk top; the screen faces `turn_deg` (0: +Y)."""
    m = materials()
    x, y, z = loc
    t = math.radians(turn_deg)
    fx, fy = -math.sin(t), math.cos(t)          # facing
    rot = (0, 0, t)
    box(f"{name}_clamp", (0.07, 0.08, 0.03), (x, y, z + 0.015), m["kit"], bevel=0.004, rot=rot)
    sk.cyl(f"{name}_post", 0.014, 0.2, (x, y, z + 0.13), m["kit"], verts=20)
    a1 = Vector((x, y, z + 0.22))
    a2 = a1 + Vector((fx, fy, 0)) * arm + Vector((0, 0, 0.04))
    for k, (p0, p1) in enumerate(((a1, a2), (a2, a2 + Vector((fx, fy, 0)) * 0.08))):
        d = p1 - p0
        q = d.to_track_quat("Z", "Y").to_euler()
        sk.cyl(f"{name}_arm{k}", 0.011, d.length, (p0 + p1) / 2, m["kit"], rot=q, verts=16)
        sk.cyl(f"{name}_joint{k}", 0.016, 0.03, p0, m["kit"], verts=20)
    c = a2 + Vector((fx, fy, 0)) * 0.1 + Vector((0, 0, 0.04))
    tilt = math.radians(6)              # tipped back a little, toward a seated eye
    box(f"{name}_shell", (w, 0.022, h), (c.x - fx * 0.004, c.y - fy * 0.004, c.z), m["kit"], bevel=0.004,
        rot=(tilt, 0, t))
    scr = box(f"{name}_screen", (w - 0.024, 0.002, h - 0.024), (c.x + fx * 0.0075, c.y + fy * 0.0075, c.z), m["screen"],
              rot=(tilt, 0, t))
    box(f"{name}_vesa", (0.1, 0.03, 0.1), (c.x - fx * 0.025, c.y - fy * 0.025, c.z), m["kit"], bevel=0.003,
        rot=(tilt, 0, t))
    return scr


def doc_camera(name, loc, turn_deg):
    """A document camera at the clerk's station, folded half up: a flat base, a hinged column, a head with its lens
    looking down at the base. Dark plastic, no markings."""
    m = materials()
    x, y, z = loc
    t = math.radians(turn_deg)
    fx, fy = -math.sin(t), math.cos(t)
    box(f"{name}_base", (0.28, 0.24, 0.025), (x, y, z + 0.0125), m["kit"], bevel=0.006, rot=(0, 0, t))
    hx, hy = x - fx * 0.1, y - fy * 0.1
    p0 = Vector((hx, hy, z + 0.03))
    p1 = p0 + Vector((fx * 0.05, fy * 0.05, 0.34))
    d = p1 - p0
    sk.cyl(f"{name}_column", 0.017, d.length, (p0 + p1) / 2, m["kit"], rot=d.to_track_quat("Z", "Y").to_euler(), verts=20)
    sk.cyl(f"{name}_hinge", 0.022, 0.05, p0 + Vector((0, 0, 0.01)), m["kit"], rot=(0, math.pi / 2, t), verts=20)
    p2 = p1 + Vector((fx * 0.13, fy * 0.13, -0.01))
    box(f"{name}_head", (0.07, 0.17, 0.045), ((p1 + p2) / 2), m["kit"], bevel=0.008, rot=(0, 0, t))
    sk.cyl(f"{name}_lens", 0.016, 0.012, p2 - Vector((fx * 0.03, fy * 0.03, 0.028)), m["screen"], verts=24)


def dressing(chair_src=None):
    m = materials()
    door_leaf("jury_door", XW - 0.005, SIDE_DOOR_Y, 0.95, 2.25, "-x", m["oak"], m["oak"])
    # the working kit, all switched off and blank: a monitor at the clerk's desk (facing the clerk) and one on the
    # judge's desk at the bench's left end (facing the judge), a document camera at the clerk's station, a water
    # carafe and a glass on the bench cap beside the chair
    monitor("mon_clerk", (CLERK[0] + 0.25, CLERK[1] - 0.22, TABLE_Z), 8.0)
    monitor("mon_bench", (1.75, BENCH_Y + 0.55, DESK_Z), 67.0, w=0.48, h=0.29, arm=0.16)
    doc_camera("doccam", (CLERK[0] + 0.62, CLERK[1] + 0.05, TABLE_Z), -6.0)
    carafe("bench_carafe", (-0.62, BENCH_Y - CENTRE_OUT + 0.15, CAP_Z + 0.004))
    tumbler("bench_glass", (-0.44, BENCH_Y - CENTRE_OUT + 0.07, CAP_Z + 0.004))
    # a darker carpet runner down the gallery's centre aisle to the gates
    span("runner", -0.62, 0.62, Y0 + 0.3, BAR_Y - 0.08, 0.0, 0.006, m["runner"], bevel=0.002)
    cctv("cctv_l", (-XW + BULK_W - 0.3, Y1 - BULK_W + 0.3, BULK))
    cctv("cctv_g", (XW - BULK_W + 0.3, Y0 + BULK_W - 0.3, BULK))
    folder = props.load("file-folders", size=0.34, axis="long", loc=(CLERK[0] + 0.15, CLERK[1] + 0.02, TABLE_Z),
                        turn_deg=-4.0, sat=0.5, val=0.33, rough_add=0.2)
    clerk_desk(chair_src)
    # the case folders on the defence table, at its far end: seen in the wide, kept just out of the table close (at
    # x -2.55 a pale sliver of them was cut by that frame's left edge)
    instance(folder, "def_folder", (-2.75, 0.1, TABLE_Z), 92.0)
    # speakers high on the side walls beside the bench, tipped down toward the well
    for s in (-1, 1):
        box(f"speaker{s:+d}", (0.17, 0.24, 0.36), (s * (XW - 0.14), 6.35, 3.75), m["speaker"], bevel=0.012,
            rot=(0, math.radians(s * 14), 0))
        box(f"speaker{s:+d}_bracket", (0.08, 0.04, 0.04), (s * (XW - 0.03), 6.35, 3.75), m["bronze"], bevel=0.004)
    # a return-air grille high on the left wall over the gallery
    gx, gy, gz, gw, gh = -XW + 0.012, -5.4, 4.2, 0.9, 0.36
    for k, (y0, y1, z0_, z1_) in enumerate(((gy - gw / 2, gy + gw / 2, gz + gh / 2 - 0.03, gz + gh / 2),
                                           (gy - gw / 2, gy + gw / 2, gz - gh / 2, gz - gh / 2 + 0.03),
                                           (gy - gw / 2, gy - gw / 2 + 0.03, gz - gh / 2, gz + gh / 2),
                                           (gy + gw / 2 - 0.03, gy + gw / 2, gz - gh / 2, gz + gh / 2))):
        span(f"vent_frame{k}", gx - 0.012, gx + 0.012, y0, y1, z0_, z1_, m["grille"], bevel=0.004)
    span("vent_back", gx - 0.012, gx - 0.006, gy - gw / 2, gy + gw / 2, gz - gh / 2, gz + gh / 2, m["backing"])
    for i in range(7):
        z = gz - gh / 2 + 0.05 + i * (gh - 0.1) / 6
        box(f"vent_louvre{i}", (0.004, gw - 0.06, 0.03), (gx + 0.004, gy, z), m["grille"], rot=(0, math.radians(35), 0))
    return folder
