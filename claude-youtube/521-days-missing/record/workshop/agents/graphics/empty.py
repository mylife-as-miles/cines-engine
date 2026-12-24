import cv2, numpy as np
def empty(ph):
    """The print's picture (672 x 540, light) without anybody in it: the wall and the shaft of light go on down to the floor, the floor is whole, no shadow of a person lies on it.
    Painted, not found: a filled hole would leave a shape that could be read as somebody."""
    h, w = ph.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
    poly = lambda q, s: B(cv2.fillPoly(np.zeros((h, w), np.float32), [np.array(q, np.int32)], 1., cv2.LINE_AA), s)[..., None]
    y0 = 276.; d = np.maximum(yy - y0, 0); go = lambda dy: xx + .33 * (np.minimum(d, 60) + dy) + .13 * np.maximum(d - 60, 0)      # up along the light, to the clean rows over the place where she sits
    src = np.mean([cv2.remap(ph, go(dy), np.full_like(xx, y0 - dy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for dy in range(0, 40, 4)], 0)
    g = np.array([ph[y, 352:398].mean(0) / np.maximum(src[y, 352:398].mean(0), 1e-4) for y in range(h)], np.float32); g = B(g, 9)[:, None]; g[405:] = g[404]; src = src * np.clip(g, .4, 1.4)
    out = ph + (src - ph) * poly([(182, 420), (182, 300), (214, 286), (280, 286), (306, 338), (330, 366), (356, 384), (372, 420)], 5.)
    # the floor: what lies round the hole flows into it; the patch of light comes back on top
    s = 4; sm = cv2.resize(out, (w // s, h // s), interpolation=cv2.INTER_AREA); m = cv2.fillPoly(np.zeros(sm.shape[:2], np.uint8), [np.array([(70, 404), (420, 404), (424, 500), (300, 522), (70, 530)], np.int32) // s], 1).astype(bool); f = sm.copy(); f[m] = np.median(sm[~m & (np.mgrid[0:h // s, 0:w // s][0] > 404 // s)], 0)
    for _ in range(1500): n = (np.roll(f, 1, 0) + np.roll(f, -1, 0) + np.roll(f, 1, 1) + np.roll(f, -1, 1)) / 4; f[m] = n[m]
    f = cv2.resize(f, (w, h), interpolation=cv2.INTER_CUBIC); fl = poly([(76, 408), (376, 408), (392, 444), (330, 452), (276, 500), (240, 524), (76, 524)], 7.); out = out + (f - out) * fl
    lit = ph[462:478, 340:392].reshape(-1, 3).mean(0); out = out + (lit * .96 - out) * poly([(286, 457), (402, 450), (398, 480), (278, 489)], 2.2) * (1 - poly([(330, 452), (410, 440), (406, 492), (300, 496)], 3.))
    glow = np.exp(-((xx - 322) / 74) ** 2 - ((yy - 440) / 17) ** 2)[..., None] * np.array([.075, .030, .012], np.float32); return np.maximum(out + glow * fl, 0)
