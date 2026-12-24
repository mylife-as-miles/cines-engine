"""shotsheet.py OUT.jpg WIDTH id:f,f,f [id:f,f ...] [--dir D]: frames of finished shots, one row per shot"""
import sys, subprocess, numpy as np, cv2
a = sys.argv[1:]; d = "out/film/shots"
if "--dir" in a: i = a.index("--dir"); d = a[i + 1]; del a[i:i + 2]
out, w = a[0], int(a[1]); h = w * 9 // 16; rows = []
for it in a[2:]:
    s, fr = it.split(":"); f = f"{d}/{s}.mp4"
    n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip() or 0)
    fr = [min(n - 1, int(v)) if v != "e" else n - 1 for v in fr.split(",")]
    sel = "+".join(f"eq(n\\,{k})" for k in sorted(set(fr)))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", f"select='{sel}',scale={w}:{h}:flags=area", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    p = {k: x for k, x in zip(sorted(set(fr)), np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3))}
    y = [cv2.cvtColor(p[k], cv2.COLOR_BGR2GRAY) for k in fr]; print(s, n, " ".join(f"{k}:{v.mean():.0f}/{np.percentile(v, 90):.0f}/{np.percentile(v, 99):.0f}" for k, v in zip(fr, y)))
    row = [p[k].copy() for k in fr]; cv2.putText(row[0], s, (8, h - 10), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); rows.append(np.hstack(row))
W = max(r.shape[1] for r in rows); cv2.imwrite(out, np.vstack([np.pad(r, ((0, 0), (0, W - r.shape[1]), (0, 0))) for r in rows]), [cv2.IMWRITE_JPEG_QUALITY, 88])
