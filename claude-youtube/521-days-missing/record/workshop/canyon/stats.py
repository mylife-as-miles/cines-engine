import sys, colorsys
import numpy as np
from PIL import Image
pre = sys.argv[1]
cams = sys.argv[2].split(",")
for c in cams:
    for suf in ("", "_graded"):
        a = np.asarray(Image.open(f"{pre}_{c}{suf}.png").convert("RGB")).astype(float)
        l = a @ [0.2126, 0.7152, 0.0722]
        print(f"{c}{suf}: mean {l.mean():.1f} p1 {np.percentile(l,1):.0f} p50 {np.percentile(l,50):.0f} p99 {np.percentile(l,99):.0f} p99.9 {np.percentile(l,99.9):.0f} max {l.max():.0f}")
