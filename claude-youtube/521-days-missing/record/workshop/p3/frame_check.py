# Where the headline of card B sits in the frame (px at 1920x1080) for 09-05 and 06-06: left/right/top/bottom margins of its words.
import sys, math, json
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/gfx3")
import numpy as np
import shots_page as sp
from gl import Camera, FPS
L = json.loads((sp.OUT / "layout.json").read_text()); c = L["cards"]["B"]
words = [it for it in c["items"] if it["st"] == "head"]
pts = []
for it in words:
    x0, y0, x1, y1 = sp.word_rect(it, L) if "text" in it and it["text"] else sp.mask_rect(it, L)
    pts += [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
pts = np.array([(x, -y, 0, 1) for x, y in pts], float)
def margins(cam):
    q = pts @ cam.mat(16 / 9).T; nd = q[:, :2] / q[:, 3:4]; X = (nd[:, 0] + 1) / 2 * 1920; Y = (1 - nd[:, 1]) / 2 * 1080
    return X.min(), 1920 - X.max(), Y.min(), 1080 - Y.max()
which = sys.argv[1]
if which == "09-05":
    dur = 80 / FPS; at = sp.Track((0, sp.TABLE_AT[0]), (dur, sp.TABLE_AT[1])); logd = sp.Track((0, math.log(sp.TABLE_D[0])), (dur, math.log(sp.TABLE_D[1])))
    for t in (0, dur / 2, dur):
        cam = Camera(at(t), math.exp(logd(t)), 2.0 + .4 * t / dur, 50.0, 28.0, -1.0); print(f"t={t:.2f} left {margins(cam)[0]:.0f} right {margins(cam)[1]:.0f} top {margins(cam)[2]:.0f} bottom {margins(cam)[3]:.0f}")
