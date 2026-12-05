#!/usr/bin/env python3
"""TWELVE take 2: tighten the photograph's corners in the frames where following it frame to frame drifted, by
aligning each such frame straight to the nearest clean reference (22.0 s or 28.25 s) with ECC, starting from the
corners it already has. Keeps the result only where the match is good.

    python tools/photo_refine.py <frames dir> <quads.json> <first> <last>
"""
import json, sys
import cv2
import numpy as np

REFS = {529: (np.float32([[386, 352], [497, 350], [500, 498], [389, 500]]), np.float32([[358, 324], [523, 319], [528, 520], [361, 523]])),
        679: (np.float32([[362.7, 128.3], [484.0, 111.7], [488.3, 263.3], [370.0, 271.7]]), np.float32([[330, 100], [507, 78], [515, 262], [343, 290]]))}


def gray(d, i):
    return cv2.cvtColor(cv2.imread('%s/f_%04d.png' % (d, i)), cv2.COLOR_BGR2GRAY).astype(np.float32)


def main():
    d, qp, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    Q = {int(k): v for k, v in json.load(open(qp)).items()}
    T = {r: gray(d, r) for r in REFS}
    masks = {}
    for r, (pic, outer) in REFS.items():
        m = np.zeros(T[r].shape, np.uint8); cv2.fillConvexPoly(m, np.int32(outer), 255)
        if r == 679: m[262:] = 0
        masks[r] = m
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 120, 1e-6)
    for i in range(a, b + 1):
        if i not in Q: continue
        f = gray(d, i); q = np.float32(Q[i]['pic']); best = None
        for r, (pic, outer) in REFS.items():
            H0 = cv2.getPerspectiveTransform(pic, q).astype(np.float32)
            try:
                cc, H = cv2.findTransformECC(T[r], f, H0.copy(), cv2.MOTION_HOMOGRAPHY, crit, masks[r], 5)
            except cv2.error:
                continue
            if best is None or cc > best[0]: best = (cc, r, H)
        if best and best[0] > 0.80:
            cc, r, H = best; old = q
            q2 = cv2.perspectiveTransform(REFS[r][0][None], H)[0]
            Hq = cv2.getPerspectiveTransform(old, q2)
            Q[i]['neck'] = cv2.perspectiveTransform(np.float32(Q[i]['neck'])[None], Hq)[0].tolist()
            Q[i]['pic'] = q2.tolist(); Q[i]['cc'] = float(cc); Q[i]['s'] = 6
            print('%4d %.2f s  ref %d  cc %.3f  moved %.1f px' % (i, (i - 1) / 24, r, cc, float(np.abs(q2 - old).mean())))
        else:
            print('%4d %.2f s  kept (best cc %s)' % (i, (i - 1) / 24, None if best is None else round(best[0], 3)))
    json.dump({str(k): v for k, v in sorted(Q.items())}, open(qp, 'w'))


if __name__ == '__main__':
    main()
