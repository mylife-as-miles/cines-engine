import sys, json
import numpy as np
from PIL import Image
# usage: meas.py file '{"name":[x0,y0,x1,y1],...}'
f = sys.argv[1]
boxes = json.loads(sys.argv[2])
a = np.asarray(Image.open(f).convert('RGB')).astype(float)
H, W = a.shape[:2]
L = a.mean(axis=2)
print(f, W, H, "overall mean", L.mean().round(1), "p99", np.percentile(L, 99).round(0), "p1", np.percentile(L, 1).round(0))
for n, (x0, y0, x1, y1) in boxes.items():
    r = a[int(y0*H):int(y1*H), int(x0*W):int(x1*W)]
    l = r.mean(axis=2)
    print(f"  {n:14s} rgb {r.mean(axis=(0,1)).round(0)} lum mean {l.mean():.0f} p5 {np.percentile(l,5):.0f} p95 {np.percentile(l,95):.0f}")
