"""The inside of the shared house, built: hall, stairs, landing, doors, and the few things people leave in a hall.

Standing on the mat inside the front door and looking in: x to the right (0 the outside wall, 1.87 the wall of the front
room), y into the house, z up. The stairs rise on the right from y = 1.40; the passage runs on beside them. The upper
floor is at z = 2.60; its passage lies over the lower one, open to the stairs.
"""
import math

import bpy
import numpy as np

import drive_night_geo as g
import shared_hall_mats as mm
from drive_night_geo import Frame, Noise, Parts, smooth

W, LONG, H, UP = 1.87, 5.40, 2.40, 2.60                  # hall width, length, ceiling, upper floor
SX0, SX1, SY, RISE, GO, N = 0.985, 1.850, 1.40, 0.20, 0.225, 13
DOOR = (0.27, 1.21, 2.09)                                # the front door: from, to, height
NS = Noise(31)


def panel(name, o, u, v, size, holes, m, attrs=None, uv=False, n=(60, 40)):
    """A flat wall from a corner along u and v, open at `holes` (u0, u1, v0, v1)."""
    o, u, v = (np.array(q, float) for q in (o, u, v))
    us = sorted({0.0, size[0], *[min(max(h[i], 0), size[0]) for h in holes for i in (0, 1)], *np.linspace(0, size[0], 9)})
    vs = sorted({0.0, size[1], *[min(max(h[i], 0), size[1]) for h in holes for i in (2, 3)], *np.linspace(0, size[1], 6)})
    V, Q = [], []
    for a, b in zip(us[:-1], us[1:]):
        for c, d in zip(vs[:-1], vs[1:]):
            if b - a < 1e-6 or d - c < 1e-6 or any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes):
                continue
            k = len(V)
            V += [o + u * a + v * c, o + u * b + v * c, o + u * b + v * d, o + u * a + v * d]
            Q.append((k, k + 1, k + 2, k + 3))
    return g.obj(name, g.mesh(name, V, np.array(Q), mats=m))


def worn_floor(name, x0, x1, y0, y1, z, m, path, width=0.30, n=(40, 130), uv=True):
    """A floor that knows where people walk."""
    X, Y = np.meshgrid(np.linspace(x0, x1, n[0]), np.linspace(y0, y1, n[1]), indexing="ij")
    d = np.abs(g.line_dist(X, Y, np.array(path, float)))
    w = smooth(width * 1.5, width * 0.2, d + 0.16 * (NS.fbm(X * 3, Y * 3, 3) - 0.5))
    V = np.stack([X, Y, np.full(X.shape, z) + 0.0012 * (NS.fbm(X * 2, Y * 2, 2) - 0.5)], -1).reshape(-1, 3)
    return g.obj(name, g.mesh(name, V, g.grid_quads(*n), mats=m, attrs=dict(worn=w.ravel()), uv=np.stack([X, Y], -1).reshape(-1, 2), shade=True))


def skirting(B, fr, u0, u1, z0=0.0, h=0.095, gaps=()):
    spans, a = [], u0
    for p, q in sorted(gaps):
        spans.append((a, p))
        a = q
    spans.append((a, u1))
    for p, q in spans:
        if q - p > 0.02:
            B.box((p, 0.0, z0), (q, 0.016, z0 + h - 0.014), 0, 0.002, fr)
            B.box((p, 0.0, z0 + h - 0.016), (q, 0.010, z0 + h), 0, 0.004, fr)


def architrave(B, fr, u0, u1, z0, h, w=0.062):
    for a, b in ((u0 - 0.010 - w, u0 - 0.010), (u1 + 0.010, u1 + 0.010 + w)):
        B.box((a, 0.0, z0), (b, 0.015, z0 + h + 0.010 + w), 0, 0.006, fr)
    B.box((u0 - 0.010 - w, 0.0, z0 + h + 0.010), (u1 + 0.010 + w, 0.0152, z0 + h + 0.010 + w), 0, 0.006, fr)


def casing(B, fr, u0, u1, z0, h, depth=0.12, w=0.062, stop=(-0.075, -0.045)):
    """Lining, architrave and stops round an opening. A room's door opens into the room, so seen from the hall the leaf lies
    deep in the lining, behind the stops."""
    for a, b in ((u0 - 0.028, u0), (u1, u1 + 0.028)):
        B.box((a, -depth, z0), (b, 0.0, z0 + h + 0.028), 0, 0.002, fr)
    B.box((u0, -depth, z0 + h), (u1, 0.0, z0 + h + 0.028), 0, 0.002, fr)
    architrave(B, fr, u0, u1, z0, h, w)
    for a, b in ((u0, u0 + 0.012), (u1 - 0.012, u1)):
        B.box((a, stop[0], z0), (b, stop[1], z0 + h), 0, 0.002, fr)
    B.box((u0 + 0.012, stop[0], z0 + h - 0.012), (u1 - 0.012, stop[1], z0 + h), 0, 0.002, fr)


def leaf(name, fr, u0, u1, z0, h, hinge=0, angle=0.0, m=None, lock=True, inward=True, foot=0.006):
    """A flush room door with a lever, its plate and a night-latch cylinder. hinge 0: at u0, 1: at u1. angle opens it away
    from the hall. Numbers are on the keys, never on a door."""
    B = Parts(int(abs(u0 * 97 + z0 * 31)) + 3)
    w = u1 - u0 - 0.006
    B.box((0.003, -0.040, foot), (w, -0.003, h - 0.004), 0, 0.003)
    k = w - 0.055
    lz = 1.00
    B.box((k - 0.021, -0.003, lz - 0.085), (k + 0.021, 0.003, lz + 0.085), 1, 0.002)               # plate, spindle, lever
    B.rod((k, 0.003, lz + 0.020), (k, 0.048, lz + 0.020), 0.0095, None, 1, 14)
    B.beam((k + 0.004, 0.046, lz + 0.020), (k - 0.112, 0.050, lz + 0.016), 0.017, 0.015, 1, c=0.005)
    if lock:
        B.rod((k + 0.002, -0.003, lz + 0.235), (k + 0.002, 0.008, lz + 0.235), 0.0165, None, 2, 24)
        B.boxes([(k + 0.002, 0.0085, lz + 0.235)], [(0.0012, 0.0008, 0.0062)], 3, c=0.0002)
    o = B.obj(name, [m or mm.gloss("#D3CDBA", 0.35), mm.metal("#B3AFA4", 0.30), mm.metal("#B59A5C", 0.28), mm.plastic("#101010", 0.6)], shade=True, sharp=32)
    flip = np.diag((-1.0, 1.0, 1.0)) if hinge else np.eye(3)
    c, s = math.cos(angle), math.sin(angle)
    rot = np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))                                         # swings to -d (away)
    M = fr.M @ flip @ rot
    base = fr((u1 if hinge else u0), -0.074, z0)                                               # behind the stops
    me = o.data
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3) @ M.T + base
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.update()
    return o


def hang(o, *chain):
    """Parent a thing that is modelled in place to a chain of empties that are still at rest."""
    from mathutils import Matrix
    o.parent = chain[-1]
    o.matrix_parent_inverse = Matrix.Translation(-chain[-1].matrix_world.translation)
    return o


def pivot(name, loc, parent=None):
    """An empty to turn things about, itself hung on another."""
    from mathutils import Matrix
    e = g.empty(name, loc)
    bpy.context.view_layer.update()
    if parent is not None:
        e.parent = parent
        e.matrix_parent_inverse = Matrix.Translation(-parent.matrix_world.translation)
        bpy.context.view_layer.update()
    return e


LATCH = {}                                                                                       # the moving parts of the front door


