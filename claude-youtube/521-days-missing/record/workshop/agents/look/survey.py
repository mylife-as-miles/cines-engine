"""survey.py OUT.txt : every finished shot, its FIRST frame (cheap: no long decode): luma (0-255) mean p50 p90 p99 p99.9 before | after the finishing curve (numpy, not ffmpeg)"""
import sys, subprocess, glob, os, numpy as np
sys.path.insert(0, "tools"); import finish_lut as F
W, H = 960, 540; f = open(sys.argv[1], "w"); w = np.float32([.2126, .7152, .0722]) * 255
for p in sorted(glob.glob("out/film/shots/*.mp4")):
    i = os.path.basename(p)[:-4]
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", p, "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(r) != W * H * 3: print(i, "no frame", file=f); continue
    a = np.frombuffer(r, np.uint8).reshape(-1, 3).astype(np.float32) / 255; b = F.lift(a)
    s = lambda x: " ".join("%4.0f" % v for v in ((x @ w).mean(), *np.percentile(x @ w, (50, 90, 99, 99.9))))
    print(f"{i:12s} {s(a)}   |  {s(b)}", file=f, flush=True)
