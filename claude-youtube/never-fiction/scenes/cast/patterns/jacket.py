"""A single-breasted, two-button tailored jacket cut to one body: back with a centre seam and vent, side body, front with
a grown-on notched lapel, a rolled collar, and a two-piece sleeve pitched forward.

The torso is drafted as one unrolled ring. s runs from the middle of the back (0) round to the middle of the front
(half), y is height: true height up to the chest line, tape length over the shoulder above it.
"""
import numpy as np

from .cloth import Garment, Piece, curve, length, line

SUITING = dict(weight=310, warp=86, weft=80, shear=54, bend=9, stretch=1.4)


def sleeve_place(w, side, perim, ch, top=0.045, gap=0.0):
    """Wrap a sleeve round the arm. The piece's own x is the folded-flat width; see two_piece_sleeve."""
    sg = 1 if side == "l" else -1
    S, E, W = (w.J[f"{n}_{side}"] for n in ("upperarm", "lowerarm", "hand"))
    up = E - S
    d0 = up / np.linalg.norm(up)
    S0 = S - d0 * 0.02
    path = np.array([S0 - d0 * 0.3, S0, E, W, W + (W - E)])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))] - 0.3

    def at(y, theta, r):
        """y: 0 at the underarm line, up the cap; theta: 0 on top of the arm, + toward the front."""
        s = ch - top - y                                 # distance down the arm from the shoulder
        c = np.stack([np.interp(s, L, path[:, k]) for k in range(3)], -1)
        t = np.stack([np.interp(s + 0.02, L, path[:, k]) - np.interp(s - 0.02, L, path[:, k]) for k in range(3)], -1)
        t /= np.linalg.norm(t, axis=-1, keepdims=True)
        o = np.array([sg * 0.72, 0, 0.7])
        n = o - (t @ o)[:, None] * t
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        f = np.cross(t, n)
        f *= np.sign(-f[:, 1:2])                          # toward the front (-y)
        return c + r[:, None] * (np.cos(theta)[:, None] * n + np.sin(theta)[:, None] * f)
    return at


def two_piece_sleeve(g, w, side, armhole, total, wrist, bicep, ease=0.025, shift=0.024, cloth=SUITING, top_at=0.045):
    """Top and under sleeve drawn folded flat (x forward, y up the arm, 0 at the underarm line). top_at: how far above
    the shoulder joint the cap's top lies (below it: negative, a dropped shoulder)."""
    b = bicep / 4                                              # half the folded width
    want = armhole * (1 + ease)
    wr = wrist / 4

    def cap(ch):
        top = curve((-b, 0.50 * ch), (-0.72 * b, 0.80 * ch), (-0.36 * b, 0.965 * ch), (0.02 * b, ch), (0.42 * b, 0.90 * ch),
                    (0.78 * b, 0.55 * ch), (b + 0.001, 0.17 * ch), (b + shift, 0.045))
        under = curve((-b, 0.50 * ch), (-0.80 * b, 0.27 * ch), (-0.42 * b, 0.055 * ch), (0.10 * b, -0.004),
                      (0.60 * b, 0.006), (b - shift, 0.045))
        return top, under
    lo, hi = 0.05, 0.24
    for _ in range(40):
        ch = (lo + hi) / 2
        lo, hi = (ch, hi) if length(cap(ch)[0]) + length(cap(ch)[1]) < want else (lo, ch)
    top, under = cap(ch)
    ye, yw = -(total - ch) * 0.47, -(total - ch)
    f = lambda sh: curve((b + sh, 0.045), (b + 0.6 * sh - 0.006, 0.4 * ye), (b + sh - 0.020, ye),  # noqa: E731
                         (b + sh - 0.010, (ye + yw) / 2), (b + sh + 0.008, yw))
    k = curve((-b, 0.5 * ch), (-b - 0.001, 0.0), (-b + 0.006, ye), (b + 0.008 - 2 * wr - 0.012, (ye + yw) / 2),
              (b + 0.008 - 2 * wr, yw - 0.006))
    at = sleeve_place(w, side, bicep, ch, top=top_at)
    width = lambda y: np.interp(y, [yw, ye, 0], [2 * wr, (2 * wr + 2 * b) / 2 + 0.01, 2 * b])  # noqa: E731
    mid = lambda y: np.interp(y, [yw, ye, 0], [b + 0.008 - wr, (b - 0.02 - b + 0.006) / 2, 0])  # noqa: E731

    def place(under_side):
        def go(P):
            y = P[:, 1]
            hw = width(y) / 2
            u = (P[:, 0] - mid(y)) / hw
            um = (-shift if under_side else shift) / (2 * b)      # a hair narrower than its share, so the seams start apart
            th = (um + (u - um) * 0.95) * np.pi / 2
            if under_side:
                th = np.pi - th
            r = np.maximum(2 * hw / np.pi, 0.038) + 0.005
            return at(y, th, r)
        return go
    n = f"sleeve_{side}"
    tp = Piece(f"{n}_top", dict(cap=top, front=f(shift), hem=line((b + shift + 0.008, yw), (b + 0.008 - 2 * wr, yw - 0.006)),
                                back=k[::-1]), place(False), **cloth)
    un = Piece(f"{n}_under", dict(cap=under, front=f(-shift), hem=line((b - shift + 0.008, yw), (b + 0.008 - 2 * wr, yw - 0.006)),
                                  back=k[::-1]), place(True), **cloth)
    g.add(tp)
    g.add(un)
    g.sew((tp.name, "front"), (un.name, "front"))
    g.sew((tp.name, "back"), (un.name, "back"))
    g.info[n] = dict(cap=ch, bicep=bicep, armhole=armhole, cap_length=length(top) + length(under))
    # the sleeve seam run, from the back pitch over the top to the front, then back along the under side
    return [(tp.name, "cap", True)], [(un.name, "cap", True)]


