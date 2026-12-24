"""08-06: the shadow on the curtain is made soft and light, in a copy"""
import cv2, numpy as np
Q = "$WORK/agents/look/t/"; a = (cv2.imread("out/stages/safe_room/color_night.png").astype(np.float32) / 255) ** 2.2; H, W = a.shape[:2]; blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); f = 1.5
k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.int32(np.float32([(304, 207), (678, 198), (680, 552), (560, 552), (410, 546), (302, 520)]) * f)], 255); m = blur(k.astype(np.float32) / 255, 1.2)
L = a @ np.float32([.0722, .7152, .2126]); y0, y1 = int(235 * f), int(335 * f); ref = L[y0:y1].mean(0); c0, c1 = int(532 * f), int(572 * f); g = (L[:, c0:c1] / ref[None, c0:c1]).mean(1); g = blur(g[:, None], 12)[:, 0]
fall = np.interp(np.arange(H), [y0, y1, 430 * f, 552 * f], [1, 1, .93, .80]); s = np.clip(blur(L, 3) / np.maximum(blur(np.outer(fall, ref), 3), 1e-5), .05, 1.0)
gain = np.clip(s, .12, 1) ** -.93; gain[: int(300 * f)] = 1; gain = blur(gain, 7) * m + (1 - m); x = a * gain[..., None]
cv2.imwrite("out/stages/safe_room/color_night_care.png", (np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5 + (np.random.default_rng(2).random((H, W, 1)) - .5) * .9).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 4]); print("shadow lifted up to x%.1f" % gain.max(), "column trend", [round(float(v), 2) for v in g[::120]])
