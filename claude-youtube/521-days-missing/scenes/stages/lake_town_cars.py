"""Generic parked cars for lake_town: no make, no badge, no text, blank plates, lamps off. Seen at night and dawn as
dark shapes at a kerb, so they are built for silhouette and the sky's slide across clear-coated paint: a lofted lower
body with tucked rockers, tumblehome and a crowned hood, wheel arches cut by booleans with liners, a smooth
greenhouse split by material into glass, pillars and roof, tyres with rounded shoulders and rims, mirrors, handles,
smoked lamp lenses and blank plates laid on the body by ray casts.

The body and greenhouse geometry (stations, sections, lofts, ray-cast placement) is copied from this film's
desert_road_cars.py (not imported, so the two stages stay independent); the materials are lake_town's own.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import setkit as sk
import lake_town_mats as mt
import lake_town_geo as g_

M = mt.M
REG = {}


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob

SEDAN = dict(
    L=5.05, wb=2.95, wx=0.05, r=0.34, tw=0.235,
    st=dict(x=[-2.525, -2.49, -2.40, -2.15, -1.70, -1.0, 0.0, 1.0, 1.70, 2.20, 2.42, 2.50, 2.525],
            hw=[0.80, 0.875, 0.92, 0.94, 0.95, 0.955, 0.955, 0.955, 0.95, 0.94, 0.915, 0.87, 0.80],
            zb=[0.40, 0.33, 0.28, 0.24, 0.21, 0.20, 0.20, 0.20, 0.21, 0.23, 0.27, 0.32, 0.38],
            zt=[0.84, 0.94, 0.985, 1.0, 1.0, 0.99, 0.975, 0.955, 0.925, 0.885, 0.835, 0.78, 0.72]),
    tumble=0.06, shoulder=0.66, rb=0.05, rt=0.07, tuck=0.035, crown=0.03, clad=0.06,
    gh=dict(bxf=1.02, rxf=0.14, rxr=-0.96, bxr=-1.66, zr=1.455, rhw=0.66, rc=0.07, crown=0.035,
            black=[(-0.36, -0.24)], paint_rear=-1.10),
    seams=dict(door=[(1.0, 0.27, 0.99), (-0.29, 0.27, 1.0), (-1.30, 0.78, 1.0)],
               side_h=[(0.30, -1.30, 1.0)],
               top_long=[(0.82, 1.06, 2.42), (0.82, -2.42, -1.70)],
               top_across=[(1.07, 0.82), (-1.70, 0.82)],
               face=[(0.66, 1), (0.85, -1), (0.56, -1)]),
    head=dict(y=0.60, z=0.69, w=0.36, h=0.12), tail=dict(y=0.60, z=0.86, w=0.38, h=0.12, wrap=True),
    plate_r=0.64, grille_z=0.64, intake_z=0.42, handle_z=0.86, handles=(0.78, -0.50),
)
UTE = dict(
    L=4.95, wb=2.95, wx=-0.10, r=0.385, tw=0.255,
    st=dict(x=[-2.475, -2.45, -2.38, -2.10, -1.50, -0.50, 0.50, 1.30, 1.90, 2.25, 2.42, 2.465, 2.475],
            hw=[0.85, 0.92, 0.955, 0.965, 0.97, 0.97, 0.97, 0.97, 0.965, 0.95, 0.92, 0.88, 0.84],
            zb=[0.52, 0.47, 0.43, 0.40, 0.38, 0.37, 0.37, 0.38, 0.40, 0.43, 0.47, 0.51, 0.55],
            zt=[1.04, 1.12, 1.15, 1.16, 1.165, 1.165, 1.16, 1.15, 1.13, 1.105, 1.06, 1.0, 0.94]),
    tumble=0.06, shoulder=0.62, rb=0.06, rt=0.07, tuck=0.04, crown=0.025, clad=0.14,
    gh=dict(bxf=1.0, rxf=0.12, rxr=-2.25, bxr=-2.40, zr=1.79, rhw=0.79, rc=0.08, crown=0.03,
            black=[(-0.46, -0.34), (-1.62, -1.50)], paint_rear=-2.05),
    seams=dict(door=[(0.98, 0.42, 1.17), (-0.40, 0.42, 1.17), (-1.50, 0.88, 1.17)],
               side_h=[(0.53, -1.50, 0.98)],
               top_long=[(0.84, 1.04, 2.40)],
               top_across=[(1.04, 0.84)],
               face=[(0.72, 1), (0.66, -1), (0.56, -1)]),
    head=dict(y=0.64, z=0.90, w=0.34, h=0.13), tail=dict(y=0.80, z=1.03, w=0.14, h=0.34, wrap=False),
    plate_r=0.80, grille_z=0.84, intake_z=0.60, handle_z=1.04, handles=(0.70, -0.66),
)
# ---------------------------------------------------------------- smooth interpolation (monotone cubic)
def pchip(xk, yk, x):
    xk, yk = np.asarray(xk, float), np.asarray(yk, float)
    h = np.diff(xk)
    d = np.diff(yk) / h
    m = np.zeros_like(yk)
    for k in range(1, len(xk) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    m[0], m[-1] = d[0], d[-1]
    x = np.clip(np.asarray(x, float), xk[0], xk[-1])
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)
    t = (x - xk[i]) / h[i]
    t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * yk[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * yk[i + 1]
            + (t3 - t2) * h[i] * m[i + 1])


def stations(s, x):
    st = s["st"]
    return pchip(st["x"], st["hw"], x), pchip(st["x"], st["zb"], x), pchip(st["x"], st["zt"], x)


# ---------------------------------------------------------------- lower body
def body_half(s, hw, zb, zt):
    """Half section from the bottom centre round the side to the top centre: list of (y, z, region) with region
    0 underbody, 1 side, 2 top."""
    tuck, tum, crown = s["tuck"], s["tumble"], s["crown"]
    zsh = zb + s["shoulder"] * (zt - zb)
    rb = min(s["rb"], 0.3 * (zsh - zb))
    rt = min(s["rt"], 0.45 * (zt - zsh))
    P = []
    yb = hw - tuck - rb
    for t in (0.0, 0.5, 0.85):
        P.append((yb * t, zb, 0))
    for a in np.linspace(-math.pi / 2, 0.0, 5)[:]:
        P.append((yb + rb * math.cos(a), zb + rb + rb * math.sin(a), 0))
    for t in np.linspace(0.0, 1.0, 6)[1:]:
        P.append((hw - tuck * (1 - t) ** 2, zb + rb + (zsh - zb - rb) * t, 1))
    for t in np.linspace(0.0, 1.0, 5)[1:]:
        P.append((hw - tum * t * t, zsh + (zt - rt - zsh) * t, 1))
    yc = hw - tum - rt
    for a in np.linspace(0.0, math.pi / 2, 6)[1:]:
        P.append((yc + rt * math.cos(a), zt - rt + rt * math.sin(a), 2))
    for t in np.linspace(0.0, 1.0, 6)[1:]:
        y = yc * (1 - t)
        P.append((y, zt + crown * (1 - (y / yc) ** 2), 2))
    return P


def _ring(half, x):
    """Full closed ring (bottom centre, +y side, top centre, -y side) from a half section."""
    pts = [(x, y, z) for y, z, _ in half]
    reg = [r for _, _, r in half]
    pts += [(x, -y, z) for y, z, _ in half[-2:0:-1]]
    reg += reg[-2:0:-1]
    return pts, reg


def lower_body(name, s, mats):
    L2 = s["L"] / 2
    xs = np.concatenate([np.linspace(-L2, -L2 + 0.3, 7), np.linspace(-L2 + 0.35, L2 - 0.35, 44),
                         np.linspace(L2 - 0.3, L2, 7)])
    hw, zb, zt = stations(s, xs)
    rings, regs = [], []
    for i, x in enumerate(xs):
        r, g = _ring(body_half(s, hw[i], zb[i], zt[i]), x)
        rings.append(r)
        regs.append(g)
    # round the ends: two rings pulled toward the section's middle, then a cap
    for end, sgn in ((0, -1), (-1, 1)):
        base = np.array(rings[end])
        zc = (zb[end] + zt[end]) / 2
        extra = []
        for dx, k in ((0.014, 0.93), (0.024, 0.8)):
            r = base.copy()
            r[:, 0] += sgn * dx
            r[:, 1] *= k
            r[:, 2] = zc + (r[:, 2] - zc) * (0.6 + 0.4 * k)
            extra.append([tuple(p) for p in r])
        if end == 0:
            rings = extra[::-1] + rings
            regs = [regs[0]] * 2 + regs
        else:
            rings = rings + extra
            regs = regs + [regs[-1]] * 2
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(V[0])
    for i in range(len(V) - 1):
        for j in range(n):
            f = bm.faces.new((V[i][j], V[i][(j + 1) % n], V[i + 1][(j + 1) % n], V[i + 1][j]))
            rg = max(regs[i][j], regs[i][(j + 1) % n])
            zmid = (rings[i][j][2] + rings[i][(j + 1) % n][2]) / 2
            under = regs[i][j] == 0 and regs[i][(j + 1) % n] == 0
            f.material_index = 1 if (under or zmid < zb.min() + s["clad"] and rg == 1) else 0
    for end in (0, -1):
        f = bm.faces.new(V[end])
        f.material_index = 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(50))
    except AttributeError:
        pass
    ob = _link(bpy.data.objects.new(name, me))
    return ob, bvh


def side_y(s, x, z):
    """The lower body's half width at x and height z (side portion of the section)."""
    hw, zb, zt = (float(v[0]) for v in stations(s, np.array([x])))
    pts = [(y, zz) for y, zz, r in body_half(s, hw, zb, zt) if r == 1]
    ys, zs = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
    return float(np.interp(z, zs, ys))


