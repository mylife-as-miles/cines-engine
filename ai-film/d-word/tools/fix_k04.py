"""Take 4's free fixes (the author's CapCut take, 2 December 2026): four picture fixes and the silence.

1. The opening wide (frames 0-80): the figure at Stan's corner (Stan) throws his arms up and kicks back cheering; the
   prompt has the floor erupt while Stan stays unmoved. His typing drawing (frame 0) is held over everything he does,
   inside his zone only (where the frame differs from frame 0); the cheering clerks behind stay as drawn, except the
   one right behind his corner (below). Papers falling through the zone are let through (below).
   The clerk behind Stan's corner (x 356-474, y 284-446): in frame 0 he sits typing, green-skinned with teal-tipped
   horns, Stan's colouring; from frame 24 the model turns him into a blonde clerk cheering, whose arms and hair rose
   above the first round's zone (y 335) on a still head. He is held whole from frame 0 (one still, seated clerk) and
   recoloured as a plain background clerk (recolour_wide_clerk): his green skin to a muted red-brown, as the small
   clerks on the floor, and the teal tips of his horns to the horns' own dark brown. (The second round gave him the
   pale clerk tone of 3, hue 11, saturation x0.62: grey-beige skin, brown hair and black teal-tipped horns, Gary's
   colours, with Gary at the right of the same wide.)
   Falling papers: the first round held every changed pixel in the zone, so papers falling there vanished or were cut
   along its straight edges (frame 60: a paper at x 530-610 cut to a sliver at x 600). Now a paper-white patch that
   changed is let through when its surroundings are mostly unchanged floor or wall and it lies mostly outside Stan's
   frame-0 figure (Stan's shirt and cuffs have his moving body round them, or lie on his frame-0 figure, and stay
   held); inside the clerk's box every paper-white patch above his desk is a paper (his and Stan's arms there are not
   paper-white). Where Stan's arm or the cheering clerk crossed in front of a paper, its pieces are joined and the gap
   filled with the paper's own colour.
2. Piper's cut (frames 191-250): her desk carries Stan's brass STAN / MANAGER nameplate. Removed: the desk under it
   filled by a smooth (harmonic) fill from the plate's border, and the keyboard's hidden lower part rebuilt by copying
   its visible cross-section along its slope (key pitch repeats). The layout is held, so one clean patch serves every
   frame; Piper never crosses it.
3. Piper's cut: a green-skinned clerk in a white shirt cheering behind her reads as Stan; his skin is recoloured to the
   pale clerk tone of the two beside him (hue and saturation only, the drawing's shading kept).
4. The clock (frames 661-720): the model's second hand drifts at about 35 s. Redrawn: the red hand painted out of a clean
   plate and drawn again at 3 s, stepping to 4 s and 5 s exactly on the take's own ticks (27.87 and 28.89 s); its third
   tick (29.99 s) lands on the cut. Near the hub (within 80 px) the plate is the clean face mirrored across the hub's
   vertical axis: the inpainting there pulled the hub's dark ring out along the old hand's line, a faint grey tongue
   about 9 L darker than the face 26-45 px from the centre. The hub, the hands and the tick marks are not touched.
5. The silence (20.4-30.04 s, after Stan's line): the take's faint hiss bed (about -51 dB) taken 20 dB lower, the clock's
   ticks kept, so the first true quiet in the film is quiet. Stan's breath in it (22.45-23.9 s, about -39 dB) crosses
   the tick threshold and stays at full level: whether it stays is the author's call.

Second round (2 December, after the check of K04_cel.mp4): the clerk behind Stan's corner held and recoloured, the
falling papers let through Stan's zone (both in 1), and the clock's grey tongue taken out (in 4). Fixes 2, 3 and 5 are
unchanged.
Third round (2 December): the held clerk behind Stan's corner red-brown with dark horn tips, not Gary's colours (in 1).
Nothing else changed. Rebuilt end to end, then only his own pixels spliced into the delivered cel pass (splice_clerk),
since the rebuilt cel pass also flips ink lines elsewhere in the wide.

Usage: fix_k04.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
       fix_k04.py --splice-clerk TAKE.mp4 OLD_CEL.mp4 NEW_CEL.mp4 OUT.mp4   (the third round's last step: splice_clerk)
"""
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import soundfile as sf

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
SR = 48000

