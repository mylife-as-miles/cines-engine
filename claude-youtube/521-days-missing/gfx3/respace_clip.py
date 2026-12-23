"""The word spaces of the headlines put right in a finished page clip, without a new render.   respace_clip.py SHOT OLD.mp4 NEW.mp4 [--still f,f OUT.jpg]
The words were measured with kerning and drawn without it, so they ran into their spaces (shots_page.respace sets them right for every new render).
Here each word of the old picture slides along its line to its right place: the page is flat, the camera is known, so a word's slide is one shift in the plane of the paper."""
import copy, json, subprocess, sys; from pathlib import Path; from types import SimpleNamespace
import cv2, numpy as np
import layers as Y, shots_page as SP
W, H = 1920, 1080; LIT = ("v2-06-05",)
# in the storm and in the dive only the page in front has words one reads; there they take their places while it is still swinging in
FRONT = {"v2-04-08": lambda n: Y.ss(SP.word("v2-04-08", "04.05", "read") - .42, SP.word("v2-04-08", "04.05", "read") - .06, n / 24), "v2-04-09": lambda n: 1.}


def stage(shot):
    """The shot's own scene as the old clip had it: camera and sheets, from the layout before the words were set right."""
    right = SP.respace; SP.respace = lambda L: L; old = SP.layout(); SP.respace = right; new = right(copy.deepcopy(old)); d = next(s for s in json.load(open(Y.__file__.replace("gfx3/layers.py", "design/edit/EDL_v2.json")))["shots"] if s["id"] == shot); dur = d["frames"] / 24
    def card(cid):
        c = old["cards"][cid]; r = [SP.mask_rect(i, old) for i in c["items"] if i.get("mask") == "N"]; h = [SP.mask_rect(i, old) for i in c["items"] if i.get("mask") == "N" and i["st"] == "head"]
        return dict(size=(old["CW"], c["h"]), hero=h[0] if h else None, name=r[0], items=c["items"], photo=c["photo"] or (0, 0, 0, 0), bars=r, date=c["date"], dateAt=c["dateAt"])
    f = SP.SHOTS[shot](SimpleNamespace(card=card, L=old, g=SimpleNamespace(w=W, h=H), closeup=lambda *a, **k: None), shot, dur); scene = next(c.cell_contents for c in f.__closure__ if getattr(c.cell_contents, "__name__", "") == "scene"); return scene, old, new, d["frames"]


def lines(old, new, cid):
    """Per headline line: baseline, and the slide as (u in the new picture, how far left of it the same ink lies in the old one)."""
    a, b = ([i for i in L["cards"][cid]["items"] if i["st"] == "head"] for L in (old, new)); rows = {}
    for i, j in zip(a, b): rows.setdefault(round(i["y"]), []).append((j["x"], j["w"], j["x"] - i["x"]))
    o = []
    for y, r in sorted(rows.items()):
        k = [(-60., 0.)]
        for n, (x, w, d) in enumerate(r): k += [(x - .4, d), (x + w + .4, d)]
        o.append((y, np.array([p[0] for p in k] + [r[-1][0] + r[-1][1] + 46.]), np.array([p[1] for p in k] + [0.])))
    return o


def light(im, k):
    """The light on the paper alone: ink and bars are closed over up and down (k: a little more than their height), then smoothed."""
    k = int(k) | 1; b = cv2.morphologyEx(im, cv2.MORPH_CLOSE, np.ones((k, 1), np.uint8), borderType=cv2.BORDER_REPLICATE); return cv2.GaussianBlur(b.astype(np.float32) + 1.5, (0, 0), 5)


