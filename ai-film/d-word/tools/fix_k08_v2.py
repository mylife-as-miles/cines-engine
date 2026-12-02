"""Take 8's second free fix (the author's CapCut take 1, "That's depressing", 2 December 2026): the leftovers the
author named after K08_cel.mp4: the watermark's smudges, Karen's tail in the long look, and the two looks out at the
viewer.

1. The watermark's smudges (remove_watermark.py's inpaint had smeared the drawn edges the mark crossed: the ceiling
   seam in cuts 1 and 10, the ceiling light's lower edge in cuts 2, 4, 6 and 9, the yellow note's lower edge in cuts
   3 and 5, the paper's top edge behind Karen in cut 8). Not done in this file: tools/clean_mark.py (the un-blend made
   for take 9 from fix_k05.py's clean pass) is run as it is on out/takes/K08_fixed.mp4, giving K08_clean_v2.mp4, and
   the cel pass on that (see Order below). Fixes 2 and 3 are made here on that cel pass's output, as fix_k06.py does
   for take 6: the cel pass's strict twos give one drawing per two frames, and the fix is worked out once per drawing
   and laid on both of its frames, so no held frame changes on its own; the cel pass's gate leaves the held
   background bit-identical from drawing to drawing (cut 8's wall and notes do not change at all), so a held region
   meets the rest of the frame with no seam.

2. Karen's tail in the long look (cut 8, frames 416-518, 17.33-21.63 s; the package wants her still). It swings twice
   (drawings 424-438 and 464-484) at the frame's left edge, over the held wall and the pink note, well clear of her
   body (it never comes within 100 px of her hair or jacket: everything that changes left of x 340 is the tail). It is
   held: the cut's first drawing (416) is laid, for the whole cut, over every pixel left of x 340 and below y 330
   that differs from it in any drawing of the cut, widened 3 px and feathered over 2 px. As the background there is
   identical in every drawing, this is the 416 tail standing still over the same wall; nothing else moves there. Held,
   not painted out (it can be held cleanly: it never overlaps her moving body).

3. The looks out at the viewer. In the two-shots (cuts 6 and 9) Stan stands at the left and Karen at the right, so in
   his square-on single (cut 7, frames 350-415) Stan looks frame-right at her, and in hers (cut 8) Karen looks
   frame-left at him. In the take both sit converged near the middle of their eyes, looking out. fix_k06.py's method
   (take 6, Stan's eyes), reworked for these drawings: per drawing, the two eye whites are found (L above 185, a and b
   within 9 of the cream 137, 146: fix_k06's measure); the lid's lower edge is measured per column as the white's top
   (subpixel, where L crosses 185) and fitted (quadratic, robust) on the columns the iris does not cut; the iris is the
   run of columns where the white starts lower than the lid (the iris hangs from the lid in both characters' eyes),
   widened over its soft edge. fix_k06 found the lid where L crosses 118, which fails here: Stan's pinkish iris and
   Karen's amber one are lighter than that, so the white's own top is used. The eye without the iris is rebuilt
   column by column from the two columns IRIS_MARGIN px either side, aligned on the lid's edge (the fit, matched to
   the two measured edges at its ends), from 3 px inside the lid's ink down to below the iris, and never below the
   eye's lower outline. The iris is what the drawing has over that rebuilt eye (pupil, ring, highlight and the dark
   top where it meets the lid), laid at the new place in the lid's coordinates (each column moved up or down by the
   lid's change, subpixel) and clipped at the eye's lower outline and its corners. The offsets are the same for every
   drawing of the cut (so the eyes do not jitter; the iris keeps the drawing's own small drift); a drawing whose eyes
   are not found as open eyes (a blink, a narrowing) is left as drawn and logged.

4. The un-blend's one leftover: in the two-shots (cuts 6 and 9) the mark lay over the ceiling light's near-white
   panel, where the take's encode had clipped it at white, so the un-blend leaves faint bright specks along the panel's
   lower part where the letters were (blobs of 2-4 px, L up to 245 on a panel of 220). They are taken out on the
   cel pass here (fix_specks): only panel pixels inside the letters' box that stand out from the panel round them.
   Elsewhere the un-blend leaves fainter letter-shaped specks on the dark ceiling and by the notes; they are taken out
   (fix_dots) as what stands brighter than the frame's own 7 px opening. In cut 7 (a flat ceiling, which the first
   fix's plain fill had left clean) the un-blend leaves a faint haze, so there the mark region of K08_cel.mp4 itself
   is kept (the cel pass's held background, feathered over 3 px).

Order:
  fix_k08.py out/takes/K08_capcut_take1.mp4 out/takes/K08_fixed.mp4 --pix-fmt yuv444p        (Karen's exit)
  clean_mark.py out/takes/K08_fixed.mp4 out/takes/K08_clean_v2.mp4 --pix-fmt yuv444p         (fix 1)
  cel_look.py out/takes/K08_clean_v2.mp4 CEL_BASE.mp4 --full --no-grade
  fix_k08_v2.py CEL_BASE.mp4 out/takes/K08_cel_v2.mp4 out/takes/K08_cel.mp4 [--check DIR]      (fixes 2 to 4)
  K08_cel.mp4 (the first fix's cel pass) is kept as it is.

Usage: fix_k08_v2.py CEL_BASE.mp4 OUT.mp4 [K08_cel.mp4] [--check DIR]   (--check writes before/after crops of every fixed drawing)
"""
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fix_k06  # noqa: E402  (lab, sample_col, check_cuts)

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
CUTS = [0, 122, 160, 191, 226, 267, 350, 416, 519, 622, 721]   # cel_look's find_cuts on K08_clean_v2.mp4
# 2. the tail
TAIL_CUT = (416, 519)
TAIL_ZONE = (0, 330, 340, 720)        # x0, y0, x1, y1: left of her hair and jacket (x 430 on), below the paper
# 3. the looks: per cut, the box the eyes are looked for in and the iris offsets (frame-left eye, frame-right eye)
LOOKS = {"stan": dict(frames=(350, 416), box=(540, 120, 760, 240), offsets=(6, 10), width=(28, 50), iris=(6, 22),
                    deg=2, merge=0),
         "karen": dict(frames=(416, 519), box=(440, 230, 880, 360), offsets=(-18, -10), width=(80, 120),
                       iris=(18, 42), deg=3, merge=38)}