def front_door(fr, u0, u1, h):
    """The street door from inside: the same rails and glass as outside, its letter flap, night latch, chain and weather bar.
    Frame and leaf are apart. LATCH: hinge (turn z by -angle: it opens into the hall), flap (turn x), knob (turn y),
    bolt (move x: + draws it back), tail (the chain's end)."""
    F = Parts(60)
    B = Parts(61)
    at = lambda P: (lambda a, b, c, e, d0, d1, m=0, ch=0.003: P.box((a, d0, c), (b, d1, e), m, ch, fr))
    fx, bx = at(F), at(B)
    fw = 0.060
    fx(u0, u0 + fw, 0, h, -0.075, 0.004, 1)
    fx(u1 - fw, u1, 0, h, -0.075, 0.004, 1)
    fx(u0 + fw, u1 - fw, h - fw, h, -0.075, 0.004, 1)
    a, b, c, e = u0 + fw + 0.003, u1 - fw - 0.003, 0.030, h - fw - 0.003
    d0, d1 = -0.060, -0.016
    fx(a, b, 0.0, 0.028, -0.07, 0.012, 2, 0.004)
    st, Hh = 0.105, e - c
    gz0, gz1, lz = c + Hh * 0.50, e - 0.115, c + Hh * 0.40
    bx(a, a + st, c, e, d0, d1)
    bx(b - st, b, c, e, d0, d1)
    bx(a + st, b - st, e - 0.115, e, d0, d1)
    bx(a + st, b - st, c, c + 0.20, d0, d1)
    bx(a + st, b - st, lz, gz0, d0, d1)
    m0 = (a + b) / 2
    bx(m0 - 0.045, m0 + 0.045, c + 0.20, lz, d0, d1)
    for p, q in ((a + st, m0 - 0.045), (m0 + 0.045, b - st)):
        bx(p, q, c + 0.20, lz, d0 + 0.014, d1 - 0.018, 0, 0.001)
        bx(p + 0.030, q - 0.030, c + 0.23, lz - 0.03, d0 + 0.014, d1 - 0.008, 0, 0.008)
    for p_, q_, r_, t_ in ((a + st, b - st, gz0, gz0 + 0.014), (a + st, b - st, gz1 - 0.014, gz1), (a + st, a + st + 0.014, gz0, gz1), (b - st - 0.014, b - st, gz0, gz1)):
        bx(p_, q_, r_, t_, d1 - 0.020, d1 + 0.001, 0, 0.005)
    lm = (lz + gz0) / 2
    bx(m0 - 0.140, m0 + 0.140, lm - 0.036, lm + 0.036, d1, d1 + 0.004, 2, 0.002)                  # the letter slot: its plate, and the dark of the slot
    bx(m0 - 0.112, m0 + 0.112, lm - 0.019, lm + 0.019, d1 + 0.0035, d1 + 0.0046, 3, 0.0005)
    Fl = Parts(59)
    Fl.box((m0 - 0.126, d1 + 0.0050, lm - 0.028), (m0 + 0.126, d1 + 0.0080, lm + 0.026), 0, 0.0025, fr)
    Fl.rod(fr(m0 - 0.126, d1 + 0.0085, lm + 0.026), fr(m0 + 0.126, d1 + 0.0085, lm + 0.026), 0.0034, None, 0, 12)
    for q in (-0.126, 0.126):
        bx(m0 + q - 0.006, m0 + q + 0.006, lm + 0.018, lm + 0.034, d1 + 0.003, d1 + 0.012, 2, 0.002)
    k = a + 0.055                                                                                 # the latch is on the far side from the hinges
    zl = 1.343
    bx(k - 0.040, k + 0.046, zl - 0.043, zl + 0.043, d1, d1 + 0.027, 2, 0.007)                     # night latch: its case, two screws, the snib's slot
    bx(k - 0.034, k + 0.040, zl - 0.037, zl + 0.037, d1 + 0.0265, d1 + 0.0285, 2, 0.0012)
    for dz in (-0.029, 0.029):
        B.rod(fr(k - 0.026, d1 + 0.028, zl + dz), fr(k - 0.026, d1 + 0.0302, zl + dz), 0.0042, 0.0036, 2, 14)
        B.boxes([fr(k - 0.026, d1 + 0.0303, zl + dz)], [(0.0036, 0.0003, 0.0006)], 3, c=0.0001)
    bx(k + 0.027, k + 0.036, zl - 0.014, zl + 0.014, d1 + 0.0280, d1 + 0.0290, 3, 0.0005)
    bx(k + 0.0285, k + 0.0345, zl - 0.001, zl + 0.008, d1 + 0.028, d1 + 0.0345, 2, 0.0015)
    fx(u0 + fw - 0.030, u0 + fw + 0.004, zl - 0.041, zl + 0.041, 0.002, 0.026, 2, 0.005)            # its keep on the frame, hollow where the bolt goes in
    fx(u0 + fw - 0.004, u0 + fw + 0.0046, zl - 0.021, zl + 0.021, 0.006, 0.022, 3, 0.0005)
    Kn = Parts(58)                                                                                # the knob: a rose, a neck, a wing to turn it by
    kc = (k + 0.006, zl)
    for r0, r1, y0, y1 in ((0.0175, 0.0170, 0.0285, 0.0310), (0.0092, 0.0084, 0.0310, 0.0400), (0.0150, 0.0162, 0.0400, 0.0425), (0.0162, 0.0140, 0.0425, 0.0480)):
        Kn.rod(fr(kc[0], d1 + y0, kc[1]), fr(kc[0], d1 + y1, kc[1]), r0, r1, 0, 32)
    Kn.boxes([fr(kc[0], d1 + 0.0530, kc[1])], [(0.0036, 0.0062, 0.0168)], 0, c=0.0022)
    Bo = Parts(57)
    Bo.box((u0 + fw - 0.010, d1 + 0.0225, zl - 0.0165), (k - 0.036, d1 + 0.0375, zl + 0.0165), 0, 0.0016, fr)
    bx(k - 0.030, k + 0.075, 1.165, 1.187, d1, d1 + 0.010, 2, 0.003)                               # chain track; the chain hangs from the frame
    L = [fr(u0 + fw - 0.016, 0.012, 1.18) + np.array((0.002 * math.sin(i * 2.2), 0.006 * math.sin(i * 0.5), -0.0105 * i)) for i in range(15)]
    for i in range(14):
        F.rod(L[i], L[i + 1], 0.0032, None, 2, 6)
    B.beam(fr(k - 0.005, d1 + 0.024, lm + 0.002), fr(k + 0.100, d1 + 0.026, lm), 0.018, 0.014, 2, c=0.005)
    bx(k - 0.022, k + 0.022, lm - 0.07, lm + 0.10, d1, d1 + 0.007, 2, 0.003)
    bx(a + 0.01, b - 0.01, 0.057, 0.078, d1, d1 + 0.011, 4, 0.0012)                                # brush strip at the foot: a dull aluminium holder, black bristles under it
    for z in (0.30, 1.05, 1.80):                                                                  # hinges
        F.rod(fr(b + 0.004, -0.010, z - 0.05), fr(b + 0.004, -0.010, z + 0.05), 0.0065, None, 2, 12)
    brass = mm.metal("#A79C80", 0.30)
    F.obj("front_frame", [mm.door_green(), mm.gloss("#D8D3C2", 0.4), brass, mm.plastic("#060606", 0.7)], shade=True, sharp=32)
    hinge = pivot("front_hinge", tuple(fr(b + 0.004, -0.010, 0)))
    flap = pivot("front_flap", tuple(fr(m0, d1 + 0.0085, lm + 0.026)), hinge)
    knob = pivot("front_knob", tuple(fr(kc[0], d1 + 0.03, kc[1])), hinge)
    o = hang(B.obj("front_door", [mm.door_green(), mm.gloss("#D8D3C2", 0.4), brass, mm.plastic("#060606", 0.7), mm.metal("#8D8E88", 0.52)], shade=True, sharp=32), hinge)
    hang(bristles(fr, a + 0.012, b - 0.012, d1), hinge)
    hang(Fl.obj("front_flap_plate", brass, shade=True, sharp=32), flap)
    hang(Kn.obj("front_knob_brass", mm.metal("#B09A62", 0.24), shade=True, sharp=32), knob)
    bolt = hang(Bo.obj("front_bolt", mm.metal("#B9AE8C", 0.22), shade=True, sharp=32), hinge)
    p, q = a + st + 0.010, b - st - 0.010
    V = [fr(p, -0.038, gz0 + 0.008), fr(q, -0.038, gz0 + 0.008), fr(q, -0.038, gz1 - 0.008), fr(p, -0.038, gz1 - 0.008)]
    gl = hang(g.obj("front_door_glass", g.mesh("front_door_glass", V, [(0, 1, 2, 3)], mats=mm.door_glass(3.0), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])), hinge)
    V2 = [v + np.array((0, 0.0015, 0)) for v in V]                                                # the same pane once more, for blue light only
    bl = hang(g.obj("front_door_blue", g.mesh("front_door_blue", V2, [(0, 1, 2, 3)], mats=mm.glass_blue(5.0), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])), hinge)
    bl.visible_shadow = False
    LATCH.update(hinge=hinge, flap=flap, knob=knob, bolt=bolt, slot=np.array((m0, d1 + 0.010, lm - 0.004)), knob_at=fr(kc[0], d1 + 0.05, kc[1]))
    return o, gl, bl, (np.mean(V, 0), q - p, gz1 - gz0), hinge


