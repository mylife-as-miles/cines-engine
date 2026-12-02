"""Take 6's free fixes (the author's CapCut take 1, "Classic.", 2 December 2026): three picture fixes on the cel pass.

Runs on the finished cel pass, not on the take: out/takes/K06_cel.mp4 (cel_look --full --no-grade: strict twos, the
ink pass) in, out/takes/K06_cel_v2.mp4 out. K06_cel.mp4 is kept as it is. The second check of K06_cel.mp4 found three
faults that can be fixed here for free; the take's own colours are kept (no grade) and the sound stream is copied
untouched. Every fix respects the twos: it is worked out once per drawing (the first frame of each hold) and the same
pixels are laid on every frame that holds that drawing, so no held frame changes on its own.

1. Corkboard dashes (cut 1, frames 0-101; found in drawings 58-100, so frames 58-101). The ink step inked the cork's
   grain along the board's top band as Stan walked past: a row of dark diagonal dashes and a "7"- and "3"-like scribble
   (x 993-1256, y 166-207), held to the cut by the cel pass's gate. The CapCut take (K06_clean.mp4) has plain cork
   there. The dashes start beside Stan's head as he crosses the board (drawing 58, faint) and are at full strength
   from drawing 78; the check named 78-101.
   How: for each drawing, the clean take's source frame of that drawing (cel_look's own rule: the middle of the hold,
   round((kd + 0.5) / 24 * 24) inside the cut, here the drawing's first frame) is cleaned with the cel pass's own
   fill filter (bilateral 7, 14, 5) and colour-matched to the cel frame: the cel-minus-source difference, measured on
   plain cork round the dashes, spread smoothly (normalised Gaussian, sigma 6) and added. A pixel is a dash where the
   cel is darker than that matched source by more than 4.5 L (8-bit Lab) on cork (cork colour, 2 px clear of any
   drawn line or paper, and the board not covered: within 12 of the source frame 20, when nobody is in front of it),
   in groups of 3 px or more; the dash is widened over its soft edge (to 2.5 L darker within 2 px) and replaced by
   the matched source there, feathered over 2 px. On plain cork the cel and the matched source agree within 2 L at
   the 99.9th percentile in every drawing 0-56, so nothing else is touched: Stan's head and ear passing in front, the
   papers, the pins and the frame's ink stay as the cel drew them.
2. Stan's fangs (cut 4, "Classic.", drawings 283, 285, 287, 289, 291 and 293, which the cel holds to frame 298).
   The bottom line of his upper teeth runs plain from the left, then zigzags at x 948-969 (y 437-457): two notches
   up into the teeth with pointed tips down between them, which read as two small fangs. His sheet (C01) has plain
   teeth. The zigzag columns are repainted as a plain row: the line's top edge is fitted (straight, 50 % crossing)
   on its plain part (x 936-948) and carried on to the mouth's corner; above it the upper teeth's cream, filled
   smoothly from the cream round it (a fill that takes only the cream: the notches' ink is not mixed in); below it,
   on the open mouths (283, 285, 291), the mouth's inside, filled from the inside round it (the fang tips' ink and
   cream taken out), and on the closed ones (287, 289, 293) the lower teeth's cream. The line is drawn again in the
   cel's own ink (the median of the line's darkest pixels in that drawing) with exact anti-aliased coverage, as thick
   as the plain part beside it (4.4 px on the open mouths, with the 1.5 px soft dark edge the plain part has towards
   the inside; 3.1-3.8 px measured on the closed ones), and feathered into the drawing over 2 px at both ends.
3. Stan's look (cut 7, "No.", all its drawings 459-509, frames 459-510). His pupils sit converged (the frame-left eye's
   iris at 0.52-0.62 of the eye's width, the frame-right eye's at 0.25-0.37) all through the cut, from his step into the
   centre to the end of "No.", so square-on to camera he looks out at the viewer. Piper is off to the frame's left
   (cuts 6 and 8: she stands at the left looking right, at him). Both irises are moved to the frame-left side of the
   eyes, a side look at her: the frame-left eye's into its outer corner (0.18-0.27 of the eye's width), the frame-right
   eye's to its inner side (0.15-0.26). The offsets are the same in every drawing, 19 px left for the frame-left eye
   and 6 px for the frame-right eye, so nothing jitters (the iris keeps the drawing's own small drift); his step in and
   the camera's push (the eyes move 131 px right and 104 px up over the cut) are followed by finding the eyes in each
   drawing.
   How, per eye: the eye white is found (L above 185, its cream colour), the lid's lower edge is fitted (quadratic,
   subpixel) on the columns the iris does not cut, and the iris is the run of columns where the white starts lower
   (the iris under the lid) widened to every column still darker than the white under the lid. The eye without the
   iris is rebuilt column by column from the two columns IRIS_MARGIN (4) px either side of it, past the iris's soft
   edge, aligned on the lid's lower edge as measured in those two columns (subpixel) and carried straight between
   them; rebuilt from 3 px inside the lid's ink downward, so the lid's top edge stays as drawn, and the source columns
   read above the eye's lower outline. The iris is what the drawing has over that rebuilt eye (the pupil, the red
   ring, its soft edge and the dark top where it meets the lid), with its opacity 1 in its body (more than 50 L darker
   than the white) and unmixed at its edge against the iris colour beside it. It is laid down at the new place in the
   lid's coordinates: each column moved down or up by the difference of the lid's edge (measured on the rebuilt eye,
   every column, smoothed) between the new and the old place, subpixel (cubic), so its top stays under the lid with no
   gap and no step; and at full opacity, nothing of the old white mixed in: out = the iris as drawn + (1 - opacity) x
   (the white here - the white there). It is clipped at the eye's lower outline. Same size, colour, ring and dark
   centre as drawn, as the take draws it: no highlight shows in these drawings.

Checked (2 December) on the encoded K06_cel_v2.mp4 against K06_cel.mp4, at 2x and 4x side by side for every fixed
drawing (the eyes also at 5x and 6x): no dash is left on the cork and Stan, the papers, the pins and the frame are as
drawn (drawings 58-100: 42 to 461 dash pixels found a drawing, 112 to 1,239 pixels changed, all inside x 999-1233,
y 177-203); the teeth read as one plain even row in all six drawings, the line meeting the mouth's corner (227 to 382
pixels a drawing, inside x 946-971, y 429-458); both irises look frame-left in every drawing of cut 7, keep their size,
ring and dark centre and sit at the same place in each eye from drawing to drawing, with no trace at their old place
(1,029 to 1,192 pixels a drawing, inside x 585-822, y 203-332). The moved irises against the cel's, in 8-bit Lab: the
red ring's mean L within 5 (decoded 112-126 against 110-123; a plain re-encode of K06_cel.mp4 alone moves it by up to
4) and its a within 0.5 before the encode, -2.2 to +0.3 decoded (the re-encode alone: -0.6 to +0.8); as many ring
pixels (44-79 against 45-78); the dark centre L 15-29 (16-30 in the cel). At the old place the lid's edge is within
0.3 px of the line through the white either side (frame 491: 211.8-211.9 to the right of the moved iris, against
211.7-211.8 plain).
Before the encode, no pixel outside those three places changes in any of the 721 frames, and every held frame gets its
drawing's patch exactly. Encoded, the output differs from K06_cel.mp4 outside them exactly as much as a plain re-encode
of K06_cel.mp4 through the same pipeline does (max 29, 99.9th percentile at most 12, mean 1.553 in both); against that
re-encode it differs by a mean of 0.049 (x264's rate control and motion search spreading the changed blocks a little,
also into frames before them). Held frames change from their drawing as little as in K06_cel.mp4 (mean 0.006 / 0.016
/ 0.009 in the three places, against 0.004 / 0.017 / 0.008). 721 frames at 24 fps; the sound stream is K06_cel.mp4's,
copied (identical packets).

Second round (2 December, after the check of the first K06_cel_v2.mp4): the look now covers the whole cut (drawings
459-473 still looked at the viewer); the moved iris is laid at full opacity (it had been laid at part opacity over the
rebuilt white with that white already in it, so its ring came out paler: L up 8-15, a down 2-3); it is placed in the
lid's coordinates from the lid's measured edge (a whole-pixel move from a poor lid fit had left a dark tail along the
lid at the old place in the frame-right eye, drawings 481-509); and the eye is rebuilt 4 px either side of the iris,
from inside the lid's ink down, so the iris's soft edge goes with it. Fixes 1 and 2 are unchanged.

Not fixed here: Piper's freckles (cuts 2, 3, 6 and 8: a redraw of her face in four layouts), the soft-focus foregrounds
of cuts 4 and 6, and the phone's voice at 1.0-4.2 s (see the take log in prompts/K06_classic.md).

Order:
  remove_watermark.py out/takes/K06_capcut_take1.mp4 out/takes/K06_clean.mp4 ... --grow 2 --pix-fmt yuv444p
  cel_look.py out/takes/K06_clean.mp4 out/takes/K06_cel.mp4 --full --no-grade
  fix_k06.py out/takes/K06_cel.mp4 out/takes/K06_clean.mp4 out/takes/K06_cel_v2.mp4

Usage: fix_k06.py [CEL.mp4 CLEAN.mp4 OUT.mp4] [--check DIR]
  (defaults out/takes/K06_cel.mp4 out/takes/K06_clean.mp4 out/takes/K06_cel_v2.mp4; --check writes before/after crops
  of every fixed drawing: the cork at 3x, the mouth at 4x, the eyes at 2x)
"""
import os
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
FPS = 24.0
# the cuts as cel_look's find_cuts finds them on K06_clean.mp4 (checked at run time)
CUTS = [0, 102, 186, 249, 261, 305, 381, 459, 511, 573, 647, 721]

