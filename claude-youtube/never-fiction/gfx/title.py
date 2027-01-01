"""The film's title, 0.07: letters standing in the mist behind the hedge, in the light of the street lamp beside them. The near tree is their
axis: THE and THAT end at its trunk, MURDER, WAS NEVER and FICTION begin there, so it covers none of them. Mist lies round their feet; at first
it covers them, then it moves off.

    <gfx python> gfx/title.py final 0.07a                       # out/clips/0.07a.mp4, graded, as long as design/shotplan.json says and one second more
    <gfx python> gfx/title.py still SECOND out.png [--size 960x540]
    <gfx python> gfx/title.py clip  out.mp4 [--size 960x540] [--from 0] [--to 6.5]

It works on the finished street without words, as Blender writes it (PLATE: the film's print and grain go on here, over picture and letters
together), and on its depth, which stands beside it (edit/depth.py reads it). The camera is the one of the earlier film's tools/dolly.py. The
letters are drawn with that same camera in every frame, at their own place in the street: what stands nearer covers them.
"""
import ast
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
import skia
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE / "table"), str(ROOT / "edit"), str(ROOT.parent / "521-days-missing" / "tools")]
import film as F  # noqa: E402
from prints import font  # noqa: E402

PLATE = ROOT / "out/stages/drive_night/final_title_mist.png"
ROWS = [("THE", "MURDER"), ("THAT", "WAS NEVER"), ("", "FICTION")]        # left of the trunk, right of it
# where the block stands: the foot of its last row at the trunk (picture, 0..1), how far off (m), a capital's height (m), how far it turns
# away (degrees, its right end further off), the free strip for the trunk (half of it, of a capital), from row to row, between letters
PUT = dict(at=(.6712, .5510), far=17.5, cap=.370, turn=13.0, gap=.50, lead=1.56, track=.086, thick=.060, weight=650)
LAMP = dict(post=(.9047, .7175), high=5.45)                                # the foot of the lamp post in the picture; its light over the camera's height (m)
COLD, SHADE, MIST = np.array((.835, .935, 1.0), np.float32), np.array((.060, .078, .092), np.float32), np.array((.300, .368, .405), np.float32)
SHIFT = .090                                                                # the camera's lens is shifted up by this much of its width
MOVE = {"truck": -.40, "hold": [.45, .55]}
OFF = (.25, 2.3)                                                           # when the mist moves off them (s)
SECONDS = next(q["sec"] for q in json.loads((ROOT / "design/shotplan.json").read_text())["shots"] if q["id"] == "0.07a")


def grade():
    """The film's print, read from scenes/shoot.py (which only Blender can import); its grain moves here."""
    t = ast.parse((ROOT / "scenes" / "shoot.py").read_text()); g = next(ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "GRADE")
    return g.replace("noise=alls", "noise=all_seed={seed}:alls").replace("allf=u", "allf=t+u")


def setting(px=200):
    """The rows as a picture: how much of each sample is letter. px = a capital's height. Returns it and where the block's origin lies in it
    (the trunk's axis, the foot of the last row)."""
    f = font("serif", 100, PUT["weight"]); cap = -f.getBounds([f.unicharToGlyph(ord("H"))])[0].top(); f = font("serif", 100 * px / cap, PUT["weight"]); tr = PUT["track"] * px; rows = []
    def line(text):
        x, o = 0.0, []
        for a, b in zip(text, text[1:] + " "): o.append((a, x)); x += f.measureText(a + b) - f.measureText(b) + tr
        return o, x - tr
    for i, (a, b) in enumerate(ROWS):
        y = -(len(ROWS) - 1 - i) * PUT["lead"] * px; (A, wa), (B, wb) = line(a) if a else ([], 0.0), line(b); rows += [(c, x - wa - PUT["gap"] * px, y) for c, x in A] + [(c, x + PUT["gap"] * px, y) for c, x in B]
    pad = px * .6; x0, x1 = min(x for _, x, _ in rows) - pad, max(x for _, x, _ in rows) + px * 1.1 + pad; y0, y1 = min(y for *_, y in rows) - px - pad, pad; W, H = round(x1 - x0), round(y1 - y0); s = skia.Surface.MakeRasterN32Premul(W, H); c = s.getCanvas(); c.clear(0); k = skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)
    for ch, x, y in rows: c.drawString(ch, x - x0, y - y0, f, k)
    return s.toarray()[..., 3].astype(np.float32) / 255, px, (-x0, -y0)


