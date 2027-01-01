"""The film's title, 0.07: letters standing in the mist behind the hedge, in the light of the street lamp beside them. The near tree is their
axis: THE and THAT end at its trunk, MURDER, WAS NEVER and FICTION begin there, so it covers none of them. Mist lies round their feet; at first
it covers them, then it lets them go, one row after another, on the three beats the music has there (BEATS).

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
ROWS = [("THE", "MURDER", .050), ("THAT", "WAS NEVER", .085), ("", "FICTION", .050)]      # left of the trunk, right of it; between the big letters (of their height)
# where the block stands: the foot of its last row at the trunk's axis (picture, 0..1), how far off (m), how far it turns away (degrees, its
# right end further off), the height of the small capitals left of the trunk (m) and the space between them (of their height), from the axis to
# the small words and to the big ones (m), how wide the big ones are, all three alike (m), the air between two rows (m), the letters' depth (m)
PUT = dict(at=(.6716, .5596), far=17.0, turn=13.0, cap=.280, track=.040, left=.262, right=.222, wide=4.00, air=.142, thick=.058, weight=650)
LAMP = (6.1, 4.95, 12.9)                                                    # the street lamp's light: metres right of the camera, above it, before it
TALL = .356                                                                  # what the mist's height is measured in (m)
COLD, SHADE, MIST = np.array((.775, .905, 1.0), np.float32), np.array((.060, .078, .092), np.float32), np.array((.300, .368, .405), np.float32)
SHIFT = .090                                                                # the camera's lens is shifted up by this much of its width
MOVE = {"truck": -.56, "hold": [.45, .55], "wall": 48.0}                     # the camera goes this far to the left (m): the trunk slides about 20 pixels against the letters; the sky stands 48 m off
CROWN = (1046, 1672, 405)                                                   # where the bare crowns are, of 1920: from, to, down to
BEATS = (.50, 2.25, 4.07)                                                  # when a row comes out of the mist (s): the bowed metal, then the clock's two strokes (audio/score/score.py, cue "maria")
COURSE = 9.1                                                                # a course of bricks beside the door (pixels of 1920)
BOX = (36, 360, 1260, 900)                                                  # where the cars stand between their street and the camera, and a little more
OPEN = .95                                                                  # how long that takes
SECONDS = next(q["sec"] for q in json.loads((ROOT / "design/shotplan.json").read_text())["shots"] if q["id"] == "0.07a")


def grade(rgb):
    """The film's print, read from scenes/shoot.py (which only Blender can import), with the film's grain (edit/grain.py) as strong as this picture
    asks for."""
    import grain
    t = ast.parse((ROOT / "scenes" / "shoot.py").read_text()); g = next(ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "GRADE")
    return grain.moving(g, "{seed}", grain.level(rgb))


def setting(px=200):
    """The rows as a picture: how much of each sample is letter. px = a small capital's height. Returns it and where the block's origin lies
    in it (the trunk's axis, the foot of the last row). The big words are as large as makes them all equally wide."""
    u = px / PUT["cap"]; f0 = font("serif", 100, PUT["weight"]); cap = -f0.getBounds([f0.unicharToGlyph(ord("H"))])[0].top() / 100; ink = lambda f, c: f.getBounds([f.unicharToGlyph(ord(c))])[0]
    def line(text, high, track):
        f = font("serif", high / cap, PUT["weight"]); x, o = 0.0, []
        for a, b in zip(text, text[1:] + " "): o.append((a, x)); x += f.measureText(a + b) - f.measureText(b) + track * high
        a, b = ink(f, text[0]).left(), o[-1][1] + ink(f, text[-1]).right(); return f, [(c, x - a) for c, x in o], b - a                          # from ink to ink
    rows, foot, block = [], 0.0, []
    for a, b, track in ROWS[::-1]:
        w = line(b, 100.0, track)[2]; high = PUT["wide"] * u / w * 100; f, B, _ = line(b, high, track); rows += [(f, c, PUT["right"] * u + x, -foot) for c, x in B]; block.append(high / u)
        if a: f, A, w = line(a, px, PUT["track"]); rows += [(f, c, x - w - PUT["left"] * u, -foot) for c, x in A]
        foot += high + PUT["air"] * u
    pad = px * .6; x0, x1 = min(q[2] for q in rows) - pad, (PUT["right"] + PUT["wide"]) * u + pad; y0, y1 = -(foot - PUT["air"] * u) - pad, pad; W, H = round(x1 - x0), round(y1 - y0); s = skia.Surface.MakeRasterN32Premul(W, H); c = s.getCanvas(); c.clear(0); k = skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)
    for f, ch, x, y in rows: c.drawString(ch, x - x0, y - y0, f, k)
    feet = [-y0 - sum(q + PUT["air"] * u for q in [b * u for b in block[:k]]) for k in range(3)][::-1]; return s.toarray()[..., 3].astype(np.float32) / 255, px, (-x0, -y0), block[::-1], feet


