"""Take 12's free fixes (the author's CapCut take 1, "The drawer", 2 December 2026): five picture fixes on the take and
a sixth after the cel pass; the sound is copied as it is.

1. A red shape at the right edge of the opening wide (cut 1, frames 0-94). Beyond the glass wall's right-hand mullion
   (x 1242-1261) the model draws a red shape cut off by the frame's edge (x 1250-1279, y 597-719: two rounded red
   tips like fingers, a stalk and a red mass at the bottom, outlined in dark red), which is not in E08 or in take 11's
   last frame and reads as something red standing behind the glass. It is filled in every frame of the cut: the
   mullion's columns (a plain vertical bar) with their own colour from rows 610-679; the glass right of it (x 1262-1279)
   with the rows of the glass left of the mullion (x 1222-1240, which carries the glass's downward lightening and the
   floor line at y 699-700), shifted by each column's offset measured just above the shape (rows 582-594), with a
   little grain (1.2 levels). What is filled: the red (hue 0-12 or 170-180, saturation 90 and up, value 60 and up) in
   x 1246-1279, y 590-719, grown 3 px over its dark outline, with a 1 px soft edge outward.
2. The monitor's bezel badge (cuts 2 and 4, frames 95-170 and 244-347): it reads "BCLC" (light x 622-664,
   y 684-695, in a dark halo), writing that is not designed. Take 11's free fix put P06's linked-rings mark there
   (tools/fix_k11.py, badge_patch); the same mark is drawn here in this badge's own colours (its light letters and
   dark halo, measured on each cut's median), centred where the letters were, from a smooth fill of the bezel round
   it. The monitor is held still in both cuts, so each cut's patch is laid where the frame matches that cut's median
   (within 25 levels; nothing crosses the bezel in this take).
3. The desktop's report dialog (cut 4, frames 299-347). When the pointer clicks the close box, the blue SOUL INTAKE
   window dissolves away (frames 299-307) onto the Employee of Eternity desktop, but an Inactivity Report dialog stays
   open over it: P06's own desktop has that dialog, and the take copies it. Its four field labels are garbled
   ("woyris:", "Sci", "Eock", "Reavorr:"; P06's own read "loyee:", "Sta", "End:", "Reason:"), and its title is
   P06's "Inactivity" with no dot on the second i. The labels are taken out (their dark strokes inpainted from the
   dialog's paper round them inside x 440-556, y 310-498, left of the fields), leaving four empty fields under the
   title; the first i's dot (x 549-561, y 209-220) is copied 38 px right, over the dotless stem (x 590-596). From
   frame 308 the screen is held, so the correction is measured once on frame 320; the labels and the title do not move
   or scale through the dissolve (matched at 1.00 scale, 0 px), so there it is laid in at the dissolve's own weight
   (frame = (1 - w) x frame 298 + w x frame 320, w fitted per frame on the corrected pixels themselves).
4. The plaques in the drawer (cut 6, frames 424-476). The drawer is E09's (take 2's drawer insert), and so are its
   plaques: four plaques show writing, and three are garbled or mirrored ("ALNYEE OF / SOETERNITY", "DAWDIZE OF /
   ETERNITY" upside down, a mirrored vertical one) and the fourth misspelt ("EMPLIYES OF"). Each plaque's own letters
   are taken out (dark strokes in the plate's middle, filled by a quadratic fit of the plate's own colour) and P07's
   "EMPLOYEE OF / ETERNITY" is laid on its plate in perspective (the plate's four corners placed by hand on frame 460,
   P07's front plaque mapped onto them), in each plaque's own ink colour, keeping each plaque's way up (the line nearer
   the plate's top edge as the take has it, never mirrored). The top-left plaque runs under the badge, which is left
   on top (the lettering is cut by it). The drawer is held still from frame 448, and there the correction (corrected
   plate minus frame 460) is added where the frame matches frame 460. While it slides out (424-447, a new drawing every
   2 frames) each plaque's corrected plate is carried on the drawer's own motion (a homography from SIFT matches
   between each frame and frame 460: 9-14 inliers in 424-427, when the drawer is still under the desk, and those
   frames are left as they are; 50-800 from 428) with a gain per channel for the shadow under the desk (the three
   gains within 20 % of each other, or nothing is laid: the first try let the desk top's orange take a moved plate
   where the plate itself was still hidden), and laid in whole wherever the plate shows: where the
   frame and the moved plate agree within 16 levels after a 7 x 7 maximum (which takes the letters out of the
   comparison), opened, pieces under 150 px dropped, eroded 1 px. The model's in-betweens draw their garbled letters
   differently from frame 460, so adding a difference there left both sets of letters. The desk's edge that still
   hides the back of the drawer stays on top.
5. The upright plaque at the back of the drawer in the award cut (cut 7, frames 477-596): it is mirrored ("CINNIBGE 08
   / LIYNIELI"). It gets the same lay-in (corners placed on frame 478, a horn tip over its lower end left out), and
   its corrected plate is laid in wherever the plaque shows (carry_award): the award's horns and Stan's hands pass in
   front of it (488-572), and the horns are the plate's own gold, so where it shows is found by neighbourhood (7 x 7
   mean within 9 levels of frame 478, grown over pixels within 22, pieces under 150 px dropped, eroded 1 px), not pixel
   by pixel (a per-pixel test laid letters on the horn). From 585 the background goes soft (the take racks focus to
   the badge), so the plate is softened by the same blur (the Gaussian that best turns frame 478 into the frame: 0.6
   px at 584, 2.5-3 px to 595, 6 px at 596); from 597 the badge covers it. Old letters are left in a 1-3 px band along
   a passing horn's edge in the 2-frame drawings where it crosses the plaque (488-490, 570-573).
   Checked at 2-4x beside the take: frames 0, 60, 96, 300-307, 320, 347, 424-447, 460, 476-500, 520, 560-596.
6. After the cel pass (fix_k12.py cel): cel_look keeps the drawing on screen where the source changed by less than 8
   since the last drawing, and the window's slow dissolve left pieces of the closed window on the desktop's dialog to
   the end of cut 4. The cel stage runs the same pass with the monitor's glass drawn whole from frame 300 (see cel()).

Sound is copied as it is.

Not touched here (reported in prompts/K12_the-drawer.md): the report dialog still open over the desktop (P06's desktop
has it; a clean wallpaper under it cannot be had for free), the second badge left lying in the drawer while he holds
one up (cut 7, 590-649, soft in the background), the badge smeared to "CIAN" in the drawer's in-betweens (426-435), the
rack focus, the skull on Stan's desk (kept for continuity).

Order:
  fix_k12.py out/takes/K12_capcut_take1.mp4 out/takes/K12_fixed.mp4 --pix-fmt yuv444p
  remove_watermark.py out/takes/K12_fixed.mp4 out/takes/K12_clean.mp4 0.0 0.0 0.16 0.07 --grow 2 --pix-fmt yuv444p
  cel_look.py out/takes/K12_clean.mp4 out/takes/K12_cel_v1.mp4 --full --no-grade   (the plain pass, for comparison)
  fix_k12.py cel out/takes/K12_clean.mp4 out/takes/K12_cel.mp4                   (the same pass, the screen redrawn)

Usage: fix_k12.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
       fix_k12.py cel CLEAN.mp4 OUT.mp4
"""
import os
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
REFS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "refs")