def slide(im, S, old, new, lit=False, front=None):
    out = im.copy(); cam = S["cam"]; m = cam.mat(W / H)
    if front is not None and front <= 0: return out
    for sh in S["sheets"] if front is None else S["sheets"][-1:]:
        cid = sh["card"]; M = np.asarray(sh["M"], float); R = [(y, k, d * (1. if front is None else front)) for y, k, d in lines(old, new, cid)]; y0, y1 = R[0][0] - 42, R[-1][0] + 24; x1 = max(r[1][-1] for r in R) + 4; x1 = min(x1, old["CW"] - 2)
        q = np.array([(0., y0), (x1, y0), (x1, y1), (0., y1)], np.float32); X = np.c_[q[:, 0], -q[:, 1], np.zeros(4), np.ones(4)] @ M.T @ m.T
        if (X[:, 3] < 1).any(): continue
        p = np.c_[(X[:, 0] / X[:, 3] * .5 + .5) * W, (.5 - X[:, 1] / X[:, 3] * .5) * H].astype(np.float32); a, b = np.floor(p.min(0)).astype(int), np.ceil(p.max(0)).astype(int); a, b = np.maximum(a, 0), np.minimum(b, (W, H))
        if b[0] - a[0] < 4 or b[1] - a[1] < 4: continue
        h = cv2.getPerspectiveTransform(q, p); hi = np.linalg.inv(h); yy, xx = np.mgrid[a[1]:b[1], a[0]:b[0]].astype(np.float32); xx += .5; yy += .5
        w = hi[2, 0] * xx + hi[2, 1] * yy + hi[2, 2]; u, v = (hi[0, 0] * xx + hi[0, 1] * yy + hi[0, 2]) / w, (hi[1, 0] * xx + hi[1, 1] * yy + hi[1, 2]) / w; d = np.zeros_like(u); full = np.zeros_like(u)
        for n, (y, k, s) in enumerate(R):                                 # each line keeps its own slide over the height of its letters; between two lines one passes into the next
            up = y - 40 if n == 0 else (R[n - 1][0] + 11 + y - 35) / 2 - 1.5; dn = y + 22 if n == len(R) - 1 else (y + 11 + R[n + 1][0] - 35) / 2 + 1.5; e0, e1 = (6., 9.) if n == 0 else (3., 3.), (9., 9.) if n == len(R) - 1 else (3., 3.)
            g = Y.sm(up, up + e0[0], v) * (1 - Y.sm(dn - e1[0], dn, v)); d += g * np.interp(u, k, s)
        us = u - d; w1, w0 = h[2, 0] * us + h[2, 1] * v + h[2, 2], h[2, 0] * u + h[2, 1] * v + h[2, 2]
        dx = (h[0, 0] * us + h[0, 1] * v + h[0, 2]) / w1 - (h[0, 0] * u + h[0, 1] * v + h[0, 2]) / w0; dy = (h[1, 0] * us + h[1, 1] * v + h[1, 2]) / w1 - (h[1, 0] * u + h[1, 1] * v + h[1, 2]) / w0
        if lit:                                                           # a lamp's edge lies over the words: they slide, the light stays
            tall = 58 * np.median(np.abs(h[1, 1] / w0 - h[2, 1] * (h[1, 0] * u + h[1, 1] * v + h[1, 2]) / w0 ** 2)); P = light(im, tall); mx, my = (xx - .5 + dx).astype(np.float32), (yy - .5 + dy).astype(np.float32)
            gain = np.clip(P[a[1]:b[1], a[0]:b[0]] / cv2.remap(P, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .05, 20); q = cv2.remap(im.astype(np.float32), mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE) * gain
            out[a[1]:b[1], a[0]:b[0]] = np.where((np.abs(dx) + np.abs(dy) > 1e-3)[..., None], np.clip(q + .5, 0, 255).astype(np.uint8), out[a[1]:b[1], a[0]:b[0]]); continue
        out[a[1]:b[1], a[0]:b[0]] = np.where((np.abs(dx) + np.abs(dy) > 1e-3)[..., None], cv2.remap(im, (xx - .5 + dx).astype(np.float32), (yy - .5 + dy).astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), out[a[1]:b[1], a[0]:b[0]])
    return out


if __name__ == "__main__":
    shot, src = sys.argv[1:3]; scene, old, new, N = stage(shot)
    if "--still" in sys.argv:
        i = sys.argv.index("--still"); want = [int(v) for v in sys.argv[i + 1].split(",")]; o = []
        for n, im in Y.frames(src):
            if n not in want: continue
            S = scene(n / 24); q = slide(im, S, old, new, shot in LIT, FRONT[shot](n) if shot in FRONT else None); b = im.copy()
            for sh in S["sheets"] if shot not in FRONT else S["sheets"][-1:]:      # where the old words are expected, to see that camera and page are met
                for it in old["cards"][sh["card"]]["items"]:
                    if it["st"] != "head": continue
                    c = np.array([(it["x"], it["y"] + 2), (it["x"] + it["w"], it["y"] + 2)]); X = np.c_[c[:, 0], -c[:, 1], np.zeros(2), np.ones(2)] @ np.asarray(sh["M"], float).T @ S["cam"].mat(W / H).T
                    if (X[:, 3] > 1).all(): p = np.c_[(X[:, 0] / X[:, 3] * .5 + .5) * W, (.5 - X[:, 1] / X[:, 3] * .5) * H].astype(int); cv2.line(b, tuple(map(int, p[0])), tuple(map(int, p[1])), (90, 255, 90), 2)
            o.append(np.hstack([cv2.resize(v, (790, 444), interpolation=cv2.INTER_AREA) for v in (b, q)]))
        cv2.imwrite(sys.argv[i + 2], np.vstack(o)[..., ::-1], [1, 92]); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "11", "-preset", "fast",
                           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", sys.argv[3]], stdin=subprocess.PIPE)
    for n, im in Y.frames(src): ff.stdin.write(slide(im, scene(n / 24), old, new, shot in LIT, FRONT[shot](n) if shot in FRONT else None).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
