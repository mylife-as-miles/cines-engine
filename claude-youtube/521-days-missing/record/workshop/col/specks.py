"""specks.py: single dark pixels in finished shots (first, middle, last frame): count and the worst place"""
import sys, cv2, numpy as np
for id in sys.argv[1:]:
    v = cv2.VideoCapture(f"/home/user/cines-engine/claude-youtube/521-days-missing/out/film/shots/{id}.mp4"); n = int(v.get(7)); out = []
    for i in (0, n // 2, n - 2):
        v.set(1, i); ok, f = v.read()
        if not ok: continue
        g = f.max(2).astype(np.float32); m = cv2.medianBlur(f.max(2), 5).astype(np.float32); s = (m - g > .45 * m) & (m > 26)
        k = cv2.blur(s.astype(np.float32), (121, 121)); y, x = np.unravel_index(int(k.argmax()), k.shape); out.append(f"{int(s.sum())} (most {int(k.max()*121*121)} at {x},{y})")
    print(id, n, " | ".join(out), flush=True)
