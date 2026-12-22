"""Straight trousers cut to one body: two fronts, two backs with a seat seam, a waistband. The band is pinned to the
wearer; everything below it hangs. x runs across a panel from the middle of the body (0) to the side seam, y is height.
"""
import numpy as np

from .cloth import Garment, Piece, curve, length, line

SUITING = dict(weight=290, warp=86, weft=82, shear=60, bend=16, stretch=1.5)
COTTON = dict(weight=260, warp=84, weft=80, shear=55, bend=7, stretch=1.3)


def trousers(w, spacing=0.0135, top=None, hem=0.080, hem_width=0.215, knee_width=0.235, seat_ease=0.09, waist_ease=0.015,
             band=0.038, crease=True, drop=0.014, cloth=SUITING):
    """top: height of the band's lower edge. hem: height of the leg's end over the bare sole. widths are flat (half
    the girth). drop: how far the crotch of the cloth lies under the body's."""
    g = Garment("trousers", spacing)
    zt = min(w.waist - 0.02, w.crotch + 0.215) if top is None else top
    zc = w.crotch - drop
    hip = (w.girth(w.seat) + seat_ease) / 4
    wai = (w.girth(zt) + waist_ease) / 4
    thigh = max(w.limb("thigh_l", "calf_l", t, r=0.2) for t in (0.22, 0.28))
    zk = w.J["calf_l"][2] + 0.01
    fh, bh = hip - 0.008, hip + 0.008                                     # front and back quarters
    fx, bx = 0.052 * (hip / 0.27), 0.112 * (hip / 0.27)                   # crotch forks
    # widen the back fork if the thigh needs it
    need = thigh + 0.05 - (fh + fx + bh + bx)
    bx += max(need, 0)
    fk, bk, fhw, bhw = knee_width - 0.010, knee_width + 0.010, hem_width - 0.010, hem_width + 0.010
    zs = w.seat
    # the leg runs down its middle line, a little inside the middle of the thigh
    fm = (fh + 0.004 - fx) / 2 + 0.004
    bm = (bh + 0.004 - bx) / 2 + 0.010
    ys = lambda z: np.array([z])                                          # noqa: E731, F841
    fly_top = 0.006
    side_f = curve((wai * 1.0 + fly_top - 0.002, zt), (fh * 0.985, (zt + zs) / 2 + 0.02), (fh + 0.002, zs), (fm + (fh + fx) / 2 - 0.006, zc - 0.03),
                   (fm + fk / 2, zk), (fm + fhw / 2, hem))
    in_f = curve((-fx, zc), (fm - fk / 2 - 0.30 * ((fm - fk / 2) + fx), zc - 0.45 * (zc - zk)), (fm - fk / 2, zk), (fm - fhw / 2, hem))
    fork_f = curve((-fx, zc), (-0.30 * fx, zc + 0.020), (0.002, zc + 0.070), (fly_top, zt), start=(1, 0.12), end=(0.05, 1))
    front = dict(waist=line((fly_top, zt), side_f[0]), side=side_f, hem=line(side_f[-1], in_f[-1]), inseam=in_f[::-1], fork=fork_f)
    lean, lift = 0.034, 0.022                                             # the seat seam slopes and rises at the back
    bt = np.array([lean, zt + lift])
    bw = wai + 0.004
    side_b0 = np.array([lean + np.sqrt(max((bw + 0.020) ** 2 - lift ** 2, 0)), zt])
    side_b = curve(side_b0, (bh * 0.995 + 0.004, (zt + zs) / 2 + 0.02), (bh + 0.004, zs), (bm + (bh + bx) / 2 - 0.012, zc - 0.03),
                   (bm + bk / 2, zk), (bm + bhw / 2, hem))
    in_b = curve((-bx, zc - 0.006), (bm - bk / 2 - 0.26 * ((bm - bk / 2) + bx), zc - 0.45 * (zc - zk)), (bm - bk / 2, zk), (bm - bhw / 2, hem))
    fork_b = curve((-bx, zc - 0.006), (-0.42 * bx, zc + 0.014), (0.001, zc + 0.068), (lean * 0.5, (zc + 0.068 + zt + lift) / 2), bt, start=(1, 0.05))
    # a dart takes the extra 20 mm out of the back waist: here it is eased into the band
    back = dict(waist=line(bt, side_b0), side=side_b, hem=line(side_b[-1], in_b[-1]), inseam=in_b[::-1], fork=fork_b)
    # --- arrangement: a hip ring above, a tube round each leg below
    half = 2 * hip + 0.01
    ring = w.tube(w.crotch + 0.02, zt, half)
    H, K, A = (w.J[f"{n}_l"] for n in ("thigh", "calf", "foot"))
    axis = np.array([H + (H - K) * 0.5, H, K, A, A + (A - K) * 0.4])
    order = np.argsort(axis[:, 2])

    def widths(e_side, e_in, e_fork, y):
        lo = np.where(y < zc, np.interp(y, e_in[::-1, 1], e_in[::-1, 0]), np.interp(y, e_fork[:, 1], e_fork[:, 0]))
        return lo, np.interp(y, e_side[::-1, 1], e_side[::-1, 0])
    girth = lambda y: np.interp(y, [hem, zk, zc], [2 * hem_width, 2 * knee_width, fh + fx + bh + bx])  # noqa: E731

    def place(sg, isback):
        s_, i_, f_ = (side_b, in_b, fork_b) if isback else (side_f, in_f, fork_f)

        def go(P):
            x, y = P[:, 0], P[:, 1]
            lo, hi = widths(s_, i_, f_, y)
            u = np.clip((x - lo) / (hi - lo), -0.05, 1.05)                # 0 at the inside of the leg, 1 at the side seam
            c = np.stack([np.interp(y, axis[order, 2], axis[order, k]) for k in (0, 1)], 1)
            r = girth(y) / (2 * np.pi) + 0.012
            th = np.pi * (1 - u) * (1 if isback else -1)
            leg = np.stack([c[:, 0] + 0.012 + r * np.cos(th), c[:, 1] + r * np.sin(th), y], 1)
            s = half / 2 + (-1 if isback else 1) * (hi - x) / np.maximum(hi, 1e-6) * half / 2
            hipr = ring(np.clip(s, 0.0, half), 0.006)
            hp = np.stack([np.maximum(hipr[:, 0], 0.004), hipr[:, 1], y], 1)
            b = np.clip((y - (zc - 0.01)) / 0.09, 0, 1)[:, None]
            b = b * b * (3 - 2 * b)
            q = leg * (1 - b) + hp * b
            q[:, 0] = np.maximum(q[:, 0], 0.003)
            return q * [sg, 1, 1]
        return go
    fm_line = line((fm + 0.002, zc + 0.05), (fm, zk), (fm, hem + 0.0))
    bm_line = line((bm, zc - 0.06), (bm, zk), (bm, hem + 0.0))
    for sd, sg in (("l", 1), ("r", -1)):
        g.add(Piece(f"front_{sd}", front, place(sg, False), lines=dict(crease=fm_line) if crease else None, **cloth))
        g.add(Piece(f"back_{sd}", back, place(sg, True), lines=dict(crease=bm_line) if crease else None, **cloth))
        g.sew((f"front_{sd}", "side"), (f"back_{sd}", "side"))
        g.sew((f"front_{sd}", "inseam"), (f"back_{sd}", "inseam"))
    g.sew(("front_l", "fork"), ("front_r", "fork"))
    g.sew(("back_l", "fork"), ("back_r", "fork"))
    # --- waistband, one strip from the middle front round the wearer's left, the back and the right
    wb = 4 * wai + 0.006
    st = dict(foot=line((0, 0), (wb, 0), n=100), end=line((wb, 0), (wb, band)), top=line((wb, band), (0, band), n=100),
              start=line((0, band), (0, 0)))
    big = w.tube(zt - 0.01, zt + band, wb / 2)

    def band_place(P):
        s = wb / 2 - P[:, 0]                                              # from the middle back; starts at the front, left
        xy = big(s, 0.004)
        back_up = lift * np.clip(np.cos(np.pi * s / (wb / 2)) * 1.2, 0, 1)
        return np.stack([xy[:, 0], xy[:, 1], zt + P[:, 1] + back_up * 0.8], 1)
    g.add(Piece("band", st, band_place, **{**cloth, "bend": cloth["bend"] * 6}))
    g.sew(("band", "start"), ("band", "end", False))
    g.sew_runs(("band", "foot"), [("front_l", "waist", True), ("back_l", "waist", False), ("back_r", "waist", True), ("front_r", "waist", False)])
    g.hold = ["band"]                                                     # at its height from the first stitch on
    g.fold_lines = [(p, "crease", 62, 1.0, "out") for p in ("front_l", "front_r", "back_l", "back_r")] if crease else []
    g.info = dict(top=zt, crotch=zc, knee=zk, hem=hem, band=band, band_length=wb, inseam=length(in_f), side=length(side_f), hip=hip)
    return g
