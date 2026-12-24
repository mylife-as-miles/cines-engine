"""grab.py VIDEO OUTPREFIX f,f,f : frames of a clip as png (exact index, decoded in order)"""
import sys, cv2
v, o, fs = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
c = cv2.VideoCapture(v); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); fs = [f if f >= 0 else n + f for f in fs]; i = 0
while True:
    ok = c.grab()
    if not ok: break
    if i in fs:
        _, im = c.retrieve(); cv2.imwrite(f"{o}_{i:03d}.png", im)
    i += 1
print(v, "frames", i)
