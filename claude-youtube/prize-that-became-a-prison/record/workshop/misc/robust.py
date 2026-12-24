"""shot_motion.py's measure, and beside it the same ORB matches fitted with a similarity transform (translation,
rotation, scale: no perspective terms to run away with when the matches sit in one band of a dark frame)."""
import sys, subprocess, numpy as np, cv2
video = sys.argv[1]; t0, t1 = float(sys.argv[2]), float(sys.argv[3])
W, H, FPS, LAG = 320, 180, 8, 2
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
orb = cv2.ORB_create(500); bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
fr = []
while True:
    b = ff.stdout.read(W * H)
    if len(b) < W * H: break
    fr.append(np.frombuffer(b, np.uint8).reshape(H, W))
c = np.float32([[0, 0], [W, 0], [W, H], [0, H]]).reshape(-1, 1, 2)
hom, sim = [], []
for i in range(LAG, len(fr)):
    t = i / FPS
    if (i - LAG) / FPS < t0 + 0.08 or t > t1 - 0.08: continue
    a, b = fr[i - LAG], fr[i]
    ka, da = orb.detectAndCompute(a, None); kb, db = orb.detectAndCompute(b, None)
    Hm = S = None
    if da is not None and db is not None and len(ka) > 20 and len(kb) > 20:
        m = bf.match(da, db)
        if len(m) >= 15:
            pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
            Hm, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 3.0)
            if Hm is not None and inl.sum() < 12: Hm = None
            A, inl2 = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=3.0)
            if A is not None and inl2.sum() >= 12: S = np.vstack([A, [0, 0, 1]])
    if Hm is None or S is None:
        (dx, dy), _ = cv2.phaseCorrelate(np.float32(a), np.float32(b)); P = np.float64([[1, 0, dx], [0, 1, dy], [0, 0, 1]])
        Hm = Hm if Hm is not None else P; S = S if S is not None else P
    for M, L in ((Hm, hom), (S, sim)):
        L.append(float(np.median(np.linalg.norm(cv2.perspectiveTransform(c, M) - c, axis=2))))
print(f"{video}: homography {np.median(hom) / W * 400:.2f} %/s, similarity {np.median(sim) / W * 400:.2f} %/s ({len(hom)} pairs)")
