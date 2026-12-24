"""big.py OUT.jpg id:frame id:frame ...  : finished shots' frames at 1280x720, two in a row (frame: number or e = last)"""
import sys, cv2, numpy as np
cv2.setNumThreads(1); T = []
for a in sys.argv[2:]:
    i, f = a.split(":"); v = cv2.VideoCapture(f"out/film/shots/{i}.mp4"); n = int(v.get(7)); f = n - 1 if f == "e" else int(f)
    for k in range(f + 1): ok, g = v.read()
    g = cv2.resize(g, (1280, 720), interpolation=cv2.INTER_AREA); cv2.putText(g, a, (10, 706), 0, .6, (255, 255, 255), 1, 16); T.append(g)
if len(T) % 2: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(T[k:k + 2]) for k in range(0, len(T), 2)]), [1, 90])
