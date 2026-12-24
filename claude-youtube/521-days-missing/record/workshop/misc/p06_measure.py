# Margins of "15" and "Utah" on 06-06 stills (px at 1920x1080), found from the dark glyph pixels in the words' projected boxes
import math, sys
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/gfx3")
import cv2, numpy as np
from gl import Camera, Track, FPS
dur = 137 / FPS
logd = Track((0, math.log(905.)), (1.55, math.log(883.)), (3.4, math.log(876.)), (dur, math.log(872.5)))
at = Track((0, (448., -128., 0)), (3.0, (436., -135.4, 0)), (dur, (434., -142., 0)))
O = "$WORK/p06/"
def box(cam, x0, x1):
    P = [cam.ndc((x, -y, 0.), 16 / 9)[0] for x in (x0, x1) for y in (140., 198.)]
    X = [(n[0] + 1) / 2 * 1920 for n in P]; Y = [(1 - n[1]) / 2 * 1080 for n in P]
    return int(min(X)) - 40, int(max(X)) + 40, int(min(Y)) - 8, int(max(Y)) + 8
def px(cam, x, y):
    n = cam.ndc((x, -y, 0.), 16 / 9)[0]; return (n[0] + 1) / 2 * 1920, (1 - n[1]) / 2 * 1080
def extent(Lm, cam, x0, x1, side):
    poly = np.array([px(cam, x0 - 25, 138.), px(cam, x1 + 25, 138.), px(cam, x1 + 25, 199.), px(cam, x0 - 25, 199.)], np.int32)
    m = np.zeros(Lm.shape, np.uint8); cv2.fillPoly(m, [poly], 1); v = Lm[m > 0]; dark = (Lm < .55 * np.percentile(v, 90)) & (m > 0)
    cols = np.where(dark.any(0))[0]; return (cols.min() if side < 0 else 1919 - cols.max()) if len(cols) else None
crops = []
for t in map(float, sys.argv[1].split(",")):
    im = cv2.imread(O + f"new_{t:.2f}.png"); Lm = im.astype(float) @ [.114, .587, .299]; cam = Camera(at(t), math.exp(logd(t)), 7.0, 45.0, 30.0, -2.5)
    print(f"t {t:.2f}  d {math.exp(logd(t)):.0f}  '15' from the left edge {extent(Lm, cam, 52., 106., -1)} px   'Utah' to the right edge {extent(Lm, cam, 736., 834., 1)} px")
    y0 = int(px(cam, 52., 170.)[1]) - 100; y1 = int(px(cam, 834., 170.)[1]) - 100
    crops.append(np.hstack([im[max(y0, 0):max(y0, 0) + 200, 0:360], np.full((200, 8, 3), 255, np.uint8), im[max(y1, 0):max(y1, 0) + 200, 1560:1920]]))
cv2.imwrite(O + "edges.jpg", np.vstack(crops))
