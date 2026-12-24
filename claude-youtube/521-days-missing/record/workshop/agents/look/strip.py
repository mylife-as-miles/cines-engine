"""strip.py OUT.jpg WIDTH COLS ITEM ...    shots side by side for matching: ITEM = id:frame (finished shot; e = last, m = middle) or a picture file
prints mean/p90/p99 of each and, for colour, mean a*/b* of its lit half"""
import sys, subprocess, cv2, numpy as np, os
cv2.setNumThreads(1); out, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); T = []
for a in sys.argv[4:]:
    if os.path.exists(a): im, name = cv2.imread(a), os.path.basename(a).rsplit(".", 1)[0]
    else:
        i, f = a.split(":"); p = f"out/film/shots/{i}.mp4"; name = a
        n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(","))
        k = n - 1 if f == "e" else n // 2 if f == "m" else int(f)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"select=eq(n\\,{k}),scale=in_color_matrix=bt709:in_range=tv,format=bgr24", "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
        im = np.frombuffer(raw, np.uint8).reshape(1080, 1920, 3)
    l = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32); m = l >= np.percentile(l, 50)
    ch = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
    print(f"{name:16s} {l.mean():3.0f}/{np.percentile(l,90):3.0f}/{np.percentile(l,99):3.0f}  p1 {np.percentile(l,1):3.0f}  a* {lab[...,1][m].mean()-128:+5.1f} b* {lab[...,2][m].mean()-128:+5.1f}  chroma {ch[m].mean():4.1f} p95 {np.percentile(ch,95):4.0f}")
    r = cv2.resize(im, (w, w * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(r, name, (8, w * 9 // 16 - 10), 0, .5, (255, 255, 255), 1, 16); T.append(r)
while len(T) % c: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[j:j + c]) for j in range(0, len(T), c)]), [1, 91])
