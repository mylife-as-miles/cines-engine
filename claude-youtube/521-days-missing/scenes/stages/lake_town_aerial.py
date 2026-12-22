"""lake_town from the air at first light: the town's blocks running west to the foot of the range and the canyon mouth, and
a small plain grey quadcopter crossing between the camera and the roofs with one small cold strobe lit. The river comes
out of the canyon and runs down a green strip through the town, the dawn sky lying in it. No readable person, sign, number or mark anywhere; the quadcopter is generic (no maker, no logo).

Everything repeated is an instance: nine house designs, five trees, four cars. Lots, drives, fences, sheds, a school and a
park break the grid the way a real small town does.
"""
import math

import bpy
import numpy as np

import setkit as sk
import lake_town_geo as g
import lake_town_mats as mt
import lake_town_set as st
from lake_town_geo import Buf

M = mt.M
EYE = (141.0, -34.0, 58.0)
AZ, PITCH, LENS = 273.0, -6.5, 28
_a, _p = math.radians(AZ), math.radians(PITCH)
FWD = np.array((math.sin(_a) * math.cos(_p), math.cos(_a) * math.cos(_p), math.sin(_p)))
RIGHT = np.array((math.cos(_a), -math.sin(_a), 0.0))
UP = np.cross(RIGHT, FWD)
CAMERA = dict(loc=EYE, aim=tuple(np.array(EYE) + FWD * 50), lens=LENS, focus=None, fstop=8.0, clip_end=30000.0, shift_y=0.0)

DRONE = dict(px=(590, 455), dist=4.4, heading=205.0, bank=7.0, pitch=-9.0)
I0, I1, J0, J1 = -7, 1, -7, 7
ROW = -2                                  # the row of blocks the river has to itself
BRIDGES = (-1, -4)                        # the streets that cross it
R_HALF, R_Z = 12.5, -2.0                  # the river's half width and its level, in town


def seen(x, y, pad=40.0):
    dx, dy = x - EYE[0], y - EYE[1]
    f = dx * FWD[0] + dy * FWD[1]
    r = dx * RIGHT[0] + dy * RIGHT[1]
    return f > -20 and abs(r) < f * 0.68 + pad


def river_y(x):
    """The river's centre line: down the green row in slow bends, up to the canyon mouth at its west end."""
    x = np.asarray(x, float)
    y = -135.0 + 13.0 * np.sin(x / 92.0 + 0.5) + 5.0 * np.sin(x / 37.0 + 1.0)
    k = st.smooth((-x - 690.0) / 230.0)
    return y * (1 - k) + st.canyon_y(x) * k