WHITE_L = 185
# 4. the light's specks
SPECK_CUTS = [(267, 350), (519, 622)]  # cuts 6 and 9, the two-shots (the light's near-white panel under the mark)
SPECK_BOX = (0, 0, 180, 90)            # the clean pass's crop round the mark
LETTERS = (15, 15, 140, 50)            # the mark's letters (remove_watermark.find_mask: x 15-139, y 15-49)
SPECK_L = 5
DOT_L = 4
KEEP_CUT = (350, 416)                  # cut 7: the mark region kept from K08_cel.mp4
IRIS_MARGIN = 4


def lab(img):
    return fix_k06.lab(img)


# ---- 2. the tail ---------------------------------------------------------------------------------------------------

def tail_region(drawings):
    """Every pixel in the zone that differs from the cut's first drawing in any drawing, widened and feathered."""
    x0, y0, x1, y1 = TAIL_ZONE
    first = drawings[0][y0:y1, x0:x1].astype(np.int16)
    u = np.zeros(first.shape[:2], np.uint8)
    for d in drawings[1:]:
        u |= (np.abs(d[y0:y1, x0:x1].astype(np.int16) - first).max(2) > 0).astype(np.uint8)
    u = cv2.dilate(u, np.ones((7, 7), np.uint8))
    w = np.maximum(cv2.GaussianBlur(u.astype(np.float32), (5, 5), 0), u.astype(np.float32))  # 1 inside, soft out
    return w[:, :, None], int((u > 0).sum())


# ---- 3. the looks --------------------------------------------------------------------------------------------------

