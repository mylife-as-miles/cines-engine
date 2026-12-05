#!/usr/bin/env python3
"""TWELVE: paint the "CapCut AI" mark out of every frame of a take. Free, made here.

    python tools/mark_paint.py <in.mp4> <out.mp4> [x0 y0 x1 y1]

The mark is pale, semi-transparent lettering at a fixed place (top-left, about x 8-78, y 10-29 of 992 x 432). Its
shape is measured from the take itself: in each frame, how much brighter each pixel in the box is than a blurred
copy of the box; the median over the take keeps the lettering (it never moves) and loses the picture (it does).
That mask, one pixel wider, is filled from round it in every frame (OpenCV Telea inpainting). Frames are written
losslessly then encoded once (x264, crf 14); the take's own sound is copied.
"""
import os, subprocess, sys, tempfile
import cv2
import numpy as np


def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7]) if len(sys.argv) >= 7 else (6, 8, 82, 31)
    cap = cv2.VideoCapture(src)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok: break
        frames.append(f)
    diffs = []
    for f in frames[::3]:
        g = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
        diffs.append(g - cv2.GaussianBlur(g, (0, 0), 3.0))
    med = np.median(np.array(diffs), axis=0)
    mask = (med > 2.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask, 8)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] < 3: mask[lab == k] = 0
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    full = np.zeros(frames[0].shape[:2], np.uint8)
    full[y0:y1, x0:x1] = mask * 255
    print('mark: %d pixels in the box %s' % (int((full > 0).sum()), (x0, y0, x1, y1)))
    cv2.imwrite(os.path.splitext(dst)[0] + '_markmask.png', full)
    with tempfile.TemporaryDirectory() as td:
        for i, f in enumerate(frames):
            pad = 12
            a, b, c, d = max(0, y0 - pad), y1 + pad, max(0, x0 - pad), x1 + pad
            roi = f[a:b, c:d].copy()
            f[a:b, c:d] = cv2.inpaint(roi, full[a:b, c:d], 3, cv2.INPAINT_TELEA)
            cv2.imwrite('%s/f_%05d.png' % (td, i), f)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '%g' % fps, '-i', '%s/f_%%05d.png' % td,
                        '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '14', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-c:a', 'copy', dst], check=True)
    print('wrote %s, %d frames' % (dst, len(frames)))


if __name__ == '__main__':
    main()
