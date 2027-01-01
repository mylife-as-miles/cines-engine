"""The film's title, 0.07: small letters standing low on the wet pavement beside her car. At first they are only dark shapes on the ground.
Then a window lights somewhere across the road, the one whose gold lies in her car's glass: it falls on the slabs and on the words in it.

    <gfx python> gfx/title.py still PLATE.png DEPTH_DIR SECOND out.png [--cam title] [--size 1920x1080]
    <gfx python> gfx/title.py clip  PLATE.png DEPTH_DIR out.mp4 [--seconds 6.5] [--move '{"truck": -0.4, "hold": [0.3, 0.6]}'] [--size 1920x1080]

PLATE.png is the finished street without words, as Blender writes it (not the graded copy: the film's grade and grain go on here, over
picture and letters together). DEPTH_DIR holds <cam>.depth.json and the depth beside it (the last film's scenes/depth.py makes them).
The camera is the one of tools/dolly.py: the letters are drawn with the same camera in every frame, so they stand on the ground.
"""
import ast
import json
import math
import sys
from pathlib import Path
import cv2
import numpy as np
import skia
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "table"), str(HERE.parents[1] / "521-days-missing" / "tools")]
import dolly as D  # noqa: E402
import film as F  # noqa: E402
from prints import font  # noqa: E402

TEXT = "THE MURDER THAT WAS NEVER FICTION"
# the row: where its first letter stands (picture, 0..1), how high a capital is (m), how far the row turns away from the picture (degrees,
# its right end further off), the space between letters (of the cap height)
ROW = dict(at=(.085, .890), cap=.092, turn=7.0, track=.085, thick=.014, weight=640)
LIT = (.55, 1.9)                                             # when the window lights, and when it is all there (s)
GOLD, COLD, DARK = np.array((1.0, .735, .430), np.float32), np.array((.46, .56, .62), np.float32), np.array((.060, .074, .084), np.float32)
SECONDS = 6.5
MOVE = {"truck": -.40, "hold": [.30, .60]}


def grade():
    """The film's print, read from scenes/shoot.py (which only Blender can import); its grain moves here."""
    t = ast.parse((HERE.parent / "scenes" / "shoot.py").read_text()); g = next(ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "GRADE")
    return g.replace("noise=alls", "noise=all_seed={seed}:alls").replace("allf=u", "allf=t+u")


def raster(text, track, weight, px=220):
    """The row of letters as a picture: how much of each sample is letter. Cap height = px. Returns it, the width of a cap height, the foot."""
    f = font("serif", 100, weight); cap = -f.getBounds([f.unicharToGlyph(ord("H"))])[0].top(); f = font("serif", 100 * px / cap, weight); x, place = 0.0, []
    for a, b in zip(text, text[1:] + " "):
        place.append(x); x += f.measureText(a + b) - f.measureText(b) + track * px
    pad = round(px * .5); W, H = round(x - track * px) + 2 * pad, px + 2 * pad; s = skia.Surface.MakeRasterN32Premul(W, H); c = s.getCanvas(); c.clear(0); k = skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)
    for ch, q in zip(text, place): c.drawString(ch, pad + q, pad + px, f, k)
    return s.toarray()[..., 3].astype(np.float32) / 255, px, pad