def bristles(fr, a, b, d1, n=5600):
    """The brush under the front door: three rows of stiff black hairs, their tips draw the upper edge of the light under the door, a few long or bent ones cross it."""
    rs = np.random.RandomState(77)
    u = np.sort(rs.uniform(a, b, n))
    d = d1 + rs.choice((0.0035, 0.0055, 0.0075), n) + rs.normal(0, 0.0004, n)
    lump = np.interp(u, np.linspace(a, b, 64), rs.normal(0, 1, 64))                                  # they stand in tufts, and no two tufts are worn alike
    shut = sum(np.exp(-((u - a - (b - a) * at) / w) ** 2) for at, w in ((0.345, 0.0065), (0.53, 0.0030), (0.715, 0.0090)))      # here they reach the sill
    tip = 0.0342 + 0.0005 * lump - 0.0046 * shut + rs.normal(0, 0.0004, n) - np.where(rs.rand(n) < 0.04, rs.uniform(0.001, 0.006, n), 0.0)
    lean, out = rs.normal(0, 0.0011, n) + 0.0012 * np.sin(u * 23.0), rs.normal(0.0006, 0.0008, n)
    P = np.stack([np.array([fr(u[i] + lean[i] * k * k, d[i] + out[i] * k * k, 0.058 + (tip[i] - 0.058) * k) for k in (0.0, 0.5, 1.0)]) for i in range(n)])
    T = mm.Mat("brush hair")
    T.set(color=T.stops(T.attr("tone"), (0.0, (0.008, 0.008, 0.009)), (1.0, (0.030, 0.029, 0.028))), rough=0.42, spec=0.4)
    return g.hair("front_brush", np.full(n, 3), P.reshape(-1, 3), np.tile((0.00016, 0.00015, 0.00011), n), T.m, rs.uniform(0, 1, n))