# 1. the red shape at the edge
CUT1 = (0, 95)                              # end exclusive
RED_BOX = (1246, 590, 1280, 720)            # x0, y0, x1, y1
RED_SRC_ROWS = (582, 595)                  # just above the shape (it starts at y 597)
GLASS_X = 1262                              # the mullion is x 1242-1261
LEFT_STRIP = (1222, 1241)                   # the glass left of the mullion
# 2. the bezel badge
SCREEN_CUTS = [(95, 171), (244, 348)]
BADGE_BOX = (606, 676, 680, 704)
BADGE_HOLE = (8, 4, 66, 24)                 # in the box: x0, y0, x1, y1 (letters x 622-664, y 684-695, halo 3 px)
BADGE_CENTRE = (643.0, 689.5)
MATCH = 25
# 3. the desktop dialog
DIALOG = (299, 348)
DIALOG_REF, DIALOG_PRE = 320, 298
LABEL_BOX = (440, 310, 556, 498)
DOT_SRC = (549, 209, 562, 221)              # x0, y0, x1, y1: the first i's dot
DOT_SHIFT = 38                              # to the dotless i (stem x 590-596; the first i's stem x 552-558)
# 4. the drawer's plaques: corners on frame 460 going round, and which way up the text goes on them
DRAWER = (424, 477)
DRAWER_REF, DRAWER_STILL = 460, 448
DRAWER_PLAQUES = [
    ([(377.5, 205.3), (407.5, 218.3), (353.2, 284.7), (323.2, 271.7)], "fwd"),     # top left, under the badge's edge
    ([(613.75, 206.25), (643.75, 207.5), (637.5, 278.75), (606.25, 276.25)], "rot180"),  # upright, back middle
    ([(492.5, 343.75), (588.75, 331.25), (592.5, 357.5), (497.5, 371.25)], "fwd"),  # the middle one
    ([(805, 330), (856.25, 385), (823.75, 406.25), (773.75, 342.5)], "fwd"),         # right
]
BADGE_IN_DRAWER = [(238, 243), (375, 268), (362, 372), (183, 340)]   # frame 460: the badge lying over plaque 1's end
DRAWER_SIFT_MASK = [(200, 190), (1050, 240), (1040, 440), (180, 420)]
DRAWER_MATCH = 16
MIN_INLIERS = 40                            # below this (424-427: 9-14) the drawer is still under the desk
# 5. the award cut's upright plaque
AWARD = (477, 597)
AWARD_REF = 478
AWARD_PLAQUE = ([(517.5, 281), (566, 271), (605, 410), (557.5, 422.5)], "rot180")
AWARD_HORN = [(604, 383), (592, 382), (565, 405), (540, 445), (585, 445), (610, 400)]  # a horn tip over its lower end
AWARD_BOX = (500, 255, 625, 440)
AWARD_MATCH = 22
PLATE_ALWAYS = True
CHECK = (0, 60, 96, 300, 303, 306, 320, 347, 426, 430, 432, 436, 440, 446, 460, 476, 477, 486, 490, 500, 570, 574,
         580, 588, 592, 596)


