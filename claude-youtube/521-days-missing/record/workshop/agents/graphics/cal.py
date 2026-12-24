"""calibrate the end of 04-09: its HDR frames 62 and 105, graded with some settings, under the common tone, against today's filmed frames"""
import sys, json, itertools; sys.path[:0] = ["gfx3", "tools", "$WORK/agents/graphics"]
import cv2, numpy as np, os, tone, fr
from gl import FPS, GL, finish
G = "$WORK/agents/graphics/"
T = json.load(open("design/edit/tones.json"))["v2-04-08"]; n = [62, 105]; f = G + "st/hdr_end.npy"
if not os.path.exists(f):
    import shots_page; g = GL(960, 540); s = shots_page.make("v2-04-09", g, 106 / FPS); np.save(f, np.stack([s(i / FPS, 3)["hdr"] for i in n]))
H = np.load(f); O = [cv2.resize(fr.frames("out/film/shots/v2-04-09.mp4", i)[0], (960, 540), interpolation=cv2.INTER_AREA) for i in n]
Y = np.array([.2126, .7152, .0722], np.float32)
def stat(im):
    a = im.astype(np.float32); l = a @ Y; c = a[270:520, 560:900].reshape(-1, 3).mean(0); e = [l[y - 20:y + 20, x - 20:x + 20].mean() for y, x in ((500, 700), (500, 920), (330, 860), (200, 200), (520, 30))]
    return f"p50 {np.percentile(l, 50):5.1f} p90 {np.percentile(l, 90):5.1f} p99 {np.percentile(l, 99):5.1f} paper rgb {c.round(0)} at points {np.round(e)}"
for i in (0, 1): print(n[i], "today    ", stat(O[i]))
for sat, ex, vig in ((1., .92, .24), (1.5, 1.12, .36), (1.5, 1.2, .36), (1.6, 1.25, .38), (1.7, 1.3, .40)):
    for i in (0, 1):
        a = H[i]; L = (a @ Y)[..., None]; b = np.maximum(L + (a - L) * sat, 0); r = tone.apply(finish(b, n[i], exposure=ex, glow=.14, vig=vig, grain=.010), T); print(n[i], sat, ex, vig, stat(r))
        cv2.imwrite(G + f"st/cal_{sat}_{ex}_{n[i]}.png", r[..., ::-1])
for i in (0, 1): cv2.imwrite(G + f"st/cal_today_{n[i]}.png", O[i][..., ::-1])
