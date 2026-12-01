#!/usr/bin/env python3
"""TWELVE take 2: follow the Mother's photograph as four corners per frame, in three stretches, and write them in one
json for tools/photo_replace.py ('quads' mode).

Stretch 1 (18.2 to 26.4 s): ECC homography from the reference at 22.0 s (frame 529), as tools/photo_replace.py track.
Stretch 2 (the drop to the rope, about 26.6 to 29.4 s): ECC homography from a second reference at 28.25 s (frame 679),
    where the picture is seen whole.
Stretch 0 (the swing, 17.2 to 18.2 s): the picture's top-left corner region followed by template matching
    (translation and scale) backward from the first good frame of stretch 1.

    python tools/photo_track2.py <frames dir> <stretch-1 track.json> <out quads.json>
"""
import json, sys
import cv2
import numpy as np

PIC1 = np.float32([[386, 352], [497, 350], [500, 498], [389, 500]])
NECK1 = np.float32([[398, 258], [466, 258], [466, 312], [398, 312]])
PIC2 = np.float32([[362.7, 128.3], [484.0, 111.7], [488.3, 263.3], [370.0, 271.7]])
OUTER2 = np.float32([[330, 100], [507, 78], [515, 262], [343, 290]])
NECK2 = np.float32([[385, 10], [445, 10], [445, 72], [385, 72]])


def gray(d, i):
    return cv2.cvtColor(cv2.imread('%s/f_%04d.png' % (d, i)), cv2.COLOR_BGR2GRAY).astype(np.float32)


def ecc_run(d, r, rng, mask):
    T = gray(d, r); crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5)
    out = {}; Hc = np.eye(3, dtype=np.float32)
    for i in rng:
        try:
            cc, Hn = cv2.findTransformECC(T, gray(d, i), Hc.copy(), cv2.MOTION_HOMOGRAPHY, crit, mask, 5); Hc = Hn.astype(np.float32)
        except cv2.error:
            cc = -1.0
        out[i] = (Hc.copy(), float(cc))
    return out


def main():
    d, t1, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    T1 = json.load(open(t1)); Q = {}
    for k, v in T1.items():
        i = int(k)
        if v['cc'] > 0.7 and 438 <= i <= 636:
            Hm = np.array(v['H'], np.float32)
            Q[i] = dict(pic=cv2.perspectiveTransform(PIC1[None], Hm)[0].tolist(), neck=cv2.perspectiveTransform(NECK1[None], Hm)[0].tolist(), cc=v['cc'], s=1)
    # stretch 2
    H0, W0 = gray(d, 679).shape
    m2 = np.zeros((H0, W0), np.uint8); cv2.fillConvexPoly(m2, OUTER2.astype(np.int32), 255); m2[270:] = 0   # not the gloves
    r2 = {679: (np.eye(3, dtype=np.float32), 1.0)}
    r2.update(ecc_run(d, 679, range(680, 712), m2)); r2.update(ecc_run(d, 679, range(678, 636, -1), m2))
    for i, (Hm, cc) in sorted(r2.items()):
        print('stretch 2 %4d %.2f s cc %.3f' % (i, (i - 1) / 24, cc)) if i % 4 == 0 else None
        if cc > 0.75 and i not in Q:
            Q[i] = dict(pic=cv2.perspectiveTransform(PIC2[None], Hm)[0].tolist(), neck=cv2.perspectiveTransform(NECK2[None], Hm)[0].tolist(), cc=cc, s=2)
    # stretch 0: backward from the first good frame of stretch 1, translation + scale of the picture's top-left region
    first = min(k for k, v in Q.items() if v['s'] == 1)
    q = np.float32(Q[first]['pic']); n = np.float32(Q[first]['neck'])
    tpl_src = gray(d, first)
    x0, y0 = int(q[0, 0]) - 25, int(q[0, 1]) - 25; x1, y1 = int(q[0, 0]) + 60, min(int(q[0, 1]) + 70, H0 - 1)
    tpl = tpl_src[y0:y1, x0:x1]
    cx, cy = x0, y0; prev_s = 1.0
    for i in range(first - 1, 405, -1):
        f = gray(d, i); best = None
        for s in np.linspace(prev_s * 0.95, prev_s * 1.05, 7):
            t = cv2.resize(tpl, (int(tpl.shape[1] * s), int(tpl.shape[0] * s)))
            sx0, sy0 = max(0, cx - 60), max(0, cy - 40)
            win = f[sy0:min(H0, cy + t.shape[0] + 40), sx0:min(W0, cx + t.shape[1] + 60)]
            if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]: continue
            res = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(res)
            if best is None or mx > best[0]: best = (mx, s, loc[0] + sx0, loc[1] + sy0)
        if best is None or best[0] < 0.6:
            print('stretch 0 stops at %d (%.2f s), score %s' % (i, (i - 1) / 24, None if best is None else round(best[0], 2))); break
        mx, s, nx, ny = best
        # the picture's corners moved by the same translation and scale about the template's corner
        A = np.float32([[s, 0, nx - s * x0], [0, s, ny - s * y0]])
        Q[i] = dict(pic=cv2.transform(q[None], A)[0].tolist(), neck=cv2.transform(n[None], A)[0].tolist(), cc=float(mx), s=0)
        cx, cy, prev_s = nx, ny, s
    json.dump({str(k): v for k, v in sorted(Q.items())}, open(outp, 'w'))
    ks = sorted(Q); print('frames with a quad: %d, from %d (%.2f s) to %d (%.2f s)' % (len(ks), ks[0], (ks[0] - 1) / 24, ks[-1], (ks[-1] - 1) / 24))
    gaps = [k for k in range(ks[0], ks[-1] + 1) if k not in Q]; print('gaps:', gaps[:60])


if __name__ == '__main__':
    main()
