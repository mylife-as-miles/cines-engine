#!/usr/bin/env python3
"""TWELVE take 2: fill the frames tools/photo_track2.py could not follow (the shove, the coat crossing) by following
the picture's top-left corner region with template matching (translation and scale), forward from the last good frame
and backward from the next, keeping the better match per frame.

    python tools/photo_gapfill.py <frames dir> <quads.json> <last frame to reach>
"""
import json, sys
import cv2
import numpy as np


def gray(d, i):
    return cv2.cvtColor(cv2.imread('%s/f_%04d.png' % (d, i)), cv2.COLOR_BGR2GRAY).astype(np.float32)


def follow(d, Q, start, stop, step):
    q = np.float32(Q[start]['pic']); n = np.float32(Q[start]['neck']); f0 = gray(d, start); H, W = f0.shape
    x0, y0 = int(q[0, 0]) - 22, int(q[0, 1]) - 22
    x1, y1 = int(q[0, 0]) + 55, min(int(q[0, 1]) + 60, H - 1)
    tpl = f0[max(0, y0):y1, max(0, x0):x1]; x0, y0 = max(0, x0), max(0, y0)
    cx, cy, ps = x0, y0, 1.0; out = {}
    for i in range(start + step, stop + step, step):
        f = gray(d, i); best = None
        for s in np.linspace(ps * 0.94, ps * 1.06, 9):
            t = cv2.resize(tpl, (max(8, int(tpl.shape[1] * s)), max(8, int(tpl.shape[0] * s))))
            sx0, sy0 = max(0, cx - 70), max(0, cy - 70)
            win = f[sy0:min(H, cy + t.shape[0] + 70), sx0:min(W, cx + t.shape[1] + 70)]
            if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]: continue
            r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
            if best is None or mx > best[0]: best = (mx, s, loc[0] + sx0, loc[1] + sy0)
        if best is None: break
        mx, s, nx, ny = best
        A = np.float32([[s, 0, nx - s * x0], [0, s, ny - s * y0]])
        out[i] = dict(pic=cv2.transform(q[None], A)[0].tolist(), neck=cv2.transform(n[None], A)[0].tolist(), cc=float(mx), s=3)
        cx, cy, ps = nx, ny, s
    return out


def main():
    d, qp, last = sys.argv[1], sys.argv[2], int(sys.argv[3])
    Q = {int(k): v for k, v in json.load(open(qp)).items()}
    ks = sorted(Q)
    gaps = [k for k in range(ks[0], last + 1) if k not in Q]
    # runs of missing frames
    runs = []
    for k in gaps:
        if runs and k == runs[-1][1] + 1: runs[-1][1] = k
        else: runs.append([k, k])
    for a, b in runs:
        fw = follow(d, Q, a - 1, b, 1)
        bw = follow(d, Q, b + 1, a, -1) if (b + 1) in Q else {}
        for i in range(a, b + 1):
            c = [x for x in (fw.get(i), bw.get(i)) if x]
            if c:
                best = max(c, key=lambda v: v['cc'])
                if best['cc'] > 0.55: Q[i] = best
        print('gap %d-%d (%.2f-%.2f s): filled %d of %d; scores %s' % (a, b, (a - 1) / 24, (b - 1) / 24, sum(1 for i in range(a, b + 1) if i in Q), b - a + 1,
              ' '.join('%.2f' % Q[i]['cc'] for i in range(a, b + 1) if i in Q)))
    json.dump({str(k): v for k, v in sorted(Q.items())}, open(qp, 'w'))


if __name__ == '__main__':
    main()
