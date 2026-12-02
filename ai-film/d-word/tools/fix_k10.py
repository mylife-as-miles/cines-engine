"""Take 10's free fixes (the author's CapCut take 1, 2 December 2026): the phone's screens.

The take's inserts hold the phone square-on and still, so its screens can be mended from the take itself. Four fixes,
all in the phone inserts: whole frames swapped in 1, writing mended inside the screens in 2-4; the other cuts are not
touched, and the sound is copied as it is.

1. Ghost thumbs and morphing rows: whole drawings swapped for the nearest clean drawing of the take.
   - The personal calendar (frames 205-309): the model draws the swipe as a thumb flicking between a low pose (on the
     grid, rows 3-4) and a high pose (at the top right), with translucent "ghost" thumbs and smears in between (e.g.
     218, 224 and 234 show a see-through thumb with the grid through it; 222, 231 and 239 only a smear; 240 and 298 a
     grey streak under the thumb). A frame counts as clean when, against a plate of the empty screen (the low pose's
     median above row 3, the high pose's median where the low thumb lies), compared within 3 px so the screen's own
     1-2 px jitter does not count, nothing but the solid thumb differs (olive skin, nail and ink, holes filled; a
     5x5 opening drops line-thin differences; the strip x >= 835 where the thumb meets the bezel ignored): at most 100
     pixels differ. Frames 205-247 that are not clean show the nearest clean frame (ties: the earlier one). From 248
     the take cycles every 4 frames (low, high-with-ghost, high at the edge, ghost); there every odd frame shows the
     even frame before it (the take is then on twos), and an even frame that is not clean (266, 270, 288, 298) shows
     the clean frame of the same pose 4 frames away. The swipe is kept as the take times it, a flick between two clean
     poses on twos; the month still never changes (see the take log).
   - The inbox (frames 106-113): as the list scrolls, rows morph: 106 and 108 show "Intake Desk" twice, 107 "Intake
     Derage", 112 "Intake Desk" twice under a cut-off "Intake Derage", 113 a smeared "Shift Coverage". They show 105
     (106-108), 111 (112) and 114 (113) instead.
   Whole frames are swapped, so the right hand comes with its thumb and nothing tears: left of the phone the frames
   swapped differ by 0.29 on average (0.66 at most), the take's own compression noise.
2. The clock at the top of the screens, 10:24 on the sheet (P03):
   - The inbox (frames 79-137) reads "1#:2#": white blobs over the 0 and the 4 (the sheet's own inbox screen has the
     same blob over its 0). The clock is laid in as "10:24": the glyphs' coverage (alpha) taken from frame 215 (the
     personal calendar's 10:24, same font and size), scaled 1.022 and placed so that its "1" and "2" sit on the inbox's
     own (measured: the inbox's "1" 2.5 px and "2" 1.65 px left of frame 215's), in the inbox's own text and status-bar
     colours, over the bar filled smoothly from its edges. Tracked per frame (frame 137 has slid 10 px left).
   - The personal calendar reads 10:20 in frames 218-236 and 282-309 and 10:22 in 237-281 (the contact sheet's
     suspicion); frames 203-217 read 10:24. The last digit is laid in as frame 215's "4" (alpha, in the frame's own colours) wherever the digit
     reads 0 or 2. The work calendar and the Chaz screen read 10:24 already; the lock screen has its big 10:24.
3. The weekday row: the WORK calendar reads "Sun Men", the PERSONAL calendar "Sen Men" (the sheet: "Sun Mon").
   "Sen" gets the work calendar's own "u" (frame 160, which has "Sun"). "Men" gets an "o" made from the take's own
   glyphs: the left half of the bowl of the "d" in "Wed" (frame 215), mirrored about the counter's centre, which gives
   an "o" of the same weight, height and softness, 14 px wide where the "e" was 12. Both laid in as alpha in each
   frame's own text and paper colours, found per frame by matching the word along the row (so the calendars sliding in
   are caught wherever the word is whole and sharp; a word that already reads "Sun" is left alone).
4. The Chaz screen (frames 566-626, a held still): "Never mind" with its caret is typed twice, once at the top of the
   conversation and once in the field. The sheet has the conversation empty and the words only in the field, so the
   top one is taken out: the conversation filled smoothly from its own edges (it is plain cream).

Not changed here: the watermark (remove_watermark.py), the skull (kept for continuity), and what needs a redraw (the
months never change as he swipes; see the take log).

5. The cel pass (mode "cel"): cel_look.py --full --no-grade, run through its own render_full, untouched, with two more
   places where it starts a fresh drawing: frames 141 and 203, the WORK and the PERSONAL calendar at rest after each
   slide. cel_look keeps the drawing on screen wherever the source changes by less than 8 (Lab) since it was drawn,
   and the insert (frames 79-309) is one cut to it, so the slides' faint motion-blurred remains of the inbox's rows
   stayed on screen as pale letter-shaped smears in the WORK calendar's lower rows (frames 141-198) and pale bars in the
   PERSONAL one: visible at 1x on the plain cel_look.py run (kept as out/takes/K10_cel_plain.mp4). Both new starts fall
   on cel_look's own drawing boundaries (each part before them has an even number of frames), so every drawing is the
   same source frame with the same line boil as on the plain run, still on strict twos; only what is carried over
   from drawing to drawing changes. Each part's colour is matched back to the source on its own, as cel_look does per
   cut.

Order:
  fix_k10.py out/takes/K10_capcut_take1.mp4 out/takes/K10_fixed.mp4 --pix-fmt yuv444p
  remove_watermark.py out/takes/K10_fixed.mp4 out/takes/K10_clean.mp4 0.0 0.0 0.16 0.07 --grow 2 --pix-fmt yuv444p
  fix_k10.py cel out/takes/K10_clean.mp4 out/takes/K10_cel.mp4
  (the plain run: cel_look.py out/takes/K10_clean.mp4 out/takes/K10_cel_plain.mp4 --full --no-grade)

Usage: fix_k10.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
       fix_k10.py cel IN.mp4 OUT.mp4
"""
import os
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]

