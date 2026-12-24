# Quick look: page_grid.py out.jpg cols img img ... (labelled with their names)
import sys, cv2, numpy as np
out, cols, ims = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
T = []
for p in ims:
    im = cv2.imread(p); im = cv2.resize(im, (960, 540)) if im.shape[1] != 960 else im
    bar = np.full((26, 960, 3), 14, np.uint8); cv2.putText(bar, p.split('/')[-1], (8, 18), cv2.FONT_HERSHEY_SIMPLEX, .5, (220, 220, 220), 1, cv2.LINE_AA); T.append(np.vstack([im, bar]))
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[i:i + cols]) for i in range(0, len(T), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(out)
