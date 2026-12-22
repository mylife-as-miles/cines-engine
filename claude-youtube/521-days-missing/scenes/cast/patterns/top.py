"""Shirts, blouses, T-shirts, jumpers and cardigans: a straight body with set-in one-piece sleeves, drawn on the same
unrolled ring as the jacket (s from the middle back round to the middle front, y height, tape length over the shoulder).
"""
import numpy as np

from .cloth import Garment, Piece, curve, length, line
from .jacket import sleeve_place

POPLIN = dict(weight=125, warp=82, weft=78, shear=45, bend=2.2, stretch=1.2)
JERSEY = dict(weight=170, warp=48, weft=36, shear=28, bend=1.6, stretch=0.8)
KNIT = dict(weight=290, warp=30, weft=22, shear=13, bend=1.7, stretch=0.7)
RIB = dict(weight=330, warp=46, weft=22, shear=22, bend=8.0, stretch=0.7)


def neck_girth(w):
    J = w.J
    a, b = J["neck_01"], J["head"]
    d = (b - a) / np.linalg.norm(b - a)
    c = a + d * 0.045
    q = w.P - c
    s = (np.abs(q @ d) < 0.007) & (np.linalg.norm(q, axis=1) < 0.13) & (w.arm < 0.3)
    u = np.cross(d, [0, 1, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
    u /= np.linalg.norm(u)
    from .wearer import hull, perimeter
    return perimeter(hull(np.stack([q[s] @ u, q[s] @ np.cross(d, u)], 1)))


def one_piece_sleeve(g, w, side, armhole, bicep, wrist, total, ease=0.02, cuff=None, cloth=POPLIN, cuff_cloth=None, bend_in=0.012):
    """cuff: (girth, height) of a band the sleeve end is gathered into."""
    b, wr = bicep / 2, wrist / 2
    want = armhole * (1 + ease)

    def cap(ch):
        return curve((-b, 0), (-0.80 * b, 0.15 * ch), (-0.50 * b, 0.66 * ch), (-0.14 * b, 0.985 * ch), (0.10 * b, 0.99 * ch),
                     (0.45 * b, 0.70 * ch), (0.78 * b, 0.13 * ch), (b, 0), start=(1, 0.10), end=(1, -0.04))
    lo, hi = 0.03, 0.24
    for _ in range(40):
        ch = (lo + hi) / 2
        lo, hi = (ch, hi) if length(cap(ch)) < want else (lo, ch)
    cp = cap(ch)
    end = -(total - ch) + (cuff[1] if cuff else 0)
    ye = end * 0.47
    m = (b + wr) / 2
    fr = curve((b, 0), (b * 0.965, ye * 0.4), (m + 0.004, ye), (wr, end))
    bk = curve((-b, 0), (-b * 0.965, ye * 0.4), (-m - 0.004, ye), (-wr, end))
    at = sleeve_place(w, side, bicep, ch)
    wide = lambda y: np.interp(y, [end, ye, 0], [2 * wr, 2 * m, 2 * b])      # noqa: E731

    def place(P):
        g_ = wide(P[:, 1])
        return at(P[:, 1], P[:, 0] / g_ * 2 * np.pi * 0.985, np.maximum(g_ / (2 * np.pi), 0.035) + 0.008)
    n = f"sleeve_{side}"
    g.add(Piece(n, dict(cap=cp, front=fr, hem=line(fr[-1], bk[-1]), back=bk[::-1]), place, **cloth))
    g.sew((n, "front"), (n, "back", False))
    if cuff:
        cg, hh = cuff
        c = f"cuff_{side}"
        rect = dict(top=line((cg / 2, 0), (-cg / 2, 0), n=60), back=line((-cg / 2, 0), (-cg / 2, -hh)), hem=line((-cg / 2, -hh), (cg / 2, -hh), n=60),
                    front=line((cg / 2, -hh), (cg / 2, 0)))

        def cuff_place(P):
            return at(P[:, 1] + end, P[:, 0] / cg * 2 * np.pi * 0.985, np.full(len(P), cg / (2 * np.pi) + 0.010))
        g.add(Piece(c, rect, cuff_place, **(cuff_cloth or cloth)))
        g.sew((c, "front"), (c, "back", False))
        g.sew((c, "top"), (n, "hem"))
    g.info[n] = dict(cap=ch, bicep=bicep, end=end, wrist=wrist)
    return (n, "cap")


def top(w, name="top", spacing=0.013, chest_ease=0.12, waist_ease=0.14, hip_ease=0.10, hem=None, neck=None, collar=None, front_low=0.0, back_drop=0.018,
        stand=0.0, stand_fit=1.0, opening=None, vneck=None, arm_ease=0.07, arm_drop=0.012, shoulder=0.0, wrist=0.22, cuff=None, hem_band=None, rib=RIB,
        sleeve_length=None, pad=0.005, gather=0.02, cloth=POPLIN, stand_cloth=None, tuck=False, sleeves=True, neck_stays=False,
        neck_seat=None, round_front=0.0):
    """neck: half the neck opening at the shoulder. front_low: how far the front neck lies under the pit of the
    neck; or collar: dict(off, low, lean, apart) for a stiff collar stand,
    which is set round the neck (Wearer.neck_ring) and not left to the solver; apart: how far its ends stand open. stand: height of a band sewn to the neck (a shirt's collar stand, a T-shirt's rib), stand_fit: its length
    against the neck edge. sleeves=False leaves the armholes open, for a shirt whose sleeves a jacket hides. opening: None (closed front) or the overlap past the middle front (negative: a gap).
    neck_seat: the back neck edge is set round the base of the neck this far off it, and stays there. round_front: radius
    of an open front's lower corner. vneck: height where a V begins, for a cardigan. hem_band: (girth against the hem, height)."""
    g = Garment(name, spacing)
    g.info = {}
    ng = neck_girth(w)
    nw = ng / 5.2 if neck is None else neck
    zc = w.armpit - arm_drop
    half = w.girth(w.armpit) / 2 + chest_ease / 2
    zh = w.crotch if hem is None else hem
    zw = w.waist
    hipz = max(zh, w.seat)
    wh, hh = w.girth(zw) / 2 + waist_ease / 2, w.girth(hipz) / 2 + hip_ease / 2
    sh = w.shoulder[0] + shoulder
    fN, bN, _, _ = w.over_shoulder(nw, zc)
    fS, bS, _, _ = w.over_shoulder(sh - 0.02, zc)
    yNb, yNf, ySb, ySf = zc + bN + pad, zc + fN + pad, zc + bS + pad, zc + fS + pad
    fd = yNf - (zc + w.down_front(zc, w.pit) + pad) + front_low
    nf_at = lambda f: curve((half - nw, yNf), (half - nw * 0.80, yNf - f * 0.62), (half - nw * 0.40, yNf - f * 0.95), (half, yNf - f),  # noqa: E731
                            start=(0.10, -1), end=(1, 0))
    ring_n = None
    if collar is not None:                                     # a buttoned collar: the neck edge is as long as its seat
        apart = collar.get("apart", 0.0)                       # worn open: the ends stand apart
        ring_n, Lr = w.neck_ring(collar.get("off", 0.009), collar.get("low", 0.012))
        up_n, Lu = w.neck_ring(collar.get("off", 0.009), collar.get("low", 0.012), rise=stand, lean=collar.get("lean", 0.003))
        Lr, Lu = Lr - apart, Lu - apart * 1.4
        lo, hi = 0.03, fd
        for _ in range(40):
            fd = (lo + hi) / 2
            lo, hi = (fd, hi) if length(nf_at(fd)) + length(curve((nw, yNb), (nw * 0.62, yNb - back_drop * 0.80), (0, yNb - back_drop))) < Lr else (lo, fd)
    q = half / 2
    dw, dh = (half - wh) / 2, (half - hh) / 2
    side = lambda sg: curve((q, zc), (q - sg * dw * 0.5, (zc + zw) / 2), (q - sg * dw, zw), (q - sg * dh, hipz), *([(q - sg * dh, zh)] if hipz - zh > 0.02 else [])) if hipz > zh - 1e-9 and zw - zh > 0.03 else \
        curve((q, zc), (q - sg * dw * 0.5, (zc + zw) / 2), (q - sg * dw, zw))  # noqa: E731
    sb, sf = side(1), side(-1)
    if zw - zh <= 0.03:
        zh = zw
    arm_b = curve((q, zc), (sh + 0.30 * (q - sh), zc + 0.030), (sh - 0.012, zc + 0.55 * (ySb - zc)), (sh, ySb), start=(-1, 0.05), end=(0.10, 1))
    fsh = half - sh
    arm_f = curve((q, zc), (fsh - 0.34 * (fsh - q), zc + 0.026), (fsh + 0.018, zc + 0.50 * (ySf - zc)), (fsh, ySf), start=(1, 0.05), end=(-0.12, 1))
    neck_b = curve((nw, yNb), (nw * 0.62, yNb - back_drop * 0.80), (0, yNb - back_drop), start=(-0.75, -0.55), end=(-1, 0))
    mir = lambda P: P * [-1, 1]                                                     # noqa: E731
    ring = w.tube(max(zh, w.crotch + 0.01), zc + 0.02, half)

    squash = (w.over_shoulder(nw, zc)[2] - zc) / (fN + 0.02)     # tape height to true height over the chest

    def meet(s, y, middle):
        """Where the hips are wider than the chest, draw a panel in toward its middle line: at the side seam the panels
        meet and do not overlap."""
        e = np.interp(-y, -sb[:, 1], sb[:, 0])
        return middle + (s - middle) * np.minimum(1, q / e)

    def low(y):
        return np.where(y > zc, zc + (y - zc) * squash, y)

    def body(off, middle=0.0):
        def go(P):
            s = np.where(P[:, 0] > 1.0, P[:, 0] - 2.0, P[:, 0])
            s = meet(s, P[:, 1], middle)
            xy = ring(s, np.full(len(P), off))
            Q = np.stack([xy[:, 0], xy[:, 1], low(P[:, 1])], 1)
            if neck_seat is not None and not middle:
                k = on_neck(P)
                Q[k] = w.neck_ring(neck_seat, 0.012)[0](P[k, 0] * length(neck_b) / nw)
            return Q
        return go

    def on_neck(P):
        L = np.vstack([neck_b, mir(neck_b)[::-1][1:]])
        a, d = L[:-1], np.diff(L, axis=0)
        t = np.clip(((P[:, None] - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
        return np.linalg.norm(P[:, None] - a - t[..., None] * d, axis=-1).min(1) < 1.5e-3
    back = dict(neck=np.vstack([neck_b, mir(neck_b)[::-1][1:]]), shoulder_r=line(mir(neck_b)[0], (-sh, ySb)), armhole_r=mir(arm_b)[::-1], side_r=mir(sb),
                hem=line(mir(sb)[-1], sb[-1], n=60), side_l=sb[::-1], armhole_l=arm_b, shoulder_l=line((sh, ySb), (nw, yNb)))
    g.add(Piece("back", back, body(0.0), **cloth))
    SNP, TIP = np.array([half - nw, yNf]), np.array([fsh, ySf])
    CF = np.array([half, yNf - fd])
    if opening is None:
        nf = nf_at(fd)
        F = lambda P: np.array([2 * half, 0]) + P * [-1, 1]                         # noqa: E731  mirrored across the middle front
        front = dict(neck=np.vstack([nf, F(nf)[::-1][1:]]), shoulder_r=line(F(SNP[None])[0], F(TIP[None])[0]), armhole_r=F(arm_f)[::-1], side_r=F(sf),
                     hem=line(F(sf)[-1], sf[-1], n=60), side_l=sf[::-1], armhole_l=arm_f, shoulder_l=line(TIP, SNP))
        g.add(Piece("front", front, body(0.0, half), **cloth))
        fronts = {"l": ("front", "_l"), "r": ("front", "_r")}
    else:
        ex = half + opening
        for sd, sg in (("l", 1), ("r", -1)):
            if vneck is None:
                nf = nf_at(fd)
                if opening <= 0:
                    nf = nf[nf[:, 0] <= ex]
                    nf[-1, 0] = ex
            else:
                nf = curve(SNP, (half - nw * 0.86, yNf - 0.45 * (yNf - vneck)), (ex, vneck), start=(0.10, -1), end=(0.10, -1))
            head = (ex, nf[-1][1] + 0.001)
            r = round_front
            piece = dict(side=sf, hem=line(sf[-1], (ex - r, zh)), edge=line((ex, zh + r), head))
            if r:                                                  # the corner belongs to the front edge
                a = np.linspace(0, np.pi / 2, 14)
                corner = np.stack([ex - r + r * np.sin(a), zh + r - r * np.cos(a)], 1)
            if np.linalg.norm(nf[-1] - head) > 0.004:              # the button stand runs on past the collar
                piece["ext"] = line(head, nf[-1])
            else:
                piece["edge"] = line((ex, zh + r), nf[-1])
            if r:
                piece["edge"] = np.vstack([corner, piece["edge"][1:]])
            piece.update(neck=nf[::-1], shoulder=line(SNP, TIP), armhole=arm_f[::-1])
            over = sg > 0

            def pl(P, sg=sg, over=over):
                xy = ring(meet(P[:, 0], P[:, 1], half), 0.010 * np.clip((P[:, 0] - half + 0.06) / 0.04, 0, 1) * over)
                return np.stack([sg * xy[:, 0], xy[:, 1], low(P[:, 1])], 1)

            def lay(P, over=over):
                lap = np.clip((P[:, 0] - (half - 0.03)) / 0.012, 0, 1) * np.clip((yNf - fd - 0.03 - P[:, 1]) / 0.03, 0, 1) if opening > 0 else np.zeros(len(P))
                return (0.007 * lap, np.full(len(P), 1.0)) if over else (np.zeros(len(P)), np.where(lap > 0, 0.002, 1.0))
            g.add(Piece(f"front_{sd}", piece, pl, layer=lay, **cloth))
        fronts = {"l": ("front_l", ""), "r": ("front_r", "")}
    for sd in "lr":
        f, x = fronts[sd]
        # the mirrored half of a one-piece panel runs the other way
        same = opening is None
        g.sew(("back", f"side_{sd}"), (f, f"side{x}", same or sd == "r"))
        g.sew(("back", f"shoulder_{sd}"), (f, f"shoulder{x}", same or sd == "r"))
    # --- sleeves
    arm = length(arm_b) + length(arm_f)
    S, E, W = (w.J[f"{k}_l"] for k in ("upperarm", "lowerarm", "hand"))
    total = (np.linalg.norm(E - S) + np.linalg.norm(W - E) + 0.055 if sleeve_length is None else sleeve_length) - shoulder
    bic = w.limb("upperarm_l", "lowerarm_l", 0.45) + arm_ease
    for sd in "lr" if sleeves else "":
        cp = one_piece_sleeve(g, w, sd, arm, bic, wrist, total, ease=gather, cuff=cuff, cloth=cloth, cuff_cloth=rib if hem_band else None)
        f, x = fronts[sd]
        # from the underarm up the back to the shoulder, and down the front to the underarm
        hole = [("back", f"armhole_{sd}", sd == "l"), (f, f"armhole{x}", (sd == "r") if opening is None else True)]
        g.sew_runs(hole, [(*cp, True)])
    # --- neck band
    if stand:
        nb, nfr = length(neck_b), length(nf)
        L = (nb + nfr) * stand_fit
        g.info["stand_length"] = L
        g.info["stand"] = dict(length=L, back=nb * stand_fit, roll=[[0, stand], [L - 0.006 if opening is not None else L, stand]])
        if opening is None:
            st = dict(foot=line((-L, 0), (L, 0), n=160), end=line((L, 0), (L, stand)), roll=line((L, stand), (-L, stand), n=160), start=line((-L, stand), (-L, 0)))
        else:
            st = dict(foot=line((-L, 0), (L, 0), n=160), end=curve((L, 0), (L + 0.001, stand * 0.4), (L - 0.006, stand), start=(0.3, 1)),
                      roll=line((L - 0.006, stand), (-L + 0.006, stand), n=160), start=curve((-L + 0.006, stand), (-L - 0.001, stand * 0.4), (-L, 0), end=(0.3, -1)))
        N0 = w.J["neck_01"]
        zb, zf = w.neck + 0.004, w.neck - 0.055
        rr = max(ng / (2 * np.pi) + 0.016, L / np.pi - 0.002)

        def stand_place(P):
            a = P[:, 0] / L * np.pi                                                # 0 at the middle back
            f = (1 - np.cos(a)) / 2
            r = rr + 0.012 * (1 - P[:, 1] / max(stand, 1e-6))
            return np.stack([r * np.sin(a), N0[1] + 0.004 + r * np.cos(a) - 0.012 * f, zb + (zf - zb) * f + P[:, 1]], 1)

        if ring_n is not None:
            def stand_place(P):  # noqa: F811
                t = (P[:, 1] / stand)[:, None]
                return ring_n(P[:, 0] / L * Lr) * (1 - t) + up_n(P[:, 0] / L * Lu) * t
            g.hold = ["stand"]
        g.add(Piece("stand", st, stand_place, **{**(stand_cloth or cloth), **({} if stand_cloth else {"bend": cloth["bend"] * 8})}))
        if opening is None:
            # start at the middle front, round the wearer's right, the back, and the left
            g.pieces["front"].cut_edge("neck", [0.5])
            g.sew_runs(("stand", "foot"), [("front", "neck.1", True), ("back", "neck", False), ("front", "neck.0", True)])
            g.sew(("stand", "start"), ("stand", "end", False))
        else:
            g.sew_runs(("stand", "foot"), [("front_r", "neck", True), ("back", "neck", False), ("front_l", "neck", False)])
    # --- a ribbed hem band
    if hem_band:
        fac, bh = hem_band
        lb = 2 * sb[-1][0]
        if opening is None:
            raise NotImplementedError("a band on a closed hem")
        lf = ex - sf[-1][0]
        Lb = (lb / 2 + lf) * fac
        bd = dict(top=line((Lb, 0), (-Lb, 0), n=160), start=line((-Lb, 0), (-Lb, -bh)), hem=line((-Lb, -bh), (Lb, -bh), n=160), end=line((Lb, -bh), (Lb, 0)))

        def band_place(P):
            xy = ring(P[:, 0] / fac, 0.004)
            return np.stack([xy[:, 0], xy[:, 1], zh + P[:, 1]], 1)
        g.add(Piece("hem_band", bd, band_place, **rib))
        g.sew_runs(("hem_band", "top"), [("front_l", "hem", False), ("back", "hem", False), ("front_r", "hem", True)])
    g.pins = [(p, "hem") for p in g.pieces if p in ("back", "front", "front_l", "front_r")] if tuck else []
    if neck_seat is not None:
        g.hold = [("back", on_neck)]
    if neck_stays:                                             # a soft neckline that keeps its place while the arms pull
        g.pins += [("back", "neck")] + ([("front", "neck.0"), ("front", "neck.1")] if stand and opening is None else [])
    g.fold_lines = []
    g.laps = [("front_l", "front_r", lambda P: (P[:, 0] > half - 0.035))] if opening and opening > 0 else []
    g.info.update(half=half, hem=zh, neck=nw, neck_girth=ng, cf_neck=[half, float(yNf - fd)], opening=opening, chest_line=zc, armhole=arm)
    return g
