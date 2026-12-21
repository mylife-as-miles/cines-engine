"""Generic vehicles for the desert road, modelled in Python at real sizes: no make, no badge, no insignia, no text,
blank plates. Built at the origin facing +X (+Y is the car's left), parented to a holder empty that `place` puts on
the ground (z, roll and pitch from the four wheel contacts).

    vehicle(name, kind)       kind: "suv" (the dark generic vehicle) | "patrol" (a generic marked sedan) |
                              "patrol_suv" (a generic marked utility vehicle)
    set_lamps(holder, ...)    head lamps, tail lamps and (patrol) the light bar, per camera

Lower body: a loft of rounded sections along the length (a tucked rocker, a shoulder, tumblehome into a crowned hood
and deck), rounded at both ends, wheel arches cut by booleans with dark liners and a painted flare lip. Greenhouse:
one smooth loft from the belt to the roof whose faces are split by material into a curved windscreen, side glass,
rear glass, painted A and C pillars, black B pillars, a crowned roof and a rubber belt seal. Panel gaps and the
patrol livery band are in the paint shader (car coordinates). Lamps, grille, handles, mirrors and plates are placed
on the body by ray casts. Wheels: lathe-turned tyres with rounded sidewalls, rims, caps. The patrol vehicles carry a
light bar (black extrusion, clear lens, LED modules in cold white and blue, never red, never amber), a push bar and
an A-pillar spotlight. Every tail, brake and marker lens is dark smoked glass unless lit, and lit it is near neutral.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import setkit as sk
import desert_road_mats as mt

M = mt.M
REG = {}          # holder name -> dict(kind, parts, head, tail, lights)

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
SPEC = {
    "patrol": dict(SEDAN, paint=(0.66, 0.665, 0.67), band=(0.50, 0.74, -1.30, 1.0), dust=0.3),
    "patrol_suv": dict(UTE, paint=(0.66, 0.665, 0.67), band=(0.60, 0.86, -1.50, 0.98), dust=0.3),
    "suv": dict(UTE, paint=(0.03, 0.035, 0.04), band=None, dust=0.35),
}
for _k, _s in SPEC.items():
    _s["hw"] = max(_s["st"]["hw"])
BAND = (0.02, 0.024, 0.032)


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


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
    # a frame with x on the normal and y kept horizontal, so long parts stay level (no arbitrary roll)
    up = Vector((0, 0, 1)) if abs(nrm.z) < 0.9 else Vector((1, 0, 0))
    ya = up.cross(nrm).normalized()
    za = nrm.cross(ya).normalized()
    rot = Matrix((nrm, ya, za)).transposed().to_euler()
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


_PAINTS = {}


def _paint(kind):
    if kind not in _PAINTS:
        s = SPEC[kind]
        band = None if s["band"] is None else (*s["band"], BAND)
        _PAINTS[kind] = mt.paint(f"paint {kind}", s["paint"], rough=(0.3, 0.4), dust=s["dust"], seams=s["seams"],
                                 band=band, coat=0.7)
    return _PAINTS[kind]


# ---------------------------------------------------------------- the vehicle
def vehicle(name, kind):
    s = SPEC[kind]
    paint = _paint(kind)
    holder = _link(bpy.data.objects.new(name, None))
    parts, lamps = [], {}
    L2 = s["L"] / 2
    r = s["r"]
    g = s["gh"]
    body, bvh_b = lower_body(f"{name}_body", s, [paint, M["black trim"]])
    axles = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    R = r + 0.075
    zc = r + 0.03
    for i, ax in enumerate(axles):
        cut = sk.cyl(f"{name}_archcut{i}", R, s["hw"] * 2 + 0.4, (ax, 0, zc), M["black trim"], rot=(math.pi / 2, 0, 0), verts=48)
        cut.hide_render = True
        cut.display_type = "WIRE"
        bo = body.modifiers.new(f"arch{i}", "BOOLEAN")
        bo.operation, bo.object, bo.solver = "DIFFERENCE", cut, "EXACT"
        parts.append(cut)
        parts.append(sk.cyl(f"{name}_liner{i}", R - 0.006, s["hw"] * 2 - 0.16, (ax, 0, zc), M["black trim"],
                            rot=(math.pi / 2, 0, 0), verts=48))
        # the flare: a painted lip round the arch, on the body's surface
        for sy in (-1, 1):
            pts = []
            for a in np.linspace(math.radians(-8), math.radians(188), 30):
                x, z = ax + (R + 0.004) * math.cos(a), zc + (R + 0.004) * math.sin(a)
                y = side_y(s, x, max(z, float(stations(s, np.array([x]))[1][0]) + 0.02)) + 0.006
                pts.append((x, sy * y, z))
            parts.append(_tube(f"{name}_flare{i}{sy}", pts, 0.017, paint))
    body.modifiers.new("wn", "WEIGHTED_NORMAL")
    parts.append(body)
    gh, bvh_g = greenhouse(f"{name}_greenhouse", s, [paint, M["car glass"], M["black trim"], M["rubber"]])
    parts.append(gh)
    # windscreen dust outside the two wiper arcs (read by the car glass shader): pivots at the base, LHD tandem
    hw0, _, zt0 = stations(s, np.array([g["bxf"]]))
    gh["ws_x0"], gh["ws_x1"], gh["ws_z0"] = float(g["rxf"]), float(g["bxf"]), float(zt0[0]) - 0.02
    gh["ws_r"], gh["ws_p1"], gh["ws_p2"] = 0.74, 0.34 * float(hw0[0]), -0.5 * float(hw0[0])
    both = [bvh_b, bvh_g]
    # ---------------- details on the body
    bxf = g["bxf"]
    zbelt = float(stations(s, np.array([bxf - 0.15]))[2][0])
    for sy in (-1, 1):
        # mirrors on stalks at the front of the front door glass
        my = side_y(s, bxf - 0.14, zbelt - 0.05)
        parts.append(_box(f"{name}_mirror{sy}", (0.12, 0.17, 0.13), (bxf - 0.18, sy * (my + 0.13), zbelt + 0.1), M["black trim"], bevel=0.03))
        parts.append(_box(f"{name}_mirrorarm{sy}", (0.07, 0.12, 0.035), (bxf - 0.14, sy * (my + 0.04), zbelt + 0.04), M["black trim"], bevel=0.01))
        for k, hx in enumerate(s["handles"]):
            h = _flush(f"{name}_handle{sy}_{k}", (0.03, 0.16, 0.032), [bvh_b], (hx, sy * 2.0, s["handle_z"]), (0, -sy, 0),
                       M["black trim"], bevel=0.01, sink=0.3)
            if h:
                parts.append(h)
    # ---------------- wheels
    yw = s["hw"] - s["tw"] / 2 - 0.025
    for ax in axles:
        for sy in (-1, 1):
            parts.append(_tyre(f"{name}_tyre", r, s["tw"], (ax, sy * yw, r), M["tyre"]))
            parts.append(_cyl(f"{name}_rim", r * 0.64, 0.03, (ax, sy * (yw + s["tw"] / 2 - 0.035), r),
                              M["steel wheel" if kind.startswith("patrol") else "rim"], rot=(math.pi / 2, 0, 0), verts=36, bevel=0.008))
            parts.append(_cyl(f"{name}_dish", r * 0.5, 0.03, (ax, sy * (yw + s["tw"] / 2 - 0.03), r), M["black trim"],
                              rot=(math.pi / 2, 0, 0), verts=32))
            parts.append(_cyl(f"{name}_cap", r * 0.24, 0.035, (ax, sy * (yw + s["tw"] / 2 - 0.022), r),
                              M["chrome" if kind.startswith("patrol") else "rim"], rot=(math.pi / 2, 0, 0), verts=24, bevel=0.006))
    # ---------------- lamps, grille, bumpers, blank plates (all on the surface)
    head, tail = [], []
    hd, tl = s["head"], s["tail"]
    for sy in (-1, 1):
        o = _flush(f"{name}_head{sy}", (0.05, hd["w"], hd["h"]), [bvh_b], (L2 + 1.0, sy * hd["y"], hd["z"]), (-1, 0, 0),
                   M["lens off"], bevel=0.02, sink=0.6)
        if o:
            head.append(o)
        o = _flush(f"{name}_tail{sy}", (0.05, tl["w"], tl["h"]), [bvh_b], (-L2 - 1.0, sy * tl["y"], tl["z"]), (1, 0, 0),
                   M["tail off"], bevel=0.018, sink=0.6)
        if o:
            tail.append(o)
        if tl["wrap"]:
            o = _flush(f"{name}_tailwrap{sy}", (0.03, 0.15, tl["h"] * 0.9), [bvh_b], (-L2 + 0.14, sy * 2.0, tl["z"]), (0, -sy, 0),
                       M["tail off"], bevel=0.012, sink=0.6)
            if o:
                tail.append(o)
    parts += head + tail
    lamps["head"], lamps["tail"] = head, tail
    for nm, size, z, sgn, m in (("grille", (0.04, 0.78, 0.15), s["grille_z"], 1, M["black trim"]),
                                ("intake", (0.04, 1.1, 0.11), s["intake_z"], 1, M["black trim"]),
                                ("rubf", (0.04, 1.5, 0.05), s["intake_z"] + 0.1, 1, M["black trim"]),
                                ("rubr", (0.04, 1.5, 0.06), s["intake_z"] + 0.04, -1, M["black trim"]),
                                ("platef", (0.012, 0.3, 0.15), s["intake_z"] + 0.0, 1, M["plate"]),
                                ("plater", (0.012, 0.3, 0.15), s["plate_r"], -1, M["plate"])):
        o = _flush(f"{name}_{nm}", size, [bvh_b], (sgn * (L2 + 1.0), 0.0, z), (-sgn, 0, 0), m, bevel=0.006,
                   sink=0.3 if nm.startswith("plate") else 0.6)
        if o:
            parts.append(o)
    # ---------------- lights (Blender lamps), energies set per camera
    lights = {}
    for o in head:
        sy = 1 if o.location.y > 0 else -1
        li = bpy.data.lights.new(f"{name}_beam{sy}", "SPOT")
        li.energy, li.color = 0.0, (0.88, 0.92, 1.0)
        li.spot_size, li.spot_blend, li.shadow_soft_size = math.radians(48), 0.55, 0.06
        lo = _link(bpy.data.objects.new(f"{name}_beam{sy}", li))
        lo.location, lo.rotation_euler = (o.location.x + 0.06, o.location.y, o.location.z), (0, math.radians(-86.0), 0)
        lo.visible_camera = False
        parts.append(lo)
        lights.setdefault("beam", []).append(lo)
    zr_t = tl["z"]
    for sy in (-1, 1):
        li = bpy.data.lights.new(f"{name}_tailglow{sy}", "POINT")
        li.energy, li.color, li.shadow_soft_size = 0.0, mt.TAIL, 0.05
        lo = _link(bpy.data.objects.new(f"{name}_tailglow{sy}", li))
        lo.location = (-L2 - 0.12, sy * tl["y"], zr_t)
        lo.visible_camera = False
        parts.append(lo)
        lights.setdefault("tailglow", []).append(lo)
    zroof = g["zr"] + g["crown"]
    if kind.startswith("patrol"):
        bar_parts, bar_lights = light_bar(name, g["rxf"] - 0.36, zroof)
        parts += bar_parts
        lights.update(bar_lights)
        zp = 0.5 if kind == "patrol" else 0.62
        for sy in (-1, 1):
            parts.append(_box(f"{name}_push_up{sy}", (0.06, 0.07, 0.62), (L2 + 0.16, sy * 0.36, zp + 0.13), M["black trim"], bevel=0.012))
            parts.append(_box(f"{name}_push_pad{sy}", (0.03, 0.08, 0.5), (L2 + 0.205, sy * 0.36, zp + 0.16), M["rubber"], bevel=0.01))
        for z in (zp + 0.02, zp + 0.36):
            parts.append(_box(f"{name}_push_x{int(z * 100)}", (0.05, 0.82, 0.05), (L2 + 0.15, 0, z), M["black trim"], bevel=0.01))
        parts.append(_box(f"{name}_push_mount", (0.24, 0.5, 0.06), (L2 + 0.04, 0, zp - 0.06), M["black trim"], bevel=0.01))
        # driver-side A-pillar spotlight
        ay = side_y(s, bxf - 0.1, zbelt - 0.02)
        sx, sy_, sz = bxf - 0.1, ay + 0.05, zbelt + 0.13
        parts.append(_cyl(f"{name}_spot", 0.066, 0.15, (sx, sy_, sz), M["black trim"], rot=(0, math.pi / 2, 0), verts=24, bevel=0.012))
        parts.append(sk.cyl(f"{name}_spotlens", 0.056, 0.01, (sx + 0.078, sy_, sz), M["lens off"], rot=(0, math.pi / 2, 0), verts=24))
        parts.append(sk.cyl(f"{name}_spotstalk", 0.012, 0.1, (sx - 0.03, sy_ - 0.05, sz - 0.03), M["chrome"], rot=(math.pi / 2, 0, 0), verts=10))
        # antennas: a whip on a rear corner of the roof (never through the bar), a short one on the trunk, a puck
        ax_, ay_ = g["rxr"] + 0.16, -0.5
        parts.append(sk.cyl(f"{name}_ant_base1", 0.018, 0.02, (ax_, ay_, zroof - 0.004), M["black trim"], verts=12))
        parts.append(sk.cyl(f"{name}_ant1", 0.0028, 0.62, (ax_, ay_, zroof + 0.3), M["black trim"], verts=6, r2=0.0015))
        parts.append(_box(f"{name}_puck", (0.12, 0.08, 0.03), (g["rxr"] + 0.3, 0.3, zroof + 0.0), M["black trim"], bevel=0.012))
        if kind == "patrol":
            zt_tr = float(stations(s, np.array([-2.0]))[2][0]) + s["crown"]
            parts.append(sk.cyl(f"{name}_ant_base2", 0.016, 0.02, (-2.0, 0.42, zt_tr), M["black trim"], verts=12))
            parts.append(sk.cyl(f"{name}_ant2", 0.0025, 0.5, (-2.0, 0.42, zt_tr + 0.25), M["black trim"], verts=6, r2=0.0013))
    else:
        for sy in (-1, 1):
            yr = g["rhw"] - 0.1
            zs = zroof - g["crown"] * (yr / g["rhw"]) ** 2
            parts.append(_box(f"{name}_rail{sy}", (g["rxf"] - g["rxr"] - 0.3, 0.035, 0.03),
                              ((g["rxf"] + g["rxr"]) / 2, sy * yr, zs + 0.045), M["black trim"], bevel=0.01))
            for xf in (g["rxf"] - 0.2, g["rxr"] + 0.2):
                parts.append(_box(f"{name}_railfoot{sy}", (0.09, 0.04, 0.05), (xf, sy * yr, zs + 0.02), M["black trim"], bevel=0.01))
    for p in parts:
        if p.parent is None:
            p.parent = holder
    holder["kind"] = kind
    REG[holder.name] = dict(kind=kind, parts=parts, head=lamps["head"], tail=lamps["tail"], lights=lights)
    return holder


BAR_SEGS = (-0.57, -0.38, -0.19, 0.0, 0.19, 0.38, 0.57)


def light_bar(name, bx, z0):
    """Roof light bar: feet clamped to the roof, a black extrusion, LED modules in a front and a rear row behind a
    clear lens, dark bezels between the cells. A still shows one moment of the flash: the blues on one side hot, the
    other side between flashes. A soft cold spill light under its front edge lights the roof, the windscreen top
    and the hood."""
    parts = []
    for sy in (-1, 1):
        parts.append(_box(f"{name}_barfoot{sy}", (0.12, 0.06, 0.05), (bx, sy * 0.6, z0 + 0.01), M["bar housing"], bevel=0.01))
    parts.append(_box(f"{name}_barbase", (0.32, 1.30, 0.05), (bx, 0, z0 + 0.06), M["bar housing"], bevel=0.016))
    parts.append(_box(f"{name}_barspine", (0.05, 1.27, 0.058), (bx, 0, z0 + 0.114), M["bar housing"], bevel=0.008))
    mods = {}
    for row, dx in (("front", 0.075), ("rear", -0.075)):
        for k, y in enumerate(BAR_SEGS):
            kindc = "white" if abs(y) < 0.2 else "blue"
            mname = ("led blue a" if y > 0 else "led blue b") if kindc == "blue" else "led white"
            sgn = 1 if dx > 0 else -1
            parts.append(_box(f"{name}_mod_{row}{k}_back", (0.05, 0.186, 0.052), (bx + dx - sgn * 0.02, y, z0 + 0.114),
                              M["module back"], bevel=0.004))
            led = _box(f"{name}_mod_{row}{k}", (0.008, 0.158, 0.04), (bx + dx + sgn * 0.008, y, z0 + 0.114), M[mname], bevel=0.002)
            parts.append(led)
            mods.setdefault(kindc, []).append(led)
    for sy in (-1, 1):
        parts.append(_box(f"{name}_alley{sy}", (0.18, 0.008, 0.04), (bx, sy * 0.635, z0 + 0.114), M["led white side"], bevel=0.002))
    lens = _box(f"{name}_barlens", (0.31, 1.30, 0.075), (bx, 0, z0 + 0.118), M["bar lens"], bevel=0.03)
    parts.append(lens)
    lights = {}
    for key, y, col in (("bar_blue_a", 0.47, mt.BLUE), ("bar_blue_b", -0.47, mt.BLUE), ("bar_white", 0.0, mt.COLD)):
        li = bpy.data.lights.new(f"{name}_{key}", "POINT")
        li.energy, li.color, li.shadow_soft_size = 0.0, col, 0.06
        lo = _link(bpy.data.objects.new(f"{name}_{key}", li))
        lo.location = (bx + 0.2, y, z0 + 0.12)
        lo.visible_camera = False
        lo.visible_glossy = False          # the LED faces themselves show in the paint, not round light blobs
        lights[key] = lo
        parts.append(lo)
    li = bpy.data.lights.new(f"{name}_bar_spill", "AREA")
    li.shape, li.size, li.size_y = "RECTANGLE", 0.1, 0.9
    li.energy, li.color = 0.0, (0.62, 0.74, 1.0)
    lo = _link(bpy.data.objects.new(f"{name}_bar_spill", li))
    lo.location, lo.rotation_euler = (bx + 0.2, 0.0, z0 + 0.07), (0.0, math.radians(-40.0), 0.0)
    lo.visible_camera = False
    lo.visible_glossy = False
    lights["bar_spill"] = lo
    parts.append(lo)
    return parts, lights


# ---------------------------------------------------------------- placing and lamp states
def _children(holder):
    return REG[holder.name]["parts"]


def show(holder, visible):
    holder.hide_render = not visible
    for o in _children(holder):
        if "archcut" not in o.name:
            o.hide_render = not visible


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
    for o in _children(holder):
        o["ground_z"] = zc


def set_lamps(holder, head=0.0, tail=0.0, beam=0.0, tailglow=0.0, bar=None):
    """head/tail: lens emission strengths (0 = off: dark smoked lenses); beam: each headlight spot's energy (W);
    tailglow: each point light behind a tail lamp (W); bar (patrol): dict(blue_a, blue_b, white, side, lights, spill)
    or None = off."""
    reg = REG[holder.name]
    for o in reg["head"]:
        o.active_material = _lens(f"head lamp {holder.name}", "head lamp", head) if head > 0 else M["lens off"]
    for o in reg["tail"]:
        o.active_material = _lens(f"tail lamp {holder.name}", "tail lamp", tail) if tail > 0 else M["tail off"]
    lights = reg["lights"]
    for o in lights.get("beam", []):
        o.data.energy = beam
    for o in lights.get("tailglow", []):
        o.data.energy = tailglow
    if holder["kind"].startswith("patrol"):
        b = dict(blue_a=0.0, blue_b=0.0, white=0.0, side=0.0, lights=0.0, spill=0.0)
        b.update(bar or {})
        prefix = holder.name + "_mod_"
        for o in _children(holder):
            if o.name.startswith(prefix) and not o.name.endswith("_back"):
                mname = o.active_material.name.split(" @")[0]
                key = {"led blue a": "blue_a", "led blue b": "blue_b", "led white": "white"}[mname]
                o.active_material = _led(mname, holder.name, b[key])
            if o.name.startswith(holder.name + "_alley"):
                o.active_material = _led("led white side", holder.name, b["side"])
        tot = max(b["blue_a"] + b["blue_b"] + b["white"], 1e-6)
        for key, lk in (("blue_a", "bar_blue_a"), ("blue_b", "bar_blue_b"), ("white", "bar_white")):
            lights[lk].data.energy = b["lights"] * b[key] / tot
        lights["bar_spill"].data.energy = b["spill"]


def _lens(name, base, strength):
    m = bpy.data.materials.get(name)
    if m is None:
        m = M[base].copy()
        m.name = name
    m.node_tree.nodes["strength"].outputs[0].default_value = strength
    return m


def _led(base, owner, strength):
    name = f"{base} @{owner}"
    m = bpy.data.materials.get(name)
    if m is None:
        m = M[base].copy()
        m.name = name
    m.node_tree.nodes["strength"].outputs[0].default_value = strength
    return m
