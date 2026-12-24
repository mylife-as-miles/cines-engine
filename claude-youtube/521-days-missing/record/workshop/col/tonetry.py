"""tonetry.py OUT.jpg COLS WIDTH PICTURE 'JSON' [PICTURE 'JSON' ...]: pictures with a light of their own, after the film's grade"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, "/home/user/cines-engine/claude-youtube/521-days-missing/tools")
import cv2, numpy as np
import tone as T
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = sys.argv[4:]
ST = "/home/user/cines-engine/claude-youtube/521-days-missing/scenes"
GRADE = eval("(" + open(ST + "/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
cells = []
for p, j in zip(a[::2], a[1::2]):
    img = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); img = cv2.resize(img, (960, 540), interpolation=cv2.INTER_AREA)
    t = json.loads(j); r = T.apply(img, t, 0.5, 1.0) if t else img
    with tempfile.TemporaryDirectory() as d:
        cv2.imwrite(d + "/a.png", cv2.cvtColor(r, cv2.COLOR_RGB2BGR)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", d + "/a.png", "-vf", GRADE, d + "/b.png"], check=True); g = cv2.imread(d + "/b.png")
    l = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY); print(os.path.basename(p), f"{l.mean():.0f}/{np.percentile(l, 90):.0f}/{np.percentile(l, 99):.0f}", flush=True)
    cells.append(cv2.resize(g, (w, w * 9 // 16), interpolation=cv2.INTER_AREA))
while len(cells) % cols: cells.append(np.zeros_like(cells[0]))
cv2.imwrite(out, np.vstack([np.hstack(cells[i:i + cols]) for i in range(0, len(cells), cols)]), [1, 90])