# 1. clean drawings: frame -> the frame shown instead
SUBST = {106: 105, 107: 105, 108: 105, 112: 111, 113: 114, 205: 204, 218: 217, 221: 220, 222: 223, 224: 223, 225: 223,
         226: 228, 227: 228, 229: 228, 231: 230, 234: 233, 236: 235, 238: 237, 239: 237, 240: 237, 241: 244, 242: 244,
         243: 244, 245: 244, 247: 246, 249: 248, 251: 250, 253: 252, 255: 254, 257: 256, 259: 258, 261: 260, 263: 262,
         265: 264, 266: 262, 267: 262, 269: 268, 270: 274, 271: 274, 273: 272, 275: 274, 277: 276, 279: 278, 281: 280,
         283: 282, 285: 284, 287: 286, 288: 284, 289: 284, 291: 290, 293: 292, 295: 294, 297: 296, 298: 294, 299: 294,
         301: 300, 303: 302, 305: 304, 307: 306}
# 2. the clock
REF = 215                        # personal calendar, 10:24, the clock at its place; "Sen Men", "Wed" whole
WORK_REF = 160                   # work calendar: "Sun Men"
INBOX = (79, 138)                # frames with the inbox's blobbed clock
INBOX_REF = 80
PERSONAL = (201, 310)            # frames that may show the personal calendar's clock
CLOCK = (444, 74, 516, 101)      # x0, y0, x1, y1 of "10:24" in REF
TEN2 = (445, 76, 498, 101)       # "10:2" in REF, to find the clock
DIGIT = (496, 74, 515, 101)      # the last digit in REF
INBOX_SCALE = 1.022              # the inbox's "1" to "2" spacing over REF's
ERASE = (439, 71, 521, 105)      # the inbox's clock and its blobs (blobs reach y 76-99, x 455-478 and 495-516)
# 3. the weekday row
SEN = (431, 268, 476, 296)       # "Sen" in REF (S 434-446, e 447-459, n 460-472)
MEN = (490, 268, 541, 296)       # "Men" in REF (M 493-511, e 513-524, n 525-538)
E_SEN = (447, 459)               # the e's columns in "Sen", within REF
E_MEN = (513, 524)               # the e's columns in "Men"
D_BOWL = (650, 657, 272, 293)    # the left half of the d's bowl in "Wed" (x0, x1 exclusive, y0, y1), REF
MATCH_MIN = 0.85
# 5. the cel pass: fresh drawings where each calendar is at rest after its slide
SCREEN_STARTS = (141, 203)
# 4. the Chaz screen
CHAZ = (566, 627)
NEVER_MIND = (436, 216, 646, 272)  # the conversation's "Never mind" and caret (x0, y0, x1, y1)


