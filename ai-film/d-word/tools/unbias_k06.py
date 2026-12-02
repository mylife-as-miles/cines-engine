"""Take 6 v3: take 6 v2's three local fixes without its overall darkening (free; 2 December 2026).

K06_cel_v2.mp4 (tools/fix_k06.py) came out 1.1-1.4 code values darker in Y than K06_cel.mp4 on every frame, over the
whole picture (a decode/encode round trip, not one of the fixes); its fixes touch about 4 % of the pixels. Here each
frame is K06_cel + (v2 - K06_cel - b), where b is that frame's median v2 - K06_cel difference, plane by plane (Y, U, V):
the global shift goes, the local fixes (corkboard dashes, Stan's fangs, the third fix) stay as fix_k06.py made them.
Sound copied from K06_cel.mp4.

Usage: unbias_k06.py   (out/takes/K06_cel.mp4 + K06_cel_v2.mp4 -> out/takes/K06_cel_v3.mp4)
"""
import json
import os
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B, OUT = (os.path.join(ROOT, "out/takes", f) for f in ("K06_cel.mp4", "K06_cel_v2.mp4", "K06_cel_v3.mp4"))


def probe(p):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                   "stream=width,height,r_frame_rate", "-of", "json", p],
                                  capture_output=True, text=True).stdout)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"]


def reader(p):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                            stdout=subprocess.PIPE)


def main():
    w, h, rate = probe(A)
    assert probe(B)[:2] == (w, h)
    n = w * h * 3 // 2
    ra, rb = reader(A), reader(B)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
                            "-r", rate, "-i", "-", "-i", A, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "12",
                            "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "copy", OUT],
                           stdin=subprocess.PIPE)
    planes = [(0, w * h), (w * h, w * h * 5 // 4), (w * h * 5 // 4, n)]
    k, shifts = 0, []
    while True:
        fa, fb = ra.stdout.read(n), rb.stdout.read(n)
        if len(fa) < n or len(fb) < n:
            break
        a = np.frombuffer(fa, np.uint8).astype(np.int16)
        b = np.frombuffer(fb, np.uint8).astype(np.int16)
        o = np.empty(n, np.int16)
        sh = []
        for p0, p1 in planes:
            d = b[p0:p1] - a[p0:p1]
            m = int(np.round(np.median(d)))
            sh.append(m)
            o[p0:p1] = a[p0:p1] + d - m
        shifts.append(sh)
        enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
        k += 1
    enc.stdin.close()
    enc.wait()
    s = np.array(shifts)
    print(f"{k} frames; median shift taken out per frame (Y, U, V): min {s.min(0)}, max {s.max(0)}; wrote {OUT}")


if __name__ == "__main__":
    main()
