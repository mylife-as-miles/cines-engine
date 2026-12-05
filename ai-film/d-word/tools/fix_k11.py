"""Take 11's free fixes (the author's CapCut take 1, "I have standards", 2 December 2026): three picture fixes; the
sound is copied as it is.

1. The typed name (cut 4, the Inactivity Report insert, frames 341-376). The model types "Stan" into the third row
   letter by letter, but its in-betweens morph the next letter in and it runs on past the name: frames 357-358 read
   "Str" (the "a" half drawn), 364-367 "Stal" ("Stai" at 1x, the "n" half drawn), and the cut ends on "Stanr" (373-374)
   and "Stanni" (375-376). The row is held still (the screen never moves; outside the letters the row differs by at
   most 14 levels between these frames, 0.3-0.7 on average), so the text area (x 488-652, y 356-396, feathered over
   3 px) is taken from the take's own clean drawings: 357-358 show frame 360's "Sta", 364-367 and 373-376 frame 370's
   "Stan". It now types S (345), St (351), Sta (357), Stan (364) and holds "Stan" to the cut, on the take's own
   keystroke frames. Stan's hands at the bottom of the frame are outside the area and play as drawn.
2. The monitor's badge (cut 4, frames 281-376): the bezel badge under the screen reads "GOↄ" (letters, "GOO" at 1x);
   P06's terminal has a small linked-rings mark there (two rings joined by a short bar, like a chain link). The badge
   (light x 617-656, y 683-695, in a dark halo) is filled away from the bezel round it (a smooth fill from the box's
   border, on the cut's median frame) and P06's mark is drawn in its place in the badge's own colours (the letters'
   beige, BGR 130/138/166; the halo's dark, 40/35/45), the same height (12 px) and nearly the same width (34 px, was
   40), centred where the badge was, softened to the take's own edge softness. The monitor is held still, so one patch
   serves the cut; it is laid only where the frame still matches the cut's median (within 25 levels), so Stan's hands,
   which come up past the bezel at 331-338 (over the badge's box only in 337-338, the thumb's edge), stay as drawn,
   with their dark ink line kept for 2 px round them.
3. Chaz's tail (cuts 6 and 9). Chaz's sheet (C03) has no tail and the package's negatives forbid one; the model gives
   him a thin crimson tail that hangs behind his legs as he walks in (cut 6, frames 465-482) and as he stands and walks
   off at Stan's desk (cut 9, frames 657-718). Both backgrounds are held, so the tail is painted out from a clean plate
   of the same cut: cut 6's from the median of frames 495-512 (Chaz has walked on to the right; inside x 0-330, y 540-720
   nothing else moves there), cut 9's from the median of frames 712-720 (both have left; x 760-1280, y 520-720; from
   x 1160 frame 720 alone, as Chaz is still leaving at the right edge until frame 719).
   The tail is found by its own bright crimson (hue 168-180 or 0-2, saturation 110 and up, value 85-150, at least 30
   levels off the plate): its pieces of 40 px or more that reach the bottom of the frame, and pieces within 30 px of
   those (where his leg hides the middle of it). Grown from there over its outline and root: pixels red over green and
   blue by a half or more (R/max(G,B) 1.55 and up: the tail's ink 2.3, its fill 2.0, a half blend with the wall 1.6;
   his jeans and the wall are 1.2-1.4), with blue at least green less 4 (Ron's brown tail and the desk's wood have green
   well over blue), value 170 or less and at least 12 levels off the plate, in pieces joined to the core or within
   40 px of it with some bright crimson in them (the root under his hem is cut off from the rest by the hem's ink);
   dark pixels within 6 px of his cream hem (its own ink and shadow) are left out of the growing. Then a 2 px fringe of
   the tail's dark ink edge (value 120 or less), except within 3 px of his jeans' fill or his hem, whose own ink lines
   run there and are kept. The plate is laid on that mask at full strength, no feather (round it the frame already is
   the plate or his leg), and where the mask lies within 2 px of the jeans' fill (the tail crossed the edge of his leg
   and the plate left a light seam there, frames 479-481 and 687-705) it is the leg's ink colour (BGR 33/30/47, measured
   on his outline) instead. His jeans, hem and knees, Ron's brown tail and the bag's and boxes' red stripes are not
   caught. In 675-678 the tail is hidden behind his legs in the take itself.
   Crimson tail pixels in the two boxes over these frames: 59,428 in the take, 2,924 after (stripes, flecks of the
   wall, a hem's edge); the detector above finds no tail in any frame of the output.

Not fixed here (reported in prompts/K11_standards.md): every folder tab reads "A-F" (the package: A, B, C, D, E, F;
the take's own lettering and P06 have no B, C, D or E to lay in, and the tabs move under his hands through the riffle);
Stan's "ah" at 16.75 s; the skull is kept for continuity; looks into the lens in the square-on layouts.

Order:
  fix_k11.py out/takes/K11_capcut_take1.mp4 out/takes/K11_fixed.mp4 --pix-fmt yuv444p
  remove_watermark.py out/takes/K11_fixed.mp4 out/takes/K11_clean.mp4 0.0 0.0 0.16 0.07 --grow 2 --pix-fmt yuv444p
  cel_look.py out/takes/K11_clean.mp4 out/takes/K11_cel.mp4 --full --no-grade

Usage: fix_k11.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]

# 1. the typed name
TEXT_BOX = (488, 356, 652, 396)            # x0, y0, x1, y1: the third row's text area
TEXT_SRC = {357: 360, 358: 360, 364: 370, 365: 370, 366: 370, 367: 370, 373: 370, 374: 370, 375: 370, 376: 370}
# 2. the badge
CUT4 = (281, 377)                          # end exclusive
BADGE_BOX = (606, 676, 668, 704)           # the badge and its halo, with a margin of bezel
BADGE_CENTRE = (636.5, 689.5)
LIGHT = (130, 138, 166)                    # BGR: the letters' beige (median of the badge's light pixels)
HALO = (40, 35, 45)                        # BGR: the badge's dark halo
MATCH = 25                                 # a frame takes the patch where it is within this of the cut's median
# 3. Chaz's tail
TAIL = [  # (frames, end exclusive), plate frames (end exclusive), box x0, y0, x1, y1
    ((465, 483), (495, 513), (0, 540, 330, 720)),
    ((657, 721), (712, 721), (760, 520, 1280, 720)),
]
PLATE_EDGE = (1160, 720)   # cut 9: Chaz is still at the right edge in 712-718 (x 1166 and up), so from x 1160 the plate
                           # is frame 720 alone, the only frame there with nobody in it
LEG_INK = (33, 30, 47)                     # BGR: the ink line round his jeans (measured 31-35, 29-32, 45-49)
CHECK = (282, 336, 338, 357, 364, 373, 376, 465, 467, 471, 479, 481, 482, 660, 673, 679, 681, 685, 687, 693, 699, 705, 709)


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


def badge_patch(med):
    """The badge's box on the cut's median with the letters filled away and P06's linked rings drawn in."""
    x0, y0, x1, y1 = BADGE_BOX
    reg = med[y0:y1, x0:x1].copy()
    hole = np.zeros(reg.shape[:2], np.uint8)
    hole[3:-3, 6:-6] = 255                 # the letters and their halo (light x 617-656, y 683-695; halo 2-3 px)
    base = harmonic_fill(reg, hole)
    S = 4                                  # drawn at 4x and reduced, for soft, even edges
    h, w = reg.shape[:2]
    cx, cy = (BADGE_CENTRE[0] - x0) * S, (BADGE_CENTRE[1] - y0) * S
    light = np.zeros((h * S, w * S), np.uint8)
    inner = np.zeros_like(light)
    for dx in (-10.0, 10.0):               # two rings, centres 20 px apart
        c = (int(round(cx + dx * S)), int(round(cy)))
        cv2.ellipse(light, c, (int(6.8 * S), int(6.0 * S)), 0, 0, 360, 255, -1)
        cv2.ellipse(inner, c, (int(3.4 * S), int(2.6 * S)), 0, 0, 360, 255, -1)
    bar = (int(round(cx - 4.0 * S)), int(round(cy - 1.2 * S)), int(round(cx + 4.0 * S)), int(round(cy + 1.2 * S)))
    cv2.rectangle(light, bar[:2], bar[2:], 255, -1)   # the short bar joining them
    light[inner > 0] = 0
    halo = cv2.dilate(np.maximum(light, inner), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * S + 1, 4 * S + 1)))
    a_halo = cv2.resize(halo, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    a_light = cv2.resize(light, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    a_halo = cv2.GaussianBlur(a_halo, (0, 0), 0.6)[:, :, None]
    a_light = cv2.GaussianBlur(a_light, (0, 0), 0.6)[:, :, None]
    out = base * (1 - a_halo) + np.array(HALO, np.float32) * a_halo
    out = out * (1 - a_light) + np.array(LIGHT, np.float32) * a_light
    return out


def fix_badge(g, med, patch):
    x0, y0, x1, y1 = BADGE_BOX
    reg = g[y0:y1, x0:x1].astype(np.float32)
    hand = (np.abs(reg - med[y0:y1, x0:x1].astype(np.float32)).max(2) >= MATCH).astype(np.uint8)
    # a hand crossing the box (only frames 337-338, the thumb's edge) is kept with its dark ink line round it; the old
    # badge's light strokes next to it are not dark, so they still take the patch (a plain 2 px margin left a sliver)
    dark = cv2.cvtColor(reg.astype(np.uint8), cv2.COLOR_BGR2GRAY) < 75
    keep = (hand > 0) | ((cv2.dilate(hand, np.ones((5, 5), np.uint8)) > 0) & dark)
    a = feather((~keep).astype(np.uint8), 1)[:, :, None] * (~keep)[:, :, None]
    g[y0:y1, x0:x1] = np.clip(reg * (1 - a) + patch * a + 0.5, 0, 255).astype(np.uint8)


def fix_text(g, src):
    x0, y0, x1, y1 = TEXT_BOX
    m = np.zeros(g.shape[:2], np.uint8)
    m[y0 + 3:y1 - 3, x0 + 3:x1 - 3] = 1
    a = feather(m, 3)[y0 - 6:y1 + 6, x0 - 6:x1 + 6, None]
    reg = g[y0 - 6:y1 + 6, x0 - 6:x1 + 6].astype(np.float32)
    s = src[y0 - 6:y1 + 6, x0 - 6:x1 + 6].astype(np.float32)
    g[y0 - 6:y1 + 6, x0 - 6:x1 + 6] = np.clip(reg * (1 - a) + s * a + 0.5, 0, 255).astype(np.uint8)


def tail_mask(reg, pl):
    """Where to lay the plate: Chaz's crimson tail with its outline, sparing anything that is not tail or background."""
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV).astype(np.int32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    d = np.abs(reg.astype(np.int32) - pl.astype(np.int32)).max(2)
    core = (((h >= 168) | (h <= 2)) & (s >= 110) & (v >= 85) & (v <= 150) & (d > 30)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    H = reg.shape[0]
    big = np.zeros(n, bool)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] >= 40 and st[k, cv2.CC_STAT_TOP] + st[k, cv2.CC_STAT_HEIGHT] >= H - 4:
            big[k] = True
    kept = big[lab]
    if kept.any():
        near = cv2.dilate(kept.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))) > 0
        for k in range(1, n):
            if not big[k] and st[k, cv2.CC_STAT_AREA] >= 10 and near[lab == k].any():
                kept |= lab == k
    # its outline and root: red over green and blue by a half or more (R/max(G,B): the tail's ink 2.3, its fill 2.0,
    # a half-and-half blend with the wall 1.6), crimson rather than brown (blue at least green less 4: Ron's brown tail
    # and the desk's wood have green well over blue), not light, and off the plate. His jeans and the wall behind are a
    # mauve grey (1.2-1.4) and the cream shirt hem and pink knees are light, so they are not taken. Taken: the pieces
    # joined to the core, and any piece within 40 px of it with some of the tail's bright crimson in it (the root under
    # his hem, cut off from the rest by the hem's ink). The hem's own dark-red ink line would join the tail where the
    # root meets it, so dark pixels within 6 px of the cream hem (its ink and the shadow under it) are left out of the joining.
    bgr = reg.astype(np.float32)
    ratio = bgr[:, :, 2] / (np.maximum(bgr[:, :, 0], bgr[:, :, 1]) + 1.0)
    cream = ((v >= 170) & (s <= 90) & (d > 10)).astype(np.uint8)
    near_cream = cv2.dilate(cream, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
    bright = ((h >= 168) | (h <= 2)) & (s >= 110) & (v >= 85) & (v <= 150)
    crim = (ratio >= 1.55) & (bgr[:, :, 0] >= bgr[:, :, 1] - 4) & (v <= 170) & (d > 12) & ~(near_cream & ~bright)
    reach = cv2.dilate(kept.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81))) > 0
    n2, lab2 = cv2.connectedComponents((crim & reach).astype(np.uint8), connectivity=8)
    joined = set(np.unique(lab2[kept & (lab2 > 0)]).tolist())
    lit = np.bincount(lab2[bright & (lab2 > 0)].ravel(), minlength=n2)
    ids = [k for k in range(1, n2) if k in joined or lit[k] >= 4]
    tail = np.isin(lab2, ids) | kept
    tail = cv2.morphologyEx(tail.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    # the fringe: 2 px round it, the dark edge of its ink line (darker than 120), except within 3 px of his jeans
    # (a mid mauve grey, value 65 and up, off the plate) or his cream shirt hem, whose own ink lines run there and are
    # kept
    jeans = ((v >= 65) & (v <= 120) & (ratio < 1.5) & (d > 10)).astype(np.uint8)
    jeans = cv2.morphologyEx(jeans, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    protect = cv2.dilate(jeans | cream, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    ring = (cv2.dilate(tail.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0) & (v <= 120)
    lay = tail | (ring & ~protect)
    # where the tail lay over the edge of his leg, the leg's ink line under it is drawn again: what is laid within 2 px
    # of the jeans' fill takes the leg's ink colour instead of the plate (the plate there left a light seam inside the
    # leg's edge, frames 479-481 and 687-705)
    dj = cv2.distanceTransform((1 - jeans).astype(np.uint8), cv2.DIST_L2, 3)
    ink = lay & (dj <= 2.0)
    return lay, ink, int(kept.sum())


def fix_tail(g, plate, box):
    x0, y0, x1, y1 = box
    reg = g[y0:y1, x0:x1]
    pl = plate[y0:y1, x0:x1]
    lay, ink, n = tail_mask(reg, pl)
    if not lay.any():
        return 0, 0
    new = pl.copy()
    new[ink] = LEG_INK
    out = reg.copy()                          # no feather: round the mask the frame already is the plate (or his leg)
    out[lay] = new[lay]
    g[y0:y1, x0:x1] = out
    return n, int(lay.sum())


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None

    # first pass: the frames the fixes take from
    need = set(TEXT_SRC.values()) | set(range(*CUT4))
    for _, (p0, p1), _ in TAIL:
        need |= set(range(p0, p1))
    need.add(PLATE_EDGE[1])
    cap = cv2.VideoCapture(inp)
    keep, i = {}, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i in need:
            keep[i] = f
        i += 1
    n_frames = i
    med4 = np.median(np.stack([keep[j] for j in range(*CUT4)]), 0).astype(np.uint8)
    patch = badge_patch(med4)
    plates = [np.median(np.stack([keep[j] for j in range(p0, p1)]), 0).astype(np.uint8) for _, (p0, p1), _ in TAIL]
    plates[1][:, PLATE_EDGE[0]:] = keep[PLATE_EDGE[1]][:, PLATE_EDGE[0]:]
    src = {j: keep[j] for j in set(TEXT_SRC.values())}
    del keep

    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(3)), int(cap.get(4))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    i, log = 0, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = f.copy()
        if CUT4[0] <= i < CUT4[1]:
            fix_badge(g, med4, patch)
            if i in TEXT_SRC:
                fix_text(g, src[TEXT_SRC[i]])
        for (t0, t1), plate, (_, _, box) in zip([t[0] for t in TAIL], plates, TAIL):
            if t0 <= i < t1:
                n, m = fix_tail(g, plate, box)
                log.append((i, n, m))
        if check and i in CHECK:
            cv2.imwrite(f"{check}/fix_{i}.png", np.hstack([f, g]))
        enc.stdin.write(g.tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print("frames", i, "of", n_frames)
    print("tail (frame, crimson core px, laid px):", [x for x in log if x[1]])
    print("tail frames with nothing found:", [x[0] for x in log if not x[1]])


if __name__ == "__main__":
    main()
