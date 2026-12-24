"""cmp.py SHOT OUT.jpg f,f,f,f [x0,y0,x1,y1]: the new clip against the old one: count, steps from frame to frame, mean light; stills under the film's tone (old left, new right in the last row at full size)."""
import sys; from pathlib import Path
G = Path(__file__).parent; sys.path.insert(0, str(G)); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools"); sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/gfx3"); import layers as L, numpy as np, cv2, tone
s, out, want = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(",")]; T = tone.table().get(s); c = 0; pa = pb = None; st = []; o = []; low = lambda v: cv2.resize(v, (480, 270), interpolation=cv2.INTER_AREA).astype(np.float32); last = None
N = None; A, B = L.frames(G / f"old/{s}.mp4"), L.frames(G / f"new/{s}.mp4"); m = []
for (n, x), (_, y) in zip(A, B):
    X, Y = low(x), low(y); c += 1; m.append((X.mean(), Y.mean()))
    if pa is not None: st.append((float(np.abs(Y - pb).mean() - np.abs(X - pa).mean()), n))
    pa, pb = X, Y
    if n in want: o.append((n, x.copy(), y.copy()))
m = np.array(m); print(s, c, "frames; mean light new minus old: from", (m[:, 1] - m[:, 0]).min().round(2), "to", (m[:, 1] - m[:, 0]).max().round(2), "| step from frame to frame, new minus old: from", min(st), "to", max(st)); U = lambda v, n: tone.apply(v, T, n / (c - 1)) if T else v
r = [cv2.resize(U(y, n), (790, 444), interpolation=cv2.INTER_AREA) for n, x, y in o]; rows = [np.hstack(r[i:i + 2]) for i in range(0, len(r) // 2 * 2, 2)]
if len(sys.argv) > 4: x0, y0, x1, y1 = map(int, sys.argv[4].split(",")); n, x, y = o[-1]; rows += [cv2.resize(U(v, n)[y0:y1, x0:x1], (1580, int(1580 * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA) for v in (x, y)]
cv2.imwrite(out, np.vstack(rows)[..., ::-1], [1, 92])
