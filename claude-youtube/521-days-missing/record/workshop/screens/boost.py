"""boost.py out.png in.png [x0 y0 x1 y1 ...]: crops (or the whole image), each normalised to its own 1st-99.5th
percentile, then gamma 2.2 (brightens the darks) and contrast 1.6 about mid grey, side by side: anything round shows."""
import sys, cv2, numpy as np
out, src, *b = sys.argv[1:]
im = cv2.imread(src).astype(np.float32) / 255
boxes = [tuple(map(int, b[i:i + 4])) for i in range(0, len(b), 4)] or [(0, 0, im.shape[1], im.shape[0])]
cs = []
for x0, y0, x1, y1 in boxes:
    c = im[y0:y1, x0:x1]
    lo, hi = np.percentile(c, 1), np.percentile(c, 99.5)
    c = np.clip((c - lo) / max(hi - lo, 1e-4), 0, 1) ** (1 / 2.2)
    c = np.clip((c - 0.5) * 1.6 + 0.5, 0, 1)
    cs.append(cv2.resize(c, (int(c.shape[1] * 400 / c.shape[0]), 400)))
    cs.append(np.full((400, 12, 3), 0.3, np.float32))
cv2.imwrite(out, (np.hstack(cs[:-1]) * 255).astype(np.uint8))