def plate(name, loops, thick, mat, edge=0.0003):
    """A flat thing cut out of sheet: the first loop is its outline, the others are holes; its edges are broken and catch the light."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = "2D", "BOTH", thick / 2 - edge, edge, 2, -edge
    for L in loops:
        sp = cu.splines.new("POLY")
        sp.points.add(len(L) - 1)
        for q, (x, y) in zip(sp.points, L):
            q.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    o = g.link(bpy.data.objects.new(name + "_line", cu))
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.materials.clear()
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.set_sharp_from_angle(angle=math.radians(32))
    return g.obj(name, me)


def circle(c, r, n=40, ry=None):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return np.stack([c[0] + r * np.cos(a), c[1] + (ry or r) * np.sin(a)], 1)


def flat_key(name, bow, blade, width, cuts, hole, mat, thick=0.0021):
    """A cylinder key as everybody knows it: a round bow with a hole, a shoulder, a blade with its notches, a blunt tip. It lies
    along x, the hole at the origin. bow: its radius; blade: its length; cuts: how deep each notch is (m)."""
    c, w = bow - hole - 0.0016, width / 2                                                           # the bow's middle, seen from the hole
    a0 = math.asin(min((w + 0.0012) / bow, 1))
    a = np.linspace(a0, 2 * math.pi - a0, 44)
    L = [(c + bow * math.cos(t), bow * math.sin(t)) for t in a]                                     # round the bow, from the blade's upper side to its lower one
    x0 = c + bow * math.cos(a0) + 0.0022
    L += [(x0, -w - 0.0012), (x0 + 0.0006, -w)]                                                     # the shoulder that stops it in the lock
    step = (blade - 0.0080) / len(cuts)
    for i, d in enumerate(cuts):
        x = x0 + 0.0042 + step * i
        L += [(x, -w), (x + 0.30 * step, -w + d), (x + 0.58 * step, -w + d), (x + 0.90 * step, -w)]
    L += [(x0 + blade - 0.0028, -w), (x0 + blade, -0.18 * width), (x0 + blade - 0.0010, 0.10 * width), (x0 + blade - 0.0036, w), (x0 + 0.0006, w), (x0, w + 0.0012)]
    o = plate(name, [L, circle((0.0, 0.0), hole, 28)], thick, mat)
    return o, x0, blade, np.array(L)


FLAT, COIR = [], {}                                                                                 # what lies flat on the mat: (object, outline, half its thickness); the mat as it stands by itself


def press():
    """The mat under the key: bristles that stand where the key or its tag is are bent flat under it, the ones beside it stand on past
    its edge and through its ring. Worked out from where the key is now, so they give when it lands and come back when it hops."""
    P = COIR["P"]
    o, n = P.copy(), 0
    bpy.context.view_layer.update()
    for ob, line, half in FLAT:
        M = np.array(ob.matrix_world)
        if ob.hide_render or M[2, 3] > 0.060:
            continue
        up = 1.0 if M[2, 2] > 0 else -1.0                                                            # which of its sides looks down
        Mi = np.linalg.inv(M)
        c = np.flatnonzero(np.hypot(o[:, 0, 0] - M[0, 3], o[:, 0, 1] - M[1, 3]) < 0.060)
        H = o[c]
        S_ = np.stack([H[:, 0] + (H[:, 1] - H[:, 0]) * q for q in (0.35, 0.7, 1.0)] + [H[:, 1] + (H[:, 2] - H[:, 1]) * q for q in (0.33, 0.67, 1.0)], 1)
        q = S_ @ Mi[:3, :3].T + Mi[:3, 3]
        x, y, h = q[..., 0], q[..., 1], q[..., 2] * up
        A, B_ = line, np.roll(line, -1, 0)
        ins = np.zeros(x.shape, bool)
        for (x0, y0), (x1, y1) in zip(A, B_):
            if y0 != y1:
                ins ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
        first = np.where(ins.any(1), ins.argmax(1), 0)
        row = np.arange(len(c))
        bad = (ins & (h > -half - 0.0004)).any(1) & (h[row, first] < half)                           # it would stand in the metal; what leans over the edge from outside may
        L = H[bad] @ Mi[:3, :3].T + Mi[:3, 3]
        L[:, 1:, 2] = up * np.minimum(L[:, 1:, 2] * up, -half - 0.0005)
        W = L @ M[:3, :3].T + M[:3, 3]
        W[:, 0], W[..., 2] = H[bad][:, 0], np.maximum(W[..., 2], 0.0085)
        o[c[bad]] = W
        n += int(bad.sum())
    hc = COIR["obj"].data
    hc.attributes["position"].data.foreach_set("vector", o.astype(np.float32).ravel())
    hc.update_tag()
    return n


def dropped_key():
    """The guest's key, one, with a round card tag with a tin rim off to its side, both on one ring. Modelled flat; returns the empty
    that carries it."""
    e = g.empty("dropped_key", (0, 0, 0))
    mid, r_ = np.array((-0.0165, 0.0035, 0.0016)), 0.0105                                           # the ring
    a = np.linspace(0, 2 * math.pi, 40)
    brass, nickel, dark = mm.metal("#D8BC84", 0.27), mm.metal("#BDBEBA", 0.27), mm.metal("#6E5B36", 0.45)
    for m in (brass, nickel):                                                                      # stamped and polished by pockets, not cast
        for n in m.node_tree.nodes:
            if n.type == "BUMP":
                n.inputs["Distance"].default_value *= 0.12
    out = []
    for k, turn in ((1.0, 0.0), (0.985, 1.1)):                                                      # a split ring: two turns of flat wire
        out.append(g.tube(f"dropped_ring{turn:.0f}", np.stack([mid[0] + r_ * k * np.cos(a), mid[1] + r_ * k * np.sin(a), mid[2] + 0.0005 * (turn > 0) + 0.0006 * np.sin(a * 2 + turn)], 1), 0.00062, nickel, res=2))
    for name, at, lean, z, roll, spec in (("dropped_key_door", 8.0, 4.0, 0.0011, 177.0, dict(bow=0.0122, blade=0.0300, width=0.0084, cuts=(0.0016, 0.0031, 0.0012, 0.0027, 0.0019), hole=0.0037, mat=brass)),):
        o, x0, blade, line = flat_key(name, **spec)
        FLAT[:] = [(o, line, spec.get("thick", 0.0021) / 2)]
        p = mid + r_ * np.array((math.cos(math.radians(at)), math.sin(math.radians(at)), 0))
        o.location, o.rotation_euler = (p[0], p[1], z), (math.radians(roll), math.radians(2.0), math.radians(at + lean))
        out.append(o)
        G = Parts(93)                                                                               # the groove milled along the blade, both sides
        for h in (1, -1):
            t = spec.get("thick", 0.0021) / 2
            G.box((x0 + 0.0015, 0.0006, h * t - 0.00006), (x0 + blade - 0.0040, 0.0018, h * t + 0.00003), 0, 0.00002)
        q = G.obj(name + "_groove", [dark if name.endswith("door") else mm.metal("#6F706E", 0.45)], shade=True, sharp=32)
        q.parent = o
        out.append(q)
    w = math.radians(108)
    tag = g.empty("dropped_tag", tuple(mid))                                                        # the tag hangs on the ring by itself and comes to rest last
    tag.rotation_euler.z, tag.parent = w, e
    c = r_ + 0.0088
    card = plate("dropped_tag_card", [circle((c, 0), 0.0116, 56), circle((r_, 0), 0.0017, 20)], 0.0009, mm.paper("#CFC9B8", 0.6), 0.0001)
    FLAT.append((card, circle((c, 0), 0.0123, 40), 0.0006))
    rim = g.tube("dropped_tag_rim", np.stack([c + 0.0117 * np.cos(a), 0.0117 * np.sin(a), 0 * a], 1), 0.00062, nickel, res=2)
    for q in out:
        q.parent = q.parent or e
    card.parent = rim.parent = tag
    return e, tag, out + [card, rim]


def tag_lift(t):
    """How far the tag stands up from the mat, in degrees, t seconds after the key left the slot. Never beyond 32: at 56 the camera
    would see it on its edge, a bright thin blade."""
    t1 = math.sqrt(2 * (LATCH["slot"][2] - 0.0405) / 9.81)
    if t < t1:
        return 18.0 + 12.0 * math.sin(max(t, 0) * 21)
    u = t - t1
    if u < 0.19:                                                                                   # the keys hop and lie down; the tag is thrown up
        return 14.0 + 18.0 * math.sin(min(u / 0.19, 1.0) * math.pi * 0.62)
    k = min((u - 0.19) / 0.15, 1.0)                                                                # it falls flat, claps once, lies
    a = (14.0 + 18.0 * math.sin(math.pi * 0.62)) * (1 - k * k)
    return a + (5.0 * abs(math.sin((u - 0.34) * 26)) * math.exp(-(u - 0.34) * 13) if u > 0.34 else 0.0)


REST, YAW = (0.690, 0.126, 0.0150), math.radians(54)                                                # where they lie, and how they are turned: the big key points forty degrees past the camera


def key_fall(t, rest=REST, yaw=YAW):
    """Where the keys are t seconds after they leave the slot: (x, y, z), (rx, ry, rz). They fall, strike the mat with the bits
    first, hop once and lie still. The hop is as long as in the sound (audio/tools/made.py, key_mat: 0.095 s); after 0.8 s nothing moves."""
    p0 = np.array(LATCH["slot"])
    g_ = 9.81
    zt = rest[2] + 0.022
    t1 = math.sqrt(2 * (p0[2] - zt) / g_)
    if t <= 0:
        return tuple(p0), (math.radians(8), math.radians(84), yaw)
    hit = np.array((rest[0] + 0.014, rest[1] - 0.030, zt))
    if t < t1:
        k = t / t1
        p = p0 + (hit - p0) * np.array((k, k, 0))
        p[2] = p0[2] - g_ * t * t / 2
        return tuple(p), (math.radians(8 + 296 * k), math.radians(84 - 58 * k), yaw + 0.9 * (1 - k) + 0.25)
    u = t - t1
    hop = 0.095                                                                                   # seconds in the air the second time
    if u < hop:
        k = u / hop
        p = hit + (np.array(rest) - hit) * np.array((0.8 * k, 0.8 * k, k))
        p[2] = hit[2] + (rest[2] + 0.006 - hit[2]) * k + 4 * 0.011 * k * (1 - k)
        return tuple(p), (math.radians(304 + 44 * k), math.radians(26 - 20 * k), yaw + 0.25 - 0.20 * k)
    k = min(1.0, (u - hop) / 0.16)
    f = k * k * (3 - 2 * k)
    p = np.array(rest) + (hit - np.array(rest)) * np.array((0.2, 0.2, 0)) * (1 - f)
    p[2] = rest[2] + 0.006 * (1 - f) * abs(math.cos(k * 7)) - 0.0012 * math.sin(math.pi * min(k * 1.4, 1.0))      # a little deeper than it stays: the bristles give and come back
    return tuple(p), (math.radians(348 + 12 * f), math.radians(6 * (1 - f) + 2.2 * f), yaw + 0.05 * (1 - f))


def light_under(fr, u0, u1, gap, rgb=(0.92, 0.97, 1.0), strength=16.0, power=0.55):
    """Plain white light under a shut door: the bright gap itself and what it throws over the carpet, in three parts side by
    side (light groups line0, line1, line2), so that somebody's step can darken one after the other."""
    import drive_night_light as lt
    from drive_night_nodes import emitter
    out = []
    w = (u1 - u0 - 0.012) / 3
    for i in range(3):
        a, b = u0 + 0.006 + w * i, u0 + 0.006 + w * (i + 1)
        V = [fr(a, -0.110, 0.003), fr(b, -0.110, 0.003), fr(b, -0.110, gap + 0.004), fr(a, -0.110, gap + 0.004), fr(a, -0.068, 0.003), fr(b, -0.068, 0.003)]
        o = g.obj(f"line{i}", g.mesh("line", V, [(0, 1, 2, 3), (4, 5, 1, 0)], mats=emitter("light under the door", rgb, strength)))
        o.visible_diffuse = o.visible_shadow = False
        c = fr((a + b) / 2, -0.084, gap * 0.55)
        li = g.area(f"line_light{i}", tuple(c), (w, gap * 0.8), power, rgb, tuple(np.array(fr((a + b) / 2, 1.0, gap * 0.55 - 0.02))), glossy=True)
        lt.group(f"line{i}", o, li)
        out += [o, li]
    return out


