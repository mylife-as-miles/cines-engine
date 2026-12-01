"""Stan's horns came out cream in his own intro cut (his sheet has dark horns). Recolour them, frame by frame, for free.

The horns are the cream shapes that reach the top of the frame above his head inside a search box; each frame's cream
pixels there (hue, saturation, brightness of the model's horn cream) are taken as horn only if their piece touches the
top of the box, so his skin and the papers on the wall are never touched. The cream is mapped to the sheet's dark horn
colour, keeping the drawing's own shading, and the dark outlines stay as drawn.

Usage: recolour_horns.py IN.mp4 OUT.mp4 T0 T1 X0 Y0 X1 Y1 [--pix-fmt yuv444p] [--check DIR]   (times in seconds, box as frame fractions)
"""
import subprocess
import sys

import cv2
import numpy as np

SHADOW = np.array([22, 18, 26], np.float32)     # BGR, the sheet's horn: near-black with a purple-brown cast
LIGHT = np.array([62, 54, 70], np.float32)


def horn_mask(img, box):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    hsv = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    H, S, V = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    cream = ((H >= 8) & (H <= 32) & (S >= 12) & (S <= 120) & (V >= 120)).astype(np.uint8) * 255
    cream = cv2.morphologyEx(cream, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(cream, 8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_TOP] <= 25 and st[i, cv2.CC_STAT_AREA] > 400:  # a horn runs up to the top of the frame
            keep[i] = True
    m = np.zeros((h, w), np.uint8)
    m[y0:y1, x0:x1] = keep[lbl].astype(np.uint8) * 255
    # take in the soft edge between the cream and the outline, so no light seam is left inside the line
    # the shaded cream at a horn's base is darker and redder; take it only right next to the horn already found
    full = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    H2, S2, V2 = full[:, :, 0], full[:, :, 1], full[:, :, 2]
    shade = (H2 >= 6) & (H2 <= 32) & (S2 >= 12) & (S2 <= 125) & (V2 >= 115)
    grown = (shade | (m > 0)).astype(np.uint8)
    _, lab = cv2.connectedComponents(grown, connectivity=4)  # joined to the horn without crossing its outline
    ids = np.unique(lab[m > 0])
    m = np.isin(lab, ids[ids > 0]).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))  # no cream specks left inside a horn
    return cv2.dilate(m, np.ones((5, 5), np.uint8))


def recolour(img, m):
    v = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 2].astype(np.float32)
    sel = m > 0
    if not sel.any():
        return img
    lo, hi = np.percentile(v[sel], 5), np.percentile(v[sel], 97)
    t = np.clip((v - lo) / max(1.0, hi - lo), 0, 1)[:, :, None]
    dark = SHADOW * (1 - t) + LIGHT * t
    a = (cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32) / 255.0)[:, :, None]
    return np.clip(img.astype(np.float32) * (1 - a) + dark * a, 0, 255).astype(np.uint8)


def main():
    inp, out = sys.argv[1], sys.argv[2]
    t0, t1 = float(sys.argv[3]), float(sys.argv[4])
    box = [float(x) for x in sys.argv[5:9]]
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"  # yuv444p between steps
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(3)), int(cap.get(4))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", "-sws_flags", "bicubic+accurate_rnd+full_chroma_int",
                            "-pix_fmt", pix, "-c:a", "copy", out],
                           stdin=subprocess.PIPE)
    i, done = 0, 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        t = i / fps
        if t0 <= t < t1:
            m = horn_mask(f, box)
            g = recolour(f, m)
            if check and i % 20 == 0:
                cv2.imwrite(f"{check}/horns_{i:04d}.jpg", np.hstack([f, g])[0:540, :])
            f = g
            done += 1
        enc.stdin.write(f.tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    print("recoloured", done, "frames of", i)


if __name__ == "__main__":
    main()