# ---------------------------------------------------------------------------------------------- general helpers
def harmonic_fill(img, mask, iters=800):
    out = img.astype(np.float32).copy()
    m = mask > 0
    out[m] = cv2.blur(img, (31, 31)).astype(np.float32)[m]
    for _ in range(iters):
        out[m] = cv2.blur(out, (3, 3))[m]
    return out


def feather(mask, px):
    k = 2 * px + 1
    return cv2.GaussianBlur(mask.astype(np.float32), (k, k), px / 2.0 + 0.01)


# ---------------------------------------------------------------------------------------------- 1. the red shape
def fix_red(g, rng):
    x0, y0, x1, y1 = RED_BOX
    reg = g[y0:y1, x0:x1].astype(np.float32)
    hsv = cv2.cvtColor(g[y0:y1, x0:x1], cv2.COLOR_BGR2HSV).astype(np.int32)
    red = (((hsv[..., 0] <= 12) | (hsv[..., 0] >= 170)) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 60)).astype(np.uint8)
    m = cv2.dilate(red, np.ones((7, 7), np.uint8)) > 0
    fill = np.empty_like(reg)
    # the mullion (x 1242-1261) is a plain vertical bar: its columns from their own clean stretch above the shape
    mx = GLASS_X - x0
    fill[:, :mx] = g[610:680, x0:GLASS_X].astype(np.float32).mean(0)[None]
    # the glass right of it (x 1262-1279) carries the rows of the glass left of the mullion (x 1222-1240: its
    # gradient and the floor line at y 699-700), shifted by each column's offset measured just above the shape
    left = g[y0:y1, LEFT_STRIP[0]:LEFT_STRIP[1]].astype(np.float32).mean(1)            # (rows, 3)
    r0, r1 = RED_SRC_ROWS
    off = (g[r0:r1, GLASS_X:x1].astype(np.float32) -
           g[r0:r1, LEFT_STRIP[0]:LEFT_STRIP[1]].astype(np.float32).mean(1)[:, None]).mean(0)   # (cols, 3)
    fill[:, mx:] = left[:, None] + off[None]
    fill += rng.normal(0, 1.2, fill.shape[:2])[:, :, None]
    a = np.maximum(m.astype(np.float32), feather(m.astype(np.uint8), 1))[:, :, None]   # a 1 px soft edge outward
    g[y0:y1, x0:x1] = np.clip(reg * (1 - a) + fill * a + 0.5, 0, 255).astype(np.uint8)
    return int(red.sum())


