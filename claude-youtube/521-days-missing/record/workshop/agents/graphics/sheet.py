"""sheet.py OUT.jpg COLS CELLW img[:x0,y0,x1,y1] ...  : pictures side by side (optional crop in source px)"""
import sys, cv2, numpy as np
o, cols, cw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = []
for a in sys.argv[4:]:
    p, *c = a.split(":"); im = cv2.imread(p)
    if im is None: sys.exit("no picture " + p)
    if c: x0, y0, x1, y1 = map(int, c[0].split(",")); im = im[y0:y1, x0:x1]
    h = round(im.shape[0] * cw / im.shape[1]); L.append(cv2.resize(im, (cw, h), interpolation=cv2.INTER_AREA if cw < im.shape[1] else cv2.INTER_CUBIC))
H = max(i.shape[0] for i in L); L = [np.pad(i, ((0, H - i.shape[0] + 6), (0, 6), (0, 0)), constant_values=60) for i in L]
while len(L) % cols: L.append(np.zeros_like(L[0]))
cv2.imwrite(o, np.vstack([np.hstack(L[i:i + cols]) for i in range(0, len(L), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
