"""Draw the wireframe previews dumped by preview.py:  python3 draw.py in.npz outprefix"""
import sys
import numpy as np
from PIL import Image, ImageDraw

d = np.load(sys.argv[1])
W, H = 960, 540
PAL = {0: (90, 90, 96), 1: (255, 255, 255), 2: (120, 200, 255), 3: (200, 150, 80), 4: (255, 220, 60), 5: (255, 80, 80)}
for key in d.files:
    if not key.endswith("_segs"):
        continue
    cam = key[:-5]
    segs, cols = d[key], d[cam + "_cols"]
    im = Image.new("RGB", (W, H), (12, 12, 16))
    dr = ImageDraw.Draw(im)
    for order in (0, 4, 3, 2, 1, 5):
        for s in segs[cols == order]:
            dr.line([(float(s[0]), float(s[1])), (float(s[2]), float(s[3]))], fill=PAL[order], width=1)
    for x in (W / 3, 2 * W / 3):
        dr.line([(x, 0), (x, H)], fill=(40, 60, 40))
    for y in (H / 3, 2 * H / 3):
        dr.line([(0, y), (W, y)], fill=(40, 60, 40))
    im.save(f"{sys.argv[2]}_{cam}.png")
    print("wrote", f"{sys.argv[2]}_{cam}.png")
