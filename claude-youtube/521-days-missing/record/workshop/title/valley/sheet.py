import sys, cv2, numpy as np
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = [cv2.resize(cv2.imread(p), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for p in sys.argv[4:]]
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))