def harmonic_fill(img, mask, iters=1500):
    """A smooth (Laplace) fill of the masked area from its edges, worked on a crop round the mask."""
    ys, xs = np.where(mask > 0)
    y0, y1 = max(0, ys.min() - 20), min(img.shape[0], ys.max() + 21)
    x0, x1 = max(0, xs.min() - 20), min(img.shape[1], xs.max() + 21)
    out = img.astype(np.float32)
    crop = out[y0:y1, x0:x1].copy()
    m = mask[y0:y1, x0:x1] > 0
    crop[m] = cv2.blur(crop, (31, 31))[m]
    for _ in range(iters):
        avg = cv2.blur(crop, (3, 3))
        crop[m] = avg[m]
    out[y0:y1, x0:x1] = crop
    return out


def lum(img):
    return img.astype(np.float32).mean(2)


def alpha_of(patch, bg=None, fg=None, light_text=True):
    """Coverage of the text in a patch: 0 on the paper or bar, 1 in the glyphs' core."""
    y = lum(patch)
    if bg is None:
        bg = np.median(y)
    if fg is None:
        fg = np.percentile(y, 99.5 if light_text else 0.5)
    return np.clip((y - bg) / (fg - bg), 0, 1)


def colours(patch, a):
    """The paper (or bar) colour and the text colour of a patch, from its own pixels."""
    p = patch.reshape(-1, 3).astype(np.float32)
    av = a.reshape(-1)
    bg = np.median(p[av < 0.05], 0)
    fg = np.median(p[av > 0.85], 0) if (av > 0.85).sum() > 8 else p[av.argmax()]
    return bg, fg


def match(img, tpl, box, pad_x, pad_y):
    """Best place of a template near its reference box: (score, dx, dy) with sub-pixel refinement."""
    x0, y0, x1, y1 = box
    sx0, sy0 = max(0, x0 - pad_x), max(0, y0 - pad_y)
    win = lum(img[sy0:y1 + pad_y, sx0:x1 + pad_x])
    r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
    _, mv, _, (x, y) = cv2.minMaxLoc(r)

    def par(a, b, c):
        d = a - 2 * b + c
        return 0.0 if d == 0 else 0.5 * (a - c) / d
    fx = par(r[y, x - 1], r[y, x], r[y, x + 1]) if 0 < x < r.shape[1] - 1 else 0.0
    fy = par(r[y - 1, x], r[y, x], r[y + 1, x]) if 0 < y < r.shape[0] - 1 else 0.0
    return mv, sx0 + x + fx - x0, sy0 + y + fy - y0


def shift(a, dx, dy, scale=1.0, centre=(0.0, 0.0)):
    """An alpha patch moved by (dx, dy), optionally scaled about centre (patch coordinates)."""
    cx, cy = centre
    M = np.float32([[scale, 0, cx - scale * cx + dx], [0, scale, cy - scale * cy + dy]])
    return cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_CUBIC, borderValue=0)


def lay(region, a, bg, fg):
    """Text of coverage a, in colour fg, over paper of colour bg (the region is replaced where a is drawn)."""
    a3 = a[..., None]
    return np.clip(bg * (1 - a3) + fg * a3, 0, 255)


