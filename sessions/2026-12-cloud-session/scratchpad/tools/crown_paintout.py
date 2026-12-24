# Free fix: take the castle caps off the Crown's turrets in R05 pass 4.
# Mask = each turret above the straight rim line beside it, plus the steam plume that rose from the second turret.
# Fill = smooth sky interpolated from surrounding sky only (wall pixels are not used as boundary), plus matching grain.
import sys, numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(float)
H, W, _ = im.shape
X0, X1, Y0, Y1 = 1700, 2620, 0, 280
sub = im[Y0:Y1, X0:X1].copy()
h, w, _ = sub.shape
L = sub.mean(axis=2)
mask = np.zeros((h, w), bool)
boxes = [(1742, 1815, 170, 238, 204), (2010, 2082, 100, 160, 152),
         (2318, 2402, 100, 151, 163), (2484, 2566, 168, 194, 196)]
for xl, xr, yt, rl, rr in boxes:
    for x in range(xl, xr + 1):
        rim = rl + (rr - rl) * (x - xl) / (xr - xl)
        mask[yt - Y0:int(rim) - Y0, x - X0] = True
# steam above T2: brighter than the row's sky, in its column band
for y in range(0, 140):
    ref = np.median(L[y, 1850 - X0:1990 - X0])
    band = slice(2020 - X0, 2125 - X0)
    mask[y, band] |= (L[y, band] - ref) > 2
# grow the mask by 3 px so no fringe of the old edges stays
from scipy.ndimage import binary_dilation
mask = binary_dilation(mask, iterations=3)
# sky pixels we may learn from: bright and not masked
row_ref = np.median(im[Y0:Y1, 1560:1600].mean(axis=2), axis=1)[:, None]  # pure sky left of the Crown
skyok = (~mask) & (L > row_ref - 18)
fill = sub.copy()
# start the fill from each row's sky median
for y in range(h):
    s = sub[y][skyok[y]]
    if len(s): fill[y][mask[y]] = np.median(s, axis=0)
valid = (skyok | mask).astype(float)
for _ in range(1500):
    acc = np.zeros_like(fill); cnt = np.zeros((h, w))
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sh = np.roll(np.roll(fill, dy, 0), dx, 1); v = np.roll(np.roll(valid, dy, 0), dx, 1)
        acc += sh * v[..., None]; cnt += v
    new = acc / np.maximum(cnt, 1)[..., None]
    fill[mask] = new[mask]
# grain matched to the sky's own (high-pass residual of real sky)
from scipy.ndimage import uniform_filter
patch = im[20:120, 1560:1600]  # pure sky: grain = residual after a 5 px blur
hp = patch - np.stack([uniform_filter(patch[..., c], 5) for c in range(3)], -1)
lum_sd = hp.mean(axis=2).std(); chroma_sd = (hp - hp.mean(axis=2, keepdims=True)).std()
rng = np.random.default_rng(7)
n = mask.sum()
fill[mask] += rng.normal(0, lum_sd, (n, 1)) + rng.normal(0, chroma_sd, (n, 3))
sd = np.array([lum_sd, chroma_sd])
out = im.copy(); out[Y0:Y1, X0:X1] = fill
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(dst)
print('masked px', mask.sum(), 'grain sd', sd.round(2))