# ---------------------------------------------------------------------------------------------- 2. the bezel badge
def badge_patch(med):
    """The badge's box on the cut's median with the letters filled away and P06's linked rings drawn in (as take 11)."""
    x0, y0, x1, y1 = BADGE_BOX
    reg = med[y0:y1, x0:x1].copy()
    gray = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY)
    light_c = np.median(reg[gray > 105], axis=0).astype(np.float32)
    halo_c = np.median(reg[gray < 38], axis=0).astype(np.float32)
    hole = np.zeros(reg.shape[:2], np.uint8)
    hx0, hy0, hx1, hy1 = BADGE_HOLE
    hole[hy0:hy1, hx0:hx1] = 255
    base = harmonic_fill(reg, hole)
    S = 4
    h, w = reg.shape[:2]
    cx, cy = (BADGE_CENTRE[0] - x0) * S, (BADGE_CENTRE[1] - y0) * S
    light = np.zeros((h * S, w * S), np.uint8)
    inner = np.zeros_like(light)
    for dx in (-10.0, 10.0):
        c = (int(round(cx + dx * S)), int(round(cy)))
        cv2.ellipse(light, c, (int(6.8 * S), int(6.0 * S)), 0, 0, 360, 255, -1)
        cv2.ellipse(inner, c, (int(3.4 * S), int(2.6 * S)), 0, 0, 360, 255, -1)
    bar = (int(round(cx - 4.0 * S)), int(round(cy - 1.2 * S)), int(round(cx + 4.0 * S)), int(round(cy + 1.2 * S)))
    cv2.rectangle(light, bar[:2], bar[2:], 255, -1)
    light[inner > 0] = 0
    halo = cv2.dilate(np.maximum(light, inner), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * S + 1, 4 * S + 1)))
    a_halo = cv2.GaussianBlur(cv2.resize(halo, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0,
                              (0, 0), 0.6)[:, :, None]
    a_light = cv2.GaussianBlur(cv2.resize(light, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0,
                               (0, 0), 0.6)[:, :, None]
    out = base * (1 - a_halo) + halo_c * a_halo
    out = out * (1 - a_light) + light_c * a_light
    return out, light_c, halo_c


def fix_badge(g, med, patch):
    x0, y0, x1, y1 = BADGE_BOX
    reg = g[y0:y1, x0:x1].astype(np.float32)
    keep = np.abs(reg - med[y0:y1, x0:x1].astype(np.float32)).max(2) >= MATCH
    a = (~keep).astype(np.float32)[:, :, None]
    g[y0:y1, x0:x1] = np.clip(reg * (1 - a) + patch * a + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------------------------- 3. the dialog
def dialog_delta(ref):
    """The correction on frame 320: the garbled labels inpainted away, the second i given the first i's dot."""
    fixed = ref.copy()
    x0, y0, x1, y1 = LABEL_BOX
    reg = ref[y0:y1, x0:x1]
    L = cv2.cvtColor(reg, cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
    bg = cv2.GaussianBlur(cv2.dilate(L, np.ones((11, 11), np.uint8)), (0, 0), 3)
    text = (((bg - L) > 18).astype(np.uint8))
    text = cv2.dilate(text, np.ones((5, 5), np.uint8))
    fixed[y0:y1, x0:x1] = cv2.inpaint(reg, text * 255, 4, cv2.INPAINT_TELEA)
    sx0, sy0, sx1, sy1 = DOT_SRC
    dot = ref[sy0:sy1, sx0:sx1]
    tgt = fixed[sy0:sy1, sx0 + DOT_SHIFT:sx1 + DOT_SHIFT]
    fixed[sy0:sy1, sx0 + DOT_SHIFT:sx1 + DOT_SHIFT] = np.minimum(tgt, dot)
    return fixed.astype(np.float32) - ref.astype(np.float32), int(text.sum())


def dissolve_weight(g, pre, ref, mask):
    """The dissolve's weight w (frame = (1 - w) pre + w ref), fitted on the corrected pixels themselves: the dissolve is
    not even across the screen (on the labels it runs behind the screen's average: 0.56 against 0.62 at frame 303), and
    the screen's average left the labels' fill 4 levels lighter than the paper round them."""
    a = pre[mask].astype(np.float32)
    b = ref[mask].astype(np.float32)
    f = g[mask].astype(np.float32)
    d = b - a
    return float(np.clip(((f - a) * d).sum() / ((d * d).sum() + 1e-6), 0, 1))


# ---------------------------------------------------------------------------------------------- 4/5. the plaques
def _p07_text():
    p07 = cv2.imread(os.path.join(REFS, "P07_employee-of-eternity.png"))
    src = np.float32([[155.5, 357], [270.5, 357], [270.5, 399], [155.5, 399]])   # P07's front plaque: TL TR BR BL
    x0, y0, x1, y1 = 150, 350, 276, 406
    L = cv2.cvtColor(p07[y0:y1, x0:x1], cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
    a = np.clip((118.0 - L) / 70.0, 0, 1)            # its plate is L 123-156 (OpenCV LAB), its ink 33-50
    m = np.zeros_like(a)
    tb = np.float32([[0.15, 0.16], [0.86, 0.16], [0.86, 0.82], [0.15, 0.82]])  # the text box: no rivets, no border
    w, h = src[1, 0] - src[0, 0], src[2, 1] - src[1, 1]
    cv2.fillPoly(m, [(tb * [w, h] + src[0] - [x0, y0]).astype(np.int32)], 1.0)
    full = np.zeros(p07.shape[:2], np.float32)
    full[y0:y1, x0:x1] = a * m
    return src, full


P07_SRC, P07_ALPHA = _p07_text()


def quad_options(q):
    """The ways P07's TL, TR, BR, BL can sit on a plate with the text along its long side (never mirrored)."""
    q = np.float32(q)
    if np.linalg.norm(q[2] - q[1]) > np.linalg.norm(q[1] - q[0]):
        q = np.roll(q, -1, axis=0)
    return {"fwd": q, "rot180": np.roll(q, 2, axis=0)}


def quad_uv(q, u0, u1, v0, v1):
    q = np.float32(q)

    def P(u, v):
        top = q[0] + (q[1] - q[0]) * u
        bot = q[3] + (q[2] - q[3]) * u
        return top + (bot - top) * v
    return np.float32([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])


def fit_fill(img, region, holes, seed=12):
    """Holes filled with a quadratic surface fitted (with outliers dropped) on region minus holes, plus its grain."""
    ys, xs = np.nonzero(region & ~holes)
    hy, hx = np.nonzero(holes & region)
    out = img.astype(np.float32).copy()
    if len(xs) < 30 or len(hx) == 0:
        return out
    cx, cy = xs.mean(), ys.mean()

    def A(x, y):
        x = x.astype(np.float32) - cx
        y = y.astype(np.float32) - cy
        return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], 1)
    Ab = A(xs, ys)
    rng = np.random.default_rng(seed)
    for c in range(3):
        v = img[ys, xs, c].astype(np.float32)
        keep = np.ones(len(v), bool)
        for _ in range(3):
            coef, *_ = np.linalg.lstsq(Ab[keep], v[keep], rcond=None)
            res = v - Ab @ coef
            sd = res[keep].std() + 1e-3
            keep = np.abs(res) < 2.2 * sd
        out[hy, hx, c] = A(hx, hy) @ coef + rng.normal(0, 0.5 * sd, len(hx))
    return out


def plaque_lay_in(img, quad, orient, exclude=None):
    """img with the plaque's own letters taken out and P07's text laid on its plate. Returns (float image, zone)."""
    h, w = img.shape[:2]
    opts = quad_options(quad)
    L = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)[:, :, 0].astype(np.float32)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    zm = np.zeros((h, w), np.uint8)
    cv2.fillPoly(zm, [np.int32(np.round(quad_uv(opts["fwd"], 0.085, 0.915, 0.1, 0.9)))], 255)
    qm = np.zeros((h, w), np.uint8)
    cv2.fillPoly(qm, [np.int32(np.round(quad_uv(opts["fwd"], 0.03, 0.97, 0.06, 0.94)))], 255)
    zone, inside = zm > 0, qm > 0
    if exclude is not None:
        zone &= ~(exclude > 0)
        inside &= ~(exclude > 0)
    bgL = cv2.GaussianBlur(cv2.dilate(L, np.ones((9, 9), np.uint8)), (0, 0), 2)
    dark = ((bgL - L) > 14) & zone
    cand = inside & ~((bgL - L) > 10)
    Lp = np.percentile(L[cand], 60)
    Sp = np.median(hsv[:, :, 1][cand])
    pale = zone & (hsv[:, :, 1] < 0.6 * Sp) & (L > Lp)          # paper lying over the plate (the badge)
    pale = cv2.dilate(pale.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    zone &= ~pale
    dark &= ~pale
    text = (cv2.dilate((((bgL - L) > 10) & zone).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & zone
    plate = inside & ~pale & ~text & (np.abs(L - Lp) < 25) & (hsv[:, :, 1] > 0.6 * Sp)
    ink = np.median(img[dark & (L < np.percentile(L[dark], 35))], axis=0).astype(np.float32)
    blank = fit_fill(img, plate | text, text)
    soft = cv2.GaussianBlur(text.astype(np.float32), (0, 0), 0.7)[:, :, None]
    blank = blank * soft + img.astype(np.float32) * (1 - soft)
    H = cv2.getPerspectiveTransform(P07_SRC, np.float32(opts[orient]))
    a = (cv2.warpPerspective(P07_ALPHA, H, (w, h), flags=cv2.INTER_LINEAR) * zone).astype(np.float32)[:, :, None]
    return blank * (1 - a) + ink * a, (zone | text)


def poly_mask(pts, shape=(720, 1280)):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.int32(pts)], 255)
    return m


class DrawerTracker:
    def __init__(self, ref):
        self.sift = cv2.SIFT_create(3000)
        self.bf = cv2.BFMatcher()
        self.kr, self.dr = self.sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), poly_mask(DRAWER_SIFT_MASK))

    def H(self, f):
        mk = np.zeros(f.shape[:2], np.uint8)
        mk[130:470, 100:1100] = 255
        kf, df = self.sift.detectAndCompute(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), mk)
        if df is None or len(kf) < 10:
            return None, 0
        good = [a for a, b in self.bf.knnMatch(self.dr, df, k=2) if a.distance < 0.75 * b.distance]
        if len(good) < 8:
            return None, 0
        s = np.float32([self.kr[a.queryIdx].pt for a in good])
        d = np.float32([kf[a.trainIdx].pt for a in good])
        H, inl = cv2.findHomography(s, d, cv2.RANSAC, 2.0)
        n = int(inl.sum()) if inl is not None else 0
        return (H if n >= MIN_INLIERS else None), n


