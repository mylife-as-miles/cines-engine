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
    # round 1: the bag a cold slate (was 0.032-0.04 and merged with the chair and the jacket into one black mass)
    mt.nylon("pack", (0.062, 0.07, 0.08))
    mt.nylon("pack_dark", (0.034, 0.037, 0.042), rough=(0.62, 0.74), pitch=0.0011)
    mt.fabric("pack_web", (0.03, 0.032, 0.035), rough=0.7, pitch=0.0012, bump=0.3, sheen=0.25, slub=0.1)
    mt.zip_coil("zip_coil")
    mt.plastic("buckle", (0.025, 0.026, 0.028), rough=0.5)
    mt.pbr("zip_metal", (0.05, 0.05, 0.052), rough=(0.3, 0.42), metal=0.9)
    mt.jacket("jacket", (0.07, 0.09, 0.125))
    mt.pbr("cable", (0.56, 0.56, 0.55), rough=(0.38, 0.46), spec=0.4, cvar=0.03)
    mt.plastic("plug", (0.6, 0.6, 0.59), rough=0.3)
    mt.metal("usb_tip", (0.6, 0.6, 0.6), rough=0.22, brushed=False)
    mt.pbr("book_a", (0.05, 0.068, 0.075), rough=(0.7, 0.85), bump=0.08, bscale=400.0, grime=0.2)
    mt.pbr("book_b", (0.085, 0.09, 0.075), rough=(0.7, 0.85), bump=0.08, bscale=400.0, grime=0.2)
    mt.pbr("book_c", (0.3, 0.3, 0.29), rough=(0.75, 0.88), bump=0.05, bscale=500.0)
    mt.pbr("book_d", (0.36, 0.355, 0.34), rough=(0.75, 0.88), bump=0.05, bscale=500.0)
    mt.paper("pages", (0.52, 0.51, 0.48), pages=True)
    for i, rgb in enumerate(((0.12, 0.13, 0.15), (0.2, 0.2, 0.19), (0.07, 0.085, 0.1), (0.28, 0.29, 0.3), (0.09, 0.1, 0.095),
                             (0.16, 0.17, 0.2), (0.045, 0.05, 0.06))):
        mt.pbr(f"book_s{i}", rgb, rough=(0.7, 0.86), bump=0.08, bscale=420.0, grime=0.15)
    mt.pbr("ceramic", (0.5, 0.5, 0.49), rough=(0.32, 0.45), spec=0.5, bump=0.02, bscale=200.0, grime=0.2)
    mt.pbr("soil", (0.025, 0.022, 0.02), rough=(0.85, 0.95), bump=0.3, bscale=300.0)
    mt.leaf("leaf")
    for nm, rgb in (("pencil_g", (0.04, 0.04, 0.045)), ("pen_w", (0.5, 0.5, 0.5)), ("pen_b", (0.04, 0.05, 0.08)),
                    ("pencil_s", (0.22, 0.23, 0.25))):
        mt.plastic(nm, rgb, rough=0.4)
    mt.pbr("pencil_wood", (0.32, 0.28, 0.24), rough=(0.6, 0.7))
    mt.plastic("phones", (0.035, 0.037, 0.04), rough=0.45)
    mt.fabric("phones_pad", (0.03, 0.031, 0.033), rough=0.6, pitch=0.0005, bump=0.05, sheen=0.3, slub=0.05)
    mt.fabric("hoodie", (0.2, 0.21, 0.225), rough=0.9, pitch=0.0006, bump=0.15, sheen=0.5, slub=0.15)
    mt.fabric("hamper", (0.27, 0.28, 0.29), rough=0.88, pitch=0.0013, bump=0.25, sheen=0.25, slub=0.2)
    mt.fabric("hamper_rim", (0.08, 0.085, 0.09), rough=0.8, pitch=0.001, bump=0.15)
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
    W, y_head, y_foot = 2.0, 3.455, 1.31
    z0 = mtr["z1"] + 0.025
    rc = 0.26          # round 1: the foot corners rounded off (a square corner had nowhere to fall and stood out as a
    # stiff pale lobe beside the bed's foot, ghost-like from the hall); softer bending, longer settle

    def keep(u, v):
        cu, cv = W / 2 - rc, rc
        if abs(u) > cu and v < cv:
            return (abs(u) - cu) ** 2 + (v - cv) ** 2 <= rc * rc
        return True
    ob = cloth_sheet("comforter", keep, (-W / 2, W / 2), (0.0, y_head - y_foot), 0.034,
                     lambda u, v: (cx + u, y_foot + v, z0), M["comforter"])
    simulate(ob, [bpy.data.objects["mattress"], bpy.data.objects["bed_frame"]], 80, mass=0.5, tension=20.0, shear=10.0,
             bending=1.5, quality=5, dist=0.006, friction=10.0, air=2.0)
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
        return abs(u) <= 0.24 and -0.53 <= v <= 0.53 and not (v < -0.05 and abs(u) < 0.005)   # the open zip
    # (round 1: the sleeves are tubes, below; as strips of the flat pattern they read as flat bands)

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
    for sgn in (-1, 1):
        _sleeve(f"jacket_sleeve{'L' if sgn < 0 else 'R'}", sgn, mw, loc.y, loc.z)
    return ob