# 1. the opening wide
WIDE = (0, 81)
WIDE_CLERK = (356, 284, 474, 446)      # the clerk behind Stan's corner (his raised hands reach x 362 and y 300)
STAN_ZONE = np.array([[100, 335], [356, 335], [356, 284], [474, 284], [474, 540], [600, 540], [600, 720], [0, 720],
                      [0, 400], [100, 400]], np.int32)  # his kick reaches x 600 at floor level; the clerk's box added
STAN_FIGURE = np.array([[195, 358], [287, 358], [292, 440], [297, 488], [320, 492], [320, 600], [304, 700], [332, 720],
                        [148, 720], [158, 640], [163, 582], [118, 562], [118, 516], [173, 508], [193, 452]],
                       np.int32)       # Stan in frame 0: horns, back, chair, legs, the hand on the keyboard
CLERK_FIGURE = np.array([[415, 318], [442, 318], [444, 345], [440, 372], [420, 374], [418, 440], [396, 440], [398, 370],
                         [402, 340]], np.int32)  # the clerk in frame 0: horns, head, body down to his chair
CLERK_HORNS_Y, CLERK_FACE_Y = 342, 344  # on his figure: his horns above y 342 (tips at y 323-334), his face from y 344
WIDE_SKIN = (37.0, 19.0, 14.0)         # his skin (CIE L, a, b): a muted red-brown, as the small clerks on the floor
                                       # (L 33-44, a 11-26, b 7-24); Gary's grey-beige in the same wide is L 63, a 7, b 15
PAPER_STATIC = 0.6                     # share of unchanged floor or wall round a paper (Stan's shirt: 0.54 at most)
# 2. the nameplate
PLATE = (352, 612, 756, 716)           # x0, y0, x1, y1 around the nameplate and its shadow
PIPER = (191, 251)
KB_SRC = (260, 340)                    # the visible keyboard columns copied along it (edges: kb_top, kb_bottom)
KB_END = 642                           # the keyboard's right end
# 3. the green clerk
CLERK = (895, 0, 1165, 148)
# 4. the clock
CLOCK = (661, 721)
CENTRE, HAND_LEN, HAND_W = (643, 357), 200, 4.6   # measured on the model's hand (207 px to its tip, 4.7 wide)
HUB_AXIS = 644.3                       # the hub's vertical axis: its dark ring spans x 625-663.5 (rows 352-366)
TICKS = [(661, 3), (669, 4), (693, 5)]   # (first frame, seconds shown)


def harmonic_fill(img, mask, iters=600):
    out = img.astype(np.float32).copy()
    m = mask > 0
    out[m] = cv2.blur(img, (61, 61)).astype(np.float32)[m]
    for _ in range(iters):
        avg = cv2.blur(out, (3, 3))
        out[m] = avg[m]
    return out


