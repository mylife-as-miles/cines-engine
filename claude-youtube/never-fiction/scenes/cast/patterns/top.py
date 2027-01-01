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


def hood_panels(g, w, run, cloth, high=0.345, rise=0.012, down=True):
    """A hood of two halves with a seam over the middle of the head, sewn while it stands up round the head (hood_down lays
    it on the back). run: half the neck edge it is sewn to. In the flat x goes from the back (0) to the face, y up."""
    def halves(d):
        F, A, T = np.array([d, -0.010]), np.array([0.012, 0.0]), np.array([d - 0.012, high])
        neck = curve(F, (0.55 * d, -0.021), A)
        seam = curve(A, (-0.004, 0.25 * high), (-0.006, 0.50 * high), (0.016, 0.76 * high), (0.070, 0.945 * high), (0.140, 1.003 * high), T,
                     start=(-0.10, 1), end=(1, -0.02))
        return dict(neck=neck, seam=seam, face=curve(T, (d - 0.004, 0.5 * high), F))
    lo, hi = 0.15, 0.45
    for _ in range(40):
        d = (lo + hi) / 2
        lo, hi = (d, hi) if length(halves(d)["neck"]) < run else (lo, d)
    e = halves(d)
    skull = w.P[w.head > 0.6]
    yh, yn = float(np.percentile(skull[:, 1], 99.5)), float(w.J["neck_01"][1]) + 0.052

    def place(sg):
        def go(P):
            x, y = P[:, 0], P[:, 1]
            u, v = np.clip(x / d, 0, 1), np.clip(y / high, 0, 1)
            wide = np.interp(y, [0, 0.08, 0.18, 0.30], [0.074, 0.096, 0.114, 0.114])
            wide = wide * np.sqrt(1 - (1 - np.clip(u / 0.42, 0, 1)) ** 2.4) * np.sqrt(1 - np.clip((v - 0.62) / 0.42, 0, 0.985) ** 2.4)
            back = np.interp(y, [0, 0.10, 0.20, high], [yn + 0.018, yh + 0.032, yh + 0.038, yh + 0.005])
            fall = -0.072 * u * u * (3 - 2 * u)
            return np.stack([sg * np.maximum(wide, 0.003), back - x, w.neck + rise + fall * (1 - 0.4 * v) + y * 1.06], 1)
        return go
    lay = lying(w, e, rise) if down else None
    for sd, sg in (("l", 1), ("r", -1)):
        g.add(Piece(f"hood_{sd}", e, (lambda P, sg=sg: lay(P) * [sg, 1, 1]) if down else place(sg), **cloth))
    g.pieces["front"].cut_edge("neck", [0.5])                      # both run from the wearer's left shoulder to the right one
    g.pieces["back"].cut_edge("neck", [0.5])
    g.sew_runs(("hood_l", "neck"), [("front", "neck.0", False), ("back", "neck.0", True)])
    g.sew_runs(("hood_r", "neck"), [("front", "neck.1", True), ("back", "neck.1", False)])
    g.sew(("hood_l", "seam"), ("hood_r", "seam"))
    g.info["hood"] = dict(deep=float(d), high=high)