def calm(z):
    """The distance with the crowns' twigs let be: thinner than a pixel, they can't be cut out of the mist behind them without breaking up. So
    the mist between them goes with them, and round the crowns it gives way softly; the trunk below, before the letters, stays cut out."""
    H, W = z.shape; k = W / 1920; x0, x1, y1 = (round(q * k) for q in CROWN); y1 = min(H, y1 + round(70 * k)); w = np.where(z > 0, 1 / np.maximum(z, 1e-3), 1 / MOVE["wall"]).astype(np.float32)[:y1, x0:x1]
    f = max(1, round(k / 1.0)); q = cv2.dilate(w, np.ones((f, f), np.uint8))[::f, ::f]; lo, hi = float(np.percentile(q, 1)), 1 / 12.4; q = np.minimum(q, hi); o = q.copy(); slope = .00042 / k * k
    for L in np.linspace(lo, hi, 40)[1:]: o = np.maximum(o, L - slope * np.maximum(0, cv2.distanceTransform((q < L).astype(np.uint8), cv2.DIST_L2, 5) - 2.0))
    o = cv2.GaussianBlur(o, (0, 0), 2.2); o = cv2.resize(o, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR); yy, xx = np.mgrid[0:w.shape[0], 0:w.shape[1]].astype(np.float32) / k
    a = np.clip(xx / 26, 0, 1) * np.clip(((x1 - x0) / k - xx) / 40, 0, 1) * np.clip((CROWN[2] + 60 - yy) / 60, 0, 1); a = a * a * (3 - 2 * a); z = z.copy(); z[:y1, x0:x1] = 1 / (a * o + (1 - a) * w); return z


def drift(w, h, seed):
    """Soft cloud, 0..1, that joins at its right and left ends."""
    r = np.random.default_rng(seed); o = np.zeros((h, w), np.float32); s = 0
    for k, a in ((3, 1.0), (6, .55), (13, .28), (27, .13)):
        q = r.standard_normal((max(3, round(k * h / w * 1.9) + 2), k)).astype(np.float32); m = cv2.resize(np.tile(q, (1, 3)), (w * 3, h), interpolation=cv2.INTER_CUBIC)[:, w:2 * w]; o += a * m; s += a * a
    return np.clip(.5 + .4 * o / math.sqrt(s), 0, 1)


def wall(b, z):
    """The street without the second car either, as far as the camera sees round it: under its outline the house goes on downwards, every column as it
    is just above (bricks by whole courses, the door, the pipe). Also where that car is."""
    k = b.shape[1] / 1920; b, z = b.copy(), z.copy(); r = lambda v: round(v * k); hid = np.zeros(z.shape, np.float32); dark = np.median(b[r(500):r(511), r(775):r(828)].reshape(-1, 3), 0)
    for x in range(r(1049) - 1, r(600) - 1, -1):
        low, y1 = r(480 if x < 880 * k else 560), r(736 if x < 1019 * k else 713); col = z[2 * low:2 * y1, 2 * x:2 * x + 2].min(1); near = np.flatnonzero((col > 0) & (col < 10.8))      # the roof over the door begins at 11 m, the garden's wall at 1049
        if not len(near): continue
        t = low + near[0] // 2 - max(2, r(3)); y = np.arange(t, y1); hid[2 * low + near[0]:, 2 * x:2 * x + 2] = 1; n = r((1 if x < 858 * k else 2) * COURSE); door = r(36) if 952 * k < x < 1036 * k else 0      # a course for the window's post; two for bricks, whose bond comes again every second one
        b[t:y1, x] = dark if x < r(843) else b[t - door - n + (y - t) % n, x]                                      # the dark pane under the window's bar; the door from above its lower panel, the bricks beside it from above the bell
        z[2 * t:2 * y1, 2 * x:2 * x + 2] = np.median(z[2 * (t - n):2 * t, 2 * x:2 * x + 2])
    return b, z, hid


