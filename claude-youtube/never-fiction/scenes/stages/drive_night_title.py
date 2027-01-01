"""The title, 0.07a, filmed from a street picture that is wider than the frame, so that the picture's own border never comes in:

    OVER=1.15 ... scenes/shoot.py -- drive_night title out/stages/drive_night/wide/final_title_mist_wide.png --res 1472x720 --deliver 2208x1080 ...
    OVER=1.15 GHOST=her ...                          out/stages/drive_night/wide/final_title_mist_back_wide.png

    <gfx python> scenes/stages/drive_night_title.py crop                              # the middle of each, as the street always was: wide/final_title_mist.png ...
    <gfx python> scenes/stages/drive_night_title.py still SECOND out.png [--size 960x540] [--from DIR]
    <gfx python> scenes/stages/drive_night_title.py final [out.mp4]                   # 0.07a whole, in turns (gfx/long.sh)

Letters, mist, light, move, length and print are those of gfx/title.py, which stays as it is. Here the camera of tools/dolly.py gets the wide picture
and hands back the same frame as before. And the weeds: a blade is thinner than a sample, so cut out by itself it breaks into black dots as the
camera moves. Every tuft stands at one distance instead, and each of its blades is cut a little wider than it is, without gaps.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "gfx"), str(ROOT / "gfx/table"), str(ROOT / "edit"), str(ROOT.parent / "521-days-missing" / "tools")]
import cv2  # noqa: E402
import numpy as np  # noqa: E402

WIDE = ROOT / "out/stages/drive_night/wide"
SIDE = 144                                                                                   # the margin on either side, pixels of 1920
ZOOM = 14.0                                                                                  # the frame is this much closer than the picture, as the approved clip has it
EYE, SHIFT = .55, .090                                                                        # the camera's height (m), its lens shift in widths of the frame


SPECK = (1666, 476, 1692, 504)                                                  # in the wide picture

def crop():
    """The middle of the wide pictures and of their depth, under the names the film knows."""
    import depth as E
    import subprocess, ast, grain
    g = next(ast.literal_eval(n.value) for n in ast.parse((ROOT / "scenes/shoot.py").read_text()).body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "GRADE")
    for tag in ("", "_back"):
        a = WIDE / f"final_title_mist{tag}_wide"
        if not a.with_suffix(".png").exists():
            print("not there yet:", a.name); continue
        p = cv2.imread(str(a.with_suffix(".png")))
        x0, y0, x1, y1 = SPECK; q = p[y0:y1, x0:x1]; b = q.max(2)                            # the lamp's mirror in a far pane: a white speck that hangs in the mist
        k = cv2.dilate((b.astype(int) - int(np.median(b)) > 14).astype(np.uint8), np.ones((3, 3), np.uint8))
        if k.any(): p[y0:y1, x0:x1] = cv2.inpaint(q, k, 4, cv2.INPAINT_TELEA); cv2.imwrite(str(a.with_suffix(".png")), p)
        m = (p.shape[1] - 1920) // 2; assert m == SIDE and p.shape[0] == 1080, p.shape
        o = WIDE / f"final_title_mist{tag}"; cv2.imwrite(str(o.with_suffix(".png")), p[:, m:-m])
        w = np.load(f"{a}.depth.npz")["w"]; n = (w.shape[1] - 3840) // 2; assert n == 2 * SIDE, w.shape; np.savez_compressed(f"{o}.depth.npz", w=w[:, n:-n])
        j = json.load(open(f"{a}.depth.json")); k = (1920 + 2 * SIDE) / 1920; j.update(camera=o.name, resolution=[3840, 2160], sensor_mm=36.0, shift_y=round(j["shift_y"] * k, 5)); json.dump(j, open(f"{o}.depth.json", "w"), indent=1)
        v = cv2.cvtColor(p[:, m:-m], cv2.COLOR_BGR2RGB)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(o.with_suffix(".png")), "-vf", g, str(o) + "_graded.png"], check=True)
        q = cv2.imread(str(o) + "_graded.png")[..., ::-1] @ np.array((.2126, .7152, .0722)); print(f"{o.name}: graded luma mean {q.mean():.1f}, under 12: {(q < 12).mean() * 100:.0f} %, {v.shape}")


def tufts(z, f, top):
    """The depth with every tuft of weeds in one plane. f: the lens in samples; top: how far the horizon lies above the picture's middle (samples)."""
    H, K = z.shape; k = f / 3733.0; w = np.where(z > 0, 1 / np.maximum(z, 1e-3), 0).astype(np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]; high = EYE - (yy - (H / 2 + top)) / f * np.where(z > 0, z, 0)      # above the road (m); the horizon lies `top` below the middle
    n = max(5, int(17 * k) | 1); flat = cv2.morphologyEx(w, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))
    b = (w > flat * 1.012) & (high > .01) & (high < .42) & (z > 0) & (z < 9.5)
    b = cv2.morphologyEx(b.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * k) | 1,) * 2))
    c, lab, st, _ = cv2.connectedComponentsWithStats(b); keep = st[:, cv2.CC_STAT_AREA] > 25 * k * k; keep[0] = False; b = keep[lab]
    if not b.any(): return z, b
    e = lambda q, r: cv2.dilate(q, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * k) | 1,) * 2))
    card = e(b.astype(np.uint8), 5) > 0                                                     # close round every blade: more of the ground with it, and a tuft before a shadow shows its card
    m = b.astype(np.float32); s = 22 * k; near = cv2.GaussianBlur(w * m, (0, 0), s) / np.maximum(cv2.GaussianBlur(m, (0, 0), s), 1e-5)
    solid = (flat > near * 1.03) & (high > .0)                                              # a wheel, a wall that stands before the weeds keeps its place
    o = np.where(card & ~solid & (near > 0), near, w); return np.where(o > 2e-6, 1 / np.maximum(o, 2e-6), 0).astype(np.float32), card


