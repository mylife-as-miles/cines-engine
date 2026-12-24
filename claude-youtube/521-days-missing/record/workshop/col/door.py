"""The door of light at the end of the freighter's passage: even fog instead of a grained panel, and an edge that glows. Works on the ungraded picture."""
import cv2, numpy as np
p = "out/stages/lantern/color_corridor.png"; keep = "out/stages/lantern/.corridor.untouched.png"
a = cv2.imread(keep).astype(np.float32) / 255; h, w = a.shape[:2]; L = a ** 2.2; g = lambda q, s: cv2.GaussianBlur(q, (0, 0), s)
y = L @ np.float32([.0722, .7152, .2126]); row = y[500:600, 990:1200].mean(0); col = y[430:680, 1060:1130].mean(1)
x0 = 990 + int(np.argmax(np.diff(row))); x1 = 990 + int(np.argmin(np.diff(row))); y0 = 430 + int(np.argmax(np.diff(col))); y1 = 430 + int(np.argmin(np.diff(col))); print("door", x0, x1, y0, y1)
m = np.zeros((h, w), np.float32); m[y0 + 1:y1 + 1, x0 + 1:x1 + 1] = 1
inside = np.dstack([g(L[..., c] * m, 22) for c in range(3)]) / (g(m, 22)[..., None] + 1e-4)
v = np.clip((np.arange(h) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]; inside = inside * (1.14 - .34 * v)
s = np.clip(g(m, 2.0), 0, 1)[..., None]; out = L * (1 - s) + inside * s
halo = np.dstack([.7 * g(inside[..., c] * m, 14) + .8 * g(inside[..., c] * m, 48) for c in range(3)]); out = out + .24 * halo * (1 - s)
r = np.clip(out, 0, 1) ** (1 / 2.2) * 255 + (np.random.default_rng(3).random((h, w, 1)) - .5); cv2.imwrite(p, np.clip(r, 0, 255).astype(np.uint8))
