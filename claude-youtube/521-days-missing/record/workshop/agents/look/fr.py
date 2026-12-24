"""fr.py OUT.jpg ID ['JSON'|'-'] [frames 0,e] [WIDTH]: a shot's frames as the renderer makes them (its own move, a tone, the film grade)
without filming it. '-' = no tone; no JSON = the entry in the table. Prints mean/p90/p99. Read only: it changes no project file."""
import sys, os, json, subprocess
R = "/home/user/cines-engine/claude-youtube/521-days-missing"; os.chdir(R); sys.path.insert(0, R + "/tools")
import numpy as np, cv2
cv2.setNumThreads(1)
import assemble as A, tone as T
out, sid = sys.argv[1:3]
tj = sys.argv[3] if len(sys.argv) > 3 else None
fs = (sys.argv[4] if len(sys.argv) > 4 else "0,e").split(",")
wd = int(sys.argv[5]) if len(sys.argv) > 5 else 1600
e = next(s for s in json.load(open("design/edit/EDL_v2.json"))["shots"] if s["id"] == sid)
src, n = e["source"], e["frames"]
tn = src.get("tone") if tj is None else json.load(open("design/edit/tones.json")).get(sid) if tj == "table" else None if tj == "-" else json.loads(tj)
W, H = 1920, 1080
def raw(i):
    if "cam" in src and "play" not in src:
        global D
        if "D" not in globals():
            import dolly
            from match_back import match
            from pathlib import Path
            d = Path(R) / src["depth"]; cam = d.name.removesuffix(".depth.json")
            bare = A.read_rgb(src["image"]); z, meta = dolly.load(d.parent, cam); b = dolly.back(d.parent, cam, z, src["cam"])
            D = dolly.Dolly(bare, z, meta, src["cam"], back=match(bare, z, b))
        return np.ascontiguousarray(D.frame(i / max(1, n - 1)))
    if "play" in src:                                   # the lights at that moment, mixed as the renderer does
        w = A.play_shares(src["play"], i / 24); lin = np.float32([(x / 255) ** 2.2 for x in range(256)])
        a = sum(k * lin[cv2.warpAffine(A.read_rgb(f), A.move_affine(src, i, n), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)] for f, k in w.items())
        return (np.clip(a, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
    return cv2.warpAffine(A.read_rgb(src["image"]), A.move_affine(src, i, n), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def grade(a):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-i", "-", "-vf", A.grade_filter() + "," + A.TO_YUV, "-f", "rawvideo", "-"], input=a.tobytes(), capture_output=True)
    y = np.frombuffer(r.stdout, np.uint8)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "1920x1080", "-colorspace", "bt709", "-color_range", "tv", "-i", "-", "-vf", "scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"], input=r.stdout, capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(H, W, 3)
L = []
for f in fs:
    i = n - 1 if f == "e" else int(f)
    a = raw(i)
    g = grade(T.apply(a, tn, i / max(1, n - 1), i / 24.) if tn else a)
    l = cv2.cvtColor(g, cv2.COLOR_RGB2GRAY)
    s = cv2.cvtColor(g, cv2.COLOR_RGB2HSV)[..., 1]
    print(f"{sid} f{i}: mean {l.mean():.0f} p50 {np.percentile(l,50):.0f} p90 {np.percentile(l,90):.0f} p99 {np.percentile(l,99):.0f} max {l.max()}  sat p50 {np.median(s):.0f} p95 {np.percentile(s,95):.0f}", flush=True)
    L.append(cv2.cvtColor(g, cv2.COLOR_RGB2BGR))
k = max(1, 1600 // wd)
L = [cv2.resize(a, (wd, wd * 9 // 16), interpolation=cv2.INTER_AREA) for a in L]
while len(L) % k: L.append(np.zeros_like(L[0]))
cv2.imwrite(out, np.vstack([np.hstack(L[i:i + k]) for i in range(0, len(L), k)]), [1, 92])
