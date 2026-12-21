"""Paper and small things for this film's evidence table, built in Python: sheets that rest on what is under them
with a little cockle and curl, dropped onto whatever lies under them; a closed folder of grey board; a clipped stack;
a pen, a pencil, a paper clip and a binder clip; a mug and a document box. Every face is blank (the typeset records
are composited later).

Copied from the last film's evidence_table_paper.py (prize-that-became-a-prison) and cut down: that film's boarding
passes, receipt, photo prints, envelope, passport and highlighter are gone; closed_folder, stack, binder_clip,
pencil and doc_box are new; mug is that film's without the coffee.

A flat item is a grid in its own XY plane (object space = position on the sheet, so materials can key on it). It
is placed by a world matrix (a turn about Z and a position on the table), then each vertex is dropped by a ray onto
the table and everything already placed; the support is smoothed so stiff paper ramps over an edge instead of
following it, then the item's own rest shape (cockle, curl, lift) is added. Paper and board are single surfaces
(thick=0): at 0.1-0.5 mm a modelled edge only ever showed as a dark smooth-shaded band, so the sheet's edge is the
surface's own edge. The rest shape only ever lifts (cockle bumps up from a sheet that lies on the table, so its edges
sit down on the wood instead of hovering).
"""
import math
import random
from zlib import crc32  # noqa: F401

import bpy  # noqa: F401  (first)
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

TOP = 0.76
SUPPORT = []            # objects later items rest on (the table top, then every item as it is placed)


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def frame(x, y, turn_deg, z=None):
    return Matrix.Translation((x, y, TOP if z is None else z)) @ Matrix.Rotation(math.radians(turn_deg), 4, "Z")