def river():
    """The river: its bed and banks as one ground strip, the water as a ribbon (UV: metres along, -1..1 across), a
    footpath, and beyond the last blocks a bright thread laid on the canyon's floor."""
    rng = bpy.data.objects.get("range")
    bpy.context.view_layer.update()

    def floor(x, y):
        hit, p, _, _ = rng.ray_cast((x, y, 3000.0), (0, 0, -1)) if rng else (False, None, None, None)
        return p[2] if hit else -0.35
    xs = np.r_[np.arange(215.0, -300.0, -2.5), np.arange(-300.0, -820.0, -4.0), np.arange(-820.0, -2400.0, -12.0)]
    ys = river_y(xs)
    C = np.stack([xs, ys], 1)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    w = R_HALF * (1.0 + 0.16 * np.sin(xs / 61.0) + 0.10 * np.sin(xs / 23.0 + 2.0)) * np.where(xs < -760, 0.85, 1.0)
    z = np.full(len(xs), R_Z)
    for k, x in enumerate(xs):
        if x < -760:
            up = min(1.0, (-760 - x) / 70.0)
            f = max(floor(*(C[k] + N[k] * a))for a in (-9.0, 0.0, 9.0)) + 0.6
            z[k] = R_Z * (1 - up) + max(f, z[k - 1] if up >= 1 else -9) * up
    ac = np.linspace(-1, 1, 15)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    V = [(C[k, 0] + N[k, 0] * a * w[k], C[k, 1] + N[k, 1] * a * w[k], z[k]) for k in range(len(xs)) for a in ac]
    UV = [(s[k], a) for k in range(len(xs)) for a in ac]
    n = len(ac)
    F = [(k * n + j, k * n + j + 1, (k + 1) * n + j + 1, (k + 1) * n + j) for k in range(len(xs) - 1) for j in range(n - 1)]
    a, b, c = (np.array(V[i]) for i in F[0][:3])
    if np.cross(b - a, c - a)[2] < 0:
        F = [f[::-1] for f in F]
    g.obj("river", g.fast_mesh("river", V, F, M["river"], uv=UV, smooth=True))

    def ground(X, Y):
        yr, slope = river_y(X), (river_y(X + 1.0) - river_y(X - 1.0)) / 2
        d = np.abs(Y - yr) / np.sqrt(1 + slope ** 2)
        wd = np.interp(X, xs[::-1], w[::-1])
        rough = 1.3 * np.sin(X / 6.1 + 2 * np.sin(Y / 9.0)) + 0.8 * np.sin(X / 2.7 + Y / 3.3)
        t = st.smooth((d - wd * 0.90 + rough * 0.55) / 8.5)
        lift = np.interp(X, (-830.0, -760.0), (1.6, 0.0))              # the bed climbs to meet the canyon's floor
        return -0.172 * t + (-3.2 + lift) * (1 - t) + 0.10 * np.sin(X / 7.0) * np.sin(Y / 5.0) * t * (1 - t)
    g.grid("river_land", -836.0, 220.0, -200.0, 10.0, 1.6, ground, M["bank"])


