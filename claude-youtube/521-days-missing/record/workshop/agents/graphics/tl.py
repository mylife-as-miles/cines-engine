"""tp.py OUTPREFIX SIZE SUB SHOT:f,f,... ...   frames of page shots as png, by frame number"""
import sys, json, time; sys.path.insert(0, "gfx3")
import cv2
from gl import FPS, GL, finish
import shots_lines as shots_page
o, size, sub = sys.argv[1], sys.argv[2], int(sys.argv[3]); w, h = map(int, size.split("x"))
E = {s["id"]: s for s in json.load(open("design/edit/EDL_v2.json"))["shots"]}
t0 = time.time(); g = GL(w, h)
for a in sys.argv[4:]:
    s, fs = a.split(":"); f = shots_page.make(s, g, E[s]["frames"] / FPS); print(s, "ready", round(time.time() - t0, 1), flush=True)
    for n in [int(x) for x in fs.split(",")]:
        c1 = time.process_time()
        t1 = time.time(); r = f(n / FPS, sub); im = r["img"] if "img" in r else finish(r["hdr"], n, **r["finish"]); im = r["over"](im) if r.get("over") else im; cv2.imwrite(f"{o}_{s}_{n:03d}.png", im[..., ::-1]); print(n, round(time.time() - t1, 1), "s, processor", round(time.process_time() - c1, 1), "s", flush=True)