def drift(w, h, seed):
    """Soft cloud, 0..1, that joins at its right and left ends."""
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); s = 0
    for k, a in ((3, 1.0), (6, .55), (13, .28), (27, .13)):
        q = r.standard_normal((max(3, round(k * h / w * 1.9) + 2), k)).astype(np.float32); m = cv2.resize(np.tile(q, (1, 3)), (w * 3, h), interpolation=cv2.INTER_CUBIC)[:, w:2 * w]; o += a * m; s += a * a
    return np.clip(.5 + .4 * o / math.sqrt(s), 0, 1)


class Title:
    def __init__(s, size=(1920, 1080), still=False):
        import depth as E
        import dolly as D
        s.w, s.h = size; a = cv2.imread(str(PLATE))[..., ::-1]; s.plate = a = cv2.resize(a, size, interpolation=cv2.INTER_AREA) if a.shape[1] > s.w else a.copy(); found = E.find(str(PLATE), "title"); assert found or still, "the depth of the street is not there yet"
        s.f = 35 / 36 * s.w; s.ink, s.px, s.o = setting(); z = None
        if found: z, meta = E.load(found, size); s.f = meta["lens_mm"] / meta["sensor_mm"] * s.w
        x, y = PUT["at"]; s.P0 = s.true(x * s.w, y * s.h, PUT["far"]); t = math.radians(PUT["turn"]); s.along, s.up, s.n = np.array((math.cos(t), 0, math.sin(t))), np.array((0, 1.0, 0)), np.array((math.sin(t), 0, -math.cos(t)))
        gx, gy = LAMP["post"][0] * s.w, LAMP["post"][1] * s.h; far = .55 / ((gy - s.h / 2) / s.f - SHIFT * s.w / s.f); s.lamp = np.array(((gx - s.w / 2) / s.f * far, LAMP["high"], far)); s.face = s.light(); s.a = s.m = None; s.mask = s.before(z)
        if z is not None: s.a = D.Dolly(a, z, meta, MOVE); s.m = D.Dolly(np.ascontiguousarray(np.repeat((s.mask * 255 + .5).astype(np.uint8)[..., None], 3, -1)), z, meta, MOVE, gl=s.a.c, first=s.a)
        s.cloud = [drift(1024, 400, k) for k in (11, 12)]; q = s.spot(0, 0)[0], s.spot(0, 1)[0]; print(f"title: lamp {far:.1f} m off, a capital {np.linalg.norm(q[1] - q[0]) * 1920 / s.w:.0f} px of 1920 at the trunk, {s.ink.shape}, depth {'yes' if found else 'not yet'}", flush=True)

    # ---- places: right, up, forward from the camera, metres
    def true(s, x, y, z): return np.array(((x - s.w / 2) / s.f * z, -((y - s.h / 2) / s.f - SHIFT * s.w / s.f) * z, z))
    def where(s, u, v, back=0.0): return s.P0 + s.along * (u * PUT["cap"]) + s.up * (v * PUT["cap"]) - s.n * back

    def spot(s, u, v, back=0.0, at=.5):
        """Where a place of the block (u along it, v up it, in capitals) is in the picture at moment `at` of the move."""
        P = s.where(u, v, back); xy = np.array([[P[0] / P[2] * s.f + s.w / 2, -P[1] / P[2] * s.f + SHIFT * s.w + s.h / 2]]); return s.a.points(at, xy, np.array([P[2]]))[0] if getattr(s, "a", None) else xy[0], P[2]

    def light(s):
        """The letters' fronts under the street lamp: round edges, each part as far from the lamp as it is."""
        H, W = s.ink.shape; m = (s.ink > .5).astype(np.uint8); d = cv2.distanceTransform(m, cv2.DIST_L2, 5); b = s.px * .034; k = np.clip(d / b, 0, 1); z = cv2.GaussianBlur(b * .95 * np.sqrt(1 - (1 - k) ** 2), (0, 0), s.px * .008); gy, gx = np.gradient(z); q = 1 / np.sqrt(gx * gx + gy * gy + 1)
        N = (-gx * q)[..., None] * s.along + (gy * q)[..., None] * s.up + q[..., None] * s.n; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); P = s.P0 + ((xx - s.o[0]) / s.px * PUT["cap"])[..., None] * s.along + ((s.o[1] - yy) / s.px * PUT["cap"])[..., None] * s.up
        L = s.lamp - P; r = np.linalg.norm(L, axis=-1); L = L / r[..., None]; e = np.clip((N * L).sum(-1), 0, 1); base = np.clip(L @ s.n, 0, 1); near = np.linalg.norm(s.lamp - s.where(7.5, 3.6)); fall = (near / r) ** .75
        V = -P / np.linalg.norm(P, axis=-1, keepdims=True); h = L + V; h /= np.linalg.norm(h, axis=-1, keepdims=True); gl = np.clip((N * h).sum(-1), 0, 1) ** 30; old = .5 + (cv2.GaussianBlur(np.random.default_rng(7).standard_normal((H, W)).astype(np.float32), (0, 0), s.px * .16) * s.px * .16 * 3.5).clip(-1, 1) * .5
        return ((.10 + (.42 * e + 1.02 * base) * fall) * (.93 + .12 * old) + .08 * gl * fall).astype(np.float32)[..., None] * COLD

    def before(s, z):
        """What of the street stands nearer than the letters: 1 where it covers them."""
        if z is None:                                       # only until the depth is there: the trunk and the hedge, by hand
            m = np.zeros((1080, 1920), np.uint8); cv2.fillPoly(m, [np.array([(1281, 0), (1292, 0), (1292, 400), (1300, 712), (1279, 712), (1278, 420)])], 255); cv2.fillPoly(m, [np.array([(1112, 620), (1240, 616), (1420, 612), (1695, 610), (1700, 780), (1100, 800)])], 255); return cv2.resize(cv2.GaussianBlur(m, (0, 0), .8), (s.w, s.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        H, W = z.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx = ((xx + .5) / W * s.w - s.w / 2) / s.f; t = math.tan(math.radians(PUT["turn"])); own = (s.P0[2] - t * s.P0[0]) / (1 - t * dx); return cv2.resize(((z > 0) & (z < own - .25)).astype(np.float32), (s.w, s.h), interpolation=cv2.INTER_AREA)

    def lay(s, pic, at, back=0.0, k=2):
        """A picture of the block put where the block stands."""
        H, W = s.ink.shape; c = [(-s.o[0], s.o[1]), (W - s.o[0], s.o[1]), (W - s.o[0], s.o[1] - H), (-s.o[0], s.o[1] - H)]; q = np.array([s.spot(u / s.px, v / s.px, back, at)[0] for u, v in c]); src = np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32) - .5; scale = np.linalg.norm(src[3] - src[0]) / np.linalg.norm(q[3] - q[0]) / k
        if scale > 1.2: pic = cv2.GaussianBlur(pic, (0, 0), .40 * scale)
        return cv2.resize(cv2.warpPerspective(pic, cv2.getPerspectiveTransform(src, (q * k - .5).astype(np.float32)), (s.w * k, s.h * k), flags=cv2.INTER_LINEAR), (s.w, s.h), interpolation=cv2.INTER_AREA)

    def frame(s, t, seconds=None):
        """The finished frame at second t, before the print (8 bit RGB)."""
        u_ = t / (seconds or SECONDS + 1.0); o = (s.a.frame(u_) if s.a else s.plate).astype(np.float32) / 255; cover = s.m.frame(u_)[..., 0].astype(np.float32) / 255 if s.m else s.mask; yy, xx = np.mgrid[0:s.h, 0:s.w].astype(np.float32); K = s.w / 1920
        lx, ly = s.w * .945, -s.h * .06; near = np.exp(-np.hypot(xx - lx, (yy - ly) * .8) / (s.w * .34)); haze = MIST * (.42 + 1.15 * near)[..., None]                      # the mist is as bright as the lamp makes it there
        a = s.lay(s.ink, u_); face = s.lay(np.dstack([s.face * s.ink[..., None], s.ink]), u_); face = face[..., :3] / np.maximum(face[..., 3:], 1e-3)
        # their own shadow in the lit mist, away from the lamp
        q = cv2.resize(a, (s.w // 2, s.h // 2), interpolation=cv2.INTER_AREA); c = np.array((lx, ly)) / 2; sh = 0
        for i in range(14): g = 1 + .020 * (i + 1); sh = sh + cv2.warpAffine(q, np.array([[g, 0, c[0] * (1 - g)], [0, g, c[1] * (1 - g)]], np.float32), (s.w // 2, s.h // 2)) * (1 - i / 14)
        sh = cv2.resize(cv2.GaussianBlur(sh / 7.5, (0, 0), 3.0 * K), (s.w, s.h)); o = o * (1 - (.20 * np.clip(sh, 0, 1) * (1 - a) * (1 - cover))[..., None])
        # the letters, from their backs to their fronts
        v = (1 - cover)[..., None]; n = 6; keep = .80                                                                                              # how much of them comes through the mist between us
        for i in range(n, 0, -1): b = (s.lay(s.ink, u_, PUT["thick"] * i / n) * .96)[..., None] * v; o = o * (1 - b) + b * (SHADE * keep + haze * .30 * (1 - keep))
        b = a[..., None] * v; o = o * (1 - b) + b * (face / (1 + .45 * face) * 1.55 * keep + haze * (1 - keep)); glow = a[..., None] * face * v; o = o + (.10 * cv2.GaussianBlur(glow, (0, 0), 7 * K) + .07 * cv2.GaussianBlur(glow, (0, 0), 26 * K))
        # mist in front of them: a low pool round their feet, and at first a bank that covers them
        foot = s.spot(0, 0, 0, u_)[0]; cap = PUT["cap"] / s.P0[2] * s.f; low = (yy - foot[1]) / cap; fl = lambda c, v0, sx, sy, oy: cv2.remap(c, np.mod((xx / s.w * sx + v0 * t) * c.shape[1], c.shape[1] - 1), np.clip((yy / s.h * sy + oy), 0, 1) * (c.shape[0] - 1), cv2.INTER_LINEAR)
        n1, n2 = fl(s.cloud[0], .010, .85, .9, .0), fl(s.cloud[1], .017, 1.35, 1.2, -.1); cl = .55 * n1 + .45 * n2; side_ = np.clip((xx / s.w - .525) / .07, 0, 1) * np.clip((1.02 - xx / s.w) / .10, 0, 1); side_ = side_ * side_ * (3 - 2 * side_)
        pool = np.clip((low + .66 + 1.9 * (cl - .5)) / 1.0, 0, 1); pool = pool * pool * (3 - 2 * pool) * np.clip((2.8 - low) / 1.7, 0, 1) * (.48 + .62 * cl); g = F.ease(*OFF, t); bank = (1 - g) * np.clip((low + 5.6) / 1.6, 0, 1) * np.clip((2.6 - low) / 1.6, 0, 1) * np.clip(.62 + .9 * (cl - .5) + .36 * (1 - g), 0, .97); m = 1 - (1 - np.clip(pool, 0, .88)) * (1 - bank); m = (m * side_ * (1 - cover))[..., None]
        o = o * (1 - m) + m * haze * (1.42 + 1.3 * (cl[..., None] - .45))
        return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


def printed(a, path, seed=1):
    raw = str(path) + ".raw.png"; Path(path).parent.mkdir(parents=True, exist_ok=True); cv2.imwrite(raw, a[..., ::-1]); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-vf", grade().format(seed=seed), str(path)], check=True); os.remove(raw); print("wrote", path)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; size = tuple(int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "still": printed(Title(size, True).frame(float(a[1])), a[2])
    elif a[0] == "final": T = Title(); F.clip(lambda t, w, h, i: T.frame(t), SECONDS + 1.0, ROOT / "out/clips/0.07a.mp4", size, vf=grade())
    else: T = Title(size); t0, t1 = float(opt("--from", 0)), float(opt("--to", SECONDS)); F.clip(lambda t, w, h, i: T.frame(t), t1 - t0, a[1], size, t0, vf=grade())
