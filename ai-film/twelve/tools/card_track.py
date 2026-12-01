"""TWELVE take 1: find the fourth card (the one that came back reading X) in every frame, as an affine map from a
reference frame. Prints the score, scale and place per frame; writes a json track.

    python tools/card_track.py <frames dir> <ref frame index (1-based)> <card box x0 y0 x1 y1 in ref> <first> <last> <out.json>
"""
import cv2, json, sys, glob
import numpy as np


def main():
    d, r = sys.argv[1], int(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3:7]); a, b = int(sys.argv[7]), int(sys.argv[8]); out = sys.argv[9]
    ref = cv2.imread('%s/f_%04d.png' % (d, r)); G = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY).astype(np.float32)
    T = G[y0:y1, x0:x1]; th, tw = T.shape
    track = {}
    prev = None
    order = list(range(r, b + 1)) + list(range(r - 1, a - 1, -1))
    for i in order:
        if i == r - 1: prev = track[str(r)]
        f = cv2.cvtColor(cv2.imread('%s/f_%04d.png' % (d, i)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        best = None
        scales = np.linspace(0.7, 1.35, 27) if prev is None else np.linspace(prev['s'] * 0.9, prev['s'] * 1.1, 9)
        for s in scales:
            t = cv2.resize(T, (max(8, int(tw * s)), max(8, int(th * s))), interpolation=cv2.INTER_AREA)
            if prev is None:
                win = f; ox = oy = 0
            else:
                cx, cy = prev['x'], prev['y']; m = 70
                ox, oy = int(max(0, cx - m)), int(max(0, cy - m))
                win = f[oy:int(min(f.shape[0], cy + t.shape[0] + m)), ox:int(min(f.shape[1], cx + t.shape[1] + m))]
                if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]: continue
            res = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(res)
            if best is None or mx > best[0]: best = (mx, s, loc[0] + ox, loc[1] + oy)
        mx, s, x, y = best
        # refine with ECC (affine) on a padded patch
        A = np.array([[s, 0, x - s * x0], [0, s, y - s * y0]], np.float32)
        try:
            crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5)
            Wm = A.copy()
            # ECC maps template coords -> image coords: use template patch with its own origin
            A0 = np.array([[s, 0, x], [0, s, y]], np.float32)
            cc, A1 = cv2.findTransformECC(T, f, A0, cv2.MOTION_AFFINE, crit, None, 3)
            A = A1.copy(); A[:, 2] = A1[:, 2] - A1[:, :2] @ np.array([x0, y0], np.float32)
            ecc = float(cc)
        except cv2.error:
            ecc = -1.0
        track[str(i)] = dict(score=float(mx), s=float(s), x=float(x), y=float(y), ecc=ecc, A=A.tolist())
        prev = track[str(i)]
    json.dump(track, open(out, 'w'))
    for i in range(a, b + 1):
        t = track[str(i)]; print('%4d %.2f s score %.2f ecc %.2f scale %.3f at %.0f,%.0f' % (i, (i - 1) / 24, t['score'], t['ecc'], t['s'], t['x'], t['y']))


if __name__ == '__main__':
    main()
