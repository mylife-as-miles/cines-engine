"""prev.py OUT.jpg WIDTH COLS id[=TONEJSON]:frame ...   a flat plate shot as the film will show it (window, light states, tone, grade, finishing curve) without filming it"""
import sys, json, re, subprocess, numpy as np, cv2
sys.path.insert(0, "tools"); args = sys.argv[1:]; sys.argv = ["x"]
import assemble as A, tone, finish_lut as F
cv2.setNumThreads(1)
E = {x["id"]: x for x in json.load(open("design/edit/EDL_v2.json"))["shots"]}
lin = np.float32([(x / 255) ** 2.2 for x in range(256)])
GR = eval("(" + open("scenes/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
out, wd, cols = args[0], int(args[1]), int(args[2]); T = []
for a in args[3:]:
    a, f = a.rsplit(":", 1); i, _, tj = a.partition("="); s = E[i]; src = s["source"]; n = s["frames"]; f = n - 1 if f == "e" else int(f)
    play = src.get("play")
    if play: w = A.play_shares(play, f / 24)
    else: w = {src["image"]: 1.0}
    acc = 0
    for p, k in w.items():
        im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
        im = cv2.warpAffine(im, A.move_affine(src, f, n), (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); acc = acc + k * lin[im]
    im = (np.clip(acc, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    t = json.loads(tj) if tj else src.get("tone")
    if t: im = tone.apply(im, t, f / (n - 1), 1.)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-i", "-", "-vf", GR + ",format=bgr24", "-f", "rawvideo", "-"], input=im.tobytes(), capture_output=True).stdout
    g = np.frombuffer(r, np.uint8).reshape(1080, 1920, 3); l = cv2.cvtColor(g, cv2.COLOR_BGR2GRAY)
    b = (F.lift(g[..., ::-1].reshape(-1, 3) / 255.).reshape(g.shape)[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8)
    print(f"{i}:{f}  {l.mean():.0f}/{np.percentile(l, 90):.0f}/{np.percentile(l, 99):.0f}", "tone of its own" if tj else "", flush=True)
    x = cv2.resize(b, (wd, wd * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(x, f"{i}:{f}", (6, wd * 9 // 16 - 8), 0, .4, (255, 255, 255), 1, 16); T.append(x)
while len(T) % cols: T.append(np.zeros_like(T[0]))
cv2.imwrite(out, np.vstack([np.hstack(T[k:k + cols]) for k in range(0, len(T), cols)]), [1, 93])