# 1. the corkboard
CORK_FRAMES = (0, 102)                 # cut 1, end exclusive
CORK_CROP = (940, 140, 1280, 240)      # x0, y0, x1, y1: worked in this crop
CORK_BAND = (993, 166, 1256, 207)      # the cork's top band under the frame (the dashes lie in it)
PLATE_SRC = 20                         # a source frame with nobody in front of the board
DASH_L, EDGE_L = 4.5, 2.5              # L darker than the matched source: a dash, and its soft edge
# 2. the fangs
FANG_FRAMES = (283, 299)               # cut 4's open-teeth drawings 283-293 (293 held to 298)
FANG_CROP = (880, 415, 1000, 475)
XA, XR = 948, 969                      # the zigzag's columns, repainted (the plain line left, the corner right)
FIT = (936, 949)                       # the plain line's columns its top edge is fitted on
OPEN_THICK, OPEN_SOFT = 4.4, 1.5       # the line on the open mouths, and its soft dark edge towards the inside
# 3. the look
EYE_FRAMES = (459, 511)                # cut 7, all its drawings 459-509
EYE_BOX = (560, 120, 1000, 400)        # where his eyes are looked for
EYE_OFFSETS = (-19, -6)                # px: the frame-left eye's iris, the frame-right eye's iris (left is negative)
IRIS_MARGIN = 4                        # px: the eye is rebuilt from the columns this far either side of the iris