def quadcopter():
    """A small camera drone: a smooth shell, four folding arms with motors, blurred propellers, legs, a gimbal and its lens.
    Built facing +x, 0.36 m from motor to motor across."""
    e = bpy.data.objects.new("quad", None)
    g.put(e)
    parts = []
    # shell: a lofted pebble
    n, k = 28, 18
    V = []
    for i in range(k + 1):
        t = i / k
        x = -0.105 + 0.215 * t
        q = math.sin(math.pi * min(1, max(0, t)) ** 0.85) ** 0.42 if 0 < t < 1 else 0.02
        w, h = 0.046 * q, 0.029 * q * (1.0 - 0.18 * t)
        for j in range(n):
            a = 2 * math.pi * j / n
            c, s = math.cos(a), math.sin(a)
            sx = math.copysign(abs(c) ** 0.62, c)
            sz = math.copysign(abs(s) ** 0.62, s)
            V.append((x, w * sx, 0.004 + h * sz * (1.0 if s > 0 else 0.78)))
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)]
    parts.append(g.obj("quad_shell", g.fast_mesh("quad_shell", V, F, M["shell"], tone=np.full(len(V), 0.5), smooth=True)))
    b, d = Buf(1), Buf(2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            r0 = np.array((sx * 0.060, sy * 0.034, 0.004))
            r1 = np.array((sx * 0.125 + (0.012 if sx > 0 else 0), sy * 0.165, 0.018 if sx < 0 else 0.004))
            b.cyl(r0, r0 + (r1 - r0) * 0.5, 0.0135, 0.0105, n=16)
            b.cyl(r0 + (r1 - r0) * 0.5, r1, 0.0105, 0.0090, n=16)
            d.cyl(r1 + (0, 0, -0.012), r1 + (0, 0, 0.022), 0.0150, 0.0145, n=24)
            d.cyl(r1 + (0, 0, 0.022), r1 + (0, 0, 0.030), 0.0060, 0.0045, n=16)
            b.cyl(r1 + (0, 0, -0.010), r1 + np.array((sx * 0.004, sy * 0.004, -0.062)), 0.0070, 0.0050, n=12)
            pv = [(0.0, 0.0, 0.0)]
            m = 72
            pr = bpy.data.meshes.new("prop")
            ring = [(0.112 * math.cos(2 * math.pi * i / m), 0.112 * math.sin(2 * math.pi * i / m), 0.0) for i in range(m)]
            pr.from_pydata(pv + ring, [], [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)])
            pr.materials.append(M["prop"])
            o = g.obj(f"quad_prop{sx}{sy}", pr)
            o.location = r1 + (0, 0, 0.027)
            o.rotation_euler = (0.02 * sy, 0.02 * sx, sx * 0.7 + sy * 0.4)
            o.visible_shadow = False
            parts.append(o)
    parts.append(b.obj("quad_arms", M["shell"], smooth=True))
    # battery hatch line, side vents, the forward sensors, the gimbal
    d.box((-0.090, -0.026, 0.030), (0.010, 0.026, 0.0335))
    for sy in (-1, 1):
        for i in range(4):
            d.box((-0.030 + i * 0.012, sy * 0.0445 - 0.002, 0.000), (-0.024 + i * 0.012, sy * 0.0445 + 0.002, 0.014))
        d.cyl((0.098, sy * 0.020, 0.012), (0.112, sy * 0.021, 0.012), 0.0062, n=20)
    d.cyl((0.072, 0.0, -0.022), (0.072, 0.0, -0.040), 0.016, 0.012, n=20)
    d.box((0.060, -0.026, -0.060), (0.080, -0.020, -0.030))
    parts.append(d.obj("quad_dark", M["shell_dark"], bevel=0.0012))
    c = Buf(3)
    c.box((0.058, -0.019, -0.068), (0.098, 0.019, -0.036), tone=0.5)
    parts.append(c.obj("quad_camera", M["shell"], bevel=0.007, segs=4))
    c = Buf(4)
    c.cyl((0.096, 0.0, -0.052), (0.106, 0.0, -0.052), 0.0125, n=28)
    parts.append(c.obj("quad_lens", M["glass"], bevel=0.002, smooth=True))
    # the strobe: under the tail
    s = sk.sphere("quad_strobe", 0.0055, (-0.103, 0.0, -0.002), M["strobe"], segs=20)
    s.visible_shadow = False
    parts.append(s)
    parts.append(g.light("quad_strobe_light", "POINT", (-0.125, 0.0, 0.002), 0.35, (0.86, 0.93, 1.0), "strobe", size=0.006))
    parts.append(g.halo("quad_strobe_halo", (-0.106, 0.0, -0.002), 0.055, M["halo_strobe"]))
    for p in parts:
        p.parent = e
    f = LENS / 36 * 1920
    x, y = DRONE["px"]
    d_ = FWD * f + RIGHT * (x - 960) + UP * (540 - y)
    pos = np.array(EYE) + d_ / np.linalg.norm(d_) * DRONE["dist"]
    e.location = pos
    e.rotation_mode = "ZYX"
    e.rotation_euler = (math.radians(DRONE["bank"]), math.radians(-DRONE["pitch"]), math.radians(90 - DRONE["heading"]))
    print("LAKE_TOWN quadcopter at", np.round(pos, 1), flush=True)
    return e


def lot_plates(L):
    """One lawn per lot, a little uneven at its edges, each its own tone (mown, dry, patchy)."""
    V, F, T = [], [], []
    for (x0, x1, y0, y1, t) in L:
        b = len(V)
        V += [(x0, y0, 0.010), (x1, y0, 0.010), (x1, y1, 0.010), (x0, y1, 0.010)]
        F.append((b, b + 1, b + 2, b + 3))
        T += [t] * 4
    return g.obj("lots", g.fast_mesh("lots", V, F, M["lawn_far"], tone=T))