def white_top(L, c, y_from):
    """The white's top in column c, subpixel: going down from y_from, where L first crosses WHITE_L (nan: none)."""
    y = int(y_from)
    while L[y + 1, c] <= WHITE_L and y < y_from + 40:
        y += 1
    a0, a1 = L[y, c], L[y + 1, c]
    if not a0 <= WHITE_L < a1:
        return np.nan
    return y + (WHITE_L - a0) / (a1 - a0)


def white_bottom(L, c, y_from):
    """The white's lower edge in column c, subpixel: going up from y_from, where L first crosses WHITE_L."""
    y = int(y_from)
    while L[y - 1, c] <= WHITE_L and y > y_from - 40:
        y -= 1
    a0, a1 = L[y, c], L[y - 1, c]
    if not a0 <= WHITE_L < a1:
        return np.nan
    return y - (WHITE_L - a0) / (a1 - a0)


def robust_fit(cols, v, deg, sel, sign):
    """A polynomial fit that drops the columns the iris pushes off the edge (sign: +1 below the lid's edge, -1 above
    the outline's)."""
    ok = sel & ~np.isnan(v)
    for _ in range(6):
        p = np.polyfit(cols[ok], v[ok], deg)
        r = v - np.polyval(p, cols)
        ok = sel & ~np.isnan(v) & (sign * r < 1.0) & (np.abs(r) < 4.0)
    return p, r, float(np.abs(r[ok]).max())


def find_eyes(img, box, wlim, ilim, deg, merge):
    """The two eyes in the box, left to right. An eye is its white, or the two parts of it either side of the iris
    when the iris reaches from the lid to the lower outline (Karen's narrowed eyes, drawings 470-518). Per column the
    lid's lower edge (top) and the lower outline's upper edge (bottom), measured where there is white and fitted
    (robust polynomial) on the columns the iris does not touch; the iris is the run of columns where the white starts
    lower than the lid, ends higher than the outline or is missing, widened over its soft edge."""
    x0, y0, x1, y1 = box
    lb = lab(img)
    L, a, b = lb[:, :, 0], lb[:, :, 1], lb[:, :, 2]
    wm = ((L > WHITE_L) & (np.abs(a - 137) < 9) & (np.abs(b - 146) < 9)).astype(np.uint8)
    keep = np.zeros_like(wm)
    keep[y0:y1, x0:x1] = wm[y0:y1, x0:x1]
    n, lab_, st, _ = cv2.connectedComponentsWithStats(keep, 8)
    comps = [k for k in range(1, n) if st[k, 4] > 40]
    groups = []
    for k in sorted(comps, key=lambda k: st[k, 0]):
        x, y, w, h, area = st[k]
        if groups:
            g = groups[-1]
            if x - g["x1"] < merge and x + w - g["x0"] <= wlim[1] and y < g["y1"] and y + h > g["y0"]:
                g["ks"].append(k)
                g["x1"], g["y0"], g["y1"], g["area"] = max(g["x1"], x + w), min(g["y0"], y), max(g["y1"], y + h), \
                    g["area"] + area
                continue
        groups.append(dict(ks=[k], x0=x, x1=x + w, y0=y, y1=y + h, area=area))
    groups = sorted(sorted(groups, key=lambda g: -g["area"])[:2], key=lambda g: g["x0"])
    if len(groups) != 2 or min(g["area"] for g in groups) < 150:
        return [], "eyes not found"
    eyes = []
    for g in groups:
        x, w = g["x0"], g["x1"] - g["x0"]
        if not wlim[0] <= w <= wlim[1]:
            return [], f"eye width {w}"
        m = np.isin(lab_, g["ks"])
        cols = np.arange(x, x + w)
        has = np.array([m[:, c].any() for c in cols])
        first = np.array([np.argmax(m[:, c]) if h_ else -1 for c, h_ in zip(cols, has)])
        last = np.array([m.shape[0] - 1 - np.argmax(m[::-1, c]) if h_ else -1 for c, h_ in zip(cols, has)])
        top = np.array([white_top(L, c, f0 - 2) if h_ else np.nan for c, f0, h_ in zip(cols, first, has)])
        bot = np.array([white_bottom(L, c, l0 + 2) if h_ else np.nan for c, l0, h_ in zip(cols, last, has)])
        sel = (cols > x + 0.08 * w) & (cols < x + 0.92 * w)
        pt, rt, ft = robust_fit(cols, top, deg, sel, 1)
        pb, rb, fb = robust_fit(cols, bot, deg, sel, -1)
        hit = sel & ((rt > 1.8) | (rb < -1.8) | ~has)
        if not hit.any():
            return [], "no iris"
        # the largest run of iris columns (gaps of up to 3 bridged)
        idx = np.nonzero(hit)[0]
        runs, cur = [], [idx[0]]
        for i in idx[1:]:
            if i - cur[-1] <= 4:
                cur.append(i)
            else:
                runs.append(cur)
                cur = [i]
        runs.append(cur)
        run = max(runs, key=lambda r: r[-1] - r[0])
        ix0, ix1 = int(cols[run[0]]), int(cols[run[-1]])

        def darker(c):
            ty, by = np.polyval(pt, c), np.polyval(pb, c)
            ys = slice(int(np.floor(ty)) + 2, max(int(np.floor(ty)) + 3, min(int(np.floor(ty)) + 7, int(by) - 1)))
            return L[ys, c].min() < WHITE_L - 8

        n0 = 0
        while ix0 - 1 > x + 1 and darker(ix0 - 1) and n0 < 6:
            ix0 -= 1
            n0 += 1
        n1 = 0
        while ix1 + 1 < x + w - 2 and darker(ix1 + 1) and n1 < 6:
            ix1 += 1
            n1 += 1
        if not ilim[0] <= ix1 - ix0 + 1 <= ilim[1]:
            return [], f"iris width {ix1 - ix0 + 1}"
        span = (cols >= ix0) & (cols <= ix1)
        closed = bool((~has[span]).any())  # the iris reaches the lower outline
        if (~has & ~span & sel).any():
            return [], "a column with no white beside the iris"
        eyes.append(dict(x0=int(x), x1=int(x + w - 1), cols=cols, has=has, first=first, top=top, bot=bot, pt=pt,
                         pb=pb, ix0=ix0, ix1=ix1, closed=closed, resid=(round(ft, 2), round(fb, 2))))
    return eyes, ""


