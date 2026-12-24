# ------------------------------------------------------------------------------------------------------------------ 07-11
# The three rooms are the film's own stages: the lens, the place it stood and the room's sizes are the ones in scenes/stages, so each picture
# opens into its real depth behind the glass. Only `file` changes when a plate is rendered again from the same camera.
STAGES = HERE.parent / "out/stages"


def shot_from(loc, aim, lens, shift=0.):
    f = unit(np.array(aim, float) - np.array(loc, float)); r = unit(np.cross(f, (0, 0, 1.))); return dict(c=np.array(loc, float), M=np.stack([r, np.cross(r, f), f], -1), tx=18 / lens, sy=shift)


def _round(yaw, d, h, turn=-46.): a = math.radians(yaw + turn); return (math.sin(a) * d, -math.cos(a) * d, h)


ROOMS = [
    dict(name="kitchen", file="gamer_room/c1_parent_call_graded.png", view=shot_from((.34, 2.72, 1.15), (.035, -.10, .93), 64), D=2.25, box=((-2.15, -2.6, 0), (1.95, 9, 2.44)),
         solid=[((-.562, -.994, .600), (.638, -.194, .657)), ((-2.15, -2.6, 0), (.98, -1.98, .90)), ((-2.15, -2.6, 1.40), (-1.25, -2.27, 2.44)), ((-.35, -2.6, 1.40), (1.95, -2.27, 2.44))], stand=[(.02, .12)],
         outline=[[(410, 102), (446, 106), (470, 128), (480, 165), (482, 218), (520, 226), (552, 243), (566, 268), (566, 300), (560, 358), (672, 360), (677, 372), (672, 540), (320, 540), (330, 500), (345, 432), (322, 412), (316, 375), (318, 330), (326, 290), (346, 272), (345, 190), (348, 150), (368, 116)]]),
    dict(name="basement", file="basement_room/color_call_graded.png", view=shot_from(_round(210, 4.4, .95), (-.42, -.2, .93), 35), D=3.3, box=((-2.9, -2.1, 0), (3.0, 9, 2.34)),
         solid=[((-1.66, -.93, 0), (-1.18, -.51, .25))], stand=[(0, 0)],
         outline=[[(400, 309), (416, 314), (424, 335), (424, 345), (449, 364), (453, 398), (464, 373), (478, 378), (492, 415), (514, 431), (512, 452), (470, 455), (449, 472), (400, 473), (372, 458), (369, 438), (381, 421), (360, 402), (359, 376), (372, 360), (378, 345), (378, 322)]]),
    dict(name="meeting room", file="call_room/c3_wide_graded.png", view=shot_from((2.40, -2.58, 1.14), (2.40 + 4 * math.cos(math.radians(133.5)), -2.58 + 4 * math.sin(math.radians(133.5)), 1.14), 28.5, -.034), D=2.3, box=((-3.3, -3.5, 0), (3.7, 2.4, 2.95)),
         solid=[((-2.10, -1.42, .634), (2.30, -.22, .67)), ((.50, -.82, 1.60), (1.55, -.66, 1.73))], stand=[(-.74, .20), (.10, -.40), (.92, 1.80)],
         outline=[[(418, 134), (434, 140), (437, 165), (432, 180), (456, 194), (456, 215), (450, 235), (440, 262), (436, 300), (380, 292), (374, 258), (378, 228), (367, 215), (373, 190), (398, 178), (400, 150)],
                  [(480, 198), (502, 208), (506, 238), (500, 250), (530, 262), (546, 290), (532, 345), (520, 356), (420, 360), (360, 358), (340, 350), (328, 302), (382, 304), (394, 322), (428, 318), (438, 262), (450, 245), (457, 215)],
                  [(828, 100), (846, 110), (846, 140), (876, 155), (882, 200), (878, 268), (818, 272), (812, 300), (800, 290), (790, 275), (786, 200), (792, 160), (812, 150), (806, 120)]])]


