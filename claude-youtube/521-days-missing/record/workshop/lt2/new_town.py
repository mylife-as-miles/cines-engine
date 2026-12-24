def _paints():
    """Materials only this view uses."""
    M["a_wall"] = wall_paint("aerial walls", 1.0, 0.0)
    M["a_roof"] = roof_shingle("aerial roofs", 7.31, 0.37)
    M["a_flat"] = mt.pbr("gravel roof", mt.lin("#A9A59C"), rough=(0.85, 0.95), nscale=0.35, cvar=0.16, bump=0.4, bscale=6.0)
    M["a_tan"] = mt.pbr("tan block", mt.lin("#B7A488"), rough=(0.7, 0.9), nscale=0.6, cvar=0.12)
    M["a_metal"] = mt.pbr("old metal roof", mt.lin("#8E9896"), rough=(0.38, 0.6), metal=0.35, nscale=0.4, cvar=0.18)
    M["a_barn"] = mt.pbr("barn boards", mt.lin("#7C4A3E"), rough=(0.75, 0.9), nscale=1.2, cvar=0.25)
    M["bell"] = mt.pbr("motor bell", (0.20, 0.205, 0.215), rough=(0.24, 0.36), metal=1.0, nscale=60.0, cvar=0.05)


SPECIAL = {(-2, 1): "school", (-4, 0): "park", (-3, -4): "park", (-3, -1): "shops", (-4, 3): "works", (-6, 1): "pasture",
           (-7, -1): "pasture", (-7, 3): "pasture", (-6, -5): "pasture", (-7, -6): "pasture", (-5, 6): "pasture", (-7, 6): "pasture"}


def _flat(b, x0, x1, y0, y1, h, wall=0, roof=1, vents=4, rs=None):
    """A low building with a flat gravelled roof behind a parapet, a few plain boxes on it."""
    b.box((x0, y0, -0.1), (x1, y1, h), wall, tone=0.5)
    for A, B in (((x0 - 0.15, y0 - 0.15), (x1 + 0.15, y0 + 0.2)), ((x0 - 0.15, y1 - 0.2), (x1 + 0.15, y1 + 0.15)), ((x0 - 0.15, y0), (x0 + 0.2, y1)), ((x1 - 0.2, y0), (x1 + 0.15, y1))):
        b.box((A[0], A[1], h - 0.05), (B[0], B[1], h + 0.6), wall, tone=0.5)
    b.box((x0 + 0.2, y0 + 0.2, h), (x1 - 0.2, y1 - 0.2, h + 0.10), roof, tone=0.6)
    for _ in range(vents):
        u, v = rs.uniform(x0 + 1.5, x1 - 3.5), rs.uniform(y0 + 1.5, y1 - 3)
        b.box((u, v, h), (u + rs.uniform(0.9, 2.4), v + rs.uniform(0.9, 1.9), h + rs.uniform(0.8, 1.5)), 2)


def _gabled(b, x0, x1, y0, y1, h, sl, wall=0, roof=1, ov=0.5):
    """A long building under a low gable, its ridge along x."""
    m, half = (y0 + y1) / 2, (y1 - y0) / 2
    b.box((x0, y0, -0.1), (x1, y1, h), wall, tone=0.5)
    zr = h + half * sl
    b.add([(x0, y0, h), (x0, y1, h), (x0, m, zr), (x1, y0, h), (x1, y1, h), (x1, m, zr)], [(0, 2, 1), (3, 4, 5)], wall, 0.5)
    for sg in (-1, 1):
        lo, z = m + sg * (half + ov), h - ov * sl + 0.05
        P = [(x0 - ov, lo, z), (x1 + ov, lo, z), (x1 + ov, m, zr + 0.05), (x0 - ov, m, zr + 0.05)]
        b.add(P + [(p, q, w + 0.14) for p, q, w in P], g._BOX_F, roof, 0.5)


def _rigid(ob):
    """Buildings are carried whole by bend(): their origin goes to their middle."""
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    c = (co.min(0) + co.max(0)) / 2
    co[:, :2] -= c[:2]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    ob.location = (float(c[0]), float(c[1]), 0.0)
    return ob