class Refs:
    def __init__(self, frames):
        ref, work, inbox = frames[REF], frames[WORK_REF], frames[INBOX_REF]
        x0, y0, x1, y1 = CLOCK
        self.clock_a = alpha_of(ref[y0:y1, x0:x1])                        # "10:24"
        dx0, dy0, dx1, dy1 = DIGIT
        self.four_a = alpha_of(ref[dy0:dy1, dx0:dx1], bg=np.median(lum(ref[y0:y1, x0:x1])),
                               fg=np.percentile(lum(ref[y0:y1, x0:x1]), 99.5))
        tx0, ty0, tx1, ty1 = TEN2
        self.ten2 = lum(ref[ty0:ty1, tx0:tx1])
        self.zero2 = {}                                                     # the digit's templates, for reading it
        for k, n in (("4", REF), ("0", 309), ("2", 240)):
            if n in frames:
                self.zero2[k] = lum(frames[n][dy0:dy1, dx0:dx1])
        # the inbox: where its "1" and "2" sit against REF's (measured on INBOX_REF)
        one = lum(ref[74:101, 444:458])
        two = lum(ref[74:101, 480:498])
        _, ox1, oy1 = match(inbox, one, (444, 74, 458, 101), 12, 6)
        _, ox2, oy2 = match(inbox, two, (480, 74, 498, 101), 12, 6)
        self.inbox_shift = ((ox1 + ox2) / 2, (oy1 + oy2) / 2)   # at the 1-2 midpoint (x 469.5 in REF)
        self.inbox_tpl = lum(inbox[ERASE[1]:ERASE[3], ERASE[0]:ERASE[2]])
        # the weekday row
        sx0, sy0, sx1, sy1 = SEN
        mx0, my0, mx1, my1 = MEN
        self.sen_tpl = lum(ref[sy0:sy1, sx0:sx1])
        self.men_tpl = lum(ref[my0:my1, mx0:mx1])
        _, wdx, wdy = match(work, lum(ref[sy0:sy1, sx0:sx1]), SEN, 8, 8)     # "Sun" against "Sen": S and n agree
        wpatch = cv2.warpAffine(work.astype(np.float32), np.float32([[1, 0, -wdx], [0, 1, -wdy]]),
                                (work.shape[1], work.shape[0]), flags=cv2.INTER_CUBIC)[sy0:sy1, sx0:sx1]
        sun_a = alpha_of(wpatch, light_text=False)
        self.sun_tpl = lum(wpatch)
        self.u_a = np.zeros_like(sun_a)
        self.u_a[:, E_SEN[0] - sx0:E_SEN[1] + 1 - sx0] = sun_a[:, E_SEN[0] - sx0:E_SEN[1] + 1 - sx0]
        bx0, bx1, by0, by1 = D_BOWL
        wa = alpha_of(ref[my0:my1, 600:670], light_text=False)               # the row's own paper and ink levels
        bowl = wa[by0 - my0:by1 - my0, bx0 - 600:bx1 - 600]                  # 7 columns: the bowl's left half
        o = np.concatenate([bowl, bowl[:, ::-1]], 1)                         # 14 columns, mirrored at x 656.5
        self.o_a = np.zeros((my1 - my0, mx1 - mx0), np.float32)
        ec = (E_MEN[0] + E_MEN[1]) / 2 - mx0                                  # the e's centre column in the patch
        ox = int(round(ec - (o.shape[1] - 1) / 2))
        self.o_a[by0 - my0:by1 - my0, ox:ox + o.shape[1]] = o