def support_tree(footprint=None):
    """A BVH of the support objects (evaluated, so a Solidify counts) in world space. footprint = (xmin, ymin, xmax,
    ymax) skips objects whose bounds miss it."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    V, P = [], []
    for o in SUPPORT:
        if o.type not in ("MESH", "CURVE"):
            continue
        mw = o.matrix_world
        if footprint:
            pts = [mw @ Vector(c) for c in o.bound_box]
            if (max(p.x for p in pts) < footprint[0] or min(p.x for p in pts) > footprint[2] or
                    max(p.y for p in pts) < footprint[1] or min(p.y for p in pts) > footprint[3]):
                continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        base = len(V)
        V.extend(mw @ v.co for v in me.vertices)
        P.extend([base + i for i in p.vertices] for p in me.polygons)
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(V, P) if P else None


def drop(tree, p, top=None):
    """The support height under world point p (x, y)."""
    if tree is None:
        return TOP
    hit = tree.ray_cast(Vector((p[0], p[1], (top or TOP) + 0.8)), Vector((0, 0, -1)))
    return hit[0].z if hit[0] is not None else TOP


def settle(mw, samples, max_deg=6.0, step_deg=0.25):
    """A rigid flat thing at mw (local XY), resting on the support: the tilt (about local x and y) that brings its
    origin lowest while every sample point (local x, y) stays on or above the support. Returns (z0, a, b) for the
    plane z = z0 + a*x + b*y in local space (heights world)."""
    tree = support_tree(_footprint(mw, samples, 0.02))
    sup = [(x, y, drop(tree, mw @ Vector((x, y, 0.0)))) for x, y in samples]
    best = None
    n = int(max_deg / step_deg)
    for i in range(-n, n + 1):
        a = math.tan(math.radians(i * step_deg))
        for j in range(-n, n + 1):
            b = math.tan(math.radians(j * step_deg))
            z0 = max(sz - a * x - b * y for x, y, sz in sup)
            if best is None or z0 < best[0] - 1e-7:
                best = (z0, a, b)
    return best


def tilt_matrix(a, b):
    """Rotation taking local +Z to the normal of the plane z = a*x + b*y."""
    nrm = Vector((-a, -b, 1.0)).normalized()
    return Vector((0, 0, 1)).rotation_difference(nrm).to_matrix().to_4x4()


def _footprint(mw, pts, pad=0.01):
    w = [mw @ Vector((x, y, 0)) for x, y in pts]
    return (min(p.x for p in w) - pad, min(p.y for p in w) - pad, max(p.x for p in w) + pad, max(p.y for p in w) + pad)


def grid_bm(w, h, nx, ny, edit=None):
    """A w x h grid of quads centred on the origin, normals +Z. edit(x, y) -> (x, y) moves outline vertices (torn
    edges)."""
    bm = bmesh.new()
    rows = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * w, (j / ny - 0.5) * h
            if edit:
                x, y = edit(x, y, i, j)
            row.append(bm.verts.new((x, y, 0.0)))
        rows.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    return bm


def outline_bm(pts, step=0.004):
    """A triangulated, evenly subdivided polygon from an outline (counter-clockwise, local XY)."""
    bm = bmesh.new()
    vs = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(math.hypot(u1 - u0, v1 - v0) / step))
        for k in range(n):
            t = k / n
            vs.append(bm.verts.new((u0 + (u1 - u0) * t, v0 + (v1 - v0) * t, 0.0)))
    edges = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    for _ in range(3):
        long_e = [e for e in bm.edges if not e.is_boundary and e.calc_length() > step * 1.4]
        if not long_e:
            break
        bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=bm.edges[:])
    bm.normal_update()
    down = [f for f in bm.faces if f.normal.z < 0]
    if down:
        bmesh.ops.reverse_faces(bm, faces=down)
    bm.normal_update()
    return bm


def place_flat(name, bm, mw, m, thick, shape=None, gap=0.00006, stiff=6, solid_offset=1.0, support=True,
               footprint_pts=None, normalize=True):
    """Drop a flat bmesh (local XY) onto the support under world matrix mw, add the rest shape, give it thickness.
    Returns the object (its matrix_world is mw, so object space stays the sheet's own flat coordinates)."""
    vs = list(bm.verts)
    fp = _footprint(mw, footprint_pts or [(v.co.x, v.co.y) for v in vs[:: max(1, len(vs) // 200)]] +
                    [(min(v.co.x for v in vs), min(v.co.y for v in vs)), (max(v.co.x for v in vs), max(v.co.y for v in vs))])
    tree = support_tree(fp)
    z0 = mw.translation.z
    base = {}
    for v in vs:
        p = mw @ Vector((v.co.x, v.co.y, 0.0))
        base[v] = drop(tree, p) - z0 + gap
    sm = dict(base)
    for _ in range(stiff):           # stiff sheet: it ramps over an edge instead of following it
        new = {}
        for v in vs:
            nb = [sm[e.other_vert(v)] for e in v.link_edges]
            new[v] = max(base[v], 0.5 * sm[v] + 0.5 * sum(nb) / len(nb)) if nb else sm[v]
        sm = new
    lift = {v: (shape(v.co.x, v.co.y) if shape else 0.0) for v in vs}
    lo = min(lift.values()) if normalize else 0.0
    for v in vs:
        v.co.z = sm[v] + lift[v] - lo
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.matrix_world = mw
    ob.data.materials.append(m)
    if thick > 0.0:
        so = ob.modifiers.new("thickness", "SOLIDIFY")
        so.thickness, so.offset, so.use_even_offset = thick, solid_offset, True
        so.use_quality_normals = True
    if support:
        SUPPORT.append(ob)
    return ob


def waves(rng, amp, wl=0.16):
    """Gentle low-frequency waviness (metres)."""
    terms = [(rng.uniform(0.6, 1.4) * 2 * math.pi / wl, rng.uniform(0.6, 1.4) * 2 * math.pi / wl, rng.uniform(0, 6.3),
              rng.uniform(0, 6.3), rng.uniform(0.5, 1.0)) for _ in range(3)]
    return lambda x, y: amp * sum(a * math.sin(kx * x + px) * math.sin(ky * y + py) for kx, ky, px, py, a in terms) / 2.0


def _softplus(v, k):
    """A smooth max(0, v) with a knee of width k (never below 0; k / 2 at v = 0)."""
    return 0.5 * (v + math.sqrt(v * v + k * k))


def sheet_shape(w, h, seed, corners=(0.0, 0.0, 0.0, 0.0), edge=None, wave=0.0006, bow=0.0, cockle=0.0,
                cockle_wl=0.08, rest_edge=0.012, folds=0.0):
    """The rest shape of a sheet lying on a flat support (m, lifts only). wave: the old gentle waviness, now only
    upward (a sheet touches the table between its bumps). cockle: a resting cockle of that height over cockle_wl
    wavelengths, tapered to a quarter within rest_edge of the edges so the edges sit down. corners: lifts (m) at
    (-x-y, +x-y, +x+y, -x+y); edge = (side, lift) curls a whole edge ('x-', 'x+', 'y-', 'y+'); bow lifts both long
    ends (a sheet that was rolled); folds > 0: an old tri-fold opened out, a ridge of that height along y = +h/6 (the
    mountain fold) and the panels either side of the valley at y = -h/6 lifted a little toward it."""
    rng = random.Random(seed)
    wv = waves(rng, wave)
    ck = waves(rng, 1.0, cockle_wl) if cockle else None
    ck2 = waves(rng, 0.5, cockle_wl * 0.55) if cockle else None

    def f(x, y):
        u, v = 2 * x / w, 2 * y / h
        z = _softplus(wv(x, y) - 0.2 * wave, wave * 0.4) if wave else 0.0
        if ck:
            e = min(w / 2 - abs(x), h / 2 - abs(y))
            taper = 0.25 + 0.75 * min(1.0, max(0.0, e / rest_edge)) ** 1.5
            z += cockle * taper * _softplus(ck(x, y) + ck2(x, y) - 0.3, 0.3) / 1.2
        if folds:
            z += folds * math.exp(-((y - h / 6) / 0.009) ** 2)
            z += folds * 0.7 * (1 - math.exp(-((y + h / 6) / 0.005) ** 2)) * math.exp(-((y + h / 6) / 0.035) ** 2)
        for (sx, sy), c in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), corners):
            if c:
                z += c * (max(0.0, (sx * u + sy * v) / 2.0 - 0.35) / 0.65) ** 2.2
        if edge:
            side, c = edge
            t = {"x-": -u, "x+": u, "y-": -v, "y+": v}[side]
            z += c * max(0.0, (t - 0.55) / 0.45) ** 2
        if bow:
            z += bow * v * v
        return z
    return f


def sheet(name, m, w, h, x, y, turn, thick=0.0, step=0.005, shape=None, stiff=6, gap=0.00008):
    nx, ny = max(2, round(w / step)), max(2, round(h / step))
    return place_flat(name, grid_bm(w, h, nx, ny), frame(x, y, turn), m, thick, shape=shape, stiff=stiff, gap=gap)


def manila_folder(name, m, x, y, turn, w=0.30, d=0.235, tab=(0.02, 0.12)):
    """An open top-tab folder: two panels either side of the fold (local x along the fold, panels at +-y), the
    scored fold standing a little proud, the back panel's cut tab beyond its far edge."""
    rng = random.Random(11)
    wv = waves(rng, 0.0005, 0.2)

    def f(px, py):
        z = 0.0032 * math.exp(-(py / 0.011) ** 2) + 0.0012 * math.exp(-((abs(py) - 0.009) / 0.003) ** 2)
        z += 0.0025 * (abs(py) / d) ** 2.5 + wv(px, py)
        return z
    mw = frame(x, y, turn)
    body = place_flat(name, grid_bm(w, 2 * d, 60, 120), mw, m, 0.00038, shape=f, stiff=4)
    t0, t1 = tab
    tx0, tx1 = -w / 2 + t0, -w / 2 + t1
    pts = [(tx0, d - 0.0008), (tx1, d - 0.0008), (tx1 - 0.006, d + 0.0125), (tx0 + 0.006, d + 0.0125)]
    SUPPORT.remove(body)
    tabob = place_flat(name + "_tab", outline_bm(pts, 0.003), mw, m, 0.00038, shape=lambda px, py: f(px, d) - 0.00005, stiff=0,
                       normalize=False)
    SUPPORT.insert(len(SUPPORT) - 1, body)
    return body, tabob


def _resting(mw_xy, half_len, r, n=13):
    """A round bar of radius r lying along local x (half length half_len): its centre height and pitch (radians,
    + lifts the +x end) resting on the support at its lowest."""
    samples = [(-half_len + 2 * half_len * k / (n - 1), dy) for k in range(n) for dy in (-r * 0.5, 0.0, r * 0.5)]
    z0, a, _ = settle(mw_xy, samples, 10.0, 0.2)
    return z0 + r, math.atan(a)


def _solid_of_revolution(name, profile, m, segs=48):
    """A lathe: profile = [(radius, z), ...] round local Z, capped where radius is 0."""
    bm = bmesh.new()
    rings = []
    for rr, zz in profile:
        if rr < 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, zz))])
        else:
            rings.append([bm.verts.new((rr * math.cos(2 * math.pi * k / segs), rr * math.sin(2 * math.pi * k / segs), zz)) for k in range(segs)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(segs):
                bm.faces.new((a[0], b[k], b[(k + 1) % segs]))
        elif len(b) == 1:
            for k in range(segs):
                bm.faces.new((a[(k + 1) % segs], a[k], b[0]))
        else:
            for k in range(segs):
                bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = link(bpy.data.objects.new(name, me))
    ob.data.materials.append(m)
    return ob


def pen(name, m_body, m_tip, m_clip, x, y, turn):
    """A plain capped ballpoint, 143 mm, lying on its side: body, cap with clip, a metal tip ring. No print."""
    L, r = 0.143, 0.0046
    mw = frame(x, y, turn)
    z, pitch = _resting(mw, L / 2, r)
    prof = [(0.0, -L / 2), (0.0011, -L / 2 + 0.0003), (0.0016, -L / 2 + 0.003), (0.0028, -L / 2 + 0.009), (r * 0.92, -L / 2 + 0.02),
            (r, -L / 2 + 0.03), (r, L / 2 - 0.006), (r * 0.9, L / 2 - 0.0015), (r * 0.6, L / 2), (0.0, L / 2)]
    body = _solid_of_revolution(name, prof, m_body, 32)
    ring = _solid_of_revolution(name + "_ring", [(0.0, -0.0001), (r * 1.02, 0.0), (r * 1.02, 0.0016), (0.0, 0.0017)], m_tip, 32)
    ring.location = (0, 0, -L / 2 + 0.035)
    tip = _solid_of_revolution(name + "_tip", [(0.0, -L / 2 - 0.0012), (0.0006, -L / 2 - 0.0006), (0.0011, -L / 2 + 0.0004), (0.0, -L / 2 + 0.0004)], m_tip, 16)
    clip = bpy.data.objects.new(name + "_clip", bpy.data.meshes.new(name + "_clip"))
    link(clip)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.0, r + 0.0011, L / 2 - 0.028)) @ Matrix.Diagonal((0.0032, 0.0013, 0.042, 1)))
    bm.to_mesh(clip.data)
    bm.free()
    clip.data.materials.append(m_clip)
    bv = clip.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments = 0.0005, 2
    root = link(bpy.data.objects.new(name + "_root", None))
    # the pen lies along local x: its own axis (Z) turned to X, rolled so the clip sits a little off the top
    root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ \
        Matrix.Rotation(-pitch, 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(30), 4, "Z")
    for o in (body, ring, tip, clip):
        o.parent = root
    return [root, body, ring, tip, clip]


