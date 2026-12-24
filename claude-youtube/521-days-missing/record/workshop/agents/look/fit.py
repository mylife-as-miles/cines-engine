"""fit.py OUT.jpg WIDTH IN...  : pictures one below the other or two in a row, at most 1600 wide, for looking"""
import sys, cv2, numpy as np
cv2.setNumThreads(1)
o, w, fs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
T = []
for f in fs:
    a = cv2.imread(f); k = w / a.shape[1]
    T.append(cv2.resize(a, (w, int(a.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC))
c = max(1, 1600 // w)
while len(T) % c: T.append(np.zeros_like(T[0]))
cv2.imwrite(o, np.vstack([np.hstack(T[i:i + c]) for i in range(0, len(T), c)]), [1, 90])