class Call:
    """Where everything is at any moment: three sheets of glass, three prints, one line, the camera. No drawing in here."""
    FL = (.60, .98, 1.38); GO = 2.28; HW, BR = .32, .030                                      # the flashes; "shared"; a print's half width and its white border
    LAND = (1.02, 1.36, 1.80)

    def __init__(s, dur):
        s.dur = dur; a, b = math.radians(14), math.radians(4)
        s.g = [dict(c=np.array([-1.574, .294, 1.16]), yaw=-a, w=3.2, u=(.13, .83)), dict(c=np.array([1.605, .287, 1.16]), yaw=a, w=3.2, u=(.16, .86)), dict(c=np.array([.95, 7.5, 1.46]), yaw=b, w=4.2, u=(0., 1.))]
        for g, r in zip(s.g, ROOMS):
            g["N"] = np.array([math.sin(g["yaw"]), math.cos(g["yaw"]), 0.]); g["X"] = np.array([math.cos(g["yaw"]), -math.sin(g["yaw"]), 0.]); g["k"] = 2 * r["D"] * r["view"]["tx"] / g["w"]; g["r"] = r
        gB = s.g[1]; s.asp = (gB["w"] * 9 / 16) / (gB["w"] * (gB["u"][1] - gB["u"][0]))        # a print has the shape of the glass it comes off
        s._line(); s._camera(); s._swing()

    # -- from a place in a picture to a place in this world
    def spot(s, i, u, v, d):
        """Where picture point (u, v) of room i lies when it is d metres from that room's lens."""
        g, V = s.g[i], s.g[i]["r"]["view"]; x, y = (2 * u - 1) * V["tx"] * d, (1 - 2 * (v - V["sy"] * 16 / 9)) * V["tx"] * 9 / 16 * d; return s.world(i, x, y, d)

    def world(s, i, x, y, d): g = s.g[i]; return g["c"] + (g["X"] * x + np.array([0, 0, 1.]) * y + g["N"] * (d - g["r"]["D"])) / g["k"]
    def inside(s, i, P): V = s.g[i]["r"]["view"]; q = (np.asarray(P, float) - V["c"]) @ V["M"]; return s.world(i, *q)

    # -- the line: from her phone to the other mother's (the call), and from there through the pictures to the third room
    def _line(s):
        S, I = s.spot, s.inside
        s.L1 = np.array([S(1, .432, .735, 4.7), S(1, .405, .66, 4.55), S(1, .372, .565, 4.2), S(1, .30, .54, 3.7), S(1, .205, .56, 3.31), (.62, -.42, 1.02), (0, -.78, .90), (-.60, -.42, 1.04), S(0, .77, .50, 2.26), S(0, .665, .40, 2.5), S(0, .575, .405, 2.85), S(0, .47, .47, 3.1)])
        z = .677; s.F = {}; top = [S(0, .47, .47, 3.1), S(0, .50, .30, 3.0), S(0, .565, .165, 2.75), S(0, .70, .075, 2.26)]
        hang = [(-.80, -.42, 2.02), (-.66, -.80, 1.99), (-.47, -1.05, 1.965), (0, -1.15, 1.945), (.47, -1.05, 1.955), (.72, -.90, 2.02), (.80, -.80, 2.055), (.83, -.74, 2.07), (.85, -.69, 2.08), (.865, -.65, 2.085), (.875, -.62, 2.09)]
        far = [(-.52, .10, 2.36), (-.62, 3.2, 2.32), (-.92, 6.02, 2.00), (-.47, 6.16, 1.985), (-.02, 6.30, 1.985), (.18, 6.72, 1.84), I(2, (-.95, -1.62, 1.02)), I(2, (-.80, -1.20, z)), I(2, (-.10, -1.02, z)), I(2, (.55, -1.10, z)), I(2, (.93, -.93, z + .03))]
        s.H0, s.H1 = np.array(top + hang), np.array(top + far); n = len(s.H0); s.via = []
        lag = {4: .20, 5: .17, 6: .15, 7: .09, 8: .03, 9: .01, 10: 0., 11: -.01, 12: -.02, 13: -.03, 14: -.04}; tl = {4: .70, 5: .78, 6: .84, 7: .82, 8: .80, 9: .72, 10: .66, 11: .68, 12: .72, 13: .76, 14: .80}; s.lag, s.tl = lag, tl
        gx = {4: -.45, 5: -.30, 6: -.13, 7: -.02, 8: .10, 9: .08, 10: .05, 11: .05, 12: .05, 13: .05, 14: .05}
        for i in range(n):
            if i < 4: s.via.append(None); continue
            a, b = s.H0[i], s.H1[i]; q = np.array([gx[i], .62, a[2] + .02]); k = max(.06, (q[1] - a[1]) / max(1e-3, b[1] - a[1])); s.via.append(Track((0, a), (k, q), (min(.9, k + .32), q * .45 + b * .55 + (0, 0, .10)), (1, b)) if b[1] > 1.5 else Track((0, a), (1, b)))

    def knots(s, t):
        P = s.H0.copy()
        for i in range(4, len(P)): u = io((t - s.GO - s.lag[i]) / s.tl[i], 2.3); P[i] = s.via[i](u) + (0, -.13 * ss(2.02, s.GO, t) * (1 - ss(s.GO, s.GO + .12, t)) * (i > 5), 0)      # drawn back a little before it goes
        return P

    def anchor(s, i, t): return s.knots(t)[6 + i]

    # -- the camera
    def _camera(s):
        gB = s.g[1]; d0 = gB["w"] / 2 / gB["r"]["view"]["tx"] / 1.034; e0 = gB["c"] - gB["N"] * d0; far = gB["c"] + gB["N"] * 2.; s.fov0 = math.degrees(2 * math.atan(gB["r"]["view"]["tx"] * 9 / 16))
        mid = lambda k, a, b: tuple(np.array(a) * (1 - k) + np.array(b) * k); w, wa = (.02, -5.72, 1.44), (0, .3, 1.20)
        s.ey = Track((-.1, e0), (0, e0), (.10, mid(.14, e0, w)), (.24, mid(.62, e0, w)), (.40, mid(.94, e0, w)), (.56, w), (1.4, (0, -5.28, 1.42)), (2.24, (0, -4.98, 1.40)), (2.40, (0, -4.62, 1.40)), (2.62, (0, -2.5, 1.42)), (2.84, (.03, .75, 1.45)), (3.06, (.20, 2.80, 1.45)), (3.34, (.32, 3.46, 1.43)), (3.8, (.36, 3.62, 1.42)), (s.dur + .1, (.46, 3.92, 1.41)))
        s.at = Track((-.1, far), (0, far), (.10, mid(.12, far, wa)), (.24, mid(.58, far, wa)), (.40, mid(.93, far, wa)), (.56, wa), (1.4, (0, .3, 1.28)), (2.24, (0, .3, 1.31)), (2.40, (0, .9, 1.33)), (2.62, (0, 3.4, 1.44)), (2.84, (.08, 6.4, 1.50)), (3.06, (.30, 7.4, 1.52)), (3.34, (.46, 7.5, 1.50)), (3.8, (.52, 7.5, 1.48)), (s.dur + .1, (.66, 7.5, 1.47)))
        s.fv = Track((-.1, s.fov0), (0, s.fov0), (.56, 32.5), (2.24, 32.), (2.62, 39.), (2.9, 43.), (3.4, 40.), (s.dur + .1, 39.2)); s.rl = Track((0, 0.), (.3, -1.2), (.7, 0.), (2.2, 0.), (2.6, 2.6), (3.0, -1.6), (3.5, 0.), (s.dur, .3))

    def view(s, t): return look(s.ey(t), s.at(t), float(s.fv(t)), float(s.rl(t)), near=.04, far=60.)

    # -- the prints: each comes off the second glass, lands on the line and swings there; what moves the line moves them
    def _swing(s):
        h = 1 / 480; s.sT = np.arange(.5, s.dur + .2, h); n = len(s.sT); s.sA = np.zeros((3, n)); A = np.array([[s.knots(t)[6 + i] for i in range(3)] for t in s.sT[::4]]); acc = np.gradient(np.gradient(A[..., 1], 4 * h, axis=0), 4 * h, axis=0)
        for i in range(3):
            th, om = .25, 0.; w2 = 9.8 / .42
            for j, t in enumerate(s.sT):
                a = np.interp(t, s.sT[::4], acc[:, i]); k = 2.3 if t < s.GO + .9 else 1.7
                if abs(t - s.LAND[i]) < h / 2: om += 2.6
                om += (-w2 * math.sin(th) - k * om + .115 * a * math.cos(th)) * h; th = float(np.clip(th + om * h, -1.1, 1.1)); s.sA[i, j] = th

    def print_(s, i, t):
        """Centre, half width of the picture, axes (right, up, towards us), heat, how far it is from the glass."""
        t0 = s.FL[i]; gB = s.g[1]; am = (sum(gB["u"]) / 2 - .5) * gB["w"]; hw0 = gB["w"] * (gB["u"][1] - gB["u"][0]) / 2; u = cl((t - t0) / (s.LAND[i] - t0)); e = io(u, 2.2) if u < 1 else 1.
        th = float(np.interp(t, s.sT, s.sA[i])); yaw = math.radians((9., -3., -10.)[i] * (1 - .35 * ss(2.4, 3.3, t))) + .10 * math.sin(t * 1.7 + i * 2) * math.exp(-max(0, t - s.LAND[i]) * .8); A = s.anchor(i, t)
        def axes(y, th, r):
            X = np.array([math.cos(y), -math.sin(y), 0.]); F = np.array([-math.sin(y), -math.cos(y), 0.]); Z = np.array([0, 0, 1.]); U = Z * math.cos(th) - F * -math.sin(th); N = np.cross(X, U); X2 = X * math.cos(r) + U * math.sin(r); return np.stack([X2, U * math.cos(r) - X * math.sin(r), N], -1)
        hang = axes(yaw, th, math.radians((-2.2, 1.0, 2.6)[i])); hh = s.HW * s.asp + s.BR; Ch = A - hang[:, 1] * (hh - .016)
        hw = hw0 * (s.HW / hw0) ** e; y = gB["yaw"] * (1 - e) + yaw * e; r = math.radians((-2.2, 1., 2.6)[i]) * e; M = axes(y + .45 * math.sin(math.pi * e) * (1, -.6, .7)[i], th * e + .35 * math.sin(math.pi * e) * (1 - e), r) if u < 1 else hang
        C0 = gB["c"] + gB["X"] * am - gB["N"] * .015; C = C0 + (Ch - C0) * e + np.array([(.0, .15, -.05)[i], -.85, .12]) * math.sin(math.pi * e) * (1 - .35 * e) if u < 1 else Ch
        return C, hw, M, (0. if t < t0 else math.exp(-(t - t0) * 6.5)), e, t >= t0

    # -- light
    def flash(s, t): return sum(a * (ss(tk - .035, tk + .005, t) * math.exp(-max(0, t - tk) / .085)) for tk, a in zip(s.FL, (1., .85, 1.15)))
    def lit(s, t):
        on = ss(2.92, 3.10, t); c = .012 + .16 * ss(2.36, 2.8, t) + on * (1.0 - .172) + .30 * on * math.exp(-max(0, t - 3.08) * 5.)
        return (mixf(.55, 1., ss(.0, .30, t)), 1., c), (np.ones(3), np.ones(3), np.array([.32, .62, 1.25]) * (1 - on) + on)