def _sleeve(name, sgn, mw, ly, lz):
    """A sleeve as a hanging tube along the drape's sleeve line (pattern u = 0.245 .. 0.78 at v = 0): round at the
    shoulder, flattening front to back as it hangs, slack wrinkles, a little blouse above a narrower rib cuff (the
    material's cuff band, |u| > 0.72), the cuff's opening closed a centimetre inside. UVs follow the pattern so the
    twill and the rib match the body."""
    n_s, n_a = 44, 24
    s0, s1 = 0.03, 0.535
    cs = [s0 + (s1 - s0) * i / n_s for i in range(n_s + 1)]
    C = [mw @ _jacket_drape(sgn * (0.245 + s), 0.0, ly, lz) for s in cs]
    fwd = (mw.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    rings, uvs = [], []

    def radius(s):
        r = 0.034 + 0.016 * _smooth(s0, 0.11, s) - 0.006 * _smooth(0.15, 0.46, s)
        r += 0.004 * math.exp(-((s - 0.44) / 0.025) ** 2)
        return r * (1.0 - 0.2 * _smooth(0.47, 0.485, s))
    for i, s in enumerate(cs):
        c = C[i]
        t = (C[min(i + 1, n_s)] - C[max(i - 1, 0)]).normalized()
        f = (fwd - t * fwd.dot(t)).normalized()
        side = t.cross(f).normalized()
        r = radius(s)
        flat = 0.95 - 0.33 * _smooth(s0, 0.2, s)
        ring = []
        for k in range(n_a):
            a = 2 * math.pi * k / n_a
            w = 1.0 + 0.07 * math.sin(s * 23.0 + a * 2.0 + sgn) * _smooth(0.08, 0.2, s) + 0.035 * math.sin(s * 47.0 + a * 3.0)
            ring.append(bm.verts.new(c + side * (r * math.cos(a) * w) + f * (flat * r * math.sin(a) * w)))
        rings.append(ring)
        uvs.append([(sgn * (0.245 + s), (k / n_a - 0.5) * 0.24) for k in range(n_a + 1)])
    for i in range(n_s):
        for k in range(n_a):
            j = (k + 1) % n_a
            fc = bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
            for loop, uv in zip(fc.loops, (uvs[i][k], uvs[i][k + 1], uvs[i + 1][k + 1], uvs[i + 1][k])):
                loop[uvl].uv = uv
    # the cuff's opening: an inner ring a centimetre up inside, closed
    t_end = (C[-1] - C[-2]).normalized()
    inner = [bm.verts.new(C[-1] + (v.co - C[-1]) * 0.82 - t_end * 0.012) for v in rings[-1]]
    for k in range(n_a):
        j = (k + 1) % n_a
        fc = bm.faces.new((rings[-1][k], rings[-1][j], inner[j], inner[k]))
        for loop, uv in zip(fc.loops, (uvs[-1][k], uvs[-1][k + 1], uvs[-1][k + 1], uvs[-1][k])):
            loop[uvl].uv = uv
    bm.faces.new(list(reversed(inner)))
    top = bm.verts.new(C[0] - (C[1] - C[0]).normalized() * 0.01)
    for k in range(n_a):
        bm.faces.new((rings[0][(k + 1) % n_a], rings[0][k], top))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm(name, bm, M["jacket"])
    for p in ob.data.polygons:
        p.use_smooth = True
    ob.modifiers.new("sub", "SUBSURF").levels = 1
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


def _plane_curve(bvh, y0, zc, b0, b1, n, out=0.0, xs=1.0):
    """Points where the plane y = y0 (the bag's frame) meets a surface, by rays from (0, y0, zc) fanned through the
    angles b0..b1 (degrees, 0 = +X, 90 = up) in that plane: [(point pushed out along the normal by `out`, normal)]."""
    res = []
    for k in range(n + 1):
        be = math.radians(b0 + (b1 - b0) * k / n)
        d = Vector((math.cos(be) * xs, 0.0, math.sin(be))).normalized()
        loc, nrm, _i, _d = bvh.ray_cast(Vector((0.0, y0, zc)), d)
        if loc is None:
            continue
        if nrm.dot(d) < 0:
            nrm = -nrm
        res.append((loc + nrm * out, nrm))
    return res


def _on(bvh, p, out):
    """The nearest point of a surface to p, pushed out along its normal, and that normal."""
    loc, nrm, _i, _d = bvh.find_nearest(Vector(p))
    if (loc - Vector((0.0, 0.0, 0.215))).dot(nrm) < 0:
        nrm = -nrm
    return loc + nrm * out, nrm


def _spline(pts, nrms, step=0.006):
    """A Catmull-Rom curve through control points, resampled about every `step` metres, with the normals blended
    smoothly between the control points' (so swept straps bend instead of kinking at their control points)."""
    P = [Vector(q) for q in pts]
    N = [Vector(n).normalized() for n in nrms]
    out_p, out_n = [], []
    for i in range(len(P) - 1):
        p0 = P[i - 1] if i > 0 else P[0] * 2 - P[1]
        p1, p2 = P[i], P[i + 1]
        p3 = P[i + 2] if i + 2 < len(P) else P[-1] * 2 - P[-2]
        k = max(2, int(math.ceil((p2 - p1).length / step)))
        for j in range(k):
            t = j / k
            q = 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                       + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t)
            w = t * t * (3 - 2 * t)
            out_p.append(q)
            out_n.append((N[i] * (1 - w) + N[i + 1] * w).normalized())
    out_p.append(P[-1])
    out_n.append(N[-1])
    return out_p, out_n


