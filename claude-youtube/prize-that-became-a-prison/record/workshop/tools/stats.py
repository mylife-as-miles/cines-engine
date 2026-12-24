"""stats.py img.png [name=x0,y0,x1,y1 ...] (coords as fractions 0-1): black %, clip %, region luma p50/p99."""
import sys
import numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
Y = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
H, W = Y.shape
print(f"{sys.argv[1].split('/')[-1]}: black(<=4) {100 * (Y <= 4).mean():.1f}%  dark(<=10) {100 * (Y <= 10).mean():.1f}%  clip(>=250) {100 * (Y >= 250).mean():.2f}%  mean {Y.mean():.0f}")
for s in sys.argv[2:]:
    n, c = s.split("=")
    x0, y0, x1, y1 = [float(v) for v in c.split(",")]
    r = Y[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]
    print(f"  {n:>12}: p50 {np.percentile(r, 50):.0f}  p90 {np.percentile(r, 90):.0f}  p99 {np.percentile(r, 99):.0f}  max {r.max():.0f}")
