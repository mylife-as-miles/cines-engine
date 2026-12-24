"""The girl's room's soft things and small things: the comforter, the throw and the jacket are cloth, simulated at
build time and frozen to meshes (so every camera sees the same drape); the pillows and the backpack are shaped
procedurally; the charging cable lies on the desk with nothing at its end; books, a notebook and a water bottle.

Nothing carries text, a logo or a picture. Each piece is checked for resting on what it stands on (the stage's
report prints the gaps).
"""
import math
import random

import bpy  # noqa: F401  (first)
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import girl_room_mats as mt
import girl_room_set as st
import setkit as sk

M = mt.M


def props_materials():
    mt.nylon("pack", (0.032, 0.035, 0.04), zipper=("Y", -0.024, "Z", 0.13, 1.0))
    mt.nylon("pack_pocket", (0.032, 0.035, 0.04), zipper=("Z", 0.2, "Y", -1.0, -0.1))
    mt.nylon("pack_dark", (0.018, 0.019, 0.021), rough=0.7)
    mt.pbr("zip_metal", (0.05, 0.05, 0.052), rough=(0.3, 0.42), metal=0.9)
    mt.jacket("jacket", (0.06, 0.08, 0.115))
    mt.pbr("cable", (0.56, 0.56, 0.55), rough=(0.38, 0.46), spec=0.4, cvar=0.03)
    mt.plastic("plug", (0.6, 0.6, 0.59), rough=0.3)
    mt.metal("usb_tip", (0.6, 0.6, 0.6), rough=0.22, brushed=False)
    mt.pbr("book_a", (0.05, 0.068, 0.075), rough=(0.7, 0.85), bump=0.08, bscale=400.0, grime=0.2)
    mt.pbr("book_b", (0.085, 0.09, 0.075), rough=(0.7, 0.85), bump=0.08, bscale=400.0, grime=0.2)
    mt.pbr("book_c", (0.3, 0.3, 0.29), rough=(0.75, 0.88), bump=0.05, bscale=500.0)
    mt.pbr("book_d", (0.36, 0.355, 0.34), rough=(0.75, 0.88), bump=0.05, bscale=500.0)
    mt.paper("pages", (0.6, 0.585, 0.55), pages=True)
    mt.powder("bottle", (0.1, 0.12, 0.13), rough=0.55)
    mt.contact("contact_pack", 0.2, alpha=0.55, aspect=0.75)


