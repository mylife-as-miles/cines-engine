"""montage: mont.py out.jpg cols width img..."""
import sys, cv2, numpy as np
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = []
for f in fs:
    im = cv2.imread(f); h = int(im.shape[0] * w / im.shape[1]); im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f.split('/')[-1][:-4], (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1, cv2.LINE_AA); ims.append(im)
h = max(i.shape[0] for i in ims); rows = (len(ims) + cols - 1) // cols
S = np.zeros((rows * (h + 4), cols * (w + 4), 3), np.uint8)
for k, im in enumerate(ims):
    r, c = divmod(k, cols); S[r * (h + 4):r * (h + 4) + im.shape[0], c * (w + 4):c * (w + 4) + w] = im
cv2.imwrite(out, S, [cv2.IMWRITE_JPEG_QUALITY, 88])
