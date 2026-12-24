"""The table picture before the phone lights up: the orange glow taken off the wood by solving, per pixel, room light and glow apart (blue hardly knows the glow)."""
import cv2, numpy as np, re, subprocess
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; P = R + "out/stages/gamer_room/"
im = cv2.imread(P + "color_table.png")[..., ::-1].astype(np.float32) / 255; L = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4); H, W = L.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = 1398, 856; d = np.hypot((xx - cx) / 1.0, (yy - cy) * 1.7)
ring = (d > 330) & (d < 430) & (xx > 1000) & (xx < 1800) & (yy > 640); base = np.median(L[ring], 0); print("wood", base.round(4), "sRGB px", int(ring.sum()))
lo = np.stack([cv2.GaussianBlur(L[..., c], (0, 0), 1.2) for c in range(3)], -1); sig = np.array([1.0, .30, .03], np.float32)
k = (L[..., 2] - .1 * L[..., 1]) / (base[2] - .1 * base[1]); g = (lo[..., 1] - base[1] * (lo[..., 2] - .1 * lo[..., 1]) / (base[2] - .1 * base[1])) / .30
near = np.clip((400 - d) / 90, 0, 1); near = near * near * (3 - 2 * near); w = np.clip((g - .003) / .012, 0, 1); w = cv2.GaussianBlur(w * w * (3 - 2 * w), (0, 0), 2.0) * near
k = np.clip(k, 0, 2.2); new = base[None, None] * k[..., None]; out = L * (1 - w[..., None]) + np.minimum(new, L) * w[..., None]
gr = (lo[..., 0] - base[0] * np.clip(k, 0, 1.4)); hot = np.clip((np.maximum(g, gr) - .10) / .10, 0, 1) * near; hot = cv2.dilate(hot, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
dark = ((L[..., 1] < .024) & (d < 260)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(dark); phone = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
phone = cv2.morphologyEx(phone, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); far = cv2.distanceTransform(1 - phone, cv2.DIST_L2, 5); print("phone px", int(phone.sum()))
side = (phone > 0) & (L[..., 0] > L[..., 2] * 1.6); out[side] = np.array([.0052, .0060, .0085]) * (.6 + .4 * np.clip(L[..., 1:2][side] / .012, 0, 1.5))
hot = cv2.GaussianBlur(hot, (0, 0), 3) * (1 - phone); clean = np.where((yy < 846 + (xx - 1398) * .35)[..., None], np.roll(out, 112, 0), np.roll(out, -112, 0)); q = hot[..., None]; out = out * (1 - q) + clean * q
out *= (1 - .55 * np.exp(-far / 6.5) * (1 - phone))[..., None]
o = np.where(out <= .0031308, out * 12.92, 1.055 * np.maximum(out, 1e-9) ** (1 / 2.4) - .055); cv2.imwrite(P + "color_table_dark.png", (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1])
G = "".join(re.findall(r'"([^"]*)"', re.search(r"^GRADE = \((.*?)\)\n", open(R + "scenes/shoot.py").read(), re.S | re.M).group(1)))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", P + "color_table_dark.png", "-vf", G, P + "color_table_dark_graded.png"], check=True)
a = cv2.imread(P + "color_table_dark_graded.png")[620:1060, 980:1800]; b = cv2.imread(P + "color_table_graded.png")[620:1060, 980:1800]; cv2.imwrite("$WORK/col/td.jpg", np.vstack([b, a]), [1, 92])