def build(cars):
    rs = np.random.RandomState(2026)
    with g.into("aerial"):
        st.build_streets(I0, I1, J0, J1, river=ROW, bridges=BRIDGES)
        river()
        # the valley floor past the blocks
        Q = ((-1000, 900, -6500, -199.5), (-1000, 900, 9.5, 6500), (219.5, 900, -199.5, 9.5), (-1000, -835.5, -199.5, 9.5))
        g.obj("valley", g.fast_mesh("valley", [p for a, b, c, d in Q for p in ((a, c, -0.172), (b, c, -0.172), (b, d, -0.172), (a, d, -0.172))],
                                    [tuple(4 * k + i for i in range(4)) for k in range(4)], M["field"]))
        # the two bridges: a concrete deck on two piers, plain parapets
        b = Buf(75)
        for i in BRIDGES:
            x, ya, yb = st.SX + i * st.BX, st.SY + ROW * st.BY + st.HW - 1, st.SY + (ROW + 1) * st.BY - st.HW + 1
            yr = float(river_y(x))
            b.box((x - st.HW - 1.9, yr - 24, -0.75), (x + st.HW + 1.9, yr + 24, -0.17))
            for sx in (-1, 1):
                b.box((x + sx * (st.HW + 1.7) - 0.14, yr - 24, -0.2), (x + sx * (st.HW + 1.7) + 0.14, yr + 24, 0.92))
                b.box((x + sx * (st.HW + 0.75) - 0.75, ya, -0.17), (x + sx * (st.HW + 0.75) + 0.75, yb, -0.02))
            for q in (-7.5, 7.5):
                b.box((x - st.HW - 1.2, yr + q - 0.5, -4.0), (x + st.HW + 1.2, yr + q + 0.5, -0.7))
        b.obj("bridges", M["kerb"], bevel=0.03)
        D = {k: st.cottage(k) for k in range(9)}
        T, S = st.tree_kit()
        pool = []
        old = g.GROUP[0]
        kinds = (("sedan", "car_paint_c"), ("suv", "car_paint_b"), ("hatch", "car_paint_d"), ("sedan", "car_paint_d"), ("suv", "car_paint_a"))
    hold = {}
    for k, (kind, paint) in enumerate(kinds):                      # the cars live in collections of their own, instanced
        with g.into(f"aerial_car{k}"):
            cars.vehicle(f"acar{k}", kind, M[paint])
        c = bpy.data.collections[f"aerial_car{k}"]
        bpy.context.scene.collection.children.unlink(c)
        hold[k] = c
    with g.into("aerial"):
        pave, fence, shed, lots = Buf(71), Buf(72), Buf(73), []
        n_h = n_t = n_c = 0

        def car(x, y, hd):
            nonlocal n_c
            e = bpy.data.objects.new(f"acar_i{n_c}", None)
            e.instance_type, e.instance_collection = "COLLECTION", hold[rs.randint(len(hold))]
            g.put(e)
            e.location, e.rotation_euler = (x, y, -0.02), (0, 0, math.radians(hd))
            n_c += 1

        def tree(x, y, big=1.0, conifer=0.24):
            nonlocal n_t
            if not seen(x, y, 25):
                return
            s = big * rs.uniform(0.62, 1.18)
            if rs.uniform() < conifer:
                st.plant(f"at{n_t}", S[rs.randint(2)], x, y, s, rs.uniform(0, 6.28))
            else:
                st.plant(f"at{n_t}", T[rs.randint(3)], x, y, s, rs.uniform(0, 6.28))
            n_t += 1

        for i in range(I0, I1 + 1):
            for j in range(J0, J1 + 1):
                bx0, bx1 = st.SX + st.HW + i * st.BX, st.SX + (i + 1) * st.BX - st.HW
                by0, by1 = st.SY + st.HW + j * st.BY, st.SY + (j + 1) * st.BY - st.HW
                if j == ROW:                                       # the river's strip: trees along both banks, open lawns
                    for _ in range(30):
                        x, sg = rs.uniform(bx0 - 4, bx1 + 4), rs.choice([-1, 1])
                        y = float(river_y(x)) + sg * (R_HALF + 7.0 + rs.exponential(7.0))
                        if by0 + 1 < y < by1 - 1:
                            tree(x, y, 0.80, 0.12)
                    continue
                if not any(seen(a, b, 30) for a in (bx0, bx1) for b in (by0, by1)):
                    continue
                if (i, j) == (-2, 1):                              # a school: long low wings, a yard, a car park
                    b = Buf(91)
                    b.box((bx0 + 10, by0 + 14, 0), (bx0 + 74, by0 + 28, 4.6), 0, tone=0.5)
                    b.box((bx0 + 12, by0 + 28, 0), (bx0 + 28, by0 + 58, 4.2), 0, tone=0.5)
                    b.box((bx0 + 40, by0 + 28, 0), (bx0 + 66, by0 + 50, 7.4), 0, tone=0.5)
                    for q in ((10, 14, 74, 28, 4.6), (12, 28, 28, 58, 4.2), (40, 28, 66, 50, 7.4)):
                        b.box((bx0 + q[0] - 0.2, by0 + q[1] - 0.2, q[4]), (bx0 + q[2] + 0.2, by0 + q[1] + 0.2, q[4] + 0.5), 0)
                        b.box((bx0 + q[0] - 0.2, by0 + q[3] - 0.2, q[4]), (bx0 + q[2] + 0.2, by0 + q[3] + 0.2, q[4] + 0.5), 0)
                        b.box((bx0 + q[0] - 0.2, by0 + q[1], q[4]), (bx0 + q[0] + 0.2, by0 + q[3], q[4] + 0.5), 0)
                        b.box((bx0 + q[2] - 0.2, by0 + q[1], q[4]), (bx0 + q[2] + 0.2, by0 + q[3], q[4] + 0.5), 0)
                        b.box((bx0 + q[0] + 0.2, by0 + q[1] + 0.2, q[4]), (bx0 + q[2] - 0.2, by0 + q[3] - 0.2, q[4] + 0.12), 1, tone=0.6)
                        for _ in range(5):
                            ux, uy = rs.uniform(q[0] + 2, q[2] - 4), rs.uniform(q[1] + 2, q[3] - 3)
                            b.box((bx0 + ux, by0 + uy, q[4]), (bx0 + ux + rs.uniform(1, 2.6), by0 + uy + rs.uniform(1, 2), q[4] + rs.uniform(0.9, 1.6)), 2)
                    for x in np.arange(12.5, 72, 3.2):
                        b.box((bx0 + x, by0 + 13.95, 1.0), (bx0 + x + 2.2, by0 + 14.02, 3.2), 3, tone=0.5)
                    b.obj("school", [M["nbrick"], M["nroof3"], M["galv"], M["glass"]])
                    g.obj("school_lot", g.fast_mesh("school_lot", [(bx0 + 76, by0 + 4, 0.014), (bx1 - 3, by0 + 4, 0.014), (bx1 - 3, by1 - 6, 0.014), (bx0 + 76, by1 - 6, 0.014)], [(0, 1, 2, 3)],
                                                       M["asphalt_far"], uv=[(0, 0), (18, 0), (18, 60), (0, 60)]))
                    lots.append((bx0 + 3.2, bx0 + 75, by0 + 3.2, by1 - 3.2, 0.9))
                    for _ in range(16):
                        tree(rs.uniform(bx0 + 4, bx0 + 74), rs.choice([by0 + 5.5, by1 - 6]) + rs.normal(0, 1.2), 1.0)
                    for q in range(6):
                        car(bx0 + 80 + (q % 2) * 7, by0 + 12 + q * 6.1, 90 * (q % 2) * 2 + 0)
                    continue
                if (i, j) in ((-4, 0), (-3, -4)):                  # a park
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.97))
                    for _ in range(34):
                        tree(rs.uniform(bx0 + 5, bx1 - 5), rs.uniform(by0 + 5, by1 - 5), 1.1, 0.35)
                    continue
                nl = 5
                w = (bx1 - bx0 - 6) / nl
                for row in (0, 1):
                    for q in range(nl):
                        cx = bx0 + 3 + w * (q + 0.5) + rs.normal(0, 0.5)
                        if not seen(cx, (by0 + by1) / 2, 45):
                            continue
                        y_ = by0 + rs.uniform(11.5, 15.0) if row == 0 else by1 - rs.uniform(11.5, 15.0)
                        t = float(np.clip(rs.beta(2.0, 1.6), 0, 1))
                        xa, xb = bx0 + 3 + w * q + 0.06, bx0 + 3 + w * (q + 1) - 0.06
                        ym = (by0 + by1) / 2
                        lots.append((xa, xb, by0 + 3.05, ym, t) if row == 0 else (xa, xb, ym, by1 - 3.05, t))
                        lots.append((xa, xb, by0 + 0.2, by0 + 1.5, rs.uniform()) if row == 0 else (xa, xb, by1 - 1.5, by1 - 0.2, rs.uniform()))
                        if rs.uniform() < 0.03:
                            continue                               # an empty lot
                        k = rs.randint(9)
                        d = D[k]
                        if d["w"] + d["gw"] > w - 0.8:
                            k = (4, 6, 1, 3, 8)[rs.randint(5)]
                            d = D[k]
                        mir = -1 if rs.uniform() < 0.5 else 1
                        rot = 0.0 if row == 0 else math.pi
                        off = -(d["side"] * d["gw"] / 2) * mir * (1 if row == 0 else -1)
                        ob = g.instance(f"ah{n_h}", d["mesh"], (cx + off, y_, 0.0), rot_z=rot, scale=(mir, 1, rs.uniform(0.96, 1.06)))
                        n_h += 1
                        sg = 1 if row == 0 else -1

                        def W(px, py):
                            return cx + off + px * mir * sg, y_ + py * sg
                        # drive to the kerb, front walk
                        kerb = by0 if row == 0 else by1
                        if d["side"]:
                            a, b = (d["x1"] + 0.7, d["x1"] + d["gw"] - 0.7) if d["side"] > 0 else (d["x0"] - d["gw"] + 0.7, d["x0"] - 0.7)
                        else:
                            a, b = d["x1"] + 0.6, d["x1"] + 3.4
                        pa, pb = W(a, 0.8), W(b, 0.8)
                        x_a, x_b = sorted((pa[0], pb[0]))
                        if d["side"] or x_b < xb:
                            y_far = pa[1] + (0 if d["side"] else 7.0 * sg)
                            m = 6
                            for z in range(m):
                                ya, yb = y_far + (kerb - y_far) * z / m, y_far + (kerb - y_far) * (z + 1) / m
                                pave.box((x_a, min(ya, yb) + 0.012, -0.05), (x_b, max(ya, yb) - 0.012, 0.022))
                            if rs.uniform() < 0.55 and seen((x_a + x_b) / 2, y_far, 0) and math.hypot(cx - EYE[0], y_ - EYE[1]) < 520:
                                car((x_a + x_b) / 2 + rs.normal(0, 0.15) + (0.7 if x_b - x_a > 4 else 0), y_far - sg * rs.uniform(3.2, 4.4), 90 + rs.normal(0, 1.2) + (180 if rs.uniform() < 0.5 else 0))
                        lx = W(d["lamp"][0] - 0.78, 0)[0]
                        for z in range(5):
                            ya, yb = y_ - 2.4 * sg + (kerb + 1.6 * sg - y_ + 2.4 * sg) * z / 5, y_ - 2.4 * sg + (kerb + 1.6 * sg - y_ + 2.4 * sg) * (z + 1) / 5
                            pave.box((lx - 0.55, min(ya, yb) + 0.012, -0.05), (lx + 0.55, max(ya, yb) - 0.012, 0.020))
                        # back yard: a fence, a shed, a patio
                        if rs.uniform() < 0.8:
                            yb0 = y_ + (d["d"] - 1.5) * sg
                            for xf in (xa, xb):
                                fence.box((xf - 0.03, min(yb0, ym), 0), (xf + 0.03, max(yb0, ym), 1.75))
                            fence.box((xa, ym - 0.03, 0), (xb, ym + 0.03, 1.75))
                        if rs.uniform() < 0.55:
                            sx_, sy_ = rs.uniform(xa + 2, xb - 4), ym - sg * rs.uniform(2.8, 4.0)
                            sw, sd = rs.uniform(2.2, 3.4), 2.4
                            shed.box((sx_, sy_ - sd / 2, 0), (sx_ + sw, sy_ + sd / 2, 2.1), 0)
                            for q_ in (-1, 1):
                                P = [(sx_ - 0.15, sy_ + q_ * (sd / 2 + 0.18), 2.02), (sx_ + sw + 0.15, sy_ + q_ * (sd / 2 + 0.18), 2.02), (sx_ + sw + 0.15, sy_, 2.85), (sx_ - 0.15, sy_, 2.85)]
                                shed.add(P + [(u, v, z + 0.07) for u, v, z in P], g._BOX_F, 1)
                            shed.add([(sx_, sy_ - sd / 2, 2.1), (sx_, sy_ + sd / 2, 2.1), (sx_, sy_, 2.8)], [(0, 1, 2)], 0)
                            shed.add([(sx_ + sw, sy_ - sd / 2, 2.1), (sx_ + sw, sy_ + sd / 2, 2.1), (sx_ + sw, sy_, 2.8)], [(0, 1, 2)], 0)
                        yb0 = y_ + (d["d"] + 1.6) * sg
                        pave.box((cx - 2.2, yb0 - 1.6, -0.03), (cx + 1.8, yb0 + 1.6, 0.024))
                        # trees: strip, front yard, back yard
                        if rs.uniform() < 0.62:
                            tree(xa + rs.uniform(2, w - 2), (by0 + 0.8) if row == 0 else (by1 - 0.8), 0.95, 0.04)
                        if rs.uniform() < 0.35:
                            tree(xa + rs.uniform(1.5, w - 1.5), kerb + sg * rs.uniform(5, 7.5), 0.85, 0.45)
                        for _ in range(rs.randint(1, 4)):
                            tree(xa + rs.uniform(1.0, w - 1.0), ym - sg * rs.uniform(1.0, 9.0), 1.05, 0.28)
                # the odd car at the kerb
                for _ in range(rs.randint(1, 4)):
                    x, y = rs.uniform(bx0 + 8, bx1 - 8), by0 - 1.25
                    if seen(x, y, 0) and math.hypot(x - EYE[0], y - EYE[1]) < 420:
                        car(x, y, 180 + rs.normal(0, 0.8))
        # beyond the last blocks: windbreaks and scattered trees up to the foot of the range
        for _ in range(520):
            x, y = rs.uniform(-980, st.SX + I0 * st.BX - 6), rs.uniform(-760, 700)
            if abs(y - float(river_y(x))) < 26:
                continue
            tree(x, y, 1.15, 0.4)
        pave.obj("aerial_paving", M["kerb"])
        fence.obj("aerial_fences", M["fence"])
        shed.obj("aerial_sheds", [M["fence"], M["nroof0"]])
        lot_plates(lots)
        # the street lamps still on: small cold points at the crossings
        b, lm = Buf(74), []
        for i in range(I0, I1 + 2):
            for j in range(J0, J1 + 2):
                x, y = st.SX + i * st.BX + 5.6, st.SY + j * st.BY + 5.6
                if not seen(x, y, 5) or math.hypot(x - EYE[0], y - EYE[1]) < 60:
                    continue
                b.cyl((x, y, 0), (x, y, 7.4), 0.09, 0.06, n=8)
                b.beam((x, y, 7.4), (x - 1.3, y - 1.3, 7.8), 0.07, 0.07)
                b.box((x - 1.75, y - 1.75, 7.74), (x - 1.2, y - 1.2, 7.86))
                s = sk.sphere(f"alamp{i}_{j}", 0.17, (x - 1.45, y - 1.45, 7.66), M["town_light"], segs=10)
                s.visible_shadow = s.visible_diffuse = False
        b.obj("aerial_lamps", M["galv"])
        quadcopter()
    print(f"LAKE_TOWN aerial: {n_h} houses, {n_t} trees, {n_c} cars", flush=True)
