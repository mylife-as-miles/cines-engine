"""case.py still F,F.. | all: v2-03-06 with the phone's coral case. Only the phone's window of the picture is rendered, once bare and once cased, with the same moments and noise as the clip has;
the difference of the two is laid on the clip as it is, so everything but the case stays as it was. Writes parts/v2-03-06/<n>.mp4 in pieces of 19 frames."""
import subprocess, sys, time; from pathlib import Path
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); G = Path(__file__).parent; sys.path.insert(0, str(R / "gfx3")); sys.path.insert(0, str(G))
import cv2, numpy as np, gl, shots_water as W, fr1
FPS, N, SUB = 24, 57, 9; g = gl.GL(1920, 1080); f = W.make("v2-03-06", g, N / FPS); CLIP = str(G / "old/v2-03-06_black.mp4"); win = [None]
B = np.array([(x, y, z) for x in (-.0374, .0374) for y in (-.0758, .0758) for z in (-.0039, .0039)])
def fin(a, x0, y0, k=dict(exposure=1.12, glow=.13), vig=.20):              # gl.finish on a window of the frame, in floats, without the grain (it is the same in both)
    a = gl.bloom(np.maximum(a, 0) * k["exposure"], k["glow"]); h, w = a.shape[:2]; L = a @ np.array([.2126, .7152, .0722], np.float32) + 1e-6; T = L * (1 + L / 9.0) / (1 + L * .82); r = a * (T / L)[..., None]
    pk = r.max(-1, keepdims=True); r = np.where(pk > 1, 1 - (1 - np.minimum(r / pk, 1)) * np.exp(-(pk - 1) * .55), r); r = np.clip(r, 0, 1) ** (1 / 2.2); x = r * r * (3 - 2 * r); r = r + .22 * (x - r); l = r @ np.array([.299, .587, .114], np.float32)
    r += (l[..., None] - .5) * np.array([.022, .0, -.026], np.float32); yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32); d = ((xx / 1920 - .5) ** 2 * 1.1 + (yy / 1080 - .5) ** 2) * 2; return r * (1 - vig * d ** 1.2)[..., None] * 255

def window(t):
    P = []
    for d in (-.2, 0., .2):
        q, Rm = f.phone(t + d / FPS); M = f.view(t + d / FPS).mat(16 / 9); X = np.c_[(Rm @ B.T).T + q, np.ones(8)] @ M.T; X = X[X[:, 3] > .02]
        if len(X): P.append(np.c_[(X[:, 0] / X[:, 3] * .5 + .5) * 1920, (.5 - X[:, 1] / X[:, 3] * .5) * 1080])
    if not P: return None
    P = np.vstack(P); x0, y0 = np.maximum(np.floor(P.min(0) - 14), 0).astype(int); x1, y1 = np.minimum(np.ceil(P.max(0) + 14), (1920, 1080)).astype(int)
    return (x0, y0, x1, y1) if x1 - x0 > 40 and y1 - y0 > 40 else None
def cased(n, im):
    """The clip's frame n with the case on; also the window, and how near the bare render comes to the clip (its own noise apart)."""
    w = window(n / FPS)
    if w is None: return im, None, 0.
    x0, y0, x1, y1 = w; g.one.scissor = g.acc.scissor = (int(x0), int(1080 - y1), int(x1 - x0), int(y1 - y0)); r = []
    for c in (0., 1.): W.CASED = c; r.append(fin(f(n / FPS, SUB)["hdr"][y0:y1, x0:x1], x0, y0))
    was = im[y0:y1, x0:x1].astype(np.float32); d = r[1] - r[0]; a, b = cv2.GaussianBlur(was, (0, 0), 3), cv2.GaussianBlur(r[0].astype(np.float32), (0, 0), 3)
    im = im.copy(); im[y0:y1, x0:x1] = np.clip(was + d + .5, 0, 255).astype(np.uint8); return im, w, float(np.sqrt(((a - b) ** 2).mean()))
if sys.argv[1] == "still":
    import tone; T = tone.table()["v2-03-06"]; rows = []
    for n in map(int, sys.argv[2].split(",")):
        t0 = time.time(); im = fr1.one(CLIP, n); new, w, e = cased(n, im); print(n, "window", w, "bare render against the clip, blurred: rms", round(e, 2), f"{time.time() - t0:.1f} s, processor {time.process_time():.0f} s in all", flush=True)
        if w is None: continue
        cx, cy = min(max((w[0] + w[2]) // 2, 320), 1600), min(max((w[1] + w[3]) // 2, 180), 900); rows.append(np.hstack([cv2.resize(tone.apply(q, T, n / 56)[cy - 180:cy + 180, cx - 320:cx + 320], (800, 450), interpolation=cv2.INTER_CUBIC) for q in (im, new)]))
    cv2.imwrite(str(G / "st/cased.jpg"), np.vstack(rows)[..., ::-1], [1, 93])
else:
    out = G / "parts/v2-03-06"; out.mkdir(parents=True, exist_ok=True); rd = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", CLIP, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); t0 = time.time(); ff = None
    for n in range(N):
        im = np.frombuffer(rd.stdout.read(1920 * 1080 * 3), np.uint8).reshape(1080, 1920, 3)
        if n % 19 == 0:
            p = out / f"{n:04d}.mp4"; skip = p.exists()
            if not skip: ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "11", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(p.with_name("." + p.name))], stdin=subprocess.PIPE)
        if skip: continue
        new, w, e = cased(n, im); ff.stdin.write(new.tobytes()); print(n, w, round(e, 2), f"{time.time() - t0:.0f} s", flush=True)
        if n % 19 == 18 or n == N - 1:
            ff.stdin.close(); assert ff.wait() == 0; p.with_name("." + p.name).rename(p)
