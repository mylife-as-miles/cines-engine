"""caps.py img [x0 y0 x1 y1]: rows of near-white, low-saturation ink (the words), as runs: (top, bottom, height, x0, x1)."""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]).astype(np.int32)
if len(sys.argv) > 2:
    x0, y0, x1, y1 = map(int, sys.argv[2:6]); im = im[y0:y1, x0:x1]
else: x0 = y0 = 0
mx, mn = im.max(-1), im.min(-1)
m = (mx > 150) & ((mx - mn) < 40)
rows = np.where(m.sum(1) > 2)[0]
runs = []
if len(rows):
    s = p = rows[0]
    for r in rows[1:]:
        if r != p + 1: runs.append((s, p)); s = r
        p = r
    runs.append((s, p))
for a, b in runs:
    if b - a < 4: continue
    xs = np.where(m[a:b + 1].any(0))[0]
    print(sys.argv[1].split('/')[-1], 'run y', a + y0, b + y0, 'h', b - a + 1, 'x', xs.min() + x0, xs.max() + x0)
