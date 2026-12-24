"""burnt.py ID ... : share of the frame that comes out near white (luma > 238) after the finishing curve, at both ends and the middle of finished shots"""
import sys, cv2, numpy as np, os
cv2.setNumThreads(1); sys.path.insert(0, "tools"); import finish_lut
R = []
for i in sys.argv[1:]:
    p = f"out/film/shots/{i}.mp4"
    if not os.path.exists(p): print(i, "no film"); continue
    v = cv2.VideoCapture(p); n = int(v.get(7)); best = (0, 0, 0)
    for f in (0, n // 2, n - 1):
        v.set(cv2.CAP_PROP_POS_FRAMES, f); ok, g = v.read()
        if not ok: continue
        a = finish_lut.lift(cv2.resize(g, (960, 540), interpolation=cv2.INTER_AREA)[..., ::-1] / 255.0) * 255
        y = a @ np.float64([.2126, .7152, .0722]); m = np.uint8(y > 238); s = m.mean() * 100
        if s > best[0]:
            k, _, st, _ = cv2.connectedComponentsWithStats(m); j = 1 + int(np.argmax(st[1:, 4])) if k > 1 else 0
            best = (s, f, tuple(int(x) * 2 for x in st[j][:4]) if k > 1 else 0)
    R.append((best[0], i, best[1], best[2]))
for s, i, f, b in sorted(R, reverse=True)[:22]: print(f"{i} {s:.2f}% f{f} biggest patch x,y,w,h {b}")