def fix_clock_inbox(g, R, i):
    x0, y0, x1, y1 = ERASE
    s, tdx, tdy = match(g, R.inbox_tpl, ERASE, 24, 6)
    if s < 0.6:
        return g, None
    tdx, tdy = int(round(tdx)), int(round(tdy))
    ex0, ey0, ex1, ey1 = x0 + tdx, y0 + tdy, x1 + tdx, y1 + tdy
    two = g[76 + tdy:99 + tdy, 480 + tdx:496 + tdx].astype(np.float32)   # the inbox's own "2" (no blob on it)
    _, fg = colours(two, alpha_of(two))
    mask = np.zeros(g.shape[:2], np.uint8)
    mask[ey0 + 2:ey1 - 2, ex0 + 2:ex1 - 2] = 255
    filled = harmonic_fill(g, mask, 400)[ey0:ey1, ex0:ex1]
    # REF's "10:24" placed in the erase box: scaled about the 1-2 midpoint, shifted onto the inbox's 1 and 2
    cx0, cy0, cx1, cy1 = CLOCK
    big = np.zeros((ey1 - ey0, ex1 - ex0), np.float32)
    big[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0] = R.clock_a
    sx, sy = R.inbox_shift
    a = shift(big, sx, sy, INBOX_SCALE, centre=(469.5 - x0, (cy0 + cy1) / 2 - y0))
    out = g.copy()
    out[ey0:ey1, ex0:ex1] = np.clip(filled * (1 - a[..., None]) + fg * a[..., None], 0, 255).astype(np.uint8)
    return out, (ex0, ey0, ex1, ey1)


def read_digit(g, R):
    s, dx, dy = match(g, R.ten2, TEN2, 6, 4)
    if s < 0.9:
        return None, 0, 0
    dx, dy = int(round(dx)), int(round(dy))
    x0, y0, x1, y1 = DIGIT
    d = lum(g[y0 + dy:y1 + dy, x0 + dx:x1 + dx])
    sc = {k: cv2.matchTemplate(d, t, cv2.TM_CCOEFF_NORMED)[0, 0] for k, t in R.zero2.items()}
    return max(sc, key=sc.get), dx, dy


def fix_clock_personal(g, R):
    k, dx, dy = read_digit(g, R)
    if k is None or k == "4":
        return g, None
    x0, y0, x1, y1 = DIGIT
    box = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
    _, fg = colours(g[y0 + dy:y1 + dy, CLOCK[0] + dx:x1 + dx].astype(np.float32),
                     alpha_of(g[y0 + dy:y1 + dy, CLOCK[0] + dx:x1 + dx]))
    mask = np.zeros(g.shape[:2], np.uint8)
    mask[box[1] + 1:box[3] - 1, box[0] + 1:box[2] - 1] = 255
    filled = harmonic_fill(g, mask, 300)[box[1]:box[3], box[0]:box[2]]
    a = R.four_a
    out = g.copy()
    out[box[1]:box[3], box[0]:box[2]] = np.clip(filled * (1 - a[..., None]) + fg * a[..., None], 0, 255).astype(
        np.uint8)
    return out, box


def peaks(g, tpl, box, pad_x, pad_y, thr=MATCH_MIN):
    """Every place the word matches (it can be on screen twice while the calendars slide)."""
    x0, y0, x1, y1 = box
    sx0, sy0 = max(0, x0 - pad_x), max(0, y0 - pad_y)
    win = lum(g[sy0:y1 + pad_y, sx0:min(g.shape[1], x1 + pad_x)])
    r = cv2.matchTemplate(win, tpl, cv2.TM_CCOEFF_NORMED)
    out = []
    r = r.copy()
    while True:
        _, mv, _, (x, y) = cv2.minMaxLoc(r)
        if mv < thr:
            break
        out.append((mv, sx0 + x - x0, sy0 + y - y0))
        r[max(0, y - 10):y + 10, max(0, x - 30):x + 30] = -1
    return out