def outside():
    """What one sees and feels of the street when the front door stands open: step, wet drive, dark garden, cold sky."""
    import drive_night_house as dh
    import drive_night_mats as mt
    import drive_night_light as lt
    fr = Frame((0, -0.215, 0), (1, 0, 0), (0, -1, 0))
    B = Parts(95)
    d0, d1, h = DOOR
    hole = [(d0 - 0.004, d1 + 0.004, -0.02, h + 0.004)]
    dh.brick_wall(B, fr, -0.28, 2.60, -0.15, 2.85, hole, m=0, seed=3)
    dh.backing(B, fr, -0.28, 2.60, -0.15, 2.85, hole, m=1)
    for a, b in ((d0 - 0.10, d0), (d1, d1 + 0.10)):                                             # the brick returns beside the frame
        B.box((a, -0.215, -0.02), (b, -0.074, h), 1, 0.002)
    B.box((d0 - 0.10, -0.215, h), (d1 + 0.10, -0.074, h + 0.10), 1, 0.002)
    B.box((d0 - 0.10, -0.62, -0.17), (d1 + 0.10, -0.07, -0.004), 2, 0.014)                       # the step
    B.obj("outer_wall", [mt.brick("red"), mt.mortar(), mt.concrete("#8B877E", 0.55, True, "sill")])
    X, Y = np.meshgrid(np.linspace(-7, 9, 60), np.linspace(-11, -0.1, 50), indexing="ij")
    Z = -0.165 + 0.012 * (NS.fbm(X * 0.8, Y * 0.8, 3) - 0.5)
    g.obj("outer_ground", g.mesh("outer_ground", np.stack([X, Y, Z], -1).reshape(-1, 3), g.grid_quads(60, 50), mats=mt.concrete("#6E6B64", 0.72, False, "outer ground"), shade=True))
    V = [(-9, -11, -0.3), (11, -11, -0.3), (11, -11, 7.5), (-9, -11, 7.5)]
    card = g.obj("outer_dark", g.mesh("outer_dark", V, [(0, 1, 2, 3)], mats=mm.night_street(), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]))
    lt.group("street", card)
    return card


# ---------------------------------------------------------------- the stairs
def stairs():
    """Thirteen risers: a carpet tacked over treads that were painted once, worn to its backing at every nosing."""
    y = lambda k: SY + (k - 1) * GO                                                            # front of riser k
    prof, flat = [], []                                                                       # the line the carpet follows, its length
    nose = 0.024
    for k in range(1, N + 1):
        z0, z1 = (k - 1) * RISE, k * RISE
        a = np.linspace(-math.pi / 2, math.pi / 2, 9)
        r = 0.016
        seg = [(y(k), z0 + 0.012), (y(k), z0 + 0.10), (y(k) - 0.002, z1 - 2 * r - 0.006)] + [(y(k) - nose + r - r * math.cos(t) * 1.0, z1 - r + r * math.sin(t)) for t in a]
        seg += [(y(k) + q * GO, z1 - 0.002 * math.sin(q * math.pi)) for q in (0.15, 0.4, 0.65, 0.88)]
        prof += seg
    prof.append((y(N) + 0.35, N * RISE))
    P = np.array(prof)
    s = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))))
    x0, x1 = SX0 + 0.075, SX1 - 0.075
    xs = np.linspace(x0, x1, 46)
    X = np.repeat(xs[:, None], len(P), 1)
    Y, Z = np.repeat(P[None, :, 0], 46, 0), np.repeat(P[None, :, 1], 46, 0)
    k = np.clip(np.floor((Y - SY + nose + 1e-6) / GO), 0, N - 1)
    fr = (Y - SY - k * GO) / GO                                                               # 0 at the nosing line of a tread
    mid = np.exp(-(((X - (x0 + x1) / 2 + 0.03 * np.sin(k * 2.1)) / 0.20) ** 2))
    worn = mid * (np.exp(-((fr + 0.06) / 0.16) ** 2) * 1.15 + 0.42 * np.exp(-((fr - 0.35) / 0.35) ** 2)) + 0.25 * (NS.fbm(X * 7, s[None] * 7, 3) - 0.5)
    Z = Z + 0.0022 * (NS.fbm(X * 8, Y * 8 + Z * 3, 3) - 0.5) * 2
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    uv = np.stack([X, np.repeat(s[None], 46, 0)], -1).reshape(-1, 2)
    g.obj("stair_carpet", g.mesh("stair_carpet", V, g.grid_quads(46, len(P)), mats=mm.carpet(), attrs=dict(worn=np.clip(worn, 0, 1).ravel()), uv=uv, shade=True))
    B = Parts(62)
    for k in range(1, N + 1):                                                                 # the wood at both sides of it
        z1 = k * RISE - 0.004
        for a, b in ((SX0, SX0 + 0.085), (SX1 - 0.085, SX1)):
            B.box((a, y(k) + 0.004, (k - 1) * RISE - 0.02), (b, y(k) + 0.020, z1 - 0.02), 0, 0.001)
            B.box((a, y(k) - nose + 0.003, z1 - 0.024), (b, y(k) + GO + 0.01, z1), 0, 0.009)
        for a in (x0 + 0.012, x1 - 0.012):                                                    # a tack here and there
            B.rod((a, y(k) - 0.0005, z1 - 0.10), (a, y(k) - 0.0030, z1 - 0.10), 0.0045, 0.0030, 1, 8)
    sl = math.atan2(RISE, GO)
    u = np.array((0, math.cos(sl), math.sin(sl)))
    for x, t in ((SX0 - 0.018, 0.034), (SX1 + 0.006, 0.026)):                                  # strings: outer and wall
        a = np.array((x, SY - 0.03, 0.10))
        b = a + u * ((N - 0.4) * math.hypot(GO, RISE))
        B.beam(a, b, t, 0.270, 0, c=0.004)
        B.beam(a + (0, -0.03, 0.128), b + (0, -0.03, 0.128), t + 0.014, 0.022, 0, c=0.006)
    # newels, handrail, spindles
    nx = SX0 - 0.018
    top = lambda yy: (yy - SY) / GO * RISE
    for yy, z0, h in ((SY - 0.075, 0.0, 1.10), (SY + (N - 1) * GO + 0.02, UP - 0.30, 1.38)):
        B.box((nx - 0.044, yy - 0.044, z0), (nx + 0.044, yy + 0.044, z0 + h), 0, 0.005)
        B.box((nx - 0.056, yy - 0.056, z0 + h), (nx + 0.056, yy + 0.056, z0 + h + 0.018), 0, 0.006)
        B.box((nx - 0.044, yy - 0.044, z0 + h + 0.018), (nx + 0.044, yy + 0.044, z0 + h + 0.046), 0, 0.014)
    r0 = np.array((nx, SY - 0.035, 0.92))
    r1 = np.array((nx, SY + (N - 1) * GO - 0.02, 0.92 + top(SY + (N - 1) * GO - 0.02) - top(SY - 0.035)))
    B.beam(r0, r1, 0.060, 0.042, 2, c=0.014)
    B.beam(r0 - (0, 0, 0.026), r1 - (0, 0, 0.026), 0.040, 0.012, 2, c=0.003)
    n = int((r1[1] - r0[1]) / 0.112)
    for i in range(1, n):
        yy = r0[1] + (r1[1] - r0[1]) * i / n
        zb, zt = top(yy) + 0.235, r0[2] + (r1[2] - r0[2]) * i / n - 0.030
        B.boxes([(nx, yy, (zb + zt) / 2)], [(0.0155, 0.0155, (zt - zb) / 2)], 0, 0.002)
    # upstairs: a level rail back along the well
    z = UP + 0.92
    a, b = SY + 0.55, SY + (N - 1) * GO - 0.02
    B.beam((nx, a, z), (nx, b, z), 0.060, 0.042, 2, c=0.014)
    B.box((nx - 0.024, a, UP), (nx + 0.024, b, UP + 0.022), 0, 0.004)
    B.box((nx - 0.024, a, UP - 0.21), (nx + 0.0, b, UP), 0, 0.003)
    n = int((b - a) / 0.112)
    for i in range(0, n):
        yy = a + (b - a) * (i + 0.5) / n
        B.boxes([(nx, yy, UP + 0.46)], [(0.0155, 0.0155, 0.445)], 0, 0.002)
    B.box((SX0 - 0.0, a - 0.03, UP - 0.21), (W, a, UP + 0.02), 0, 0.004)                         # the trimmed edge of the well
    B.obj("stair_wood", [mm.gloss("#D6D0BE", 0.5), mm.metal("#8F8A7C", 0.4), mm.varnished()], shade=True, sharp=32)
    # the panelling under the stairs, with a cupboard let into it
    Bp = Parts(63)
    x = SX0 - 0.022
    w = 0.095
    k = int((SY + (N - 2) * GO - SY) / w)
    for i in range(k):
        y0 = SY + 0.02 + i * w
        zt = top(y0 + w / 2) - 0.055
        if zt > 0.10:
            Bp.box((x - 0.012, y0 + 0.0015, 0.0), (x, y0 + w - 0.0015, min(zt, H)), 0, 0.003)
    Bp.obj("spandrel", mm.gloss("#CFC9B6", 0.45))


