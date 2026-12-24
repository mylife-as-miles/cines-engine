import sys, subprocess, numpy as np, cv2; G = "$WORK/agents/graphics/"; sys.path.insert(0, G); sys.path.insert(0, "tools"); import fr1, tone
T = tone.table(); s = "v2-04-09"
def rd(p):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", p, "-vf", "scale=384:216:flags=area", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE).stdout; return np.frombuffer(q.read(), np.uint8).reshape(-1, 216, 384, 3).astype(np.float32)
a, b = rd(f"out/gfx3/{s}.mp4"), rd(G + f"new/{s}.mp4"); d = b.mean((1, 2, 3)) - a.mean((1, 2, 3)); st = np.abs(np.diff(b, axis=0)).mean((1, 2, 3)) - np.abs(np.diff(a, axis=0)).mean((1, 2, 3)); c = (np.abs(b - a - (d[:, None, None, None])).max(3) > 12).mean((1, 2)) * 100
print(s, len(a), len(b), "light", d.min().round(2), d.max().round(2), "| steps", st.min().round(2), st.max().round(2), "at", int(np.abs(st).argmax()) + 1, "| changed area % at", {n: round(float(c[n]), 2) for n in (0, 4, 8, 12, 20, 34, 60, 105)})
o = [cv2.resize(tone.apply(fr1.one(G + f"new/{s}.mp4", n), T.get(s), n / 110), (780, 438), interpolation=cv2.INTER_AREA) for n in (0, 4, 8, 14)]; cv2.imwrite(G + "look_v2-04-09_spaces.jpg", np.vstack([np.hstack(o[:2]), np.hstack(o[2:])])[..., ::-1], [1, 92])
