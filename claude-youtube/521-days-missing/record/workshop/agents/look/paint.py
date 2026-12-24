"""paint.py day|dust|vigil: three retouched copies of finished pictures (the pictures themselves are not touched)"""
import cv2, numpy as np, sys
Q = "$WORK/agents/look/t/"; H, W = 1080, 1920
load = lambda p: (cv2.imread(p).astype(np.float32) / 255) ** 2.2
def save(p, x):
    im = (np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5 + (np.random.default_rng(1).random(x.shape[:2])[..., None] - .5) * .9).clip(0, 255).astype(np.uint8); cv2.imwrite(p, im, [cv2.IMWRITE_PNG_COMPRESSION, 4]); return im
def poly(pts, soft=.8):
    k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.int32(np.round(np.float32(pts) * 16))], 255, cv2.LINE_AA, 4); return cv2.GaussianBlur(k.astype(np.float32) / 255, (0, 0), soft)
sr = lambda r, g, b: (np.float32([b, g, r]) / 255) ** 2.2; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def day():
    a = load("out/stages/girl_room/color_doorway_dawn_packed.png")
    up = poly([(1485.6, 42), (1560, 36.5), (1630, 31), (1720, 25.2), (1915.4, 13.6), (1896, 141.6), (1720, 143.2), (1630, 143.8), (1476, 146.4)]); lo = poly([(1466, 179.6), (1720, 178.8), (1885.4, 179), (1876.2, 243), (1855.2, 351), (1720, 342.4), (1630, 337), (1453.6, 326)])
    t = np.clip((yy - 15) / 175, 0, 1)[..., None]; sky = sr(158, 198, 232) * (1 - t) ** 1.2 + sr(252, 240, 218) * (1 - (1 - t) ** 1.2)
    l = a.mean(-1); far = np.clip((262 - yy) / 40, 0, 1); near = 1 - far; g = a * (far[..., None] * np.float32([1.75, 1.95, 1.75]) + near[..., None] * np.float32([1.25, 2.15, 2.0]))
    hz = np.clip((300 - yy) / 110, 0, 1)[..., None] * .34; g = g * (1 - hz) + sr(236, 232, 224) * hz
    edge = np.interp(xx, [1450, 1500, 1545, 1600, 1660, 1720, 1790, 1830, 1890], [196, 200, 203, 200, 204, 209, 212, 208, 202]); s = np.clip((yy - edge) / 9 + .5, 0, 1); s = (s * s * (3 - 2 * s))[..., None]
    own = np.clip(l / np.maximum(blur(l, 14), 1e-4), .3, 1.1)[..., None]
    cord = np.clip(np.abs(own - 1) * 6 - .35, 0, 1) * ((xx > 1655) & (xx < 1675) & (yy < 72))[..., None]
    up_ = sky * (1 - cord) + a * 1.15 * cord
    band = np.clip(1 - np.abs(yy - np.interp(xx, [1485, 1720, 1915], [46, 30, 19])) / 7, 0, 1)[..., None] * .22; up_ = up_ * (1 - band) + sr(250, 246, 240) * band
    m1, m2 = up[..., None], lo[..., None]; x = a * (1 - m1) + up_ * m1; x = x * (1 - m2) + (sky * (1 - s) + g * s) * m2
    im = save("out/stages/girl_room/color_doorway_dawn_packed_day.png", x); cv2.imwrite(Q + "w2.jpg", im[0:560, 1240:1920], [1, 93])
def dust():
    a = load("out/stages/girl_room/color_console_dawn.png"); o = np.float32([420, 540])
    top = poly([(320, 526), (460, 544), (1607, 721), (1829, 755), (1909, 1060), (1560, 1060), (1460, 1041), (460, 829), (12, 752)], .7)
    foot = poly(np.float32([(326, 94), (344, 89), (624, 135), (636, 142), (632, 154), (560, 318), (548, 327), (212, 268), (200, 258), (208, 244)]) + o, 1.4)
    drag = poly(np.float32([(204, 262), (556, 324), (520, 404), (146, 326)]) + o, 4)
    l = a @ np.float32([.0722, .7152, .2126]); ref = blur(l, 40); dens = np.clip((l / np.maximum(ref, 1e-4) - .62) / .5, 0, 1)
    b, r = a[..., 0], a[..., 2]; blue = np.clip((b / np.maximum(r, 1e-4) - 1.25) * 3, 0, 1); white = np.clip((l / np.maximum(blur(l, 26), 1e-4) - 1.5) * 3, 0, 1) * (xx > 1110)
    keep = np.clip(blur(np.clip(cv2.dilate(blue + white, np.ones((3, 3))), 0, 1), 1.0), 0, 1)
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [2400, 0], [2400, 620], [0, 620]]), np.float32([[326, 519], [1838, 755], [1919, 1062], [29, 783]])); rng = np.random.default_rng(5)
    n = cv2.GaussianBlur(rng.standard_normal((620, 2400)).astype(np.float32), (0, 0), sigmaX=150, sigmaY=1.6); n += 1.4 * cv2.GaussianBlur(rng.standard_normal((620, 2400)).astype(np.float32), (0, 0), sigmaX=320, sigmaY=6); n = cv2.warpPerspective(n / n.std(), M, (W, H), flags=cv2.INTER_LINEAR)
    mot = blur(rng.standard_normal((H, W)).astype(np.float32), 34); mot /= mot.std(); d = top * (1 - foot) * (1 - keep); d *= 1 - drag * (1 - dens)
    rim = np.clip(blur(foot, 9) * 2.2, 0, 1) * (1 - foot) * (1 - drag)
    gain = 1 + d * (.66 + .13 * mot + .30 * rim); g = a.mean(-1, keepdims=True); gray = g * np.float32([1.0, 1.0, 1.04]); x = a * (1 - .34 * d[..., None]) + gray * .34 * d[..., None]
    x = x * gain[..., None] * (1 + .018 * n * d)[..., None]
    wood = (foot + drag * (1 - dens) * (1 - foot)) * (1 - keep); x = x * (1 + wood[..., None] * np.float32([.12, .22, .34]))
    im = save("out/stages/girl_room/color_console_dawn_dust.png", x); cv2.imwrite(Q + "c2.jpg", im[540:1080, 420:1500], [1, 93])
def vigil():
    im = cv2.imread("out/stages/lake_town/color_vigil_night.png")
    b, g, r = [im[..., k].astype(np.float32) for k in range(3)]; box = (xx > 928) & (xx < 1000) & (yy > 440) & (yy < 500)
    m = (box & (r > g * 1.18) & (r > 74) & (r > b * 1.02)).astype(np.uint8); m = cv2.dilate(m, np.ones((5, 5), np.uint8)); print("ribbon", int(m.sum()), "px")
    c = cv2.inpaint(im, m * 255, 4, cv2.INPAINT_TELEA); c = np.where((blur(m.astype(np.float32), 1.0) > .02)[..., None], c, im)
    z = np.load("out/stages/lake_town/vigil_night.depth.npz"); print({k: (z[k].shape, str(z[k].dtype)) for k in z.files})
    np.save(Q + "v_noribbon.npy", c); cv2.imwrite(Q + "v2.jpg", cv2.resize(c[350:570, 720:1080], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC), [1, 93])
for k in sys.argv[1:]: globals()[k]()
