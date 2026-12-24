"""Contact sheet of the map group's stills: map, map_continent, search_pins (in that order), names under each."""
import sys, os, glob, re
import cv2, numpy as np
d, out = sys.argv[1], sys.argv[2]
def key(f):
    b = os.path.basename(f); g = 0 if b.startswith('map_') else 1 if b.startswith('cont_') else 2
    return (g, b)
fs = sorted([f for f in glob.glob(os.path.join(d, '*.jpg')) if not f.endswith('sheet.jpg')], key=key)
TW, TH, LH, COLS, PAD = 400, 225, 26, 6, 8
cells = []
for f in fs:
    im = cv2.imread(f); h, w = im.shape[:2]; s = min(TW / w, TH / h)
    t = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    c = np.full((TH + LH, TW, 3), 24, np.uint8); y0 = (TH - t.shape[0]) // 2; x0 = (TW - t.shape[1]) // 2
    c[y0:y0 + t.shape[0], x0:x0 + t.shape[1]] = t
    cv2.putText(c, os.path.basename(f)[:-4], (4, TH + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (210, 210, 210), 1, cv2.LINE_AA)
    cells.append(c)
rows = (len(cells) + COLS - 1) // COLS
S = np.full((rows * (TH + LH + PAD) + PAD, COLS * (TW + PAD) + PAD, 3), 12, np.uint8)
for i, c in enumerate(cells):
    r, k = divmod(i, COLS); y, x = PAD + r * (TH + LH + PAD), PAD + k * (TW + PAD); S[y:y + TH + LH, x:x + TW] = c
cv2.imwrite(out, S, [cv2.IMWRITE_JPEG_QUALITY, 86]); print(out, S.shape, len(cells))