def lying(w, e, rise):
    """Where a hood lies that has been pushed back: from the neck seam it stands up two fingers, falls over, runs down the
    back to the crown, turns there and comes up again outside, its front edge a ring round the neck. For the left half."""
    from scipy.spatial import cKDTree
    neck, seam = np.asarray(e["neck"]), np.asarray(e["seam"])
    F = neck[0]
    # every point of the flat half by its turn about the throat (0: the neck edge, 90 degrees: the face edge), and how far
    # out it is on the way to the seam down the middle
    q = F - seam
    th, far = np.arctan2(-q[:, 1], q[:, 0]), np.hypot(*q.T)
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(seam, axis=0), axis=1))]
    o = np.argsort(th)
    th, far, along = th[o], far[o], along[o]
    N = np.zeros_like(w.P)
    f = np.cross(w.P[w.F[:, 1]] - w.P[w.F[:, 0]], w.P[w.F[:, 2]] - w.P[w.F[:, 0]])
    for k in range(3):
        np.add.at(N, w.F[:, k], f)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    m = (w.head < 0.3) & (w.arm < 0.9)
    body, N = w.P[m], N[m]
    tree = cKDTree(body)
    C = np.array([0.0, float(w.J["neck_01"][1]) + 0.014])
    turns = np.linspace(0, np.pi, 33)
    lines, outs = [], []
    for a in turns:                                                # down over the body from every place on the neck edge
        d, t = np.array([np.sin(a), np.cos(a), 0.0]), a / np.pi
        z = w.neck + rise - 0.072 * t * t * (3 - 2 * t)
        v = w.P - [*C, 0]
        m = (np.abs(w.P[:, 2] - z) < 0.012) & (v @ d > 0.97 * np.hypot(v[:, 0], v[:, 1])) & (np.hypot(v[:, 0], v[:, 1]) < 0.15)
        p = np.array([*C, z]) + d * ((np.percentile(v[m] @ d, 80) if m.any() else 0.070) + 0.006)
        L, n_ = [p], [d]
        for _ in range(34):
            n = N[tree.query(p, k=14)[1]].mean(0)
            n /= np.linalg.norm(n)
            g_ = 0.45 * d - [0, 0, 1.0]
            g_ = g_ - n * (g_ @ n)
            p = p + 0.01 * g_ / max(np.linalg.norm(g_), 1e-6)
            p = p - n * ((p - body[tree.query(p, k=14)[1]].mean(0)) @ n - 0.005)
            L.append(p)
            n_.append(n)
        lines.append(L)
        outs.append(n_)
    lines, outs = np.array(lines), np.array(outs)
    for _ in range(6):                                             # one smooth surface
        for A in (lines, outs):
            A[1:-1] = 0.25 * A[:-2] + 0.5 * A[1:-1] + 0.25 * A[2:]
    outs /= np.linalg.norm(outs, axis=2, keepdims=True)

    def at(A, i, s):
        i0, k = np.clip(int(i), 0, len(A) - 2), np.clip(s / 0.01, 0, A.shape[1] - 1.001)
        k0 = int(k)
        rows = A[i0:i0 + 2, k0] * (1 - k + k0) + A[i0:i0 + 2, k0 + 1] * (k - k0)
        return rows[0] * (1 - i + i0) + rows[1] * (i - i0)

    def go(P):
        out = np.zeros((len(P), 3))
        for j, (x, y) in enumerate(P):
            dx, dy = F[0] - x, y - F[1]
            t = np.arctan2(dy, dx)
            a = np.clip(1 - np.hypot(dx, dy) / np.interp(t, th, far), 0, 1)        # 0 on the seam down the middle, 1 at the throat
            whole = max((1 - a) * along[-1], 1e-4)
            up = min(0.030, 0.16 * whole)
            low = max((whole - 2 * up - 0.030) / 2, 0.0)
            K = np.array([[0, 0.0], [-up, 0.004], [-up + 0.003, 0.014], [low, 0.014], [low + 0.007, 0.022], [low, 0.031], [0.0, 0.031]])
            c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
            l = np.interp(t, th, along) / along[-1] * c[-1]
            s_, o_ = np.interp(l, c, K[:, 0]), np.interp(l, c, K[:, 1])
            i, d, b = a * (len(turns) - 1), np.array([np.sin(a * np.pi), np.cos(a * np.pi), 0.0]), np.clip(s_ / 0.05, 0, 1)
            n = (1 - b) * d + b * at(outs, i, max(s_, 0))
            out[j] = at(lines, i, max(s_, 0)) + [0, 0, max(-s_, 0)] + n * o_
            out[j, 0] = max(out[j, 0], 0.0)
        return out
    return go


def hood_down(s, x, w, frames=29, grip=0.055):
    """The hand that pushes the hood back: it takes the middle of its front edge, draws it up over the head and lets it go
    a hand's breadth behind the neck, so that the crown hangs down the back as a bag and the front edge is its rim.
    s: the sewn garment, x: where it is now. Returns the points held and their path, frames x points x 3."""
    h = s.g.info["hood"]
    T = np.array([h["deep"] - 0.012, h["high"]])
    m = np.isin(s.vert_piece, [s.names.index("hood_l"), s.names.index("hood_r")])
    ids = np.flatnonzero(m & (np.linalg.norm(s.vert_uv - T, axis=1) < grip))
    P0 = x[ids]
    G0, C = P0.mean(0), np.array([0.0, float(w.J["neck_01"][1]) + 0.030, w.neck + 0.065])
    v = G0 - C
    r0, a0 = float(np.hypot(v[1], v[2])), float(np.degrees(np.arctan2(v[2], v[1])))
    out = []
    for t in np.linspace(0, 1, frames):
        e = t * t * (3 - 2 * t)
        a = a0 + (-16 - a0) * e
        up = np.clip((a + 10) / 75, 0, 1)                          # clear of the crown while it passes over it, close to the back at the end
        up = up * up * (3 - 2 * up)
        r = 0.205 * (1 - up) + max(r0, 0.325) * up
        r = r0 + (r - r0) * np.clip((a0 - a) / 15, 0, 1)
        q = np.radians(a - a0)
        R = np.array([[1, 0, 0], [0, np.cos(q), -np.sin(q)], [0, np.sin(q), np.cos(q)]])
        out.append(C + r * np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]) + [G0[0], 0, 0] + (P0 - G0) @ R.T)
    return ids, np.array(out)


