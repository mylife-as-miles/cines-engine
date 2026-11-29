"""repair.py <src> <bad.json> <out>: rebuild NTD's replay with each damaged run (at its stream's group boundaries,
81-600 s, at most 10 frames) replaced by a linear blend from the last good frame before it to the first good frame
after it. The sound is copied untouched. Every other frame is the source's own, re-encoded at CRF 15."""
import json, subprocess, sys
import numpy as np
src, badf, out = sys.argv[1:4]
d = json.load(open(badf))
W, H, FPS = 1920, 1080, 30
runs = [(a, b) for a, b, s in d["runs"] if 81 * FPS <= a <= 600 * FPS and b - a + 1 <= 16]
fix = {}
for a, b in runs:
    for k in range(a, b + 1):
        fix[k] = (a - 1, b + 1, (k - a + 1) / (b - a + 2))
need = {g for v in fix.values() for g in v[:2]}
fsz = W * H * 3 // 2
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-crf", "15",
                        "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                        "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
buf, keep, i, fixed = {}, {}, 0, 0
pending = []                      # damaged frames wait for the good frame after their run
while True:
    raw = dec.stdout.read(fsz)
    if len(raw) < fsz:
        break
    fr = np.frombuffer(raw, np.uint8)
    if i in need:
        keep[i] = fr
    if i in fix:
        pending.append(i)
    else:
        if pending:
            for k in pending:
                g0, g1, w = fix[k]
                bl = (keep[g0].astype(np.float32) * (1 - w) + keep[g1].astype(np.float32) * w + 0.5).astype(np.uint8)
                enc.stdin.write(bl.tobytes()); fixed += 1
            for k in pending:
                keep.pop(fix[k][0], None)
            pending = []
        enc.stdin.write(raw)
    i += 1
for k in pending:                 # a run at the very end: hold the last good frame
    enc.stdin.write(keep[fix[k][0]].tobytes()); fixed += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(f"{i} frames, {len(runs)} runs, {fixed} frames rebuilt")