def clean_nameplate(frame):
    """The desk under the plate filled row by row between the desk's own colour left and right of it; the keyboard's
    hidden lower part rebuilt between its top edge and its measured bottom edge (which slopes more steeply than the
    top), each column copied from the visible keyboard (key pitch repeating) at the same fraction of its height."""
    f = frame.astype(np.float32)
    mask = np.zeros(frame.shape[:2], np.uint8)
    cv2.fillPoly(mask, [np.array([[362, 617], [750, 625], [762, 720], [350, 720]], np.int32)], 255)
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
    mask[int(kb_top(345)):int(kb_bottom(365)) + 1, 345:366] = 255  # the join, blended below
    out = f.copy()
    ys_m, xs_m = np.where(mask > 0)
    y_lo, y_hi = ys_m.min(), ys_m.max()
    xl, xr = xs_m.min() - 3, xs_m.max() + 3
    left_ok = lambda y: y > kb_bottom(xl) + 3
    rows = {}
    for y in range(y_lo, y_hi + 1):
        L = f[y, xl - 8:xl].mean(0) if left_ok(y) else None
        win = f[y, xr:xr + 24]
        hv = cv2.cvtColor(win.astype(np.uint8)[None], cv2.COLOR_BGR2HSV)[0]
        desk = hv[:, 2] > 150  # the desk's own colour there (not its dark edge lines)
        R = win[desk].mean(0) if y >= 614 and desk.sum() >= 4 else None
        rows[y] = (L, R)
    valid_L = [y for y, (L, R) in rows.items() if L is not None]
    valid_R = [y for y, (L, R) in rows.items() if R is not None]
    for y, (L, R) in rows.items():
        if L is None:
            L = rows[min(valid_L, key=lambda v: abs(v - y))][0]
        if R is None:
            R = rows[min(valid_R, key=lambda v: abs(v - y))][1]
        t = (np.arange(xl, xr + 1) - xl)[:, None] / float(xr - xl)
        out[y, xl:xr + 1] = L[None, :] * (1 - t) + R[None, :] * t
    span = KB_SRC[1] - KB_SRC[0]
    for x in range(xl, KB_END + 1):
        yt, yb = kb_top(x), kb_bottom(x)
        xs = KB_SRC[0] + ((x - KB_SRC[0]) % span)
        yts, ybs = kb_top(xs), kb_bottom(xs)
        for y in range(int(np.ceil(yt)), int(yb) + 1):
            if mask[y, x] == 0:
                continue
            fr = (y - yt) / (yb - yt)
            out[y, x] = f[int(round(yts + fr * (ybs - yts))), xs]
    # the join with the visible keyboard at the mask's left edge: a short horizontal blend, so no seam line shows
    for y in range(int(kb_top(349)), int(kb_bottom(363)) + 1):
        a, b = out[y, 347], out[y, 365]
        for x in range(348, 365):
            t = (x - 347) / 18.0
            out[y, x] = a * (1 - t) + b * t
    cv2.line(out, (KB_END, int(kb_top(KB_END))), (KB_END, int(kb_bottom(KB_END))), (40, 32, 44), 2, cv2.LINE_AA)
    soft = cv2.GaussianBlur(mask, (5, 5), 0).astype(np.float32)[:, :, None] / 255.0
    return f * (1 - soft) + out * soft


def kb_top(x):
    return 586 + 0.0875 * (x - 250)


def kb_bottom(x):
    # measured 646 at x=240 to 661 at x=350 (the near bevel); further right it runs parallel to the top edge
    return 646 + 0.136 * (x - 240) if x <= 350 else 661 + 0.095 * (x - 350)


def recolour_clerk(frame, box=CLERK, hue_lo=15):
    """A clerk's green skin to the pale clerk tone (hue 11, saturation x0.62), the drawing's shading kept (Piper's
    cut)."""
    x0, y0, x1, y1 = box
    reg = frame[y0:y1, x0:x1]
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    green = ((h >= hue_lo) & (h <= 38) & (s >= 45) & (v >= 45)).astype(np.uint8) * 255
    green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = cv2.GaussianBlur(green, (5, 5), 0).astype(np.float32)[:, :, None] / 255.0
    new = hsv.copy()
    new[:, :, 0] = 11
    new[:, :, 1] = s * 0.62
    new = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out = frame.astype(np.float32)
    out[y0:y1, x0:x1] = reg.astype(np.float32) * (1 - a) + new * a
    return out