def paper_clip(name, m, x, y, turn, z=None):
    """A 33 mm gem clip lying flat (a wire curve)."""
    r = 0.00042
    pts2 = [(0.0, 0.0), (0.024, 0.0), (0.028, 0.0035), (0.024, 0.0068), (-0.004, 0.0068), (-0.0075, 0.0034),
            (-0.004, 0.0009), (0.019, 0.0009), (0.0215, 0.0034), (0.019, 0.0058), (0.0035, 0.0058)]
    mw = frame(x, y, turn)
    if z is None:
        tree = support_tree(_footprint(mw, [(-0.01, -0.002), (0.03, 0.008)]))
        z = max(drop(tree, mw @ Vector((px, py, 0))) for px, py in pts2[:6]) + r
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 3, 6
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts2) - 1)
    for p, (px, py) in zip(sp.points, pts2):
        p.co = (px, py, 0.0, 1.0)
    ob = link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    ob.matrix_world = frame(x, y, turn, z)
    return ob


def closed_folder(name, m_board, m_paper, x, y, turn, w=0.24, h=0.315, sheets=4, tab=(0.04, 0.13), seed=5):
    """A closed top-tab folder with a few A4 sheets in it, lying flat: the back board, the sheets dropped onto it
    (their right edges peeking a few millimetres out of the fold side), then the front board dropped onto the sheets,
    so it sits a little proud over them and ramps down to the open edge. Plain board, no print. Local y is the
    folder's height (tab at +y), the fold along -x."""
    rng = random.Random(seed)
    mw = frame(x, y, turn)
    out = [place_flat(name + "_back", grid_bm(w, h, 24, 32), mw, m_board, 0.0, stiff=2)]
    for i in range(sheets):
        dx = 0.006 + rng.uniform(-0.0015, 0.0025)
        dy = -0.004 + rng.uniform(-0.002, 0.002)
        sw, sh = 0.210, 0.297
        smw = mw @ Matrix.Translation((w / 2 - sw / 2 - 0.008 + dx, dy, 0.0)) @ Matrix.Rotation(
            math.radians(rng.uniform(-0.6, 0.6)), 4, "Z")
        out.append(place_flat(f"{name}_sheet{i}", grid_bm(sw, sh, 21, 30), smw, m_paper, 0.0,
                              shape=sheet_shape(sw, sh, seed + i, wave=0.0004), stiff=4))
    front = place_flat(name + "_front", grid_bm(w - 0.004, h - 0.006, 24, 32),
                       mw @ Matrix.Translation((-0.002, -0.003, 0.0)), m_board, 0.0,
                       shape=sheet_shape(w, h, seed + 9, corners=(0.0, 0.004, 0.0, 0.0), wave=0.0005), stiff=10)
    out.append(front)
    t0, t1 = tab
    tx0, tx1 = -w / 2 + t0, -w / 2 + t1
    pts = [(tx0, h / 2 - 0.0008), (tx1, h / 2 - 0.0008), (tx1 - 0.006, h / 2 + 0.0125), (tx0 + 0.006, h / 2 + 0.0125)]
    SUPPORT.remove(front)
    out.append(place_flat(name + "_tab", outline_bm(pts, 0.003), mw, m_board, 0.0, stiff=0, normalize=False))
    SUPPORT.append(front)
    return out


