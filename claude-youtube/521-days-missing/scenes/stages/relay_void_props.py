"""relay_void's four objects and the line, at real sizes, built in Python (the laptop is the kit's prop):

- slab():    the generic slab phone (74 x 152 x 8 mm) itself; phone(): it lying face up with its amber light and halo;
             standing_phone(): it upright on its short edge (the `phones` and `phone_one` cameras).
- headset(): an over-ear headset standing on its cushions as if just set down: oval shells, leatherette cushions round
             speaker cloth, steel sliders, forks round the cups, a padded arched band, a boom mic on the left cup.
- handset(): a household cordless handset lying face down (its back up: battery-cover seam, a round ringer grille, a
             stub antenna, two charge contacts), and its empty charging base with a cord running off into the dark.
- laptop():  the kit's laptop prop open, its lid fitted with a blank glowing panel `screen_laptop` (the last film's
             evidence_table fit, copied), unlettered keys over the generated deck.
- line_segment(): one link of the amber line, a flat LED-neon strip lying on the floor.

Nothing carries a logo, a letter or a legible mark. Every object is built at the origin and placed by its holder.
"""
import math

import bpy  # noqa: F401
import bmesh
from mathutils import Matrix, Vector

import props
import setkit as sk
import relay_void_set as st

M = st.M


def _holder(name, loc, turn_deg, parts):
    h = st._link(bpy.data.objects.new(name, None))
    for p in parts:
        p.parent = h
    h.location = loc
    h.rotation_euler = (0, 0, math.radians(turn_deg))
    return h


def sweep(name, path, profile, side, m, caps=True):
    """A tube along `path` (Vectors) with a closed 2D `profile` [(s, n)...]: s along the fixed `side` vector, n along
    the path's normal in the plane (cross(tangent, side))."""
    side = Vector(side).normalized()
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        t = (b - a).normalized()
        nrm = t.cross(side).normalized()
        s2 = nrm.cross(t).normalized()
        rings.append([bm.verts.new(p + s2 * s + nrm * n) for (s, n) in profile])
    k = len(profile)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(k):
            bm.faces.new((r0[j], r0[(j + 1) % k], r1[(j + 1) % k], r1[j]))
    if caps:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return st.mesh_obj(name, bm, m)