# ---------------------------------------------------------------- greenhouse
def greenhouse(name, s, mats):
    g = s["gh"]
    bxf, rxf, rxr, bxr, zr, rhw, rc0, crown = g["bxf"], g["rxf"], g["rxr"], g["bxr"], g["zr"], g["rhw"], g["rc"], g["crown"]
    xs = np.unique(np.concatenate([np.linspace(bxr, rxr, 16), np.linspace(rxr, rxf, 40), np.linspace(rxf, bxf, 24)]))
    hw, zb, zt = stations(s, xs)
    tside = [0.0, 0.06, 0.2, 0.35, 0.5, 0.65, 0.8, 0.92, 1.0]
    rings, svals = [], None
    for i, x in enumerate(xs):
        yb = hw[i] - s["tumble"] - 0.03
        zbelt = zt[i] - 0.02
        if x >= rxf:
            f = (bxf - x) / (bxf - rxf)
            gf = min(1.0, f + 0.1 * f * (1 - f))
            ztop = zbelt + (zr - zbelt) * gf
            ytop = yb - (yb - rhw) * gf
            cr = crown * (0.6 + 0.4 * gf)
        elif x <= rxr:
            f = (x - bxr) / (rxr - bxr)
            gf = min(1.0, f + 0.15 * f * (1 - f))
            ztop = zbelt + (zr - zbelt) * gf
            ytop = yb - (yb - rhw) * gf
            cr = crown * (0.6 + 0.4 * gf)
        else:
            u = (x - rxr) / (rxf - rxr)
            ztop = zr + 0.012 * math.sin(math.pi * u)
            ytop = rhw
            cr = crown
        h = max(ztop - zbelt, 1e-4)
        rc = min(rc0, 0.45 * h)
        bow = 0.03 * h
        P, S = [], []
        for t in tside:
            P.append((yb + (ytop + rc - yb) * t + bow * math.sin(math.pi * t), zbelt + (ztop - rc - zbelt) * t))
            S.append(0.4 * t)
        for k, a in enumerate(np.linspace(0.0, math.pi / 2, 6)[1:]):
            P.append((ytop + rc * math.cos(a), ztop - rc + rc * math.sin(a)))
            S.append(0.4 + 0.15 * (k + 1) / 5)
        for k, t in enumerate(np.linspace(0.0, 1.0, 8)[1:]):
            y = ytop * (1 - t)
            P.append((y, ztop + cr * (1 - (y / max(ytop, 1e-4)) ** 2)))
            S.append(0.55 + 0.45 * (k + 1) / 7)
        full = [(x, y, z) for y, z in P] + [(x, -y, z) for y, z in P[-2::-1]]
        rings.append(full)
        svals = S + S[-2::-1]
    black = g["black"]
    paint_rear = g["paint_rear"]
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(V[0])
    for i in range(len(V) - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        for j in range(n - 1):
            sm = (svals[j] + svals[j + 1]) / 2
            f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
            if sm < 0.024:
                mi = 3                                            # belt seal
            elif sm < 0.4:                                        # side glass and pillars
                mi = 1
                if any(a <= xm <= b for a, b in black):
                    mi = 2
                if xm < paint_rear:
                    mi = 0
                if xm > bxf - 0.06:
                    mi = 2
            elif sm < 0.55:                                       # the corner: A pillar, roof rail, C/D pillar
                mi = 0
            else:                                                 # windscreen, roof, rear glass
                if xm > rxf + 0.05:
                    mi = 1 if (xm < bxf - 0.06 and sm > 0.6) else 2
                elif xm > rxf:
                    mi = 2
                elif xm >= rxr - 0.02:
                    mi = 0
                else:
                    mi = 1 if (xm > bxr + 0.05 and sm > 0.6) else 2
            f.material_index = mi
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # the normals must point out (up at the roof)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    if top.normal.z < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(40))
    except AttributeError:
        pass
    return _link(bpy.data.objects.new(name, me)), bvh


# ---------------------------------------------------------------- small parts
def _box(name, size, loc, m, bevel=0.0, rot=(0, 0, 0)):
    return sk.box(name, size, loc, m, bevel=bevel, rot=rot)


def _cyl(name, r, depth, loc, m, rot=(0, 0, 0), verts=24, r2=None, bevel=0.0):
    ob = sk.cyl(name, r, depth, loc, m, rot=rot, verts=verts, r2=r2)
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel, 3, "ANGLE"
        bv.angle_limit = math.radians(40)
    return ob


def _on(bvhs, origin, direction):
    """First hit on any of the given surfaces: (location, normal) or None."""
    best = None
    for b in bvhs:
        hit = b.ray_cast(Vector(origin), Vector(direction).normalized(), 10.0)
        if hit[0] is not None and (best is None or hit[3] < best[3]):
            best = hit
    return None if best is None else (best[0], best[1])


def _flush(name, size, bvhs, origin, direction, m, bevel=0.01, sink=0.5):
    """A bevelled box laid on the surface hit by a ray: its thin (x) axis along the surface normal, `sink` of its
    depth inside the body."""
    hit = _on(bvhs, origin, direction)
    if hit is None:
        return None
    p, nrm = hit
    nrm = nrm.normalized()
    y = Vector((0, 0, 1)).cross(nrm).normalized()                  # its long side stays level, whichever way the surface faces
    rot = Matrix((nrm, y, nrm.cross(y))).transposed().to_euler()
    ob = _box(name, size, tuple(p + nrm * size[0] * (0.5 - sink)), m, bevel=bevel)
    ob.rotation_euler = rot
    return ob


def _tyre(name, r, w, loc, m):
    """A lathe-turned tyre: rounded shoulders, bulged sidewalls; axis along Y."""
    rin = r * 0.66
    prof = [(rin, -w / 2 + 0.012), (r * 0.8, -w / 2 - 0.006), (r - 0.035, -w / 2 + 0.002), (r - 0.008, -w / 2 + 0.03),
            (r, -w / 4), (r, w / 4), (r - 0.008, w / 2 - 0.03), (r - 0.035, w / 2 - 0.002), (r * 0.8, w / 2 + 0.006),
            (rin, w / 2 - 0.012)]
    bm = bmesh.new()
    vs = [bm.verts.new((a, b, 0.0)) for a, b in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 1, 0), angle=2 * math.pi, steps=40, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    me.shade_smooth()
    ob = _link(bpy.data.objects.new(name, me))
    ob.location = loc
    return ob


def _wheel(name, r, loc, side, turn=0.0):
    """A plain five-spoke alloy: a stepped rim, tapered double spokes, a dark drum behind, a blank cap, five nuts."""
    b = g_.Buf()
    R = r * 0.655
    n = 48
    prof = ((R, -0.045), (R, 0.010), (R - 0.010, 0.016), (R - 0.022, 0.012), (R - 0.030, -0.010), (R - 0.034, -0.045))
    V, F = [], []
    for a, d in prof:
        V += [(a * math.cos(2 * math.pi * k / n), d, a * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for i in range(len(prof) - 1):
        F += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    b.add(V, F, 0, 0.5)
    b.cyl((0, -0.055, 0), (0, -0.050, 0), R - 0.004, m=1, n=40)
    for k in range(5):
        a = turn + 2 * math.pi * k / 5
        for off in (-0.10, 0.10):
            c, s_ = math.cos(a + off), math.sin(a + off)
            c2, s2 = math.cos(a + off * 0.72), math.sin(a + off * 0.72)
            p0, p1 = np.array((0.045 * c, 0.0, 0.045 * s_)), np.array(((R - 0.020) * c2, 0.002, (R - 0.020) * s2))
            b.beam(p0, p1, 0.030, 0.026, 0, 0.5, up=(0, 1, 0))
        an = a + math.pi / 5
        b.cyl((0.050 * math.cos(an), 0.004, 0.050 * math.sin(an)), (0.050 * math.cos(an), 0.012, 0.050 * math.sin(an)), 0.009, m=1, n=8)
    b.cyl((0, -0.03, 0), (0, 0.010, 0), 0.070, 0.066, 0, n=28)
    b.cyl((0, 0.010, 0), (0, 0.015, 0), 0.032, 0.029, 1, n=24)
    ob = b.obj(name, [M["rim"], M["black_trim"]], bevel=0.003, smooth=True)
    ob.location = loc
    ob.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
    return ob


def _tube(name, pts, r, m):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", r, 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    co = np.ones((len(pts), 4))
    co[:, :3] = np.asarray(pts)
    sp.points.foreach_set("co", co.ravel())
    ob = _link(bpy.data.objects.new(name, cu))
    ob.data.materials.append(m)
    return ob


HATCH = dict(
    L=4.40, wb=2.62, wx=0.03, r=0.32, tw=0.215,
    st=dict(x=[-2.20, -2.17, -2.10, -1.90, -1.50, -0.8, 0.0, 0.8, 1.40, 1.85, 2.08, 2.17, 2.20],
            hw=[0.80, 0.86, 0.89, 0.90, 0.905, 0.905, 0.905, 0.905, 0.9, 0.89, 0.86, 0.82, 0.76],
            zb=[0.42, 0.35, 0.30, 0.26, 0.22, 0.21, 0.21, 0.21, 0.22, 0.24, 0.28, 0.33, 0.39],
            zt=[0.92, 0.97, 0.99, 1.0, 1.0, 0.99, 0.975, 0.955, 0.925, 0.89, 0.84, 0.78, 0.72]),
    tumble=0.06, shoulder=0.64, rb=0.05, rt=0.07, tuck=0.035, crown=0.03, clad=0.06,
    gh=dict(bxf=0.95, rxf=0.10, rxr=-1.62, bxr=-1.98, zr=1.47, rhw=0.64, rc=0.07, crown=0.03,
            black=[(-0.30, -0.20)], paint_rear=-1.80),
    head=dict(y=0.58, z=0.70, w=0.32, h=0.12), tail=dict(y=0.62, z=0.95, w=0.14, h=0.24, wrap=False),
    plate_r=0.72, grille_z=0.62, intake_z=0.42, handle_z=0.88, handles=(0.65, -0.45),
)
SPEC = {"sedan": SEDAN, "suv": UTE, "hatch": HATCH}
for _k, _s in SPEC.items():
    _s["hw"] = max(_s["st"]["hw"])


def vehicle(name, kind, paint):
    """A generic car at the origin facing +X, parented to a holder empty. Lamps off."""
    s = SPEC[kind]
    holder = _link(bpy.data.objects.new(name, None))
    parts = []
    L2 = s["L"] / 2
    r = s["r"]
    g = s["gh"]
    body, bvh_b = lower_body(f"{name}_body", s, [paint, M["black_trim"]])
    axles = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    R = r + 0.075
    zc = r + 0.03
    for i, ax in enumerate(axles):
        cut = sk.cyl(f"{name}_archcut{i}", R, s["hw"] * 2 + 0.4, (ax, 0, zc), M["black_trim"], rot=(math.pi / 2, 0, 0), verts=48)
        cut.hide_render = True
        cut.display_type = "WIRE"
        bo = body.modifiers.new(f"arch{i}", "BOOLEAN")
        bo.operation, bo.object, bo.solver = "DIFFERENCE", cut, "EXACT"
        parts.append(cut)
        parts.append(sk.cyl(f"{name}_liner{i}", R - 0.006, s["hw"] * 2 - 0.16, (ax, 0, zc), M["black_trim"],
                            rot=(math.pi / 2, 0, 0), verts=48))
        for sy in (-1, 1):
            pts = []
            for a in np.linspace(math.radians(-8), math.radians(188), 30):
                x, z = ax + (R + 0.004) * math.cos(a), zc + (R + 0.004) * math.sin(a)
                y = side_y(s, x, max(z, float(stations(s, np.array([x]))[1][0]) + 0.02)) + 0.006
                pts.append((x, sy * y, z))
            parts.append(_tube(f"{name}_flare{i}{sy}", pts, 0.017, paint))
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    parts.append(body)
    gh, bvh_g = greenhouse(f"{name}_greenhouse", s, [paint, M["car_glass"], M["black_trim"], M["black_trim"]])
    parts.append(gh)
    bxf = g["bxf"]
    zbelt = float(stations(s, np.array([bxf - 0.15]))[2][0])
    for sy in (-1, 1):
        my = side_y(s, bxf - 0.14, zbelt - 0.05)
        parts.append(_box(f"{name}_mirror{sy}", (0.12, 0.17, 0.13), (bxf - 0.18, sy * (my + 0.13), zbelt + 0.1), M["black_trim"], bevel=0.03))
        parts.append(_box(f"{name}_mirrorarm{sy}", (0.07, 0.12, 0.035), (bxf - 0.14, sy * (my + 0.04), zbelt + 0.04), M["black_trim"], bevel=0.01))
        for k, hx in enumerate(s["handles"]):
            h = _flush(f"{name}_handle{sy}_{k}", (0.03, 0.16, 0.032), [bvh_b], (hx, sy * 2.0, s["handle_z"]), (0, -sy, 0),
                       M["black_trim"], bevel=0.01, sink=0.3)
            if h:
                parts.append(h)
    yw = s["hw"] - s["tw"] / 2 - 0.025
    for ax in axles:
        for sy in (-1, 1):
            parts.append(_tyre(f"{name}_tyre", r, s["tw"], (ax, sy * yw, r), M["tyre"]))
            parts.append(_wheel(f"{name}_wheel", r, (ax, sy * (yw + s["tw"] / 2 - 0.03), r), sy, turn=0.3 * ax + 0.2 * sy))
    hd, tl = s["head"], s["tail"]
    for sy in (-1, 1):
        o = _flush(f"{name}_head{sy}", (0.05, hd["w"], hd["h"]), [bvh_b], (L2 + 1.0, sy * hd["y"], hd["z"]), (-1, 0, 0),
                   M["lens_off"], bevel=0.02, sink=0.6)
        if o:
            parts.append(o)
        o = _flush(f"{name}_tail{sy}", (0.05, tl["w"], tl["h"]), [bvh_b], (-L2 - 1.0, sy * tl["y"], tl["z"]), (1, 0, 0),
                   M["tail_off"], bevel=0.018, sink=0.6)
        if o:
            parts.append(o)
    for nm, size, z, sgn, m in (("grille", (0.04, 0.78, 0.15), s["grille_z"], 1, M["black_trim"]),
                                ("intake", (0.04, 1.1, 0.11), s["intake_z"], 1, M["black_trim"]),
                                ("rubf", (0.04, 1.5, 0.05), s["intake_z"] + 0.1, 1, M["black_trim"]),
                                ("rubr", (0.04, 1.5, 0.06), s["intake_z"] + 0.04, -1, M["black_trim"]),
                                ("platef", (0.012, 0.3, 0.15), s["intake_z"] + 0.0, 1, M["plate"]),
                                ("plater", (0.012, 0.3, 0.15), s["plate_r"], -1, M["plate"])):
        o = _flush(f"{name}_{nm}", size, [bvh_b], (sgn * (L2 + 1.0), 0.0, z), (-sgn, 0, 0), m, bevel=0.006,
                   sink=0.3 if nm.startswith("plate") else 0.6)
        if o:
            parts.append(o)
    if kind == "suv":
        zroof = g["zr"] + g["crown"]
        for sy in (-1, 1):
            parts.append(_box(f"{name}_rail{sy}", (g["rxf"] - g["rxr"] - 0.3, 0.035, 0.035),
                              ((g["rxf"] + g["rxr"]) / 2, sy * (g["rhw"] - 0.1), zroof + 0.03), M["black_trim"], bevel=0.01))
    for p in parts:
        if p.parent is None:
            p.parent = holder
    holder["kind"] = kind
    REG[holder.name] = dict(kind=kind, parts=parts)
    return holder


def place(holder, x, y, heading_deg, ground):
    """Put the car on the ground: z, roll and pitch from the ground height under its four wheels."""
    s = SPEC[holder["kind"]]
    h = math.radians(heading_deg)
    fwd = np.array([math.cos(h), math.sin(h)])
    left = np.array([-math.sin(h), math.cos(h)])
    axles = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    yw = s["hw"] - s["tw"] / 2 - 0.025
    z = {}
    for ax in axles:
        for sy in (-1, 1):
            p = np.array([x, y]) + fwd * ax + left * sy * yw
            z[(ax, sy)] = float(ground(p[0], p[1]))
    zf = (z[(axles[0], 1)] + z[(axles[0], -1)]) / 2
    zr = (z[(axles[1], 1)] + z[(axles[1], -1)]) / 2
    zl = (z[(axles[0], 1)] + z[(axles[1], 1)]) / 2
    zrt = (z[(axles[0], -1)] + z[(axles[1], -1)]) / 2
    pitch = math.atan2(zf - zr, s["wb"])
    roll = math.atan2(zl - zrt, 2 * yw)
    zc = (zf + zr) / 2 - 0.012 + (zf - zr) / s["wb"] * (0 - (axles[0] + axles[1]) / 2)
    holder.rotation_mode = "XYZ"
    holder.rotation_euler = (roll, -pitch, h)
    holder.location = (x, y, zc)