def _zip(name, curve, mw, coil=0.003, tape=0.024):
    """A coil zip along a surface curve [(point, normal)] (bag frame): its tape as a thin strap lying on the cloth
    and the coil as a 6 mm bead on the tape."""
    pts = [p for p, _n in curve]
    nrm = [n for _p, n in curve]
    tp = sweep_n(f"{name}_tape", [p + n * 0.0005 for p, n in zip(pts, nrm)], tape, 0.0016, nrm, M["pack_dark"])
    cl = st.tube(f"{name}_coil", [tuple(p + n * (coil * 0.6)) for p, n in zip(pts, nrm)], coil, M["zip_coil"], res=3)
    for o in (tp, cl):
        o.matrix_world = mw
    return tp, cl


def _slider(name, curve, k, mw, down_local):
    """A zip's slider on the coil at curve index k, and its pull lying on the cloth, pointing downhill."""
    p, n = curve[k]
    t = (curve[min(k + 1, len(curve) - 1)][0] - curve[max(k - 1, 0)][0]).normalized()
    side = n.cross(t).normalized()
    rot = Matrix((t, side, n)).transposed().to_4x4()
    body = st.span(f"{name}_slider", (-0.009, 0.009), (-0.0065, 0.0065), (-0.002, 0.005), M["zip_metal"], bevel=0.0018)
    body.matrix_world = mw @ Matrix.Translation(p + n * 0.003) @ rot @ body.matrix_basis.copy()
    d = down_local - n * down_local.dot(n)
    d = d.normalized() if d.length > 0.2 else side
    s2 = n.cross(d).normalized()
    rot2 = Matrix((d, s2, n)).transposed().to_4x4()
    pull = st.span(f"{name}_pull", (0.004, 0.036), (-0.0045, 0.0045), (-0.0012, 0.0012), M["pack_web"], bevel=0.001)
    pull.matrix_world = mw @ Matrix.Translation(p + n * 0.0055) @ rot2 @ pull.matrix_basis.copy()
    tab = st.span(f"{name}_puller", (0.0, 0.016), (-0.0035, 0.0035), (-0.0014, 0.0014), M["zip_metal"], bevel=0.0009)
    tab.matrix_world = mw @ Matrix.Translation(p + n * 0.0062 + d * 0.026) @ rot2 @ tab.matrix_basis.copy()
    return body, pull, tab


