import sys, subprocess, numpy as np, cv2; G = "$WORK/agents/graphics/"; sys.path.insert(0, G); sys.path.insert(0, "tools"); import fr1, tone
T = tone.table(); s = "v2-04-08"; want = (46, 49, 51, 53, 55, 58, 80, 111); keep = []
def rd(p): return subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", p, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE).stdout
a, b = rd(f"out/gfx3/{s}.mp4"), rd(G + f"new/{s}.mp4"); n = 0; d, st, c = [], [], {}; pa = pb = None
while True:
    x, y = a.read(6220800), b.read(6220800)
    if len(x) < 6220800 or len(y) < 6220800: break
    x, y = (np.frombuffer(q, np.uint8).reshape(1080, 1920, 3) for q in (x, y)); u, v = (cv2.resize(q, (384, 216), interpolation=cv2.INTER_AREA).astype(np.float32) for q in (x, y)); e = v.mean() - u.mean(); d.append(e); c[n] = round(float((np.abs(v - u - e).max(2) > 12).mean() * 100), 2)
    if pa is not None: st.append(float(np.abs(v - pb).mean() - np.abs(u - pa).mean()))
    pa, pb = u, v
    if n in want: keep.append(cv2.resize(tone.apply(y, T.get(s), n / 111), (780, 438), interpolation=cv2.INTER_AREA))
    n += 1
print(s, n, "light", round(min(d), 2), round(max(d), 2), "| steps", round(min(st), 2), round(max(st), 2), "at", int(np.abs(st).argmax()) + 1, "| changed area %", {k: c[k] for k in (0, 30, 47, 49, 51, 53, 55, 57, 60, 80, 111)})
cv2.imwrite(G + "look_v2-04-08_spaces.jpg", np.vstack([np.hstack(keep[i:i + 2]) for i in range(0, 8, 2)])[..., ::-1], [1, 92])