def fix_look(full, cfg):
    """The eye box with both irises moved by the cut's offsets, and what was measured (skipped: left as drawn)."""
    bx0, by0, bx1, by1 = cfg["box"]
    eyes, why = find_eyes(full, cfg["box"], cfg["width"], cfg["iris"], cfg["deg"], cfg["merge"])
    if not eyes:
        return full[by0:by1, bx0:bx1].copy(), dict(skipped=why)
    f = full.astype(np.float32)
    L = lab(full)[:, :, 0]
    clean = f.copy()
    reg = np.zeros(L.shape, bool)
    regs = []
    for e in eyes:
        cols = e["cols"]
        tmap, bmap = dict(zip(cols.tolist(), e["top"].tolist())), dict(zip(cols.tolist(), e["bot"].tolist()))
        xl, xr = max(e["ix0"] - IRIS_MARGIN, e["x0"] + 1), min(e["ix1"] + IRIS_MARGIN, e["x1"] - 1)
        tl, tr, bl, br = tmap[xl], tmap[xr], bmap[xl], bmap[xr]
        if np.isnan([tl, tr, bl, br]).any():
            return full[by0:by1, bx0:bx1].copy(), dict(skipped="no edge beside the iris")
        ctl, ctr = tl - np.polyval(e["pt"], xl), tr - np.polyval(e["pt"], xr)
        cbl, cbr = bl - np.polyval(e["pb"], xl), br - np.polyval(e["pb"], xr)
        span = (cols >= e["ix0"]) & (cols <= e["ix1"])
        lowest = max((e["first"][c] if e["has"][c] and not e["closed"] else np.polyval(e["pb"], cols[c]) + 3)
                     for c in np.nonzero(span)[0]) + 4
        for x in range(xl + 1, xr):
            t = (x - xl) / (xr - xl)
            tx = np.polyval(e["pt"], x) + ctl + t * (ctr - ctl)  # the lid's edge here: the fit, matched at both ends
            bx = np.polyval(e["pb"], x) + cbl + t * (cbr - cbl)  # the lower outline's edge
            yt = int(np.floor(tx)) - 3
            yb = int(min(lowest, np.ceil(bx) + 3))
            rows = np.arange(yt, yb + 1, dtype=np.float32)
            src = []
            for xs, ts, bs in ((xl, tl, bl), (xr, tr, br)):
                # rows above the lid's edge move with it, below the outline with it, between them in proportion
                u = (rows - tx) / max(bx - tx, 1e-3)
                ys = np.where(rows <= tx, rows + ts - tx, np.where(rows >= bx, rows + bs - bx, ts + u * (bs - ts)))
                src.append(fix_k06.sample_col(f, xs, ys))
            clean[yt:yb + 1, x] = (1 - t) * src[0] + t * src[1]
            reg[yt:yb + 1, x] = True
        regs.append((xl, xr, int(np.floor(min(tl, tr))) - 4, int(lowest)))
    Lc = lab(clean)[:, :, 0]
    D = (f - clean) * reg[:, :, None]
    alpha = (np.clip((Lc - L) / 30.0, 0, 1) * reg).astype(np.float32)
    out = clean.copy()
    info = []
    sm = lambda v: np.convolve(np.pad(v, 2, mode="edge"), np.array([1, 2, 3, 2, 1]) / 9.0, mode="valid")
    for e, (xl, xr, ytop, ybot), dx in zip(eyes, regs, cfg["offsets"]):
        cols = e["cols"]
        # the lid's and the outline's edges on the eye without irises, every column, smoothed
        tc = np.array([white_top(Lc, c, np.polyval(e["pt"], c) - 4) for c in cols])
        tc = sm(np.where(np.isnan(tc), np.polyval(e["pt"], cols), tc))
        bc = np.array([white_bottom(Lc, c, np.polyval(e["pb"], c) + 4) for c in cols])
        bc = sm(np.where(np.isnan(bc), np.polyval(e["pb"], cols), bc))
        top_at = lambda x: tc[min(max(x, e["x0"]), e["x1"]) - e["x0"]]
        nx0, nx1 = max(xl + 1 + dx, e["x0"] + 1), min(xr - 1 + dx, e["x1"] - 1)
        oy0, oy1 = ytop - 4, ybot + 4
        mx = np.zeros((oy1 - oy0 + 1, nx1 - nx0 + 1), np.float32)
        my = np.zeros_like(mx)
        shifts = []
        for j, x in enumerate(range(nx0, nx1 + 1)):
            s = top_at(x) - top_at(x - dx)  # the iris hangs from the lid: it moves with the lid's edge
            shifts.append(s)
            mx[:, j] = x - dx
            my[:, j] = np.arange(oy0, oy1 + 1) - s
        Ds = cv2.remap(D, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        As = np.clip(cv2.remap(alpha, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0, 1)
        Cs = cv2.remap(clean, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        Cn = clean[oy0:oy1 + 1, nx0:nx1 + 1]
        yy = np.mgrid[oy0:oy1 + 1, nx0:nx1 + 1][0]
        lower = bc[np.arange(nx0, nx1 + 1) - e["x0"]][None, :]
        inside = np.clip(lower - yy + 1.0, 0, 1)[:, :, None]  # clipped at the eye's lower outline
        out[oy0:oy1 + 1, nx0:nx1 + 1] = Cn + inside * (Ds + As[:, :, None] * (Cs - Cn))
        w = e["x1"] - e["x0"]
        xc = (e["ix0"] + e["ix1"]) / 2
        info.append(dict(eye=(e["x0"], e["x1"]), iris=(e["ix0"], e["ix1"]), closed=e["closed"],
                         rel=round((xc - e["x0"]) / w, 2), rel_new=round((xc + dx - e["x0"]) / w, 2),
                         fit=e["resid"], dy=(round(min(shifts), 1), round(max(shifts), 1))))
    res = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return res[by0:by1, bx0:bx1], info


# ---- 4. the light's specks ----------------------------------------------------------------------------------------

def fix_specks(frame):
    """The un-blend leaves small bright specks where the mark's letters crossed the ceiling light's near-white panel
    (cuts 6 and 9; the mark there was clipped at white, so it cannot be un-blended exactly): every panel pixel inside
    the letters' box and 1 px or more inside the panel that is more than SPECK_L brighter than the panel round it (a
    median of 11 x 11) takes that median's colour, widened 1 px and feathered. The panel's edge, its red line and the
    ceiling are not touched; a frame with no specks is returned as it is (deterministic, so held frames stay held)."""
    x0, y0, x1, y1 = SPECK_BOX
    crop = frame[y0:y1, x0:x1]
    L = lab(crop)[:, :, 0]
    panel = L > 200
    inner = cv2.erode(panel.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    # the panel round each pixel, from panel pixels only (so the ceiling below its edge is not mixed in), taken again
    # without anything brighter than it
    med = fix_k06.norm_blur(crop.astype(np.float32), panel.astype(np.float32), 4)
    cand = cv2.dilate((panel & (L - lab(med)[:, :, 0] > 2)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    med = fix_k06.norm_blur(crop.astype(np.float32), (panel & ~cand).astype(np.float32), 4)
    spot = inner & (L - lab(med)[:, :, 0] > SPECK_L)
    lx0, ly0, lx1, ly1 = LETTERS
    keep = np.zeros_like(spot)
    keep[ly0 - y0:ly1 - y0, lx0 - x0:lx1 - x0] = True
    spot &= keep
    if not spot.any():
        return frame, 0
    w = cv2.dilate(spot.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    w = np.maximum(cv2.GaussianBlur(w, (3, 3), 0), spot.astype(np.float32))[:, :, None]
    out = frame.copy()
    out[y0:y1, x0:x1] = np.clip(np.round(crop * (1 - w) + med * w), 0, 255).astype(np.uint8)
    return out, int(spot.sum())


def fix_dots(frame):
    """The un-blend's faint letter-shaped specks on the dark ceiling and the wall (every cut but 7): what stands out
    brighter than the frame's own grey-level opening (a 7 px disc: anything brighter and narrower than that) by more
    than DOT_L, inside the letters' box, takes the opening's colour, widened 1 px and feathered. Drawn edges (the seam,
    the light's and the notes' edges) are wider than the disc and stay as they are; the tile seams are darker, not
    brighter, and stay too."""
    x0, y0, x1, y1 = SPECK_BOX
    crop = frame[y0:y1, x0:x1]
    opened = cv2.morphologyEx(crop, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    spot = lab(crop)[:, :, 0] - lab(opened)[:, :, 0] > DOT_L
    lx0, ly0, lx1, ly1 = LETTERS
    keep = np.zeros_like(spot)
    keep[ly0 - y0:ly1 - y0, lx0 - x0:lx1 - x0] = True
    spot &= keep
    if not spot.any():
        return frame, 0
    w = cv2.dilate(spot.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
    w = np.maximum(cv2.GaussianBlur(w, (3, 3), 0), spot.astype(np.float32))[:, :, None]
    out = frame.copy()
    out[y0:y1, x0:x1] = np.clip(np.round(crop * (1 - w) + opened * w), 0, 255).astype(np.uint8)
    return out, int(spot.sum())


def cut7_region():
    """Cut 7's mark region (the letters' box widened 4 px, feathered 3 px): there the first fix's plain fill was
    already clean (a flat ceiling) and the un-blend leaves a faint haze, so K08_cel.mp4's own pixels are kept."""
    x0, y0, x1, y1 = SPECK_BOX
    lx0, ly0, lx1, ly1 = LETTERS
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    m[ly0 - y0 - 4:ly1 - y0 + 4, lx0 - x0 - 4:lx1 - x0 + 4] = 1
    return np.maximum(cv2.GaussianBlur(m, (7, 7), 0), cv2.erode(m, np.ones((3, 3), np.uint8)))[:, :, None]


# ---- the run -------------------------------------------------------------------------------------------------------

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    if check:
        args.remove(check)
        os.makedirs(check, exist_ok=True)
    inp, outp = args[:2]
    first_p = args[2] if len(args) > 2 else "out/takes/K08_cel.mp4"
    cuts = fix_k06.check_cuts(inp)
    if cuts != CUTS:
        sys.exit(f"cuts on {inp} are {cuts}, not {CUTS}")
    # pass 1: cut 8's drawings, for the tail's region
    cap = cv2.VideoCapture(inp)
    cap.set(cv2.CAP_PROP_POS_FRAMES, TAIL_CUT[0])
    drawings = []
    for k in range(*TAIL_CUT):
        ok, fr = cap.read()
        if (k - TAIL_CUT[0]) % 2 == 0:
            drawings.append(fr)
    cap.release()
    tw, tpx = tail_region(drawings)
    held_tail = drawings[0][TAIL_ZONE[1]:TAIL_ZONE[3], TAIL_ZONE[0]:TAIL_ZONE[2]].astype(np.float32)
    print("tail region:", tpx, "px")
    del drawings

    cap = cv2.VideoCapture(inp)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", "yuv420p", "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    looks = {name: fix_k06.Held(cfg["box"], (lambda c: (lambda fr: fix_look(fr, c)))(cfg)) for name, cfg in LOOKS.items()}
    k = 0
    specks, dots = [], []
    keep7 = cut7_region()
    first = cv2.VideoCapture(first_p)
    while True:
        ok, fr = cap.read()
        ok1, old = first.read()
        if not ok:
            break
        g = fr
        if TAIL_CUT[0] <= k < TAIL_CUT[1]:
            x0, y0, x1, y1 = TAIL_ZONE
            g = g.copy()
            z = g[y0:y1, x0:x1].astype(np.float32)
            g[y0:y1, x0:x1] = np.clip(np.round(held_tail * tw + z * (1 - tw)), 0, 255).astype(np.uint8)
        if any(a <= k < b for a, b in SPECK_CUTS):
            g, npx = fix_specks(g)
            specks.append(npx)
        if KEEP_CUT[0] <= k < KEEP_CUT[1]:
            x0, y0, x1, y1 = SPECK_BOX
            g = g.copy()
            g[y0:y1, x0:x1] = np.clip(np.round(old[y0:y1, x0:x1] * keep7 + g[y0:y1, x0:x1] * (1 - keep7)), 0, 255)
        else:
            g, npx = fix_dots(g)
            dots.append(npx)
        for name, cfg in LOOKS.items():
            f0, f1 = cfg["frames"]
            if not f0 <= k < f1:
                continue
            before = g
            g, info = looks[name].apply(g, (k - f0) % 2 == 0)
            if info is not None:
                print(name, k, *info)
                if check:
                    bx0, by0, bx1, by1 = cfg["box"]
                    a = cv2.resize(fr[by0:by1, bx0:bx1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
                    b = cv2.resize(g[by0:by1, bx0:bx1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
                    cv2.imwrite(f"{check}/{name}_{k:03d}.png", np.vstack([a, np.full((4, a.shape[1], 3), 255, np.uint8), b]))
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        k += 1
    enc.stdin.close()
    enc.wait()
    print("frames", k, "; light specks taken out: per frame", min(specks), "to", max(specks), "px; ceiling dots:",
          min(dots), "to", max(dots), "px")


if __name__ == "__main__":
    main()
