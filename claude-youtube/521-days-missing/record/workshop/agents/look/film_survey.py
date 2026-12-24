"""film_survey.py OUT.txt THUMBS.npz   the whole film in the order of the edit list, two pictures a second at 480x270, before and after the finishing curve"""
import sys, subprocess, json, numpy as np
sys.path.insert(0, "tools"); import finish_lut as F
W, H = 480, 270; w = np.float32([.2126, .7152, .0722]) * 255; f = open(sys.argv[1], "w"); TH = {}
for s in json.load(open("design/edit/EDL_v2.json"))["shots"]:
    i, n = s["id"], s["frames"]; p = f"out/film/shots/{i}.mp4"
    r = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", p, "-vf", f"select='not(mod(n,12))+eq(n,{n - 1})',scale={W}:{H}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(r, np.uint8).reshape(-1, H, W, 3); out = []
    for k, x in enumerate(a):
        y = F.lift(x.reshape(-1, 3).astype(np.float32) / 255); l = y @ w; q = y * 255; c = np.hypot(q[:, 0] - q[:, 1], q[:, 2] - q[:, 1])
        out.append([l.mean(), *np.percentile(l, (50, 90, 99)), c.mean(), 100 * (l > 245).mean(), 100 * (l < 4).mean()])
    o = np.array(out); TH[i] = a[[0, len(a) // 2, -1]]
    print(f"{i:11s} {n:4d}f {s['source']['kind']:7s} " + "  ".join("%3.0f/%3.0f/%3.0f" % (v[0], v[2], v[3]) for v in (o[0], o[len(o) // 2], o[-1])) + f"   mean {o[:,0].min():3.0f}-{o[:,0].max():3.0f}  p99 {o[:,3].min():3.0f}-{o[:,3].max():3.0f}  colour {o[:,4].mean():3.0f}  white {o[:,5].max():.2f}%  black {o[:,6].max():3.0f}%", file=f, flush=True)
np.savez_compressed(sys.argv[2], **TH)
print("done", file=f, flush=True)
