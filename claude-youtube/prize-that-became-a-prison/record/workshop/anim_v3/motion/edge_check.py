"""For every 3D shot with depth parallax: does any output pixel sample outside the plate (an edge pulled in) at the
first, middle or last frame? Prints the worst overshoot in plate pixels. Usage: python edge_check.py EDL.json"""
import json, sys
import numpy as np, cv2
cv2.setNumThreads(2)
sys.path.insert(0, "tools")
import assemble as A
rec = {}
_remap = cv2.remap


def remap(src, mx, my, *a, **k):
    if src.ndim == 3:
        h, w = src.shape[:2]
        rec["over"] = max(rec.get("over", 0.0), float(max(-mx.min(), mx.max() - (w - 1), -my.min(), my.max() - (h - 1), 0)))
    return _remap(src, mx, my, *a, **k)


A_cv2 = __import__("cv2")
A_cv2.remap = remap
bad = 0
for e in json.load(open(sys.argv[1]))["shots"]:
    src = e["source"]
    if src.get("kind") != "plate" or not src.get("parallax"):
        continue
    n = src["frames"]; rec.clear()
    for _ in A.plate_frames(f"{src['stage']}/{src['camera']}", n, src["zoom"][0], src["zoom"][1], src["centre"][0],
                            src["centre"][1], src.get("parallax"), centre1=src.get("centre1"), ease=src.get("ease", False),
                            drift=src.get("drift"), only=sorted({0, n // 2, n - 1})):
        pass
    if rec.get("over", 0) > 0.5:
        bad += 1
        print(e["id"], src.get("move"), "edge by", round(rec["over"], 1), "plate px", src["zoom"], src["centre"], src.get("centre1"), src["parallax"].get("slide"))
print("shots with an edge:", bad)
