"""band.py OUT.jpg id:frame:x0,y0,x1,y1 ... : a smooth patch of a finished shot after the join's own encode (x264 crf 16 medium, aq-mode 3), without | with the finishing
filter; contrast of the luma stretched so that one 8-bit level is 12 grey steps: a band shows as a contour. Prints how the levels are used."""
import sys, subprocess, numpy as np, cv2, os, tempfile
sys.path.insert(0, "tools"); import finish_lut as F
W, H = 1920, 1080; T = []
for a in sys.argv[2:]:
    i, k, r = a.split(":"); k = int(k); x0, y0, x1, y1 = map(int, r.split(",")); row = []
    for name, vf in (("before", "format=yuv420p"), ("after", F.FILTER)):
        tmp = f"/tmp/_look_{os.getpid()}.mp4"
        q = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, k - 8.5) / 24:.4f}", "-i", f"out/film/shots/{i}.mp4", "-frames:v", "14", "-vf", vf, "-c:v", "libx264", "-profile:v", "high", "-crf", "16", "-maxrate", "24M", "-bufsize", "40M", "-preset", "medium", "-aq-mode", "3", "-pix_fmt", "yuv420p", "-threads", "2", tmp], capture_output=True)
        if q.stderr: print(q.stderr.decode()[:300])
        y = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", tmp, "-vf", "select=eq(n\\,8)", "-frames:v", "1", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8)[:W * H].reshape(H, W); os.remove(tmp)
        p = y[y0:y1, x0:x1].astype(np.float32); lo = cv2.GaussianBlur(p, (0, 0), 3); dev = p - lo
        u = np.bincount(y[y0:y1, x0:x1].ravel(), minlength=256); used = np.flatnonzero(u > p.size * 2e-4); gap = [int(v) for v in range(used[0], used[-1]) if u[v] < .25 * (u[v - 1] + u[v + 1]) / 2]
        print(f"{i}:{k} {name:6s} levels {used[0]}-{used[-1]}  grain (sd against its surroundings) {dev.std():.2f}  levels nearly empty between used ones: {len(gap)}")
        m = np.median(p); s = np.clip((p - m) * 12 + 128, 0, 255).astype(np.uint8); s = cv2.resize(s, (796, int(796 * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA); row.append(cv2.copyMakeBorder(s, 2, 2, 2, 2, cv2.BORDER_CONSTANT))
    r = np.hstack(row); cv2.putText(r, a, (10, 20), 0, .5, 255, 2, 16); T.append(r)
cv2.imwrite(sys.argv[1], np.vstack(T), [1, 88])