def part(D, box):
    """A Dolly that draws only a box of the frame (pixels from the top left), in the canvases of the first one."""
    class Part(D.Dolly):
        def frame(s, u, pic=None):
            x0, y0, x1, y1 = box; S = D.SS; fb = (s.behind, s.front, s.out); s.out.use(); s.c.clear(0, 0, 0, 1)
            for q, k, h in ((s.behind, S, s.h * S), (s.front, S, s.h * S), (s.out, 1, s.h)): q.scissor = (x0 * k, h - y1 * k, (x1 - x0) * k, (y1 - y0) * k)
            try: return super().frame(u, pic)
            finally:
                for q in fb: q.scissor = None

        def close(s, fb, R=4):
            import moderngl
            H, K = s.h * D.SS, s.w * D.SS; x0, y0, x1, y1 = (v * D.SS for v in box); v = (x0, H - y1, x1 - x0, y1 - y0); w = np.frombuffer(fb.read(viewport=v, components=1, attachment=1, dtype="f4"), np.float32).reshape(v[3], v[2]); y, x = np.nonzero(D.close_(w, R, .6 / s.px)); s.cracks = len(y)
            if not len(y): return
            y, x = y[:400000], x[:400000]; W, a = np.zeros((H, K), np.float32), np.zeros((H, K, 4), np.uint8); cut = np.s_[v[1]:v[1] + v[3], v[0]:v[0] + v[2]]; W[cut] = w; a[cut] = np.frombuffer(fb.read(viewport=v, components=4), np.uint8).reshape(v[3], v[2], 4)
            o = np.zeros((len(y), 6), np.float32); n = D.slits(W, a, y + v[1], x + v[0], R, .6 / s.px, o)
            if n: s.dots.write(o[:n].tobytes()); fb.use(); s.dv.render(moderngl.POINTS, vertices=n)
    return Part


