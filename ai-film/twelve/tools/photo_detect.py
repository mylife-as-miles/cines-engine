#!/usr/bin/env python3
"""TWELVE take 2: in the swing, find the old photograph's pale card directly in each frame (pale and grey inside the
brown wooden frame), fit its left, right and top edges as lines, and set the picture's four corners from them (the
bottom runs off the image; it is placed at the picture's own height, 4 to 3). Replaces the corners in quads.json for
the given frames where a card is found.

    python tools/photo_detect.py <frames dir> <quads.json> <first> <last>
"""
import json, sys
import cv2
import numpy as np


def fit_x_of_y(pts):
    y, x = pts[:, 1].astype(np.float64), pts[:, 0].astype(np.float64)
    a, b = np.polyfit(y, x, 1)
    for _ in range(2):                                         # drop the worst tenth and fit again
        r = np.abs(x - (a * y + b)); keep = r <= np.percentile(r, 90)
        a, b = np.polyfit(y[keep], x[keep], 1)
    return a, b


def main():
    d, qp, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    Q = {int(k): v for k, v in json.load(open(qp)).items()}
    for i in range(first, last + 1):
        if i not in Q: continue
        f = cv2.imread('%s/f_%04d.png' % (d, i)); H, W = f.shape[:2]
        q = np.float32(Q[i]['pic']); cx, cy = q.mean(0)
        x0, x1 = int(max(0, cx - 120)), int(min(W, cx + 120)); y0, y1 = int(max(0, cy - 140)), H
        hsv = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
        pale = ((hsv[..., 1] < 70) & (hsv[..., 2] > 115)).astype(np.uint8)
        pale = cv2.morphologyEx(pale, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(pale, 8)
        if n < 2: print('%d no card' % i); continue
        k = 1 + int(np.argmax(st[1:, 4]))
        if st[k, 4] < 600: print('%d card too small' % i); continue
        m = (lab == k)
        ys, xs = np.nonzero(m)
        rows = np.unique(ys)
        left = np.array([[xs[ys == r].min(), r] for r in rows]); right = np.array([[xs[ys == r].max(), r] for r in rows])
        cols = np.unique(xs); top = np.array([[c, ys[xs == c].min()] for c in cols])
        al, bl = fit_x_of_y(left); ar, br = fit_x_of_y(right)
        # top: y as a line of x, from the middle half of the columns only (corners are rounded by blur)
        tc = top[(top[:, 0] > np.percentile(top[:, 0], 20)) & (top[:, 0] < np.percentile(top[:, 0], 80))]
        c1, c0 = np.polyfit(tc[:, 0].astype(float), tc[:, 1].astype(float), 1)
        def meet(a, b):                                        # x = a*y + b and y = c1*x + c0
            y = (c1 * b + c0) / (1 - c1 * a); return np.array([a * y + b, y])
        TL, TR = meet(al, bl), meet(ar, br)
        w = np.linalg.norm(TR - TL); h = w / 0.76
        BL = np.array([al * (TL[1] + h) + bl, TL[1] + h]); BR = np.array([ar * (TR[1] + h) + br, TR[1] + h])
        new = np.float32([TL, TR, BR, BL]) + np.float32([x0, y0])
        Hq = cv2.getPerspectiveTransform(q, new)
        Q[i]['neck'] = cv2.perspectiveTransform(np.float32(Q[i]['neck'])[None], Hq)[0].tolist()
        Q[i]['pic'] = new.tolist(); Q[i]['s'] = 7
        print('%4d %.2f s  card %d px, corners moved %.1f px' % (i, (i - 1) / 24, st[k, 4], float(np.abs(new - q).mean())))
    json.dump({str(kk): v for kk, v in sorted(Q.items())}, open(qp, 'w'))


if __name__ == '__main__':
    main()