def carry(g, ref, fixed, zone, H, thr, blur=0.0, replace=False):
    """Carry a plaque's correction to frame g: its plate moved by H (the drawer's motion) and softened by blur (the
    rack focus), with a gain for the light (the shadow under the desk). Held frames take the correction (fixed - ref)
    where g matches the plate; moving frames (replace) take the corrected plate itself wherever the plate shows, as the
    model's in-betweens draw their garbled letters differently and a difference would leave both."""
    h, w = g.shape[:2]
    zone8 = zone.astype(np.uint8) * 255
    if H is not None:
        wref = cv2.warpPerspective(ref, H, (w, h), flags=cv2.INTER_LINEAR).astype(np.float32)
        wfix = cv2.warpPerspective(fixed, H, (w, h), flags=cv2.INTER_LINEAR).astype(np.float32)
        wz = cv2.warpPerspective(zone8, H, (w, h), flags=cv2.INTER_NEAREST) > 0
    else:
        wref, wfix, wz = ref.astype(np.float32), fixed.astype(np.float32), zone
    if blur > 0:
        wref = cv2.GaussianBlur(wref, (0, 0), blur)
        wfix = cv2.GaussianBlur(wfix, (0, 0), blur)
        wz = cv2.dilate(wz.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    gf = g.astype(np.float32)
    if wz.sum() < 20:
        return 0.0
    ratio = gf[wz] / np.maximum(wref[wz], 1.0)
    ok = np.all((ratio > 0.6) & (ratio < 1.4), axis=1)          # pixels that are plausibly the moved plate
    if ok.sum() < 20:
        return 0.0
    gain = np.median(ratio[ok], axis=0)
    if gain.max() / max(gain.min(), 1e-3) > 1.2:               # a shadow darkens all three alike; a different colour
        return 0.0                                              # (the desk top's orange where the plate is hidden) not
    if replace:
        k = np.ones((7, 7), np.uint8)                           # a max filter takes the letters out of the comparison
        vis = (np.abs(cv2.dilate(gf, k) - cv2.dilate(wref * gain, k)).mean(2) < thr) & wz
        vis = cv2.morphologyEx(vis.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(vis)  # stray matches on a horn or a hand are small: dropped
        vis = np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 150]).astype(np.uint8)
        vis = cv2.erode(vis, np.ones((3, 3), np.uint8)) > 0
        frac = vis.sum() / max(wz.sum(), 1)
        if frac < 0.05:
            return float(frac)
        a = (feather(vis.astype(np.uint8), 1) * vis)[:, :, None]
        out = gf * (1 - a) + wfix * gain * a
    else:
        match = (np.abs(gf - wref * gain).mean(2) < thr) & wz
        match = cv2.morphologyEx(match.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        frac = match.sum() / max(wz.sum(), 1)
        if frac < 0.2:
            return float(frac)
        a = (feather(match.astype(np.uint8), 1) * match)[:, :, None]
        out = gf + a * (wfix - wref) * gain
    g[:] = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    return float(frac)


def carry_award(g, ref, fixed, zone, thr, blur=0.0):
    """The award cut's plaque: held, but the award's horns and Stan's hands pass in front of it, and from 585 the
    background goes soft. Where it shows is found by its neighbourhood, not pixel by pixel (the horns are the plate's
    gold, and single pixels of a horn matched the plate: the first try laid letters on the horn): pixels whose 7 x 7
    neighbourhood matches frame 478 on average within 9 levels, grown over pixels within thr, pieces under 150 px
    dropped. Where the plaque shows whole (90 % or more) the corrected plate is laid in (frames 574-584 redraw the old
    letters slightly differently, and a difference left both); where something covers part of it, the correction
    (fixed - ref) is added to the part that shows, so the frame's own pixels stay under the cover's edge."""
    wref, wfix = ref.astype(np.float32), fixed.astype(np.float32)
    if blur > 0:
        wref = cv2.GaussianBlur(wref, (0, 0), blur)
        wfix = cv2.GaussianBlur(wfix, (0, 0), blur)
    gf = g.astype(np.float32)
    ratio = gf[zone] / np.maximum(wref[zone], 1.0)
    ok = np.all((ratio > 0.8) & (ratio < 1.25), axis=1)
    gain = np.median(ratio[ok], axis=0) if ok.sum() >= 50 else np.ones(3, np.float32)
    d = np.abs(gf - wref * gain).mean(2)
    seed = (cv2.blur(d, (7, 7)) < 9) & zone
    cand = (d < thr) & zone
    vis = seed.astype(np.uint8)
    for _ in range(4):
        vis = cv2.dilate(vis, np.ones((3, 3), np.uint8)) & cand.astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(vis)
    vis = np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 150]).astype(np.uint8)
    vis = cv2.erode(vis, np.ones((3, 3), np.uint8)) > 0
    frac = vis.sum() / max(zone.sum(), 1)
    if frac < 0.02:
        return float(frac), "none"
    a = (feather(vis.astype(np.uint8), 1) * vis)[:, :, None]
    if PLATE_ALWAYS or frac >= 0.9:
        out, mode = gf * (1 - a) + wfix * gain * a, "plate"
    else:
        out, mode = gf + a * (wfix - wref) * gain, "diff"
    g[:] = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    return float(frac), mode


