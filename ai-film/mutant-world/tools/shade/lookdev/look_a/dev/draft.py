"""3x2 grid at 640x360, labelled. Usage: draft.py RENDERDIR OUT.jpg"""
import sys, cv2, numpy as np
d, outp = sys.argv[1], sys.argv[2]
tiles = []
for f in [2560, 2716, 613, 1850, 2200, 3146]:
    im = cv2.resize(cv2.imread(f'{d}/a_{f:04d}.jpg'), (640, 360), interpolation=cv2.INTER_AREA)
    cv2.putText(im, str(f), (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4)
    cv2.putText(im, str(f), (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (80, 255, 255), 2)
    tiles.append(im)
g = np.vstack([np.hstack(tiles[0:3]), np.hstack(tiles[3:6])])
cv2.imwrite(outp, g, [cv2.IMWRITE_JPEG_QUALITY, 90])
