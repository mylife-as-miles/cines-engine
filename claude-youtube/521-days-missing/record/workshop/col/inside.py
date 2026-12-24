"""What the tool sees at a place of the picture: picture, 1/depth, cuts, clean colours, base, each hidden layer. inside.py STAGE CAM MOVE x,y [x,y ..] (picture pixels, 60 px square)"""
import sys, json, time, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools")
try: open(f"/proc/self/autogroup", "w").write("-3")
except OSError: pass
import cv2, numpy as np, dolly
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; O = os.path.dirname(os.path.abspath(__file__)) + "/"
st, cam, mv = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); at = [tuple(map(int, a.split(","))) for a in sys.argv[4:]]
rgb = cv2.imread(R + f"out/stages/{st}/color_{cam}.png")[:, :, ::-1].copy(); z, meta = dolly.load(R + f"out/stages/{st}", cam)
dolly.Dolly.KEEP = True; D = dolly.Dolly(rgb, z, meta, mv, back=dolly.back(R + f"out/stages/{st}", cam, z, mv)); q = D.seen; n = 120; rows = []
raw = dolly.inv(z)
for x, y in at:
    x, y = 2 * x, 2 * y; c = lambda a: a[y:y + n, x:x + n]
    def depth(W):
        w = c(W) * D.px; lo, hi = np.percentile(w, 1), np.percentile(w, 99); return cv2.applyColorMap(np.clip((w - lo) / max(hi - lo, 1e-3) * 255, 0, 255).astype(np.uint8), cv2.COLORMAP_TURBO)
    big = cv2.resize(rgb, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    cut = np.zeros(q["W"].shape, np.uint8); cut[:, :-1] |= q["ch"].astype(np.uint8) * 255; cut[:-1] |= q["cv"].astype(np.uint8) * 160
    pics = [c(big), depth(raw), depth(q["W"]), cv2.cvtColor(c(cut), cv2.COLOR_GRAY2BGR), np.clip(c(q["col"]), 0, 255).astype(np.uint8), np.clip(c(q["base"]), 0, 255).astype(np.uint8)]
    for l in q["layers"]: pics.append(np.where(c(l[2])[..., None] > 0, np.clip(c(l[1]), 0, 255), (60, 0, 60)).astype(np.uint8))
    rows.append(np.hstack([cv2.resize(p, (360, 360), interpolation=cv2.INTER_NEAREST) for p in pics])); w = c(q["W"]) * D.px; print((x // 2, y // 2), "1/depth in px", [round(float(np.percentile(w, p)), 1) for p in (1, 25, 50, 75, 99)])
cv2.imwrite(O + "inside.jpg", np.vstack(rows)[:, :, ::-1], [1, 95]); print("picture, raw depth, used depth, cuts, clean, base, layers", len(q["layers"]))
