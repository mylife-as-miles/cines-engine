"""find exposure / vignette / saturation of the end of 04-09 so that the common tone gives today's filmed picture"""
import sys, json; sys.path[:0] = ["gfx3", "tools", "$WORK/agents/graphics"]
import cv2, numpy as np, tone, fr
from gl import finish
G = "$WORK/agents/graphics/"
T = json.load(open("design/edit/tones.json"))["v2-04-08"]; n = [62, 105]; H = np.load(G + "st/hdr_end.npy"); W, V = 480, 270
O = [cv2.resize(fr.frames("out/film/shots/v2-04-09.mp4", i)[0], (W, V), interpolation=cv2.INTER_AREA).astype(np.float32) for i in n]
h = [cv2.resize(a.astype(np.float32), (W, V), interpolation=cv2.INTER_AREA) for a in H]; Y = np.array([.2126, .7152, .0722], np.float32); B = lambda a: cv2.GaussianBlur(a, (0, 0), 5)
R = []
for sat in (1.4, 1.7, 2.0):
    for ex in (.95, 1.05, 1.15, 1.25):
        for vig in (.36, .46, .56, .66):
            d = 0
            for i in (0, 1):
                L = (h[i] @ Y)[..., None]; r = tone.apply(finish(np.maximum(L + (h[i] - L) * sat, 0), n[i], exposure=ex, glow=.14, vig=vig, grain=0.), T).astype(np.float32); d += np.sqrt(((B(r) - B(O[i])) ** 2).mean())
            R.append((d / 2, sat, ex, vig))
for r in sorted(R)[:8]: print([round(float(x), 2) for x in r])