def rounded_rect(w, h, r, seg=4):
    """A closed rounded rectangle (w across, h deep, corner r) as 2D points, counter-clockwise."""
    pts = []
    for (cx, cy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180),
                         (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle(r, seg=12):
    return [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]


# ---------------------------------------------------------------- the phone

PHONE = dict(w=0.0742, l=0.1522, d=0.0082, r=0.0115, bezel=0.0036, disp_r=0.0082, hole=0.0019)


def _flat(name, pts, z, m, uv=None):
    """A flat face from 2D points at height z (its UVs over the box `uv` = (w, h) centred on the origin)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for (x, y) in pts], [], [tuple(range(len(pts)))])
    if uv:
        lay = me.uv_layers.new(name="UVMap")
        for lo in me.loops:
            x, y = pts[lo.vertex_index]
            lay.data[lo.index].uv = (x / uv[0] + 0.5, y / uv[1] + 0.5)
    me.materials.append(m)
    return st._link(bpy.data.objects.new(name, me))


def slab(name, screen_material):
    """The film's generic slab phone, face up at the origin (long axis Y, face +Z): a satin metal band with a real
    rounded edge, black cover glass, a display with rounded corners inside an even 3.6 mm bezel, a small camera hole at
    its top, an ear slit in the bezel. No buttons, no logo, no maker's shape. Returns (parts, display)."""
    P = PHONE
    bm = bmesh.new()
    ring = rounded_rect(P["w"], P["l"], P["r"], seg=12)
    bot = [bm.verts.new((x, y, 0.0)) for (x, y) in ring]
    top = [bm.verts.new((x, y, P["d"])) for (x, y) in ring]
    bm.faces.new(bot[::-1])
    ft = bm.faces.new(top)
    ft.material_index = 1
    n = len(ring)
    for i in range(n):
        f = bm.faces.new((bot[i], bot[(i + 1) % n], top[(i + 1) % n], top[i]))
        f.material_index = 2
    body = st.mesh_obj(f"{name}_body", bm, [M["phone frame"], M["phone glass"], M["phone rim"]])
    bv = body.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.0020, 5, "ANGLE"
    bv.angle_limit = math.radians(50)
    bv.material = 2                          # the rounded edge is the band's metal, so it takes the rim light
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    dw, dl = P["w"] - 2 * P["bezel"], P["l"] - 2 * P["bezel"]
    disp = _flat(f"{name}_display", rounded_rect(dw, dl, P["disp_r"], seg=10), P["d"] + 0.0001, screen_material, (dw, dl))
    hole = _flat(f"{name}_hole", [(x, y + dl / 2 - 0.0062) for (x, y) in circle(P["hole"], 28)], P["d"] + 0.00022,
                 M["phone glass"])
    slit = _flat(f"{name}_ear", [(x, y + P["l"] / 2 - 0.0019) for (x, y) in rounded_rect(0.011, 0.0008, 0.0004, 3)],
                 P["d"] + 0.00012, M["handset grille"])
    return [body, disp, hole, slit], disp


CASE = dict(out=0.0019, under=0.0013, lip=0.0009, over=0.0011)   # how far the case stands out, under and over the slab, and
                                                               # how far its lip laps onto the glass


def case(name, m):
    """The soft case on a slab: a shell 1.9 mm thick round its sides and back, a rounded lip that stands 0.9 mm over the glass
    and laps 1.1 mm onto its bezel, so each phone carries its colour from the front, the side and the back. Plain: no
    lettering, no buttons, no camera cut-out (its back is never seen)."""
    P, C = PHONE, CASE
    o, u, d = C["out"], C["under"], P["d"]
    prof = [(o - 0.0012, -u), (o - 0.0004, -u + 0.0003), (o, -u + 0.0012), (o, d - 0.0004), (o - 0.0003, d + 0.0004), (o - 0.0009, d + C["lip"]),
            (-C["over"] + 0.0007, d + C["lip"]), (-C["over"] + 0.0001, d + 0.0005), (-C["over"], d + 0.00005)]
    bm = bmesh.new()
    rings = [[bm.verts.new((x, y, z)) for (x, y) in rounded_rect(P["w"] + 2 * e, P["l"] + 2 * e, P["r"] + e, seg=14)] for (e, z) in prof]
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.mesh_obj(f"{name}_case", bm, m)
    ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    return ob


def phone(loc, turn_deg):
    """The slab phone in its coral case, face up on the floor. Returns (holder, display, light, halo): the display is `screen_phone`'s
    glowing face; the hidden rectangle `screen_phone` (never rendered) keeps the corners for the graphics."""
    P = PHONE
    parts, disp = slab("phone", M["phone_screen"])
    hw, hl = P["w"] / 2 - P["bezel"], P["l"] / 2 - P["bezel"]
    mark = _flat("screen_phone", [(-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl)], 0.0, M["phone_screen"])
    mark.location = (0, 0, P["d"] + 0.0001)
    mark.hide_render = True
    # the display's light: an area the size of the display just above it, facing up into the beam's haze
    li = bpy.data.lights.new("phone_light", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", 2 * hw, 2 * hl
    li.energy, li.color = 1.0, st.SIGNAL
    lo = st._link(bpy.data.objects.new("phone_light", li))
    lo.location, lo.rotation_euler = (0, 0, P["d"] + 0.004), (math.pi, 0, 0)
    lo.visible_camera = lo.visible_glossy = lo.visible_transmission = False
    # the halo: what a lit display throws round itself in a dark room, a soft warm ring on the floor 5-15 cm out
    # (the slab's own edge keeps a thin dark line of contact shadow next to it)
    ha = bpy.data.lights.new("phone_halo", "POINT")
    ha.energy, ha.color, ha.shadow_soft_size = 1.0, st.SIGNAL, 0.02
    ho = st._link(bpy.data.objects.new("phone_halo", ha))
    ho.location = (0, 0, P["d"] + 0.030)
    ho.visible_camera = ho.visible_glossy = ho.visible_transmission = False
    h = _holder("phone", (loc[0], loc[1], loc[2] + CASE["under"]), turn_deg, parts + [case("phone", M["case coral"]), mark, lo, ho])
    return h, disp, lo, ho


def standing_phone(name, loc, turn_deg, lit=True, colour="case coral"):
    """The slab standing upright on its short edge: its face looks along -Y at turn 0, turned by `turn_deg` about Z.
    With `lit`, its display is the glowing one and an area light the size of the display stands 3 mm in front of it for
    what it throws (the floor, the haze). Returns (holder, display, light or None)."""
    P = PHONE
    parts, disp = slab(name, M["phone_screen"] if lit else M["phone glass"])
    parts.append(case(name, M[colour]))
    lo = None
    if lit:
        li = bpy.data.lights.new(f"{name}_spill", "AREA")
        li.shape, li.size, li.size_y = "RECTANGLE", P["w"] - 2 * P["bezel"], P["l"] - 2 * P["bezel"]
        li.energy, li.color = 1.0, st.SIGNAL
        lo = st._link(bpy.data.objects.new(f"{name}_spill", li))
        lo.location, lo.rotation_euler = (0, 0, P["d"] + 0.003), (math.pi, 0, 0)
        lo.visible_camera = lo.visible_glossy = lo.visible_transmission = False
        parts.append(lo)
    h = _holder(name, (loc[0], loc[1], P["l"] / 2 + CASE["out"] - 0.0002), 0.0, parts)
    for p in parts:                          # centred on its thickness, so it stands on its own mark
        p.location.z -= P["d"] / 2
    h.rotation_euler = (math.pi / 2, 0.0, math.radians(turn_deg))
    return h, disp, lo


# ---------------------------------------------------------------- the headset

CUP = dict(x_in=0.074, depth=0.030, ay=0.036, az=0.046, zc=0.050)
BAND = dict(half=0.090, z0=0.128, rise=0.104)


def _oval(ay, az, seg=48):
    return [(ay * math.cos(2 * math.pi * k / seg), az * math.sin(2 * math.pi * k / seg)) for k in range(seg)]


def _cup(side):
    """One ear cup on the +X side (side = 1) or -X (side = -1): the shell, its cushion and the cloth."""
    c = CUP
    x0, x1 = side * c["x_in"], side * (c["x_in"] + c["depth"])
    bm = bmesh.new()
    ov = _oval(c["ay"], c["az"])
    a = [bm.verts.new((x0, y, c["zc"] + z)) for (y, z) in ov]
    b = [bm.verts.new((x1, y, c["zc"] + z)) for (y, z) in ov]
    n = len(ov)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a[::-1])
    fo = bm.faces.new(b)
    # a shallow dome on the outer face: inset and push it out a little
    bmesh.ops.inset_region(bm, faces=[fo], thickness=0.008, depth=0.0)
    bmesh.ops.translate(bm, vec=(side * 0.003, 0, 0), verts=list(fo.verts))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shell = st.mesh_obj(f"headset_shell_{'r' if side > 0 else 'l'}", bm, M["headset shell"])
    st.bevelled(shell, 0.0045, 3, 35)
    # the cushion: an oval torus on the inner face
    R_y, R_z, r_t, r_s = c["ay"] - 0.009, c["az"] - 0.009, 0.0115, 0.010
    xc = side * (c["x_in"] - r_t * 0.95)
    bm = bmesh.new()
    U, V = 48, 14
    grid = []
    for i in range(U):
        u = 2 * math.pi * i / U
        cy, cz = R_y * math.cos(u), R_z * math.sin(u)
        nn = Vector((0.0, math.cos(u) / R_y, math.sin(u) / R_z)).normalized()
        row = []
        for j in range(V):
            v = 2 * math.pi * j / V
            p = Vector((xc, cy, c["zc"] + cz)) + nn * (r_s * math.cos(v)) + Vector((side * r_t * math.sin(v), 0, 0))
            row.append(bm.verts.new(p))
        grid.append(row)
    for i in range(U):
        for j in range(V):
            bm.faces.new((grid[i][j], grid[(i + 1) % U][j], grid[(i + 1) % U][(j + 1) % V], grid[i][(j + 1) % V]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cushion = st.mesh_obj(f"headset_cushion_{'r' if side > 0 else 'l'}", bm, M["cushion leatherette"])
    # the cloth over the driver, set back inside the cushion
    bm = bmesh.new()
    ov = _oval(R_y - 0.002, R_z - 0.002, 32)
    vs = [bm.verts.new((side * (c["x_in"] - 0.002), y, c["zc"] + z)) for (y, z) in ov]
    bm.faces.new(vs if side < 0 else vs[::-1])
    cloth = st.mesh_obj(f"headset_cloth_{'r' if side > 0 else 'l'}", bm, M["speaker cloth"], smooth=False)
    # the fork round the cup's upper half (pivots at the front and back) and the steel slider up to the band
    xm = side * (c["x_in"] + c["depth"] * 0.45)
    Ry, Rz = c["ay"] + 0.0065, c["az"] + 0.0065
    path = [Vector((xm, Ry * math.cos(math.radians(t)), c["zc"] + Rz * math.sin(math.radians(t))))
            for t in range(-8, 189, 6)]
    fork = sweep(f"headset_fork_{'r' if side > 0 else 'l'}", path, rounded_rect(0.009, 0.0055, 0.0018, 2), (1, 0, 0),
                 M["headset band"])
    pivots = []
    for yy in (Ry, -Ry):
        pv = sk.cyl(f"headset_pivot_{side}_{yy > 0}", 0.0055, 0.006, (xm, yy * 0.98, c["zc"]), M["slider steel"],
                    rot=(math.pi / 2, 0, 0), verts=20)
        st.bevelled(pv, 0.0012, 2)
        pivots.append(pv)
    ztop = c["zc"] + Rz
    slider = sk.box(f"headset_slider_{'r' if side > 0 else 'l'}", (0.0035, 0.013, BAND["z0"] - ztop + 0.012),
                    (side * BAND["half"], 0.0, (ztop + BAND["z0"]) / 2 + 0.002), M["slider steel"], bevel=0.0012)
    return [shell, cushion, cloth, fork, slider] + pivots


def headset(loc, turn_deg):
    """The headset standing on its cushions (local: cups along X, band up, the mic boom toward -Y)."""
    parts = _cup(1) + _cup(-1)
    B = BAND
    arch = []
    for k in range(41):
        ph = math.pi * k / 40
        x = -B["half"] * math.cos(ph)
        z = B["z0"] + B["rise"] * math.sin(ph) ** 0.75
        arch.append(Vector((x, 0.0, z)))
    band = sweep("headset_band", arch, rounded_rect(0.030, 0.0075, 0.0028, 3), (0, 1, 0), M["headset band"])
    st.bevelled(band, 0.0006, 1, 50)
    # the pad under the crown: a soft leatherette cushion inside the band's top
    pad_path = []
    for k in range(25):
        ph = math.pi * (0.24 + 0.52 * k / 24)
        x = -(B["half"] - 0.008) * math.cos(ph)
        z = B["z0"] + (B["rise"] - 0.0095) * math.sin(ph) ** 0.75
        pad_path.append(Vector((x, 0.0, z)))
    taper = rounded_rect(0.026, 0.010, 0.0045, 3)
    pad = sweep("headset_pad", pad_path, taper, (0, 1, 0), M["cushion leatherette"])
    st.subsurf(pad, 1)
    # the boom mic from the left cup's front pivot, curving forward, in and down; a foam-less capsule at its end
    sx = -(CUP["x_in"] + CUP["depth"] * 0.85)
    boom_path = [Vector(p) for p in ((sx, -0.022, 0.040), (sx - 0.004, -0.06, 0.034), (sx + 0.006, -0.10, 0.030),
                                     (sx + 0.026, -0.132, 0.029), (sx + 0.052, -0.150, 0.030))]
    # smooth the polyline into a gentle curve (Catmull-Rom)
    pts = []
    for i in range(len(boom_path) - 1):
        p0 = boom_path[max(i - 1, 0)]
        p1, p2 = boom_path[i], boom_path[i + 1]
        p3 = boom_path[min(i + 2, len(boom_path) - 1)]
        for s in range(8):
            t = s / 8
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    pts.append(boom_path[-1])
    boom = sweep("headset_boom", pts, circle(0.0032, 12), (0, 0, 1), M["boom rubber"])
    hub = sk.cyl("headset_boom_hub", 0.011, 0.008, (-(CUP["x_in"] + CUP["depth"] + 0.003), -0.018, 0.042),
                 M["headset shell"],
                 rot=(0, math.pi / 2, 0), verts=28)
    st.bevelled(hub, 0.002, 2)
    d = (boom_path[-1] - boom_path[-2]).normalized()
    cap = sk.cyl("headset_mic", 0.0058, 0.022, tuple(boom_path[-1] + d * 0.009), M["boom rubber"],
                 rot=d.to_track_quat("Z", "Y").to_euler(), verts=20)
    st.bevelled(cap, 0.0025, 3)
    parts += [band, pad, boom, hub, cap]
    h = _holder("headset", loc, turn_deg, parts)
    return h


# ---------------------------------------------------------------- the cordless handset and its base

HS = dict(L=0.155, w_top=0.026, w_bot=0.022, t=0.027, bend=6.0)    # half-widths: the earpiece end 8 mm wider


def handset_material():
    """The handset's back: deep red satin plastic with a battery-cover seam (a fine groove round a rounded rectangle),
    the cover a touch rougher and more worn, a round ringer grille of small holes near the top end, thumb-worn gloss in
    the middle of the back. Object space, so it follows the handset wherever it lies."""
    m, nt, b = st._new("handset back")
    o = st._obj(nt)
    x, y, z = st._xyz(nt, o)
    geo = st._n(nt, "ShaderNodeNewGeometry")
    up = st._xyz(nt, geo.outputs["Normal"])[2]
    # the cover: |x| < 0.018, -0.072 < y < 0.012 (a rounded rect, r 6 mm), seen only on the back (local +Z faces)
    qx = st._math(nt, "SUBTRACT", st._math(nt, "ABSOLUTE", x), 0.018 - 0.006)
    qy = st._math(nt, "SUBTRACT", st._math(nt, "ABSOLUTE", st._math(nt, "ADD", y, 0.030)), 0.042 - 0.006)
    ox = st._math(nt, "MAXIMUM", qx, 0.0)
    oy = st._math(nt, "MAXIMUM", qy, 0.0)
    sdf = st._math(nt, "SUBTRACT", st._math(nt, "SQRT", st._math(nt, "ADD", st._math(nt, "MULTIPLY", ox, ox),
                                                                   st._math(nt, "MULTIPLY", oy, oy))), 0.006)
    sdf = st._math(nt, "ADD", sdf, st._math(nt, "MINIMUM", st._math(nt, "MAXIMUM", qx, qy), 0.0))
    back = st._maprange(nt, up, 0.25, 0.6, 0.0, 1.0)
    seam = st._math(nt, "MULTIPLY", st._maprange(nt, st._math(nt, "ABSOLUTE", sdf), 0.0, 0.0012, 1.0, 0.0), back)   # 1.2 mm: 0.7 vanished at 1 px/mm
    inside = st._math(nt, "MULTIPLY", st._math(nt, "LESS_THAN", sdf, 0.0), back)
    # the ringer grille: 2 mm holes on a 3 mm grid inside a 25 mm circle at y = +0.052 (preview 2: the 1.5 mm holes and
    # the hair-line cover seam were below a pixel, and the face-down handset read as a plain bar)
    gx = st._math(nt, "SUBTRACT", st._math(nt, "FRACT", st._math(nt, "DIVIDE", x, 0.0030)), 0.5)
    gy = st._math(nt, "SUBTRACT", st._math(nt, "FRACT", st._math(nt, "DIVIDE", y, 0.0030)), 0.5)
    hole = st._math(nt, "LESS_THAN", st._math(nt, "ADD", st._math(nt, "MULTIPLY", gx, gx), st._math(nt, "MULTIPLY", gy, gy)),
                    0.11)
    disc = st._math(nt, "LESS_THAN", st._math(nt, "ADD", st._math(nt, "MULTIPLY", x, x),
                                              st._math(nt, "MULTIPLY", st._math(nt, "SUBTRACT", y, 0.052),
                                                       st._math(nt, "SUBTRACT", y, 0.052))), 0.0125 ** 2)
    grille = st._math(nt, "MULTIPLY", st._math(nt, "MULTIPLY", hole, disc), back)
    n = st._noise(nt, o, 90.0, 4.0, 0.6)
    sc = st._maprange(nt, st._noise(nt, o, 300.0, 3.0, 0.7, stretch=(1.0, 6.0, 1.0)), 0.6, 0.72, 0.0, 1.0)
    wear = st._maprange(nt, st._noise(nt, o, 30.0, 3.0, 0.6), 0.45, 0.7, 0.0, 1.0)
    rgb = st.DEEP_RED
    col = st._mix(nt, st._math(nt, "MULTIPLY", sc, 0.5), rgb, (0.56, 0.060, 0.062))
    col = st._mix(nt, st._math(nt, "MULTIPLY", inside, 0.6), col, (0.52, 0.034, 0.040))   # the cover a shade paler, worn
    dust = st._math(nt, "MULTIPLY", st._maprange(nt, up, 0.6, 0.95, 0.0, 1.0),
                    st._maprange(nt, st._noise(nt, o, 45.0, 4.0, 0.6), 0.4, 0.72, 0.0, 0.45))
    col = st._mix(nt, dust, col, (0.42, 0.120, 0.150))
    col = st._mix(nt, st._math(nt, "MAXIMUM", seam, grille), col, (0.030, 0.003, 0.008))
    # two shells: round the side, where the normal turns down, a fine parting groove, and below it the keypad shell,
    # darker and glossier than the back (a device, not a moulded bar)
    part = st._maprange(nt, st._math(nt, "ABSOLUTE", st._math(nt, "ADD", up, 0.10)), 0.0, 0.045, 1.0, 0.0)
    front = st._maprange(nt, up, -0.16, -0.08, 1.0, 0.0)
    col = st._mix(nt, st._math(nt, "MULTIPLY", front, 0.85), col, (0.300, 0.012, 0.022))
    col = st._mix(nt, part, col, (0.024, 0.002, 0.006))
    nt.links.new(col, b.inputs["Base Color"])
    r = st._math(nt, "ADD", 0.42, st._maprange(nt, n, 0.3, 0.7, -0.05, 0.05))
    r = st._math(nt, "ADD", r, st._math(nt, "MULTIPLY", inside, 0.08))
    r = st._math(nt, "SUBTRACT", r, st._math(nt, "MULTIPLY", st._math(nt, "MULTIPLY", wear, inside), 0.14))
    r = st._math(nt, "ADD", r, st._math(nt, "MULTIPLY", dust, 0.3), clamp=True)
    r = st._math(nt, "ADD", r, st._math(nt, "MULTIPLY", sc, 0.15), clamp=True)
    r = st._math(nt, "SUBTRACT", r, st._math(nt, "MULTIPLY", front, 0.14), clamp=True)
    nt.links.new(r, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.45
    h = st._math(nt, "ADD", st._math(nt, "MULTIPLY", st._math(nt, "MAXIMUM", st._math(nt, "MAXIMUM", seam, grille),
                                                                 part), -1.0),
                 st._math(nt, "MULTIPLY", st._noise(nt, o, 2500.0, 1.0, 0.5), 0.04))
    st._bump(nt, b, h, 0.6, 0.0004)
    M["handset back"] = m
    return m


def handset_body():
    """A household cordless handset lofted along local Y (top, the earpiece end, at +Y), lying keypad down. In plan it
    is 52 mm across the earpiece end, a slight waist, 44 mm at the mouthpiece; in side view the whole body is a gentle
    banana (each end turned 5 deg up from the middle), so it rests on its two ends with a hair of shadow under its
    middle, and the earpiece end is fuller than the mouthpiece. No antenna (round 1's stub read as a walkie-talkie)."""
    H = HS
    half = H["L"] / 2
    sag = math.tan(math.radians(H["bend"])) * half / 2      # the middle's lift above the ends (z = sag (1 - (y/half)^2))
    bm = bmesh.new()
    rings = []
    NY, NP = 64, 40
    end_r = 0.012
    for i in range(NY + 1):
        y = -half + H["L"] * i / NY
        f = (y + half) / H["L"]
        hw = H["w_bot"] + (H["w_top"] - H["w_bot"]) * f ** 1.4
        hw *= 1.0 - 0.06 * math.exp(-((f - 0.42) / 0.16) ** 2)           # the waist where a hand holds it
        e = max(0.0, abs(y) - (half - end_r)) / end_r
        k = math.sqrt(max(0.0, 1.0 - e * e))
        k = max(k, 0.06)
        lift = sag * (1.0 - (y / half) ** 2)
        th = H["t"] * (0.82 + 0.24 * f ** 1.6)
        ring = []
        for j in range(NP):
            a = 2 * math.pi * j / NP
            ca, sa = math.cos(a), math.sin(a)
            ex = 2 / 3.6 if sa < 0 else 2 / 2.4        # flatter face, rounder back
            px = hw * k * math.copysign(abs(ca) ** (2 / 3.2), ca)
            pz = (th / 2) * math.copysign(abs(sa) ** ex, sa)
            ring.append(bm.verts.new((px, y, th / 2 + lift + pz * (0.35 + 0.65 * k))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(NP):
            bm.faces.new((r0[j], r0[(j + 1) % NP], r1[(j + 1) % NP], r1[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.mesh_obj("handset_body", bm, M["handset back"])
    st.subsurf(ob, 1)
    lo = min(v.co.z for v in ob.data.vertices)
    for v in ob.data.vertices:
        v.co.z -= lo
    return ob


def handset(loc, turn_deg, scale=1.0):
    """The cordless handset standing in its charging base (V2: lying on the floor it was a bar no one could name at phone
    size), its keypad to the base's low front (local -Y): blank keys, a small dark display, an earpiece slit. Returns
    (holder, the display, which glows faintly while its pool is lit: a light layer of its own)."""
    handset_material()
    body = handset_body()
    vs = [v.co.copy() for v in body.data.vertices if abs(v.co.x) < 0.010]

    def face(y):                                    # the keypad side's height under y, and its slope
        z = [min(v.z for v in vs if abs(v.y - yy) < 0.004) for yy in (y - 0.004, y + 0.004)]
        return (z[0] + z[1]) / 2, math.atan2(z[1] - z[0], 0.008)
    keycap = st.plastic("handset keys", (0.72, 0.62, 0.50), 0.5, spec=0.35, scuff=0.03, dust=0.05)
    glass = bpy.data.materials.new("handset display")
    glass.use_nodes = True
    bs = glass.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.016, 0.050, 0.048, 1)
    bs.inputs["Roughness"].default_value = 0.12
    bs.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1)
    bs.inputs["Emission Strength"].default_value = 0.45
    parts = [body]

    def on_face(name, x, y, w, l, t, m, bevel):
        z, tilt = face(y)
        parts.append(sk.box(name, (w, l, t), (x, y, z - t / 2 + 0.0006), m, bevel=bevel, rot=(tilt, 0, 0)))
        return parts[-1]
    for r in range(4):
        for c in range(3):
            on_face(f"handset_key{r}{c}", (c - 1) * 0.0125, -0.056 + r * 0.0115, 0.0095, 0.0075, 0.0022, keycap, 0.0008)
    for c in (-1, 1):
        on_face(f"handset_func{c}", c * 0.0115, -0.008, 0.0120, 0.0062, 0.0022, keycap, 0.0008)
    disp = on_face("handset_display", 0.0, 0.020, 0.0340, 0.0260, 0.0016, glass, 0.0004)
    on_face("handset_ear", 0.0, 0.058, 0.0170, 0.0028, 0.0012, M["handset grille"], 0.0005)
    h = _holder("handset", (0, 0, 0), 0.0, parts)
    stand = (Matrix.Rotation(math.radians(-13.0), 4, "X") @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")
             @ Matrix.Translation((0.0, HS["L"] / 2, -HS["t"] / 2)))
    h.matrix_world = (Matrix.Translation(loc) @ Matrix.Rotation(math.radians(turn_deg), 4, "Z") @ Matrix.Scale(scale, 4)
                      @ Matrix.Translation((0.0, -0.014, 0.030)) @ stand)
    return h, disp


def charging_base(loc, turn_deg, cord_to, scale=1.0):
    """The charging base: a wedge with a sloped cradle (front low, back high), a dark well with two contact
    pins, rubber feet; its power cord runs from the back across the floor into the dark (`cord_to`, world)."""
    W = 0.104
    prof = [(-0.058, 0.0), (0.056, 0.0), (0.056, 0.050), (0.030, 0.058), (-0.058, 0.030)]
    bm = bmesh.new()
    a = [bm.verts.new((-W / 2, y, z)) for (y, z) in prof]
    b = [bm.verts.new((W / 2, y, z)) for (y, z) in prof]
    n = len(prof)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    shell = st.mesh_obj("base_shell", bm, M["base shell"])
    st.bevelled(shell, 0.0055, 4, 30)
    # the cradle well on the sloped top: a dark recessed plate in the slope's plane
    slope = math.atan2(0.058 - 0.030, 0.030 + 0.058)
    mid = Vector((0.0, -0.016, 0.044))
    well = sk.box("base_well", (0.060, 0.070, 0.004), tuple(mid), M["handset grille"], bevel=0.0012,
                  rot=(slope, 0, 0))
    pins = []
    nrm = Vector((0, -math.sin(slope), math.cos(slope)))
    for sx in (-0.008, 0.008):
        c = mid + Vector((sx, -0.022 * math.cos(slope), -0.022 * math.sin(slope))) + nrm * 0.0025
        p = sk.box(f"base_pin_{sx > 0}", (0.004, 0.004, 0.003), tuple(c), M["contact nickel"], bevel=0.0008,
                   rot=(slope, 0, 0))
        pins.append(p)
    h = _holder("charging_base", loc, turn_deg, [shell, well] + pins)
    h.scale = (scale,) * 3
    # the cord: from the back face to the floor and away in a slack curve
    bpy.context.view_layer.update()
    mw = h.matrix_world
    start = mw @ Vector((0.03, 0.056, 0.010))
    off = mw.to_3x3() @ Vector((0.0, 1.0, 0.0))
    pts = [start, start + off * 0.025 + Vector((0, 0, -0.006))]
    end = Vector(cord_to)
    p1 = pts[-1]
    mid1 = p1.lerp(end, 0.35) + (mw.to_3x3() @ Vector((0.12, 0.0, 0.0)))
    mid2 = p1.lerp(end, 0.7) + (mw.to_3x3() @ Vector((-0.05, 0.0, 0.0)))
    ctrl = [p1, mid1, mid2, end]
    for s in range(1, 40):
        t = s / 39
        q = ((1 - t) ** 3) * ctrl[0] + 3 * ((1 - t) ** 2) * t * ctrl[1] + 3 * (1 - t) * t * t * ctrl[2] + t ** 3 * ctrl[3]
        pts.append(Vector((q.x, q.y, 0.0019)))
    cord = sweep("base_cord", pts, circle(0.0019, 10), (0, 0, 1), M["boom rubber"])
    return h, cord


# ---------------------------------------------------------------- the laptop (the last film's fit, copied)

def violet_silver(nt, bs):
    """The prop's own scanned shading kept as light and dark, its colour replaced: anodised aluminium in a pale violet."""
    base = bs.inputs["Base Color"]
    lo, hi = tuple(c * 0.62 for c in st.VIOLET_SILVER), tuple(min(1.0, c * 1.18) for c in st.VIOLET_SILVER)
    if base.is_linked:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(base.links[0].from_socket, bw.inputs[0])
        nt.links.new(st._mix(nt, st._maprange(nt, bw.outputs[0], 0.02, 0.35, 0.0, 1.0), lo, hi), base)
    else:
        base.default_value = (*st.VIOLET_SILVER, 1.0)
    metal = bs.inputs["Metallic"]
    for ln in list(metal.links):
        nt.links.remove(ln)
    metal.default_value = 0.45


def laptop(loc, turn_deg, glow_strength, scale=1.0):
    """The laptop prop open, the screen switched on to a blank page: a glowing panel inset in the lid's bezel and a
    weak area light in front of it. In the prop's frame the screen looks along -X; turned by `turn_deg`, it faces
    (-cos t, -sin t). Copied from prize-that-became-a-prison/scenes/stages/evidence_table.py (laptop)."""
    h = props.load("laptop", size=0.36, axis="long", loc=(0, 0, 0), turn_deg=0, sat=0.45, val=0.55, rough_add=0.45)
    tree = props.surface_bvh(h)
    hits = []
    for yy in (-0.1, -0.05, 0.0, 0.05, 0.1):
        for zz in (0.07, 0.1, 0.13, 0.16, 0.19):
            r = tree.ray_cast(Vector((-0.4, yy, zz)), Vector((1, 0, 0)))
            if r[0] is not None and r[0].x > 0.05:
                hits.append(r[0])
    n = len(hits)
    mz = sum(p.z for p in hits) / n
    mx = sum(p.x for p in hits) / n
    b = sum((p.z - mz) * (p.x - mx) for p in hits) / sum((p.z - mz) ** 2 for p in hits)
    a = mx - b * mz
    xs = lambda z: a + b * z                                      # noqa: E731
    up = Vector((b, 0.0, 1.0)).normalized()
    nrm = Vector((-1.0, 0.0, b)).normalized()
    zbot = 0.03
    base = Vector((xs(zbot), 0.0, zbot))

    def dev(y, sd):
        r = tree.ray_cast(base + up * sd + Vector((0.0, y, 0.0)) + nrm * 0.05, -nrm, 0.1)
        return None if r[0] is None else 0.05 - r[3]

    def edge(y, sd, dy, dsd):
        while True:
            d = dev(y + dy, sd + dsd)
            if d is None or d > 0.0025 or abs(y) > 0.3 or sd > 0.4 or sd < -0.05:
                return y, sd
            y, sd = y + dy, sd + dsd
    s_mid = 0.12
    ymax, _ = edge(0.0, s_mid, 0.001, 0.0)
    ymin, _ = edge(0.0, s_mid, -0.001, 0.0)
    _, s_top = edge((ymin + ymax) / 2, s_mid, 0.0, 0.001)
    _, s_bot = edge((ymin + ymax) / 2, s_mid, 0.0, -0.001)
    ins = 0.003
    s0, s1 = s_bot + ins, s_top - ins
    w = (ymax - ymin) - 2 * ins
    hh = s1 - s0
    base = base + Vector((0.0, (ymin + ymax) / 2, 0.0))
    proud = max(d for d in (dev((ymin + ymax) / 2 - w / 2 + w * i / 12, s0 + hh * j / 8) for i in range(13)
                            for j in range(9)) if d is not None)
    centre = base + up * ((s0 + s1) / 2) + nrm * (max(proud, 0.0) + 0.0007)
    xaxis = up.cross(nrm).normalized()
    rot = Matrix((xaxis, up, nrm)).transposed()
    print(f"RELAY laptop lid {len(hits)} hits, slope {b:.3f}; panel {w:.3f} x {hh:.3f}, {proud * 1000:.1f} mm proud",
          flush=True)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, matrix=Matrix.Diagonal((w, hh, 1, 1)))
    scr = st.mesh_obj("screen_laptop", bm, st.screen("laptop screen", st.WHITE, glow_strength, w, hh),
                      smooth=False)
    scr.matrix_world = Matrix.Translation(centre) @ rot.to_4x4()
    gasket = st.matte("LCD bezel", (0.014, 0.012, 0.030), 0.83)
    gasket.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.14
    liner = sk.box("LCD inner bezel", (w + 0.011, hh + 0.010, 0.0003), (0, 0, 0), gasket)
    liner.matrix_world = Matrix.Translation(centre - nrm * 0.00032) @ rot.to_4x4()
    chin_y = s0 - 0.012
    chin_height = 0.020
    chin_depths = [dev(w * (i / 80 - 0.5), chin_y + chin_height * (j / 6 - 0.5)) for i in range(81) for j in range(7)]
    chin_proud = max(d for d in chin_depths if d is not None)
    chin = sk.box("plain laptop lid chin", (w + 0.011, chin_height, 0.0004), (0, 0, 0), gasket, bevel=0.00015)
    chin.matrix_world = Matrix.Translation(base + up * chin_y + nrm * (chin_proud + 0.0005)) @ rot.to_4x4()
    li = sk.area_light("laptop_screen_light", tuple(centre + nrm * 0.02), (w, hh), 9.0, st.WHITE, spread_deg=150)
    li.matrix_world = Matrix.Translation(centre + nrm * 0.02) @ (rot @ Matrix.Rotation(math.pi, 3, "X")).to_4x4()
    li.visible_camera = False
    li.visible_glossy = False
    li.visible_shadow = False
    fx = bpy.data.objects.new("fx_laptop_screen", None)
    bpy.context.scene.collection.objects.link(fx)
    fx.matrix_world = Matrix.Translation(centre)
    surround = st.plastic("keyboard surround", tuple(c * 0.80 for c in st.VIOLET_SILVER), 0.48, spec=0.35, dust=0.2)
    # the top case runs to 4 mm short of the prop's front edge (x = -0.175, its palm rest 21-23 mm up), so no pale
    # strip of the generated shell shows in front of it (round 1: a misfitted lip with a step at the front corner)
    deck = sk.box("laptop key well", (0.228, 0.310, 0.0068), (-0.057, 0, 0.0236), surround, bevel=0.0022)
    pad_finish = st.plastic("laptop trackpad", tuple(c * 0.92 for c in st.VIOLET_SILVER), 0.60, spec=0.15, scuff=0.02)
    pad = sk.box("flush laptop trackpad", (0.053, 0.094, 0.0006), (-0.114, 0, 0.027), pad_finish, bevel=0.00025)
    deck_back = 0.057
    lid_foot = xs(zbot) - 0.002
    hinge = sk.box("laptop hinge cover", (lid_foot - deck_back, 0.310, 0.004),
                   ((lid_foot + deck_back) / 2, 0, 0.0252), surround, bevel=0.0015)
    bm = bmesh.new()
    rows = ((1,) * 14, (1.4,) + (1,) * 12 + (1.4,), (1.65,) + (1,) * 11 + (1.95,),
            (2,) + (1,) * 10 + (2.5,), (1.4, 1.3, 1.3, 5.9, 1.3, 1.3, 1.4))
    for row, units in enumerate(rows):
        pitch = 0.308 / sum(units)
        y0 = -0.154
        for unit in units:
            span = unit * pitch
            st.add_box(bm, (0.017, span - 0.0023, 0.0023), (0.035 - row * 0.022, y0 + span / 2, 0.0285))
            y0 += span
    keys = st.bevelled(st.mesh_obj("laptop blank keys", bm, st.plastic("blank laptop caps", (0.055, 0.042, 0.125), 0.77,
                                                                       spec=0.18, scuff=0.05, dust=0.3)), 0.0008, 2)
    place = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(turn_deg), 4, "Z") @ Matrix.Scale(scale, 4)
    bpy.context.view_layer.update()
    parts = [scr, li, fx, deck, pad, keys, liner, hinge, chin]
    for o in parts:
        o.matrix_world = place @ o.matrix_world
    h.matrix_world = place @ h.matrix_world
    for o in props.meshes(h):
        for slot in o.material_slots:
            mm = slot.material
            if mm and mm.use_nodes:
                bs = next((nd for nd in mm.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
                if bs is not None:
                    bs.inputs["Specular IOR Level"].default_value = min(bs.inputs["Specular IOR Level"].default_value,
                                                                        0.35)
                    if "Coat Weight" in bs.inputs:
                        bs.inputs["Coat Weight"].default_value = 0.0
                    violet_silver(mm.node_tree, bs)
    return h, scr, li, parts


# ---------------------------------------------------------------- the line

BEAD_W, BEAD_H = 0.0065, 0.0045   # V2: slim, so the core reads as a filament of light and its spill as the band (11 mm
                                  # flat read as tape on the floor)


def line_segment(name, a, b):
    """One link of the line: a flat LED-neon strip lying on the floor from a to b (world XY). Both ends are rounded in
    plan and in section (round 1's squared ends read as a stub of tape), and a point attribute `tip` (1 at an end, 0
    from 3 cm in) lets the lit material run a little hotter where the light leaves or reaches an object."""
    a, b = Vector((a[0], a[1], 0.0)), Vector((b[0], b[1], 0.0))
    d = (b - a)
    L = d.length
    u = d / L
    side = Vector((-u.y, u.x, 0.0))
    prof = []
    for k in range(16):
        t = math.pi * k / 15
        prof.append((-(BEAD_W / 2) * math.cos(t), BEAD_H * math.sin(t) ** 0.7))
    prof.append((BEAD_W / 2 - 0.0005, -0.0005))
    prof.append((-BEAD_W / 2 + 0.0005, -0.0005))
    # rings closer together at the ends, so the rounding has vertices to work with
    ts = sorted(set([k / 24 for k in range(25)] + [e * BEAD_W / L for e in (0.1, 0.25, 0.45, 0.7, 1.0)]
                    + [1 - e * BEAD_W / L for e in (0.1, 0.25, 0.45, 0.7, 1.0)]))
    path = [a + d * t for t in ts]
    ob = sweep(name, path, prof, tuple(side), M["line"])
    me = ob.data
    r = BEAD_W / 2
    tip = []
    for v in me.vertices:
        rel = Vector((v.co.x, v.co.y, 0.0)) - a
        s_ = rel.dot(u)
        e = min(s_, L - s_)
        lat = rel.dot(side)
        if e < r:
            k = math.sqrt(max(0.0, 1 - ((r - e) / r) ** 2))
            k = max(k, 0.12)
            v.co.z *= max(k, 0.25)
            # pull the side toward the centre line: a half-round end in plan
            v.co.x -= side.x * lat * (1 - k)
            v.co.y -= side.y * lat * (1 - k)
        tip.append(max(0.0, 1.0 - e / 0.03))
    at = me.attributes.new("tip", "FLOAT", "POINT")
    at.data.foreach_set("value", tip)
    return ob
