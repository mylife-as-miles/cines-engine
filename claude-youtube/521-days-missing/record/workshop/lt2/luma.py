import sys, numpy as np
from PIL import Image
for p in sys.argv[1:]:
    a = np.asarray(Image.open(p).convert("RGB")).astype(float)
    l = a @ np.array((0.2126, 0.7152, 0.0722))
    h, w = l.shape
    s = l[int(h * .05):int(h * .36), int(w * .32):int(w * .68)]
    m = a.mean(axis=(0,1))
    warm = ((a[..., 0] - a[..., 2]) > 25).mean() * 100
    print(p.split("/")[-1], "mean %.0f p90 %.0f p99 %.0f max %.0f" % (l.mean(), np.percentile(l, 90), np.percentile(l, 99), l.max()), "| sky centre mean %.0f sd %.1f" % (s.mean(), s.std()), "| below12 %.0f%%" % ((l < 12).mean() * 100), "| warm px %.2f%%" % warm)
