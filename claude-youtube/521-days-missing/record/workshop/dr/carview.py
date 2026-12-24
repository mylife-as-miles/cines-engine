import pickle, math, sys
import numpy as np
from PIL import Image, ImageDraw
D = pickle.load(open("$WORK/dr/cars.pkl", "rb"))
COL = {"glass": (40, 60, 90), "black": (30, 30, 30), "rubber": (20, 20, 20), "tyre": (25, 25, 25), "paint": (200, 200, 200),
       "lens": (150, 150, 170), "tail": (60, 60, 70), "plate": (160, 160, 160), "chrome": (180, 180, 190), "steel": (60, 60, 60),
       "rim": (120, 120, 120), "bar": (40, 40, 45), "led": (120, 150, 255), "module": (20, 20, 20)}
def col(m):
    for k, c in COL.items():
        if k in m:
            return c
    return (255, 0, 255)
def view(polys, az, el, W=900, H=420, s=150):
    a, e = math.radians(az), math.radians(el)
    f = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])   # toward the viewer
    r = np.cross([0, 0, 1], f); r /= np.linalg.norm(r)
    u = np.cross(f, r)
    L = np.array([0.3, 0.5, 0.8]); L /= np.linalg.norm(L)
    img = Image.new("RGB", (W, H), (235, 235, 235))
    d = ImageDraw.Draw(img)
    items = []
    for V, m, n in polys:
        n = np.array(n)
        if n @ f < 0:
            continue
        depth = (V @ f).mean()
        pts = [(W / 2 + s * (p @ r), H * 0.72 - s * (p @ u)) for p in V]
        sh = 0.45 + 0.55 * max(0.0, n @ L)
        c = tuple(int(min(255, x * sh)) for x in col(m))
        items.append((depth, pts, c))
    items.sort(key=lambda t: t[0])
    for _, pts, c in items:
        d.polygon(pts, fill=c)
    return img
out = Image.new("RGB", (1800, 1260), (255, 255, 255))
for i, kind in enumerate(("patrol", "suv")):
    for j, (az, el) in enumerate(((90, 0), (35, 15), (-140, 12))):
        out.paste(view(D[kind], az, el), (j % 2 * 900, (i * 3 + j) // 2 * 420) if False else (0, 0))
# simple grid: rows = kind, cols = views (3 per kind) -> 2x3 of 600x420 thumbnails
out = Image.new("RGB", (1800, 840), (255, 255, 255))
for i, kind in enumerate(("patrol", "suv")):
    for j, (az, el) in enumerate(((90, 0), (35, 15), (-140, 12))):
        im = view(D[kind], az, el, W=600, H=420, s=100)
        out.paste(im, (j * 600, i * 420))
out.save("$WORK/dr/carview.png")
print("ok")
