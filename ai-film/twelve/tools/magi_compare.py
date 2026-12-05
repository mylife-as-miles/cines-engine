#!/usr/bin/env python3
"""TWELVE: put a take beside its MAGI-2 version, for checking. Free.

    python tools/magi_compare.py <ours.mp4> <magi.mp4> <out_dir> t1 t2 ...

For each time: ours (left) and MAGI's (right), both 1103 px wide, as pair_<t>.png. Also prints how well the two
keep time (the brightness curves' best lag) and, per second, MAGI's brightness minus ours over the whole frame.
"""
import os, subprocess, sys
import cv2, numpy as np


def curve(p):
    c = cv2.VideoCapture(p); fps = c.get(cv2.CAP_PROP_FPS); v = []
    while True:
        ok, f = c.read()
        if not ok: break
        v.append(cv2.resize(f, (110, 47), interpolation=cv2.INTER_AREA).mean())
    return fps, np.array(v)


a, b, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
for t in sys.argv[4:]:
    pa, pb = '%s/a_%s.png' % (out, t), '%s/b_%s.png' % (out, t)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', a, '-frames:v', '1', '-vf', 'scale=1103:473', pa], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', t, '-i', b, '-frames:v', '1', '-vf', 'scale=1103:473', pb], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pa, '-i', pb, '-filter_complex', 'hstack', '%s/pair_%s.png' % (out, t)], check=True)
fa, A = curve(a); fb, B = curve(b)
ta, tb = np.arange(len(A)) / fa, np.arange(len(B)) / fb
t = np.arange(0, min(ta[-1], tb[-1]) - 0.6, 0.01); Aa = np.interp(t, ta, A)
best = max((np.corrcoef(Aa, np.interp(t + l, tb, B))[0, 1], l) for l in np.arange(-0.5, 0.5, 0.01))
print('length ours %.2f s @ %g fps, magi %.2f s @ %g fps; best lag %.2f s (r %.3f)' % (len(A) / fa, fa, len(B) / fb, fb, best[1], best[0]))
print(' '.join('%d:%+.0f' % (s, np.interp(s, tb, B) - np.interp(s, ta, A)) for s in range(0, int(t[-1]) + 1)))