def jacket(w, spacing=0.012, chest_ease=0.13, waist_ease=0.12, seat_ease=0.135, hem=None, lapel=0.085, pad=0.009,
           shoulder=0.010, buttons=2, vent=0.20, sleeve_ease=0.10, wrist=0.275, break_y=None, womens=False, flare_out=1.0, collar_off=0.0145, notch_drop=0.118,
           cloth=SUITING):
    g = Garment("jacket", spacing)
    g.info = {}
    zc = w.armpit + 0.004                                      # the chest line, a little below the armpit
    half = w.girth(w.armpit) / 2 + chest_ease / 2
    waist = w.girth(w.waist) / 2 + waist_ease / 2
    seat = w.girth(w.seat) / 2 + seat_ease / 2
    hem = w.crotch - 0.035 if hem is None else hem
    take = max(half - waist, 0.03)
    nw = 0.086 * (w.shoulder[0] / 0.209) ** 0.5                # half the neck opening at the shoulder
    sh = w.shoulder[0] + shoulder                              # the shoulder point
    fN, bN, _, _ = w.over_shoulder(nw, zc)
    fS, bS, _, _ = w.over_shoulder(sh - 0.03, zc)
    yNb, yNf = zc + bN + 0.006, zc + fN + 0.006
    ySb, ySf = zc + bS + pad, zc + fS + pad
    bw, fw = (0.332 * half, 0.425 * half) if womens else (0.365 * half, 0.365 * half)   # across back, across front
    sf = half - fw
    f = lambda v: v * take                                     # noqa: E731  shares of the waist suppression
    flare = seat - half + take                                 # what the seams give back between waist and seat
    ys = w.seat
    # --- back
    notch = zc + 0.075
    cb = curve((0, yNb - 0.021), (0.0, zc + 0.10), (0.004, zc), (f(0.17), w.waist), (f(0.17) - 0.004, ys + 0.02), (f(0.17) - 0.005, hem))
    side_b = curve((bw + 0.004, notch), (bw - f(0.10), zc - 0.05), (bw - f(0.24), w.waist),
                   (bw - f(0.24) + 0.30 * flare, ys), (bw - f(0.24) + (0.30 + 0.06 * flare_out) * flare, hem))
    arm_b = curve((bw + 0.004, notch), (bw - 0.010, notch + 0.45 * (ySb - notch)), (sh, ySb), end=(0.10, 1))
    back = dict(neck=curve((nw, yNb), (nw * 0.62, yNb - 0.0165), (0, yNb - 0.021), start=(-0.75, -0.66), end=(-1, 0)),
                cb=cb, hem=line((f(0.17) - 0.005, hem), (bw - f(0.24) + (0.30 + 0.06 * flare_out) * flare, hem)), side=side_b[::-1], armhole=arm_b,
                shoulder=curve((sh, ySb), ((sh + nw) / 2, (ySb + yNb) / 2 - 0.003), (nw, yNb)))
    # --- side body
    s0 = curve((bw + 0.004, notch), (bw + f(0.08), zc - 0.05), (bw + f(0.20), w.waist),
               (bw + f(0.20) - 0.22 * flare, ys), (bw + f(0.20) - (0.22 + 0.02 * flare_out) * flare, hem))
    s1 = curve((sf - 0.004, zc + 0.022), (sf - 0.008, zc - 0.05), (sf - f(0.19), w.waist),
               (sf - f(0.19) + 0.20 * flare, ys), (sf - f(0.19) + (0.20 + 0.02 * flare_out) * flare, hem))
    arm_s = curve((bw + 0.004, notch), (bw + 0.022, zc + 0.030), (bw + 0.068, zc + 0.001), ((bw + sf) / 2 + 0.03, zc - 0.002),
                  (sf - 0.004, zc + 0.022), start=(0.10, -1))
    side = dict(back=s0, hem=line(s0[-1], s1[-1]), front=s1[::-1], armhole=arm_s[::-1])
    # --- front, with the lapel grown on past the roll line
    ov = 0.022
    yb = (w.waist + 0.045) if break_y is None else break_y
    edge_x = half + ov
    SNP, TIP = np.array([half - nw, yNf]), np.array([half - sh, ySf])
    along = (SNP - TIP) / np.linalg.norm(SNP - TIP)
    B0, R1 = np.array([edge_x, yb]), SNP + along * 0.020
    u = (R1 - B0) / np.linalg.norm(R1 - B0)
    n = np.array([u[1], -u[0]])                                # away from the wearer's middle in the open pattern
    n = n if n[0] > 0 else -n
    Lr = np.linalg.norm(R1 - B0)
    q = lambda a, b: B0 + u * a + n * b                        # noqa: E731
    gorge = Lr - notch_drop
    corner = q(gorge + 0.013, -0.026)
    s1f = curve((sf - 0.004, zc + 0.022), (sf + 0.0, zc - 0.05), (sf + f(0.20), w.waist),
                (sf + f(0.20) - 0.26 * flare, ys), (sf + f(0.20) - (0.26 + 0.02 * flare_out) * flare, hem - 0.004))
    arm_f = curve((sf - 0.004, zc + 0.022), (sf + 0.010, zc + 0.30 * (ySf - zc)), (sf + 0.012 + (half - sh - sf) * 0.4, zc + 0.62 * (ySf - zc)),
                  (half - sh, ySf), start=(0.35, 1))
    front = dict(side=s1f,
                 hem=curve(s1f[-1], (edge_x - 0.13, hem - 0.010), (edge_x - 0.062, hem + 0.002), start=(1, 0)),
                 round=curve((edge_x - 0.062, hem + 0.002), (edge_x - 0.018, hem + 0.028), (edge_x - 0.002, hem + 0.080),
                             start=(1, 0.18), end=(0.08, 1)),
                 edge=curve((edge_x - 0.002, hem + 0.080), (edge_x, w.waist - 0.03), (edge_x, yb), start=(0.10, 1)),
                 roll=line(B0, q(gorge, 0)), gorge_in=line(q(gorge, 0), corner),
                 neck=curve(corner, corner + (SNP - corner) * 0.5 + np.array([0.004, 0]), SNP),
                 shoulder=curve(SNP, (SNP + TIP) / 2 + np.array([0, 0.002]), TIP),
                 armhole=arm_f[::-1])
    # --- arrangement
    ring = w.tube(w.crotch, zc + 0.02, half)

    X = lambda e, y: np.interp(-y, -e[:, 1], e[:, 0])         # noqa: E731  a seam's place at a height
    meets = dict(back=lambda s, y: s * np.minimum(1, bw / X(side_b, y)),
                 side=lambda s, y: np.where(X(s0, y) < bw, bw + (s - X(s0, y)) * (sf - bw) / (X(s1, y) - X(s0, y)), s),
                 front=lambda s, y: half - (half - s) * np.minimum(1, (half - sf) / (half - X(s1f, y))))

    def torso(sign, off, piece):
        """Below the chest the panels are drawn in so that they meet at their seams and do not overlap."""
        def go(P):
            t = np.clip((zc - 0.04 - P[:, 1]) / 0.04, 0, 1)
            s = P[:, 0] * (1 - t) + meets[piece](P[:, 0], P[:, 1]) * t
            xy = ring(s, np.full(len(P), off))
            return np.stack([sign * xy[:, 0], xy[:, 1], P[:, 1]], 1)
        return go

    def fronts(sign):
        """Wearer's left laps over the right at the front edge, as a man's jacket buttons; a woman's the other way."""
        over = sign > 0 if not womens else sign < 0

        def layer(P):
            lap = np.clip((P[:, 0] - (half - 0.05)) / 0.02, 0, 1) * (P[:, 1] < yb + 0.10)
            return (0.010 * lap, np.full(len(P), 1.0)) if over else (np.zeros(len(P)), np.where(lap > 0, 0.003, 1.0))
        return layer

    def vents(left):
        def layer(P):
            lap = np.clip((0.05 - P[:, 0]) / 0.02, 0, 1) * (P[:, 1] < vt + 0.01)
            return (0.006 * lap, np.full(len(P), 1.0)) if left else (np.zeros(len(P)), np.full(len(P), 1.0))
        return layer
    ven = 0.030
    vt = hem + vent
    for sd, sg, off in (("l", 1, 0.012), ("r", -1, 0.0)):
        e = dict(back)
        k = np.abs(cb[:, 1] - vt).argmin()
        top, low = np.vstack([cb[:k], [[np.interp(-vt, -cb[:, 1], cb[:, 0]), vt]]]), np.vstack([[[np.interp(-vt, -cb[:, 1], cb[:, 0]), vt]], cb[k + 1:]])
        e = {}
        for name, v in back.items():
            if name != "cb":
                e[name] = v
                continue
            e["cb"] = top
            if sd == "r":
                e["vent_top"] = line(top[-1], (top[-1][0] - ven, vt - 0.034))
                e["vent"] = line((top[-1][0] - ven, vt - 0.034), (low[-1][0] - ven, hem))
                e["vent_hem"] = line((low[-1][0] - ven, hem), low[-1])
            else:
                e["vent"] = low
        # the under flap of the vent is on the wearer's right and lies inside the left
        g.add(Piece(f"back_{sd}", e, torso(sg, 0.0 if sd == "r" else 0.004, "back"), layer=vents(sd == "l"), **cloth))
        g.add(Piece(f"side_{sd}", side, torso(sg, 0.0, "side"), **cloth))
        g.add(Piece(f"front_{sd}", front, torso(sg, off, "front"), layer=fronts(sg), **{**cloth, "bend": cloth["bend"] * 2.6}))
        g.sew((f"back_{sd}", "side"), (f"side_{sd}", "back", False))
        g.sew((f"side_{sd}", "front"), (f"front_{sd}", "side", False))
        g.sew((f"back_{sd}", "shoulder"), (f"front_{sd}", "shoulder", False))
    g.sew(("back_l", "cb"), ("back_r", "cb"))
    # --- the collar's stand: the part inside the roll. The fall and the lapels are turned over it afterwards (dress.py)
    fp = g.pieces["front_l"]
    ln, lb = length(fp.edges["neck"]) + length(fp.edges["gorge_in"]), length(back["neck"])
    stand = 0.030
    Ls = ln + lb
    foot = line((0, 0), (Ls, 0), n=80)
    rl = curve((0, stand), (0.45 * Ls, stand * 0.97), (0.80 * Ls, stand * 0.66), (Ls + 0.002, 0.005), start=(1, 0))
    mir = lambda P: P * [-1, 1]                                # noqa: E731
    ce = dict(neck_l=foot, end_l=line((Ls, 0), rl[-1]), roll=np.vstack([rl[::-1], mir(rl)[1:]]),
              end_r=mir(line((Ls, 0), rl[-1]))[::-1], neck_r=mir(foot)[::-1])
    ny = w.over_shoulder(nw, zc)
    nap = w.neck + 0.018

    def stand_place(P):
        a = np.abs(P[:, 0]) / Ls
        sg = np.where(P[:, 0] < 0, -1, 1)
        front_y = float(w.J["neck_01"][1]) - 0.105
        K = np.array([[0.0, 0.092, nap], [0.052, 0.080, nap + 0.002], [nw + 0.012, 0.020, ny[2] + 0.012],
                      [nw + 0.012, front_y + 0.035, ny[2] - 0.035], [nw - 0.005, front_y - 0.010, ny[2] - 0.085]])
        ka = np.array([0, 0.45 * lb, lb, lb + 0.55 * ln, Ls]) / Ls
        c = np.stack([np.interp(a, ka, K[:, k]) for k in range(3)], 1)
        q = np.stack([sg * c[:, 0], c[:, 1], c[:, 2] + P[:, 1]], 1)
        t = (P[:, 1] / stand)[:, None]                         # round the back it stands against the shirt's collar
        r = ring_n(P[:, 0]) * (1 - t) + up_n(P[:, 0]) * t
        k = np.clip((np.abs(P[:, 0]) - reach) / 0.05, 0, 1)[:, None]
        return r * (1 - k) + q * k
    reach = lb + 0.042
    ring_n, up_n = w.neck_ring(collar_off)[0], w.neck_ring(collar_off, rise=stand, lean=0.006)[0]
    g.hold = [("stand", lambda P: np.abs(P[:, 0]) <= reach)]
    g.add(Piece("stand", ce, stand_place, **{**cloth, "bend": cloth["bend"] * 5}))
    g.info["stand"] = dict(length=Ls, back=lb, roll=rl.tolist())
    for sd in "lr":
        g.sew_runs(("stand", f"neck_{sd}", sd == "l"),
                   [(f"back_{sd}", "neck", False), (f"front_{sd}", "neck", False), (f"front_{sd}", "gorge_in", False)])
    # --- sleeves
    arm = length(arm_b) + length(arm_s) + length(arm_f)
    S, E, W = (w.J[f"{k3}_l"] for k3 in ("upperarm", "lowerarm", "hand"))
    total = np.linalg.norm(E - S) + np.linalg.norm(W - E) + 0.072
    bic = w.limb("upperarm_l", "lowerarm_l", 0.45) + sleeve_ease
    for sd in "lr":
        t, un = two_piece_sleeve(g, w, sd, arm, total, wrist, bic, cloth=cloth)
        # round the armhole from the back pitch: up the back, over the shoulder, down the front, and under the arm
        hole = [(f"back_{sd}", "armhole", True), (f"front_{sd}", "armhole", True), (f"side_{sd}", "armhole", True)]
        g.sew_runs(hole, t + [(un[0][0], "cap", False)])
    # --- finish
    g.fold_lines = []
    o, un = ("r", "l") if womens else ("l", "r")
    g.laps = [(f"front_{o}", f"front_{un}", lambda P: (P[:, 0] > half - 0.05) & (P[:, 1] < yb + 0.02)),
              ("back_l", "back_r", lambda P: (P[:, 0] < 0.06) & (P[:, 1] < vt + 0.005))]
    g.button_y = [yb - 0.018 - i * 0.105 for i in range(buttons)]
    g.info.update(half=half, button_y=g.button_y, chest_line=zc, waist=w.waist, seat=ys, hem=hem, break_y=yb, cf=half, shoulder_point=sh, armhole=arm,
                  sleeve_total=total,
                  lapel=dict(start=B0.tolist(), up=u.tolist(), out=n.tolist(), gorge=float(gorge), width=lapel, length=float(Lr)))
    return g
