"""dive_end.py N0 B0 N1 [look]: the end of v2-04-09 out of the old clip, whose camera is the same from frame 23 on. The old frames are handed over so that they look in the film
as they do today, now under the tone both shots share (v2-04-08's); the piece starts at N0 with new frames, from B0 to N1 the old ones are
blended in, from N1 on they are alone. Writes parts/v2-04-09/<N0>.mp4 (N0..105); the new frames of that piece are kept as new_<N0>.mp4."""
import subprocess, sys, json; from pathlib import Path
import cv2, numpy as np
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); G = Path(__file__).parent; sys.path.insert(0, str(R / "tools")); import tone
N0, B0, N1 = map(int, sys.argv[1:4]); src = G / f"parts/v2-04-09/new_{N0:04d}.mp4"; raw = G / f"parts/v2-04-09/{N0:04d}.mp4"
if not src.exists() and "try" not in sys.argv: raw.rename(src)
T = tone.table(); B = T["v2-04-08"]; A = json.loads((G / "old/tone_v2-04-09.json").read_text())
def frames(v, a, b):
    p = subprocess.run(["ffmpeg", "-v", "error", "-threads", "2", "-ss", f"{max(0, a / 24 - .001):.4f}", "-i", str(v), "-frames:v", str(b - a), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 1080, 1920, 3)
from numba import njit, prange
@njit(parallel=True, fastmath=True)
def _to(img, lin, kA, kB, sA, gA, sB, gB, keepA, keepB, res):
    """What to hand over so that tone B makes of it what tone A makes of img: tools/tone.py forwards with A, then backwards with B."""
    def sig(r, g, b):
        mx, mn = max(r, max(g, b)), min(r, min(g, b))
        if mx <= 1e-5 or r < g or g < b: return 0.0
        d = (mx - mn) / mx; hue = (g - b) / (mx - mn + 1e-6); return min(1.0, max(0.0, (d - 0.72) / 0.2)) * min(1.0, max(0.0, (0.62 - hue) / 0.22)) * min(1.0, max(0.0, (hue - 0.03) / 0.08))
    for y in prange(img.shape[0]):
        for x in range(img.shape[1]):
            r, g, b = lin[img[y, x, 0]], lin[img[y, x, 1]], lin[img[y, x, 2]]; m = sig(r, g, b); l = 0.2126 * r + 0.7152 * g + 0.0722 * b; s = sA + (keepA - sA) * m
            r, g, b = l + (r - l) * s, l + (g - l) * s, l + (b - l) * s; l1 = max(1e-6, l * kA[y, x]); L = l1 ** gA; q = L / max(l, 1e-9)          # tone A: light L, its colour as shares of l
            z = max(1e-7, L ** (1 / gB)) / kB[y, x]; a = z / max(l, 1e-9)                                                                     # the light to hand over
            for _ in range(3):
                s = sB + (keepB - sB) * m; R, H, B = max(0.0, z + (r * a - z) / s), max(0.0, z + (g * a - z) / s), max(0.0, z + (b * a - z) / s); m = sig(R, H, B)
            res[y, x, 0], res[y, x, 1], res[y, x, 2] = 255 * min(1.0, R) ** (1 / 2.2), 255 * min(1.0, H) ** (1 / 2.2), 255 * min(1.0, B) ** (1 / 2.2)
KA, KB = tone._gain(A, 0., 1920, 1080), tone._gain(B, 0., 1920, 1080); assert not {"tint", "sig", "floor", "fade", "steady"} & (set(A) | set(B))
def to(im):
    z = np.empty(im.shape, np.float32); _to(im, tone._LIN, KA, KB, A["sat"], A["gamma"], B["sat"], B["gamma"], A.get("keep", A["sat"]), B.get("keep", B["sat"]), z); return z
if "try" in sys.argv:
    import time
    for n in (30, 62, 104):
        o = frames(G / "old/v2-04-09.mp4", n, n + 1)[0]; to(o); t0 = time.time(); z = np.clip(to(o) + .5, 0, 255).astype(np.uint8); t1 = time.time(); a, b = tone.apply(o, A, 1.).astype(float), tone.apply(z, B, 1.).astype(float)
        print(n, f"{t1 - t0:.2f} s; handed over against today's film: mean {np.round((b - a).mean((0, 1)), 2)} rms {np.sqrt(((a - b) ** 2).mean()):.2f}, 99.9 % within {np.percentile(np.abs(a - b), 99.9):.0f}; at the top {(z == 255).mean() * 100:.2f} %")
    sys.exit()
new = {N0 + i: f for i, f in enumerate(frames(src, 0, N1 - N0))}
print("new frames from", min(new), "to", max(new)); assert set(range(N0, N1)) <= set(new)
old = frames(G / "old/v2-04-09.mp4", N0, 106); print("old frames", len(old)); assert len(old) == 106 - N0
if "look" in sys.argv:                                                     # only the frames of the blend, old | new, as the film shows them
    rows = []
    for n in range(B0 - 1, N1): z = np.clip(to(old[n - N0]) + .5, 0, 255).astype(np.uint8); a, b, c = tone.apply(old[n - N0], A, 1.), tone.apply(z, B, 1.), tone.apply(new[n], B, 1.); print(n, "handed over against today's film: rms", round(float(np.sqrt(((a.astype(float) - b) ** 2).mean())), 2), "| new against old, blurred: rms", round(float(np.sqrt(((cv2.GaussianBlur(a, (0, 0), 6).astype(float) - cv2.GaussianBlur(c, (0, 0), 6)) ** 2).mean())), 2), "mean", a.mean((0, 1)).round(1), c.mean((0, 1)).round(1), flush=True); rows.append(np.hstack([cv2.resize(q, (790, 444), interpolation=cv2.INTER_AREA) for q in (b, c)]))
    cv2.imwrite(str(G / "st/dive_end.jpg"), np.vstack(rows)[..., ::-1], [1, 92]); sys.exit()
out = G / "parts/v2-04-09" / f"{N0:04d}.mp4"; tmp = out.with_name(f".{N0:04d}.mp4")
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(tmp)], stdin=subprocess.PIPE)
for n in range(N0, 106):
    u = min(1., max(0., (n - B0 + 1) / (N1 - B0 + 1))); k = u * u * (3 - 2 * u); z = to(old[n - N0]) if k > 0 else 0.
    if n < N1: z = new[n] * (1 - k) + z * k
    ff.stdin.write(np.clip(z + .5, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); assert ff.wait() == 0; tmp.rename(out); print("written", out)
