"""No graded pixel with v > 0.25 may have hue 330-50 deg and sat > 0.08 (the reviewer's measure)."""
import sys
import numpy as np
from PIL import Image
for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGB")).astype(float) / 255.0
    mx, mn = a.max(axis=2), a.min(axis=2)
    v = mx
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    bad = (v > 0.25) & (sat > 0.08) & ((h >= 330) | (h <= 50))
    n = int(bad.sum())
    msg = f"{f.split('/')[-1]}: {n} warm pixels"
    if n:
        ys, xs = np.nonzero(bad)
        msg += f" (x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}, max sat {sat[bad].max():.2f})"
    print(msg)
