"""A small made-up room (floor, wall, a ball and a post, all known exactly) through tools/dolly.py: is the second camera right?"""
import sys, time, numpy as np, cv2
try: open("/proc/self/autogroup", "w").write("-3")
except OSError: pass
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools"); import dolly
W, H, SS = 960, 540, 2; f = 30 / 36 * W
def scene(w, h, f, R=np.eye(3), T=np.zeros(3)):
    y, x = np.mgrid[0:h, 0:w].astype(np.float64); d = np.stack([(x + .5 - w / 2) / f, (y + .5 - h / 2) / f, np.ones_like(x)], -1) @ R     # rows: R^T applied
    best = np.full((h, w), np.inf); col = np.zeros((h, w, 3)); o = T
    def put(t, c, m): nonlocal best, col; k = m & (t > 0.05) & (t < best); best = np.where(k, t, best); col = np.where(k[..., None], c, col)
    with np.errstate(all="ignore"):
        t = (1.0 - o[1]) / d[..., 1]; p = o + d * t[..., None]; c = ((np.floor(p[..., 0] * 2) + np.floor(p[..., 2] * 2)) % 2)[..., None] * [60, 70, 80] + [60, 90, 110]; put(t, c, d[..., 1] > 0)
        t = (7.0 - o[2]) / d[..., 2]; p = o + d * t[..., None]; s = (np.sin(p[..., 0] * 9) * np.sin(p[..., 1] * 9))[..., None]; put(t, 110 + 60 * s * [1, .6, .3], d[..., 2] > 0)
        for cc, r, base in (((-.4, .4, 4.), .6, (60, 60, 200)), ((1.4, .6, 5.), .4, (60, 200, 90))):
            q = o - np.array(cc); a = (d * d).sum(-1); b = (d * q).sum(-1); D = b * b - a * ((q * q).sum() - r * r); t = (-b - np.sqrt(D)) / a; p = o + d * t[..., None]; n = (p - cc) / r; put(t, np.array(base) * (.35 + .65 * np.clip(-n[..., 1:2] * .7 - n[..., 2:3] * .5, 0, 1)), D > 0)
        q = np.array([o[0] - 1.1, o[2] - 2.5]); dx = d[..., [0, 2]]; a = (dx * dx).sum(-1); b = (dx * q).sum(-1); D = b * b - a * ((q * q).sum() - .06 ** 2); t = (-b - np.sqrt(D)) / a; p = o + d * t[..., None]; put(t, np.array([170, 150, 60]) * (.6 + .4 * np.sin(p[..., 1:2] * 20)), D > 0)
    return best * d[..., 2] if False else best, col       # t is measured along z because d has z = 1 only for R = 1
z, _ = scene(W * SS, H * SS, f * SS); _, c4 = scene(W * 4, H * 4, f * 4)
rgb = cv2.resize(c4.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8)
mv = dict(arc=6, dolly=8, hold=[(-.4 * f / 4 + W / 2) / W, (.4 * f / 4 + H / 2) / H]); t = time.time()
D = dolly.Dolly(rgb, z.astype(np.float32), dict(lens_mm=30, sensor_mm=36), mv); print("ready", round(time.time() - t, 2), D.info, "zoom", round(D.zoom, 3))
o = [rgb]
for u in (0.0, 0.5, 1.0):
    t = time.time(); a = D.frame(u); dt = time.time() - t
    R, T, l = D.pose(u); ff = f * l * D.zoom; _, c = scene(W * 4, H * 4, ff * 4, R, T); true = cv2.resize(c.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA).clip(0, 255).astype(np.uint8)
    e = np.abs(a.astype(int) - true).max(2); print(f"u={u} {dt:.2f}s mean error {e.mean():.2f}  over 40: {100 * (e > 40).mean():.2f} %"); o += [a, np.repeat(np.clip(e * 3, 0, 255).astype(np.uint8)[..., None], 3, 2)]
o.append(o[0] * 0); cv2.imwrite(S := "$WORK/col/dtest.jpg", np.vstack([np.hstack(o[i:i + 2]) for i in range(1, 7, 2)]), [1, 92])
k = np.zeros((90, 160, 1), np.float32); k[:, :80] = 1.0; m = D.map(1.0, k); print("map", m.shape, round(float(m[270, 100, 0]), 2), round(float(m[270, 860, 0]), 2))