def best_blur(g, ref, box):
    x0, y0, x1, y1 = box
    r = ref[y0:y1, x0:x1].astype(np.float32)
    f = g[y0:y1, x0:x1].astype(np.float32)
    best = (np.median(np.abs(f - r)), 0.0)
    for s in (0.6, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0):
        e = np.median(np.abs(f - cv2.GaussianBlur(r, (0, 0), s)))
        if e < best[0]:
            best = (e, s)
    return best[1]


# ---------------------------------------------------------------------------------------------- main
def read_frames(path, idx):
    cap = cv2.VideoCapture(path)
    want, out, i = set(idx), {}, 0
    while want:
        ok, f = cap.read()
        if not ok:
            break
        if i in want:
            out[i] = f
            want.discard(i)
        i += 1
    return out


def cut_median(path, a, b, step=3):
    cap = cv2.VideoCapture(path)
    fs, i = [], 0
    while i < b:
        ok, f = cap.read()
        if not ok:
            break
        if i >= a and (i - a) % step == 0:
            fs.append(f[BADGE_BOX[1]:BADGE_BOX[3], BADGE_BOX[0]:BADGE_BOX[2]])
        i += 1
    med = np.zeros((720, 1280, 3), np.uint8)
    med[BADGE_BOX[1]:BADGE_BOX[3], BADGE_BOX[0]:BADGE_BOX[2]] = np.median(np.stack(fs), 0).astype(np.uint8)
    return med


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    refs = read_frames(inp, [DIALOG_PRE, DIALOG_REF, DRAWER_REF, AWARD_REF])
    # 2
    screens = []
    for a, b in SCREEN_CUTS:
        med = cut_median(inp, a, b)
        patch, lc, hc = badge_patch(med)
        screens.append((a, b, med, patch))
        print("bezel badge, frames %d-%d: light BGR %s, halo BGR %s" % (a, b - 1, lc.round().tolist(), hc.round().tolist()))
    # 3
    ddelta, nlab = dialog_delta(refs[DIALOG_REF])
    dmask = np.abs(ddelta).max(2) > 3
    print("dialog labels: %d px inpainted" % nlab)
    # 4
    dref = refs[DRAWER_REF]
    dfixed = dref.astype(np.float32).copy()
    dzones = []
    badge_ex = cv2.dilate(poly_mask(BADGE_IN_DRAWER), np.ones((5, 5), np.uint8))
    for k, (q, o) in enumerate(DRAWER_PLAQUES):
        f, z = plaque_lay_in(dfixed.clip(0, 255).astype(np.uint8), q, o, exclude=badge_ex if k == 0 else None)
        dfixed[z] = f[z]
        dzones.append(z)
    dfixed = dfixed.clip(0, 255)
    tracker = DrawerTracker(dref)
    # 5
    aref = refs[AWARD_REF]
    afix, azone = plaque_lay_in(aref, AWARD_PLAQUE[0], AWARD_PLAQUE[1], exclude=poly_mask(AWARD_HORN))
    afixed = aref.astype(np.float32).copy()
    afixed[azone] = afix[azone]
    afixed = afixed.clip(0, 255)

    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    rng = np.random.default_rng(5)
    i, log = 0, {"red": [], "drawer": [], "award": [], "dissolve": []}
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = f.copy()
        if CUT1[0] <= i < CUT1[1]:
            log["red"].append(fix_red(g, rng))
        for a, b, med, patch in screens:
            if a <= i < b:
                fix_badge(g, med, patch)
        if DIALOG[0] <= i < DIALOG[1]:
            wgt = 1.0 if i >= 308 else dissolve_weight(f, refs[DIALOG_PRE], refs[DIALOG_REF], dmask)
            if i < 308:
                log["dissolve"].append((i, round(wgt, 2)))
            g[:] = np.clip(g.astype(np.float32) + wgt * ddelta + 0.5, 0, 255).astype(np.uint8)
        if DRAWER[0] <= i < DRAWER[1]:
            if i >= DRAWER_STILL:
                H, n = None, -1
            else:
                H, n = tracker.H(f)
            if i >= DRAWER_STILL or H is not None:
                fr = [carry(g, dref, dfixed, z, H, DRAWER_MATCH, replace=H is not None) for z in dzones]
            else:
                fr = []
            log["drawer"].append((i, n, [round(v, 2) for v in fr]))
        if AWARD[0] <= i < AWARD[1]:
            s = best_blur(f, aref, AWARD_BOX) if i >= 584 else 0.0
            frac, mode = carry_award(g, aref, afixed, azone, AWARD_MATCH, blur=s)
            log["award"].append((i, s, round(frac, 2), mode))
        if check and i in CHECK:
            cv2.imwrite(f"{check}/fix_{i:03d}.jpg", np.hstack([f, g]), [cv2.IMWRITE_JPEG_QUALITY, 92])
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print("fixed", i, "frames")
    print("red shape px per frame (before the fill): %d-%d" % (min(log["red"]), max(log["red"])))
    print("dissolve weights:", log["dissolve"])
    print("drawer (frame, SIFT inliers or -1 held, matched share of the plaques):", log["drawer"])
    print("award plaque (frame, blur, matched share):", log["award"])