def backpack():
    """A school backpack slumped on the rug against the chair's side, its back panel to the chair: a soft body thinner
    at the top, a front pocket; a coil zip round the main compartment (over the top and down the sides) and another
    over the pocket, with slider pulls lying on the cloth; 3 mm piping along the front and back panels' seams; a top
    grab loop; and the two padded shoulder straps, slack, coming off the top of the back panel over the bag's
    shoulders, down its sides and out onto the rug, their webbing ends running back to the bottom corners. Built in
    its own frame (front -Y, bottom at z = 0), leant back and set down, the bottom pressed flat on the rug; the straps
    are laid in the room's frame so their ends lie on the rug. (Round 1: the earlier bag had no straps in sight, its
    zips only painted, and read as a sack.)"""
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
        # round 1: soft creases where the slumped cloth gathers, low on the front and the sides (the smooth body
        # read as a moulded shell)
        low = max(0.0, 1.0 - abs(zn + 0.5) / 0.5)
        crease = low * (0.05 * math.sin(z * 48 + x * 7 + ph[3]) + 0.03 * math.sin(z * 83 - x * 15 + ph[4]))
        if y < 0:
            y *= 1.0 + crease
        x *= 1.0 + 0.6 * low * 0.05 * math.sin(z * 61 + y * 20 + ph[5])
        return x * (1 + wob * 2), y + wob, z
    body = superquadric("pack_body", a, b, c, 0.55, 0.22, 0.3, M["pack"], shape=body_shape)

    def pocket_shape(x, y, z):
        zn = (z - 0.1) / 0.1
        return x, y * (1.0 - 0.25 * max(0.0, zn)) - b * 1.02, z + 0.035
    pocket = superquadric("pack_pocket", 0.115, 0.042, 0.1, 0.45, 0.25, 0.3, M["pack"], nu=32, nv=20, shape=pocket_shape)
    lean = Matrix.Rotation(-math.radians(PACK["lean"]), 4, "X")
    unlean = lean.inverted()
    place = Matrix.Translation((PACK["x"], PACK["y"], st.RUG["t"])) @ Matrix.Rotation(math.radians(PACK["turn"]), 4, "Z")
    mw = place @ lean
    for o in (body, pocket):
        me = o.data
        for v in me.vertices:
            p = lean @ v.co
            if p.z < 0.03:
                p.z = max(0.0, p.z) ** 2 / 0.03
            v.co = unlean @ p
        me.update()
        o.modifiers.new("sub", "SUBSURF").levels = 1
        o.matrix_world = mw
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(body, dg)
    bvh_p = BVHTree.FromObject(pocket, dg)
    parts = [body, pocket]
    down = (mw.inverted().to_3x3() @ Vector((0.0, 0.0, -1.0))).normalized()
    # the main zip: over the top and down both sides to a third of the height, at the side gussets' middle
    main = _plane_curve(bvh, -0.012, c, -38.0, 218.0, 64)
    parts += _zip("pack_zip", main, mw)
    parts += _slider("pack_zipA", main, 38, mw, down)        # on the side toward the room
    parts += _slider("pack_zipB", main, 42, mw, down)
    # the pocket's zip over its top, one slider at its left shoulder
    pz = _plane_curve(bvh_p, -0.107, 0.13, 8.0, 172.0, 40)
    parts += _zip("pack_pzip", pz, mw, coil=0.0026, tape=0.02)
    parts += _slider("pack_pzipA", pz, 33, mw, down)
    # piping along the front and back panels' seams (not across the pressed bottom)
    for nm, y0 in (("front", -0.052), ("back", 0.05)):
        cur = [q for q in _plane_curve(bvh, y0, c, -62.0, 242.0, 90, out=0.0012)]
        parts.append(st.tube(f"pack_piping_{nm}", [tuple(q) for q, _n in cur], 0.0015, M["pack_dark"], res=2))
        parts[-1].matrix_world = mw
    # the grab loop: a webbing loop standing up from the top's back edge
    l0, n0 = _on(bvh, (-0.028, 0.03, 2 * c), 0.0)
    l1, n1 = _on(bvh, (0.028, 0.03, 2 * c), 0.0)
    loop_pts = [l0 - n0 * 0.002, l0 + n0 * 0.02 + Vector((0.004, 0, 0)), (l0 + l1) / 2 + (n0 + n1).normalized() * 0.036,
                l1 + n1 * 0.02 - Vector((0.004, 0, 0)), l1 - n1 * 0.002]
    lp, ln = _spline(loop_pts, [Vector((0, 1, 0))] * 5, 0.003)
    gl = sweep_n("pack_loop", lp, 0.022, 0.0028, ln, M["pack_web"])
    gl.matrix_world = mw
    parts.append(gl)
    # the shoulder straps, in the room's frame. Each is a slack loop from the top of the back panel to its bottom
    # corner: the padded strap over the shoulder, hanging flat against the side gusset, then out onto the rug in a
    # soft arc forward; a ladder buckle at the loop's end; the webbing back along the rug at the bag's base to the
    # bottom corner. Control points are splined (round 1 preview: the straight runs between a few points read as
    # folded paper)
    rug = st.RUG["t"]
    m3 = mw.to_3x3()
    up = Vector((0.0, 0.0, 1.0))

    def rugpt(qx, qy, h):
        w = mw @ Vector((qx, qy, 0.0))
        return Vector((w.x, w.y, rug + h))

    for s in (-1, 1):
        sd = "L" if s < 0 else "R"
        pts, nrm = [], []
        for q in ((s * 0.035, 0.07, 0.385), (s * 0.075, 0.05, 0.418), (s * 0.125, 0.025, 0.4), (s * 0.152, 0.0, 0.33),
                  (s * 0.16, -0.006, 0.25), (s * 0.16, -0.013, 0.17), (s * 0.158, -0.02, 0.1)):
            pt, nn = _on(bvh, q, 0.0072)
            pts.append(mw @ pt)
            nrm.append((m3 @ nn).normalized())
        sidew = (m3 @ Vector((s, 0.0, 0.0))).normalized()
        w = mw @ Vector((s * 0.188, -0.032, 0.04))
        pts.append(Vector((w.x, w.y, max(w.z, rug + 0.03))))
        nrm.append((sidew + up).normalized())
        for qx, qy in ((s * 0.215, -0.075), (s * 0.232, -0.135), (s * 0.224, -0.195), (s * 0.192, -0.243),
                       (s * 0.148, -0.27)):
            pts.append(rugpt(qx, qy, 0.0062))
            nrm.append(up)
        sp, sn = _spline(pts, nrm, 0.006)
        for i, q in enumerate(sp):
            q.z = max(q.z, rug + 0.0062)
        parts.append(sweep_n(f"pack_strap{sd}", [tuple(q) for q in sp], 0.06, 0.012, sn, M["pack_dark"]))
        # the ladder buckle at the padded end, along the strap's last direction
        bdir = sp[-1] - sp[-4]
        bdir.z = 0.0
        bdir.normalize()
        bpt = sp[-1] + bdir * 0.014
        bk = st.span(f"pack_buckle{sd}", (-0.012, 0.012), (-0.019, 0.019), (-0.0025, 0.0025), M["buckle"], bevel=0.0012)
        bk.matrix_world = Matrix.Translation((bpt.x, bpt.y, rug + 0.003)) @ Matrix((bdir, up.cross(bdir), up)).transposed().to_4x4()
        parts.append(bk)
        # the webbing: out of the buckle, turning back inside the strap's arc, along the bag's base, up to the corner
        web = [Vector((bpt.x, bpt.y, rug + 0.0012)), Vector((*(bpt + bdir * 0.03).xy, rug + 0.0012))]
        for qx, qy in ((s * 0.075, -0.25), (s * 0.1, -0.198), (s * 0.145, -0.15), (s * 0.166, -0.095),
                       (s * 0.168, -0.02), (s * 0.163, 0.045)):
            web.append(rugpt(qx, qy, 0.0012))
        end, en = _on(bvh, (s * 0.1, 0.075, 0.05), 0.002)
        web.append(mw @ end)
        wn = [up] * (len(web) - 1) + [(m3 @ en).normalized()]
        wp, wnn = _spline(web, wn, 0.006)
        k_last = max(2, int(math.ceil((web[-1] - web[-2]).length / 0.006)))
        for i, q in enumerate(wp):
            q.z = rug + 0.0012 if i <= len(wp) - 1 - k_last else max(q.z, rug + 0.0012)
        parts.append(sweep_n(f"pack_web{sd}", [tuple(q) for q in wp], 0.025, 0.0022, wnn, M["pack_web"]))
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


