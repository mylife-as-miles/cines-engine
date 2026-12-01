"""Take out a fixed corner watermark (CapCut's "CapCut AI") from a take, for free.

The mark sits in the same place in every frame while the picture under it changes, so its outline is what stays sharp
in the median of the frames' edges inside a search box; that outline, filled and widened a little, is the mask.  Each frame
is filled in under the mask from the picture around it (OpenCV inpainting). Tried and dropped on take 1: un-blending
the semi-transparent mark (seen = picture x (1 - a) + white x a) brought back edges under it but left a faint dotted
outline that still read as the word; the plain fill leaves only a short blur where the mark crosses a hard edge. The letters' counters are filled into the
mask too; left out, each was a small island that the fill turned into a dark dot.
Sound is kept as it is.

Usage: remove_watermark.py IN.mp4 OUT.mp4 X0 Y0 X1 Y1 [--grow PX] [--pix-fmt yuv444p] [--check DIR]   (search box as frame fractions)
"""
import subprocess
import sys

import cv2
import numpy as np

# Colour: every re-encode to yuv420p shifted the picture (1 Dec 2026, take 2: about -2 L each time, three times
# over: the author saw it, "I prefer the original color"). In-between files can be yuv444p (--pix-fmt yuv444p:
# no shift); the conversion uses accurate rounding and full chroma, which halves the shift on the one final 420.
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]



def find_mask(path, box, grow=0):
    cap = cv2.VideoCapture(path)
    w, h = int(cap.get(3)), int(cap.get(4))
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    edges, i = [], 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if i % 6 == 0:
            g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
            edges.append(np.abs(cv2.Laplacian(g, cv2.CV_32F, ksize=3)))
        i += 1
    med = np.median(np.stack(edges), 0)
    m = (med > max(12.0, np.percentile(med, 92))).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    # fill the letters' counters (the holes in C, a, p, u): left out, each became a dark dot after the fill
    inv = cv2.bitwise_not(m)
    ff = inv.copy()
    cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 0)
    m = cv2.bitwise_or(m, ff)
    if grow:  # a mark with a soft halo (take 2's outlined lettering): its edge pixels, left outside, were spread
        m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))  # into light spots by the fill
    full = np.zeros((h, w), np.uint8)
    full[y0:y1, x0:x1] = m
    return full


def main():
    inp, out = sys.argv[1], sys.argv[2]
    box = [float(v) for v in sys.argv[3:7]]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    grow = int(sys.argv[sys.argv.index("--grow") + 1]) if "--grow" in sys.argv else 0
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    mask = find_mask(inp, box, grow)
    print("mask pixels:", int((mask > 0).sum()))
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(3)), int(cap.get(4))
    if check:
        cv2.imwrite(f"{check}/wm_mask.png", mask)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", out],
                           stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.inpaint(f, mask, 4, cv2.INPAINT_TELEA)
        if check and i in (220, 650):
            cv2.imwrite(f"{check}/wm_{i}.png", np.hstack([f[0:60, 0:240], g[0:60, 0:240]]))
        enc.stdin.write(g.tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print("cleaned", i, "frames")


if __name__ == "__main__":
    main()