def film(base):
    """gfx/title.py with the wide camera."""
    import dolly as D
    import depth as E
    import title as T
    T.PLATE = base / "final_title_mist.png"; plain = D.Dolly; ring = {}
    turn = iter((("front", 0), ("back", 0), ("back", 0), ("back", 1), ("front", 1)) if (base / "final_title_mist_back.png").exists() else (("front", 0), ("front", 1)))      # the order in which title.py asks for them; 1: a mask

    def load(found, size):
        z, meta = E_load(found, size); f = meta["lens_mm"] / meta["sensor_mm"] * size[0] * 2; return tufts(z, f, SHIFT * 36 / 35 * f)[0], meta
    E_load, E.load = E.load, load

    def outer(kind, size):
        """Picture and depth as wide as they were rendered; where there is no wide one, the border drawn out as before."""
        if (kind, size) not in ring:
            a = WIDE / f"final_title_mist{'_back' if kind == 'back' else ''}_wide"; g = round(SIDE * size[0] / 1920); ring[kind, size] = None
            if base == WIDE and a.with_suffix(".png").exists():
                W = (size[0] + 2 * g, size[1]); p = cv2.imread(str(a.with_suffix(".png")))[..., ::-1]; ring[kind, size] = (cv2.resize(p, W, interpolation=cv2.INTER_AREA) if p.shape[1] != W[0] else p, E.load(["near", f"{a}.depth.npz"], W)[0])
        return ring[kind, size]

    class Wide(plain):
        def __init__(s, rgb, z, meta, move, gl=None, first=None, **k):
            kind, mask = next(turn); h, w = rgb.shape[:2]; s.g = g = round(SIDE * w / 1920); o = outer(kind, (w, h)); W = w + 2 * g
            a = np.ascontiguousarray(cv2.copyMakeBorder(rgb, 0, 0, g, g, cv2.BORDER_REPLICATE)); Z = cv2.copyMakeBorder(z, 0, 0, 2 * g, 2 * g, cv2.BORDER_REPLICATE)
            if o is not None:
                Z[:, :2 * g], Z[:, -2 * g:] = o[1][:, :2 * g], o[1][:, -2 * g:]
                if not mask: a[:, :g], a[:, -g:] = o[0][:, :g], o[0][:, -g:]
            hx, hy = move["hold"]; move = dict(move, hold=[(hx * (2 * w - 1) + 2 * g) / (2 * W - 1), hy], frame=ZOOM); meta = dict(meta, sensor_mm=meta["sensor_mm"] * W / w)
            super().__init__(a, Z, meta, move, gl=gl, first=first, **k); s.inner = w

        def frame(s, u, pic=None): return super().frame(u, pic)[:, s.g:s.g + s.inner]
        def points(s, u, xy, z): return super().points(u, np.asarray(xy, np.float64) + (s.g, 0), z) - (s.g, 0)
    D.Dolly = Wide; part = T.part
    def shifted(D_, box): g = round(SIDE * (box[2] - box[0]) / (T.BOX[2] - T.BOX[0])); return part(D_, [box[0] + g, box[1], box[2] + g, box[3]])
    T.part = shifted
    return T


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    if a[0] == "crop": crop(); raise SystemExit
    T = film(Path(opt("--from", str(WIDE))).resolve()); size = tuple(int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "still":
        t = T.Title(size)
        for s, o in zip(a[1].split(","), a[2].split(",")): T.printed(t.frame(float(s)), o)
    elif a[0] == "stretch":                                                                  # stretch A B: only the pieces from picture A to picture B (multiples of 12), so that two can be drawn side by side; "final" joins them
        import builtins
        A, B = int(a[1]), int(a[2]); t = T.Title(size); tmp = ROOT / "out/gfx/parts/clips_0.07a"; old = tmp / f"p{A - 12:05d}.mp4"
        if old.exists():                                                                     # the picture before this stretch once more: it has to be the one that is there
            last = lambda f: (lambda c: [c.read()[1] for _ in range(12)][-1])(cv2.VideoCapture(str(f)))
            pic = t.frame((A - 1) / T.F.FPS); o = tmp / f"again_{A - 1}.mp4"                  # through the same print, grain and coding: twelve times the same picture, so that the twelfth has the twelfth grain
            r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(T.F.FPS), "-i", "-", "-vf", T.grade(t.frame(5.5)).replace("{seed}", str(1000 + A - 12)) + ",scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(o)], input=pic.tobytes() * 12, check=True)
            x, y = last(old).astype(np.float32), last(o).astype(np.float32); o.unlink(); g = lambda q, k: cv2.GaussianBlur(q, (0, 0), k); e = np.abs(g(x, 3) - g(y, 3)); m = g(x, 12) - g(y, 12)
            print(f"0.07a picture {A - 1} again: differs by {e.mean():.2f} of 255 in the mean, {np.percentile(e, 99.9):.1f} at most; broad areas {m.mean():+.2f}, {np.percentile(np.abs(m), 99.9):.2f} at most", flush=True)
            if e.mean() > .5 or np.percentile(np.abs(m), 99.9) > 1.2: raise SystemExit("the picture is not the same any more: draw all of them anew")
        def steps(*q):
            if len(q) < 3: yield from builtins.range(*q); return
            yield from builtins.range(A, B, q[2])
            raise SystemExit(0)
        T.F.range = steps; T.F.clip(lambda s, w, h, i: t.frame(s), T.SECONDS + 1.0, ROOT / "out/clips/0.07a.mp4", size, vf=T.grade(t.frame(5.5)))
    elif a[0] == "final":
        out = Path(a[1]) if len(a) > 1 and a[1].endswith(".mp4") else ROOT / "out/clips/0.07a.mp4"; t = T.Title(size); T.F.clip(lambda s, w, h, i: t.frame(s), T.SECONDS + 1.0, out, size, vf=T.grade(t.frame(5.5)))
