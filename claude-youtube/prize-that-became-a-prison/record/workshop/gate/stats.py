import sys
import numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGB")).astype(float)
    l = a.mean(axis=2)
    h, w = l.shape
    p1, p50, p99 = np.percentile(l, [1, 50, 99])
    black = (l <= 2).mean() * 100
    left = l[:, : w // 3]
    print(f"{p.split('/')[-1]:28s} p1 {p1:5.1f} p50 {p50:5.1f} p99 {p99:5.1f} max {a.max():5.0f} "
          f"black<=2 {black:4.1f}%  <=4 {(l <= 4).mean()*100:4.1f}%  left-third mean {left.mean():5.1f}")