def fix_word(g, tpl, box, new_a, e_cols, pad_x=440, right_tpl=None):
    """Replace the e's columns of a word by new_a (alpha in the word's own colours), wherever the word is. With
    right_tpl (the word as it should read), a place that matches it better is left alone."""
    x0, y0, x1, y1 = box
    out, done = g, []
    for s, dx, dy in peaks(g, tpl, box, pad_x, 8):
        bx0, by0 = x0 + dx, y0 + dy
        if bx0 < 0 or bx0 + (x1 - x0) > g.shape[1]:
            continue
        if right_tpl is not None:
            here = lum(g[by0:by0 + (y1 - y0), bx0:bx0 + (x1 - x0)])
            if cv2.matchTemplate(here, right_tpl, cv2.TM_CCOEFF_NORMED)[0, 0] >= s:
                continue
        region = out[by0:by0 + (y1 - y0), bx0:bx0 + (x1 - x0)].astype(np.float32)
        a = alpha_of(region, light_text=False)
        bg, fg = colours(region, a)
        a_new = a.copy()
        a_new[:, e_cols[0] - x0:e_cols[1] + 1 - x0] = 0
        a_new = np.maximum(a_new, new_a)
        out = out.copy()
        out[by0:by0 + (y1 - y0), bx0:bx0 + (x1 - x0)] = lay(region, a_new, bg, fg).astype(np.uint8)
        done.append((bx0, by0, round(s, 3)))
    return out, done


def chaz_patch(f):
    x0, y0, x1, y1 = NEVER_MIND
    mask = np.zeros(f.shape[:2], np.uint8)
    mask[y0:y1, x0:x1] = 255
    return harmonic_fill(f, mask, 2500)[y0:y1, x0:x1]


def run_cel(inp, outp):
    """cel_look.py --full --no-grade, with SCREEN_STARTS added to the places where it starts a fresh drawing."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cel_look
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cuts = cel_look.find_cuts(frames)
    starts = sorted(set(cuts) | set(SCREEN_STARTS)) + [len(frames)]
    print("source", len(frames), "frames; cuts at", cuts, "; drawing starts at", starts[:-1], file=sys.stderr)
    rng = np.random.default_rng(11)                 # as cel_look's own run
    tmp = outp + ".video.mp4"
    h, w = frames[0].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24.0", "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", *SWS,
                            "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for img in cel_look.render_full(frames, fps, starts, 24.0, rng, grade=False, pix="yuv420p"):
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", outp], check=True)
    os.remove(tmp)
    print("wrote", outp, file=sys.stderr)


def main():
    if sys.argv[1] == "cel":
        run_cel(sys.argv[2], sys.argv[3])
        return
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    need = set(SUBST.values()) | {REF, WORK_REF, INBOX_REF, 309, 240, CHAZ[0] + 20}
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    keep, i = {}, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i in need:
            keep[i] = f
        i += 1
    R = Refs(keep)
    patch = chaz_patch(keep[CHAZ[0] + 20])
    h, w = keep[REF].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(inp)
    i, log = 0, {"subst": 0, "inbox": 0, "digit": 0, "sun": 0, "mon": 0, "chaz": 0}
    checks = {}
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = keep[SUBST[i]].copy() if i in SUBST else f
        log["subst"] += i in SUBST
        if INBOX[0] <= i < INBOX[1]:
            g, b = fix_clock_inbox(g, R, i)
            log["inbox"] += b is not None
        if PERSONAL[0] <= i < PERSONAL[1]:
            g, b = fix_clock_personal(g, R)
            log["digit"] += b is not None
        if 137 <= i < 310:
            g, d1 = fix_word(g, R.sen_tpl, SEN, R.u_a, E_SEN, right_tpl=R.sun_tpl)
            g, d2 = fix_word(g, R.men_tpl, MEN, R.o_a, E_MEN)
            log["sun"] += len(d1)
            log["mon"] += len(d2)
        if CHAZ[0] <= i < CHAZ[1]:
            x0, y0, x1, y1 = NEVER_MIND
            g = g.copy()
            g[y0:y1, x0:x1] = np.clip(patch, 0, 255).astype(np.uint8)
            log["chaz"] += 1
        if check and i in (80, 106, 112, 137, 140, 160, 200, 202, 204, 218, 220, 222, 224, 234, 240, 250, 266, 288,
                           298, 309, 590):
            checks[i] = (f, g)
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    if check:
        for k, (f, g) in checks.items():
            cv2.imwrite(f"{check}/fix_{k}.png", np.hstack([f, g]))
    print("fixed", i, "frames", log)


if __name__ == "__main__":
    main()