def _book_parts(h, name, w, d, t, cover):
    """A hardback in its holder's frame (spine along local Y at x = -w/2, lying in z 0..t): two cloth boards
    overhanging the page block by 3 mm on three sides, a rounded spine, the page block (its leaves' lines) inset."""
    bt = 0.0026
    st.span(f"{name}_board_b", (-w / 2, w / 2), (-d / 2, d / 2), (0.0, bt), M[cover], bevel=0.0011, parent=h)
    st.span(f"{name}_board_t", (-w / 2, w / 2), (-d / 2, d / 2), (t - bt, t), M[cover], bevel=0.0011, parent=h)
    sp = st.cyl(f"{name}_spine", t / 2, d, (-w / 2 + 0.002, 0.0, t / 2), M[cover], rot=(math.radians(90), 0, 0), verts=24,
                parent=h)
    sp.scale = (0.32, 1.0, 1.0)
    st.span(f"{name}_pages", (-w / 2 + 0.003, w / 2 - 0.003), (-d / 2 + 0.003, d / 2 - 0.003), (bt - 0.0002, t - bt + 0.0002),
            M["pages"], bevel=0.0006, parent=h)
    return h


def book(name, w, d, t, loc, turn, cover):
    """A hardback lying flat (plain cloth boards: no title, no picture)."""
    return _book_parts(st.holder(name, loc, turn), name, w, d, t, cover)


def book_upright(name, w, d, t, x_left, y_spine, z_base, cover, lean=0.0):
    """A hardback standing on a shelf, its spine to the room (-Y), its thickness along +X from x_left; `lean` tips
    it toward -X about its lower left edge (degrees), onto the book beside it."""
    h = st.holder(name)
    rot = Matrix(((0.0, 0.0, 1.0, 0.0), (1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)))
    base = Matrix.Translation((x_left, y_spine + w / 2, z_base + d / 2)) @ rot
    if lean:
        pivot = Vector((x_left, 0.0, z_base))
        base = (Matrix.Translation(pivot) @ Matrix.Rotation(-math.radians(lean), 4, "Y") @ Matrix.Translation(-pivot)) @ base
    h.matrix_world = base
    return _book_parts(h, name, w, d, t, cover)


def desk_things():
    top = st.DESK["top"]
    book("book_a", 0.205, 0.27, 0.03, (1.06, 3.44, top), 93.0, "book_a")
    book("book_b", 0.188, 0.245, 0.024, (1.065, 3.445, top + 0.03), 87.5, "book_b")
    book("notebook", 0.175, 0.245, 0.009, (0.25, 3.2, top), 4.0, "book_c")
    prof = [(0.0, 0.0), (0.03, 0.0), (0.0355, 0.004), (0.036, 0.012), (0.036, 0.19), (0.033, 0.205), (0.027, 0.215),
            (0.026, 0.222), (0.0, 0.222)]
    st.lathe("bottle", prof, (0.18, 3.5, top), M["bottle"], segs=40)
    st.lathe("bottle_cap", [(0.0, 0.0), (0.0275, 0.0), (0.028, 0.004), (0.028, 0.028), (0.026, 0.032), (0.0, 0.032)],
             (0.18, 3.5, top + 0.222), M["cord_dark"], segs=40)
    st.tube("bottle_loop", [(0.18 - 0.013, 3.5, top + 0.25), (0.18, 3.5, top + 0.272), (0.18 + 0.013, 3.5, top + 0.25)],
            0.0035, M["cord_dark"], res=3)
    s = st.STAND
    book("stand_book", 0.13, 0.2, 0.018, ((s["x0"] + s["x1"]) / 2 - 0.02, (s["y0"] + s["y1"]) / 2 + 0.03, s["h"]), -78.0, "book_d")
    pen_cup((0.2, 3.37))
    headphones((0.5, 3.15), -6.0)


