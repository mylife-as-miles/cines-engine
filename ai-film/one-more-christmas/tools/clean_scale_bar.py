"""One More Christmas: paint C01's scale bar (the vertical bar and its ticks at the left edge) out with the paper colour,
so a video model is not shown a ruler to copy. Free, made here. Leaves Gingerbread's arm (x >= 62, y 690-850) alone.

    python3 -I tools/clean_scale_bar.py refs/C01_gingerbread_sheet.png refs/clean/C01_gingerbread_sheet.png
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.int16)
lum = 0.299*im[..., 0] + 0.587*im[..., 1] + 0.114*im[..., 2]
paper = np.median(im[380:1130, 100:140].reshape(-1, 3), axis=0)
m = np.zeros(lum.shape, bool)
m[380:1130, 15:80] = lum[380:1130, 15:80] < 175
m[690:850, 62:80] = False
mi = Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
m = np.asarray(mi) > 0
m[690:850, 62:80] = False
o = im.copy(); o[m] = paper.astype(np.int16)
Image.fromarray(o.astype(np.uint8)).save(out)
print('painted', int(m.sum()), 'px with', paper)
