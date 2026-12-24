"""Which layer makes a flaw: the same frame with single layers off. dbg.py STAGE CAM MOVE U x,y [x,y ...] -> dbg.jpg (a row per place)."""
import sys, json, time, os
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools")
try: open(f"/proc/self/autogroup", "w").write("-3")
except OSError: pass
import cv2, numpy as np, dolly
R = "/home/user/cines-engine/claude-youtube/521-days-missing/"; O = os.path.dirname(os.path.abspath(__file__)) + "/"
st, cam, mv, u = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]), float(sys.argv[4]); at = [tuple(map(int, a.split(","))) for a in sys.argv[5:]]
rgb = cv2.imread(R + f"out/stages/{st}/color_{cam}.png")[:, :, ::-1]; t = time.time()
z, meta = dolly.load(R + f"out/stages/{st}", cam); D = dolly.Dolly(rgb, z, meta, mv, back=dolly.back(R + f"out/stages/{st}", cam, z, mv)); print("ready", round(time.time() - t, 1), D.info["tiles"])
keep = dict(D.v); shots = []
def snap(name, off=(), close=True):
    D.v = {k: v for k, v in keep.items() if k not in off}
    c = D.close
    if not close: D.close = lambda fb: None
    shots.append((name, D.frame(u))); D.close = c
snap("all"); snap("no close", close=False); snap("no over", ("over",)); snap("no edge", ("edge",)); snap("base only", tuple(k for k in keep if k != "base"), False); snap("backs only", ("base", "edge", "over"), False)
n = 90; rows = []
for x, y in at: rows.append(np.hstack([cv2.resize(a[y:y + n, x:x + n], (390, 390), interpolation=cv2.INTER_NEAREST) for _, a in shots]))
cv2.imwrite(O + "dbg.jpg", np.vstack(rows)[:, :, ::-1], [1, 95]); print([n for n, _ in shots], round(time.time() - t, 1))
