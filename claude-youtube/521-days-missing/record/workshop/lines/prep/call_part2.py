class Call:
    """Where everything is at any moment: three sheets of glass, three prints, two lines, the camera. No drawing in here.

    A sheet of glass is the cut through its picture's own view at D metres from the lens, so what lies behind it is the real room at 1/k size."""
    FL = (.60, .98, 1.38); GO = 2.28; HW, BR = .32, .030                                      # the flashes; "shared"; a print's half width and its white border
    LAND = (1.02, 1.36, 1.80)

    def __init__(s, dur):
        s.dur = dur; s.g = [dict(w=3.2, u=(.13, .83)), dict(w=3.2, u=(.16, .86)), dict(w=4.2, u=(0., 1.))]
        for g, r in zip(s.g, ROOMS): g["r"] = r; g["k"] = 2 * r["D"] * r["view"]["tx"] / g["w"]
        s.asp = (9 / 16) / (s.g[1]["u"][1] - s.g[1]["u"][0])                                    # a print has the shape of the part of the glass it comes off
        s._camera(); s._knots(); s._swing()

    # -- the sheets of glass. The two rooms stand like an open book; on "shared" they part like a double door
    def pane(s, i, t):
        """Centre, yaw."""
        if i == 2: return np.array([.95, 7.5, 1.46]), math.radians(4)
        o = io((t - 2.16) / .50, 2.3); sg = -1. if i == 0 else 1.; yaw = math.radians(14 + 50 * o) * sg; H = np.array([sg * (3.140 + .55 * o), -.095 - .10 * o, 1.16]); return H - sg * 1.6 * np.array([math.cos(yaw), -math.sin(yaw), 0]), yaw

    def axes(s, i, t): c, y = s.pane(i, t); return c, np.array([math.cos(y), -math.sin(y), 0.]), np.array([math.sin(y), math.cos(y), 0.])

    # -- from a place in a picture to a place in this world
    def world(s, i, q, t): c, X, N = s.axes(i, t); g = s.g[i]; q = np.asarray(q, float); return c + (X * q[0] + np.array([0, 0, 1.]) * q[1] + N * (q[2] - g["r"]["D"])) / g["k"]
    def spot(s, i, u, v, d): V = s.g[i]["r"]["view"]; return np.array([(2 * u - 1) * V["tx"] * d, (1 - 2 * (v - V["sy"] * 16 / 9)) * V["tx"] * 9 / 16 * d, d])     # picture point (u, v), d metres from that room's lens
    def inside(s, i, P): V = s.g[i]["r"]["view"]; return (np.asarray(P, float) - V["c"]) @ V["M"]

    # -- the camera
    def _camera(s):
        c, X, N = s.axes(1, 0.); tx = s.g[1]["r"]["view"]["tx"]; e0 = c - N * 1.6 / tx; far = c + N * 2.; s.fov0 = math.degrees(2 * math.atan(tx * 9 / 16 / 1.0341))          # exactly the last frame of the shot before
        mid = lambda k, a, b: tuple(np.array(a) * (1 - k) + np.array(b) * k); w, wa = (.02, -5.74, 1.42), (0, .3, 1.19)
        s.ey = Track((-.1, e0), (0, e0), (.10, mid(.14, e0, w)), (.24, mid(.62, e0, w)), (.40, mid(.94, e0, w)), (.56, w), (1.4, (0, -5.30, 1.42)), (2.18, (0, -5.02, 1.42)), (2.36, (0, -4.70, 1.42)), (2.60, (0, -2.45, 1.43)), (2.82, (.03, .55, 1.45)), (3.06, (.18, 2.62, 1.44)), (3.34, (.28, 3.12, 1.42)), (3.8, (.32, 3.26, 1.41)), (s.dur + .1, (.38, 3.54, 1.40)))
        s.at = Track((-.1, far), (0, far), (.10, mid(.12, far, wa)), (.24, mid(.58, far, wa)), (.40, mid(.93, far, wa)), (.56, wa), (1.4, (0, .3, 1.27)), (2.18, (0, .3, 1.30)), (2.36, (0, .9, 1.33)), (2.60, (0, 3.4, 1.44)), (2.82, (.08, 6.4, 1.50)), (3.06, (.32, 7.4, 1.50)), (3.34, (.44, 7.5, 1.48)), (3.8, (.48, 7.5, 1.46)), (s.dur + .1, (.55, 7.5, 1.45)))
        s.fv = Track((-.1, s.fov0), (0, s.fov0), (.10, s.fov0 + .6), (.56, 32.5), (2.18, 32.), (2.60, 40.), (2.9, 44.), (3.4, 40.), (s.dur + .1, 39.2)); s.rl = Track((-.1, 0.), (0, 0.), (.3, -1.0), (.7, 0.), (2.2, 0.), (2.6, 2.6), (3.0, -1.6), (3.5, 0.), (s.dur, .3))

    def view(s, t): return look(s.ey(t), s.at(t), float(s.fv(t)), float(s.rl(t)), near=.04, far=90.)

    # -- the lines. The call: from her phone to the other mother's. And from there, through the pictures, to the third room
    def _knots(s):
        P, z = s.spot, .677; W = lambda *p: (-1, np.array(p, float)); R = lambda i, q: (i, q)
        s.K1 = [R(1, P(1, .432, .735, 4.7)), R(1, P(1, .392, .665, 4.35)), R(1, P(1, .330, .625, 3.9)), R(1, P(1, .255, .620, 3.5)), R(1, P(1, .185, .640, 3.29)), W(.40, .20, .860), W(.10, -.02, .812), W(-.22, -.04, .815), W(-.50, .16, .885), R(0, P(0, .800, .590, 2.245)), R(0, P(0, .735, .530, 2.42)), R(0, P(0, .655, .475, 2.65)), R(0, P(0, .565, .445, 2.92)), R(0, P(0, .47, .445, 3.1))]
        top = [R(0, P(0, .47, .47, 3.1)), R(0, P(0, .50, .30, 3.0)), R(0, P(0, .565, .165, 2.75)), R(0, P(0, .70, .075, 2.26))]
        hang = [(-.80, -.42, 2.02), (-.66, -.80, 1.99), (-.47, -1.05, 1.965), (0, -1.15, 1.945), (.47, -1.05, 1.955), (.70, -.92, 2.01), (.78, -.82, 2.045), (.82, -.76, 2.065), (.85, -.71, 2.08), (.87, -.67, 2.09), (.885, -.64, 2.10)]
        I = lambda *p: s.world(2, s.inside(2, p), 9.); far = [(-.72, .10, 2.40), (-.78, 3.2, 2.34), (-.78, 6.02, 2.00), (-.39, 6.16, 1.985), (.00, 6.30, 1.985), (.13, 6.80, 1.80), I(-.98, -1.12, 1.10), I(-.72, -1.02, z + .02), I(-.10, -1.06, z), I(.52, -1.10, z), I(.93, -.93, z + .03)]
        s.top = top; s.H0, s.H1 = np.array(hang, float), np.array(far, float); s.lag = (.20, .17, .15, .09, .03, .01, 0., -.01, -.02, -.03, -.04); s.tl = (.70, .78, .84, .82, .80, .74, .70, .71, .73, .76, .79); gx = (-.45, -.30, -.13, -.02, .10, .08, .05, .05, .05, .05, .05); s.via = []
        for i, (a, b) in enumerate(zip(s.H0, s.H1)):
            q = np.array([gx[i], .62, a[2] + .02]); k = max(.06, (q[1] - a[1]) / max(1e-3, b[1] - a[1])); s.via.append(Track((0, a), (k, q), (min(.9, k + .32), q * .45 + b * .55 + (0, 0, .10)), (1, b)) if b[1] > 1.5 else Track((0, a), (1, b)))

    def _free(s, t):
        P = s.H0.copy()
        for i in range(len(P)): u = io((t - s.GO - s.lag[i]) / s.tl[i], 2.3); P[i] = s.via[i](u) + (0, -.13 * ss(2.02, s.GO, t) * (1 - ss(s.GO, s.GO + .12, t)) * (i > 1), 0)      # drawn back a little before it goes
        return P

    def line1(s, t): return np.array([p if i < 0 else s.world(i, p, t) for i, p in s.K1])
    def line2(s, t): return np.vstack([[s.world(i, p, t) for i, p in s.top], s._free(t)])
    def anchor(s, i, t): return s._free(t)[2 + i]

    # -- the prints: each comes off the second glass, lands on the line and swings there; what moves the line moves them
    def _swing(s):
        h = 1 / 480; s.sT = np.arange(.5, s.dur + .2, h); n = len(s.sT); s.sA = np.zeros((3, n)); A = np.array([[s.anchor(i, t) for i in range(3)] for t in s.sT[::4]]); acc = np.gradient(np.gradient(A[..., 1], 4 * h, axis=0), 4 * h, axis=0)
        for i in range(3):
            th, om = .25, 0.; w2 = 9.8 / .42
            for j, t in enumerate(s.sT):
                a = np.interp(t, s.sT[::4], acc[:, i]); k = 2.3 if t < s.GO + .9 else 1.7
                if abs(t - s.LAND[i]) < h / 2: om += 2.6
                om += (-w2 * math.sin(th) - k * om + .115 * a * math.cos(th)) * h; th = float(np.clip(th + om * h, -1.1, 1.1)); s.sA[i, j] = th

    def print_(s, i, t):
        """Centre, half width of the picture, axes (right, up, towards us), white border, heat, there or not."""
        t0 = s.FL[i]; g = s.g[1]; c, X, N = s.axes(1, min(t, 2.1)); am = (sum(g["u"]) / 2 - .5) * g["w"]; hw0 = g["w"] * (g["u"][1] - g["u"][0]) / 2; u = cl((t - t0) / (s.LAND[i] - t0)); e = io(u, 2.2)
        th = float(np.interp(t, s.sT, s.sA[i])); r1 = math.radians((-2.2, 1.0, 2.6)[i]); yaw = math.radians((9., -3., -10.)[i] * (1 - .35 * ss(2.4, 3.3, t))) + .10 * math.sin(t * 1.7 + i * 2) * math.exp(-max(0, t - s.LAND[i]) * .8); A = s.anchor(i, t); up = np.array([0, 0, 1.])
        def axes(y, th, r):
            X = np.array([math.cos(y), -math.sin(y), 0.]); F = np.array([-math.sin(y), -math.cos(y), 0.]); U = up * math.cos(th) + F * math.sin(th); N = np.cross(X, U); return np.stack([X * math.cos(r) + U * math.sin(r), U * math.cos(r) - X * math.sin(r), N], -1)
        hang = axes(yaw, th, r1); hh = s.HW * s.asp + s.BR; Ch = A - hang[:, 1] * (hh - .016)
        if u >= 1: return Ch, s.HW, hang, s.BR, math.exp(-(t - t0) * 6.5), True
        arc = math.sin(math.pi * e); M = axes(s.pane(1, 0.)[1] * (1 - e) + yaw * e + .45 * arc * (1, -.6, .7)[i], th * e + .35 * arc * (1 - e), r1 * e); C0 = c + X * am - N * .04
        return C0 + (Ch - C0) * e + np.array([(.0, .15, -.05)[i], -.85, .12]) * arc * (1 - .35 * e), hw0 * (s.HW / hw0) ** e, M, s.BR * ss(0, .4, e) * (hw0 * (s.HW / hw0) ** e / s.HW) ** .5, 0. if t < t0 else math.exp(-(t - t0) * 6.5), t >= t0

    # -- light
    def flash(s, t): return sum(a * (ss(tk - .035, tk + .005, t) * math.exp(-max(0, t - tk) / .085)) for tk, a in zip(s.FL, (1., .85, 1.15)))
