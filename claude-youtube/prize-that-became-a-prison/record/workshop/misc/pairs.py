import sys, subprocess, numpy as np, cv2
video = sys.argv[1]; t0, t1 = float(sys.argv[2]), float(sys.argv[3])
W, FPS, LAG = 320, 8, 2
H = 180
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
orb = cv2.ORB_create(500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
fr = []
while True:
    b = ff.stdout.read(W * H)
    if len(b) < W * H: break
    fr.append(np.frombuffer(b, np.uint8).reshape(H, W))
out = []
for i in range(LAG, len(fr)):
    t = i / FPS
    if (i - LAG) / FPS < t0 + 0.08 or t > t1 - 0.08: continue
    a, b = fr[i - LAG], fr[i]
    ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    how = "phase"; Hm = None; nk = (len(ka), len(kb))
    if da is not None and db is not None and len(ka) > 20 and len(kb) > 20:
        m = bf.match(da, db)
        if len(m) >= 15:
            pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
            Hm, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 3.0)
            how = f"orb {int(inl.sum()) if Hm is not None else 0}/{len(m)}"
            if Hm is not None and inl.sum() < 12: Hm = None; how += " rejected"
    if Hm is None:
        (dx, dy), _ = cv2.phaseCorrelate(np.float32(a), np.float32(b)); Hm = np.float64([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
    c = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2)
    g = float(np.median(np.linalg.norm(cv2.perspectiveTransform(c, Hm) - c, axis=2)))
    out.append(g); print(f"t {t:5.2f} {g / W * 400:6.2f} %/s  {how}  kp {nk}  dy {Hm[1,2]:.2f}")
print("median", np.median(out) / W * 400)
