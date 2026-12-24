"""partsheet.py OUT.jpg WIDTH COLS SHOT frame,frame,...  : frames of a graphic that is still rendering, from its finished pieces of 12 frames"""
import sys, glob, os, cv2, numpy as np
cv2.setNumThreads(1); out, W, C, shot = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; fr = [int(x) for x in sys.argv[5].split(",")]
d = sorted(glob.glob(f"out/gfx3/.parts/{shot}/*/"), key=os.path.getmtime)[-1]; tiles = []
for f in fr:
    p = f"{d}{f // 12 * 12:04d}.mp4"
    if not os.path.exists(p): print(f, "not yet"); continue
    v = cv2.VideoCapture(p); im = None
    for _ in range(f % 12 + 1):
        ok, g = v.read(); im = g if ok else im
    y = im.astype(np.float32) @ np.float32([.0722, .7152, .2126]); print(f, f"{y.mean():.0f}/{np.percentile(y, 90):.0f}/{np.percentile(y, 99):.0f}")
    s = cv2.resize(im, (W, W * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(s, f"{f} {f / 24:.2f}s", (8, 22), 0, .6, (255, 255, 255), 1, 16); tiles.append(s)
while len(tiles) % C: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + C]) for i in range(0, len(tiles), C)]), [1, 88])
