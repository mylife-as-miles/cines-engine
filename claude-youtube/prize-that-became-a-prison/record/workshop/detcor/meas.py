import sys
from PIL import Image
import numpy as np
p = sys.argv[1]
im = np.asarray(Image.open(p).convert("RGB")).astype(float)
H, W, _ = im.shape
s = W / 960.0
lum = 0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2]
def reg(name, x0, x1, y0, y1):
    x0, x1, y0, y1 = [int(round(v * s)) for v in (x0, x1, y0, y1)]
    r = im[y0:y1, x0:x1].reshape(-1, 3)
    L = lum[y0:y1, x0:x1]
    print(f"{name:28s} lum mean {L.mean():6.1f} p10 {np.percentile(L,10):6.1f} p90 {np.percentile(L,90):6.1f}  RGB {r.mean(0).round(1)}  R/B {r[:,0].mean()/max(r[:,2].mean(),1):.2f}")
for spec in sys.argv[2:]:
    n, a, b, c, d = spec.split(":")
    reg(n, float(a), float(b), float(c), float(d))
print(f"frame: near-black(<12) {100*(lum<12).mean():.1f}%  mean {lum.mean():.1f}  p99 raw-ish {np.percentile(lum,99):.0f}")