def recolour_wide_clerk(frame, figure, box=WIDE_CLERK, skin=WIDE_SKIN):
    """The clerk behind Stan's corner in the opening wide, so he reads as a plain background clerk and not as Gary (grey-
    beige skin, brown hair, black horns with teal tips, sitting at the right of the same wide) or Stan (green skin).
    Only his own pixels on his frame-0 figure change; his hair, suit, chair, the desk and the papers are kept.
    Skin: his green skin pixels (hue 12-38, as recolour_clerk with hue_lo 12; his face's shaded side is a yellower
    green) on his face, from y 344, to a muted red-brown (WIDE_SKIN): each pixel keeps its own lightness offset from the
    face's mean (the drawing's shading) and its chroma relative to the face's mean (0.7-1.3), feathered 5 px.
    Horn tips: the teal (CIE a below 6, down to the tip's own a, about -30) turned to the horns' own dark brown (the
    median of their dark pixels, L about 22), a soft weight from 0 to 1 over the tip and its anti-aliased edge; the
    tip's own light and shade kept at 0.15, and no pixel it touches left greener or bluer than 0.8 of the horn's a and
    b, so no teal or grey-green fringe is left on the pink wall behind. Returns the frame as float32 BGR."""
    x0, y0, x1, y1 = box
    reg = frame[y0:y1, x0:x1]
    fg = figure[y0:y1, x0:x1] > 0
    yy = np.arange(y0, y1, dtype=np.float32)[:, None] * np.ones((1, x1 - x0), np.float32)
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    lab = cv2.cvtColor(reg.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)  # L 0-100, a and b signed
    L, a, b = lab[:, :, 0], lab[:, :, 1], lab[:, :, 2]
    out = lab.copy()
    green = ((h >= 12) & (h <= 38) & (s >= 45) & (v >= 45) & fg & (yy >= CLERK_FACE_Y)).astype(np.uint8) * 255
    green = cv2.morphologyEx(green, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = green > 0
    sa = cv2.GaussianBlur(green, (5, 5), 0).astype(np.float32) / 255.0
    c = np.hypot(a, b)
    w = np.clip(c / c[m].mean(), 0.7, 1.3)
    tl, ta, tb = skin
    new = np.dstack([L + (tl - L[m].mean()), ta * w, tb * w])
    out = out * (1 - sa[:, :, None]) + new * sa[:, :, None]
    horn = fg & (yy < CLERK_HORNS_Y)
    a_lo = 6.0
    a_tip = np.percentile(a[horn & (a < 0)], 10)
    t = (np.clip((a_lo - a) / (a_lo - a_tip), 0, 1) ** 0.5) * horn
    t = np.clip(1.4 * cv2.GaussianBlur(t.astype(np.float32), (3, 3), 0.8), 0, 1)
    t[~(cv2.dilate(horn.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)] = 0
    dark = horn & (L < 26) & (a > 3)
    lh, ah, bh = np.median(L[dark]), np.median(a[dark]), np.median(b[dark])
    l_tip = np.median(L[horn & (t >= 0.8)])
    nl = out[:, :, 0] * (1 - t) + (lh + 0.15 * (L - l_tip)) * t
    na = out[:, :, 1] * (1 - t) + ah * t
    nb = out[:, :, 2] * (1 - t) + bh * t
    tip = t > 0.02
    out[:, :, 0] = nl
    out[:, :, 1] = np.where(tip, np.maximum(na, 0.8 * ah), na)
    out[:, :, 2] = np.where(tip, np.maximum(nb, 0.8 * bh), nb)
    bgr = cv2.cvtColor(out.astype(np.float32), cv2.COLOR_Lab2BGR) * 255.0
    touched = ((sa > 0) | (t > 0))[:, :, None]
    res = frame.astype(np.float32)
    res[y0:y1, x0:x1] = np.where(touched, bgr, reg.astype(np.float32))
    return res


def falling_papers(f, moved, zone, figure, clerk_figure):
    """The papers falling through Stan's zone: paper-white patches (warm white, as his shirt is) that changed from
    frame 0, kept where most of the ring round them (3-6 px out, past the paper's own outline) is unchanged floor or
    wall and most of the patch is off Stan's frame-0 figure. Measured over the wide: papers 0.66 and up, Stan's shirt
    and cuffs 0.54 at most. In the clerk's box, above his desk, every such patch is a paper. Papers Stan's arm or the
    cheering clerk crossed come in pieces: pieces within 20 px are joined, and where their hull is no more than 1.8
    times the pieces, the part of the hull a wide changed figure covered (an arm: what survives a 5 px opening, so not
    the papers' own outlines or the floor between two papers; and over the clerk's frame-0 figure all of it, since
    Stan's green hand over the green clerk's face hardly differs from frame 0) is filled with the paper's own colour;
    hold_wide uses that fill only where it holds frame 0.
    Returns the paper mask, the gap mask and the gap's fill colours."""
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    paperish = (v >= 200) & (s <= 100) & ((h <= 22) | (h >= 170))
    near_zone = cv2.dilate(zone, np.ones((15, 15), np.uint8)) > 0
    figures = cv2.morphologyEx((moved & ~paperish).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    figures = cv2.morphologyEx(figures, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    figures = cv2.dilate(figures, np.ones((3, 3), np.uint8))  # and their own ink outline
    figures |= clerk_figure
    n, lab, st, _ = cv2.connectedComponentsWithStats((paperish & moved).astype(np.uint8), connectivity=8)
    H, W = moved.shape
    keep = np.zeros((H, W), np.uint8)
    cx0, _, cx1, _ = WIDE_CLERK
    for k in range(1, n):
        x, y, w, hh, area = st[k]
        if area < 12:
            continue
        ys, xs = slice(max(0, y - 8), min(H, y + hh + 8)), slice(max(0, x - 8), min(W, x + w + 8))
        c = (lab[ys, xs] == k).astype(np.uint8)
        if not (c.astype(bool) & near_zone[ys, xs]).any():
            continue
        ring = (cv2.dilate(c, np.ones((13, 13), np.uint8)) > 0) & (cv2.dilate(c, np.ones((5, 5), np.uint8)) == 0)
        static = (ring & ~moved[ys, xs]).sum() / max(1, ring.sum())
        on_stan = (c.astype(bool) & figure[ys, xs]).sum() / area
        in_box = x >= cx0 - 4 and x + w <= cx1 + 40 and y + hh <= 425
        if (static >= PAPER_STATIC and on_stan < 0.5) or in_box:
            keep[ys, xs] |= c
    gap = np.zeros((H, W), bool)
    fill = np.zeros(f.shape, np.float32)
    ng, glab, gst, _ = cv2.connectedComponentsWithStats(cv2.dilate(keep, np.ones((21, 21), np.uint8)), connectivity=8)
    for k in range(1, ng):
        x, y, w, hh, _ = gst[k]
        ys, xs = slice(y, y + hh), slice(x, x + w)
        p = (keep[ys, xs] > 0) & (glab[ys, xs] == k)
        if p.sum() < 12:
            continue
        hull = np.zeros(p.shape, np.uint8)
        cv2.fillConvexPoly(hull, cv2.convexHull(np.argwhere(p)[:, ::-1].astype(np.int32)), 1)
        if hull.sum() > 1.8 * p.sum():
            continue
        g = (cv2.erode(hull, np.ones((5, 5), np.uint8)) > 0) & ~p & (figures[ys, xs] > 0)
        if not g.any():
            continue
        inner = cv2.erode(p.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        gap[ys, xs] |= g
        fill[ys, xs][g] = np.median(f[ys, xs][inner if inner.sum() >= 8 else p], 0)
    return keep, gap, fill


def hold_wide(f, stan, still, zone, figure, clerk_box, clerk_figure):
    """The opening wide: Stan's frame-0 drawing held where the frame changed in his zone, the clerk behind his corner
    held whole (recoloured, in still), the falling papers let through."""
    moved = np.abs(f.astype(np.int16) - stan).max(2) > 22
    hold = cv2.bitwise_and(cv2.dilate(moved.astype(np.uint8) * 255, np.ones((9, 9), np.uint8)), zone)
    hold = cv2.bitwise_or(hold, clerk_box)
    paper, gap, fill = falling_papers(f, moved, zone, figure, clerk_figure)
    gap &= hold > 0
    g = np.where(gap[:, :, None], fill, f.astype(np.float32))
    through = cv2.bitwise_or(cv2.dilate(paper * 255, np.ones((7, 7), np.uint8)), gap.astype(np.uint8) * 255)
    a = cv2.GaussianBlur(hold, (7, 7), 0).astype(np.float32) / 255.0
    a *= 1 - cv2.GaussianBlur(through, (3, 3), 0).astype(np.float32) / 255.0
    a = a[:, :, None]
    return g * (1 - a) + still * a


def clock_plate(frame):
    """The model's second hand taken out as a band along its own line (found from its red pixels), so its pale
    anti-aliased edges go too; the face filled in (OpenCV inpainting). Within 80 px of the centre the inpainting pulled
    the hub's dark ring out along the band (a grey tongue, L 60-64 on the face's 73, 26-45 px out), so there the band
    and 4 px round it (the hand's soft shadow) take the clean face mirrored across the hub's vertical axis, the hub's
    own drop shadow included; below the hub only its left half (the old hand's side; the right half's mirror would be
    the old hand). The hub, the dark ring, the hands and the ticks are kept exactly."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    red = ((h <= 6) | (h >= 172)) & (s >= 110) & (v >= 110)
    yy, xx = np.mgrid[0:frame.shape[0], 0:frame.shape[1]]
    r = np.hypot(xx - CENTRE[0], yy - CENTRE[1])
    hub = r <= 17
    sel = red & (r > 20) & (r < 230)
    ang = np.radians(np.median(np.degrees(np.arctan2(xx[sel] - CENTRE[0], -(yy[sel] - CENTRE[1]))) % 360))
    reach = r[sel].max() + 4
    band = np.zeros(frame.shape[:2], np.uint8)
    end = (int(CENTRE[0] + reach * np.sin(ang)), int(CENTRE[1] - reach * np.cos(ang)))
    tail = (int(CENTRE[0] - 26 * np.sin(ang)), int(CENTRE[1] + 26 * np.cos(ang)))
    cv2.line(band, tail, end, 255, 11)
    # and its soft trailing smear (up to 8 px to one side near the hub): every pixel in a wedge round the old angle
    # that is redder than the face's own pink (saturation about 70)
    a_deg = (np.degrees(np.arctan2(xx - CENTRE[0], -(yy - CENTRE[1]))) % 360)
    diff = np.abs((a_deg - np.degrees(ang) + 180) % 360 - 180)
    wedge = (diff <= 9) & (r > 15) & (r < reach + 6) & (s > 78)
    band[wedge] = 255
    band = cv2.dilate(band, np.ones((3, 3), np.uint8))
    band[hub] = 0
    band[(r > 175) & (v < 120)] = 0  # the dark tick marks near the rim stay as drawn (the hand never covers them)
    colour = np.median(frame[sel & (s >= 140)], 0)
    plate = cv2.inpaint(frame, band, 4, cv2.INPAINT_TELEA)
    side = ~((yy > CENTRE[1]) & (xx >= HUB_AXIS - 0.5))
    near = (cv2.dilate(band, np.ones((9, 9), np.uint8)) > 0) & (r > 17) & (r < 80) & side & ((band > 0) | (v >= 120))
    mirror = cv2.remap(frame, (2 * HUB_AXIS - xx).astype(np.float32), yy.astype(np.float32), cv2.INTER_LINEAR)
    a = cv2.GaussianBlur(near.astype(np.float32), (5, 5), 0)
    a[~(cv2.dilate(near.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)] = 0
    a[hub | ((band == 0) & (v < 120))] = 0  # dark pixels outside the band (ring, hands, ticks) exactly as drawn
    a = a[:, :, None]
    plate = np.clip(np.round(plate * (1 - a) + mirror * a), 0, 255).astype(np.uint8)
    return plate, hub, colour


def draw_hand(plate, original, hub, colour, seconds, scale=4):
    big = cv2.resize(plate, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    ang = np.radians(seconds * 6)
    cx, cy = CENTRE
    end = (cx + HAND_LEN * np.sin(ang), cy - HAND_LEN * np.cos(ang))
    tail = (cx - 22 * np.sin(ang), cy + 22 * np.cos(ang))
    p = lambda q: (int(round(q[0] * scale)), int(round(q[1] * scale)))
    cv2.line(big, p(tail), p(end), tuple(int(c) for c in colour), int(round(HAND_W * scale)), cv2.LINE_AA)
    out = cv2.resize(big, (plate.shape[1], plate.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    out[hub] = original[hub]  # the hub drawn over the hand, as on the model's clock
    return out


def fix_audio(inp, tmp):
    wav = os.path.join(tmp, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vn", "-ac", "2", "-ar", str(SR), wav], check=True)
    a, _ = sf.read(wav, always_2d=True)
    m = np.abs(a.mean(1))
    gain = np.ones(len(a))
    s0 = int(20.4 * SR)
    ramp = int(0.25 * SR)
    gain[s0:] = 10 ** (-20 / 20)
    gain[s0:s0 + ramp] = np.linspace(1, 10 ** (-20 / 20), ramp)
    env = np.array([m[i:i + 240].max() for i in range(0, len(m), 240)])
    for k, e in enumerate(env):  # the clock's ticks kept at full level, with short ramps round them
        t = k * 240
        if t > s0 + ramp and 20 * np.log10(e + 1e-9) > -34:
            a0, a1 = max(s0, t - int(0.03 * SR)), min(len(a), t + int(0.12 * SR))
            win = np.ones(a1 - a0)
            r = int(0.01 * SR)
            win[:r] = np.linspace(10 ** (-20 / 20), 1, r)
            win[-r:] = np.linspace(1, 10 ** (-20 / 20), r)
            gain[a0:a1] = np.maximum(gain[a0:a1], win)
    out = os.path.join(tmp, "fixed.wav")
    sf.write(out, a * gain[:, None], SR)
    return out


def splice_clerk(take, old_cel, new_cel, outp):
    """The third round on the delivered cel pass. Rebuilt end to end (this script, remove_watermark, cel_look --full
    --no-grade), the cel pass redraws the whole wide from an input that differs by encode noise, and that flips some
    ink lines (about 1,800 px a frame by more than 20 levels, on papers, Gary and the cabinets). So only the clerk's own
    pixels are taken from the rebuilt pass (NEW_CEL): those recolour_wide_clerk changes on frame 0, grown 2 px (the ink
    round them) and feathered 5 px, the same mask in every frame of the wide (0-80). They are laid into the delivered
    pass (OLD_CEL) in YUV 4:2:0 as decoded (no colour conversion; the mask averaged 2x2 for the chroma), those 81 frames
    encoded as cel_look encodes (x264 crf 14, preset slow, yuv420p), and frames 81-720 (from the IDR at the wide's cut)
    and the sound copied packet for packet."""
    cap = cv2.VideoCapture(take)
    ok, f0 = cap.read()
    h, w = f0.shape[:2]
    figure = np.zeros((h, w), np.uint8)
    cv2.fillPoly(figure, [CLERK_FIGURE], 1)
    touched = (np.abs(recolour_wide_clerk(f0, figure) - f0.astype(np.float32)).max(2) > 0).astype(np.uint8)
    m = cv2.GaussianBlur(cv2.dilate(touched, np.ones((5, 5), np.uint8)).astype(np.float32), (5, 5), 0)
    box = np.zeros((h, w), np.float32)
    x0, y0, x1, y1 = WIDE_CLERK
    box[y0:y1, x0:x1] = 1
    m *= box
    mc = cv2.resize(m, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    n = WIDE[1]
    fsize = w * h * 3 // 2

    def yuv(path):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt",
                              "yuv420p", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(n, fsize)

    old, new = yuv(old_cel), yuv(new_cel)
    tmp = tempfile.mkdtemp()
    seg_a, seg_b, vid = (os.path.join(tmp, p) for p in ("a.mp4", "b.mp4", "v.mp4"))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt",
                            "yuv420p", seg_a], stdin=subprocess.PIPE)
    for i in range(n):
        o, q = old[i].astype(np.float32), new[i].astype(np.float32)
        planes = []
        for sl, mm, shp in ((slice(0, w * h), m, (h, w)), (slice(w * h, w * h * 5 // 4), mc, (h // 2, w // 2)),
                            (slice(w * h * 5 // 4, fsize), mc, (h // 2, w // 2))):
            po, pq = o[sl].reshape(shp), q[sl].reshape(shp)
            planes.append(np.round(po * (1 - mm) + pq * mm).astype(np.uint8).ravel())
        enc.stdin.write(np.concatenate(planes).tobytes())
    enc.stdin.close()
    enc.wait()
    t_cut = n / 24.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t_cut:.6f}", "-i", old_cel, "-map", "0:v", "-c", "copy",
                    "-avoid_negative_ts", "make_zero", seg_b], check=True)
    extradata = lambda p: subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_streams", "-show_data",
                                          p], capture_output=True, text=True, check=True).stdout.split("extradata=")[1]
    if extradata(seg_a).split("extradata_size")[0] != extradata(seg_b).split("extradata_size")[0]:  # same SPS/PPS
        raise SystemExit("the new frames' SPS/PPS differ from the old pass's: not spliced")
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        fh.write(f"file '{seg_a}'\nfile '{seg_b}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-auto_convert", "0", "-i", lst, "-c",
                    "copy", vid], check=True)  # no auto_convert: the old packets stay byte for byte, no SPS/PPS added
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", old_cel, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    outp], check=True)
    for p in (seg_a, seg_b, vid, lst):
        os.remove(p)
    os.rmdir(tmp)
    print("spliced the clerk into frames 0-%d:" % (n - 1), int((m > 0).sum()), "px in the mask")


def main():
    if "--splice-clerk" in sys.argv:
        k = sys.argv.index("--splice-clerk")
        splice_clerk(*sys.argv[k + 1:k + 5])
        return
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    tmp = tempfile.mkdtemp()
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    h, w = frames[0].shape[:2]
    zone = np.zeros((h, w), np.uint8)
    cv2.fillPoly(zone, [STAN_ZONE], 255)
    figure = np.zeros((h, w), np.uint8)
    cv2.fillPoly(figure, [STAN_FIGURE], 255)
    clerk_box = np.zeros((h, w), np.uint8)
    x0, y0, x1, y1 = WIDE_CLERK
    clerk_box[y0:y1, x0:x1] = 255
    clerk_figure = np.zeros((h, w), np.uint8)
    cv2.fillPoly(clerk_figure, [CLERK_FIGURE], 1)
    stan = frames[WIDE[0]].astype(np.int16)
    still = recolour_wide_clerk(frames[WIDE[0]], clerk_figure)
    plate_patch = clean_nameplate(frames[PIPER[0]])
    pm = np.zeros((h, w), np.uint8)
    x0, y0, x1, y1 = PLATE
    pm[y0 - 6:y1, x0 - 6:x1 + 4] = 255
    pa = cv2.GaussianBlur(pm, (9, 9), 0).astype(np.float32)[:, :, None] / 255.0
    cplate, hub, hand_colour = clock_plate(frames[CLOCK[0] + 30])
    wav = fix_audio(inp, tmp)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "aac", "-b:a", "256k",
                            outp], stdin=subprocess.PIPE)
    checks = {}
    for i, f in enumerate(frames):
        g = f.astype(np.float32)
        if WIDE[0] <= i < WIDE[1]:
            g = hold_wide(f, stan, still, zone, figure > 0, clerk_box, clerk_figure)
        if PIPER[0] <= i < PIPER[1]:
            g = g * (1 - pa) + plate_patch * pa
            g = recolour_clerk(np.clip(g, 0, 255).astype(np.uint8))
        if CLOCK[0] <= i < CLOCK[1]:
            secs = [s for f0, s in TICKS if i >= f0][-1]
            g = draw_hand(cplate, f.astype(np.float32), hub, hand_colour, secs)
        g = np.clip(g, 0, 255).astype(np.uint8)
        if check and i in (10, 30, 45, 60, 78, 220, 665, 680, 700):
            checks[i] = (f, g)
        enc.stdin.write(g.tobytes())
    enc.stdin.close()
    enc.wait()
    if check:
        for i, (f, g) in checks.items():
            cv2.imwrite(f"{check}/fix_{i}.jpg", np.hstack([f, g]))
    print("fixed", len(frames), "frames")


if __name__ == "__main__":
    main()
