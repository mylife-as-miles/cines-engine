"""Per-shot motion in a reference film: how much the camera moves (global) and how much moves inside the frame
after the camera move is removed (local: characters, objects, particles, live footage).
Usage: python shot_motion.py <video> <cuts.txt> <out.json>"""
import json, subprocess, sys
import numpy as np, cv2

video, cuts_path, out_path = sys.argv[1:4]
FPS, W = 8, 320
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                           capture_output=True, text=True).stdout)
cuts = [float(l) for l in open(cuts_path) if l.strip()]
bounds = [0.0] + cuts + [dur]
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
H = int(round(W * int(probe[1]) / int(probe[0]) / 2) * 2)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                      stdout=subprocess.PIPE)
orb = cv2.ORB_create(500)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
shots = [dict(i=i, start=bounds[i], end=bounds[i + 1], pairs=0, glob=[], local=[], frac=[], dark=[]) for i in range(len(bounds) - 1)]
hist, si, n = [], 0, 0
LAG = 2  # 0.25 s at 8 fps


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
    if Hm is None:  # low texture (dark CG): translation by phase correlation
        (dx, dy), _ = cv2.phaseCorrelate(np.float32(a), np.float32(b))
        Hm = np.float64([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
    warped = cv2.warpPerspective(a, Hm, (W, H), borderMode=cv2.BORDER_REPLICATE)
    corners = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2)
    g = float(np.median(np.linalg.norm(cv2.perspectiveTransform(corners, Hm) - corners, axis=2)))
    d = cv2.absdiff(cv2.GaussianBlur(warped, (5, 5), 0), cv2.GaussianBlur(b, (5, 5), 0)).astype(np.float32)
    m = 12  # ignore the warp border
    d = d[m:H - m, m:W - m]
    bh, bw = d.shape[0] // 10, d.shape[1] // 16
    blocks = d[:bh * 10, :bw * 16].reshape(10, bh, 16, bw).mean(axis=(1, 3))
    return g, float(np.percentile(blocks, 90)), float((blocks > 6.0).mean()), float(b.mean())


while True:
    buf = ff.stdout.read(W * H)
    if len(buf) < W * H:
        break
    f = np.frombuffer(buf, np.uint8).reshape(H, W)
    t = n / FPS; n += 1
    while si < len(shots) - 1 and t >= shots[si]["end"]:
        si += 1
    hist.append((t, f)); hist = hist[-(LAG + 1):]
    if len(hist) > LAG:
        t0, f0 = hist[0]
        s = shots[si]
        if t0 >= s["start"] + 0.08 and t <= s["end"] - 0.08:
            g, loc, frac, dark = measure(f0, f)
            s["pairs"] += 1; s["glob"].append(g); s["local"].append(loc); s["frac"].append(frac); s["dark"].append(dark)
out = []
for s in shots:
    p = s["pairs"]
    out.append(dict(i=s["i"], start=round(s["start"], 2), end=round(s["end"], 2), dur=round(s["end"] - s["start"], 2), pairs=p,
                    cam_px_per_quarter_s=round(float(np.median(s["glob"])), 2) if p else None,
                    local_p90=round(float(np.median(s["local"])), 2) if p else None,
                    moving_frac=round(float(np.median(s["frac"])), 3) if p else None,
                    luma=round(float(np.mean(s["dark"])), 1) if p else None))
json.dump(dict(video=video, fps_sampled=FPS, width=W, shots=out), open(out_path, "w"), indent=1)
print("shots", len(out), "measured", sum(1 for o in out if o["pairs"]))