# ---------------------------------------------------------------- cloth
def cloth_sheet(name, keep, u_rng, v_rng, step, place, m):
    """A cloth piece cut from a grid in its flat pattern (u, v in metres): quads whose centre passes `keep(u, v)`.
    `place(u, v)` puts each vertex in the world. UVs are the pattern coordinates (metres)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    nu = int(round((u_rng[1] - u_rng[0]) / step))
    nv = int(round((v_rng[1] - v_rng[0]) / step))
    verts = {}

    def vert(i, j):
        if (i, j) not in verts:
            u, v = u_rng[0] + i * step, v_rng[0] + j * step
            verts[(i, j)] = (bm.verts.new(place(u, v)), (u, v))
        return verts[(i, j)]
    for i in range(nu):
        for j in range(nv):
            uc, vc = u_rng[0] + (i + 0.5) * step, v_rng[0] + (j + 0.5) * step
            if not keep(uc, vc):
                continue
            quad = [vert(i, j), vert(i + 1, j), vert(i + 1, j + 1), vert(i, j + 1)]
            f = bm.faces.new([q[0] for q in quad])
            for loop, (_, uv) in zip(f.loops, quad):
                loop[uvl].uv = uv
    bm.normal_update()
    ob = st.link_bm(name, bm, m)
    return ob


def simulate(ob, colliders, frames, *, mass=0.3, tension=15.0, shear=5.0, bending=0.5, quality=6, dist=0.005,
             friction=8.0, air=1.0, pin=None):
    """Drop a cloth onto its colliders for `frames` frames and freeze the result into its mesh."""
    sc = bpy.context.scene
    added = []
    for c in colliders:
        if c.modifiers.get("collision") is None:
            c.modifiers.new("collision", "COLLISION")
            added.append(c)
        c.collision.thickness_outer = 0.003
        c.collision.cloth_friction = friction
        c.collision.damping = 0.5
    mod = ob.modifiers.new("cloth", "CLOTH")
    s = mod.settings
    s.quality = quality
    s.mass = mass
    s.tension_stiffness = s.compression_stiffness = tension
    s.shear_stiffness = shear
    s.bending_stiffness = bending
    s.air_damping = air
    if pin is not None:
        vg = ob.vertex_groups.new(name="pin")
        vg.add(pin, 1.0, "REPLACE")
        s.vertex_group_mass = "pin"
    cs = mod.collision_settings
    cs.use_collision = True
    cs.distance_min = dist
    cs.collision_quality = 4
    cs.use_self_collision = False
    mod.point_cache.frame_start = 1
    mod.point_cache.frame_end = frames
    sc.frame_start, sc.frame_end = 1, frames
    sc.frame_set(1)
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(mod)
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    sc.frame_set(1)
    for c in added:
        c.modifiers.remove(c.modifiers["collision"])
    return ob


def soften(ob, thick, offset=1.0, sub=1):
    sd = ob.modifiers.new("solid", "SOLIDIFY")
    sd.thickness, sd.offset = thick, offset
    sd.use_even_offset = True
    if sub:
        ob.modifiers.new("sub", "SUBSURF").levels = sub
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def comforter():
    """A quilted comforter pulled up to the pillows: dropped flat onto the mattress, its sides and foot hang to the
    frame."""
    mtr = st.MATTRESS
    cx = (mtr["x0"] + mtr["x1"]) / 2
    W, y_head, y_foot = 2.04, 3.455, 1.31
    z0 = mtr["z1"] + 0.025
    ob = cloth_sheet("comforter", lambda u, v: True, (-W / 2, W / 2), (0.0, y_head - y_foot), 0.034,
                     lambda u, v: (cx + u, y_foot + v, z0), M["comforter"])
    simulate(ob, [bpy.data.objects["mattress"], bpy.data.objects["bed_frame"]], 48, mass=0.5, tension=20.0, shear=10.0,
             bending=4.0, quality=5, dist=0.006, friction=10.0, air=2.0)
    soften(ob, 0.024, 1.0, 1)
    return ob


def throw():
    """A knit throw folded in three, laid across the foot of the bed, its ends hanging over the sides."""
    mtr = st.MATTRESS
    cx = (mtr["x0"] + mtr["x1"]) / 2
    L, Wd, yc = 1.9, 0.44, 1.86
    ob = cloth_sheet("throw", lambda u, v: True, (-L / 2, L / 2), (-Wd / 2, Wd / 2), 0.03,
                     lambda u, v: (cx + u + 0.03, yc + v + 0.04 * u, 0.7), M["throw"])
    com = bpy.data.objects["comforter"]
    simulate(ob, [com, bpy.data.objects["bed_frame"]], 40, mass=0.5, tension=20.0, shear=10.0, bending=3.0, quality=5,
             dist=0.006, friction=12.0, air=2.0)
    soften(ob, 0.028, 1.0, 1)
    return ob


def _smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def _jacket_drape(u, v, rail_y, rail_z):
    """Where a point of the jacket's flat pattern (u across the shoulders, v down the body, v = 0 the shoulder fold)
    sits when the jacket is hung by its shoulders over the chair's top rail, in the chair's frame (the chair faces
    +Y, so the room is at -Y): the fold wraps the rail's top; the front half (v < 0, the open zip) hangs down behind
    the chair, its two halves parting a little toward the hem, its sides rolling back round the posts, a gathered
    rib band at the hem with a soft blouse above it; the back half (v > 0) lies down the raked backrest and onto the
    seat; the sleeves hang from the shoulders a little toward the room, clear of the backpack at the chair's right.
    (20 Dec: hung as a flat sheet the front read as a board from the low backpack camera.)"""
    rake = math.radians(9.0)
    g, r = 0.008, 0.02                      # clearance over the rail; half the fold's width (rail 24 mm + cloth)
    s = max(0.0, abs(u) - 0.245)            # how far down a sleeve (the body's edge vertices sit at |u| = 0.244)
    ue = max(-0.24, min(0.24, u))
    sgn = 1.0 if u >= 0 else -1.0
    z_sh = rail_z + g - max(0.0, abs(ue) - 0.195) * 0.8
    yc = rail_y + 0.028 * min(1.0, abs(ue) / 0.195) ** 2
    inside = 1.0 if s == 0 else 0.0     # the body's back half lies on the backrest across its whole width; the
    # sleeves hang free (a blend between the two stretched the cloth)
    fl = min(1.0, abs(v) / 0.15)
    # soft vertical folds growing toward the hem, a finer second set, and a slow bow across the width
    fold = (0.007 * math.sin(ue * 26.0 + abs(v) * 7.0) * fl + 0.0035 * math.sin(ue * 61.0 + abs(v) * 13.0 + 1.3) * fl * fl
            + 0.012 * math.sin(ue * 9.0 + 0.6) * fl * fl)
    xb = ue
    if abs(v) <= 0.03:
        ph = v / 0.03 * math.pi / 2
        y, z = yc + r * math.sin(ph), z_sh - r * (1 - math.cos(ph))
    elif v < 0:
        d = -v - 0.03
        w = min(1.0, d / 0.15)
        hem = _smooth(0.43, 0.46, d)                          # the rib band (the front hangs 0.5 m)
        blouse = 0.016 * math.exp(-((d - 0.37) / 0.06) ** 2)
        near_zip = max(0.0, 1.0 - (abs(u) - 0.009) / 0.03)
        fold_f = (0.013 * math.sin(ue * 21.0 + d * 5.0) * w + 0.005 * math.sin(ue * 57.0 + d * 11.0 + 1.3) * w * w
                  + 0.012 * math.sin(ue * 9.0 + 0.6) * w * w)
        y = yc - r - 0.012 * d + fold_f * (1.0 - 0.6 * hem) - blouse - 0.004 * hem - 0.006 * near_zip * w
        z = z_sh - r - d + 0.022 * (ue / 0.24) ** 2 * (d / 0.5)  # the side seams ride up a little
        a = abs(ue)
        if a > 0.19:                 # past the posts the sides roll back to a 35 mm radius at full depth (length kept)
            rk = 0.035 / max(w, 1e-4)
            th = (a - 0.19) / rk
            a = 0.19 + rk * math.sin(th)
            y += rk * (1.0 - math.cos(th))
        xb = sgn * (a * (1.0 - 0.06 * hem) + 0.016 * min(1.0, d / 0.45))
    else:
        d = v - 0.03
        z_free = z_sh - r - d
        y_free = yc + r + 0.012 * d + fold
        # down the backrest's front face (it leans back 9 deg), then forward along the seat
        seat = 0.455 + 0.012
        run = (z_sh - r - seat) / math.cos(rake)
        if d <= run:
            yb, zb = yc + r + d * math.sin(rake), z_sh - r - d * math.cos(rake)
        else:
            yb, zb = yc + r + run * math.sin(rake) + (d - run), seat
        y = inside * yb + (1 - inside) * y_free
        z = inside * zb + (1 - inside) * z_free
    x = xb + sgn * min(s, 0.012)
    if s > 0:
        z -= s * 0.97
        y -= 0.1 * min(1.0, s / 0.2) + 0.012 * math.sin(s * 9.0)
        x -= sgn * 0.03 * min(1.0, s / 0.5)          # the cuffs swing in a little toward the chair's legs
    return Vector((x, y, z))


def jacket(chair_parts=(), extra=()):
    """A cotton zip jacket hung by its shoulders over the chair's top rail: the front half (with the zip) down the
    back of the chair toward the room, the back half down the backrest onto the seat, the sleeves hanging past the
    posts. Shaped directly from its flat pattern (`_jacket_drape`), not simulated: dropping a flat sheet onto the
    rail blew the cloth into spikes, and settling even a pre-draped one snagged it on the thin spindles (20 Dec).
    The build prints the worst edge stretch against the pattern (1.44x, at a sleeve's root)."""
    ch = bpy.data.objects["chair"]
    bpy.context.view_layer.update()
    rail = bpy.data.objects["chair_toprail"]
    rail_top = rail.matrix_world @ Vector((0, 0, 0))     # local origin is the rail's top centre
    loc = ch.matrix_world.inverted() @ rail_top

    def keep(u, v):
        body = abs(u) <= 0.24 and -0.53 <= v <= 0.53 and not (v < -0.05 and abs(u) < 0.005)   # the open zip
        sleeve = abs(v) <= 0.095 - 0.025 * max(0.0, (abs(u) - 0.24) / 0.54) and abs(u) <= 0.78
        return body or sleeve

    mw = ch.matrix_world.copy()

    def place(u, v):
        return tuple(mw @ _jacket_drape(u, v, loc.y, loc.z))
    ob = cloth_sheet("jacket", keep, (-0.8, 0.8), (-0.54, 0.54), 0.018, place, M["jacket"])
    uv = ob.data.uv_layers.active.data
    pat = {}
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            pat[ob.data.loops[li].vertex_index] = Vector(uv[li].uv)
    worst, at = 0.0, None
    for e in ob.data.edges:
        a, b = e.vertices
        flat = (pat[a] - pat[b]).length
        if flat > 1e-6:
            k = (ob.data.vertices[a].co - ob.data.vertices[b].co).length / flat
            if k > worst:
                worst, at = k, pat[a]
    print(f"GIRLROOM jacket: worst edge stretch {worst:.2f}x at pattern {tuple(round(c, 3) for c in at)}", flush=True)
    soften(ob, 0.005, 1.0, 1)
    # the zip's two tapes down the opening's edges (pattern columns u = -0.008 and 0.010), just proud of the cloth
    for i, uu in enumerate((-0.008, 0.010)):
        pts = [tuple(mw @ (_jacket_drape(uu, -0.035 - k * 0.0187, loc.y, loc.z) + Vector((0.0, -0.004, 0.0))))
               for k in range(27)]
        st.tube(f"jacket_zip{i}", pts, 0.0026, M["zip_metal"], res=4)
    return ob


# ---------------------------------------------------------------- pillows
def pillow(name, a=0.33, b=0.23, t=0.15, seed=1):
    rnd = random.Random(seed)
    nu, nv = 26, 20
    bm = bmesh.new()
    top, bot = {}, {}
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    for i in range(nu + 1):
        u = -1 + 2 * i / nu
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            x = a * u * (1 - 0.06 * (1 - v * v))
            y = b * v * (1 - 0.08 * (1 - u * u))
            hh = t / 2 * max(0.0, 1 - abs(u) ** 4) ** 0.55 * max(0.0, 1 - abs(v) ** 4) ** 0.55
            wr = 0.004 * math.sin(u * 7 + ph[0]) * math.sin(v * 5 + ph[1]) + 0.003 * math.sin(u * 13 + v * 9 + ph[2])
            edge = i in (0, nu) or j in (0, nv)
            top[(i, j)] = bm.verts.new((x, y, 0.0 if edge else hh + wr * (hh / (t / 2))))
            bot[(i, j)] = top[(i, j)] if edge else bm.verts.new((x, y, -hh * 0.92 + wr * 0.5))
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((top[(i, j)], top[(i + 1, j)], top[(i + 1, j + 1)], top[(i, j + 1)]))
            bm.faces.new((bot[(i, j + 1)], bot[(i + 1, j + 1)], bot[(i + 1, j)], bot[(i, j)]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm(name, bm, M["pillowcase"])
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    return ob


def pillows():
    """Two pillows propped against the headboard on the comforter, each a little different: each is turned and
    tilted, then moved so its back presses 4 mm into the headboard's channels and its lowest point sinks 1.2 cm into
    the comforter (a resting pillow squashes; a gap would read as floating)."""
    com = bpy.data.objects["comforter"]
    out = []
    for k, (cx, tilt, turn, seed) in enumerate(((1.925, 33.0, 2.0, 3), (2.575, 37.0, -3.0, 7))):
        p = pillow(f"pillow{k}", seed=seed, t=0.15 - 0.01 * k)
        rot = Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(90 - tilt), 4, "X")
        pts = [rot @ v.co for v in p.data.vertices]
        ymax = max(q.y for q in pts)
        zmin = min(q.z for q in pts)
        ctop = _top_of(com, cx, 3.25)
        c = Vector((cx, st.HEADBOARD["y0"] + 0.004 - ymax, ctop - 0.012 - zmin))
        p.matrix_world = Matrix.Translation(c) @ rot
        out.append(p)
    return out


def _top_of(ob, x, y, z0=3.0):
    """Highest point of an object's evaluated surface under (x, y)."""
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    mw = ob.matrix_world
    inv = mw.inverted()
    o = inv @ Vector((x, y, z0))
    d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
    hit, loc, _, _ = ev.ray_cast(o, d)
    return (mw @ loc).z if hit else 0.0


# ---------------------------------------------------------------- backpack
def _sq(w, e):
    return math.copysign(abs(w) ** e, w)


def superquadric(name, a, b, c, e_top, e_bot, e_side, m, nu=40, nv=28, shape=None):
    """A rounded box (superquadric) of half sizes a (x), b (y), c (z), its bottom at z = 0; `shape(x, y, z)` deforms
    each vertex (z measured from the bottom)."""
    bm = bmesh.new()
    rings = []
    for i in range(1, nv):
        th = -math.pi / 2 + math.pi * i / nv
        e1 = e_top if th > 0 else e_bot
        ct, s_t = _sq(math.cos(th), e1), _sq(math.sin(th), e1)
        ring = []
        for j in range(nu):
            ph = -math.pi + 2 * math.pi * j / nu
            x = a * ct * _sq(math.cos(ph), e_side)
            y = b * ct * _sq(math.sin(ph), e_side)
            z = c * s_t + c
            if shape:
                x, y, z = shape(x, y, z)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    bp = bm.verts.new(shape(0, 0, 0) if shape else (0, 0, 0))
    tp = bm.verts.new(shape(0, 0, 2 * c) if shape else (0, 0, 2 * c))
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(nu):
            k = (j + 1) % nu
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    for j in range(nu):
        k = (j + 1) % nu
        bm.faces.new((bp, rings[0][k], rings[0][j]))
        bm.faces.new((tp, rings[-1][j], rings[-1][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm(name, bm, m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def sweep(name, path, width, thick, normal, m):
    """A flat strap: a rounded rectangle swept along `path` with its broad face toward `normal`."""
    bm = bmesh.new()
    n = Vector(normal).normalized()
    rows = []
    pts = [Vector(p) for p in path]
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(n).normalized()
        nn = side.cross(t).normalized()
        prof = []
        for k in range(12):
            ang = 2 * math.pi * k / 12
            prof.append(p + side * (width / 2) * _sq(math.cos(ang), 0.35) + nn * (thick / 2) * _sq(math.sin(ang), 0.5))
        rows.append([bm.verts.new(q) for q in prof])
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(12):
            j = (k + 1) % 12
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm(name, bm, m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


PACK = dict(x=1.075, y=2.56, turn=65.0, lean=8.0)


def backpack():
    """A school backpack slumped on the rug against the chair's side: a soft rounded body thinner at the top, a front
    pocket, zips round the main compartment and across the pocket (in its material), padded straps on the back, a
    grab loop and two zip pulls. Built in its own frame (front -Y, bottom at z = 0) then leant back and set down, the
    bottom pressed flat where it meets the rug."""
    a, b, c = 0.15, 0.082, 0.215
    rnd = random.Random(5)
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]

    def body_shape(x, y, z):
        zn = (z - c) / c
        y *= 1.0 - 0.32 * max(0.0, zn)                        # thinner toward the top
        if y < 0:
            y *= 1.0 + 0.18 * (1 - zn * zn)                    # the front bulges with what is inside
        z -= 0.018 * max(0.0, zn) ** 2 * (1 + y / b) / 2      # the top sags toward the front
        wob = 0.004 * math.sin(x * 21 + ph[0]) * math.sin(z * 17 + ph[1]) + 0.003 * math.sin(y * 30 + z * 11 + ph[2])
        return x * (1 + wob * 2), y + wob, z
    body = superquadric("pack_body", a, b, c, 0.55, 0.22, 0.3, M["pack"], shape=body_shape)

    def pocket_shape(x, y, z):
        zn = (z - 0.1) / 0.1
        return x, y * (1.0 - 0.25 * max(0.0, zn)) - b * 1.02, z + 0.035
    pocket = superquadric("pack_pocket", 0.115, 0.042, 0.1, 0.45, 0.25, 0.3, M["pack"], nu=32, nv=20, shape=pocket_shape)
    # straps on the back (+Y), a grab loop at the top, zip pulls
    straps = []
    for s in (-1, 1):
        path = [(s * 0.045, b * 0.55, 2 * c - 0.04), (s * 0.06, b * 0.95 + 0.03, 2 * c - 0.12), (s * 0.085, b * 1.05 + 0.035, c),
                (s * 0.11, b * 1.0 + 0.02, 0.12), (s * 0.13, b * 0.85, 0.035)]
        straps.append(sweep(f"pack_strap{s}", path, 0.058, 0.016, (0, 1, 0), M["pack_dark"]))
    loop = st.tube("pack_loop", [(-0.03, b * 0.45, 2 * c - 0.03), (0.0, b * 0.5, 2 * c + 0.012), (0.03, b * 0.45, 2 * c - 0.03)],
                   0.0055, M["pack_dark"], res=3)
    pulls = []
    for k, (px, py, pz) in enumerate(((0.12, -0.02, 2 * c - 0.05), (-0.07, -b * 1.2 - 0.035, 0.19))):
        pulls.append(st.span(f"pack_pull{k}", (px - 0.005, px + 0.005), (py - 0.002, py + 0.002), (pz - 0.035, pz), M["zip_metal"],
                             bevel=0.0012))
    parts = [body, pocket, *straps, loop, *pulls]
    # lean back, turn, set down on the rug; what would go below the rug is pressed flat onto it (the lean stays in
    # the object transform, so the zips painted in object space follow the bag)
    lean = Matrix.Rotation(-math.radians(PACK["lean"]), 4, "X")
    unlean = lean.inverted()
    place = Matrix.Translation((PACK["x"], PACK["y"], st.RUG["t"])) @ Matrix.Rotation(math.radians(PACK["turn"]), 4, "Z")
    for o in (body, pocket):
        me = o.data
        for v in me.vertices:
            p = lean @ v.co
            if p.z < 0.03:
                p.z = max(0.0, p.z) ** 2 / 0.03
            v.co = unlean @ p
        me.update()
        o.modifiers.new("sub", "SUBSURF").levels = 1
    pocket.data.materials[0] = M["pack_pocket"]
    for o in parts:
        o.matrix_world = place @ lean
    dec = bpy.data.meshes.new("pack_contact")
    dec.from_pydata([(-0.3, -0.3, 0), (0.3, -0.3, 0), (0.3, 0.3, 0), (-0.3, 0.3, 0)], [], [(0, 1, 2, 3)])
    d = bpy.data.objects.new("pack_contact", dec)
    bpy.context.scene.collection.objects.link(d)
    d.data.materials.append(M["contact_pack"])
    d.matrix_world = place @ Matrix.Translation((0, 0.03, 0.0006))
    d.visible_shadow = False
    return parts


# ---------------------------------------------------------------- desk things
def cable():
    """The phone's charging cable: from a charger in the outlet behind the desk, up the gap at the wall, over the
    desk's back edge and across the top in a loose S to its plug, which lies flat with nothing on its end, pointing
    at the empty place where the phone lay."""
    top = st.DESK["top"]
    r = 0.0017
    zc = top + r
    px, py = st.PHONE_SPOT
    plug_tip = Vector((px - 0.078, py + 0.004, top))
    tail = plug_tip + Vector((-0.033, 0.0, 0.0))
    pts = [(0.982, st.R["y1"] - 0.03, 0.305), (0.97, st.R["y1"] - 0.008, 0.36), (0.93, st.R["y1"] - 0.007, 0.6),
           (0.905, st.R["y1"] - 0.008, top - 0.012), (0.893, st.DESK["y1"] - 0.004, zc + 0.0004),
           (0.872, 3.5, zc), (0.836, 3.41, zc), (0.84, 3.33, zc), (0.87, 3.268, zc), (0.905, py + 0.014, zc),
           (tail.x - 0.012, py + 0.0045, zc), (tail.x + 0.002, py + 0.004, zc)]
    cab = st.tube("cable", pts, r, M["cable"], res=5)
    # the charger in the outlet's upper socket, its port facing the room
    st.span("charger", (0.968, 0.996), (st.R["y1"] - 0.035, st.R["y1"] - 0.005), (0.307, 0.337), M["plug"], bevel=0.003)
    st.span("charger_relief", (0.978, 0.986), (st.R["y1"] - 0.043, st.R["y1"] - 0.035), (0.3, 0.31), M["plug"], bevel=0.001)
    # the plug: strain relief, housing, the metal tip
    pz = top + 0.0028
    relief = st.cyl("cable_relief", 0.0021, 0.012, (tail.x + 0.006, py + 0.004, top + 0.0028), M["plug"],
                    rot=(0, math.radians(90), 0), verts=16, r2=0.0028)
    housing = st.span("cable_plug", (tail.x + 0.011, plug_tip.x - 0.0065), (py + 0.004 - 0.0045, py + 0.004 + 0.0045),
                      (top, top + 0.0056), M["plug"], bevel=0.0018, seg=4)
    tip = st.span("cable_tip", (plug_tip.x - 0.0066, plug_tip.x), (py + 0.004 - 0.0042, py + 0.004 + 0.0042),
                  (pz - 0.0013, pz + 0.0013), M["usb_tip"], bevel=0.0009)
    return [cab, relief, housing, tip]


def book(name, w, d, t, loc, turn, cover):
    """A hardback with plain cloth boards (no title, no picture): two boards, a rounded spine, the page block inset."""
    h = st.holder(name, loc, turn)
    bt = 0.0026
    st.span(f"{name}_board_b", (-w / 2, w / 2), (-d / 2, d / 2), (0.0, bt), M[cover], bevel=0.0009, parent=h)
    st.span(f"{name}_board_t", (-w / 2, w / 2), (-d / 2, d / 2), (t - bt, t), M[cover], bevel=0.0009, parent=h)
    sp = st.cyl(f"{name}_spine", t / 2, d, (-w / 2 + 0.002, 0.0, t / 2), M[cover], rot=(math.radians(90), 0, 0), verts=20, parent=h)
    sp.scale = (0.35, 1.0, 1.0)
    st.span(f"{name}_pages", (-w / 2 + 0.002, w / 2 - 0.003), (-d / 2 + 0.003, d / 2 - 0.003), (bt, t - bt), M["pages"], parent=h)
    return h


def desk_things():
    top = st.DESK["top"]
    book("book_a", 0.205, 0.27, 0.03, (1.06, 3.44, top), 93.0, "book_a")
    book("book_b", 0.188, 0.245, 0.024, (1.065, 3.445, top + 0.03), 87.5, "book_b")
    book("notebook", 0.175, 0.245, 0.009, (0.26, 3.18, top), 4.0, "book_c")
    prof = [(0.0, 0.0), (0.03, 0.0), (0.0355, 0.004), (0.036, 0.012), (0.036, 0.19), (0.033, 0.205), (0.027, 0.215),
            (0.026, 0.222), (0.0, 0.222)]
    st.lathe("bottle", prof, (0.18, 3.5, top), M["bottle"], segs=40)
    st.lathe("bottle_cap", [(0.0, 0.0), (0.0275, 0.0), (0.028, 0.004), (0.028, 0.028), (0.026, 0.032), (0.0, 0.032)],
             (0.18, 3.5, top + 0.222), M["cord_dark"], segs=40)
    st.tube("bottle_loop", [(0.18 - 0.013, 3.5, top + 0.25), (0.18, 3.5, top + 0.272), (0.18 + 0.013, 3.5, top + 0.25)],
            0.0035, M["cord_dark"], res=3)
    s = st.STAND
    book("stand_book", 0.13, 0.2, 0.018, ((s["x0"] + s["x1"]) / 2 - 0.02, (s["y0"] + s["y1"]) / 2 + 0.03, s["h"]), -78.0, "book_d")