def under_cupboard():
    B = Parts(64)
    x = SX0 - 0.036
    y0, y1, h = 3.28, 3.94, 1.56
    B.box((x - 0.018, y0, 0.10), (x, y1, h), 0, 0.003)
    for a, b, c, d in ((y0 - 0.05, y0, 0.0, h + 0.05), (y1, y1 + 0.05, 0.0, h + 0.05), (y0, y1, h, h + 0.05)):
        B.box((x - 0.010, a, c), (x + 0.004, b, d), 0, 0.004)
    B.rod((x - 0.018, y0 + 0.05, 0.92), (x - 0.045, y0 + 0.05, 0.92), 0.015, 0.018, 1, 20)
    B.obj("under_cupboard", [mm.gloss("#CFC9B6", 0.45), mm.plastic("#3A3631", 0.35)], shade=True, sharp=32)


# ---------------------------------------------------------------- what hangs and lies in a hall
def coat(name, hook, length, half, m, seed=1, wall=(1.0, 0, 0), sleeves=True, hood=False, depth=0.085, lining=None):
    """A coat on a hook by its loop: gathered at the neck, slumped shoulders, deep folds running down, sleeves hanging."""
    rs = np.random.RandomState(seed)
    d = np.array(wall, float)                                                                # out of the wall
    u = np.array((-d[1], d[0], 0.0))
    nk, nz = 132, 64
    th = np.linspace(0, 2 * math.pi, nk, endpoint=False)
    t = np.linspace(0, 1, nz)
    a = np.interp(t, (0, 0.03, 0.09, 0.17, 0.30, 0.62, 1.0), (0.020, 0.055, 0.120, 0.175, 0.190, 0.205, 0.235)) * half / 0.20
    b = np.interp(t, (0, 0.03, 0.10, 0.30, 0.65, 1.0), (0.018, 0.034, 0.055, 0.062, 0.066, 0.075)) * depth / 0.07
    V = []
    fo = [(k, rs.uniform(0, 6.28), rs.uniform(0.5, 1.0)) for k in (3, 5, 7, 8, 11, 13)]
    for i, q in enumerate(t):
        f = sum(w * np.sin(k * th + p + 0.8 * math.sin(q * 3 + p)) / (k ** 0.55) for k, p, w in fo)
        amp = 0.020 + 0.23 * smooth(0.06, 0.55, q)
        r = 1 + amp * 0.42 * f
        flat = np.maximum(np.sin(th), -0.35)                                                  # it lies flat to the wall behind
        px = a[i] * np.cos(th) * r
        pd = b[i] * flat * r + 0.030
        sag = 0.010 * np.sin(th * 2 + 1) * smooth(0.5, 1, q) + 0.018 * f * smooth(0.85, 1, q)
        V.append(np.array(hook) + u[None] * px[:, None] + d[None] * pd[:, None] - np.array((0, 0, 1.0))[None] * (length * q + sag - 0.02)[:, None])
    V = np.array(V)
    grid = np.transpose(V, (1, 0, 2))
    o = g.obj(name, g.mesh(name, grid.reshape(-1, 3), g.grid_quads(nk, nz, True), mats=m, shade=True))
    o.modifiers.new("t", "SOLIDIFY").thickness = 0.004
    if sleeves:
        for sg in (-1, 1):
            n, kk = 40, 40
            L = length * rs.uniform(0.66, 0.74)
            ph = np.linspace(0, 2 * math.pi, kk, endpoint=False)
            p0 = np.array(hook) + u * sg * half * 0.80 + d * 0.060 - np.array((0, 0, 0.115 * length + 0.02))
            fo2 = [(k, rs.uniform(0, 6.28)) for k in (2, 3, 5)]
            G = []
            for q in np.linspace(0, 1, n):
                c = p0 + u * sg * (0.030 * math.sin(q * 2.2)) + d * (0.018 + 0.020 * math.sin(q * 3.0)) - np.array((0, 0, L * q))
                wr = 0.10 * math.sin(q * 46 + rs.uniform(0, 0.3)) * smooth(0.25, 0.5, q) * (1 - 0.5 * q)
                f = sum(np.sin(k * ph + p + q * 4) / k for k, p in fo2)
                ra, rb = (0.072 - 0.018 * q) * (1 + 0.14 * f + wr), (0.040 - 0.006 * q) * (1 + 0.14 * f + wr)
                G.append(c[None] + u[None] * (ra * np.cos(ph))[:, None] + d[None] * (rb * np.sin(ph))[:, None])
            G = np.transpose(np.array(G), (1, 0, 2))
            s = g.obj(f"{name}_sleeve{sg}", g.mesh(name, G.reshape(-1, 3), g.grid_quads(kk, n, True), mats=m, shade=True))
            s.modifiers.new("t", "SOLIDIFY").thickness = 0.005
    if hood:
        n, kk = 22, 48
        ph = np.linspace(0, 2 * math.pi, kk, endpoint=False)
        G = []
        for q in np.linspace(0, 1, n):
            r = 0.115 * math.sin(math.pi * (0.10 + 0.84 * q)) ** 0.7
            c = np.array(hook) + d * (0.100 - 0.030 * q) - np.array((0, 0, 0.020 + 0.235 * q))
            f = 1 + 0.10 * np.sin(3 * ph + 5 * q) + 0.06 * np.sin(7 * ph + 2)
            G.append(c[None] + u[None] * (r * 1.12 * f * np.cos(ph))[:, None] + d[None] * (0.052 * f * np.sin(ph) * (r / 0.115))[:, None])
        G = np.transpose(np.array(G), (1, 0, 2))
        g.obj(name + "_hood", g.mesh(name, G.reshape(-1, 3), g.grid_quads(kk, n, True), mats=lining or m, shade=True))
    return o


def hooks(y0, y1, z, n=6):
    """A painted board with double hooks on the outside wall."""
    B = Parts(65)
    B.box((0.0, y0, z - 0.045), (0.018, y1, z + 0.045), 0, 0.006)
    out = []
    for i in range(n):
        y = y0 + 0.08 + (y1 - y0 - 0.16) * i / (n - 1)
        B.boxes([(0.0195, y, z)], [(0.0020, 0.011, 0.032)], 1, c=0.0015)
        pts = [(0.020, y, z + 0.018), (0.040, y, z + 0.022), (0.058, y, z + 0.032), (0.064, y, z + 0.050)]
        for p, q in zip(pts[:-1], pts[1:]):
            B.rod(p, q, 0.0042, None, 1, 10)
        B.rod(pts[-1], np.array(pts[-1]) + (0.001, 0, 0.004), 0.0075, 0.006, 1, 12)
        pts = [(0.020, y, z - 0.016), (0.034, y, z - 0.026), (0.044, y, z - 0.020), (0.046, y, z - 0.008)]
        for p, q in zip(pts[:-1], pts[1:]):
            B.rod(p, q, 0.0038, None, 1, 10)
        out.append((0.050, y, z - 0.010))
    B.obj("hooks", [mm.gloss("#C9C2AD", 0.5), mm.metal("#9A8E74", 0.30)], shade=True, sharp=32)
    return out


