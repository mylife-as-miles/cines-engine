"""Per-frame graded stats of a rendered clip: luma (.299 .587 .114) mean, p90, p99, flagged against the night brief."""
import sys, cv2, numpy as np
clip, first = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0
cap = cv2.VideoCapture(clip); i = first; bad = 0; rows = []
while True:
    ok, im = cap.read()
    if not ok: break
    L = im[..., ::-1].astype(np.float32) @ np.array([.299, .587, .114], np.float32)
    m, p90, p99 = L.mean(), np.percentile(L, 90), np.percentile(L, 99)
    out = [k for k, c in (("mean", not 38 <= m <= 55), ("p90", p90 <= 80), ("p99", not 130 <= p99 <= 225)) if c]
    bad += bool(out); rows.append(f"{i:4d} {i / 24:5.2f}  {m:5.1f} {p90:6.1f} {p99:6.1f}  {' '.join(out)}"); i += 1
print("\n".join(rows)); print(f"{clip.split('/')[-1]}: {i - first} frames, {bad} outside the brief")
