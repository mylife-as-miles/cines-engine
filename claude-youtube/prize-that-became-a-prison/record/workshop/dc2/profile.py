import sys
import numpy as np
from PIL import Image
f = sys.argv[1]
a = np.asarray(Image.open(f).convert('RGB')).astype(float)
H, W = a.shape[:2]
fpx = 28 / 36 * W
def px(x, y, z):
    d = y + 2.6
    return int(W / 2 + x / d * fpx), int(H / 2 - (z - 1.36) / d * fpx)
def samp(x, y, z, r=2):
    c, rr = px(x, y, z)
    if not (0 <= c < W and 0 <= rr < H):
        return None
    p = a[max(0, rr - r):rr + r + 1, max(0, c - r):c + r + 1]
    return p.mean(axis=(0, 1))
print("y     Lwall1.9  Rwall1.9  Lwall0.6  floorC   floorX.6  ceil")
for y in np.arange(-0.5, 13.0, 0.5):
    row = []
    for (x, z) in ((-1.24, 1.45), (1.24, 1.45), (-1.24, 0.6), (0.0, 0.0), (0.6, 0.0), (-0.5, 2.69)):
        s = samp(x, y, z)
        row.append("   -  " if s is None else f"{s.mean():5.0f}{'w' if s[0] - s[2] > 12 else ' '}")
    print(f"{y:5.1f} " + "   ".join(row))
