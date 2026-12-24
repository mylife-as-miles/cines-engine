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
bad = [int(i) for i in np.where(sev > max(2.0, 4 * med))[0]]
runs, cur = [], []
for i in bad:
    if cur and i != cur[-1] + 1:
        runs.append(cur); cur = []
    cur.append(i)
if cur:
    runs.append(cur)
json.dump({"frames": n, "fps": 30, "median_sev": med, "runs": [[r[0], r[-1], round(float(sev[r].max()), 2)] for r in runs]},
          open(out, "w"), indent=1)
print(f"{n} frames, median {med:.3f}, {len(bad)} bad frames in {len(runs)} runs; longest {max((len(r) for r in runs), default=0)}")