class Title:
    def __init__(s, size=(1920, 1080), still=False):
        import depth as E
        import dolly as D
        s.w, s.h = size; a = cv2.imread(str(PLATE))[..., ::-1]; s.plate = a = cv2.resize(a, size, interpolation=cv2.INTER_AREA) if a.shape[1] > s.w else a.copy(); found = E.find(str(PLATE), "title"); assert found or still, "the depth of the street is not there yet"
        s.f = 35 / 36 * s.w; s.ink, s.px, s.o, s.rows, s.feet = setting(); z = None; gap = PUT["air"] * s.px / PUT["cap"]; yy = np.arange(s.ink.shape[0], dtype=np.float32); s.band = np.stack([np.clip((yy - (s.feet[k - 1] + gap / 2 if k else -9e9)) / gap + .5, 0, 1) * np.clip(((s.feet[k] + gap / 2 if k < 2 else 9e9) - yy) / gap + .5, 0, 1) for k in range(3)])
        if found: z, meta = E.load(found, size); s.f = meta["lens_mm"] / meta["sensor_mm"] * s.w
        x, y = PUT["at"]; s.P0 = s.true(x * s.w, y * s.h, PUT["far"]); t = math.radians(PUT["turn"]); s.along, s.up, s.n = np.array((math.cos(t), 0, math.sin(t))), np.array((0, 1.0, 0)), np.array((math.sin(t), 0, -math.cos(t)))
        s.lamp = np.array(LAMP); s.face = s.light(); s.a = s.m = None; s.mask = s.before(z)
        if z is not None:
            z = calm(z); two = [PLATE.with_name(PLATE.stem + "_back" + q) for q in (".png", ".depth.npz")]; s.b = None; her = np.zeros_like(s.mask)
            full = lambda m: cv2.resize(m.astype(np.float32), size, interpolation=cv2.INTER_AREA); pic = lambda *c: np.ascontiguousarray((np.dstack(c) * 255 + .5).astype(np.uint8))
            s.a = D.Dolly(a, z, meta, MOVE)
            if all(q.exists() for q in two):                   # the street once more without her car, and once without either: what the camera uncovers behind them. Each is a whole picture, so no seam shows
                b = cv2.imread(str(two[0]))[..., ::-1]; b = np.ascontiguousarray(cv2.resize(b, size, interpolation=cv2.INTER_AREA) if b.shape[1] > s.w else b); zb = calm(E.load(["near", str(two[1])], size)[0]); c = wall(b, zb)
                c, zc, hid = c; her, other = full((z > 0) & ((zb <= 0) | (z < zb * .97))), full(hid); no = np.zeros_like(her); q = s.w / 1920; s.box = [round(v * q) for v in BOX]; P = part(D, s.box)
                s.b, s.c, s.mb = (P(a_, z_, meta, MOVE, gl=s.a.c, first=s.a) for a_, z_ in ((b, zb), (c, zc), (pic(other, no, no), zb)))
                for d in (s.b, s.c, s.mb): d.behind, d.front, d.out = s.a.behind, s.a.front, s.a.out
                x0, y0, x1, y1 = s.box; yy, xx = np.mgrid[0:s.h, 0:s.w].astype(np.float32); s.inside = np.clip(np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)) / (24 * q), 0, 1)[..., None]
            else: print("title: no picture of what lies behind the car yet", flush=True)
            s.m = D.Dolly(pic(s.mask, her, her), z, meta, MOVE, gl=s.a.c, first=s.a)
        s.cloud = [drift(1024, 400, k) for k in (11, 12)]; u = lambda m: m / PUT["cap"]; k = 1920 / s.w; q = s.spot(0, 0)[0]; r = s.spot(u(PUT["right"] + PUT["wide"]), 0)[0]; m = np.linalg.norm(s.spot(0, 1)[0] - q) / PUT["cap"] * k
        print(f"title: zoom {s.a.zoom if s.a else 1:.3f}; big capitals {' '.join(f'{h * m:.0f}' for h in s.rows)}, small ones {PUT['cap'] * m:.0f} px of 1080; foot {q[0] * k:.0f},{q[1] * k:.0f}; the block ends at {r[0] * k:.0f},{r[1] * k:.0f}; depth {'yes' if found else 'not yet'}", flush=True)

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
        L = s.lamp - P; r = np.linalg.norm(L, axis=-1); L = L / r[..., None]; e = np.clip((N * L).sum(-1), 0, 1); base = np.clip(L @ s.n, 0, 1); near = np.linalg.norm(s.lamp - s.where(10.5, 4.6)); fall = (near / r) ** .75
        V = -P / np.linalg.norm(P, axis=-1, keepdims=True); h = L + V; h /= np.linalg.norm(h, axis=-1, keepdims=True); gl = np.clip((N * h).sum(-1), 0, 1) ** 30; old = .5 + (cv2.GaussianBlur(np.random.default_rng(7).standard_normal((H, W)).astype(np.float32), (0, 0), s.px * .16) * s.px * .16 * 3.5).clip(-1, 1) * .5
        return ((.10 + (.42 * e + 1.02 * base) * fall) * (.93 + .12 * old) + .08 * gl * fall).astype(np.float32)[..., None] * COLD

    def before(s, z):
        """What of the street stands nearer than the letters: 1 where it covers them."""
        if z is None:                                       # only until the depth is there: the trunk and the hedge, by hand
            m = np.zeros((1080, 1920), np.uint8); cv2.fillPoly(m, [np.array([(1281, 0), (1292, 0), (1292, 400), (1300, 712), (1279, 712), (1278, 420)])], 255); cv2.fillPoly(m, [np.array([(1112, 620), (1240, 616), (1420, 612), (1695, 610), (1700, 780), (1100, 800)])], 255); return cv2.resize(cv2.GaussianBlur(m, (0, 0), .8), (s.w, s.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        H, W = z.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx = ((xx + .5) / W * s.w - s.w / 2) / s.f; t = math.tan(math.radians(PUT["turn"])); own = (s.P0[2] - t * s.P0[0]) / (1 - t * dx); m = ((z > 0) & (z < own - .25)).astype(np.float32); k = W / 1920; m[round(300 * k):round(596 * k), round(1301 * k):round(1725 * k)] = 0; return cv2.resize(m, (s.w, s.h), interpolation=cv2.INTER_AREA)      # no twig bites into a letter: right of the trunk and above the hedge nothing covers them

    def lay(s, pic, at, back=0.0, k=2):
        """A picture of the block put where the block stands."""
        H, W = s.ink.shape; c = [(-s.o[0], s.o[1]), (W - s.o[0], s.o[1]), (W - s.o[0], s.o[1] - H), (-s.o[0], s.o[1] - H)]; q = np.array([s.spot(u / s.px, v / s.px, back, at)[0] for u, v in c]); src = np.array([(0, 0), (W, 0), (W, H), (0, H)], np.float32) - .5; scale = np.linalg.norm(src[3] - src[0]) / np.linalg.norm(q[3] - q[0]) / k
        if scale > 1.2: pic = cv2.GaussianBlur(pic, (0, 0), .40 * scale)
        return cv2.resize(cv2.warpPerspective(pic, cv2.getPerspectiveTransform(src, (q * k - .5).astype(np.float32)), (s.w * k, s.h * k), flags=cv2.INTER_LINEAR), (s.w, s.h), interpolation=cv2.INTER_AREA)

    def street(s, u):
        """The street at u of the move (0..1), and how much of it is trunk and twigs."""
        if s.m is None: return s.plate, s.mask
        o, m = s.a.frame(u), s.m.frame(u).astype(np.float32) / 255
        if s.b is not None: q = s.mb.frame(u)[..., :1].astype(np.float32) / 255; o = (s.b.frame(u) * q + s.c.frame(u) * (1 - q)) * (v := (1 - m[..., 1:2]) * s.inside) + o * (1 - v); o = np.clip(o + .5, 0, 255).astype(np.uint8)
        return o, m[..., 0]

    def frame(s, t, seconds=None):
        """The finished frame at second t, before the print (8 bit RGB)."""
        import halo
        u_ = t / (seconds or SECONDS + 1.0); o, cover = s.street(u_); o = halo.halo(o).astype(np.float32) / 255;      # the lamp, the gold window and the wet glints spread a little, as in every picture of the film; the letters' own light is added below, cold
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype(np.float32); K = s.w / 1920
        lx, ly = s.w * .945, -s.h * .06; near = np.exp(-np.hypot(xx - lx, (yy - ly) * .8) / (s.w * .34)); near_ = cover; haze = MIST * (.42 + 1.15 * near)[..., None]                      # the mist is as bright as the lamp makes it there
        fl = lambda c, v0, sx, sy, oy: cv2.remap(c, np.mod((xx / s.w * sx + v0 * t) * c.shape[1], c.shape[1] - 1), np.clip((yy / s.h * sy + oy), 0, 1) * (c.shape[0] - 1), cv2.INTER_LINEAR); n1, n2 = fl(s.cloud[0], .010, .85, .9, .0), fl(s.cloud[1], .017, 1.35, 1.2, -.1); cl = .55 * n1 + .45 * n2
        p = np.array([F.ease(b - .12, b - .12 + OPEN, t) for b in BEATS], np.float32); out = s.lay(np.repeat((p @ s.band)[:, None], s.ink.shape[1], 1).astype(np.float32), u_); out = np.clip(1.7 * out - .7 * np.clip(.5 + 1.6 * (cl - .5), 0, 1), 0, 1); out = out * out * (3 - 2 * out); cover = 1 - (1 - cover) * out      # a row that is not out yet is mist
        a = s.lay(s.ink, u_); face = s.lay(np.dstack([s.face * s.ink[..., None], s.ink]), u_); face = face[..., :3] / np.maximum(face[..., 3:], 1e-3)
        # their own shadow in the lit mist, away from the lamp
        q = cv2.resize(a, (s.w // 2, s.h // 2), interpolation=cv2.INTER_AREA); c = np.array((lx, ly)) / 2; sh = 0
        for i in range(14): g = 1 + .020 * (i + 1); sh = sh + cv2.warpAffine(q, np.array([[g, 0, c[0] * (1 - g)], [0, g, c[1] * (1 - g)]], np.float32), (s.w // 2, s.h // 2)) * (1 - i / 14)
        sh = cv2.resize(cv2.GaussianBlur(sh / 7.5, (0, 0), 3.0 * K), (s.w, s.h)); o = o * (1 - (.20 * np.clip(sh, 0, 1) * (1 - a) * (1 - cover))[..., None])
        # the letters, from their backs to their fronts
        v = (1 - cover)[..., None]; n = 6; keep = .80                                                                                              # how much of them comes through the mist between us
        for i in range(n, 0, -1): b = (s.lay(s.ink, u_, PUT["thick"] * i / n) * .96)[..., None] * v; o = o * (1 - b) + b * (SHADE * keep + haze * .30 * (1 - keep))
        b = a[..., None] * v; o = o * (1 - b) + b * (face / (1 + .62 * face) * 1.36 * keep + haze * (1 - keep)); glow = a[..., None] * face * v; o = o + (.07 * cv2.GaussianBlur(glow, (0, 0), 6 * K) + .05 * cv2.GaussianBlur(glow, (0, 0), 26 * K))
        # mist in front of them: a low pool round their feet, and at first a bank that covers them
        foot = s.spot(0, 0, 0, u_)[0]; cap = TALL / s.P0[2] * s.f; low = (yy - foot[1]) / cap
        side_ = np.clip((xx / s.w - .525 + .16 * (cl - .5)) / .17, 0, 1) * np.clip((1.02 - xx / s.w) / .10, 0, 1); side_ = side_ * side_ * (3 - 2 * side_)
        pool = np.clip((low + .66 + 1.9 * (cl - .5)) / 1.0, 0, 1); pool = pool * pool * (3 - 2 * pool) * np.clip((2.8 - low) / 1.7, 0, 1) * (.48 + .62 * cl); g = float(p.mean()); bank = (1 - g) * (lambda q: q * q * (3 - 2 * q))(np.clip((low + 11.0 + 9.0 * (cl - .5)) / 8.5, 0, 1)) * np.clip((2.6 - low) / 1.6, 0, 1) * np.clip(.62 + .9 * (cl - .5) + .36 * (1 - g), 0, .97); m = 1 - (1 - np.clip(pool, 0, .88)) * (1 - bank); m = (m * side_ * (1 - near_))[..., None]
        o = o * (1 - m) + m * haze * (1.42 + 1.3 * (cl[..., None] - .45))
        return (np.clip(o, 0, 1) * 255 + .5).astype(np.uint8)


def printed(a, path, seed=1):
    raw = str(path) + ".raw.png"; Path(path).parent.mkdir(parents=True, exist_ok=True); cv2.imwrite(raw, a[..., ::-1]); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-vf", grade(a).format(seed=seed), str(path)], check=True); os.remove(raw); print("wrote", path)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; size = tuple(int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "still": printed(Title(size, True).frame(float(a[1])), a[2])
    elif a[0] == "final": T = Title(); F.clip(lambda t, w, h, i: T.frame(t), SECONDS + 1.0, ROOT / "out/clips/0.07a.mp4", size, vf=grade(T.frame(5.5)))
    else: T = Title(size); t0, t1 = float(opt("--from", 0)), float(opt("--to", SECONDS)); F.clip(lambda t, w, h, i: T.frame(t), t1 - t0, a[1], size, t0, vf=grade(T.frame(min(t1, 5.5))))
