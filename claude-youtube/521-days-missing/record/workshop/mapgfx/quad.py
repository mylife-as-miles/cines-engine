import cv2, numpy as np, sys
fs = sys.argv[2:]; ims = [cv2.resize(cv2.imread(f), (960, 540), interpolation=cv2.INTER_AREA) for f in fs]
while len(ims) % 2: ims.append(np.zeros_like(ims[0]))
rows = [np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)]
cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
