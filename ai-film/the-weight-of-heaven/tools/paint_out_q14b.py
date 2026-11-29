#!/usr/bin/env python3
"""Q14 shot 1 (the fleet comes down), take 1: clear the air under the big right-hand ship.

In the take the big right-hand ship descends onto a smaller ship drawn just beneath it,
and that one onto a tiny ship beneath it again; by the last frame only a bow and a pale
sliver show under the big hull. This paints the two small ships out of the sky for the
whole shot so the big ship comes down through clear air. Nothing else is touched.

How (each step is checked by the sheets written with --check):
  1. follow the big ship from frame 0 (corners on its hull and church, one similarity
     per frame, smoothed about a point low on the hull);
  2. hold the picture steady on the big ship and measure how much each pixel changes over
     the shot: the hull does not change, everything behind it does. That is its cut-out.
     The keel's bottom edge is the exception: as the ship comes down we see less of its
     underside, so that edge rises about 6 px against the hull. It is found frame by frame
     (the underside is far darker than anything below it) and replaces the cut-out there;
  3. follow the small ship by the hard edges of its bow (which stays in view) and the tiny
     ship while it can be seen; a generous hand-drawn outline of each moves with them;
  4. per frame, estimate the sky inside the outlines from the sky around them, and call
     "ship" only what stands out from that estimate. Sky inside the outlines that is just
     sky is left as the take made it. The small ship's mast, yard and sprit and the whole
     of the tiny ship are painted regardless (rigging is too faint to be found that way);
  5. fill the ship (minus the big hull) from the sky around it, along the cloud bands
     (wide across, narrow up and down), add cloud detail from clean sky beside it drifting
     as the cloud drifts, add that frame's own grain, and lay it in with a soft edge.

Usage:  python tools/paint_out_q14b.py [--check]
Out:    out/edits/Q14B_t1_clear.mp4 (the take's size, speed and sound), copy in out/review/
"""
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "out/takes/Q14B_t1.mp4"
OUT = ROOT / "out/edits/Q14B_t1_clear.mp4"
REVIEW = ROOT / "out/review"
W, H, FPS = 2206, 946, 25

# frame 0, take coordinates
BIG_BOX = (1420, 120, 1950, 375)          # corners are taken here to follow the big ship
HULL_PT = np.array([1800.0, 330.0])       # the track is smoothed about this point
STAB = (1380, 90, 2100, 470)              # window held steady on the big ship
KEEL_COLS = (1600, 1830)                  # the keel's bottom edge is read here ...
KEEL_FLAT = (1775, 1815)                  # ... and runs level from here to the stern post
BOW_BOX = (1960, 372, 2012, 445)          # the small ship's stem and bow: in view to the end
TINY_BOX = (1905, 447, 1995, 488)
SKY_BOX = (2045, 330, 2135, 470)          # clean cloud beside the work, to measure its drift
SMALL = [(1745, 400), (1775, 372), (1900, 362), (1918, 350), (1935, 330), (1957, 330),
         (1985, 345), (2000, 352), (2042, 348), (2042, 372), (2005, 387), (1992, 412),
         (1977, 442), (1955, 457), (1900, 464), (1790, 470), (1760, 462), (1745, 432)]
TINY = [(1892, 438), (2012, 438), (2012, 494), (1892, 494)]
# painted whatever the estimate says: thin rigging stands out from cloud no more than cloud
# does from itself, so it cannot be found; it is drawn by hand and moves with its ship
RIG = [(1916, 347), (1935, 330), (1957, 330), (1985, 345), (2000, 352), (2035, 351), (2035, 370),
       (2002, 386), (1978, 394), (1916, 394)]
TINY_ALL = [(1898, 440), (2006, 440), (2006, 493), (1898, 493)]
WIN = (1640, 230, 2206, 574)              # the work happens in here; below is the horizon
DONOR = (2060, 2200)                      # clean sky beside the work, for detail and grain
STRONG, WEAK = 30.0, 11.0                 # how far from the sky estimate counts as ship
GROW, FEATHER = 5, 3.5                    # ship grown by, then softened by (px)
DETAIL = 0.6                              # how much of the donor's cloud detail goes in
SCALES = [(5, 3), (12, 5), (28, 8), (60, 12), (130, 18), (280, 30)]   # (across, up-down) px
JOIN_SCALES = [(3, 3), (6, 6), (12, 12), (24, 24)]
REACH = 9.0                               # how far in the rim's real sky is carried (px, fading)


