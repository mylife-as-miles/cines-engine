"""oregon.py still F,F.. | all [A B]: v2-03-04 with OREGON lying on the land in its first second and a half, and the lake without its blot.
Only these two windows of the picture are rendered; they are set into the finished clip with a soft edge, so the rest stays as it is."""
import subprocess, sys, time; from pathlib import Path
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); G = Path(__file__).parent; sys.path.insert(0, str(R / "gfx3")); sys.path.insert(0, str(G))
import cv2, numpy as np, gl, shots_map as M, fr1
FPS, N, SUB = 24, 119, 5; g = gl.GL(1920, 1080); f = M.make("v2-03-04", g, N / FPS); CLIP = str(G / "old/v2-03-04.mp4"); at, eye = M.drove_view(N / FPS); KEEP = 60; SOFT = 34
def box(P, t):
    X = np.c_[P, np.ones(len(P))] @ eye(t)[1].mat(16 / 9).T; X = X[X[:, 3] > 1]; return np.c_[(X[:, 0] / X[:, 3] * .5 + .5) * 1920, (.5 - X[:, 1] / X[:, 3] * .5) * 1080] if len(X) else np.zeros((0, 2))
def windows(n):
    """What has to be new in frame n: the name's place while it is there, the lake once it comes into the picture."""
    t = n / FPS; rel = eye(t)[2]; o = []; ang = np.radians(M.NAME["turn"]); u, v = np.array([np.cos(ang), np.sin(ang)]), np.array([-np.sin(ang), np.cos(ang)]); half = M.NAME["half"]; hy = half * .30 * M.NAME["tall"] / 2
    if t < M.NAME_ENDS + .03: o.append(np.array([(*(M.BEHIND + a * half * u + b * hy * v), z) for a in (-1, -.33, .33, 1) for b in (-1, 1) for z in (0, rel * 2.3)]))
    o.append(np.array([(150 + 78 * np.cos(q), -245 + 78 * np.sin(q), 6.) for q in np.linspace(0, 6.28, 24)])); r = []
    for P in o:
        X = np.vstack([box(P, t + d / FPS) for d in (-.4, 0, .4)])
        if len(X) < 8: continue
        a, b = np.maximum(X.min(0) - 26, 0), np.minimum(X.max(0) + 26, (1920, 1080))
        if b[0] - a[0] > 24 and b[1] - a[1] > 24: r.append([*np.floor(a).astype(int), *np.ceil(b).astype(int)])
    if len(r) == 2 and r[0][1] < r[1][3] and r[1][1] < r[0][3] and r[0][0] < r[1][2] and r[1][0] < r[0][2]: r = [[min(r[0][i], r[1][i]) if i < 2 else max(r[0][i], r[1][i]) for i in range(4)]]
    return r
yy, xx = np.mgrid[:1080, :1920].astype(np.float32)
def new(n, im):
    im = im.astype(np.float32); W = windows(n); far = []
    if not W: return im.astype(np.uint8), W, far
    wide = lambda ws: (max(0, min(w[0] for w in ws) - KEEP), max(0, min(w[1] for w in ws) - KEEP), min(1920, max(w[2] for w in ws) + KEEP), min(1080, max(w[3] for w in ws) + KEEP)); area = lambda r: (r[2] - r[0]) * (r[3] - r[1]) / 1e6
    one = wide(W); each = [wide([w]) for w in W]; rects = each if len(W) > 1 and sum(area(r) + .21 for r in each) < area(one) + .21 else [one]; h = np.zeros((1080, 1920, 3), np.float32)      # (a render costs about 2.3 s and 11 s for each million pixels)
    for X0, Y0, X1, Y1 in rects:
        g.one.scissor = g.acc.scissor = (X0, 1080 - Y1, X1 - X0, Y1 - Y0); r = f(n / FPS, SUB); h[Y0:Y1, X0:X1] = np.nan_to_num(r["hdr"][Y0:Y1, X0:X1])
    q = gl.finish(h + 1e-7, n, **r["finish"]).astype(np.float32)
    for x0, y0, x1, y1 in W:
        d = np.minimum.reduce([np.where(x0 > 0, xx - x0, 1e3), np.where(y0 > 0, yy - y0, 1e3), np.where(x1 < 1920, x1 - xx, 1e3), np.where(y1 < 1080, y1 - yy, 1e3)]); m = np.clip(d / SOFT, 0, 1); m = (m * m * (3 - 2 * m))[..., None]
        ring = (m[..., 0] > .02) & (m[..., 0] < .98); far.append(round(float((cv2.GaussianBlur(q, (0, 0), 4) - cv2.GaussianBlur(im, (0, 0), 4))[ring].mean()), 2)); im = im + (q - im) * m
    return np.clip(im + .5, 0, 255).astype(np.uint8), W, far
if sys.argv[1] == "still":
    import tone; T = tone.table()["v2-03-04"]; o = []
    for n in map(int, sys.argv[2].split(",")):
        t0 = time.time(); im = fr1.one(CLIP, n); q, w, e = new(n, im); print(n, w, "new minus old along the soft edge", e, f"{time.time() - t0:.1f} s", flush=True); o.append(np.hstack([cv2.resize(tone.apply(v, T, n / 118), (790, 444), interpolation=cv2.INTER_AREA) for v in (im, q)]))
    cv2.imwrite(str(G / "st/oregon2.jpg"), np.vstack(o)[..., ::-1], [1, 93])
else:
    A, B = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, N); out = G / "parts/v2-03-04"; out.mkdir(parents=True, exist_ok=True); t0 = time.time(); ff = None
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", CLIP, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    for n in range(B):
        im = np.frombuffer(rd.stdout.read(1920 * 1080 * 3), np.uint8).reshape(1080, 1920, 3)
        if n < A: continue
        if (n - A) % 24 == 0:
            p = out / f"{n:04d}.mp4"; skip = p.exists()
            if not skip: ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "11", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(p.with_name("." + p.name))], stdin=subprocess.PIPE)
        if skip: continue
        q, w, e = new(n, im); ff.stdin.write(q.tobytes()); print(n, w, e, f"{time.time() - t0:.0f} s", flush=True)
        if (n - A) % 24 == 23 or n == B - 1: ff.stdin.close(); assert ff.wait() == 0; p.with_name("." + p.name).rename(p)