class Title:
    def __init__(s, plate, where, cam="title", move=None, size=(1920, 1080), text=TEXT, row=None):
        s.w, s.h = size; a = cv2.imread(str(plate))[..., ::-1]; s.row = {**ROW, **(row or {})}
        if a.shape[1] != s.w: a = cv2.resize(a, size, interpolation=cv2.INTER_AREA if a.shape[1] > s.w else cv2.INTER_CUBIC)
        z, meta = D.load(where, cam)
        if z.shape[1] != s.w * D.SS: w = cv2.resize(D.inv(z), (s.w * D.SS, s.h * D.SS), interpolation=cv2.INTER_NEAREST); z = np.where(w > 2e-6, 1 / w, 0).astype(np.float32)
        s.z, s.meta, s.f = z, meta, meta["lens_mm"] / meta["sensor_mm"] * s.w; s.plate = a.copy(); s.ink, s.px, s.pad = raster(text, s.row["track"], s.row["weight"])
        s.stand(); s.near = s.window(a); mv = {**MOVE, **(move or {})}; s.a = D.Dolly(a, z, meta, mv); s.b = D.Dolly(s.near, z, meta, mv, gl=s.a.c, first=s.a)
        blur = meta.get("fstop") and meta.get("focus_m"); fl = meta["lens_mm"] / 1000; zm = float(np.mean([s.corner(0, 0)[2], s.corner(1, 0)[2]])); s.soft = (fl * fl / meta["fstop"] / max(meta["focus_m"] - fl, 1e-3) / (meta["sensor_mm"] / 1000) * s.w / 4 * abs(1 - meta["focus_m"] / zm)) if blur else 0.0
        print(f"title: a capital {s.row['cap'] * s.f / zm:.0f} px, {zm:.2f} m away, row {np.linalg.norm(s.corner(1, 0) - s.corner(0, 0)):.2f} m long, lens blur {s.soft:.2f} px, zoom {s.a.zoom:.3f}", flush=True)

    def ray(s, x, y): return np.array([(x - s.w / 2) / s.f, (y - s.h / 2) / s.f, 1.0])

    def stand(s):
        """The ground under the row, from the set's own depth: a plane through the pavement there."""
        x0, y0 = s.row["at"][0] * s.w, s.row["at"][1] * s.h; xs, ys = np.meshgrid(np.linspace(x0, s.w * .72, 60), np.linspace(y0 - .035 * s.h, y0 + .05 * s.h, 14)); z = s.z[(ys * D.SS).astype(int).clip(0, s.z.shape[0] - 1), (xs * D.SS).astype(int).clip(0, s.z.shape[1] - 1)]
        ok = z > 0; P = np.stack([(xs - s.w / 2) / s.f, (ys - s.h / 2) / s.f, np.ones_like(xs)], -1)[ok] * z[ok][:, None]; A = np.c_[P[:, 0], P[:, 2], np.ones(len(P))]; k = np.ones(len(P), bool)
        for _ in range(6): c = np.linalg.lstsq(A[k], P[k, 1], rcond=None)[0]; r = np.abs(A @ c - P[:, 1]); k = r < max(2.5 * np.median(r[k]), .004)
        s.ground = c; d = s.ray(x0, y0); t = c[2] / (d[1] - c[0] * d[0] - c[1] * d[2]); s.at = d * t; a = math.radians(s.row["turn"]); q = np.array([math.cos(a), 0, math.sin(a)]); q[1] = c[0] * q[0] + c[1] * q[2]; s.along = q / np.linalg.norm(q); s.up = np.array([0, -1.0, 0]); s.off = np.cross(s.along, s.up)
        if s.off[2] < 0: s.off = -s.off                      # away from the camera
        s.long = (s.ink.shape[1] - 2 * s.pad) / s.px * s.row["cap"]; print(f"ground: {k.mean() * 100:.0f}% of the samples lie in one plane, slope {c[0]:+.3f} {c[1]:+.3f}", flush=True)

    def corner(s, u, v, back=0.0, flip=False):
        """A place of the row (u along it, v up, in cap heights) as right, down, forward from the first camera (m)."""
        return s.at + s.along * (u * s.long) + s.up * (v * s.row["cap"] * (-1 if flip else 1)) + s.off * back

    def window(s, a):
        """The same pavement with the window's light on it: it falls where the words stand, long and soft-edged, on the ground only."""
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype(np.float32); z = cv2.resize(s.z, (s.w, s.h), interpolation=cv2.INTER_AREA); P = np.stack([(xx - s.w / 2) / s.f * z, (yy - s.h / 2) / s.f * z, z], -1); c = s.ground
        floor = np.exp(-(np.abs(P[..., 1] - (c[0] * P[..., 0] + c[1] * P[..., 2] + c[2])) / .035) ** 2) * (z > 0); d = P - s.at; u = d @ s.along / s.long; v = d @ s.off; edge = lambda x, lo, hi, e: np.clip((x - lo) / e, 0, 1) * np.clip((hi - x) / e, 0, 1)
        m = edge(u, -.16, 1.14, .22) * edge(v, -.95, 1.55, .75); m = m * m * (3 - 2 * m); bar = 1 - .55 * np.exp(-((u - .50 + .06 * v) / .022) ** 2); m = m * bar * floor
        L = F.untone(a.astype(np.float32) / 255, sat=1.0, lift=0.0); g = cv2.GaussianBlur(L.mean(-1), (0, 0), s.w * .012); tex = np.clip(L.mean(-1) / np.maximum(g, 1e-3), .35, 2.2)[..., None]; s.pool = m
        return (np.clip(F.tone((L + .052 * tex * GOLD ** 2.2 * m[..., None]).astype(np.float32), sat=1.0, lift=0.0), 0, 1) * 255 + .5).astype(np.uint8)

    def lay(s, u_, back, flip, pic):
        """A picture of the row (same size as the raster) put where the row stands, seen by the camera at u_. Twice the size, then halved."""
        W, H = s.ink.shape[1], s.ink.shape[0]; e = s.pad / s.px; lx = e * s.row["cap"] / s.long; P = np.array([s.corner(-lx, 1 + e, back, flip), s.corner(1 + lx, 1 + e, back, flip), s.corner(1 + lx, -e, back, flip), s.corner(-lx, -e, back, flip)])
        xy = P[:, :2] / P[:, 2:] * s.f + np.array([s.w, s.h]) / 2; q = s.a.points(u_, xy, P[:, 2]); k = 2; src = np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32) - .5
        scale = max(1.0, np.linalg.norm(src[1] - src[0]) / np.linalg.norm(q[1] - q[0]) / k); pic = cv2.GaussianBlur(pic, (0, 0), .42 * scale) if scale > 1.1 else pic
        return cv2.resize(cv2.warpPerspective(pic, cv2.getPerspectiveTransform(src, (q * k - .5).astype(np.float32)), (s.w * k, s.h * k), flags=cv2.INTER_LINEAR), (s.w, s.h), interpolation=cv2.INTER_AREA)

    def frame(s, t, seconds=SECONDS):
        """The finished frame at second t, before the grade (8 bit RGB)."""
        u_ = t / seconds; g = F.ease(*LIT, t) * (1 + .012 * math.sin(t * 5.3)); A = s.a.frame(u_).astype(np.float32); B = s.b.frame(u_).astype(np.float32) if g > 0 else A; o = (A + (B - A) * g) / 255; th = s.row["thick"]; n = 5
        H, W = s.ink.shape; x = np.linspace(-s.pad, W - s.pad, W, dtype=np.float32) / (W - 2 * s.pad); fall = np.clip(.80 + .30 * np.exp(-((x - .46) / .42) ** 2), 0, 1.06)[None]; rise = np.linspace(1 + s.pad / s.px, -s.pad / s.px, H, dtype=np.float32)[:, None]
        # the wet ground gives the row back, upside down, longer and softer the further it is from the foot
        m = s.ink * np.clip(1 - .62 * rise, 0, 1); m = .5 * cv2.GaussianBlur(m, (0, 0), sigmaX=s.px * .030, sigmaY=s.px * .10) + .5 * cv2.GaussianBlur(m, (0, 0), sigmaX=s.px * .05, sigmaY=s.px * .30); m = s.lay(u_, 0.0, True, m)
        wet = np.clip((o.mean(-1) - .03) / .16, .35, 1.0); k = (m * .50 * (.20 + .80 * g) * cv2.GaussianBlur(wet, (0, 0), 2.0))[..., None]; o = o * (1 - k * .6) + k * (DARK * 1.6 * (1 - g) + GOLD * .62 * g)
        foot = s.lay(u_, 0.0, False, cv2.GaussianBlur(s.ink * (rise < .10) * (rise > -.02), (0, 0), sigmaX=s.px * .10, sigmaY=s.px * .05)); o *= 1 - .55 * np.clip(foot * 1.6, 0, 1)[..., None]      # where they touch it, it is dark
        for i in range(n, -1, -1):                            # from the back of the letters to their face
            a = s.lay(u_, th * i / n, False, s.ink); a = cv2.GaussianBlur(a, (0, 0), s.soft) if s.soft > .35 else a; a = a[..., None]
            if i: c = COLD * .58 * (1 + .25 * g)
            else: l = s.lay(u_, 0.0, False, np.repeat(fall, H, 0) * (.90 + .10 * np.clip(rise, 0, 1))); c = DARK * (1 - g) + GOLD * .80 * g * np.clip(l, 0, 1.1)[..., None]
            o = o * (1 - a) + c * a
        return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == "__main__":
    import os
    import subprocess
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; size = tuple(int(q) for q in opt("--size", "1920x1080").split("x")); sec = float(opt("--seconds", SECONDS)); T = Title(a[1], a[2], opt("--cam", "title"), json.loads(opt("--move", "{}")), size, row=json.loads(opt("--row", "{}")))
    if a[0] == "still":
        raw = a[4] + ".raw.png"; Path(a[4]).parent.mkdir(parents=True, exist_ok=True); cv2.imwrite(raw, T.frame(float(a[3]), sec)[..., ::-1]); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-vf", grade().format(seed=1), a[4]], check=True); os.remove(raw); print("wrote", a[4])
    else: F.clip(lambda t, w, h, i: T.frame(t, sec), sec, a[3], size, vf=grade())
