"""film_pass.py FILM OUT.txt THUMBS.npz   the finished film itself: every shot's first, middle and last picture and two pictures a second, at 480x270 (the curve is already in the film)"""
import sys, subprocess, json, numpy as np
W, H = 480, 270; w = np.float32([.2126, .7152, .0722]); E = json.load(open("design/edit/EDL_v2.json"))["shots"]; f = open(sys.argv[2], "w")
st, n = {}, 0
for s in E: st[s["id"]] = (n, s["frames"]); n += s["frames"]
N = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", sys.argv[1]], capture_output=True, text=True).stdout.strip().strip(",")); print("film", N, "frames, edit list", n, file=f, flush=True)
want = sorted({a + k for a, m in st.values() for k in ({0, m // 2, m - 1} | set(range(6, m, 12)))}); q = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "3", "-i", sys.argv[1], "-vf", f"scale={W}:{H}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
P, i = {}, 0; W_ = set(want)
while True:
    b = q.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if i in W_: P[i] = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    i += 1
print("decoded", i, file=f, flush=True); TH = {}
for s in E:
    a, m = st[s["id"]]; ks = [k for k in want if a <= k < a + m and k in P]; o = []
    for k in ks:
        y = P[k].astype(np.float32); l = y @ w; r = np.hypot(y[..., 0] - y[..., 1], y[..., 2] - y[..., 1]); o.append([l.mean(), *np.percentile(l, (50, 90, 99)), r.mean(), 100 * (l > 245).mean(), 100 * (l < 5).mean()])
    o = np.array(o); d = {k: v for k, v in zip(ks, o)}; TH[s["id"]] = np.stack([P[a], P[a + m // 2], P[a + m - 1]])
    print(f"{s['id']:10s} {m:4d}f {s['source']['kind']:6s} " + "  ".join("%3.0f/%3.0f/%3.0f" % (d[k][0], d[k][2], d[k][3]) for k in (a, a + m // 2, a + m - 1)) + f"  mean {o[:,0].min():3.0f}-{o[:,0].max():3.0f} p99 {o[:,3].min():3.0f}-{o[:,3].max():3.0f} colour {o[:,4].mean():3.0f} white {o[:,5].max():.2f}% black {o[:,6].max():3.0f}%", file=f, flush=True)
np.savez(sys.argv[3], **TH); print("done", file=f, flush=True)
