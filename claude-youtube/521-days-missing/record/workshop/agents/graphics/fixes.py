"""fixes.py: before | after of every changed place, two pairs in a row, as the film shows them (tone of the edit), into fixes.jpg, 1600 px wide."""
import sys; from pathlib import Path; G = Path(__file__).parent; sys.path.insert(0, str(G)); import fr1, cv2, numpy as np, tone, json
R = Path("/home/user/cines-engine/claude-youtube/521-days-missing"); T = tone.table(); old = json.loads((G / "old/tones_0126.json").read_text()); W, H = 394, 222
def cell(v, n, t, crop):
    im = fr1.one(str(v), n); im = tone.apply(im, t, n / 100) if t else im
    if crop: x0, y0, w = crop; im = im[y0:y0 + w * 9 // 16, x0:x0 + w]
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if im.shape[1] > W else cv2.INTER_CUBIC)
C = T.get("v2-04-08"); L = [("v2-03-06", 50, (560, 270, 960), 0), ("v2-03-06", 26, (560, 270, 960), 0), ("v2-04-08", 111, None, C), ("v2-04-09", 12, None, C), ("v2-03-04", 24, None, 0), ("v2-03-04", 52, (640, 540, 700), 0), ("v2-03-03", 80, (760, 260, 800), 0), ("v2-04-03b", 90, (740, 410, 700), 0),
     ("v2-06-05", 88, None, 0), ("v2-06-06", 90, (0, 520, 990), 0), ("v2-09-05", 78, (0, 250, 1100), 0), ("v2-07-11", 44, (380, 420, 640), 0), ("v2-07-11", 110, (1280, 60, 420), 0)]
cells = []
for s, n, crop, t in L:
    a = G / f"old/{s}.mp4" if s != "v2-07-11" else G / "old/v2-07-11_0203.mp4"; cells.append(np.hstack([cell(a, n, old.get(s) if t else T.get(s), crop), np.full((H, 4, 3), 255, np.uint8), cell(R / f"out/gfx3/{s}.mp4", n, t or T.get(s), crop)]))
if len(cells) % 2: cells.append(np.zeros_like(cells[0]))
rows = []
for i in range(0, len(cells), 2): rows += [np.hstack([cells[i], np.zeros((H, 16, 3), np.uint8), cells[i + 1]]), np.zeros((8, 2 * cells[0].shape[1] + 16, 3), np.uint8)]
cv2.imwrite(str(G / "fixes.jpg"), np.vstack(rows[:-1])[..., ::-1], [1, 92]); print("fixes.jpg", np.vstack(rows[:-1]).shape)
