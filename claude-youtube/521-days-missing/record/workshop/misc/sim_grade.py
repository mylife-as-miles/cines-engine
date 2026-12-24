# Simulate exposure and a contrast curve on finished stills (approximate): sim_grade.py
import sys, cv2, numpy as np
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/gfx3")
from gl import finish
D = "$WORK/night_ws/out/gfx3/page/test/night/"
lin = np.geomspace(1e-5, 8, 4096).astype(np.float32); img = np.repeat(np.repeat(lin[None, :, None], 3, 2), 64, 0)
g = finish(img, 0, exposure=1.0, grain=0.0, vig=0.0, glow=0.0)[32, :, 1].astype(np.float32) / 255
g = np.maximum.accumulate(g)
def inv(x): return np.interp(x, g, lin)
def fwd(L): return np.interp(L, lin, g)
def curve(x, a, p): return x + a * (x - p) * x * (1 - x)
def stats(x):
    L = (x @ np.array([.299, .587, .114], np.float32)) * 255; return L.mean(), np.percentile(L, 90), np.percentile(L, 99)
frames = sys.argv[1].split(",")
for a, p, lo, hi in [(0, .27, 44, 54.5), (.8, .27, 44, 53.5), (1.2, .27, 44, 53.5), (1.2, .24, 44, 53.5), (1.6, .25, 44, 53)]:
    print(f"-- curve a={a} p={p} band {lo}-{hi}")
    for n in frames:
        x = cv2.imread(D + n + ".png")[..., ::-1].astype(np.float32) / 255; Lx = inv(x); e = 1.0
        for it in range(6):
            y = curve(fwd(Lx * e), a, p); m = stats(y)[0]
            tgt = min(max(m, lo), hi)
            if abs(tgt - m) < .05: break
            e *= (tgt / m) ** 2.2
        mm, p9, p99 = stats(y); ok = (38 <= mm <= 55) and p9 > 80 and 130 <= p99 <= 225
        print(f"{n:22s} e {e:4.2f}  mean {mm:5.1f} p90 {p9:5.1f} p99 {p99:5.1f} {'ok' if ok else 'XX'}")