def build(cars):
    rs = np.random.RandomState(2026)
    _paints()
    with g.into("aerial"):
        st.build_streets(I0, I1, J0, J1, river=ROW, bridges=BRIDGES, far_step=8.0)
        river()
        # the valley floor past the blocks (its edges cut fine where they meet the town, so that bend() keeps them shut)
        for k, (a, b, c, d) in enumerate(((-1000, 900, -6500, -199.5), (-1000, 900, 9.5, 6500), (219.5, 900, -199.5, 9.5), (-1000, -835.5, -199.5, 9.5))):
            xs = np.unique(np.r_[a, np.arange(-840.0, 460.0, 8.0)[(np.arange(-840.0, 460.0, 8.0) > a) & (np.arange(-840.0, 460.0, 8.0) < b)], b])
            ys = np.unique(np.r_[c, np.arange(-600.0, 640.0, 8.0)[(np.arange(-600.0, 640.0, 8.0) > c) & (np.arange(-600.0, 640.0, 8.0) < d)], d])
            X, Y = np.meshgrid(xs, ys)
            n = len(xs)
            q = (np.arange(len(ys) - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
            g.obj(f"valley{k}", g.fast_mesh(f"valley{k}", np.stack([X.ravel(), Y.ravel(), np.full(X.size, -0.172)], 1), np.stack([q, q + 1, q + n + 1, q + n], 1), M["field"]))
        # the two bridges: a concrete deck on two piers, plain parapets
        b = Buf(75)
        for i in BRIDGES:
            x, ya, yb = st.SX + i * st.BX, st.SY + ROW * st.BY + st.HW - 1, st.SY + (ROW + 1) * st.BY - st.HW + 1
            yr = float(river_y(x))
            for y0, y1 in zip(np.linspace(yr - 24, yr + 24, 7)[:-1], np.linspace(yr - 24, yr + 24, 7)[1:]):
                b.box((x - st.HW - 1.9, y0, -0.75), (x + st.HW + 1.9, y1, -0.17), tone=0.5)
                for sx in (-1, 1):
                    b.box((x + sx * (st.HW + 1.7) - 0.14, y0, -0.2), (x + sx * (st.HW + 1.7) + 0.14, y1, 0.92), tone=0.5)
            for y0, y1 in zip(np.linspace(ya, yb, 9)[:-1], np.linspace(ya, yb, 9)[1:]):
                for sx in (-1, 1):
                    b.box((x + sx * (st.HW + 0.75) - 0.75, y0, -0.17), (x + sx * (st.HW + 0.75) + 0.75, y1, -0.02), tone=0.5)
            for q in (-7.5, 7.5):
                b.box((x - st.HW - 1.2, yr + q - 0.5, -4.0), (x + st.HW + 1.2, yr + q + 0.5, -0.7), tone=0.5)
        b.obj("bridges", M["kerb"])
        D = {k: st.cottage(k) for k in range(9)}
        for d in D.values():                                       # painted and roofed by chance, house by house
            d["mesh"].materials[0], d["mesh"].materials[2] = M["a_wall"], M["a_roof"]
        T, S = st.tree_kit()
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
        N = dict(h=0, t=0, c=0)

        def near(x, y, r):
            return math.hypot(x - EYE[0], y - EYE[1]) < r

        def car(x, y, hd):
            e = bpy.data.objects.new(f"acar_i{N['c']}", None)
            e.instance_type, e.instance_collection = "COLLECTION", hold[rs.randint(len(hold))]
            g.put(e)
            e.location, e.rotation_euler = (x, y, -0.02), (0, 0, math.radians(hd))
            N["c"] += 1

        def tree(x, y, big=1.0, conifer=0.18, poplar=0.03):
            if not seen(x, y, 45):
                return
            s, u, r = big * rs.uniform(0.80, 1.55), rs.uniform(), rs.uniform(0, 6.28)
            if u < conifer:
                st.plant(f"at{N['t']}", S[rs.randint(2)], x, y, s * 0.92, r)
            elif u < conifer + poplar:                             # a tall narrow poplar
                st.plant(f"at{N['t']}", T[rs.randint(3)], x, y, (s * 0.42, s * 0.42, s * 1.75), r)
            else:
                k = rs.uniform(0.86, 1.18)
                st.plant(f"at{N['t']}", T[rs.randint(3)], x, y, (s * k, s * k, s * rs.uniform(0.86, 1.10)), r)
            N["t"] += 1

        def lawn(F, a0, a1, b0, b1, t):
            P = F.pts([(a0, b0, 0), (a1, b1, 0)])
            lots.append((*sorted((P[0, 0], P[1, 0])), *sorted((P[0, 1], P[1, 1])), t))

        def lot(ox, oy, ux, uy, w, deep):
            """A lot with its house: (ox, oy) the middle of its kerb, u along the kerb, w wide, `deep` to the back fence."""
            F = g.Frame((ox, oy, 0), (ux, uy, 0), (-uy, ux, 0))
            mid = F(0, deep / 2, 0)
            if not seen(mid[0], mid[1], 50):
                return
            lawn(F, -w / 2 + 0.06, w / 2 - 0.06, 3.05, deep, float(np.clip(rs.beta(2.0, 1.6), 0, 1)))
            lawn(F, -w / 2 + 0.06, w / 2 - 0.06, 0.2, 1.5, rs.uniform())
            fits = [k for k, d in D.items() if d["w"] + d["gw"] < w - 1.6]
            old = rs.uniform() < 0.05 or not fits
            sb = rs.uniform(8.6, 15.5)
            for _ in range(rs.randint(2, 5)):                      # the back yard's trees
                p = F(rs.uniform(-w / 2 + 1, w / 2 - 1), deep - rs.uniform(1.0, max(1.5, deep - sb - 12.0)), 0)
                tree(p[0], p[1], 1.05, 0.24)
            if old:                                                # an empty lot, gone to trees
                for _ in range(3):
                    p = F(rs.uniform(-w / 2 + 1, w / 2 - 1), rs.uniform(6, deep - 4), 0)
                    tree(p[0], p[1], 1.0, 0.2)
                return
            d = D[fits[rs.randint(len(fits))]]
            mir = -1 if rs.uniform() < 0.5 else 1
            slack = max(0.0, (w - 1.6 - d["w"] - d["gw"]) / 2)
            off = -(d["side"] * d["gw"] / 2) * mir + rs.uniform(-slack, slack) * 0.7
            p = F(off, sb, 0)
            g.instance(f"ah{N['h']}", d["mesh"], (p[0], p[1], 0.0), rot_z=math.atan2(uy, ux) + rs.normal(0, 0.012), scale=(mir, 1, rs.uniform(0.94, 1.10)))
            N["h"] += 1
            # the drive to the kerb, with its car; the front walk
            if d["side"]:
                a, c = (d["x1"] + 0.7, d["x1"] + d["gw"] - 0.7) if d["side"] > 0 else (d["x0"] - d["gw"] + 0.7, d["x0"] - 0.7)
            else:
                a, c = d["x1"] + 0.6, d["x1"] + 3.4
            a, c = sorted((off + a * mir, off + c * mir))
            if d["side"] or (c < w / 2 and a > -w / 2):
                far = sb + (0.8 if d["side"] else 7.5)
                for z in range(6):
                    pave.box((a, far * z / 6 + 0.012, -0.05), (c, far * (z + 1) / 6 - 0.012, 0.022), 0, F)
                for q in range(2 if c - a > 4 else 1):
                    if rs.uniform() < 0.42 and near(mid[0], mid[1], 560):
                        p = F(a + (c - a) * ((0.27, 0.73)[q] if c - a > 4 else 0.5) + rs.normal(0, 0.1), far - rs.uniform(3.2, 5.0), 0)
                        car(p[0], p[1], math.degrees(math.atan2(uy, ux)) + 90 + rs.normal(0, 1.4) + (180 if rs.uniform() < 0.5 else 0))
            lx = off + (d["lamp"][0] - 0.78) * mir
            for z in range(5):
                y0, y1 = 1.6 + (sb - 4.0) * z / 5, 1.6 + (sb - 4.0) * (z + 1) / 5
                pave.box((lx - 0.55, y0 + 0.012, -0.05), (lx + 0.55, y1 - 0.012, 0.020), 0, F)
            # the back yard: a fence, a shed, a patio
            by = sb + d["d"]
            if rs.uniform() < 0.72:
                for s in (-1, 1):
                    fence.box((s * (w / 2 - 0.06) - 0.03, by - 1.5, 0), (s * (w / 2 - 0.06) + 0.03, deep, 1.75), 0, F)
                fence.box((-w / 2 + 0.06, deep - 0.03, 0), (w / 2 - 0.06, deep + 0.03, 1.75), 0, F)
            if rs.uniform() < 0.5 and deep - by > 6:
                sw, u0, v0 = rs.uniform(2.4, 4.6), rs.uniform(-w / 2 + 1, w / 2 - 5.6), deep - rs.uniform(4.0, 5.5)
                shed.box((u0, v0, 0), (u0 + sw, v0 + 2.6, 2.1), 0, F)
                for s in (-1, 1):
                    P = [(u0 - 0.15, v0 + 1.3 + s * 1.5, 2.02), (u0 + sw + 0.15, v0 + 1.3 + s * 1.5, 2.02), (u0 + sw + 0.15, v0 + 1.3, 2.85), (u0 - 0.15, v0 + 1.3, 2.85)]
                    shed.add(F.pts(P + [(u, v, z + 0.07) for u, v, z in P]), g._BOX_F, 1)
                for u in (u0, u0 + sw):
                    shed.add(F.pts([(u, v0, 2.1), (u, v0 + 2.6, 2.1), (u, v0 + 1.3, 2.8)]), [(0, 1, 2)], 0)
            pave.box((off - 2.2, by, -0.03), (off + 1.8, by + 3.0, 0.024), 0, F)
            if rs.uniform() < 0.5:                                 # a tree in the front yard
                s = rs.choice([-1, 1])
                p = F(s * rs.uniform(w * 0.22, w * 0.46), rs.uniform(4.6, 7.4), 0)
                tree(p[0], p[1], 0.85, 0.30)

        def avenue(bx0, bx1, by0, by1, keep=0.74):
            """Old trees along the four kerbs, in the strip between kerb and walk."""
            for x0, y0, x1, y1 in ((bx0, by0 + 0.8, bx1, by0 + 0.8), (bx0, by1 - 0.8, bx1, by1 - 0.8), (bx0 + 0.8, by0, bx0 + 0.8, by1), (bx1 - 0.8, by0, bx1 - 0.8, by1)):
                L = math.hypot(x1 - x0, y1 - y0)
                k = keep * rs.uniform(0.55, 1.15)
                s = rs.uniform(7, 11)
                while s < L - 6:
                    if rs.uniform() < k:
                        tree(x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L, 1.08, 0.02, 0.02)
                    s += rs.uniform(8.0, 13.0)

        for i in range(I0, I1 + 1):
            for j in range(J0, J1 + 1):
                bx0, bx1 = st.SX + st.HW + i * st.BX, st.SX + (i + 1) * st.BX - st.HW
                by0, by1 = st.SY + st.HW + j * st.BY, st.SY + (j + 1) * st.BY - st.HW
                if j == ROW:                                       # the river's strip: trees along both banks, open lawns
                    for _ in range(54):
                        x, sg = rs.uniform(bx0 - 4, bx1 + 4), rs.choice([-1, 1])
                        y = float(river_y(x)) + sg * (R_HALF + 6.0 + rs.exponential(8.0))
                        if by0 + 1 < y < by1 - 1:
                            tree(x, y, 0.95, 0.08, 0.05)
                    continue
                if not any(seen(a, b, 45) for a in (bx0, bx1) for b in (by0, by1)):
                    continue
                kind = SPECIAL.get((i, j))
                W, H = bx1 - bx0, by1 - by0
                avenue(bx0, bx1, by0, by1, 0.35 if kind in ("pasture", "works", "shops") else 0.74)
                if kind == "school":                               # long low wings, a yard, a car park
                    b = Buf(91)
                    for a in ((10, 74, 14, 28, 4.6), (12, 28, 28, 58, 4.2), (40, 66, 28, 50, 7.4)):
                        _flat(b, bx0 + a[0], bx0 + a[1], by0 + a[2], by0 + a[3], a[4], vents=5, rs=rs)
                    for x in np.arange(12.5, 72, 3.2):
                        b.box((bx0 + x, by0 + 13.95, 1.0), (bx0 + x + 2.2, by0 + 14.02, 3.2), 3, tone=0.5)
                    _rigid(b.obj("school", [M["a_tan"], M["a_flat"], M["galv"], M["glass"]]))
                    _rigid(g.obj("school_lot", g.fast_mesh("school_lot", [(bx0 + 76, by0 + 4, 0.014), (bx1 - 3, by0 + 4, 0.014), (bx1 - 3, by1 - 6, 0.014), (bx0 + 76, by1 - 6, 0.014)], [(0, 1, 2, 3)],
                                                               M["asphalt_far"], uv=[(0, 0), (18, 0), (18, 60), (0, 60)])))
                    lots.append((bx0 + 3.2, bx0 + 75, by0 + 3.2, by1 - 3.2, 0.9))
                    for _ in range(20):
                        tree(rs.uniform(bx0 + 4, bx0 + 74), rs.choice([by0 + 6.5, by1 - 6]) + rs.normal(0, 1.4), 1.0)
                    for q in range(6):
                        car(bx0 + 80 + (q % 2) * 7, by0 + 12 + q * 6.1, 180 * (q % 2))
                    continue
                if kind == "shops":                                # two short rows of plain low buildings, a car park between
                    b = Buf(93)
                    for y0, y1 in ((by0 + 3.4, by0 + 21.0), (by1 - 22.0, by1 - 3.4)):
                        x = bx0 + 4.0
                        while x < bx1 - 16:
                            w = rs.uniform(9, 19)
                            _flat(b, x, min(x + w, bx1 - 4), y0 + rs.uniform(0, 1.0), y1 - rs.uniform(0, 3.0), rs.uniform(4.2, 8.2), wall=int(rs.choice([0, 0, 4, 5])), vents=2, rs=rs)
                            x += w + (0.05 if rs.uniform() < 0.7 else rs.uniform(3, 7))
                    _rigid(b.obj("shops", [M["a_tan"], M["a_flat"], M["galv"], M["glass"], M["ntrim"], M["nbrick"]]))
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.3))
                    _rigid(g.obj("shops_lot", g.fast_mesh("shops_lot", [(bx0 + 4, by0 + 23, 0.016), (bx1 - 4, by0 + 23, 0.016), (bx1 - 4, by1 - 24, 0.016), (bx0 + 4, by1 - 24, 0.016)], [(0, 1, 2, 3)],
                                                              M["asphalt_far"], uv=[(0, 0), (80, 0), (80, 24), (0, 24)])))
                    for q in range(9):
                        car(bx0 + 12 + q * 8.6 + rs.normal(0, 0.3), (by0 + by1) / 2 + rs.choice([-6.5, 5.5]), 90 * rs.choice([-1, 1]) + rs.normal(0, 2))
                    continue
                if kind == "works":                                # long sheds under low metal roofs, a gravel yard
                    b = Buf(94)
                    _gabled(b, bx0 + 8, bx0 + 60, by0 + 8, by0 + 28, 5.4, 0.22)
                    _gabled(b, bx0 + 30, bx0 + 84, by1 - 26, by1 - 9, 4.8, 0.24, wall=2)
                    _rigid(b.obj("works", [M["ntrim"], M["a_metal"], M["a_tan"]]))
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.12))
                    for q in range(5):
                        car(bx0 + 66 + (q % 3) * 6, by0 + 12 + q * 4.2, rs.uniform(0, 360))
                    continue
                if kind == "park":
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, 0.97))
                    for _ in range(44):
                        tree(rs.uniform(bx0 + 5, bx1 - 5), rs.uniform(by0 + 5, by1 - 5), 1.15, 0.30)
                    continue
                if kind == "pasture":                              # open grass at the town's edge, one barn, a line of poplars
                    lots.append((bx0 + 3.2, bx1 - 3.2, by0 + 3.2, by1 - 3.2, rs.uniform(0.2, 0.9)))
                    b, x, y = Buf(95 + i), bx0 + rs.uniform(12, 60), by0 + rs.uniform(14, 40)
                    _gabled(b, x, x + 17, y, y + 10, 4.6, 0.55)
                    _rigid(b.obj(f"barn{i}_{j}", [M["a_barn"], M["a_metal"]]))
                    for q in range(9):
                        tree(bx1 - 6 + rs.normal(0, 0.4), by0 + 8 + q * 6.4, 1.0, 0.0, 0.85)
                    for _ in range(10):
                        tree(rs.uniform(bx0 + 5, bx1 - 5), rs.uniform(by0 + 5, by1 - 5), 1.1, 0.2)
                    continue
                if rs.uniform() < 0.34:                            # houses at both ends face the side streets
                    e = 29.0
                    n = rs.randint(3, 5)
                    for q in range(n):
                        y = by0 + 3 + (H - 6) * (q + 0.5) / n
                        lot(bx0, y, 0, -1, (H - 6) / n, e)
                        lot(bx1, y, 0, 1, (H - 6) / n, e)
                    for sg in (0, 1):
                        for q in range(2):
                            lot(bx0 + e + (W - 2 * e) * (q + 0.5) / 2, by1 if sg else by0, -1 if sg else 1, 0, (W - 2 * e) / 2, H / 2)
                else:
                    for sg in (0, 1):
                        cut = np.cumsum(np.r_[0.0, rs.uniform(0.8, 1.25, rs.choice([4, 5, 5, 6]))])
                        cut = bx0 + 3 + (W - 6) * cut / cut[-1]
                        for a, c in zip(cut[:-1], cut[1:]):
                            lot((a + c) / 2, by1 if sg else by0, -1 if sg else 1, 0, c - a, H / 2)
                for _ in range(rs.randint(1, 5)):                  # the odd car at the kerb
                    x, y = rs.uniform(bx0 + 8, bx1 - 8), by0 - 1.25
                    if seen(x, y, 0) and near(x, y, 460):
                        car(x, y, 180 + rs.normal(0, 0.8))
        # beyond the last blocks: windbreaks and scattered trees up to the foot of the range
        for _ in range(230):
            x, y = rs.uniform(-980, st.SX + I0 * st.BX - 6), rs.uniform(-760, 700)
            for _ in range(rs.randint(1, 8)):
                a, c = x + rs.normal(0, 13), y + rs.normal(0, 13)
                if abs(c - float(river_y(a))) > 26:
                    tree(a, c, 1.1, 0.3)
        pave.obj("aerial_paving", M["kerb"])
        fence.obj("aerial_fences", M["fence"])
        shed.obj("aerial_sheds", [M["fence"], M["a_metal"]])
        lot_plates(lots)
        # the street lamps still on: small points at the crossings
        b = Buf(74)
        for i in range(I0, I1 + 2):
            for j in range(J0, J1 + 2):
                x, y = st.SX + i * st.BX + 5.6, st.SY + j * st.BY + 5.6
                if not seen(x, y, 5) or near(x, y, 60):
                    continue
                b.cyl((x, y, 0), (x, y, 7.4), 0.09, 0.06, n=8)
                b.beam((x, y, 7.4), (x - 1.3, y - 1.3, 7.8), 0.07, 0.07)
                b.box((x - 1.75, y - 1.75, 7.74), (x - 1.2, y - 1.2, 7.86))
                s = sk.sphere(f"alamp{i}_{j}", 0.17, (x - 1.45, y - 1.45, 7.66), M["town_light"], segs=10)
                s.visible_shadow = s.visible_diffuse = False
        b.obj("aerial_lamps", M["galv"])
    n = bend(bpy.data.collections["aerial"])
    with g.into("aerial"):
        quadcopter()
    print(f"LAKE_TOWN aerial: {N['h']} houses, {N['t']} trees, {N['c']} cars, {n} things laid on the curves", flush=True)
