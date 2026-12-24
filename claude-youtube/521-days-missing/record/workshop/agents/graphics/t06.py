"""t06.py OUTPREFIX SIZE SUB f,f,... [x0,y0,x1,y1]   frames of v2-03-06 as png, by frame number; only the crop is worked out"""
import sys, json, time; sys.path.insert(0, "gfx3")
import cv2, numpy as np
from gl import FPS, GL, finish
import shots_water
o, size, sub, fs = sys.argv[1], sys.argv[2], int(sys.argv[3]), [int(x) for x in sys.argv[4].split(",")]; w, h = map(int, size.split("x"))
t0 = time.time(); g = GL(w, h); f = shots_water.make("v2-03-06", g, 57 / FPS); print("ready", round(time.time() - t0, 1), flush=True)
c = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
if c: g.one.clear(); g.one.scissor = (c[0], h - c[3], c[2] - c[0], c[3] - c[1])
for n in fs:
    t1 = time.time(); r = f(n / FPS, sub); im = finish(r["hdr"], n, **r["finish"])[..., ::-1]
    if c: im = im[c[1]:c[3], c[0]:c[2]]
    cv2.imwrite(f"{o}_{n:03d}.png", im); print(n, round(time.time() - t1, 1), flush=True)
