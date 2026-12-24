"""crop.py OUT.jpg SCALE id:frame:x0,y0,x1,y1 ...  : parts of finished shots' frames (1920x1080 coordinates), enlarged, one below the other; an id with a slash or a dot is a picture file"""
import sys, cv2, numpy as np
cv2.setNumThreads(1); T = []; k = float(sys.argv[2]); seen = {}
for a in sys.argv[3:]:
    i, f, b = a.rsplit(":", 2); x0, y0, x1, y1 = map(int, b.split(","))
    if "." in i or "/" in i: g = cv2.imread(i)
    else:
        if (i, f) not in seen:
            v = cv2.VideoCapture(f"out/film/shots/{i}.mp4"); n = int(v.get(7)); m = n - 1 if f == "e" else int(f)
            for _ in range(m + 1): ok, g = v.read()
            seen[i, f] = g
        g = seen[i, f]
    s = g.shape[1] / 1920; c = g[int(y0 * s):int(y1 * s), int(x0 * s):int(x1 * s)]
    c = cv2.resize(c, (int((x1 - x0) * k), int((y1 - y0) * k)), interpolation=cv2.INTER_CUBIC); cv2.putText(c, f"{i.split('/')[-1]}:{f}", (6, 18), 0, .5, (255, 255, 255), 1, 16); T.append(c)
w = max(t.shape[1] for t in T); T = [np.pad(t, ((0, 4), (0, w - t.shape[1]), (0, 0))) for t in T]; cv2.imwrite(sys.argv[1], np.vstack(T), [1, 92]); print(np.vstack(T).shape)
