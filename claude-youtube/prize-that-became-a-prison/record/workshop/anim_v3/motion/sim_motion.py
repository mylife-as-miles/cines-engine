"""Predict shot_motion.py's camera speed for every 3D shot of the EDL without rendering it: a few frame pairs 0.25 s
apart straight from tools/assemble.py plate_frames, measured the same way (320 px wide, ORB + homography, the median
corner displacement). Usage (from the production folder): python sim_motion.py EDL.json out.json [ids...]"""
import json, sys, os
import numpy as np, cv2
cv2.setNumThreads(2)
sys.path.insert(0, "tools")
import assemble as A

W, H = 320, 180
orb = cv2.ORB_create(500)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)


def measure(a, b):
    ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    Hm = None
    if da is not None and db is not None and len(ka) > 20 and len(kb) > 20:
        m = bf.match(da, db)
        if len(m) >= 15:
            pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
            Hm, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 3.0)
            if Hm is not None and inl.sum() < 12:
                Hm = None
    if Hm is None:
        (dx, dy), _ = cv2.phaseCorrelate(np.float32(a), np.float32(b))
        Hm = np.float64([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
    corners = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2)
    return float(np.median(np.linalg.norm(cv2.perspectiveTransform(corners, Hm) - corners, axis=2)))


def gray(buf):
    f = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
    return cv2.cvtColor(cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)


edl = json.load(open(sys.argv[1]))
only = set(sys.argv[3:])
out = {}
for e in edl["shots"]:
    src = e["source"]
    if src.get("kind") != "plate" or (only and e["id"] not in only):
        continue
    n = src["frames"]
    starts = sorted({max(2, min(n - 9, int(round(n * u)))) for u in (0.15, 0.5, 0.8)}) if n > 12 else [max(0, n - 8)]
    idx = sorted({i for s in starts for i in (s, s + 6) if i < n})
    frames = dict(zip(idx, A.plate_frames(f"{src['stage']}/{src['camera']}", n, src["zoom"][0], src["zoom"][1],
                                          src["centre"][0], src["centre"][1], src.get("parallax"),
                                          centre1=src.get("centre1"), ease=src.get("ease", False), drift=src.get("drift"),
                                          only=idx)))
    g = [measure(gray(frames[s]), gray(frames[s + 6])) for s in starts if s + 6 in frames]
    pct = float(np.median(g)) * 4 / W * 100 if g else None
    out[e["id"]] = {"pct": round(pct, 2) if pct is not None else None, "target": src.get("speed"), "move": src.get("move"),
                    "dur": e["duration"], "par": bool(src.get("parallax")), "zoom": src["zoom"]}
    print(e["id"], src.get("move"), src.get("speed"), "->", out[e["id"]]["pct"], flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=1)
