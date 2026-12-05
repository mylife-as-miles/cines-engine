"""Paint a small stray drawn shape out of a clip with a still background, for free.

Made for take 2's chatting cut as MAGI-2 redrew it (1 December 2026): a thin orange devil's tail with a cream spade tip,
left over from take 1's off-model Chaz, standing between Chaz and Ron (Chaz's sheet has no tail). The layout is held,
so the background behind the tail (the glass partition, a dark window bar, the soft office beyond) never changes.

How: the tail is found by its own colours inside a box; over the frames before Stan's hand comes in, those masks are
joined into the tail's zone. One clean plate of the zone is made from the median of those frames, each column filled
from above and below (the window bar behind the tip is vertical, so it carries through; a plain fill smeared it).
The tip's part of the plate is filled column by column (the window bar behind it is vertical, so it carries through);
the thin line's part with an ordinary fill. Every frame takes the plate over the whole tip area, and below it wherever the
tail's colours are (its ink outline included), inside the zone only, never over the hand, pen or paper that cross it.
Tried and dropped: a fill on each frame (smudged the bar, flickered, and caught Stan's hand); a column fill for the line
too (a light streak, a dark wedge); a row fill for the line (boxy smears); the whole zone painted every frame, sparing
only what moved (left pieces of the tip where it swings in the first frames); the whole zone in the frames before the
hand (the fill's smudges beside the line showed, and the paper arrives sooner).

Usage: paint_out_tail.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]   (box and colours below are for that clip, at 1920x1080)
"""
import subprocess
import sys

import cv2
import numpy as np

BOX = (960, 640, 1110, 915)     # x0, y0, x1, y1
TIP_MAX_Y = 780                 # the cream tip lies above this; the cream paper Stan signs lies below
STILL_FRAMES = 60               # 0-2.4 s at 25 fps: before Stan's hand reaches the zone

# Colour: every re-encode to yuv420p shifted the picture (1 Dec 2026, take 2: about -2 L each time, three times
# over: the author saw it, "I prefer the original color"). In-between files can be yuv444p (--pix-fmt yuv444p:
# no shift); the conversion uses accurate rounding and full chroma, which halves the shift on the one final 420.
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]



def colour_mask(f):
    """The tail's orange line and cream tip inside the box, with its ink outline."""
    x0, y0, x1, y1 = BOX
    hsv = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    orange = ((h <= 9) | (h >= 170)) & (s >= 135) & (v >= 140)    # measured on the tail: H 1-7, S 150-220, V 150-230
    cream = (h >= 9) & (h <= 16) & (s >= 90) & (s <= 150) & (v >= 188)  # the tip: H 10-16, S 98-139, V 193-231
    # (Stan's hand in this clip is H 17-20, S ~130, V 150-170: the first, wider ranges took it for the tail)
    cream[TIP_MAX_Y - y0:, :] = False
    # the tip's highlights and edges, above where Stan's hand ever reaches (it only comes up to about y 775)
    tip_light = (h >= 9) & (h <= 22) & (s >= 45) & (s <= 165) & (v >= 165)
    tip_light[TIP_MAX_Y - 35 - y0:, :] = False
    cream |= tip_light
    m = (orange | cream).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 25
    m = cv2.dilate(keep[lab].astype(np.uint8) * 255, np.ones((11, 11), np.uint8))
    full = np.zeros(f.shape[:2], np.uint8)
    full[y0:y1, x0:x1] = m
    return full


def protect_mask(f):
    """What crosses the zone later and must never be painted over: Stan's olive hand, the blue pen, the pale paper."""
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    olive = (h >= 17) & (h <= 45) & (s >= 50) & (v >= 70)
    pen = (h >= 95) & (h <= 135) & (s >= 60)
    paper = (v >= 190) & (s < 60)
    olive[:TIP_MAX_Y - 35, :] = False  # the hand never reaches the tip's area, and the tip's own yellow edge reads
    paper[:TIP_MAX_Y - 35, :] = False  # as olive or paper there: only the pen is guarded up there
    m = (olive | pen | paper).astype(np.uint8) * 255
    return cv2.dilate(m, np.ones((5, 5), np.uint8))


def column_fill(img, mask):
    """Fill masked pixels column by column, linearly from the nearest clean pixel above and below."""
    out = img.astype(np.float32).copy()
    ys = np.arange(img.shape[0])
    for x in np.where(mask.any(0))[0]:
        col = mask[:, x] > 0
        good = ~col
        if good.sum() < 2:
            continue
        for c in range(3):
            out[col, x, c] = np.interp(ys[col], ys[good], out[good, x, c])
    return out


def main():
    inp, out = sys.argv[1], sys.argv[2]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    h, w = frames[0].shape[:2]
    still = frames[:STILL_FRAMES]
    zone = np.zeros((h, w), np.uint8)
    for f in still:
        zone = cv2.bitwise_or(zone, colour_mask(f))
    zone = cv2.dilate(zone, np.ones((3, 3), np.uint8))
    x0, y0, x1, y1 = BOX
    median = np.median(np.stack([f[y0 - 60:y1 + 10, x0 - 20:x1 + 20] for f in still]), 0).astype(np.uint8)
    zcrop = zone[y0 - 60:y1 + 10, x0 - 20:x1 + 20]
    tip_rows = TIP_MAX_Y - 35 - (y0 - 60)   # the tip (over the vertical window bar): filled from above and below;
    ztip, zline = zcrop.copy(), zcrop.copy()  # the thin line beneath it: from left and right (a column fill there left
    ztip[tip_rows:] = 0                       # a light streak and a dark wedge where it met Ron's tail)
    zline[:tip_rows] = 0
    filled = column_fill(median, ztip)
    filled = cv2.inpaint(np.clip(filled, 0, 255).astype(np.uint8), zline, 5, cv2.INPAINT_TELEA).astype(np.float32)
    soft = cv2.GaussianBlur(filled, (0, 0), 1.2)  # the fill as soft as the painted office beyond the glass
    filled[zcrop > 0] = soft[zcrop > 0]
    plate = np.zeros((h, w, 3), np.float32)
    plate[y0 - 60:y1 + 10, x0 - 20:x1 + 20] = filled
    print("zone pixels:", int((zone > 0).sum()))

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", out],
                           stdin=subprocess.PIPE)
    tip_zone = zone.copy()  # the tip's part of the zone: only the blue pen ever crosses it, so the plate covers it
    tip_zone[TIP_MAX_Y - 35:] = 0  # all, every frame (the tip swings at the start and its edges escaped the colours)
    for i, f in enumerate(frames):
        m = cv2.bitwise_or(cv2.bitwise_and(colour_mask(f), zone), tip_zone)
        m = cv2.bitwise_and(m, cv2.bitwise_not(protect_mask(f)))
        a = (cv2.GaussianBlur(m, (5, 5), 0).astype(np.float32) / 255.0)[:, :, None]
        g = np.clip(f.astype(np.float32) * (1 - a) + plate * a, 0, 255).astype(np.uint8)
        if check and i % 25 == 0:
            ov = f.copy()
            ov[m > 0] = (0, 255, 0)
            sl = (slice(y0 - 40, y1 + 20), slice(x0 - 80, x1 + 80))
            cv2.imwrite(f"{check}/tail_{i:03d}.png", cv2.resize(np.hstack([f[sl], ov[sl], g[sl]]), None, fx=2, fy=2,
                                                               interpolation=cv2.INTER_NEAREST))
        enc.stdin.write(g.tobytes())
    enc.stdin.close()
    enc.wait()
    print("painted out", len(frames), "frames")


if __name__ == "__main__":
    main()
