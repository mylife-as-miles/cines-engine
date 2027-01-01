"""Cars of no make for the street: an estate (the patrol car) and a hatchback (parked ones). Blank plates, no badge, no word.

Built at the origin, nose to +x, +y its left side, on the ground at z = 0. Real sizes of a European compact.
Body: a loft of rounded sections with arches cut in and dark liners; glasshouse: one loft from belt to roof whose faces are glass,
paint or black by where they lie. Shut lines and the band of checks are in the paint (pavement_mats.car_paint). The method is the
last film's (desert_road_cars.py); shapes, faces, lamps and the light bar here are this street's own.

The light bar has twelve modules round its edge, each looking its own way (0 = ahead, every 30 degrees, clockwise from above). Each
is a light group of its own, b1 .. b12: lit one after the other they turn.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import pavement_mats as pm
from hospital_bay_kit import M, add, holder, lathe, light, prism, rbox, round_rect, tube
from hospital_bay_layers import group

ESTATE = dict(
    L=4.62, wb=2.68, wx=0.06, r=0.318, tw=0.215,
    st=dict(x=[-2.31, -2.285, -2.20, -1.98, -1.50, -0.8, 0.0, 0.85, 1.45, 1.95, 2.18, 2.275, 2.31],
            hw=[0.770, 0.840, 0.880, 0.895, 0.903, 0.906, 0.906, 0.904, 0.898, 0.880, 0.838, 0.775, 0.700],
            zb=[0.430, 0.345, 0.285, 0.240, 0.205, 0.195, 0.195, 0.195, 0.205, 0.225, 0.255, 0.290, 0.345],
            zt=[0.900, 0.985, 1.020, 1.032, 1.022, 1.005, 0.985, 0.962, 0.932, 0.872, 0.806, 0.742, 0.668]),
    tumble=0.070, shoulder=0.64, rb=0.05, rt=0.075, tuck=0.040, crown=0.032, clad=0.085,
    gh=dict(bxf=1.16, rxf=0.34, rxr=-1.92, bxr=-2.20, zr=1.452, rhw=0.590, rc=0.085, crown=0.034, black=[(-0.245, -0.125), (-1.215, -1.115)], paint_rear=-1.98),
    seams=dict(side=[(1.06, 0.24, 0.98), (-0.185, 0.24, 1.01), (-1.17, 0.52, 1.02)], sill=[(0.250, -0.90, 1.06)], top=[(0.720, 1.16, 2.14)], across=[(1.19, 0.72), (2.10, 0.74)], face=[0.595, 0.40]),
    head=dict(y=0.625, z=0.655, w=0.300, h=0.110), tail=dict(y=0.700, z=0.900, w=0.170, h=0.240),
    plate_f=0.415, plate_r=0.640, grille_z=0.545, intake_z=0.335, handle_z=0.855, handles=(-0.06, -1.02))
HATCH = dict(
    L=3.98, wb=2.50, wx=0.05, r=0.305, tw=0.200,
    st=dict(x=[-1.99, -1.965, -1.89, -1.70, -1.25, -0.6, 0.1, 0.8, 1.30, 1.68, 1.88, 1.96, 1.99],
            hw=[0.740, 0.805, 0.842, 0.858, 0.866, 0.868, 0.868, 0.866, 0.858, 0.838, 0.798, 0.738, 0.668],
            zb=[0.430, 0.345, 0.285, 0.240, 0.210, 0.200, 0.200, 0.200, 0.210, 0.228, 0.256, 0.292, 0.345],
            zt=[0.905, 0.985, 1.015, 1.028, 1.020, 1.000, 0.982, 0.962, 0.935, 0.880, 0.812, 0.748, 0.672]),
    tumble=0.068, shoulder=0.64, rb=0.05, rt=0.075, tuck=0.040, crown=0.032, clad=0.085,
    gh=dict(bxf=1.05, rxf=0.27, rxr=-1.42, bxr=-1.88, zr=1.470, rhw=0.570, rc=0.085, crown=0.032, black=[(-0.300, -0.185)], paint_rear=-1.30),
    seams=dict(side=[(0.96, 0.24, 0.98), (-0.240, 0.24, 1.01), (-1.00, 0.52, 1.02)], sill=[(0.250, -0.76, 0.96)], top=[(0.690, 1.05, 1.82)], across=[(1.08, 0.69), (1.79, 0.70)], face=[0.595, 0.40]),
    head=dict(y=0.590, z=0.660, w=0.290, h=0.125), tail=dict(y=0.680, z=0.905, w=0.150, h=0.230),
    plate_f=0.415, plate_r=0.620, grille_z=0.545, intake_z=0.335, handle_z=0.860, handles=(-0.12, -0.90))
SHAPES = dict(estate=ESTATE, hatch=HATCH)
for s_ in SHAPES.values():
    s_["hw"] = max(s_["st"]["hw"])


# ---------------------------------------------------------------- the body
def pchip(xk, yk, x):
    """Monotone cubic through (xk, yk)."""
    xk, yk = np.asarray(xk, float), np.asarray(yk, float)
    h, d = np.diff(xk), np.diff(yk) / np.diff(xk)
    m = np.zeros_like(yk)
    for k in range(1, len(xk) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])
    m[0], m[-1] = d[0], d[-1]
    x = np.clip(np.asarray(x, float), xk[0], xk[-1])
    i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)
    t = (x - xk[i]) / h[i]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * yk[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * yk[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def stations(s, x):
    st = s["st"]
    return pchip(st["x"], st["hw"], x), pchip(st["x"], st["zb"], x), pchip(st["x"], st["zt"], x)


def half(s, hw, zb, zt):
    """Half section from under the middle round the flank to the top of the middle: [(y, z, region)], 0 under, 1 flank, 2 top."""
    tuck, tum, crown = s["tuck"], s["tumble"], s["crown"]
    zsh = zb + s["shoulder"] * (zt - zb)
    rb, rt = min(s["rb"], 0.3 * (zsh - zb)), min(s["rt"], 0.45 * (zt - zsh))
    P, yb = [], hw - tuck - rb
    P += [(yb * t, zb, 0) for t in (0.0, 0.5, 0.85)]
    P += [(yb + rb * math.cos(a), zb + rb + rb * math.sin(a), 0) for a in np.linspace(-math.pi / 2, 0, 5)]
    P += [(hw - tuck * (1 - t) ** 2, zb + rb + (zsh - zb - rb) * t, 1) for t in np.linspace(0, 1, 7)[1:]]
    P += [(hw - tum * t * t, zsh + (zt - rt - zsh) * t, 1) for t in np.linspace(0, 1, 5)[1:]]
    yc = hw - tum - rt
    P += [(yc + rt * math.cos(a), zt - rt + rt * math.sin(a), 2) for a in np.linspace(0, math.pi / 2, 7)[1:]]
    for t in np.linspace(0, 1, 7)[1:]:
        y = yc * (1 - t)
        P.append((y, zt + crown * (1 - (y / yc) ** 2), 2))
    return P


def _mesh(bm, name, mats, sharp):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    if top.normal.z < 0:
        for f in bm.faces:
            f.normal_flip()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(sharp))
    return add(bpy.data.objects.new(name, me)), tree


def lower(name, s, mats):
    L2 = s["L"] / 2
    xs = np.concatenate([np.linspace(-L2, -L2 + 0.32, 9), np.linspace(-L2 + 0.37, L2 - 0.42, 46), np.linspace(L2 - 0.37, L2, 11)])
    hw, zb, zt = stations(s, xs)
    rings, regs = [], []
    for i, x in enumerate(xs):
        h = half(s, hw[i], zb[i], zt[i])
        rings.append([(x, y, z) for y, z, _ in h] + [(x, -y, z) for y, z, _ in h[-2:0:-1]])
        regs.append([r for *_, r in h] + [r for *_, r in h[-2:0:-1]])
    for end, sg in ((0, -1), (-1, 1)):                                              # both ends are rounded, then closed
        b, zc, more = np.array(rings[end]), (zb[end] + zt[end]) / 2, []
        for dx, k in ((0.016, 0.95), (0.028, 0.84), (0.033, 0.66)):
            r = b.copy()
            r[:, 0] += sg * dx
            r[:, 1] *= k
            r[:, 2] = zc + (r[:, 2] - zc) * (0.5 + 0.5 * k)
            more.append([tuple(p) for p in r])
        rings = more[::-1] + rings if end == 0 else rings + more
        regs = [regs[0]] * 3 + regs if end == 0 else regs + [regs[-1]] * 3
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(V[0])
    for i in range(len(V) - 1):
        for j in range(n):
            j1 = (j + 1) % n
            f = bm.faces.new((V[i][j], V[i][j1], V[i + 1][j1], V[i + 1][j]))
            low = (rings[i][j][2] + rings[i][j1][2]) / 2 < zb.min() + s["clad"]
            f.material_index = 1 if (regs[i][j] == 0 and regs[i][j1] == 0) or (low and max(regs[i][j], regs[i][j1]) == 1) else 0
    for e in (0, -1):
        bm.faces.new(V[e]).material_index = 0
    return _mesh(bm, name, mats, 50)


def side_y(s, x, z):
    hw, zb, zt = (float(v[0]) for v in stations(s, np.array([x])))
    P = [(y, zz) for y, zz, r in half(s, hw, zb, zt) if r == 1]
    return float(np.interp(z, [p[1] for p in P], [p[0] for p in P]))


def glasshouse(name, s, mats):
    g = s["gh"]
    bxf, rxf, rxr, bxr, zr, rhw = g["bxf"], g["rxf"], g["rxr"], g["bxr"], g["zr"], g["rhw"]
    xs = np.unique(np.concatenate([np.linspace(bxr, rxr, 16), np.linspace(rxr, rxf, 48), np.linspace(rxf, bxf, 26)] + [np.array(b) for b in g["black"]]))
    hw, _, zt = stations(s, xs)
    sides = [0.0, 0.06, 0.2, 0.35, 0.5, 0.65, 0.8, 0.92, 1.0]
    rings, S = [], None
    for i, x in enumerate(xs):
        yb, zl = hw[i] - s["tumble"] - 0.03, zt[i] - 0.02
        if x >= rxf or x <= rxr:
            f = (bxf - x) / (bxf - rxf) if x >= rxf else (x - bxr) / (rxr - bxr)
            gf = min(1.0, f + (0.10 if x >= rxf else 0.16) * f * (1 - f))
            top, yt, cr = zl + (zr - zl) * gf, yb - (yb - rhw) * gf, g["crown"] * (0.6 + 0.4 * gf)
        else:
            u = (x - rxr) / (rxf - rxr)
            top, yt, cr = zr + 0.016 * math.sin(math.pi * u), rhw, g["crown"]
        h = max(top - zl, 1e-4)
        rc = min(g["rc"], 0.45 * h)
        P, S = [], []
        for t in sides:
            P.append((yb + (yt + rc - yb) * t + 0.03 * h * math.sin(math.pi * t), zl + (top - rc - zl) * t))
            S.append(0.4 * t)
        for k, a in enumerate(np.linspace(0, math.pi / 2, 6)[1:]):
            P.append((yt + rc * math.cos(a), top - rc + rc * math.sin(a)))
            S.append(0.4 + 0.15 * (k + 1) / 5)
        for k, t in enumerate(np.linspace(0, 1, 8)[1:]):
            y = yt * (1 - t)
            P.append((y, top + cr * (1 - (y / max(yt, 1e-4)) ** 2)))
            S.append(0.55 + 0.45 * (k + 1) / 7)
        rings.append([(x, y, z) for y, z in P] + [(x, -y, z) for y, z in P[-2::-1]])
        S = S + S[-2::-1]
    bm = bmesh.new()
    V = [[bm.verts.new(p) for p in r] for r in rings]
    for i in range(len(V) - 1):
        xm = (xs[i] + xs[i + 1]) / 2
        for j in range(len(V[0]) - 1):
            sm = (S[j] + S[j + 1]) / 2
            f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
            if sm < 0.024:
                k = 2
            elif sm < 0.4:
                k = 2 if any(a <= xm <= b for a, b in g["black"]) or xm > bxf - 0.06 else 0 if xm < g["paint_rear"] else 1
            elif sm < 0.55:
                k = 0
            elif xm > rxf + 0.05:
                k = 1 if (xm < bxf - 0.06 and sm > 0.6) else 2
            elif xm > rxf:
                k = 2
            elif xm >= rxr - 0.02:
                k = 0
            else:
                k = 1 if (xm > bxr + 0.05 and sm > 0.6) else 2
            f.material_index = k
    return _mesh(bm, name, mats, 40)


def hit(trees, o, d):
    best = None
    for t in trees:
        h = t.ray_cast(Vector(o), Vector(d).normalized(), 10.0)
        if h[0] is not None and (best is None or h[3] < best[3]):
            best = h
    return best


def flush(name, size, trees, o, d, m, r=0.01, sink=0.5, p=None, turn=0.0):
    """A rounded plate lying on the body where a ray meets it: its thin side along the surface, `sink` of it let in."""
    h = hit(trees, o, d)
    if h is None:
        return None
    n = h[1].normalized()
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    ya = up.cross(n).normalized()
    za = n.cross(ya).normalized()
    R = Matrix((n, ya, za)).transposed()
    if turn:
        R = R @ Matrix.Rotation(turn, 3, "X")
    return rbox(name, size, tuple(h[0] + n * size[0] * (0.5 - sink)), m, r, 3, rot=tuple(R.to_euler()), parent=p)


def wheel(p, x, y, r, w, turn=0.0):
    """Tyre with round shoulders and grooves, five-spoke alloy, a disc behind."""
    h = holder("wheel", (x, y, r - 0.006), math.degrees(turn), p)
    sg = 1 if y > 0 else -1
    a = holder("hub", (0, 0, 0), 0, h)
    a.rotation_euler = (-math.pi / 2 * sg, 0.3 * x, 0)                              # its own z looks outwards
    rim = r * 0.655
    lathe("tyre", [(rim, -w / 2 + 0.010), (r * 0.80, -w / 2 - 0.004), (r - 0.030, -w / 2 + 0.003), (r - 0.007, -w / 2 + 0.026), (r, -w / 4), (r - 0.006, -w / 4 + 0.004), (r - 0.006, -w / 4 + 0.011), (r, -w / 4 + 0.015), (r, w / 4 - 0.015), (r - 0.006, w / 4 - 0.011),
                   (r - 0.006, w / 4 - 0.004), (r, w / 4), (r - 0.007, w / 2 - 0.026), (r - 0.030, w / 2 - 0.003), (r * 0.80, w / 2 + 0.004), (rim, w / 2 - 0.010)], M["car tyre"], 72, parent=a, smooth=40)
    lathe("rim barrel", [(rim - 0.002, w / 2 - 0.006), (rim + 0.006, w / 2 - 0.004), (rim + 0.006, w / 2 - 0.016), (rim - 0.012, w / 2 - 0.030), (rim - 0.018, -w / 2 + 0.02)], M["alloy"], 64, parent=a, smooth=40)
    lathe("brake disc", [(0, 0.020), (rim * 0.72, 0.020), (rim * 0.72, 0.006), (0, 0.006)], M["cast iron"], 40, parent=a)
    lathe("wheel dark", [(0, -0.02), (rim - 0.012, -0.02)], M["dark plastic"], 40, parent=a)
    z = w / 2 - 0.022
    for k in range(5):
        q = 2 * math.pi * k / 5
        for s in (-0.16, 0.16):
            tube("spoke", [(0.030 * math.cos(q), 0.030 * math.sin(q), z - 0.006), ((rim * 0.55) * math.cos(q + s * 0.8), (rim * 0.55) * math.sin(q + s * 0.8), z + 0.002), ((rim - 0.006) * math.cos(q + s * 1.5), (rim - 0.006) * math.sin(q + s * 1.5), z - 0.004)], [0.021, 0.015, 0.017], M["alloy"], parent=a, seg=8)
    lathe("hub cap", [(0, z + 0.012), (0.026, z + 0.010), (0.030, z + 0.002), (0.030, z - 0.02), (0, z - 0.02)], M["alloy"], 32, parent=a)
    return h


def cabin(p, s, rhd=True):
    """What the lamps show through the glass: a dashboard, seats with their headrests, a wheel on the right-hand side."""
    g, m = s["gh"], M["seat cloth"]
    x1 = g["bxf"]
    rbox("dash", (0.42, 1.34, 0.20), (x1 - 0.26, 0, 0.90), M["dark plastic"], 0.06, 4, parent=p)
    rbox("floor", (2.6, 1.40, 0.05), (-0.25, 0, 0.34), M["void"], 0, parent=p)
    for y in (-0.36, 0.36):
        for x, k in ((-0.02, 0), (-0.95, 1)):
            rbox("seat", (0.50, 0.50, 0.16), (x + 0.06, y, 0.56), m, 0.05, 4, parent=p)
            rbox("seat back", (0.13, 0.50, 0.62), (x - 0.22, y, 0.88), m, 0.05, 4, rot=(0, math.radians(-16), 0), parent=p)
            rbox("headrest", (0.085, 0.25, 0.17), (x - 0.325, y, 1.245), m, 0.035, 4, rot=(0, math.radians(-12), 0), parent=p)
            for q in (-0.05, 0.05):
                tube("headrest pin", [(x - 0.300, y + q, 1.13), (x - 0.315, y + q, 1.20)], 0.006, M["chrome"], parent=p, seg=6)
    y = -0.36 if rhd else 0.36
    a = np.linspace(0, 2 * math.pi, 30, endpoint=False)
    c, t = Vector((x1 - 0.52, y, 0.955)), math.radians(66)
    tube("steering wheel", [tuple(c + Vector((-math.cos(t) * 0.185 * math.sin(q), 0.185 * math.cos(q), math.sin(t) * 0.185 * math.sin(q)))) for q in a], 0.015, M["dark plastic"], closed=True, parent=p, seg=10)
    rbox("mirror in", (0.03, 0.24, 0.065), (g["rxf"] + 0.20, 0, 1.315), M["dark plastic"], 0.012, 3, parent=p)


def car(name, shape="estate", paint=(0.33, 0.37, 0.39), checks=None, patrol=False, steer=0.0, lamps=None):
    """A whole car. lamps: light group of its front side lamps and dipped beams, or None (dark)."""
    s = SHAPES[shape]
    p = holder(name)
    g, L2, r = s["gh"], s["L"] / 2, s["r"]
    coat = pm.car_paint(f"{name} paint", paint, s["seams"], checks)
    body, tb = lower(f"{name} body", s, [coat, M["dark plastic"]])
    body.parent = p
    ax = (s["wx"] + s["wb"] / 2, s["wx"] - s["wb"] / 2)
    R, zc = r + 0.060, r + 0.018
    for i, x in enumerate(ax):
        c = lathe("arch cut", [(0, -s["hw"] - 0.2), (R, -s["hw"] - 0.2), (R, s["hw"] + 0.2), (0, s["hw"] + 0.2)], M["dark plastic"], 64, parent=p, loc=(x, 0, zc), rot=(math.pi / 2, 0, 0))
        c.hide_render = c.hide_viewport = True
        b = body.modifiers.new(f"arch{i}", "BOOLEAN")
        b.operation, b.object, b.solver = "DIFFERENCE", c, "EXACT"
        lathe("arch liner", [(R - 0.004, -s["hw"] + 0.07), (R - 0.004, s["hw"] - 0.07)], M["void"], 64, parent=p, loc=(x, 0, zc), rot=(math.pi / 2, 0, 0))
        for sy in (-1, 1):
            pts = []
            for a in np.linspace(math.radians(-10), math.radians(190), 34):
                px, pz = x + (R + 0.002) * math.cos(a), zc + (R + 0.002) * math.sin(a)
                low = float(stations(s, np.array([px]))[1][0]) + 0.02
                if pz > low:
                    pts.append((px, sy * (side_y(s, px, pz) + 0.001), pz))
            tube("arch lip", pts, 0.0085, coat, parent=p, seg=8)
            wheel(p, x, sy * (s["hw"] - s["tw"] / 2 - 0.018), r, s["tw"], steer if i == 0 else 0.0)
    gh, tg = glasshouse(f"{name} glass", s, [coat, M["car glass"], M["dark plastic"]])
    gh.parent = p
    both, bxf = [tb, tg], g["bxf"]
    belt = float(stations(s, np.array([bxf - 0.2]))[2][0])
    for sy in (-1, 1):
        y = side_y(s, bxf - 0.20, belt - 0.05)
        q = rbox("mirror", (0.105, 0.205, 0.125), (bxf - 0.27, sy * (y + 0.135), belt + 0.085), coat, 0.040, 5, rot=(0, 0, sy * math.radians(8)), parent=p)
        del q
        rbox("mirror face", (0.008, 0.175, 0.100), (bxf - 0.324, sy * (y + 0.130), belt + 0.085), M["chrome"], 0.003, 2, rot=(0, 0, sy * math.radians(8)), parent=p)
        rbox("mirror arm", (0.060, 0.110, 0.030), (bxf - 0.24, sy * (y + 0.030), belt + 0.030), M["dark plastic"], 0.010, 3, parent=p)
        for hx in s["handles"]:
            flush("handle", (0.026, 0.165, 0.026), [tb], (hx, sy * 2, s["handle_z"]), (0, -sy, 0), coat, 0.010, 0.25, p)
        flush("repeater", (0.010, 0.060, 0.016), [tb], (bxf + 0.20, sy * 2, 0.80), (0, -sy, 0), M["lens smoke"], 0.004, 0.4, p)
    # the face: grille and intake as dark slots with bars, blank white plate, fog lamps
    nose = lambda nm, size, y, z, m, r_=0.008, k=0.6, t=0.0: flush(nm, size, [tb], (L2 + 1, y, z), (-1, 0, 0), m, r_, k, p, t)
    nose("grille", (0.050, 0.86, 0.085), 0, s["grille_z"] + 0.035, M["void"], 0.014)
    for k in range(4):
        nose("grille bar", (0.020, 0.84, 0.0065), 0, s["grille_z"] + 0.006 + 0.0195 * k, M["dark plastic"], 0.002, 0.05)
    nose("grille rim", (0.012, 0.88, 0.008), 0, s["grille_z"] + 0.083, M["chrome"], 0.003, 0.2)
    nose("intake", (0.050, 1.16, 0.105), 0, s["intake_z"], M["void"], 0.02)
    for k in range(3):
        nose("intake bar", (0.020, 1.14, 0.009), 0, s["intake_z"] - 0.030 + 0.030 * k, M["dark plastic"], 0.002, 0.05)
    nose("front plate", (0.010, 0.520, 0.111), 0, s["plate_f"] + 0.022, M["plate blank"], 0.004, 0.1)
    hd, tl, out = s["head"], s["tail"], []
    for sy in (-1, 1):
        nose("head lamp", (0.055, hd["w"], hd["h"]), sy * hd["y"], hd["z"], M["lens smoke"], 0.024, 0.72)
        o = hit([tb], (L2 + 1, sy * hd["y"], hd["z"]), (-1, 0, 0))
        if o:
            c, n = o[0], o[1]
            for k, dy in enumerate((-0.060, 0.050)):                                # two projectors behind the cover
                lathe("projector", [(0, 0.018), (0.016, 0.016), (0.027, 0.008), (0.031, 0.0), (0.036, 0.0), (0.038, -0.02)], M["car glass"] if k else M["chrome"], 28, parent=p, loc=tuple(c + n * 0.006 + Vector((0, sy * dy, -0.004))), rot=(0, math.pi / 2, 0))
            strip = [tuple(c + n * 0.022 + Vector((-abs(t) * 0.02, sy * t, -hd["h"] * 0.40 + 0.010 * max(0, t) / 0.14))) for t in np.linspace(-0.125, 0.130, 8)]
            out.append((strip, c, n, sy))
        nose("fog", (0.020, 0.100, 0.050), sy * 0.70, s["intake_z"] + 0.012, M["lens smoke"], 0.012, 0.5)
        flush("tail lamp", (0.045, tl["w"], tl["h"]), [tb], (-L2 - 1, sy * tl["y"], tl["z"]), (1, 0, 0), M["lens red"], 0.022, 0.7, p)
        flush("tail wrap", (0.030, 0.120, tl["h"] * 0.9), [tb], (-L2 + 0.13, sy * 2, tl["z"]), (0, -sy, 0), M["lens red"], 0.014, 0.7, p)
    flush("rear plate", (0.010, 0.520, 0.111), [tb], (-L2 - 1, 0, s["plate_r"]), (1, 0, 0), M["plate blank"], 0.004, 0.1, p)
    flush("rear sill", (0.050, 1.50, 0.11), [tb], (-L2 - 1, 0, 0.43), (1, 0, 0), M["dark plastic"], 0.02, 0.5, p)
    # wipers at rest, aerial, roof rails
    for y in (0.30, -0.28):
        a = hit([tg, tb], (bxf - 0.02, y + 0.05, 2), (0, 0, -1))
        b = hit([tg], (bxf - 0.085, y - 0.46, 2), (0, 0, -1))
        if a and b:
            tube("wiper", [tuple(a[0] + a[1] * 0.02), tuple((a[0] + b[0]) / 2 + a[1] * 0.030), tuple(b[0] + b[1] * 0.014)], 0.0065, M["dark plastic"], parent=p, seg=6)
    if shape == "estate":
        for sy in (-1, 1):
            y = g["rhw"] - 0.03
            z = g["zr"] + g["crown"] * (1 - (y / g["rhw"]) ** 2)
            tube("roof rail", [(g["rxf"] - 0.12, sy * y, z), (g["rxf"] - 0.20, sy * y, z + 0.040), (g["rxr"] + 0.24, sy * y, z + 0.040), (g["rxr"] + 0.14, sy * y, z + 0.002)], 0.0115, M["dark plastic"], bend=0.05, parent=p, seg=10)
    lathe("aerial foot", [(0, 0.030), (0.008, 0.028), (0.020, 0.008), (0.024, 0), (0, 0)], M["dark plastic"], 20, parent=p, loc=(g["rxr"] + 0.20, 0, g["zr"] + g["crown"] - 0.004))
    cabin(p, s)
    if lamps:
        glow = pm.led(f"{name} side lamp", (0.80, 1.0, 0.95), 42.0, 0.5, 0.010)
        for strip, c, n, sy in out:
            t = tube("side lamp", strip, 0.0060, glow, parent=p, seg=8)
            beam = light(f"{name} beam", "SPOT", tuple(c + Vector((0.07, 0, 0))), 220.0, (0.82, 1.0, 0.96), aim=tuple(c + Vector((10, sy * 0.25, -0.42))), radius=0.035, cone=66, blend=0.9, parent=p)
            group(lamps, t, beam)
    if patrol:
        bar(p, (g["rxf"] - 0.34, 0, g["zr"] + g["crown"] + 0.012))
    return p


# ---------------------------------------------------------------- the light bar
WAYS = [(0.098, 0.00), (0.098, -0.24), (0.082, -0.475), (0.0, -0.575), (-0.082, -0.475), (-0.098, -0.24), (-0.098, 0.00), (-0.098, 0.24), (-0.082, 0.475), (0.0, 0.575), (0.082, 0.475), (0.098, 0.24)]


def bar(p, at, power=620.0):
    """Low and clear: a black spine on two feet, twelve modules under one clear cover."""
    h = holder("light bar", at, 0, p)
    for sy in (-1, 1):
        rbox("bar foot", (0.11, 0.055, 0.045), (0, sy * 0.50, 0.000), M["dark plastic"], 0.012, 3, parent=h)
    prism("bar base", round_rect(0.265, 1.215, 0.100, 10), 0.020, M["dark plastic"], 0.006, 3, parent=h, loc=(0, 0, 0.022))
    prism("bar top", round_rect(0.225, 1.175, 0.085, 10), 0.008, M["dark plastic"], 0.003, 2, parent=h, loc=(0, 0, 0.084))
    prism("bar spine", round_rect(0.115, 1.06, 0.040, 6), 0.046, M["void"], 0.0, parent=h, loc=(0, 0, 0.040))
    cover = prism("bar cover", round_rect(0.262, 1.212, 0.099, 12), 0.046, M["clear cover"], 0.006, 3, parent=h, loc=(0, 0, 0.041))
    cover.visible_shadow = False
    for k, (x, y) in enumerate(WAYS):
        a = math.radians(-30 * k)                                                   # clockwise from above
        n = f"b{k + 1}"
        q = holder("module", (x * 0.86, y * 0.965, 0.0635), math.degrees(a), h)
        face = rbox("blue cells", (0.004, 0.150 if k not in (3, 9) else 0.090, 0.0330), (0.010, 0, 0), M["blue cells"], 0, parent=q)
        rbox("module back", (0.016, 0.158 if k not in (3, 9) else 0.096, 0.0390), (-0.001, 0, 0), M["void"], 0.002, 2, parent=q)
        d = Vector((math.cos(a), math.sin(a), -0.035))
        li = light(f"blue {n}", "SPOT", (x * 1.60, y * 1.16, 0.0635), power, pm.BLUE, aim=(x * 1.60 + 10 * d.x, y * 1.16 + 10 * d.y, 0.0635 + 10 * d.z), radius=0.030, cone=82, blend=1.0, parent=h)
        li.visible_glossy = False
        group(n, face, li)
    return h


def extra_mats():
    from hospital_bay_mats import lens_glass
    pm.led("blue cells", pm.BLUE, 260.0, 0.22, 0.0125, 0.8)
    lens_glass("clear cover", 0.03, 0.03)


def place(p, x, y, heading, ground):
    """On the road, nose along `heading` (degrees from +x, anticlockwise), following its fall."""
    a = math.radians(heading)
    f, l = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    z = {(i, j): ground(*(np.array([x, y]) + f * i * 1.3 + l * j * 0.78)) for i in (-1, 1) for j in (-1, 1)}
    p.rotation_euler = (math.atan2(z[(1, 1)] + z[(-1, 1)] - z[(1, -1)] - z[(-1, -1)], 2 * 1.56), -math.atan2(z[(1, 1)] + z[(1, -1)] - z[(-1, 1)] - z[(-1, -1)], 2 * 2.6), a)
    p.location = (x, y, sum(z.values()) / 4)
