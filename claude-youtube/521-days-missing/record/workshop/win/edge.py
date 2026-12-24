import sys, cv2, numpy as np
sys.path.insert(0, "gfx3")
import shots_windows as M
rd = lambda n: cv2.imread(str(M.TOWN / n))[..., ::-1]; w, h = 960, 540
house = M.unprint(rd("color_year_dec_graded.png"), w, h).astype(np.float32); pic = rd("color_year_dec_window_graded.png"); light = M.unprint(pic, w, h).astype(np.float32)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
v, u = np.mgrid[0:h, 0:w].astype(np.float32); X = (u + .5) / w * 2 - 1; Z = 1 - (v + .5) / h * 2; xw = X * 960 / 303; zw = Z * 540 / 303 - .043; z = zw.copy()
bend = lambda z: np.maximum(sm(2.15, 2.85, np.abs(xw)), 1 - sm(-1.25, -.75, z)) * (-.60 + (.60 + .75 - .35 * sm(-1.5, 1.5, xw)) * np.clip((z + 1.3) / 2.2, 0, 1))
for _ in range(30): z = z * .5 + (zw - bend(z)) * .5
print("inverse error", float(np.abs(z + bend(z) - zw).max()))
mx = ((xw - 1.503) / (960 / 76.5) + 1) / 2 * w - .5; my = (1 - (z + .063) / (540 / 80)) / 2 * h - .5; far_ = cv2.remap(house, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)
enc = lambda a: 255 * np.clip(a, 0, 1) ** (1 / 2.2)
def show(near, name):
    d = enc(far_) - enc(near)
    for k, s in (("left", np.s_[90:500, 8:16]), ("right", np.s_[90:500, -16:-8]), ("bottom", np.s_[-12:-6, 40:920])):
        b = d[s].reshape(-1, 3) if k == "bottom" else d[s].mean(1); q = [b[i::1][j * len(b) // 6:(j + 1) * len(b) // 6].mean(0).round(1).tolist() for i, j in ((0, j) for j in range(6))]; print(name, k, q)
near, _ = M.close_up(pic, light, house); show(near, "now "); cv2.imwrite(S if (S := sys.argv[1]) else "", np.vstack([np.hstack([enc(far_), enc(near)])])[..., ::-1])
