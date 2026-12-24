import sys; R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; sys.path[:0] = [R + "gfx3", R + "tools"]; import numpy as np, cv2, respace_clip as C, layers as Y
shot, src, out = sys.argv[1:4]; want = [int(v) for v in sys.argv[4].split(",")]; sc, old, new, N = C.stage(shot); o = []
for n, im in Y.frames(src):
    if n not in want: continue
    q = C.slide(im, sc(n / 24), old, new, shot in C.LIT); d = np.abs(q.astype(int) - im).max(2) > 24; ys, xs = np.nonzero(d)
    if len(ys) == 0: print(n, "nothing moved"); continue
    cx, cy = int(np.median(xs)), int(np.median(ys)); x0 = min(max(cx - 395, 0), 1920 - 790); y0 = min(max(cy - 150, 0), 1080 - 300); print(n, "changed", round(100 * d.mean(), 2), "% box", xs.min(), ys.min(), xs.max(), ys.max())
    o.append(np.hstack([im[y0:y0 + 300, x0:x0 + 790], q[y0:y0 + 300, x0:x0 + 790]]))
    if n == want[-1]: break
cv2.imwrite(out, np.vstack(o)[..., ::-1], [1, 93])