def radiator(x, y0, y1, z0=0.14, z1=0.74, side=1.0):
    """A pressed steel radiator with its grille, valves and pipes, standing off the wall at x."""
    B = Parts(66)
    n = int((y1 - y0) / 0.0333)
    yy = np.linspace(y0, y1, n * 8 + 1)
    w = np.sin((yy - y0) / 0.0333 * 2 * math.pi)
    face = 0.072 + 0.0060 * np.sign(w) * np.abs(w) ** 0.55
    zz = np.array((z0, z0 + 0.018, z0 + 0.036, z1 - 0.036, z1 - 0.018, z1))
    k = np.array((0.0, 0.25, 1.0, 1.0, 0.25, 0.0))
    V = np.stack([x + side * (0.070 + (face[:, None] - 0.070) * k[None]), np.repeat(yy[:, None], 6, 1), np.repeat(zz[None], len(yy), 0)], -1)
    B.sheet(V.reshape(-1, 3), g.grid_quads(len(yy), 6), 0)
    B.box((x + side * 0.030, y0, z0 + 0.01), (x + side * 0.066, y1, z1 - 0.01), 0, 0.006)
    B.box((x + side * 0.026, y0 - 0.002, z1 - 0.010), (x + side * 0.080, y1 + 0.002, z1 + 0.004), 0, 0.005)
    for i in range(int((y1 - y0) / 0.022)):
        B.box((x + side * 0.034, y0 + 0.012 + i * 0.022, z1 + 0.003), (x + side * 0.072, y0 + 0.022 + i * 0.022, z1 + 0.0055), 2, 0.001)
    for yv, s in ((y0 - 0.030, 1), (y1 + 0.030, -1)):
        B.rod((x + side * 0.050, yv, 0.0), (x + side * 0.050, yv, z0 + 0.03), 0.0075, None, 1, 12)
        B.rod((x + side * 0.050, yv, z0 + 0.03), (x + side * 0.050, yv + s * 0.032, z0 + 0.03), 0.010, None, 1, 12)
        B.rod((x + side * 0.050, yv, z0 + 0.03), (x + side * 0.050, yv, z0 + 0.085), 0.017, 0.014, 0, 16)
    return B.obj("radiator", [mm.gloss("#DAD6C8", 0.3), mm.gloss("#CFCABA", 0.3), mm.plastic("#1A1917", 0.6)], shade=True, sharp=35)


