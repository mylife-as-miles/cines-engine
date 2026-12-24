"""pv.py: plate -> film for shots, with numbers like the review's: mean, corners (four patches of 14 %), colour (mean Lab chroma)"""
import sys, json, subprocess, numpy as np, cv2
sys.path.insert(0, "tools"); _a = sys.argv; sys.argv = ["x"]
import assemble as A, tone, finish_lut as F
sys.argv = _a; cv2.setNumThreads(2)
E = {x["id"]: x for x in json.load(open("design/edit/EDL_v2.json"))["shots"]}; TON = json.load(open("design/edit/tones.json"))
lin = np.float32([(x / 255) ** 2.2 for x in range(256)])
GR = eval("(" + open("scenes/shoot.py").read().split("GRADE = (", 1)[1].split("COLD_GRADE", 1)[0].strip())
def num(b):
    l = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32); h, w = l.shape; y, x = int(.14 * h), int(.14 * w)
    c = np.mean([l[:y, :x].mean(), l[:y, -x:].mean(), l[-y:, :x].mean(), l[-y:, -x:].mean()])
    lab = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32); ch = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128).mean()
    return f"mean {l.mean():3.0f} p90 {np.percentile(l, 90):3.0f} p99 {np.percentile(l, 99):3.0f} corners {c:3.0f} colour {ch:4.1f}"
def plate(i, f=0, image=None):
    s = E[i]; src = s["source"]; n = s["frames"]; p = src.get("play"); f = n - 1 if f == "e" else f
    w = {image: 1.} if image else A.play_shares(p, f / 24) if p else {src["image"]: 1.}
    acc = 0
    for q, k in w.items(): acc = acc + k * lin[cv2.cvtColor(cv2.imread(q), cv2.COLOR_BGR2RGB)]
    im = (np.clip(acc, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    try: im = cv2.warpAffine(im, A.move_affine(src, f, n), (1920, 1080), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    except Exception as e: im = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_AREA)
    return im, f / max(1, n - 1)
def film(im, t, u=0., finish=True):
    if t: im = tone.apply(im, t, u, 1.)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-i", "-", "-vf", GR + ",format=bgr24", "-f", "rawvideo", "-"], input=im.tobytes(), capture_output=True).stdout
    g = np.frombuffer(r, np.uint8).reshape(1080, 1920, 3)
    b = (F.lift(g[..., ::-1].reshape(-1, 3) / 255.).reshape(g.shape)[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8) if finish else g
    return g, b
def lab(x, wd, name):
    x = cv2.resize(x, (wd, wd * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(x, name, (6, wd * 9 // 16 - 8), 0, .42, (255, 255, 255), 1, 16); return x
def sheet(out, T, cols):
    while len(T) % cols: T.append(np.zeros_like(T[0]))
    cv2.imwrite(out, np.vstack([np.hstack(T[k:k + cols]) for k in range(0, len(T), cols)]), [1, 92])
