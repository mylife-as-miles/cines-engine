#!/usr/bin/env python3
"""TWELVE take 2: fit the picture's corners to the old photograph's pale card in frames where it is cut, half hidden or
moving fast: the shape of a good neighbouring frame, moved and scaled to overlap the card's pale outline best (the
part of the picture inside the image only).

    python tools/photo_fit.py <frames dir> <quads.json> <shape frame> <frame>...
"""
import json, sys
import cv2
import numpy as np


def pale_mask(f):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 1] < 70) & (hsv[..., 2] > 110)).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))


def main():
    d, qp, shape_i = sys.argv[1], sys.argv[2], int(sys.argv[3]); frames = [int(a) for a in sys.argv[4:]]
    Q = {int(k): v for k, v in json.load(open(qp)).items()}
    base = np.float32(Q[shape_i]['pic']); prev = base.copy()
    order = frames if frames[0] > shape_i else frames[::-1]
    for i in order:
        f = cv2.imread('%s/f_%04d.png' % (d, i)); H, W = f.shape[:2]
        pm = pale_mask(f)
        c0 = prev.mean(0)
        # the card: the pale component nearest the last place
        n, lab, st, cen = cv2.connectedComponentsWithStats(pm, 8)
        if n < 2: print('%d no card' % i); continue
        k = 1 + int(np.argmin([np.hypot(*(cen[j] - c0)) - 0.002 * st[j, 4] for j in range(1, n)]))
        card = (lab == k).astype(np.uint8)
        best = None
        for s in np.linspace(0.85, 1.20, 15):
            shp = (prev - c0) * s
            # search translations on a coarse then fine grid
            for step, rad, cc in ((4, 40, c0), (1, 5, None)):
                ctr = cc if cc is not None else best[2]
                for dx in range(-rad, rad + 1, step):
                    for dy in range(-rad, rad + 1, step):
                        q = np.float32(shp + ctr + np.float32([dx, dy]))
                        m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(q)), 1)
                        inter = int((m & card).sum()); union = int((m | card).sum())
                        iou = inter / max(union, 1)
                        if best is None or iou > best[0]: best = (iou, s, (shp + ctr + np.float32([dx, dy])).mean(0), q)
        iou, s, ctr, q = best; q = np.float32(q)
        old = np.float32(Q[i]['pic']); Hq = cv2.getPerspectiveTransform(old, q)
        Q[i]['neck'] = cv2.perspectiveTransform(np.float32(Q[i]['neck'])[None], Hq)[0].tolist()
        Q[i]['pic'] = q.tolist(); Q[i]['s'] = 10; prev = q
        print('%4d %.2f s  overlap %.2f  scale %.2f  moved %.1f px' % (i, (i - 1) / 24, iou, s, float(np.abs(q - old).mean())))
    json.dump({str(kk): v for kk, v in sorted(Q.items())}, open(qp, 'w'))


if __name__ == '__main__':
    main()
