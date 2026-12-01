#!/usr/bin/env python3
"""TWELVE take 2: where the old photograph's card is cut or partly hidden (the first frames of the swing, the shove),
set its corners from what is seen of it: the top edge and the right edge of the pale card, and a width carried from
the nearest frames whose corners are good. Bottom at the picture's own height (4 to 3).

    python tools/photo_anchor.py <frames dir> <quads.json> <frame>...   (good neighbours are found automatically)
"""
import json, sys
import cv2
import numpy as np


def card(f, q):
    H, W = f.shape[:2]; cx, cy = q.mean(0)
    x0, x1 = int(max(0, cx - 130)), int(min(W, cx + 130)); y0 = int(max(0, cy - 150))
    hsv = cv2.cvtColor(f[y0:H, x0:x1], cv2.COLOR_BGR2HSV)
    pale = ((hsv[..., 1] < 70) & (hsv[..., 2] > 115)).astype(np.uint8)
    pale = cv2.morphologyEx(pale, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(pale, 8)
    if n < 2: return None
    k = 1 + int(np.argmax(st[1:, 4]))
    if st[k, 4] < 300: return None
    ys, xs = np.nonzero(lab == k); return xs + x0, ys + y0


def main():
    d, qp = sys.argv[1], sys.argv[2]; frames = [int(a) for a in sys.argv[3:]]
    Q = {int(k): v for k, v in json.load(open(qp)).items()}
    good = sorted(k for k in Q if k not in frames)
    width = lambda q: float(np.linalg.norm(np.float32(q)[1] - np.float32(q)[0]))
    for i in frames:
        if i not in Q: continue
        f = cv2.imread('%s/f_%04d.png' % (d, i)); q = np.float32(Q[i]['pic'])
        before = [k for k in good if k < i]; after = [k for k in good if k > i]
        ws = []
        if before: ws.append((i - before[-1], width(Q[before[-1]]['pic'])))
        if after: ws.append((after[0] - i, width(Q[after[0]]['pic'])))
        w = sum(wi / di for di, wi in ws) / sum(1 / di for di, _ in ws)
        c = card(f, q)
        if c is None: print('%d no card' % i); continue
        xs, ys = c
        rows = np.unique(ys); right = np.array([[xs[ys == r].max(), r] for r in rows], float)
        right = right[right[:, 1] < np.percentile(right[:, 1], 85)]
        ar, br = np.polyfit(right[:, 1], right[:, 0], 1)
        cols = np.unique(xs); top = np.array([[cc, ys[xs == cc].min()] for cc in cols], float)
        top = top[top[:, 0] > np.percentile(top[:, 0], 45)]          # the right half of the top edge: the part seen
        c1, c0 = np.polyfit(top[:, 0], top[:, 1], 1)
        y = (c1 * br + c0) / (1 - c1 * ar); TR = np.array([ar * y + br, y])
        u = np.array([1.0, c1]) / np.hypot(1.0, c1)                    # along the top edge
        TL = TR - u * w
        down = np.array([ar, 1.0]) / np.hypot(ar, 1.0); h = w / 0.76
        new = np.float32([TL, TR, TR + down * h, TL + down * h])
        Hq = cv2.getPerspectiveTransform(q, new)
        Q[i]['neck'] = cv2.perspectiveTransform(np.float32(Q[i]['neck'])[None], Hq)[0].tolist()
        Q[i]['pic'] = new.tolist(); Q[i]['s'] = 9
        print('%4d %.2f s  width %.1f, corners moved %.1f px' % (i, (i - 1) / 24, w, float(np.abs(new - q).mean())))
    json.dump({str(k): v for k, v in sorted(Q.items())}, open(qp, 'w'))


if __name__ == '__main__':
    main()
