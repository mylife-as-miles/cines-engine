#!/usr/bin/env python3
"""List likely hard cuts in a clip: frames whose change from the frame before stands far above its neighbours'."""
import subprocess, sys, numpy as np
path = sys.argv[1]; k = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=160:68,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 68, 160).astype(np.float32)
d = np.abs(fr[1:] - fr[:-1]).mean(axis=(1, 2))
for i, v in enumerate(d):
    lo, hi = max(0, i - 6), min(len(d), i + 7)
    nb = np.median(np.delete(d[lo:hi], i - lo))
    if v > 6 and v > k * max(nb, 0.5):
        print(f"cut before frame {i + 1:4} ({(i + 1) / 24:6.3f} s)  change {v:5.1f}  neighbours {nb:4.1f}")
print(f"{len(fr)} frames")
