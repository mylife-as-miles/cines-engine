import sys, numpy as np
from PIL import Image
def load(p):
    return np.asarray(Image.open(p).convert("L")).astype(float)
p = sys.argv[1]
a = load(p)
H, W = a.shape
print(p, a.shape, "mean %.1f max %.0f  <=5: %.1f%%  >=250: %.2f%%" % (a.mean(), a.max(), (a<=5).mean()*100, (a>=250).mean()*100))
# regions given as x0,y0,x1,y1 in 1280x720 coords, scaled
for r in sys.argv[2:]:
    name, c = r.split("=")
    x0,y0,x1,y1 = [float(v) for v in c.split(",")]
    sx, sy = W/1280, H/720
    reg = a[int(y0*sy):int(y1*sy), int(x0*sx):int(x1*sx)]
    print(f"  {name}: mean {reg.mean():.1f} max {reg.max():.0f} p95 {np.percentile(reg,95):.0f}")
