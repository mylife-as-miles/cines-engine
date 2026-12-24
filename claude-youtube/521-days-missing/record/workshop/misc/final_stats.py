"""One line for a finished clip (frames looked at 960x540, graded luma): its range of means and, for a night shot, the brief inside the
night-graded part (mean 38..MHI, p90 > 80, p99 130..225) with its worst frame.   final_stats.py CLIP [MHI T0 T1]"""
import sys, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); R = []
while True:
    ok, im = cap.read()
    if not ok: break
    L = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) @ np.array([.299, .587, .114], np.float32)
    R.append((L.mean(), np.percentile(L, 90), np.percentile(L, 99)))
R = np.array(R); n = len(R); f = lambda i: f"{i / 24:.2f}s"; i0, i1, i3 = R[:, 0].argmin(), R[:, 0].argmax(), R[:, 2].argmax()
line = f"{n} frames; mean {R[i0, 0]:.1f} ({f(i0)}) to {R[i1, 0]:.1f} ({f(i1)}); highest p99 {R[i3, 2]:.1f} ({f(i3)})"
if len(sys.argv) > 4:
    mhi, t0, t1 = map(float, sys.argv[2:5]); idx = [i for i in range(n) if t0 <= i / 24 <= t1]
    v = np.array([max(38 - R[i, 0], 0) + max(R[i, 0] - mhi, 0) + max(80 - R[i, 1], 0) + max(130 - R[i, 2], 0) + max(R[i, 2] - 225, 0) for i in idx])
    room = np.array([min(R[i, 0] - 38, mhi - R[i, 0], R[i, 1] - 80, R[i, 2] - 130, 225 - R[i, 2]) for i in idx])
    w = idx[int(np.argmax(v))] if (v > 0).any() else idx[int(np.argmin(room))]
    line += (f"; night part {t0:.1f}-{min(t1, (n - 1) / 24):.1f}s: {int((v > 0).sum())} frames outside the brief (mean 38-{mhi:.0f}, p90 > 80, p99 130-225),"
             f" worst {f(w)} mean {R[w, 0]:.1f} p90 {R[w, 1]:.1f} p99 {R[w, 2]:.1f}")
print(line)
