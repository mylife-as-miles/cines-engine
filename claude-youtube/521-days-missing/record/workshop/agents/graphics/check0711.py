import subprocess, sys, numpy as np, cv2; G = "$WORK/agents/graphics/"; sys.path.insert(0, G); sys.path.insert(0, "tools"); import tone
A, B = G + "old/v2-07-11_0203.mp4", G + "new/v2-07-11.mp4"; T = tone.table()["v2-07-11"]; want = [0, 1, 8, 20, 38, 52, 60, 74, 78, 84, 95, 127]
def rd(p): return subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", p, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE).stdout
a, b = rd(A), rd(B); n = 0; m = []; o = []; pa = pb = None; st = []
while True:
    x, y = a.read(1920 * 1080 * 3), b.read(1920 * 1080 * 3)
    if len(x) < 6220800 or len(y) < 6220800: break
    x, y = (np.frombuffer(q, np.uint8).reshape(1080, 1920, 3) for q in (x, y)); u, v = (cv2.resize(q, (384, 216), interpolation=cv2.INTER_AREA).astype(np.float32) for q in (x, y)); m.append(v.mean() - u.mean())
    if pa is not None: st.append((float(np.abs(v - pb).mean() - np.abs(u - pa).mean()), n))
    pa, pb = u, v
    if n in want: o.append(cv2.resize(tone.apply(y, T, n / 127), (520, 292), interpolation=cv2.INTER_AREA))
    n += 1
print("frames", n, "light new minus old", round(min(m), 2), round(max(m), 2), "step new minus old", min(st), max(st)); cv2.imwrite(G + "look_v2-07-11.jpg", np.vstack([np.hstack(o[i:i + 3]) for i in range(0, len(o), 3)])[..., ::-1], [1, 92])