def pen_cup(at):
    """A plain ceramic cup with pencils and pens leaning in it (grey, black, white, dark blue: nothing warm)."""
    top = st.DESK["top"]
    x, y = at
    st.lathe("pen_cup", [(0.0, 0.0), (0.033, 0.0), (0.0355, 0.003), (0.036, 0.1), (0.0345, 0.103), (0.0335, 0.1),
                         (0.033, 0.008), (0.0, 0.008)], (x, y, top), M["ceramic"], segs=40)
    rnd = random.Random(11)
    kinds = (("pencil_g", 0.0036, 6, 0.178), ("pen_w", 0.0048, 16, 0.142), ("pen_b", 0.0045, 16, 0.146),
             ("pencil_s", 0.0036, 6, 0.168), ("pencil_g", 0.0036, 6, 0.155))
    for i, (m, r, nv, ln) in enumerate(kinds):
        a = 2 * math.pi * i / len(kinds) + 0.4
        foot = Vector((x + 0.018 * math.cos(a), y + 0.018 * math.sin(a), top + 0.009 + r))
        tilt = math.radians(rnd.uniform(9.0, 15.0))
        d = Vector((math.cos(a) * math.sin(tilt), math.sin(a) * math.sin(tilt), math.cos(tilt)))
        rot = d.to_track_quat("Z", "Y").to_euler()
        c = foot + d * (ln / 2)
        st.cyl(f"pen{i}", r, ln, tuple(c), M[m], rot=rot, verts=nv)
        if nv == 6:
            st.cyl(f"pen{i}_tip", r, 0.018, tuple(foot + d * (ln + 0.009)), M["pencil_wood"], rot=rot, verts=12, r2=0.0006)
        else:
            st.cyl(f"pen{i}_cap", r * 1.08, 0.05, tuple(foot + d * (ln - 0.025)), M[m], rot=rot, verts=16)
            clip_at = foot + d * (ln - 0.03) + Vector((math.cos(a), math.sin(a), 0.0)) * (r * 1.08 + 0.0012)
            st.span(f"pen{i}_clip", (clip_at.x - 0.0012, clip_at.x + 0.0012), (clip_at.y - 0.0012, clip_at.y + 0.0012),
                    (clip_at.z - 0.02, clip_at.z + 0.02), M["zip_metal"], bevel=0.0005)


def headphones(at, turn):
    """Generic over-ear headphones lying flat: the padded band standing on its edge in a C, the cups turned flat
    with their cushions down, short yokes between. No logo, no marking."""
    top = st.DESK["top"]
    h = st.holder("phones", (at[0], at[1], top), turn)
    rb = 0.085
    pts, nrm = [], []
    for k in range(17):
        a = math.pi * k / 16
        pts.append((rb * math.cos(a), 0.02 + 0.075 * math.sin(a), 0.017))
        nrm.append((math.cos(a), math.sin(a), 0.0))
    band = sweep_n("phones_band", pts, 0.03, 0.011, nrm, M["phones"])
    band.parent = h
    pad = sweep_n("phones_bandpad", [(p[0] * 0.9, 0.02 + (p[1] - 0.02) * 0.88, p[2]) for p in pts[2:-2]], 0.022, 0.009,
                  nrm[2:-2], M["phones_pad"])
    pad.parent = h
    for s in (-1, 1):
        cx, cy = s * 0.098, -0.035
        st.lathe(f"phones_cushion{'L' if s < 0 else 'R'}", [(0.0, 0.0005), (0.03, 0.0), (0.042, 0.002), (0.047, 0.009),
                                                            (0.046, 0.016), (0.041, 0.02), (0.0, 0.02)],
                 (cx, cy, 0.0), M["phones_pad"], segs=40, parent=h).scale = (0.9, 1.0, 1.0)
        st.lathe(f"phones_cup{'L' if s < 0 else 'R'}", [(0.0, 0.0), (0.043, 0.0), (0.045, 0.006), (0.043, 0.02), (0.036, 0.029),
                                                        (0.02, 0.033), (0.0, 0.034)],
                 (cx, cy, 0.019), M["phones"], segs=40, parent=h).scale = (0.9, 1.0, 1.0)
        st.tube(f"phones_yoke{'L' if s < 0 else 'R'}", [(s * rb, 0.02, 0.017), (s * (rb + 0.012), 0.0, 0.024),
                                                       (cx + s * 0.03, cy + 0.01, 0.03)], 0.0035, M["phones"], res=3,
                parent=h)
    return h


