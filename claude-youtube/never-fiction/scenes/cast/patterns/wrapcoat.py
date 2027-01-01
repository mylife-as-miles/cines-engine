"""A belted wrap coat in heavy wool, cut from photographs of a real one: dropped shoulder, wide two-piece sleeve with a
seam along the back of the arm, A-line skirt, side-back seams from armhole to hem, a centre back seam with a walking
vent, fronts that wrap one over the other, and a self belt that does all the shaping.

Drafted like the jacket, as one unrolled ring: s runs from the middle of the back (0) to the middle of the front
(half), y is height, and tape length over the shoulder above the chest line. Girths are given as girths of the finished
coat, because the coat stands away from the body and only its belt touches it. The belt is a ring of cloth of its own:
it is laid round the sewn coat slack and then drawn in by make_clothes.py, so the gathers over and under it are real.
"""
import numpy as np

from .cloth import Garment, Piece, curve, length, line
from .jacket import two_piece_sleeve

MELTON = dict(weight=520, warp=84, weft=82, shear=58, bend=20, stretch=1.5)


def wrap_coat(w, spacing=0.0135, chest=1.16, waist=1.08, skirt=1.56, hem=0.196, belt_at=0.648, belt_width=0.066, belt_slack=0.035,
              drop=0.044, armhole=0.535, wrap=0.125, lapel=0.130, neck_half=0.094, neck_drop=0.020, stand=0.040, collar_off=0.026, vent=0.33,
              across=0.335, front_share=0.375, bicep=0.440, wrist=0.305, sleeve_end=0.012, notch_drop=0.105, pad=0.012, break_up=0.060,
              belt=True, cloth=MELTON):
    """chest, waist, skirt: girths of the finished coat at the chest line, at the belt before it is tied, and at the hem.
    hem, belt_at: heights as shares of the wearer's own height. drop: how far past the shoulder joint the shoulder seam
    runs. armhole: its whole length; how deep it has to reach for that is found here. wrap: how far each front passes
    the middle. pad: room over the shoulders for what is worn under it."""
    g = Garment("coat", spacing)
    g.info = {}
    foot, tall = w.P[:, 2].min(), np.ptp(w.P[:, 2])
    hem, zb = foot + hem * tall, foot + belt_at * tall
    half, hw, hh = chest / 2, waist / 2, skirt / 2
    take, flare = half - hw, hh - hw
    nw = neck_half
    tip, sh = w.shoulder[0] - 0.006, w.shoulder[0] + drop
    bw, fw = across * half, front_share * half
    sf = half - fw

    def armholes(zc):
        """The three curves of the armhole, the neck's and the shoulder's points, for a chest line at this height."""
        fN, bN, _, _ = w.over_shoulder(nw, zc)
        fT, bT, _, _ = w.over_shoulder(tip, zc)
        yNb, yNf = zc + bN + pad, zc + fN + pad
        yTb, yTf = zc + bT + pad, zc + fT + pad
        fall = np.clip(((yNb - yTb) + (yNf - yTf)) / 2, 0.26 * (tip - nw), 0.48 * (tip - nw))      # one slope for both halves
        yTb, yTf = yNb - fall, yNf - fall
        run = (sh - tip) / (tip - nw)                          # past the shoulder the seam runs on down the arm, a little steeper
        ySb, ySf = yTb - 1.25 * run * fall, yTf - 1.25 * run * fall
        notch = zc + 0.080
        arm_b = curve((bw + 0.003, notch), (bw - 0.004, notch + 0.45 * (ySb - notch)), (sh, ySb), end=(0.16, 1))
        arm_s = curve((bw + 0.003, notch), (bw + 0.018, zc + 0.032), (bw + 0.060, zc + 0.002), ((bw + sf) / 2 + 0.025, zc - 0.002),
                      (sf - 0.004, zc + 0.022), start=(0.10, -1))
        arm_f = curve((sf - 0.004, zc + 0.022), (sf + 0.006, zc + 0.30 * (ySf - zc)), (sf + 0.008 + (half - sh - sf) * 0.45, zc + 0.62 * (ySf - zc)),
                      (half - sh, ySf), start=(0.30, 1), end=(-0.06, 1))
        return arm_b, arm_s, arm_f, yNb, yNf, yTb, yTf, ySb, ySf, notch
    lo, hi = zb + 0.02, w.armpit
    for _ in range(18):
        zc = (lo + hi) / 2
        lo, hi = (lo, zc) if sum(length(c) for c in armholes(zc)[:3]) < armhole else (zc, hi)
    arm_b, arm_s, arm_f, yNb, yNf, yTb, yTf, ySb, ySf, notch = armholes(zc)
    t_ = lambda v: v * take                                    # noqa: E731  shares of the little shaping at the belt
    f_ = lambda v: v * flare                                   # noqa: E731  shares of the skirt's flare
    zs = zb - 0.30 * (zb - hem)                                # a seam leaves the belt softly and is straight from here
    sh3 = lambda v: 0.27 * v                                   # noqa: E731  how much of the flare is there already

    # --- back
    cb = curve((0, yNb - neck_drop), (0.0, zc + 0.10), (0.002, zc), (t_(0.14), zb), (t_(0.14) - sh3(f_(0.07)), zs), (t_(0.14) - f_(0.07), hem))
    side_b = curve((bw + 0.003, notch), (bw - t_(0.06), zc - 0.05), (bw - t_(0.26), zb),
                   (bw - t_(0.26) + sh3(f_(0.27)), zs), (bw - t_(0.26) + f_(0.27), hem))
    back = dict(neck=curve((nw, yNb), (nw * 0.62, yNb - 0.78 * neck_drop), (0, yNb - neck_drop), start=(-0.75, -0.66), end=(-1, 0)),
                cb=cb, hem=line(cb[-1], side_b[-1]), side=side_b[::-1], armhole=arm_b,
                shoulder=curve((sh, ySb), (tip, yTb + 0.001), ((tip + nw) / 2, (yTb + yNb) / 2 + 0.001), (nw, yNb)))
    # --- side body
    s0 = curve((bw + 0.003, notch), (bw + t_(0.05), zc - 0.05), (bw + t_(0.22), zb),
               (bw + t_(0.22) - sh3(f_(0.22)), zs), (bw + t_(0.22) - f_(0.22), hem))
    s1 = curve((sf - 0.004, zc + 0.022), (sf - 0.006, zc - 0.05), (sf - t_(0.19), zb),
               (sf - t_(0.19) + sh3(f_(0.21)), zs), (sf - t_(0.19) + f_(0.21), hem))
    side = dict(back=s0, hem=line(s0[-1], s1[-1]), front=s1[::-1], armhole=arm_s[::-1])
    # --- front: wraps past the middle, and turns back in a wide lapel above the belt
    ov = wrap
    yb = zb + break_up
    edge_x = half + ov
    SNP, TIP = np.array([half - nw, yNf]), np.array([half - sh, ySf])
    along = (SNP - np.array([half - tip, yTf])) / np.linalg.norm(SNP - np.array([half - tip, yTf]))
    B0, R1 = np.array([edge_x, yb]), SNP + along * 0.024
    u = (R1 - B0) / np.linalg.norm(R1 - B0)
    n = np.array([u[1], -u[0]])
    n = n if n[0] > 0 else -n
    Lr = np.linalg.norm(R1 - B0)
    q = lambda a, b: B0 + u * a + n * b                        # noqa: E731
    gorge = Lr - notch_drop
    corner = q(gorge + 0.013, -0.026)
    s1f = curve((sf - 0.004, zc + 0.022), (sf + 0.0, zc - 0.05), (sf + t_(0.19), zb),
                (sf + t_(0.19) - sh3(f_(0.23)), zs), (sf + t_(0.19) - f_(0.23), hem))
    front = dict(side=s1f, hem=line(s1f[-1], (edge_x, hem)), edge=line((edge_x, hem), (edge_x, yb)),
                 roll=line(B0, q(gorge, 0)), gorge_in=line(q(gorge, 0), corner),
                 neck=curve(corner, corner + (SNP - corner) * 0.5 + np.array([0.004, 0]), SNP),
                 shoulder=curve(SNP, (SNP + [half - tip, yTf]) / 2 + np.array([0, 0.002]), (half - tip, yTf + 0.001), TIP),
                 armhole=arm_f[::-1])

    # --- arrangement: a cone below the chest, every panel at its own width, so nothing starts squeezed or stretched
    ring = w.tube(w.crotch, zc + 0.02, half)
    X = lambda e, y: np.interp(-y, -e[:, 1], e[:, 0])          # noqa: E731  a seam's place at a height
    Wb = lambda y: X(side_b, y) - X(cb, y)                     # noqa: E731
    Ws = lambda y: X(s1, y) - X(s0, y)                         # noqa: E731
    Wf = lambda y: half - X(s1f, y)                            # noqa: E731
    H = lambda y: Wb(y) + Ws(y) + Wf(y)                        # noqa: E731
    start = dict(back=lambda y: -X(cb, y), side=lambda y: Wb(y) - X(s0, y), front=lambda y: Wb(y) + Ws(y) - X(s1f, y))

    def torso(sign, off, piece):
        def go(P):
            y = P[:, 1]
            t = np.clip((zc - 0.02 - y) / 0.05, 0, 1)
            h = H(np.minimum(y, zc - 0.02))
            s = P[:, 0] * (1 - t) + (P[:, 0] + start[piece](y)) * half / h * t
            out = off + t * (h - half) / np.pi
            xy = ring(s, out)
            return np.stack([sign * xy[:, 0], xy[:, 1], y], 1)
        return go

    def fronts(sign):
        """The wearer's right front laps over the left."""
        over = sign < 0

        def layer(P):
            lap = np.clip((P[:, 0] - (half - wrap - 0.02)) / 0.03, 0, 1) * np.clip((yb + 0.16 - P[:, 1]) / 0.08, 0, 1)
            return (0.011 * lap, np.full(len(P), 1.0)) if over else (np.zeros(len(P)), np.where(lap > 0.5, 0.004, 1.0))
        return layer

    vt, ven = hem + vent, 0.045

    def vents(left):
        def layer(P):
            lap = np.clip((0.06 - P[:, 0]) / 0.02, 0, 1) * (P[:, 1] < vt + 0.01)
            return (0.007 * lap, np.full(len(P), 1.0)) if left else (np.zeros(len(P)), np.full(len(P), 1.0))
        return layer
    at = np.array([np.interp(-vt, -cb[:, 1], cb[:, 0]), vt])
    upper, lower = np.vstack([cb[cb[:, 1] > vt + 1e-4], at]), np.vstack([at, cb[cb[:, 1] < vt - 1e-4]])
    for sd, sg, off in (("l", 1, 0.004), ("r", -1, 0.014)):
        e = {}
        for name, v in back.items():
            if name != "cb" or not vent:                       # vent=0: one plain seam down to the hem
                e[name] = v
                continue
            e["cb"] = upper
            if sd == "r":                                      # the under flap, inside the left one
                e["vent_top"] = line(at, (at[0] - ven, vt - 0.030))
                e["vent"] = line((at[0] - ven, vt - 0.030), (lower[-1][0] - ven, hem))
                e["vent_hem"] = line((lower[-1][0] - ven, hem), lower[-1])
            else:
                e["vent"] = lower
        g.add(Piece(f"back_{sd}", e, torso(sg, 0.0 if sd == "r" else 0.004, "back"), layer=vents(sd == "l") if vent else None, **cloth))
        g.add(Piece(f"side_{sd}", side, torso(sg, 0.002, "side"), **cloth))
        g.add(Piece(f"front_{sd}", front, torso(sg, off, "front"), layer=fronts(sg), **{**cloth, "bend": cloth["bend"] * 2.0}))
        g.sew((f"back_{sd}", "side"), (f"side_{sd}", "back", False))
        g.sew((f"side_{sd}", "front"), (f"front_{sd}", "side", False))
        g.sew((f"back_{sd}", "shoulder"), (f"front_{sd}", "shoulder", False))
    g.sew(("back_l", "cb"), ("back_r", "cb"))

    # --- the collar's stand; its fall and the lapels are turned over it afterwards
    fp = g.pieces["front_l"]
    ln, lb = length(fp.edges["neck"]) + length(fp.edges["gorge_in"]), length(back["neck"])
    Ls = ln + lb
    edge = line((0, 0), (Ls, 0), n=80)
    rl = curve((0, stand), (0.45 * Ls, stand * 0.95), (0.80 * Ls, stand * 0.58), (Ls + 0.002, 0.005), start=(1, 0))
    mir = lambda P: P * [-1, 1]                                # noqa: E731
    ce = dict(neck_l=edge, end_l=line((Ls, 0), rl[-1]), roll=np.vstack([rl[::-1], mir(rl)[1:]]),
              end_r=mir(line((Ls, 0), rl[-1]))[::-1], neck_r=mir(edge)[::-1])
    ny = w.over_shoulder(nw, zc)
    nap = w.neck + 0.014
    reach = lb + 0.030
    ring_n, up_n = w.neck_ring(collar_off)[0], w.neck_ring(collar_off, rise=stand, lean=0.005)[0]

    def stand_place(P):
        a = np.abs(P[:, 0]) / Ls
        sg = np.where(P[:, 0] < 0, -1, 1)
        fy = float(w.J["neck_01"][1]) - 0.105
        K = np.array([[0.0, 0.092, nap], [0.056, 0.080, nap + 0.002], [nw + 0.014, 0.020, ny[2] + 0.012],
                      [nw + 0.012, fy + 0.035, ny[2] - 0.035], [nw - 0.005, fy - 0.010, ny[2] - 0.085]])
        ka = np.array([0, 0.45 * lb, lb, lb + 0.55 * ln, Ls]) / Ls
        c = np.stack([np.interp(a, ka, K[:, k]) for k in range(3)], 1)
        far = np.stack([sg * c[:, 0], c[:, 1], c[:, 2] + P[:, 1]], 1)
        t = (P[:, 1] / stand)[:, None]
        r = ring_n(P[:, 0]) * (1 - t) + up_n(P[:, 0]) * t
        k = np.clip((np.abs(P[:, 0]) - reach) / 0.06, 0, 1)[:, None]
        return r * (1 - k) + far * k
    g.hold = [("stand", lambda P: np.abs(P[:, 0]) <= reach)]
    g.add(Piece("stand", ce, stand_place, **{**cloth, "bend": cloth["bend"] * 5}))
    g.info["stand"] = dict(length=Ls, back=lb, roll=rl.tolist())
    for sd in "lr":
        g.sew_runs(("stand", f"neck_{sd}", sd == "l"),
                   [(f"back_{sd}", "neck", False), (f"front_{sd}", "neck", False), (f"front_{sd}", "gorge_in", False)])

    # --- sleeves
    arm = length(arm_b) + length(arm_s) + length(arm_f)
    S, E, Wr = (w.J[f"{k3}_l"] for k3 in ("upperarm", "lowerarm", "hand"))
    down = drop - 0.012                                        # where the cap's top lies on the arm, below the joint
    total = np.linalg.norm(E - S) + np.linalg.norm(Wr - E) + sleeve_end - down
    for sd in "lr":
        t, un = two_piece_sleeve(g, w, sd, arm, total, wrist, bicep, ease=0.004, shift=0.026, cloth=cloth, top_at=-down)
        hole = [(f"back_{sd}", "armhole", True), (f"front_{sd}", "armhole", True), (f"side_{sd}", "armhole", True)]
        g.sew_runs(hole, t + [(un[0][0], "cap", False)])

    # --- the belt: a closed ring laid slack round the coat, drawn in later
    if belt:
        off = (H(zb) - half) / np.pi + belt_slack
        L0 = 2 * half + 2 * np.pi * off
        b2 = belt_width / 2

        def belt_place(P):
            xy = ring(P[:, 0] * half / (L0 / 2 + 0.004), np.full(len(P), off))
            return np.stack([xy[:, 0], xy[:, 1], zb + P[:, 1]], 1)
        e = dict(low=line((-L0 / 2, -b2), (L0 / 2, -b2)), end_l=line((L0 / 2, -b2), (L0 / 2, b2)),
                 up=line((L0 / 2, b2), (-L0 / 2, b2)), end_r=line((-L0 / 2, b2), (-L0 / 2, -b2)))
        g.add(Piece("belt", e, belt_place, **{**cloth, "weight": cloth["weight"] * 1.8, "bend": cloth["bend"] * 2.2, "spacing": spacing * 0.95}))
        g.sew(("belt", "end_l"), ("belt", "end_r", False))
        g.hold.append("belt")
        g.info["belt"] = dict(length=L0, width=belt_width)
    # --- what finish.py needs to know
    g.fold_lines = []
    g.laps = [("front_r", "front_l", lambda P: (P[:, 0] > half - wrap - 0.02) & (P[:, 1] < yb + 0.02)),
              ("back_l", "back_r", lambda P: (P[:, 0] < 0.07) & (P[:, 1] < vt + 0.005))]
    g.info.update(half=half, chest_line=zc, armpit=w.armpit, waist=zb, hem=hem, break_y=yb, cf=half, shoulder_point=sh, armhole=arm, sleeve_total=total,
                  vent=vt, wrap=wrap, tall=tall, back_neck=yNb - neck_drop, side_x=float(X(s0, zb)), side_f=float(X(s1f, zb)),
                  lapel=dict(start=B0.tolist(), up=u.tolist(), out=n.tolist(), gorge=float(gorge), width=lapel, length=float(Lr)))
    return g
