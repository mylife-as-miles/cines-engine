def load(p): return open(p).read()
def save(p,s): open(p,'w').write(s)
def R(s,x,y,n=1):
    c=s.count(x); assert c==n,(c,x[:90]); return s.replace(x,y)
p='lake_town.py'; s=load(p)
s=R(s,'"driveway": dict(room=0.0, front=0.0, porch=0.0)','"driveway": dict(room=0.0, front=0.0, porch=0.35)')
save(p,s)
p='lake_town_aerial.py'; s=load(p)
s=R(s,'''a small plain grey quadcopter crossing between the camera and the roofs with one small cold strobe lit. No lake (it is behind
the camera), no readable person,''','''a small plain grey quadcopter crossing between the camera and the roofs with one small cold strobe lit. The river comes
out of the canyon and runs down a green strip through the town, the dawn sky lying in it. No readable person,''')
s=R(s,'''I0, I1, J0, J1 = -7, 1, -7, 7
''','''I0, I1, J0, J1 = -7, 1, -7, 7
ROW = -2                                  # the row of blocks the river has to itself
BRIDGES = (-1, -4)                        # the streets that cross it
R_HALF, R_Z = 12.5, -2.0                  # the river's half width and its level, in town
''')
s=R(s,'def quadcopter():','''def river_y(x):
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


def quadcopter():''')
s=R(s,'''        st.build_streets(I0, I1, J0, J1)
''','''        st.build_streets(I0, I1, J0, J1, river=ROW, bridges=BRIDGES)
        river()
''')
i=s.index('        g.obj("valley"'); j=s.index("\n",i)
s=s[:i]+'''Q = ((-1000, 900, -6500, -199.5), (-1000, 900, 9.5, 6500), (219.5, 900, -199.5, 9.5), (-1000, -835.5, -199.5, 9.5))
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
        b.obj("bridges", M["kerb"], bevel=0.03)'''+s[j:]
s=R(s,'''                if not any(seen(a, b, 30) for a in (bx0, bx1) for b in (by0, by1)):
                    continue
''','''                if j == ROW:                                       # the river's strip: trees along both banks, open lawns
                    for _ in range(30):
                        x, sg = rs.uniform(bx0 - 4, bx1 + 4), rs.choice([-1, 1])
                        y = float(river_y(x)) + sg * (R_HALF + 7.0 + rs.exponential(7.0))
                        if by0 + 1 < y < by1 - 1:
                            tree(x, y, 0.80, 0.12)
                    continue
                if not any(seen(a, b, 30) for a in (bx0, bx1) for b in (by0, by1)):
                    continue
''')
s=R(s,'if (i, j) in ((-1, -2), (-4, 0)):','if (i, j) in ((-4, 0), (-3, -4)):')
s=R(s,'''            x, y = rs.uniform(-980, st.SX + I0 * st.BX - 6), rs.uniform(-760, 700)
''','''            x, y = rs.uniform(-980, st.SX + I0 * st.BX - 6), rs.uniform(-760, 700)
            if abs(y - float(river_y(x))) < 26:
                continue
''')
s=R(s,'shed.obj("aerial_sheds", [M["nsiding1"], M["nroof1"]])','shed.obj("aerial_sheds", [M["fence"], M["nroof0"]])')
save(p,s)