# ---------------------------------------------------------------------------------------------- 6. after the cel pass
SCREEN_RECT = (158, 60, 1122, 662)          # the monitor's glass in cut 4, inside the bezel
DISSOLVE_DRAWINGS = (300, 308)              # cut 4's drawings that start inside the dissolve (on twos from frame 244)
HELD_FROM, HELD_SRC = 308, 320              # the screen is still from frame 308: one drawing, of frame 320


def cel(inp, outp):
    """cel_look.py --full --no-grade, the same pass, with the closed window's leftovers kept off the desktop.

    cel_look keeps the drawing on screen wherever the source has changed by less than 8 (LAB) since the last drawing,
    so still areas stay dead still. The window's dissolve (frames 299-307) changes much of the screen by less than that
    from one drawing to the next, so pieces of the closed SOUL INTAKE window and of the first dialog (its rows, the
    field's edges, light patches where the first dialog's paper was) were never redrawn and stayed on the desktop's
    dialog to the end of the cut (frames 300-347; 3.4 % of the frame off the clean source by more than 15 levels, against
    1.0-1.5 % for the ink alone in the other still cuts). Here the pass is run the same way (cel_look's own render_full,
    its cuts and its colour match; in --full mode a drawing has no boil, so the same source frame gives the same
    drawing) and, inside the monitor's glass only, cut 4's drawings from frame 300 are drawn whole from their own
    source frame (300, 302, 304, 306), and from frame 308, where the screen is still, held on the drawing of frame 320.
    The bezel, the lamp and the notes on the bezel are the pass's own. One encode, as cel_look's; sound as cel_look's.

    Usage: fix_k12.py cel out/takes/K12_clean.mp4 out/takes/K12_cel.mp4"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cel_look as C
    cap = cv2.VideoCapture(inp)
    src_fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cuts = C.find_cuts(frames) + [len(frames)]
    print("source", len(frames), "frames, cuts at", cuts[:-1])
    ci = max(i for i in range(len(cuts) - 1) if cuts[i] <= HELD_SRC)
    samp = frames[cuts[ci]:cuts[ci + 1]][::max(1, (cuts[ci + 1] - cuts[ci]) // 4)][:4]
    gain = C.colour_match(samp, [C.clean_and_ink(f, np.random.default_rng(0), 0.0) for f in samp], "yuv420p")
    x0, y0, x1, y1 = SCREEN_RECT
    m = np.zeros(frames[0].shape[:2], np.float32)
    m[y0:y1, x0:x1] = 1.0
    m = cv2.GaussianBlur(m, (7, 7), 0)[:, :, None]
    drawn = {}

    def drawing(src):
        if src not in drawn:
            drawn[src] = np.clip(C.clean_and_ink(frames[src], np.random.default_rng(0), 0.0).astype(np.float32)
                                 * gain[None, None, :], 0, 255)
        return drawn[src]
    tmp = outp + ".video.mp4"
    h, w = frames[0].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24.0", "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                            *C.SWS, "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k, img in enumerate(C.render_full(frames, src_fps, cuts, 24.0, np.random.default_rng(11), grade=False,
                                          pix="yuv420p")):
        if DISSOLVE_DRAWINGS[0] <= k < cuts[ci + 1]:
            src = HELD_SRC if k >= HELD_FROM else k - (k - cuts[ci]) % 2
            img = np.clip(img.astype(np.float32) * (1 - m) + drawing(src) * m + 0.5, 0, 255).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(img).tobytes())
    enc.stdin.close()
    enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v",
                    "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", outp], check=True)
    os.remove(tmp)
    print("wrote", outp, "; cut 4 gain (B, G, R):", [round(float(v), 3) for v in gain])


if __name__ == "__main__":
    if sys.argv[1] == "cel":
        cel(sys.argv[2], sys.argv[3])
    else:
        main()
