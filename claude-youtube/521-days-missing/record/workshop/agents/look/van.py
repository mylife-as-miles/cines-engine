"""08-08: the stopped van in dark grey, the headlight on it down to a third; the same van and road light in all three light states"""
import cv2, numpy as np
Q = "$WORK/agents/look/t/"; H, W = 1080, 1920; D = "out/stages/desert_road/color_late_stop"
load = lambda p: (cv2.imread(p).astype(np.float32) / 255) ** 2.2; w3 = np.float32([.0722, .7152, .2126]); blur = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
P = lambda pts: np.float32(pts) / 5 + np.float32([1180, 335])
def poly(pts, soft):
    k = np.zeros((H, W), np.uint8); cv2.fillPoly(k, [np.int32(np.round(P(pts) * 16))], 255, cv2.LINE_AA, 4); return blur(k.astype(np.float32) / 255, soft)
z = np.load("out/stages/desert_road/late_stop.depth.npz")["w"].astype(np.float32); inside = ((z > .0235) & (z < .0336)).astype(np.uint8)
body = np.zeros((2160, 3840), np.uint8); cv2.fillPoly(body, [np.int32(P([(90, 50), (1112, 50), (1112, 420), (1000, 640), (830, 650), (470, 638), (400, 634), (250, 606), (165, 602), (146, 530), (108, 480), (100, 330)]) * 2)], 1)
m = cv2.dilate(inside * body, np.ones((5, 5), np.uint8)); m[(z > .0338)] = 0; m = cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); m = np.clip(blur(m, .7) * 1.25, 0, 1)
a = load(D + ".png"); L = a @ w3
rear = poly([(531, 78), (1075, 84), (1112, 300), (1112, 420), (980, 420), (830, 530), (500, 530), (512, 400), (522, 250)], .7); under = poly([(470, 531), (840, 531), (840, 655), (455, 640)], .8)
tyre = np.clip(sum(poly([(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.linspace(0, 6.28, 40)], .8) for cx, cy, rx, ry in ((186, 500, 48, 108), (440, 520, 52, 122), (232, 556, 40, 60))), 0, 1)
k = .27 * (1 - rear) + .135 * rear; k = k * (1 - under) + .035 * under; k = k * (1 - tyre) + .06 * tyre
own = .22 * (1 - rear) + .03 * rear; g = (L[..., None] * (1 - own[..., None]) + a * own[..., None]) * np.float32([.90, .74, .80]); new = g * k[..., None]
red = np.clip((a[..., 2] / np.maximum(a[..., 1], 1e-3) - 1.7) * 2.2, 0, 1) * rear * (L > .12); red = blur(red, .6); new = new * (1 - red[..., None]) + np.float32([.012, .014, .26]) * (.45 + .75 * np.clip(L, 0, .7))[..., None] * red[..., None]
plate = poly([(771, 383), (868, 385), (868, 438), (771, 436)], .5); new = new * (1 - plate[..., None]) + (L * .24)[..., None] * plate[..., None]
rest = a * (1 - m[..., None]) + new * m[..., None]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); road = np.clip((xx - 960) / 60, 0, 1) * np.clip((1385 - xx) / 14, 0, 1) * np.clip((yy - 408) / 10, 0, 1) * np.clip((492 - yy) / 12, 0, 1) * (1 - m); car = cv2.resize(((z > .0338) & (np.mgrid[0:2160, 0:3840][0] < 2 * (.30 * (np.mgrid[0:2160, 0:3840][1] / 2 - 1340) + 455))).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
lim = .014; r = np.where(L > lim, (lim + (L - lim) * .2) / np.maximum(L, 1e-4), 1.); r = 1 - (1 - r) * road * (1 - np.clip(car * 1.2, 0, 1))
halo = 1 - .35 * np.clip(blur(m, 16) * 1.3, 0, 1) * (1 - m) * (1 - np.clip(car * 1.2, 0, 1)) * (yy < 440)       # the glow round the bright van goes with it
cz = ((z > .0338) & (np.mgrid[0:2160, 0:3840][1] > 2 * 1340) & (np.mgrid[0:2160, 0:3840][1] < 2 * 1412) & (np.mgrid[0:2160, 0:3840][0] < 2 * 455)).astype(np.uint8)
band = cv2.dilate(inside * body, np.ones((13, 13), np.uint8)) * cz; core = cv2.resize((cz * (1 - band)).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); band = np.clip(blur(cv2.resize(band.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA), .5) * 1.15, 0, 1)[..., None]
def rim(x):                                                       # the car's edge pixels still held the old bright van: they take the car's own colour next to them
    c = blur(x * core[..., None], 3.2) / np.maximum(blur(core, 3.2), 1e-3)[..., None]; return x * (1 - .9 * band) + c * .9 * band
for s in ("", "_red", "_blue"):
    x = load(D + s + ".png"); x = x * (1 - m[..., None]) * (r * halo)[..., None] + new * m[..., None] if s else a * (1 - m[..., None]) * (r * halo)[..., None] + new * m[..., None]
    x = rim(x); im = (np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8); cv2.imwrite(f"{D}_dark{s}.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 4])
    if not s: A = im
    if s: print(s, "van differs from the rest state by at most", int(np.abs(im.astype(int) - A)[m > .995].max()), "levels")
c = [cv2.resize(cv2.imread(f"{D}_dark{s}.png")[335:480, 1180:1420], None, fx=5, fy=5, interpolation=cv2.INTER_CUBIC) for s in ("",)][0]; cv2.imwrite(Q + "l2.jpg", c, [1, 92])