def stack(name, m, x, y, turn, n=4, seed=21, w=0.210, h=0.297, spread=0.004):
    """A short stack of n loose A4 sheets squared up by hand: each a few millimetres and a fraction of a degree off
    the one under it, dropped onto it, the top one with a soft wave. Returns the sheets, bottom first."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        dx, dy = rng.uniform(-spread, spread), rng.uniform(-spread, spread) * 0.35
        mw = frame(x, y, turn) @ Matrix.Translation((dx, dy, 0.0)) @ Matrix.Rotation(math.radians(rng.uniform(-0.9, 0.9)), 4, "Z")
        shape = sheet_shape(w, h, seed + 3 * i, wave=0.0004, corners=(0.0, 0.0025 if i == n - 1 else 0.0, 0.0, 0.0))
        out.append(place_flat(f"{name}_{i}", grid_bm(w, h, 21, 30), mw, m, 0.0, shape=shape, stiff=5))
    return out


def binder_clip(name, m_body, m_wire, x, y, turn, width=0.025, depth=0.0135, back=0.0095):
    """A plain black binder clip gripping the edge of what lies under it at (x, y): its jaws along local x, the paper
    edge at local y = 0 and the paper toward -y. The bottom jaw lies on the table, the back stands `back` tall just
    past the edge, the top face slopes down onto the paper; one wire handle is folded flat forward onto the paper.
    The paper's height at the jaw is read from the support, so the top jaw closes on it."""
    mw = frame(x, y, turn)
    tree = support_tree(_footprint(mw, [(-width, -depth - 0.04), (width, 0.004)]))
    s_top = max(drop(tree, mw @ Vector((px, -depth + 0.002, 0.0))) for px in (-width / 2, 0.0, width / 2)) - TOP
    t = 0.0004
    yb, yj = 0.0015, -depth
    prof = [(yj, 0.0), (yb, 0.0), (yb, back), (yj, s_top + t)]
    bm = bmesh.new()
    rings = []
    for sx in (-width / 2, width / 2):
        rings.append([bm.verts.new((sx, py, pz)) for py, pz in prof])
    a, b = rings
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    body = link(bpy.data.objects.new(name, me))
    body.data.materials.append(m_body)
    bv = body.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.0004, 3, "ANGLE"
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    body.matrix_world = frame(x, y, turn, TOP)
    # the folded handle: from the pivots in the jaw lips, flat over the paper, a narrowing loop
    r = 0.00055
    zt = s_top + t + r
    hw = width / 2 - 0.0015
    pts = [(-hw, yj + 0.001, zt + 0.0002), (-hw + 0.0012, yj - 0.008, zt), (-0.0075, yj - 0.026, zt), (-0.0045, yj - 0.0305, zt),
           (0.0045, yj - 0.0305, zt), (0.0075, yj - 0.026, zt), (hw - 0.0012, yj - 0.008, zt), (hw, yj + 0.001, zt + 0.0002)]
    cu = bpy.data.curves.new(name + "_handle", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 3, 8
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, co in zip(sp.bezier_points, pts):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    handle = link(bpy.data.objects.new(name + "_handle", cu))
    handle.data.materials.append(m_wire)
    handle.matrix_world = frame(x, y, turn, TOP)
    return [body, handle]


def pencil(name, m_paint, m_wood, m_lead, x, y, turn, L=0.172, flats=0.0071, cone=0.019):
    """A plain hexagonal pencil, sharpened, lying on one of its flats (no ferrule, no print): a painted body, the
    bare wood cone, the graphite point. Its length runs along local x, the point toward +x."""
    rv = flats / 2 / math.cos(math.pi / 6)
    body_len = L - cone
    parts = []
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=rv, radius2=rv, depth=body_len)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    body = link(bpy.data.objects.new(name, me))
    body.data.materials.append(m_paint)
    bv = body.modifiers.new("bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = 0.00035, 2, "ANGLE"
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    for p in me.polygons:
        p.use_smooth = True
    body.location = (0.0, 0.0, -L / 2 + body_len / 2)
    parts.append(body)
    tip_len = 0.0035
    wood = _solid_of_revolution(name + "_wood", [(0.0, 0.0), (flats / 2 * 0.98, 0.0), (0.0011, cone - tip_len), (0.0, cone - tip_len)], m_wood, 32)
    wood.location = (0.0, 0.0, -L / 2 + body_len)
    lead = _solid_of_revolution(name + "_lead", [(0.0, -0.0002), (0.00112, -0.0002), (0.00016, tip_len - 0.0002), (0.0, tip_len)], m_lead, 24)
    lead.location = (0.0, 0.0, -L / 2 + body_len + cone - tip_len)
    parts += [wood, lead]
    mw = frame(x, y, turn)
    tree = support_tree(_footprint(mw, [(-L / 2, -0.004), (L / 2, 0.004)]))
    z = max(drop(tree, mw @ Vector((px, 0.0, 0.0))) for px in (-L / 2, -L / 4, 0.0, L / 4, L / 2 - cone)) + flats / 2
    root = link(bpy.data.objects.new(name + "_root", None))
    # local Z (the pencil's axis) turned to +x; the hexagon rolled so a flat lies on the table
    # roll the hexagon so one flat faces local +x, which the turn to +x lays on the table
    roll = 30.0 if abs(body.data.vertices[0].co.y) < 1e-6 else 0.0
    root.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ \
        Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(roll), 4, "Z")
    for o in parts:
        o.parent = root
    return [root] + parts


