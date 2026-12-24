"""02-07: a clear morning outside the window, in a copy of the plate. The glass is taken as two quads; frame, cord, curtain and plant stay."""
import cv2, numpy as np
Q = "$WORK/agents/look/t/"
a = cv2.imread("out/stages/girl_room/color_doorway_dawn_packed.png").astype(np.float32); H, W = a.shape[:2]; lin = (a / 255) ** 2.2
ox = 1240; quads = [[(236, 41), (672, 14), (656, 153), (228, 149)], [(224, 178), (645, 178), (613, 353), (212, 331)]]
m = np.zeros((H, W), np.float32)
for q in quads:
    k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.int32([[(x + ox) * 16, y * 16] for x, y in q])], 255, cv2.LINE_AA, 4); m = np.maximum(m, k / 255.)
m = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)
y = np.mgrid[0:H, 0:W][0].astype(np.float32); t = np.clip((y - 20) / 180, 0, 1)[..., None] ** 1.3
sky = (np.float32([0.93, 0.80, 0.62]) * (1 - t) + np.float32([0.80, 0.90, 0.98]) * t) * (0.78 + 0.16 * t)   # BGR linear: clear pale blue above, warm white at the horizon
low = np.clip((y - 196) / 12, 0, 1)[..., None]                 # below: the picture's own hills and field, lit
g = lin * np.float32([1.75, 1.75, 1.55]); haze = np.clip(1 - (y - 196) / 75, 0, 1)[..., None] * 0.45; g = g * (1 - haze) + np.float32([0.88, 0.86, 0.80]) * 0.8 * haze
own = lin.mean(-1); own = (own / cv2.GaussianBlur(own, (0, 0), 25))[..., None]                              # small structure of its own (cord, plant) stays
out = lin * (1 - m[..., None]) + (sky * (1 - low) + g * low) * np.clip(own, 0.35, 1.15) * m[..., None]
im = (np.clip(out, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8); cv2.imwrite(Q + "m07.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 3]); cv2.imwrite(Q + "w2.jpg", im[0:560, 1240:1920], [1, 93])