def top(w, name="top", spacing=0.013, chest_ease=0.12, waist_ease=0.14, hip_ease=0.10, hem=None, neck=None, collar=None, front_low=0.0, back_drop=0.018,
        stand=0.0, stand_fit=1.0, opening=None, vneck=None, arm_ease=0.07, arm_drop=0.012, shoulder=0.0, wrist=0.22, cuff=None, hem_band=None, rib=RIB,
        sleeve_length=None, pad=0.005, gather=0.02, cloth=POPLIN, stand_cloth=None, tuck=False, sleeves=True, neck_stays=False,
        neck_seat=None, round_front=0.0, hood=None, past=0.055, slit=0.0):
    """neck: half the neck opening at the shoulder. front_low: how far the front neck lies under the pit of the
    neck; or collar: dict(off, low, lean, apart) for a stiff collar stand,
    which is set round the neck (Wearer.neck_ring) and not left to the solver; apart: how far its ends stand open. stand: height of a band sewn to the neck (a shirt's collar stand, a T-shirt's rib), stand_fit: its length
    against the neck edge. sleeves=False leaves the armholes open, for a shirt whose sleeves a jacket hides. opening: None (closed front) or the overlap past the middle front (negative: a gap).
    neck_seat: the back neck edge is set round the base of the neck this far off it, and stays there. round_front: radius
    of an open front's lower corner. vneck: height where a V begins, for a cardigan. hood: measures for
    hood_panels. slit: how far the side seams stay open above the hem. past: how far a long sleeve goes past the wrist joint. hem_band: (girth against the hem, height)."""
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
    def opened(e):
        """The side seams end above the hem; below that front and back hang each for themselves."""
        if not slit:
            return e
        out = {}
        for k, L in e.items():
            if not k.startswith("side_"):
                out[k] = L
                continue
            up = L[-1, 1] > L[0, 1]
            i = int(np.argmax(L[:, 1] > zh + slit)) if up else int(np.argmax(L[:, 1] < zh + slit))
            t = (zh + slit - L[i - 1, 1]) / (L[i, 1] - L[i - 1, 1])
            c = L[i - 1] + (L[i] - L[i - 1]) * t
            one, two = np.vstack([L[:i], c]), np.vstack([c, L[i:]])
            out.update({k.replace("side", "slit"): one, k: two} if up else {k: one, k.replace("side", "slit"): two})
        return out
    g.add(Piece("back", opened(back), body(0.0), **cloth))
    SNP, TIP = np.array([half - nw, yNf]), np.array([fsh, ySf])
    if opening is None:
        nf = nf_at(fd)
        F = lambda P: np.array([2 * half, 0]) + P * [-1, 1]                         # noqa: E731  mirrored across the middle front
        front = dict(neck=np.vstack([nf, F(nf)[::-1][1:]]), shoulder_r=line(F(SNP[None])[0], F(TIP[None])[0]), armhole_r=F(arm_f)[::-1], side_r=F(sf),
                     hem=line(F(sf)[-1], sf[-1], n=60), side_l=sf[::-1], armhole_l=arm_f, shoulder_l=line(TIP, SNP))
        g.add(Piece("front", opened(front), body(0.0, half), **cloth))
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
    total = (np.linalg.norm(E - S) + np.linalg.norm(W - E) + past if sleeve_length is None else sleeve_length) - shoulder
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
    if hood is not None:
        hood_panels(g, w, length(neck_b) + length(nf), cloth, **hood)
    # --- a ribbed hem band
    if hem_band:
        fac, bh = hem_band
        lb = 2 * sb[-1][0]
        lf = (half if opening is None else ex) - sf[-1][0]
        Lb = (lb / 2 + lf) * fac
        bd = dict(top=line((Lb, 0), (-Lb, 0), n=160), start=line((-Lb, 0), (-Lb, -bh)), hem=line((-Lb, -bh), (Lb, -bh), n=160), end=line((Lb, -bh), (Lb, 0)))

        def band_place(P):
            xy = ring(P[:, 0] / fac if opening is not None else P[:, 0] / Lb * half * 0.985, 0.004)
            return np.stack([xy[:, 0], xy[:, 1], zh + P[:, 1]], 1)
        g.add(Piece("hem_band", bd, band_place, **rib))
        if opening is None:                                        # a ring, closed at the middle front
            g.pieces["front"].cut_edge("hem", [0.5])
            g.sew_runs(("hem_band", "top"), [("front", "hem.1", True), ("back", "hem", False), ("front", "hem.0", True)])
            g.sew(("hem_band", "start"), ("hem_band", "end", False))
        else:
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
