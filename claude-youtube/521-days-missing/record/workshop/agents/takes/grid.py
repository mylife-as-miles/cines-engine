"""grid.py OUT.jpg W PIC x0,y0,x1,y1 [PIC x0,y0,x1,y1 ...] [-g GAMMA]: crops with a coordinate ruler (ticks every 10 px, numbers every 50 or 20)"""
import sys, cv2, numpy as np
cv2.setNumThreads(1); a = sys.argv[1:]; G = 1.0
if "-g" in a: k = a.index("-g"); G = float(a[k + 1]); del a[k:k + 2]
out, W = a[0], int(a[1]); T = []
for p, c in zip(a[2::2], a[3::2]):
    x0, y0, x1, y1 = map(int, c.split(","))
    if ":" in p and not p.endswith(".png"):
        i, f = p.split(":"); v = cv2.VideoCapture(f"out/film/shots/{i}.mp4"); n = int(v.get(7)); f = n - 1 if f == "e" else n // 2 if f == "m" else int(f)
        v.set(1, f); ok, im = v.read()
        if not ok:
            v = cv2.VideoCapture(f"out/film/shots/{i}.mp4")
            for k in range(f + 1): ok, im = v.read()
        name = f"{i} f{f}"
    else: im = cv2.imread(p); name = p.split("/")[-1]
    g = im[y0:y1, x0:x1]
    if G != 1: g = np.uint8(255 * (g / 255.0) ** (1 / G) + .5)
    s = W / g.shape[1]; g = cv2.resize(g, (W, round(g.shape[0] * s)), interpolation=cv2.INTER_CUBIC if s < 3 else cv2.INTER_NEAREST)
    step = 10 if s >= 3 else 20 if s >= 1.6 else 50; big = step * 5 if s < 5 else step * 2
    for x in range((x0 // step + 1) * step, x1, step):
        q = int((x - x0) * s); L = 14 if x % big == 0 else 6; cv2.line(g, (q, 0), (q, L), (0, 255, 255), 1); cv2.line(g, (q, g.shape[0] - L), (q, g.shape[0]), (0, 255, 255), 1)
        if x % big == 0: cv2.putText(g, str(x), (q + 2, 26), 0, .42, (0, 255, 255), 1, 16)
    for y in range((y0 // step + 1) * step, y1, step):
        q = int((y - y0) * s); L = 14 if y % big == 0 else 6; cv2.line(g, (0, q), (L, q), (0, 255, 255), 1); cv2.line(g, (W - L, q), (W, q), (0, 255, 255), 1)
        if y % big == 0: cv2.putText(g, str(y), (16, q + 4), 0, .42, (0, 255, 255), 1, 16)
    cv2.putText(g, name, (60, g.shape[0] - 8), 0, .5, (0, 255, 0), 1, 16); T.append(g)
cv2.imwrite(out, np.vstack(T), [1, 93])
