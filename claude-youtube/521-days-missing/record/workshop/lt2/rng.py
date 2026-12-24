import re, math, numpy as np, time, sys
src = open("/home/user/cines-engine/claude-youtube/521-days-missing/scenes/stages/lake_town_set.py").read()
a = src.index("def smooth(t)"); b = src.index("def gz(")
c = src.index("def _perlin("); d = src.index("def build_range(")
ns = dict(np=np, math=math)
exec(src[a:b] + src[c:d], ns)
cell = 15.0
xs = np.arange(-820.0, -8900.0, -cell); ys = np.arange(-4800, 4800, cell)
X, Y = np.meshgrid(xs, ys)
H = ns["range_height"](X, Y); print("raw", H.min(), H.max())
t = time.time(); H = ns["slump"](H, cell); H = np.maximum(ns["slump"](ns["wear"](H, cell), cell, 1.0, 20), 0); print("eroded", H.min(), H.max(), time.time() - t)
from PIL import Image
gy, gx = np.gradient(H, cell); 
n = 1 / np.sqrt(1 + gx**2 + gy**2)
sh = np.clip((-gx * -0.75 * -1 + -gy * 0.35 + 0.55) * n, 0, 1)   # light from the east side
Image.fromarray((sh * 255).astype(np.uint8)).resize((1080, 1280)).save(sys.argv[1])
# view from the drone: painter's columns
cx, cy, cz = 140.0, -10.0, 62.0
W, HH = 1200, 420; f = W / 36 * 28; img = np.full((HH, W), 200.0); hor = 330
for i in range(W):
    az = math.atan((i - W / 2) / f)
    r = np.linspace(960, 8900, 1100)
    px, py = cx - r * math.cos(az), cy + r * math.sin(az)
    u, v = (-820 - px) / cell, (py + 4800) / cell
    ok = (u > 0) & (u < len(xs) - 1) & (v > 0) & (v < len(ys) - 1)
    ui, vi = u[ok].astype(int), v[ok].astype(int)
    z, s = H[vi, ui], sh[vi, ui]
    yy = hor - (z - cz) / (r[ok] * math.cos(az)) * f
    top = HH
    for k in range(len(yy)):
        q = int(yy[k])
        if q < top:
            img[max(q, 0):top, i] = 30 + s[k] * 150 * math.exp(-r[ok][k] / 9000) + 110 * (1 - math.exp(-r[ok][k] / 9000)); top = max(q, 0)
Image.fromarray(img.astype(np.uint8)).save(sys.argv[1].replace(".png", "_v.png"))
