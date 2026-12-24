import sys, json; sys.path[:0] = ["gfx3", "tools", "$WORK/agents/graphics"]
import cv2, numpy as np, tone, fr
from gl import finish
G = "$WORK/agents/graphics/"
T = json.load(open("design/edit/tones.json"))["v2-04-08"]; n = [62, 105]; H = np.load(G + "st/hdr_end.npy"); Y = np.array([.2126, .7152, .0722], np.float32)
O = [cv2.resize(fr.frames("out/film/shots/v2-04-09.mp4", i)[0], (960, 540), interpolation=cv2.INTER_AREA) for i in n]
def stat(im):
    a = im.astype(np.float32); l = a @ Y; c = a[270:520, 560:900].reshape(-1, 3).mean(0)
    return f"p10 {np.percentile(l,10):5.1f} p50 {np.percentile(l, 50):5.1f} p90 {np.percentile(l, 90):5.1f} p99 {np.percentile(l, 99):5.1f} paper {c.round(0)}"
for i in (0, 1): print(n[i], "today", stat(O[i]))
for sat, ex, vig in ((1.6, 1.0, .5), (1.6, 1.08, .56), (1.6, 1.15, .6), (1.6, 1.2, .62)):
    row = []
    for i in (0, 1):
        a = H[i]; L = (a @ Y)[..., None]; r = tone.apply(finish(np.maximum(L + (a - L) * sat, 0), n[i], exposure=ex, glow=.14, vig=vig, grain=.010), T); print(n[i], sat, ex, vig, stat(r)); row.append(r)
    if ex == 1.08: cv2.imwrite(G + "st/cal2.jpg", np.vstack([np.hstack([O[0], row[0]]), np.hstack([O[1], row[1]])])[..., ::-1][::1, ::1], [1, 90])
