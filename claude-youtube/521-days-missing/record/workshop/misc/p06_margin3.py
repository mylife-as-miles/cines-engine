# 06-06 v3: "15" and "Utah" margins (px at 1920 wide; left +15 for the glyph's side bearing) through the opening travel
import math, sys
import numpy as np
sys.path.insert(0, "$WORK/night_ws/gfx3")
from gl import Camera, Track, FPS, cl
dur = 137 / FPS
logd = Track((0, math.log(905.)), (1.55, math.log(883.)), (3.4, math.log(876.)), (dur, math.log(872.5)))
at = Track((0, (448., -128., 0)), (3.0, (436., -135.4, 0)), (dur, (434., -142., 0)))
def left(t, a=.70, b=2.30):
    x = cl(t, 0, a) + max(0.0, min(t, b) - a) - max(0.0, min(t, b) - a) ** 2 / (2 * (b - a)); return 1 - x / (a + (b - a) / 2)
for spec in sys.argv[1:]:
    off, kd, kh, kp, kr = eval(spec)
    row = []
    for t in np.arange(0, dur, 1 / FPS):
        l = left(t); cam = Camera(at(t) + np.array(off) * l, math.exp(logd(t) + kd * l), 7.0 + kh * l, 45.0 - kp * l, 30.0, -2.5 + kr * l)
        L = min(cam.ndc((52., -y, 0.), 16 / 9)[0][0] for y in (148., 165., 182., 192.)); R = max(cam.ndc((833.3, -y, 0.), 16 / 9)[0][0] for y in (148., 165., 182.))
        row.append((t, (L + 1) * 960 + 15, (1 - R) * 960))
    print(spec); print("  " + " ".join(f"{t:.1f}:{l:.0f}/{r:.0f}" for t, l, r in row[::3]))
    s = [r for r in row if r[0] >= 1.2]; print(f"  from 1.2 s: min left {min(r[1] for r in s):.0f} at {min(s, key=lambda r: r[1])[0]:.2f}, min right {min(r[2] for r in s):.0f} at {min(s, key=lambda r: r[2])[0]:.2f}")
