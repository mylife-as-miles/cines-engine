"""Take 9's free fix (the author's CapCut take 1, 2 December 2026): the two green clerks in the opening cut.

1. The opening cut (Stan's corner, frames 0-184): behind the glass at the left, two background clerks walk off to the
   left past the lava lamp, grinning, in dark vests with lanyards (frames 0-110; gone from frame 111). They are drawn
   alike, and both are green-skinned with green horns: small green figures by Stan's own desk that read as Stan, which
   the package's negatives forbid ("a green-skinned clerk"). Their green is turned to the warm tan of the other clerks
   on this floor (hue 9; the small blonde clerk behind Stan's chair and the clerk at the corner in take 1's frame both
   sit at hue 8): only the hue is moved, their saturation, shading and lines kept, inside the box x 0-440, y 290-490
   only (as recolour_clerk in tools/fix_k04.py). Take 4's pale tone (hue 11, saturation x0.62) was tried first: here it
   leaves them grey-faced in dark vests, ties and lanyards, which reads as Gary.
   What is recoloured: hue 22-45 (OpenCV, 0-180), saturation 40 and up, value 45 and up, opened and closed with a 3 px
   square, feathered over 5 px. The clerks' skin sits at hue 31 on the median (5-95 %: 12-34, the low end their lines
   and mouths); Stan's olive skin at 15-18 on the median and 19-20 at the 95th percentile (measured on frames 24, 96,
   200 and 600), so Stan, who walks in through the same box in frames 10-60, is not touched. Nothing else in the box
   is that green: the lava lamp, the mug, the terminals and Chaz and Ron (who pass there from frame 150) are all
   outside the range, and the fix stops at frame 111 anyway.
   Green pixels (hue 21-45) in the box, frames 0-110: 3,747 a frame on average before (144-5,943; the low end the
   last frames, with one clerk half out at the left edge), 128 after (2-306: the vests' dark olive and edge pixels).
   Left as they are: the clerks' dark green vests (clothes, not skin); their small horns and, on the clerk beside the
   lamp in frames 78-90, the lamp-lit edge of his face stay a pale khaki (hue 16-20, under the range, kept so as never
   to touch Stan's olive). Of the 310,124 changed pixels in frames 0-110, at most 14 a frame are Stan-coloured (hue
   12-20, saturation 90+, value 120+): the clerks' own edges. Checked at 2-4x beside the take at frames 0, 6, 24, 36,
   48, 84, 96 and 106, here and again in K09_cel.mp4.

Sound is copied as it is.

Not touched here (reported in prompts/K09_somewhere-to-be.md): the real skull on Stan's desk (kept for continuity with
takes 1 and 2, as the author's corner frame shows it), Ron's tail still caught in the doors at the end of the elevator
cut, Piper's phone at her ear (its dark screen side toward us), Karen's elevator business, the watermark's smudges.

Order:
  fix_k09.py out/takes/K09_capcut_take1.mp4 out/takes/K09_fixed.mp4 --pix-fmt yuv444p
  remove_watermark.py out/takes/K09_fixed.mp4 out/takes/K09_clean.mp4 0.0 0.0 0.16 0.07 --grow 2 --pix-fmt yuv444p
  cel_look.py out/takes/K09_clean.mp4 out/takes/K09_cel.mp4 --full --no-grade
The watermark's smudges mended (v2, the mark un-blended instead of filled, tools/clean_mark.py):
  clean_mark.py out/takes/K09_fixed.mp4 out/takes/K09_clean_v2.mp4 --pix-fmt yuv444p
  cel_look.py out/takes/K09_clean_v2.mp4 out/takes/K09_cel_v2.mp4 --full --no-grade

Usage: fix_k09.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import subprocess
import sys

import cv2
import numpy as np

SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]

CLERKS = (0, 111)                      # frames with the green clerks, end exclusive
BOX = (0, 290, 440, 490)               # x0, y0, x1, y1: their path behind the lava lamp
HUE_LO, HUE_HI = 22, 45                # their green; Stan's olive is 20 and below
TAN_HUE = 9                            # the other clerks' skin (hue 8 behind Stan's chair and in take 1's corner)
CHECK = (0, 12, 36, 66, 96, 106, 110, 111)


def green_mask(reg):
    hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    m = ((h >= HUE_LO) & (h <= HUE_HI) & (s >= 40) & (v >= 45)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    return m, hsv


def recolour_clerks(frame):
    """The clerks' green to the other clerks' warm tan: the hue moved to 9, saturation and value kept."""
    x0, y0, x1, y1 = BOX
    reg = frame[y0:y1, x0:x1]
    m, hsv = green_mask(reg)
    a = cv2.GaussianBlur(m, (5, 5), 0).astype(np.float32)[:, :, None] / 255.0
    new = hsv.copy()
    new[:, :, 0] = TAN_HUE
    new = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    out = frame.copy()
    out[y0:y1, x0:x1] = np.clip(reg.astype(np.float32) * (1 - a) + new * a + 0.5, 0, 255).astype(np.uint8)
    return out


def green_count(frame):
    x0, y0, x1, y1 = BOX
    hsv = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_BGR2HSV).astype(int)
    return int(((hsv[..., 0] >= 21) & (hsv[..., 0] <= 45) & (hsv[..., 1] >= 40) & (hsv[..., 2] >= 45)).sum())


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    i, before, after = 0, [], []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = f
        if CLERKS[0] <= i < CLERKS[1]:
            g = recolour_clerks(f)
            before.append(green_count(f))
            after.append(green_count(g))
        if check and i in CHECK:
            x0, y0, x1, y1 = BOX
            cv2.imwrite(f"{check}/fix_{i:03d}.png", np.hstack([f[y0:y1, x0:x1], g[y0:y1, x0:x1]]))
        enc.stdin.write(np.ascontiguousarray(g).tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print("fixed", i, "frames; green pixels in the clerks' box, frames %d-%d: before %d-%d (mean %d), after %d-%d "
          "(mean %d)" % (CLERKS[0], CLERKS[1] - 1, min(before), max(before), np.mean(before), min(after), max(after),
                         np.mean(after)))


if __name__ == "__main__":
    main()
