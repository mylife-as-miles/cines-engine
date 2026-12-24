"""Per-frame check of a finished GPU shot: camera step between consecutive frames (smoothness), luma (flicker),
and the frame-to-frame residual after the camera step (noise/boiling). Usage: check_clip.py <mp4> [first last]"""
import sys, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); prev = None; steps = []; lum = []; res = []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    lum.append(g.mean())
    if prev is not None:
        (dx, dy), _ = cv2.phaseCorrelate(prev, g); steps.append(np.hypot(dx, dy))
        M = np.float32([[1, 0, dx], [0, 1, dy]]); w = cv2.warpAffine(prev, M, (480, 270), borderMode=cv2.BORDER_REPLICATE)
        res.append(float(np.abs(cv2.GaussianBlur(w, (3, 3), 0) - cv2.GaussianBlur(g, (3, 3), 0))[10:-10, 10:-10].mean()))
    prev = g
s = np.array(steps); l = np.array(lum); r = np.array(res)
acc = np.abs(np.diff(s))
print(f"{sys.argv[1]}: {len(l)} frames | step px@480 median {np.median(s):.2f} max {s.max():.2f} | step change max {acc.max():.2f} "
      f"(at frame {acc.argmax()+2}) | luma {l.min():.1f}-{l.max():.1f}, max jump {np.abs(np.diff(l)).max():.2f} | residual median {np.median(r):.2f} max {r.max():.2f} (frame {r.argmax()+2})")