def lab(img):
    return cv2.cvtColor(np.clip(np.round(img), 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)


def src_of(kd, c0, c1):
    """cel_look render_full's source frame for the drawing starting at output frame kd (both at 24 fps)."""
    return min(c1 - 1, max(c0, int(round((kd + 0.5) / FPS * FPS))))


def drawing_start(k, c0):
    return c0 + ((k - c0) // 2) * 2


# ---- 1. the corkboard ----------------------------------------------------------------------------------------------

def cel_clean(img):
    return cv2.bilateralFilter(img, 7, 14, 5)  # cel_look's fill clean-up (draw(), "light")


def norm_blur(v, w, sigma):
    num = cv2.GaussianBlur(v * w[:, :, None], (0, 0), sigma)
    den = cv2.GaussianBlur(w, (0, 0), sigma)
    return num / np.maximum(den, 1e-4)[:, :, None]


def fix_cork(cel, src, plate):
    """The cel frame's crop with the dashes replaced by the matched clean source; and the dash count."""
    x0, y0, x1, y1 = CORK_CROP
    C = cel[y0:y1, x0:x1].astype(np.float32)
    KF = cel_clean(src[y0:y1, x0:x1]).astype(np.float32)
    H, W = C.shape[:2]
    bx0, by0, bx1, by1 = CORK_BAND
    band = np.zeros((H, W), bool)
    band[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = True
    lk, lc = lab(KF), lab(C)
    visible = np.abs(KF - plate).max(2) < 12
    cork = (lk[:, :, 0] > 70) & (lk[:, :, 0] < 115) & (np.abs(lk[:, :, 1] - 151) < 8) & (np.abs(lk[:, :, 2] - 148) < 10)
    legit = cv2.dilate((lk[:, :, 0] < 75).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ok = cv2.erode((visible & cork & ~legit).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    good = (ok & (np.abs(lk[:, :, 0] - lc[:, :, 0]) < 6)).astype(np.float32)
    KM = KF + norm_blur(C - KF, good, 6.0)
    d = lab(KM)[:, :, 0] - lc[:, :, 0]
    core = band & ok & (d > DASH_L)
    n, lb, st, _ = cv2.connectedComponentsWithStats(core.astype(np.uint8), 8)
    core = np.isin(lb, [k for k in range(1, n) if st[k, 4] >= 3])
    grow = cv2.dilate(core.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    m = (cv2.dilate(core.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) | (grow & (d > EDGE_L))
    m &= visible & ~legit
    a = cv2.GaussianBlur(m.astype(np.float32), (5, 5), 1.0)
    a[~(cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)] = 0
    out = C * (1 - a[:, :, None]) + KM * a[:, :, None]
    return np.clip(np.round(out), 0, 255).astype(np.uint8), int(core.sum())


# ---- 2. the fangs --------------------------------------------------------------------------------------------------

def neumann_fill(img, unknown, known, iters=300):
    """Unknown pixels filled smoothly from the known ones only; other pixels take no part (so a cream fill takes no ink
    from the line beside it)."""
    out = img.astype(np.float32).copy()
    w = (unknown | known).astype(np.float32)
    if known.any():
        out[unknown] = out[known].mean(0)
    k = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32)
    wn = cv2.filter2D(w, -1, k, borderType=cv2.BORDER_CONSTANT)
    for _ in range(iters):
        s = cv2.filter2D(out * w[:, :, None], -1, k, borderType=cv2.BORDER_CONSTANT)
        out[unknown] = (s / np.maximum(wn, 1e-6)[:, :, None])[unknown]
    return out


def cross_down(col, y, lvl):
    while y < len(col) - 1:
        a, b = col[y], col[y + 1]
        if a >= lvl > b:
            return y + (a - lvl) / (a - b)
        y += 1
    return np.nan


def fix_fangs(full):
    """The crop with the teeth's zigzag repainted as a plain row; and what was measured."""
    X0, Y0, X1, Y1 = FANG_CROP
    img = full[Y0:Y1, X0:X1]
    L = lab(img)[:, :, 0]
    H, W = L.shape
    colL = lambda x: L[:, x - X0]
    pts = []
    for x in range(*FIT):  # the line's top edge on its plain part: where L crosses 118 under the upper teeth's cream
        col = colL(x)
        pts.append((x, Y0 + cross_down(col, int(np.argmax(col > 185)), 118)))
    pts = np.array(pts)
    keep = np.isfinite(pts[:, 1])
    for _ in range(3):
        p = np.polyfit(pts[keep, 0], pts[keep, 1], 1)
        keep &= np.abs(pts[:, 1] - np.polyval(p, pts[:, 0])) < 0.6
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    yt = np.polyval(p, xx)
    # open or closed: what lies under the plain line (the mouth's dark inside, or the lower teeth's cream)
    under = [colL(x)[int(np.polyval(p, x) - Y0) + 8] for x in range(*FIT)]
    open_mouth = float(np.median(under)) < 150
    if open_mouth:
        thick = OPEN_THICK
    else:
        ths = []
        for x in range(942, 949):
            col = colL(x)
            t = np.polyval(p, x) - Y0
            yi = int(t) + 1
            while yi < len(col) - 1 and col[yi] <= 118:
                yi += 1
            ths.append(yi - 1 + (118 - col[yi - 1]) / (col[yi] - col[yi - 1]) - t)
        thick = float(np.median(ths))
    # is there a zigzag at all: the cream's lower edge leaves the fitted line by more than 2 px in the zigzag columns
    dev = []
    for x in range(XA + 2, XR - 2):
        col = colL(x)
        y = int(np.argmax(col > 185))
        while y < H - 1 and col[y + 1] > 118:
            y += 1
        dev.append(abs(Y0 + y + 0.5 - np.polyval(p, x)))
    info = dict(open=open_mouth, thick=thick, edge948=float(np.polyval(p, 948)), slope=float(p[0]),
                zigzag=float(max(dev)))
    if max(dev) < 2.0:
        return img.copy(), info
    zone = np.zeros((H, W), bool)
    for x in range(XA, XR + 1):
        col = colL(x)
        y0 = int(np.argmax(col > 185))  # the first cream row under the top outline
        if open_mouth:
            y1 = 458 - Y0
        else:  # down the lower teeth, stopping 3 px short of their outline
            yb = np.polyval(p, x) + thick - Y0
            y1 = int(yb) + 6
            while y1 < H - 1 and col[y1] > 150:
                y1 += 1
            y1 = min(y1 - 3, int(yb + 6))
        zone[y0:y1 + 1, x - X0] = True
    win = np.zeros((H, W), bool)
    win[:, XA - 14 - X0:XR + 6 - X0] = True
    up = yy < yt + thick / 2
    lo = ~up
    k_up = win & up & (L > 200) & (yy < yt - 1.0)
    u_up = zone & up & ~k_up
    if open_mouth:
        bad = cv2.dilate(((L < 60) | (L > 120)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        u_lo = zone & lo & (bad | (yy <= yt + thick + 2.5))
        k_lo = (win & lo & ~u_lo & ~zone & (yy > yt + thick + 1.5)) | (win & lo & ~bad & zone & (yy > yt + thick + 2.5))
    else:
        k_lo = win & lo & (L > 200) & (yy > yt + thick + 1.0)
        u_lo = zone & lo & ~k_lo
    f = neumann_fill(img.astype(np.float32), u_up, k_up)
    f = neumann_fill(f, u_lo, k_lo)
    yb = yt + thick
    a = np.clip(np.minimum(yy + 0.5, yb) - np.maximum(yy - 0.5, yt), 0, 1)
    a = cv2.GaussianBlur(a, (3, 3), 0.6)
    if open_mouth:
        sh = np.clip(np.minimum(yy + 0.5, yb + OPEN_SOFT) - np.maximum(yy - 0.5, yb), 0, 1) * 0.5
        a = np.maximum(a, cv2.GaussianBlur(sh, (3, 3), 0.6))
    inkpix = img[(L < 32) & win & (np.abs(yy - (yt + thick / 2)) < thick / 2) & (xx < XA)]
    ink = np.median(inkpix, 0).astype(np.float32) if len(inkpix) > 10 else np.array([24, 22, 42], np.float32)
    out = f * (1 - a[:, :, None]) + ink[None, None, :] * a[:, :, None]
    za = cv2.blur(zone.astype(np.float32), (5, 1))
    za[~(cv2.dilate(zone.astype(np.uint8), np.ones((1, 5), np.uint8)) > 0)] = 0
    res = img.astype(np.float32) * (1 - za[:, :, None]) + out * za[:, :, None]
    info["ink"] = [int(v) for v in ink]
    return np.clip(np.round(res), 0, 255).astype(np.uint8), info


# ---- 3. the look ---------------------------------------------------------------------------------------------------

def find_eyes(img):
    """The two eye whites in the box, left to right: their columns, the white's first and last row per column, the
    lid's lower edge (quadratic, subpixel, on the columns the iris does not cut) and the iris's columns."""
    x0, y0, x1, y1 = EYE_BOX
    lb = lab(img)
    L, a, b = lb[:, :, 0], lb[:, :, 1], lb[:, :, 2]
    wm = ((L > 185) & (np.abs(a - 137) < 9) & (np.abs(b - 146) < 9)).astype(np.uint8)
    wm[:y0] = 0
    wm[y1:] = 0
    wm[:, :x0] = 0
    wm[:, x1:] = 0
    n, lab_, st, _ = cv2.connectedComponentsWithStats(wm, 8)
    comps = sorted([k for k in range(1, n) if st[k, 4] > 150], key=lambda k: -st[k, 4])[:2]
    eyes = []
    for k in sorted(comps, key=lambda k: st[k, 0]):
        x, y, w, h, _ = st[k]
        m = lab_ == k
        cols = np.arange(x, x + w)
        first = np.array([np.argmax(m[:, c]) for c in cols])
        last = np.array([m.shape[0] - 1 - np.argmax(m[::-1, c]) for c in cols])
        edge = []
        for c, f0 in zip(cols, first):
            yy = f0
            while yy > f0 - 8 and L[yy - 1, c] > 118:
                yy -= 1
            a0, a1 = L[yy - 1, c], L[yy, c]
            edge.append(yy - 1 + (118 - a0) / max(a1 - a0, 1e-3))
        edge = np.array(edge)
        sel = (cols > x + 0.1 * w) & (cols < x + 0.9 * w)
        keep = sel.copy()
        for _ in range(5):
            p = np.polyfit(cols[keep], edge[keep], 2)
            r = edge - np.polyval(p, cols)
            keep = sel & (r < 1.2)
        bite = cols[sel & (r > 2.0)]
        if len(bite) == 0:
            return []

        def darker(c):
            ly = int(np.floor(np.polyval(p, c))) + 2
            return L[ly:ly + 8, c].min() < 160

        ix0, ix1 = int(bite.min()), int(bite.max())
        while darker(ix0 - 1):
            ix0 -= 1
        while darker(ix1 + 1):
            ix1 += 1
        eyes.append(dict(x0=int(x), x1=int(x + w - 1), cols=cols, first=first, last=last, lid=p, ix0=ix0, ix1=ix1))
    return eyes


def sample_col(img, x, ys):
    y0 = np.floor(ys).astype(int)
    t = (ys - y0)[:, None]
    return img[y0, x] * (1 - t) + img[y0 + 1, x] * t


def lid_edge(L, x, guess):
    """The lid's lower edge in column x, subpixel: where L rises through 118 going down out of the lid's ink (looked
    for from inside the ink, a few rows above guess)."""
    y = int(round(guess)) - 3
    n = 0
    while L[y, x] >= 118 and n < 5:
        y -= 1
        n += 1
    while L[y + 1, x] < 118 and y < guess + 6:
        y += 1
    a0, a1 = L[y, x], L[y + 1, x]
    return y + (118 - a0) / max(a1 - a0, 1e-3)


def fix_look(full):
    """The eye box with both irises moved by EYE_OFFSETS; and what was measured (None when the eyes are not found as
    expected, and then nothing is changed)."""
    eyes = find_eyes(full)
    bx0, by0, bx1, by1 = EYE_BOX
    if len(eyes) != 2 or not all(45 <= e["x1"] - e["x0"] <= 62 and 8 <= e["ix1"] - e["ix0"] <= 20 for e in eyes):
        return full[by0:by1, bx0:bx1].copy(), None
    f = full.astype(np.float32)
    L = lab(full)[:, :, 0]
    clean = f.copy()
    reg = np.zeros(L.shape, bool)  # the pixels rebuilt
    regs = []
    for e in eyes:  # the eye without its iris: columns from the two either side, aligned on the lid's measured edge
        p = e["lid"]
        lastmap = dict(zip(e["cols"].tolist(), e["last"].tolist()))

        # the two source columns: 4 px clear of the iris, past its soft edge (at most 1-3 px wide in these drawings);
        # a fixed margin, so near-identical drawings get the same rebuild
        xl, xr = max(e["ix0"] - IRIS_MARGIN, e["x0"] + 2), min(e["ix1"] + IRIS_MARGIN, e["x1"] - 2)
        el, er = lid_edge(L, xl, np.polyval(p, xl)), lid_edge(L, xr, np.polyval(p, xr))
        ybot = int(max(e["first"][(e["cols"] >= e["ix0"]) & (e["cols"] <= e["ix1"])])) + 4
        liml, limr = lastmap[xl] - 2, lastmap[xr] - 2  # the source columns are read above the eye's lower outline
        for x in range(xl + 1, xr):
            t = (x - xl) / (xr - xl)
            ex = el + t * (er - el)  # the lid's edge here, carried straight between the two
            y0 = int(np.floor(ex)) - 3  # from inside the lid's ink: its top edge stays as drawn
            rows = np.arange(y0, ybot + 1, dtype=np.float32)
            clean[y0:ybot + 1, x] = ((1 - t) * sample_col(f, xl, np.minimum(rows + (el - ex), liml)) +
                                     t * sample_col(f, xr, np.minimum(rows + (er - ex), limr)))
            reg[y0:ybot + 1, x] = True
        regs.append((xl, xr, int(np.floor(min(el, er))) - 4, ybot))
    Lc = lab(clean)[:, :, 0]
    D = f - clean  # the iris as drawn over the eye without it (0 outside the rebuilt pixels)
    # its opacity: 1 in its body (much darker than the white), unmixed at its soft edge against the iris colour nearby
    core = ((Lc - L) > 50) & (Lc > 150) & reg
    cw = core.astype(np.float32)
    den = cv2.GaussianBlur(cw, (0, 0), 2.0)
    LI = cv2.GaussianBlur(L * cw, (0, 0), 2.0) / np.maximum(den, 1e-4)
    alpha = np.where(Lc - LI > 15, np.clip((Lc - L) / np.maximum(Lc - LI, 1e-3), 0, 1), 1.0)
    alpha[den < 1e-3] = 0
    alpha[core] = 1
    alpha[~reg] = 0
    out = clean.copy()
    info = []
    for e, (xl, xr, ytop, ybot), dx in zip(eyes, regs, EYE_OFFSETS):
        # the lid's lower edge on the eye without irises, every column, smoothed: the iris is laid in lid coordinates
        p = e["lid"]
        cols = np.arange(e["x0"], e["x1"] + 1)
        ec = np.array([lid_edge(Lc, x, np.polyval(p, x)) for x in cols])
        ec = np.convolve(np.pad(ec, 2, mode="edge"), np.array([1, 2, 3, 2, 1]) / 9.0, mode="valid")
        edge_at = lambda x: ec[min(max(x, e["x0"]), e["x1"]) - e["x0"]]
        nx0, nx1 = xl + 1 + dx, xr - 1 + dx
        oy0, oy1 = ytop - 4, ybot + 4
        mx = np.zeros((oy1 - oy0 + 1, nx1 - nx0 + 1), np.float32)
        my = np.zeros_like(mx)
        shifts = []
        for j, x in enumerate(range(nx0, nx1 + 1)):
            s = edge_at(x) - edge_at(x - dx)  # down (+) or up with the lid
            shifts.append(s)
            mx[:, j] = x - dx
            my[:, j] = np.arange(oy0, oy1 + 1) - s
        Ds = cv2.remap(D, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        As = np.clip(cv2.remap(alpha, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0, 1)
        Cs = cv2.remap(clean, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        Cn = clean[oy0:oy1 + 1, nx0:nx1 + 1]
        lastmap = dict(zip(e["cols"].tolist(), e["last"].tolist()))
        yy, xx = np.mgrid[oy0:oy1 + 1, nx0:nx1 + 1]
        lower = np.array([[lastmap.get(int(c), -99) for c in row] for row in xx], np.float32)
        inside = np.clip(lower - yy + 0.5, 0, 1)[:, :, None]  # kept above the eye's lower outline
        # the iris as drawn, at full opacity in its body: out = drawn + (1 - alpha) (white here - white there)
        out[oy0:oy1 + 1, nx0:nx1 + 1] = Cn + inside * (Ds + As[:, :, None] * (Cs - Cn))
        w = e["x1"] - e["x0"]
        xc = (e["ix0"] + e["ix1"]) / 2
        info.append(dict(eye=(e["x0"], e["x1"]), iris=(e["ix0"], e["ix1"]), rebuilt=(xl + 1, xr - 1),
                         rel=round((xc - e["x0"]) / w, 3), rel_new=round((xc + dx - e["x0"]) / w, 3),
                         dy=(round(min(shifts), 2), round(max(shifts), 2))))
    res = np.clip(np.round(out), 0, 255).astype(np.uint8)
    return res[by0:by1, bx0:bx1], info


# ---- the run -------------------------------------------------------------------------------------------------------

def check_cuts(path):
    """cel_look's find_cuts (mean grey change over 20 at 320x180), streamed, on the clean take."""
    cap = cv2.VideoCapture(path)
    cuts, prev, i = [0], None, 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32)
        if prev is not None and np.abs(g - prev).mean() > 20.0:
            cuts.append(i)
        prev = g
        i += 1
    return cuts + [i]


class Held:
    """One fix's state: the drawing it was last worked out on. It is worked out again on the first frame of every
    drawing (the cut's first frame and every second frame after it: cel_look's strict twos) and laid unchanged on the
    frame that holds it, so a held frame never changes on its own. Where the cel pass's gate held a drawing longer
    (cut 4's 293 to 298), the same drawing gives the same pixels again."""

    def __init__(self, box, fix):
        self.box, self.fix = box, fix
        self.res = self.mask = None

    def apply(self, frame, new_drawing, *args):
        """Returns the frame with the fix laid on, and the fix's measurements when this frame starts a new drawing."""
        x0, y0, x1, y1 = self.box
        crop = frame[y0:y1, x0:x1]
        info = None
        if new_drawing or self.res is None:
            self.res, info = self.fix(frame, *args)
            self.mask = np.any(self.res != crop, axis=2)
            info = (info, int(self.mask.sum()))
        out = frame.copy()
        out[y0:y1, x0:x1][self.mask] = self.res[self.mask]
        return out, info


CHECK_CROPS = {"cork": ((985, 160, 1262, 212), 3), "fang": ((900, 420, 995, 465), 4), "look": ((570, 190, 880, 335), 2)}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    if check:
        args.remove(check)
        os.makedirs(check, exist_ok=True)
    defaults = ["out/takes/K06_cel.mp4", "out/takes/K06_clean.mp4", "out/takes/K06_cel_v2.mp4"]
    cel_p, clean_p, outp = (args + defaults[len(args):])[:3]
    cuts = check_cuts(clean_p)
    if cuts != CUTS:
        sys.exit(f"cuts on {clean_p} are {cuts}, not {CUTS}: the frame ranges here would be wrong")
    # the clean take's cut 1 (the cork crop only: the rest is never read), and the empty board
    cx0, cy0, cx1, cy1 = CORK_CROP
    cap = cv2.VideoCapture(clean_p)
    clean = []
    for i in range(CORK_FRAMES[1]):
        ok, fr = cap.read()
        part = np.zeros_like(fr)
        part[cy0:cy1, cx0:cx1] = fr[cy0:cy1, cx0:cx1]
        clean.append(part)
    cap.release()
    plate = cel_clean(clean[PLATE_SRC][cy0:cy1, cx0:cx1]).astype(np.float32)

    cap = cv2.VideoCapture(cel_p)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-i", cel_p, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", "yuv420p", "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    fixes = {"cork": (Held(CORK_CROP, lambda fr, s: fix_cork(fr, clean[s], plate)), CORK_FRAMES),
             "fang": (Held(FANG_CROP, lambda fr: fix_fangs(fr)), FANG_FRAMES),
             "look": (Held(EYE_BOX, lambda fr: fix_look(fr)), EYE_FRAMES)}
    log = []
    k = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        g = fr
        for name, (held, (f0, f1)) in fixes.items():
            if not f0 <= k < f1:
                continue
            extra = (src_of(drawing_start(k, f0), f0, f1),) if name == "cork" else ()
            g, info = held.apply(g, (k - f0) % 2 == 0, *extra)
            if info is not None and info[1]:
                log.append((name, k) + extra + info)
                if check:
                    (x0, y0, x1, y1), sc = CHECK_CROPS[name]
                    a = cv2.resize(fr[y0:y1, x0:x1], None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
                    b = cv2.resize(g[y0:y1, x0:x1], None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC)
                    cv2.imwrite(f"{check}/{name}_{k:03d}.png",
                                np.vstack([a, np.full((4, a.shape[1], 3), 255, np.uint8), b]))
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        k += 1
    enc.stdin.close()
    enc.wait()
    print("frames", k)
    for row in log:
        print(*row)


if __name__ == "__main__":
    main()