def mug(name, m_glaze, m_foot, x, y, turn):
    """A stoneware mug, 85 mm across, 95 mm tall, glazed inside and out with a bare foot ring, empty; the handle a D
    of glazed clay (the last film's mug without its coffee)."""
    R, H, t = 0.0425, 0.095, 0.0045
    outer = [(0.0, 0.0), (R - 0.006, 0.0), (R - 0.003, 0.0012), (R - 0.0015, 0.006), (R, 0.012), (R, H - 0.004), (R - 0.0006, H - 0.0008),
             (R - t * 0.5, H), (R - t + 0.0006, H - 0.0008), (R - t, H - 0.004), (R - t, 0.012), (R - t - 0.004, t + 0.002), (0.0, t + 0.0015)]
    body = _solid_of_revolution(name, outer, m_glaze, 64)
    body.data.materials.append(m_foot)
    for p in body.data.polygons:           # the unglazed foot ring
        c = p.center
        if c.z < 0.0035 and math.hypot(c.x, c.y) > R - 0.009:
            p.material_index = 1
    cu = bpy.data.curves.new(name + "_handle", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", 0.0052, 4, 12
    sp = cu.splines.new("BEZIER")
    hp = [(R - 0.003, 0.0, H - 0.017), (R + 0.022, 0.0, H - 0.026), (R + 0.026, 0.0, H - 0.05), (R + 0.016, 0.0, H - 0.07), (R - 0.003, 0.0, H - 0.076)]
    sp.bezier_points.add(len(hp) - 1)
    for bp, co in zip(sp.bezier_points, hp):
        bp.co = co
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    handle = link(bpy.data.objects.new(name + "_handle", cu))
    handle.data.materials.append(m_glaze)
    handle.scale = (1.0, 1.35, 1.0)
    mw = frame(x, y, turn)
    tree = support_tree(_footprint(mw, [(-R, -R), (R, R)]))
    z = max(drop(tree, mw @ Vector((R * 0.8 * math.cos(a), R * 0.8 * math.sin(a), 0))) for a in (0, 1.6, 3.1, 4.7))
    root = link(bpy.data.objects.new(name + "_root", None))
    root.matrix_world = frame(x, y, turn, z)
    for o in (body, handle):
        o.parent = root
    return [root, body, handle]


def doc_box(name, m, x, y, turn, size=(0.33, 0.255, 0.105), lid=0.034, wall=0.0025):
    """A closed archive box of grey board: the base, and a lid 3 mm larger all round that comes down `lid` over it,
    every edge softly rounded. Plain: no label, no print."""
    import setkit as sk
    L, W, H = size
    base = sk.box(name + "_base", (L, W, H - 0.002), (0.0, 0.0, (H - 0.002) / 2), m, bevel=0.0015)
    top = sk.box(name + "_lid", (L + 2 * wall + 0.001, W + 2 * wall + 0.001, lid), (0.0, 0.0, H - lid / 2 + 0.0005), m,
                 bevel=0.002)
    root = link(bpy.data.objects.new(name + "_root", None))
    root.matrix_world = frame(x, y, turn, TOP)
    for o in (base, top):
        o.parent = root
    return [root, base, top]
