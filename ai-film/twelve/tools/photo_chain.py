#!/usr/bin/env python3
"""TWELVE take 2: re-follow the photograph through the fast stretches frame to frame (ECC homography between
neighbouring frames, on the wooden frame and the picture only), forward from the last good frame and backward from
the next good one, blended across the gap so neither end drifts.

    python tools/photo_chain.py <frames dir> <quads.json> <first> <last> [<good before>] [<good after>]
"""
import json, sys
import cv2
import numpy as np


def gray(d, i):
    return cv2.cvtColor(cv2.imread('%s/f_%04d.png' % (d, i)), cv2.COLOR_BGR2GRAY).astype(np.float32)


def outer_mask(q, shape):
    c = q.mean(0); o = c + (q - c) * 1.45                       # the picture and its wooden frame round it
    m = np.zeros(shape, np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(o)), 255)
    return m


def step(d, i, j, q):
    a, b = gray(d, i), gray(d, j)
    m = outer_mask(q, a.shape)
    if m.sum() < 255 * 400: return None, -1
    # start from the shift phase correlation sees in the masked area
    win = np.hanning(a.shape[1])[None] * np.hanning(a.shape[0])[:, None]
    (dx, dy), _ = cv2.phaseCorrelate(a * (m > 0), b * (m > 0), win.astype(np.float32))
    Hn = np.float32([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
    try:
        cc, Hn = cv2.findTransformECC(a, b, Hn, cv2.MOTION_HOMOGRAPHY, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 100, 1e-6), m, 5)
    except cv2.error:
        return None, -1
    return cv2.perspectiveTransform(q[None], Hn)[0], float(cc)


def main():
    d, qp, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    Q = {int(k): v for k, v in json.load(open(qp)).items()}
    gb = int(sys.argv[5]) if len(sys.argv) > 5 else first - 1
    ga = int(sys.argv[6]) if len(sys.argv) > 6 else last + 1
    fw, bw = {}, {}
    if gb in Q:
        q = np.float32(Q[gb]['pic']); n = np.float32(Q[gb]['neck']); prev = gb
        for i in range(first, last + 1):
            q2, cc = step(d, prev, i, q)
            if q2 is None: break
            H = cv2.getPerspectiveTransform(q, q2); n = cv2.perspectiveTransform(n[None], H)[0]; q = q2
            fw[i] = (q.copy(), n.copy(), cc); prev = i
    if ga in Q:
        q = np.float32(Q[ga]['pic']); n = np.float32(Q[ga]['neck']); prev = ga
        for i in range(last, first - 1, -1):
            q2, cc = step(d, prev, i, q)
            if q2 is None: break
            H = cv2.getPerspectiveTransform(q, q2); n = cv2.perspectiveTransform(n[None], H)[0]; q = q2
            bw[i] = (q.copy(), n.copy(), cc); prev = i
    span = max(1, last - first + 2)
    for i in range(first, last + 1):
        if i in fw and i in bw:
            w = (i - first + 1) / span                          # trust the near end more
            q = fw[i][0] * (1 - w) + bw[i][0] * w; n = fw[i][1] * (1 - w) + bw[i][1] * w; cc = min(fw[i][2], bw[i][2])
        elif i in fw: q, n, cc = fw[i]
        elif i in bw: q, n, cc = bw[i]
        else: continue
        Q[i] = dict(pic=q.tolist(), neck=n.tolist(), cc=cc, s=4)
        if i in fw and i in bw:
            print('%4d %.2f s  ends disagree by %.1f px' % (i, (i - 1) / 24, float(np.abs(fw[i][0] - bw[i][0]).mean())))
        else:
            print('%4d %.2f s  one end only, cc %.2f' % (i, (i - 1) / 24, cc))
    json.dump({str(k): v for k, v in sorted(Q.items())}, open(qp, 'w'))


if __name__ == '__main__':
    main()
