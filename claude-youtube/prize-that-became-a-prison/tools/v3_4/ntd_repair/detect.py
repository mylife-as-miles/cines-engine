"""detect.py <video> <out.json>: frames of NTD's replay damaged at its stream's group boundaries.
Each frame (96x54, NTD's bug masked) is compared with the per-pixel median of the 8 frames around it; a frame far from
that median while its neighbours are not is damage, not motion (the camera is locked off)."""
import json, subprocess, sys
import numpy as np
src, out = sys.argv[1], sys.argv[2]
W, H = 96, 54
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
n = len(raw) // (W * H * 3)
f = np.frombuffer(raw, np.uint8)[:n * W * H * 3].reshape(n, H, W, 3).astype(np.float32)
f[:, 40:, 74:] = 0
sev = np.zeros(n)
for i in range(n):
    lo, hi = max(0, i - 4), min(n, i + 5)
    nb = np.concatenate([f[lo:i], f[i + 1:hi]])
    sev[i] = np.abs(f[i] - np.median(nb, axis=0)).mean()
med = float(np.median(sev))
np.save(out.replace(".json", "_sev.npy"), sev)
# seeds where the damage is plain, then each grown both ways while frames stay even mildly off (the decoder's recovery
# frames after a damaged group still carry blocks), at most 16 frames a run
hi, lo = max(2.0, 4 * med), max(1.0, 2 * med)
seed = np.where(sev > hi)[0]
mark = np.zeros(n, bool)
for i in seed:
    a = b = int(i)
    while a - 1 >= 0 and sev[a - 1] > lo and b - a < 15: a -= 1
    while b + 1 < n and sev[b + 1] > lo and b - a < 15: b += 1
    mark[a:b + 1] = True
bad = [int(i) for i in np.where(mark)[0]]
runs, cur = [], []
for i in bad:
    if cur and i != cur[-1] + 1:
        runs.append(cur); cur = []
    cur.append(i)
if cur:
    runs.append(cur)
json.dump({"grown": True, "frames": n, "fps": 30, "median_sev": med, "runs": [[r[0], r[-1], round(float(sev[r].max()), 2)] for r in runs]},
          open(out, "w"), indent=1)
print(f"{n} frames, median {med:.3f}, {len(bad)} bad frames in {len(runs)} runs; longest {max((len(r) for r in runs), default=0)}")
