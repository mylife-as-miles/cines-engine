import sys; from pathlib import Path; G = Path("$WORK/agents/graphics"); sys.path.insert(0, str(G)); sys.path.insert(0, "tools"); import fr1, cv2, numpy as np, tone
T = tone.table(); W, H = 394, 222; F = "out/film/shots/"
# the filmed cut, headline at real size
o = [cv2.resize(fr1.one(f"{F}{s}.mp4", n)[0:540, 100:1700], (1100, 371), interpolation=cv2.INTER_AREA) for s, n in (("v2-04-08", 100), ("v2-04-08", 111), ("v2-04-09", 0), ("v2-04-09", 3))]
cv2.imwrite(str(G / "st/cut0408.jpg"), np.vstack(o)[..., ::-1], [1, 92])
# fixes.jpg: the "after" of 04-08 from the new clip, and one more row: the headline before | after
def cell(p, s, n, crop):
    im = tone.apply(fr1.one(str(p), n), T.get(s), n / 100)
    if crop: x0, y0, w = crop; im = im[y0:y0 + w * 9 // 16, x0:x0 + w]
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
def pair(s, a, n, crop): return np.hstack([cell(G / a, s, n, crop), np.full((H, 4, 3), 255, np.uint8), cell(f"out/gfx3/{s}.mp4", s, n, crop)])
im = cv2.imread(str(G / "fixes.jpg"))[..., ::-1].copy(); print("was", im.shape); y = H + 8                               # 04-08 is the third pair: second row, left
im[y:y + H, W + 4:2 * W + 4] = cell("out/gfx3/v2-04-08.mp4", "v2-04-08", 111, None)
p = [pair("v2-04-08", "old/v2-04-08_0134.mp4", 100, (380, 230, 1150)), pair("v2-04-09", "old/v2-04-09_0217.mp4", 3, (230, 0, 1300))]
row = np.hstack([p[0], np.zeros((H, 16, 3), np.uint8), p[1]]); im = im[:1602]; im = np.vstack([im, np.zeros((8, im.shape[1], 3), np.uint8), row[:, :im.shape[1]]])
cv2.imwrite(str(G / "fixes.jpg"), im[..., ::-1], [1, 93]); print("now", im.shape)