def digit(text, loc, size, rot, m):
    """One plain printed figure."""
    cu = bpy.data.curves.new("figure", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, size, "CENTER", "CENTER"
    cu.extrude = 0.00012
    o = g.link(bpy.data.objects.new("figure", cu))
    o.data.materials.append(m)
    o.matrix_world = rot
    o.location = loc
    return o


def key(B, c, ang, M, seed, m=0):
    """A door key lying or hanging in the plane of M (columns: along the blade, across, out): bow, collar, bits."""
    rs = np.random.RandomState(seed)
    f = lambda a, b, h=0.0: np.array(c) + M @ np.array((a, b, h))
    a = np.linspace(0, 2 * math.pi, 28, endpoint=False)
    ring = [[f(0.0115 * math.cos(t) * q, 0.0125 * math.sin(t) * q, h) for t in a] for q, h in ((1.0, -0.0010), (1.0, 0.0010), (0.40, 0.0010), (0.40, -0.0010))]
    B.loft([np.array(r) for r in ring + ring[:1]], m, (False, False))
    B.beam(f(0.011, 0, 0), f(0.0355, 0, 0), 0.0078, 0.0020, m, c=0.0004, up=M[:, 2])
    for i in range(6):
        h = rs.uniform(0.0008, 0.0032)
        B.beam(f(0.0160 + i * 0.0031, -0.0036 - h / 2, 0), f(0.0160 + i * 0.0031 + 0.0026, -0.0036 - h / 2, 0), h, 0.0019, m, c=0.0002, up=M[:, 2])


def key_rack(x, y, z, side=1.0):
    """Three hooks on a strip of wood; on each a key and a plain tag with a figure. The doors themselves have none."""
    B = Parts(67)
    B.box((x, y - 0.150, z - 0.026), (x + 0.012 * side, y + 0.150, z + 0.026), 0, 0.004)
    ink = mm.plastic("#14161C", 0.5)
    for i, t in enumerate("123"):
        yy = y - 0.095 + 0.095 * i
        for p, q in (((x + 0.012, yy, z - 0.004), (x + 0.026, yy, z - 0.010)), ((x + 0.026, yy, z - 0.010), (x + 0.031, yy, z + 0.002))):
            B.rod(p, q, 0.0014, None, 1, 8)
        sw = (0.16, -0.10, 0.05)[i]                                                          # each hangs at its own angle
        M = np.stack([np.array((0.10, math.sin(sw), -math.cos(sw))), np.array((0.0, math.cos(sw), math.sin(sw))), np.array((1.0, 0.0, 0.10))], 1)
        M = M / np.linalg.norm(M, axis=0)
        c = np.array((x + 0.0265, yy, z - 0.018))
        a = np.linspace(0, 2 * math.pi, 20)
        rr = np.array([c + np.array((0.002 * math.sin(q * 2), 0.0085 * math.cos(q), 0.0085 * math.sin(q) - 0.001)) for q in a])
        g.tube("split_ring", rr, 0.0007, mm.metal("#A9A9A6", 0.25), res=2)
        key(B, c + M @ np.array((0.015, 0.002, 0.003)), 0, M, 5 + i, 2)
        sw2 = sw + (0.42, -0.38, 0.40)[i]
        Mt = np.stack([np.array((0.12, math.sin(sw2), -math.cos(sw2))), np.array((0.0, math.cos(sw2), math.sin(sw2))), np.array((1.0, 0.0, 0.12))], 1)
        Mt = Mt / np.linalg.norm(Mt, axis=0)
        ct = c + Mt @ np.array((0.030, 0.0, 0.0065))
        B.boxes([ct], [(0.021, 0.0125, 0.0013)], 3 + i, c=0.0011, R=Mt)                          # the tag
        face = ct + Mt @ np.array((0.003, 0.0, 0.00150))
        R4 = np.eye(4)
        R4[:3, 0], R4[:3, 1], R4[:3, 2] = Mt[:, 1], -Mt[:, 0], Mt[:, 2]
        from mathutils import Matrix
        digit(t, face, 0.017, Matrix(R4.tolist()), ink)
    B.obj("key_rack", [mm.varnished("#7A5A3C", 0.35, (4.0, 30.0, 60.0)), mm.metal("#B59A5C", 0.25), mm.metal("#B9AE8C", 0.24), mm.plastic("#D9D4C6", 0.4), mm.plastic("#C9CFD2", 0.4), mm.plastic("#D8CFC4", 0.4)],
          shade=True, sharp=32)


def envelope(B, c, size, yaw, tilt=0.0, m=0, window=True, bow=0.0, axis=0):
    """One letter: paper with a soft belly, a blank window, a flap line. c: middle of its underside."""
    L, Wd = size
    n = (9, 5)
    X, Y = np.meshgrid(np.linspace(-L / 2, L / 2, n[0]), np.linspace(-Wd / 2, Wd / 2, n[1]), indexing="ij")
    belly = (1 - (2 * X / L) ** 4) * (1 - (2 * Y / Wd) ** 4)
    Zb = bow * ((2 * X / L) ** 2)
    cy, sy, ct, st = math.cos(yaw), math.sin(yaw), math.cos(tilt), math.sin(tilt)
    M = np.array(((cy, -sy, 0), (sy, cy, 0), (0, 0, 1.0))) @ np.array(((1, 0, 0), (0, ct, -st), (0, st, ct)))
    for top, sgn in ((1, 1), (0, -1)):
        Z = Zb + (0.0010 + 0.0016 * belly if top else 0.0) + 0.0004
        V = np.stack([X, Y, Z], -1).reshape(-1, 3) @ M.T + np.array(c)
        Q = g.grid_quads(*n)
        B.sheet(V, Q if top else Q[:, ::-1], m)
    e = lambda x, y, z: M @ np.array((x, y, z)) + np.array(c)
    for (xa, ya), (xb, yb) in (((-L / 2, -Wd / 2), (L / 2, -Wd / 2)), ((L / 2, -Wd / 2), (L / 2, Wd / 2)), ((L / 2, Wd / 2), (-L / 2, Wd / 2)), ((-L / 2, Wd / 2), (-L / 2, -Wd / 2))):
        za, zb = bow * (2 * xa / L) ** 2, bow * (2 * xb / L) ** 2
        B.sheet([e(xa, ya, za), e(xb, yb, zb), e(xb, yb, zb + 0.0014), e(xa, ya, za + 0.0014)], [(0, 1, 2, 3)], m)
    if window:
        B.boxes([e(-L * 0.18, -Wd * 0.10, 0.0031 + 0.0002)], [(0.045, 0.0165, 0.00015)], m + 3, c=0.0001, R=M)


def post(x, y, z):
    """What has come for people who live here and people who no longer do: nothing written that can be read."""
    B = Parts(68)
    rs = np.random.RandomState(4)
    zz = z
    for i, (L, Wd, k) in enumerate(((0.324, 0.225, 1), (0.220, 0.110, 0), (0.229, 0.162, 0), (0.220, 0.110, 0), (0.220, 0.110, 2), (0.162, 0.114, 0), (0.220, 0.110, 1))):
        envelope(B, (x + rs.normal(0, 0.007), y + rs.normal(0, 0.014), zz), (L if i else 0.24, Wd if i else 0.165), math.pi / 2 + rs.normal(0, 0.12), 0.0, k, i not in (0, 5), 0.0015 * i)
        zz += 0.0034
    # three stood against the wall behind
    for i, (L, k, yy, lean) in enumerate(((0.220, 0, -0.03, 1.22), (0.220, 2, 0.06, 1.15), (0.162, 1, -0.10, 1.10))):
        Wd = 0.110
        envelope(B, (0.030 + 0.012 * i + Wd / 2 * math.cos(lean), y + 0.27 + yy, z + Wd / 2 * math.sin(lean)), (L, Wd), math.pi / 2, -lean + math.pi, k, i == 1, 0.002)
    B.obj("post", [mm.paper("#E4E0D4"), mm.paper("#B79A72"), mm.paper("#D3DAD6"), mm.plastic("#AEB4B2", 0.15), mm.plastic("#9C8A6B", 0.15), mm.plastic("#AEB4B2", 0.15)], shade=True, sharp=50)


def shelf(y0, y1, z, d=0.165):
    B = Parts(69)
    B.box((0.0, y0, z - 0.018), (d, y1, z), 0, 0.0016)
    for y in (y0 + 0.13, y1 - 0.13):
        B.box((0.0, y - 0.010, z - 0.13), (0.004, y + 0.010, z - 0.018), 1, 0.001)
        B.box((0.0, y - 0.010, z - 0.022), (d - 0.03, y + 0.010, z - 0.018), 1, 0.001)
        B.beam((0.004, y, z - 0.115), (d - 0.045, y, z - 0.021), 0.004, 0.014, 1, c=0.001, up=(0, 1, 0))
    return B.obj("shelf", [mm.laminate("#B9B2A2", (38.0, 1.6, 38.0), 0.34), mm.gloss("#D5D0C0", 0.3)])


def dish(x, y, z):
    """A saucer with coins and a spare fuse: what every hall shelf has."""
    o = g.lathe("dish", [(0.001, 0.004), (0.036, 0.004), (0.052, 0.012), (0.066, 0.021), (0.068, 0.0225), (0.067, 0.0240), (0.050, 0.0160), (0.034, 0.0080), (0.001, 0.0078)], mm.plastic("#C9CFCB", 0.16), 56, (x, y, z), sharp=60)
    B = Parts(70)
    rs = np.random.RandomState(3)
    for i in range(7):
        a, r = rs.uniform(0, 6.28), rs.uniform(0.0, 0.028)
        p = np.array((x + r * math.cos(a), y + r * math.sin(a), z + 0.0082 + i * 0.0007))
        t = np.array((rs.normal(0, 0.10), rs.normal(0, 0.10), 1.0))
        B.rod(p, p + t / np.linalg.norm(t) * 0.0017, rs.choice((0.0101, 0.0130, 0.0123)), None, i % 2, 26)
    B.obj("coins", [mm.metal("#8A5636", 0.32), mm.metal("#B4B3AE", 0.30)], shade=True, sharp=35)
    return o


def mat_coir(x0, x1, y0, y1):
    """A coir mat, trodden flat in its middle."""
    B = Parts(71)
    B.box((x0, y0, 0.0005), (x1, y1, 0.010), 0, 0.002)
    B.obj("mat_base", mm.plastic("#1C1813", 0.8))
    rs = np.random.RandomState(5)
    n = 42000
    P = np.stack([rs.uniform(x0 + 0.004, x1 - 0.004, n), rs.uniform(y0 + 0.004, y1 - 0.004, n)], 1)
    w = np.exp(-(((P[:, 0] - (x0 + x1) / 2) / 0.24) ** 2 + ((P[:, 1] - (y0 + y1) / 2) / 0.16) ** 2))
    h = rs.uniform(0.009, 0.013, n) * (1 - 0.45 * w)
    a = rs.uniform(0, 2 * math.pi, n)
    k = rs.uniform(0.1, 0.7, n) * (1 + w)
    V = np.zeros((n, 3, 3))
    for i, t in enumerate((0.0, 0.55, 1.0)):
        V[:, i, 0], V[:, i, 1] = P[:, 0] + np.cos(a) * h * k * t ** 1.6, P[:, 1] + np.sin(a) * h * k * t ** 1.6
        V[:, i, 2] = 0.008 + h * t * (1 - 0.15 * k)
    from drive_night_nodes import Mat, lin
    T = Mat("coir")
    tone = T.attr("tone")
    T.set(color=T.stops(tone, (0.0, lin("#3A2A1A")), (0.5, lin("#6F5434")), (1.0, lin("#97774D"))), rough=0.9)
    COIR["P"] = V
    COIR["obj"] = g.hair("mat", np.full(n, 3), V.reshape(-1, 3), np.tile((0.00055, 0.0005, 0.0003), n), T.m, rs.uniform(0, 1, n))


def small(B):
    """Switch, thermostat, smoke alarm, switched sockets, the cable clipped along the skirting."""
    w = W
    B.box((w - 0.010, 1.20, 1.06), (w, 1.286, 1.146), 0, 0.003)                                # the switch by the front room's door
    B.box((w - 0.0145, 1.231, 1.090), (w - 0.009, 1.255, 1.116), 0, 0.002)
    B.box((0.0, 0.62, 1.28), (0.026, 0.705, 1.365), 0, 0.010)                                   # thermostat
    B.rod((0.026, 0.6625, 1.3225), (0.036, 0.6625, 1.3225), 0.026, 0.024, 0, 30)
    B.box((0.0, 2.14, 0.25), (0.009, 2.286, 0.336), 0, 0.003)                                   # a double socket
    for y in (2.175, 2.25):
        for dy, dz, a, b in ((0.0, 0.018, 0.0016, 0.004), (-0.011, -0.006, 0.0032, 0.0016), (0.011, -0.006, 0.0032, 0.0016)):
            B.box((0.0085, y + dy - a, 0.285 + dz - b), (0.0094, y + dy + a, 0.285 + dz + b), 1, 0.0002)
        B.box((0.0085, y + (0.0155 if y < 2.2 else -0.0155) - 0.0052, 0.3095), (0.0128, y + (0.0155 if y < 2.2 else -0.0155) + 0.0052, 0.3275), 0, 0.0012)     # each has its rocker switch, as they do here
    B.rod((0.52, 4.35, H - 0.034), (0.52, 4.35, H), 0.052, 0.056, 0, 36)                          # smoke alarm
    B.rod((0.52, 4.35, H - 0.040), (0.52, 4.35, H - 0.034), 0.030, 0.034, 0, 30)


def ceiling_light(x, y, z, rgb=(0.86, 1.0, 0.80), strength=9.0):
    """The one cheap light: an opal drum on a white ring, screwed to the ceiling a little off true."""
    B = Parts(72)
    B.rod((x, y, z - 0.020), (x + 0.0012, y, z), 0.118, 0.118, 0, 48)
    B.obj("light_ring", mm.plastic("#D9D6CC", 0.35), shade=True, sharp=35)
    a = np.linspace(0, math.pi / 2, 12)
    o = g.lathe("light_shade", [(0.001 + 0.112 * math.sin(t) ** 0.72, -0.020 - 0.072 * math.cos(t) ** 0.8) for t in a], mm.opal(rgb, strength), 60, (x, y, z), sharp=80)
    return o
