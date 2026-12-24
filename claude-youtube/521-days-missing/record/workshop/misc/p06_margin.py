# 06-06: how far "15" and "Utah" sit from the frame's edges (px at 1920 wide; the left one +15 for the glyph's side bearing, checked on the final)
import math, sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/gfx3")
from gl import Camera, Track, FPS
dur = 137 / FPS
def margins(logd, at, ts):
    out = []
    for t in ts:
        cam = Camera(at(t), math.exp(logd(t)), 7.0, 45.0, 30.0, -2.5)
        L = min(cam.ndc((52., -y, 0.), 16 / 9)[0][0] for y in (148., 165., 182., 192.))
        R = max(cam.ndc((833.3, -y, 0.), 16 / 9)[0][0] for y in (148., 165., 182.))
        out.append((t, math.exp(logd(t)), (L + 1) * 960 + 15, (1 - R) * 960))
    return out
ts = [0, 1.0, 1.55, 2.0, 2.5, 3.0, 3.6, 4.2, 4.8, 5.3, dur]
for spec in sys.argv[1:]:
    keys, a1 = eval(spec)
    tr = Track(*[(t, math.log(d)) for t, d in keys]); at = Track((0, (448., -128., 0)), *a1) if isinstance(a1, list) else Track((0, (448., -128., 0)), (dur, a1))
    print(spec[:60]); print("   " + "  ".join(f"{t:.2f}:{d:.0f} L{l:.0f} R{r:.0f}" for t, d, l, r in margins(tr, at, ts)))
