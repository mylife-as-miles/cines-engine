"""the finishing filter on our own pixel format: grey ramp and colour patches in 4:2:0 limited range, read back as numbers"""
import sys, subprocess, numpy as np
sys.path.insert(0, "tools"); import finish_lut as F
W, H = 1920, 1080
def run(yuv, vf=F.FILTER):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", "24", "-color_range", "tv", "-colorspace", "bt709", "-i", "-", "-vf", vf, "-f", "rawvideo", "-"], input=yuv, capture_output=True)
    if r.stderr: print(r.stderr.decode()[:400])
    return np.frombuffer(r.stdout, np.uint8)
lev = (np.arange(W) * 256 // W).astype(np.uint8); Y = np.tile(lev, (H, 1)); C = np.full((H // 2, W // 2), 128, np.uint8)
o = run(np.concatenate([Y.ravel(), C.ravel(), C.ravel()]).tobytes()); y = o[:W * H].reshape(H, W); u = o[W * H:W * H * 5 // 4]; v = o[W * H * 5 // 4:]
print("chroma of grey stays 128:", u.min(), u.max(), v.min(), v.max())
bad = 0
for l in range(16, 236):
    want = 16 + 219 * float(F.lift([(l - 16) / 219] * 3)[0]); got = y[:, lev == l][:, 1:-1].mean(); bad = max(bad, abs(got - want))
    if l in (16, 20, 40, 60, 76, 90, 110, 136, 150, 170, 188, 210, 235): print(f"Y {l}: {got:.2f} wanted {want:.2f}")
print("largest miss on grey %.2f levels" % bad, "| below 16:", y[:, lev == 5].mean(), "above 235:", y[:, lev == 250].mean())
i = run(np.concatenate([Y.ravel(), C.ravel(), C.ravel()]).tobytes(), F.FILTER.replace(F.FILTER.split(",")[2] + ",", ""))          # the same without the table: is the round trip clean?
print("round trip without the table, largest change:", int(np.abs(i[:W * H].astype(int) - np.clip(Y.ravel(), 16, 235)).max()))
# colours: patches of 80 x 80, coded by the plain BT.709 formula
P = [(236, 110, 20), (255, 148, 52), (170, 80, 20), (200, 155, 130), (160, 112, 90), (250, 215, 170), (170, 205, 215), (12, 30, 80), (120, 140, 170), (30, 90, 70), (180, 40, 60), (90, 60, 200)]
Y = np.zeros((H, W), np.uint8); U = np.full((H // 2, W // 2), 128, np.uint8); V = U.copy()
for k, c in enumerate(P):
    r, g, b = np.float64(c) / 255; l = .2126 * r + .7152 * g + .0722 * b
    Y[:80, k * 80:k * 80 + 80] = round(16 + 219 * l); U[:40, k * 40:k * 40 + 40] = round(128 + 224 * (b - l) / 1.8556); V[:40, k * 40:k * 40 + 40] = round(128 + 224 * (r - l) / 1.5748)
o = run(np.concatenate([Y.ravel(), U.ravel(), V.ravel()]).tobytes()); y, u, v = o[:W * H].reshape(H, W), o[W * H:W * H * 5 // 4].reshape(H // 2, -1), o[W * H * 5 // 4:].reshape(H // 2, -1)
def dec(y, u, v): l, b, r = (y - 16) / 219, (u - 128) / 224 * 1.8556, (v - 128) / 224 * 1.5748; r += l; b += l; return np.array([r, (l - .2126 * r - .0722 * b) / .7152, b]) * 255
for k, c in enumerate(P):
    s = (slice(20, 60), slice(k * 80 + 20, k * 80 + 60)); q = (slice(10, 30), slice(k * 40 + 10, k * 40 + 30)); src = dec(float(Y[30, k * 80 + 30]), float(U[15, k * 40 + 15]), float(V[15, k * 40 + 15]))
    got = dec(y[s].mean(), u[q].mean(), v[q].mean()); want = F.lift(np.clip(src, 0, 255) / 255) * 255
    print(c, "->", got.round(0), "wanted", want.round(0), "miss %.1f" % np.abs(got - want).max())
