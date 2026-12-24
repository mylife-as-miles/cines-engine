"""look.py OUT.jpg [w=1280] [cols=1] [crop=x0,y0,x1,y1] [g=1.0] ID:FRAME ...   frames of finished shots under one another (FRAME: number, e = last, m = middle)
ID may also be a picture path (then no :FRAME). crop is in 1920x1080 pixels. g = gamma lift for looking into the darks.
fin=1 (default) lays the film's finishing curve (tools/finish_lut.py) over finished shots, as the join does; fin=0 leaves it out."""
import sys, cv2, numpy as np
cv2.setNumThreads(1)
o = {"w": "1280", "cols": "1", "g": "1", "fin": "1"}; ids = []
for a in sys.argv[2:]:
    if "=" in a: k, v = a.split("=", 1); o[k] = v
    else: ids.append(a)
W, C, G = int(o["w"]), int(o["cols"]), float(o["g"]); T = []; cache = {}
sys.path.insert(0, "tools"); import finish_lut
def frame(p, f):
    v = cv2.VideoCapture(p); n = int(v.get(7)); f = n - 1 if f == "e" else n // 2 if f == "m" else int(f)
    if (p, f) in cache: return cache[p, f], f
    v.set(cv2.CAP_PROP_POS_FRAMES, f); ok, g = v.read()
    if not ok:
        v = cv2.VideoCapture(p)
        for k in range(f + 1): ok, g = v.read()
    cache[p, f] = g; return g, f
for a in ids:
    if ".mp4:" in a: q, f = a.rsplit(":", 1); g, n = frame(q, f); name = f"{q.split(chr(47))[-1]} f{n}"; g = np.uint8(np.clip(finish_lut.lift(g[..., ::-1] / 255.0)[..., ::-1] * 255 + .5, 0, 255)) if o["fin"] == "1" else g
    elif "/" in a: g = cv2.imread(a); name = a.split("/")[-1]
    else:
        i, f = a.split(":"); g, n = frame(f"out/film/shots/{i}.mp4", f); name = f"{i} f{n}"
        if o["fin"] == "1": g = np.uint8(np.clip(finish_lut.lift(g[..., ::-1] / 255.0)[..., ::-1] * 255 + .5, 0, 255))
    if "crop" in o: x0, y0, x1, y1 = map(int, o["crop"].split(",")); g = g[y0:y1, x0:x1]
    if G != 1: g = np.uint8(255 * (g / 255.0) ** (1 / G) + .5)
    s = W / g.shape[1]; g = cv2.resize(g, (W, round(g.shape[0] * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC if s < 3 else cv2.INTER_NEAREST)
    cv2.putText(g, name, (8, g.shape[0] - 10), 0, .55, (0, 0, 0), 3, 16); cv2.putText(g, name, (8, g.shape[0] - 10), 0, .55, (255, 255, 255), 1, 16); T.append(g)
while len(T) % C: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(T[k:k + C]) for k in range(0, len(T), C)]), [1, 92])