def read_frames(path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def follow_big(G):
    """One similarity per frame, frame 0 -> frame t, smoothed about HULL_PT."""
    n = len(G)
    x0, y0, x1, y1 = BIG_BOX
    m = np.zeros_like(G[0]); m[y0:y1, x0:x1] = 255
    p0 = cv2.goodFeaturesToTrack(G[0], 400, 0.01, 4, mask=m)
    raw = [np.eye(2, 3)]; guess = p0.copy()
    for t in range(1, n):
        p1, st, err = cv2.calcOpticalFlowPyrLK(G[0], G[t], p0, guess.copy(), winSize=(25, 25), maxLevel=3,
                                               flags=cv2.OPTFLOW_USE_INITIAL_FLOW, criteria=(3, 40, 0.01))
        ok = (st.ravel() == 1) & (err.ravel() < 25)
        M, _ = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
        raw.append(M if M is not None else raw[-1])
        guess = cv2.transform(p0, raw[-1]).astype(np.float32)
    raw = np.array(raw); t = np.arange(n)
    pos = np.array([M[:, :2] @ HULL_PT + M[:, 2] for M in raw])
    fit = lambda v, d: np.polyval(np.polyfit(t, v, d), t)
    ps = np.stack([fit(pos[:, 0], 6), fit(pos[:, 1], 6)], 1)
    sc = fit(np.hypot(raw[:, 0, 0], raw[:, 1, 0]), 3)
    ro = fit(np.arctan2(raw[:, 1, 0], raw[:, 0, 0]), 3)
    out = np.zeros((n, 2, 3))
    for i in range(n):
        a, b = sc[i] * np.cos(ro[i]), sc[i] * np.sin(ro[i]); A = np.array([[a, -b], [b, a]])
        out[i, :, :2] = A; out[i, :, 2] = ps[i] - A @ HULL_PT
    print("big ship: descends %.1f px, track against its smooth path max %.2f px"
          % (ps[-1, 1] - ps[0, 1], np.abs(pos - ps).max()))
    return out


def steady_stack(F, M):
    """The STAB window of every frame with the big ship held where it is at frame 0."""
    X0, Y0, X1, Y1 = STAB
    st = np.zeros((len(F), Y1 - Y0, X1 - X0, 3), np.float32)
    for i in range(len(F)):
        w = cv2.warpAffine(F[i], cv2.invertAffineTransform(M[i]), (W, H), flags=cv2.INTER_CUBIC,
                           borderMode=cv2.BORDER_REPLICATE)
        st[i] = w[Y0:Y1, X0:X1]
    return st


def still_hull(st):
    """The big ship's cut-out in the STAB window (0/1): pixels that do not change over the
    shot when the picture is held steady on the ship."""
    lo, hi = np.percentile(st, [5, 95], axis=0)
    rng = cv2.GaussianBlur((hi - lo).max(axis=2), (0, 0), 1.0)
    hull = (rng < 15).astype(np.uint8)
    k, lab, stats, _ = cv2.connectedComponentsWithStats(hull, 8)
    hull = (lab == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    hull = cv2.morphologyEx(hull, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    k, lab, stats, _ = cv2.connectedComponentsWithStats(1 - hull, 4)
    outside = np.zeros_like(hull)
    for j in range(1, k):
        x, y, w, h, _a = stats[j]
        if x == 0 or y == 0 or x + w == hull.shape[1] or y + h == hull.shape[0]:
            outside[lab == j] = 1
    return 1 - outside


def keel_edge(st):
    """Bottom edge of the keel per frame, in STAB-window rows, for the columns KEEL_COLS[0]
    to the stern post. The underside is dark; the edge is where brightness passes halfway
    to whatever lies below. Read where nothing dark ever sits under the keel, smoothed
    across and through time, and carried level to the post."""
    X0, Y0 = STAB[0], STAB[1]
    n = len(st)
    g = np.stack([cv2.GaussianBlur(s.mean(axis=2), (0, 0), 0.8) for s in st])
    cols = np.arange(KEEL_COLS[0], KEEL_COLS[1]) - X0
    ya, yz = 362 - Y0, 398 - Y0
    dark = np.median(g[:, 356 - Y0:364 - Y0][:, :, cols].mean(1), axis=0)
    edge = np.zeros((n, len(cols)), np.float32); ar = np.arange(len(cols))
    for t in range(n):
        below = g[t, 388 - Y0:394 - Y0][:, cols].mean(0)
        thr = 0.5 * (dark + np.maximum(below, dark + 20))
        band = g[t, ya:yz][:, cols]
        up = band > thr[None]
        first = np.clip(np.where(up.any(0), np.argmax(up, axis=0), yz - ya - 1), 1, yz - ya - 1)
        v0, v1 = band[first - 1, ar], band[first, ar]
        edge[t] = ya + first - 1 + np.clip((thr - v0) / np.maximum(v1 - v0, 1e-3), 0, 1)
    k = 15
    pad = np.pad(edge, ((0, 0), (k // 2, k // 2)), mode="edge")
    edge = np.stack([np.median(pad[:, i:i + k], axis=1) for i in range(edge.shape[1])], 1)
    t = np.arange(n); fit = np.zeros_like(edge)
    for j in range(edge.shape[1]):
        c = np.polyfit(t, edge[:, j], 2); r = edge[:, j] - np.polyval(c, t)
        ok = np.abs(r) < max(1.5, 2 * np.median(np.abs(r)))
        fit[:, j] = np.polyval(np.polyfit(t[ok], edge[ok, j], 2), t)
    fit = cv2.GaussianBlur(fit, (0, 0), sigmaX=4, sigmaY=0.01)
    flat = fit[:, KEEL_FLAT[0] - KEEL_COLS[0]:KEEL_FLAT[1] - KEEL_COLS[0]].mean(axis=1)
    keep = KEEL_FLAT[1] - KEEL_COLS[0]
    return fit[:, :keep], flat                       # read part, then level from KEEL_FLAT[1] on


def hull_at(still, edge_t, flat_t, post_row):
    """The big ship's cut-out for one frame in the STAB window (float 0..1): the still
    cut-out with the keel's bottom edge replaced by that frame's edge. post_row is a row a
    little above the keel at its highest, where the still cut-out is solid to the post."""
    X0, Y0 = STAB[0], STAB[1]
    m = still.astype(np.float32).copy()
    rows = np.arange(m.shape[0], dtype=np.float32)[:, None]
    c0 = KEEL_COLS[0] - X0
    # the stern post: rightmost hull column a little above the keel, leaning as the post leans
    r8 = post_row
    xc = int(np.max(np.where(still[r8, :c0 + 400] > 0)[0]))
    e = np.concatenate([edge_t, np.full(xc + 4 - (c0 + len(edge_t)), flat_t, np.float32)])
    cs = np.arange(c0, c0 + len(e))
    a = np.clip(e[None, :] - rows + 0.5, 0, 1)                      # 1 above the edge, 0 below
    lim = xc - 0.31 * (rows - r8)                                   # the post's edge, row by row
    band = (rows > post_row) & (cs[None, :] <= lim)                 # from solid hull down
    sub = m[:, cs]; sub[band] = a[band]; m[:, cs] = sub
    return m


def edges(g):
    """Hard edges only. A ship has them and soft cloud does not, so a match on these follows
    the ship; a match on the plain picture follows the cloud drifting behind it."""
    g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 1.0)
    return cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))


def follow_box(G, box, reach=5, floor=0.35):
    """Follow a small patch from frame 0 by matching; returns (dx, dy) per frame and the
    last frame at which the match was good."""
    x0, y0, x1, y1 = box
    tpl = G[0][y0:y1, x0:x1]
    pos = [(0.0, 0.0)]; good = 0
    for t in range(1, len(G)):
        px, py = pos[-1]
        sx, sy = int(round(x0 + px)) - reach, int(round(y0 + py)) - reach
        sx = min(sx, G[t].shape[1] - (x1 - x0) - 2 * reach)
        res = cv2.matchTemplate(G[t][sy:sy + (y1 - y0) + 2 * reach, sx:sx + (x1 - x0) + 2 * reach], tpl,
                                cv2.TM_CCOEFF_NORMED)
        _, score, _, (mx, my) = cv2.minMaxLoc(res)
        if score < floor:
            pos.append(pos[-1]); continue

        def sub(v, i):
            if 0 < i < len(v) - 1:
                d = v[i - 1] - 2 * v[i] + v[i + 1]
                return i + (0.5 * (v[i - 1] - v[i + 1]) / d if d != 0 else 0.0)
            return float(i)
        pos.append((sx + sub(res[my], mx) - x0, sy + sub(res[:, mx], my) - y0)); good = t
    return np.array(pos), good


def smooth_path(pos, good, deg):
    t = np.arange(len(pos)); use = t <= good
    return np.stack([np.polyval(np.polyfit(t[use], pos[use, k], deg), t) for k in (0, 1)], 1)


def sky_fill(img, known, scales=SCALES):
    """Estimate img everywhere from its known part: an average of the known sky, wide across
    and narrow up and down (cloud lies in bands), from as near as there is enough of it."""
    cur = None
    for sx, sy in reversed(scales):
        w = cv2.GaussianBlur(known, (0, 0), sigmaX=sx, sigmaY=sy)
        v = cv2.GaussianBlur(img * known[..., None], (0, 0), sigmaX=sx, sigmaY=sy) / np.maximum(w, 1e-4)[..., None]
        if cur is None:
            cur = v
        else:
            a = np.clip((w - 0.15) / 0.35, 0, 1)[..., None]
            cur = v * a + cur * (1 - a)
    return cur


def poly_mask(poly, d):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(poly, np.float64) + d).astype(np.int32)], 255)
    return m


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def main():
    check = "--check" in sys.argv
    F = read_frames(SRC); n = len(F)
    G = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in F]
    M = follow_big(G)
    st = steady_stack(F, M)
    still = still_hull(st)
    edge, flat = keel_edge(st)
    del st
    print("keel's bottom edge against the hull: row %.1f at the start, %.1f at the end" % (flat[0] + STAB[1], flat[-1] + STAB[1]))
    E = [edges(g) for g in G]
    bow, bow_good = follow_box(E, BOW_BOX)
    tiny, tiny_good = follow_box(E, TINY_BOX)
    small_d = smooth_path(bow, bow_good, 3); tiny_d = smooth_path(tiny, min(tiny_good, 128), 1)
    print("small ship: followed to frame %d, ends %.1f px lower, %.1f px across" % (bow_good, small_d[-1, 1], small_d[-1, 0]))
    print("tiny ship: followed to frame %d, ends %.1f px lower (carried on at its own speed)" % (tiny_good, tiny_d[-1, 1]))
    B = [cv2.GaussianBlur(g.astype(np.float32), (0, 0), 4) - cv2.GaussianBlur(g.astype(np.float32), (0, 0), 24) for g in G]
    sky, sky_good = follow_box(B, SKY_BOX, floor=0.3)
    sky_d = smooth_path(sky, sky_good, 3)
    print("cloud beside the work: followed to frame %d, ends %.1f px across, %.1f px lower" % (sky_good, sky_d[-1, 0], sky_d[-1, 1]))
    del E, B

    x0, y0, x1, y1 = WIN
    X0, Y0, X1, Y1 = STAB
    post_row = int(round(flat.min())) - 10
    # pass 1: the big hull's cut-out, the generous outlines, and what inside them is ship
    hulls = np.zeros((n, y1 - y0, x1 - x0), np.float32)
    outline = np.zeros((n, y1 - y0, x1 - x0), np.uint8)
    ship = np.zeros((n, y1 - y0, x1 - x0), np.uint8)
    for i in range(n):
        canvas = np.zeros((H, W), np.float32); canvas[Y0:Y1, X0:X1] = hull_at(still, edge[i], flat[i], post_row)
        hulls[i] = cv2.warpAffine(canvas, M[i], (W, H), flags=cv2.INTER_LINEAR)[y0:y1, x0:x1]
        g = cv2.bitwise_or(poly_mask(SMALL, small_d[i]), poly_mask(TINY, tiny_d[i]))[y0:y1, x0:x1]
        outline[i] = g
        hull_near = cv2.dilate((hulls[i] > 0.02).astype(np.uint8), disc(4))
        known = ((cv2.dilate(g, disc(5)) == 0) & (hull_near == 0)).astype(np.float32)
        win = F[i][y0:y1, x0:x1].astype(np.float32)
        est = sky_fill(win, known)
        diff = np.abs(cv2.GaussianBlur(win, (0, 0), 1.0) - est).max(axis=2)
        diff[(g == 0) | (hulls[i] > 0.5)] = 0
        k, lab = cv2.connectedComponents((diff > WEAK).astype(np.uint8), connectivity=8)
        seeds = np.unique(lab[diff > STRONG]); seeds = seeds[seeds > 0]
        always = cv2.bitwise_or(poly_mask(RIG, small_d[i]), poly_mask(TINY_ALL, tiny_d[i]))[y0:y1, x0:x1]
        ship[i] = (np.isin(lab, seeds) | ((always > 0) & (hulls[i] < 0.5))).astype(np.uint8)
    # a ship does not flicker: what is ship in a neighbouring frame is ship here too
    held = ship.copy()
    for d in (-2, -1, 1, 2):
        a, b = max(0, d), n + min(0, d)
        held[a:b] |= ship[a - d:b - d]
    ship = held

    # pass 2: fill and lay in
    dw = DONOR[1] - DONOR[0]
    PAD = 120                                        # room for the cloud detail to drift
    tri = np.clip(np.abs((np.arange(x1 - x0 + 2 * PAD) % (2 * dw)) - dw), 0, dw - 1)   # donor columns, mirrored back and forth
    don0 = F[0][y0:y1, DONOR[0]:DONOR[1]].astype(np.float32)
    detail0 = ((cv2.GaussianBlur(don0, (0, 0), 1.1) - cv2.GaussianBlur(don0, (0, 0), 18)) * DETAIL)[:, tri]
    out = np.empty_like(F); alphas = []
    for i in range(n):
        win = F[i][y0:y1, x0:x1].astype(np.float32)
        mask = cv2.dilate(ship[i], disc(GROW)) & cv2.dilate(outline[i], disc(3))
        a_hole = np.clip(cv2.GaussianBlur(mask.astype(np.float32), (0, 0), FEATHER) * 1.6 - 0.3, 0, 1)
        a_big = cv2.GaussianBlur(cv2.erode(hulls[i], disc(1)), (0, 0), 0.7)
        alpha = a_hole * (1 - a_big)
        hull_near = cv2.dilate((hulls[i] > 0.02).astype(np.uint8), disc(4))
        known = ((cv2.dilate(mask, disc(2)) == 0) & (hull_near == 0)).astype(np.float32)   # right up to the edge, so the fill meets the sky it joins
        fill = sky_fill(win, known)
        # join: at its rim the fill takes up the real sky it touches (whatever that sky has
        # that the broad estimate lacks, carried a little way in and fading), so no seam shows
        miss = (cv2.GaussianBlur(win, (0, 0), 1.0) - fill) * known[..., None]
        near = np.exp(-cv2.distanceTransform((known == 0).astype(np.uint8), cv2.DIST_L2, 3) / REACH)[..., None]
        fill += sky_fill(miss, known, JOIN_SCALES) * near
        # cloud detail: the clean sky beside the work at frame 0, drifting as the cloud drifts
        shift = np.float32([[1, 0, sky_d[i, 0] - PAD], [0, 1, sky_d[i, 1]]])
        fill += cv2.warpAffine(detail0, shift, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * (1 - near)
        # grain: this frame's own, from the same clean sky
        don = F[i][y0:y1, DONOR[0]:DONOR[1]].astype(np.float32)
        fill += (don - cv2.GaussianBlur(don, (0, 0), 1.1))[:, tri[:x1 - x0]]
        res = win * (1 - alpha[..., None]) + fill * alpha[..., None]
        o = F[i].copy(); o[y0:y1, x0:x1] = np.clip(res + 0.5, 0, 255).astype(np.uint8)
        out[i] = o
        if check: alphas.append((alpha * 255).astype(np.uint8))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-preset", "slow",
                            "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    enc.stdin.write(out.tobytes()); enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(SRC), "-map", "0:v", "-map", "1:a",
                    "-c", "copy", "-shortest", str(OUT)], check=True)
    tmp.unlink()
    REVIEW.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUT, REVIEW / OUT.name)
    # what changed, and what did not
    d = np.abs(out.astype(np.int16) - F.astype(np.int16)).max(axis=3)
    ys, xs_ = np.where(d.max(axis=0) > 0)
    print("pixels changed lie in x %d-%d, y %d-%d; every other pixel is the take's own" % (xs_.min(), xs_.max(), ys.min(), ys.max()))
    print("wrote", OUT.relative_to(ROOT), "(%d frames)" % n)
    if check:
        np.save(REVIEW / "Q14B_clear_alpha.npy", np.array(alphas))
        np.save(REVIEW / "Q14B_clear_frames.npy", out[:, y0:y1, x0:x1])
        np.save(REVIEW / "Q14B_clear_hulls.npy", (hulls * 255).astype(np.uint8))


if __name__ == "__main__":
    main()