def sweep_n(name, path, width, thick, normals, m, seg=12):
    """A flat strap swept along `path` with its broad face toward a normal given per point (straps that hang from
    a bag and then lie flat on the rug)."""
    bm = bmesh.new()
    pts = [Vector(p) for p in path]
    ns = [Vector(n).normalized() for n in normals]
    rows, prev = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = t.cross(ns[i])
        if side.length < 1e-6:
            side = prev if prev is not None else t.orthogonal()
        side.normalize()
        if prev is not None and side.dot(prev) < 0:
            side = -side
        prev = side
        nn = side.cross(t).normalized()
        prof = []
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            prof.append(p + side * (width / 2) * _sq(math.cos(ang), 0.35) + nn * (thick / 2) * _sq(math.sin(ang), 0.5))
        rows.append([bm.verts.new(q) for q in prof])
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bm.faces.new(rows[0])
    bm.faces.new(list(reversed(rows[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm(name, bm, m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------- the shelf's things, the hoodie, the hamper (round 1)
def shelf_things():
    """Seven plain hardbacks standing at the shelf's left end, the last one leaning, and a small snake plant in a
    pale pot at its right end: kept, watered. Nothing on a spine."""
    f = st.SHELF
    z = f["z"]
    x = f["x0"] + 0.03
    spec = ((0.145, 0.215, 0.028, "book_s0"), (0.16, 0.235, 0.034, "book_s1"), (0.15, 0.2, 0.022, "book_s2"),
            (0.135, 0.19, 0.04, "book_s3"), (0.155, 0.225, 0.026, "book_s4"), (0.14, 0.205, 0.03, "book_s5"))
    for i, (w, d, t, cov) in enumerate(spec):
        book_upright(f"shelf_book{i}", w, d, t, x, f["y0"] + 0.025, z, cov)
        x += t + 0.0015
    # the last one leans on the others: its lower left edge out from the row, so its left face rests on the top
    # corner of the book beside it
    w, d, t = 0.15, 0.21, 0.025
    lean = 16.0
    gap = spec[-1][1] * math.tan(math.radians(lean)) + 0.001
    book_upright("shelf_book6", w, d, t, x + gap, f["y0"] + 0.03, z, "book_s6", lean=lean)
    # the plant
    px, py = f["x1"] - 0.11, 3.5
    st.lathe("plant_pot", [(0.0, 0.0), (0.04, 0.0), (0.043, 0.004), (0.05, 0.08), (0.052, 0.084), (0.049, 0.086),
                           (0.046, 0.082), (0.0, 0.082)], (px, py, z), M["ceramic"], segs=48)
    st.cyl("plant_soil", 0.046, 0.004, (px, py, z + 0.074), M["soil"], verts=32)
    rnd = random.Random(4)
    for k in range(8):
        a = 2 * math.pi * k / 8 + rnd.uniform(-0.3, 0.3)
        rr = rnd.uniform(0.004, 0.022)
        ln = rnd.uniform(0.13, 0.23)
        wd = rnd.uniform(0.018, 0.028)
        tilt = rnd.uniform(4.0, 16.0)
        _blade(f"plant_leaf{k}", Vector((px + rr * math.cos(a), py + rr * math.sin(a), z + 0.07)), a, tilt, ln, wd,
               rnd.uniform(-25, 25))


def _blade(name, base, a, tilt, ln, wd, twist):
    """One snake-plant leaf: a stiff tapered blade, a little channelled, curving outward with height."""
    bm = bmesh.new()
    n_l, n_w = 14, 4
    rows = []
    out = Vector((math.cos(a), math.sin(a), 0.0))
    side0 = Vector((-math.sin(a), math.cos(a), 0.0))
    for i in range(n_l + 1):
        t = i / n_l
        lean = math.radians(tilt) * (0.4 + 0.6 * t)
        up = Vector((0, 0, 1)) * math.cos(lean) + out * math.sin(lean)
        c = base + out * (0.012 * t * t) + Vector((0, 0, ln * t)) + out * (ln * t * math.sin(math.radians(tilt)) * 0.5)
        tw = math.radians(twist) * t
        side = side0 * math.cos(tw) + out * math.sin(tw)
        half = wd / 2 * (math.sin(math.pi * min(1.0, 0.15 + t * 0.95)) ** 0.6) * (1.0 - t ** 3)
        row = []
        for j in range(n_w + 1):
            v = -1 + 2 * j / n_w
            row.append(bm.verts.new(c + side * (half * v) + side.cross(up).normalized() * (0.003 * (1 - v * v))))
        rows.append(row)
    for i in range(n_l):
        for j in range(n_w):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    ob = st.link_bm(name, bm, M["leaf"])
    sd = ob.modifiers.new("solid", "SOLIDIFY")
    sd.thickness, sd.offset = 0.0018, 0.0
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def hoodie(at, turn):
    """A grey hoodie folded square and left on the foot of the bed, on the throw: a soft rounded block that settles
    into the cloth under it (each vertex lifted onto the surface below), the sleeve fold a softer step on top, the
    hood's fold a rounded lump at its back edge, two drawstrings out over the front edge."""
    x, y = at
    a, b, c = 0.155, 0.125, 0.03
    rnd = random.Random(9)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]

    def shape(px, py, pz):
        zn = pz / (2 * c)
        step = 0.008 * _smooth(-0.02, 0.02, py - 0.01) * zn
        hood = 0.018 * math.exp(-((py - b * 0.62) / 0.045) ** 2) * math.exp(-(px / 0.09) ** 2) * zn
        wob = 0.003 * math.sin(px * 31 + ph[0]) * math.sin(py * 23 + ph[1]) + 0.002 * math.sin(px * 57 + py * 41 + ph[2])
        return px, py, pz + step + hood + wob * zn
    ob = superquadric("hoodie", a, b, c, 0.3, 0.12, 0.22, M["hoodie"], nu=40, nv=16, shape=shape)
    rot = Matrix.Rotation(math.radians(turn), 4, "Z")
    throw = bpy.data.objects["throw"]
    com = bpy.data.objects["comforter"]
    bpy.context.view_layer.update()
    me = ob.data
    for v in me.vertices:
        wpt = rot @ v.co
        ground = max(_top_of(throw, x + wpt.x, y + wpt.y), _top_of(com, x + wpt.x, y + wpt.y))
        v.co = Vector((wpt.x + x, wpt.y + y, wpt.z + ground - 0.006))
    me.update()
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    # drawstrings out over the front edge, their aglets on the throw
    for s in (-1, 1):
        p0 = rot @ Vector((s * 0.025, -b + 0.012, 0.0))
        g0 = max(_top_of(throw, x + p0.x, y + p0.y), _top_of(com, x + p0.x, y + p0.y))
        pts = [Vector((x + p0.x, y + p0.y, g0 + 2 * c - 0.006))]
        for k, (dx, dy, dz) in enumerate(((s * 0.03, -0.035, 0.0), (s * 0.05, -0.07, 0.0), (s * 0.075, -0.1, 0.0))):
            q = rot @ Vector((s * 0.025 + dx, -b + dy, 0.0))
            g = max(_top_of(throw, x + q.x, y + q.y), _top_of(com, x + q.x, y + q.y))
            pts.append(Vector((x + q.x, y + q.y, g + 0.003 + (0.02 if k == 0 else 0.0))))
        st.tube(f"hoodie_string{s}", [tuple(p) for p in pts], 0.0028, M["hoodie"], res=3)
        tip = pts[-1]
        d = (pts[-1] - pts[-2]).normalized()
        st.cyl(f"hoodie_aglet{s}", 0.0031, 0.016, tuple(tip + d * 0.008), M["phones"],
               rot=d.to_track_quat("Z", "Y").to_euler(), verts=12)
    return ob


def hamper(at):
    """A soft canvas laundry hamper by the closet: a fabric tube on a hidden wire frame, its rim a dark binding,
    the walls slack between the frame's stays (vertical wrinkles), a little slumped at the top."""
    x, y = at
    r0, hgt = 0.15, 0.46
    bm = bmesh.new()
    n_a, n_z = 48, 20
    rows = []
    for j in range(n_z + 1):
        t = j / n_z
        z = hgt * t
        row = []
        for k in range(n_a):
            a = 2 * math.pi * k / n_a
            stay = abs(math.cos(a * 2))            # four stays: the cloth slack between them
            slack = (1 - stay ** 6) * (0.012 * math.sin(math.pi * t) + 0.004 * math.sin(t * 17 + a * 5))
            rr = r0 * (0.96 + 0.04 * t) - slack - 0.006 * math.exp(-((t - 0.93) / 0.05) ** 2) * (1 - stay)
            row.append(bm.verts.new((x + rr * math.cos(a), y + rr * math.sin(a), z)))
        rows.append(row)
    for j in range(n_z):
        for k in range(n_a):
            i2 = (k + 1) % n_a
            bm.faces.new((rows[j][k], rows[j][i2], rows[j + 1][i2], rows[j + 1][k]))
    bm.faces.new(list(reversed(rows[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = st.link_bm("hamper", bm, M["hamper"])
    sd = ob.modifiers.new("solid", "SOLIDIFY")
    sd.thickness, sd.offset = 0.003, -1.0
    ob.modifiers.new("sub", "SUBSURF").levels = 1
    for p in ob.data.polygons:
        p.use_smooth = True
    ring = []
    for k in range(n_a):
        a = 2 * math.pi * k / n_a
        stay = abs(math.cos(a * 2))
        rr = r0 - 0.006 * (1 - stay)
        ring.append((x + rr * math.cos(a), y + rr * math.sin(a), hgt - 0.004))
    st.tube("hamper_rim", ring, 0.0075, M["hamper_rim"], res=3, closed=True)
    return ob
