"""The one graphic world of this film: every real thing (a recording, a page, a photograph, a number) is a card in the same space, and one gold thread runs
through all of it. The thread is the sound wave while a real person speaks; between voices it leads the eye, underlines and ties.
Pictures are made with skia, deterministic: a scene is a function of time. Sizes are pixels of a 1920x1080 picture at the distance where z = 0; x right, y down, z away.
Serious first (the author: "don't make it too much on everything ... a serious dark stuff"): the ground is a dark cloth, deep in colour, and what plays on the cards is the light in it. Recordings are cropped and placed, never graded, redrawn or slowed."""
import math, os, subprocess, sys
from pathlib import Path
import cv2, numpy as np, skia, uharfbuzz as hb
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "gfx")]
import film as F  # noqa: E402
W, H, FPS, D0 = 1920, 1080, F.FPS, 1700.0
V = ROOT / "out/archive/video"; BODY, NEWS, COURT = V / "sky_bodycam_nov.mp4", V / "sky_report_dec.mp4", V / "sky_judge_sentence.mp4"
DARK = os.environ.get("DARK") == "1"                          # the darker look waits for the author: DARK=1 draws it
GOLD, PAPER, COLD, INK = (222, 170, 84), (232, 227, 216), (146, 190, 182), (22, 26, 26)
GROUND = dict(cold=((16, 58, 62), (5, 20, 26)), home=((150, 88, 34), (52, 26, 14)), record=((44, 78, 58), (14, 28, 22)), night=((34, 50, 84), (10, 15, 30)))
SAMPLE = skia.SamplingOptions(skia.CubicResampler.Mitchell()); LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


# ------------------------------------------------------------------------------------------------ time
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def smooth(a, b, t): u = clamp((t - a) / (b - a)); return u * u * u * (u * (6 * u - 15) + 10)
def out(a, d, t): u = clamp((t - a) / d); return 1 - (1 - u) ** 4                              # fast in, long settle
def into(a, d, t): u = clamp((t - a) / d); return u ** 3
def mix(a, b, u): return a + (b - a) * u
def keys(t, *k):
    """Value through (time, value) pairs, each way eased at both ends."""
    if t <= k[0][0]: return np.array(k[0][1], float)
    for (a, x), (b, y) in zip(k, k[1:]):
        if t < b: return np.array(x, float) + (np.array(y, float) - np.array(x, float)) * smooth(a, b, t)
    return np.array(k[-1][1], float)


# ------------------------------------------------------------------------------------------------ recordings
_clip = {}
def footage(f, a, z, crop):
    """The pictures of a recording from second a to z at 24 a second, cropped (w, h, x, y) in its own pixels."""
    k = (str(f), a, z, crop)
    if k not in _clip:
        w, h, x, y = crop; r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{z:.3f}", "-i", str(f), "-vf", f"crop={w}:{h}:{x}:{y},fps={FPS}:round=near,scale=in_color_matrix=bt709:in_range=tv,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        _clip[k] = np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
    return _clip[k]
def at(clip, t): return clip[int(clamp(round(t * FPS), 0, len(clip) - 1))]
def image(a):
    a = np.ascontiguousarray(a); return skia.Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]), colorType=skia.kRGBA_8888_ColorType)
def sound(f, a, z, rate=48000):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{z:.3f}", "-i", str(f), "-af", "highpass=f=90,lowpass=f=6000", "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32)


class Voice:
    """The loudness of a voice through time: what the thread carries."""
    def __init__(s, f, a, z, t0=0.0):
        x = np.abs(sound(f, a, z, 24000)); n = 200; e = x[:len(x) // n * n].reshape(-1, n).max(1); e = np.convolve(e, np.hanning(9) / np.hanning(9).sum(), "same")
        floor = np.quantile(e, .15); s.e = np.clip((e - floor) / max(np.quantile(e, .985) - floor, 1e-4), 0, 1) ** .8; s.t0 = t0
    def __call__(s, t):
        k = (np.asarray(t, float) - s.t0) * 120; return np.interp(k, np.arange(len(s.e)), s.e, left=0, right=0)


# ------------------------------------------------------------------------------------------------ letters
_face = {}
def face(wght=600, wdth=100):
    """One cut of Archivo (SIL Open Font License), made once from the variable file."""
    if (wght, wdth) not in _face:
        f = ROOT / f"out/fonts/archivo_{wght}_{wdth}.ttf"
        if not f.exists():
            from fontTools.ttLib import TTFont; from fontTools.varLib import instancer
            src = ROOT.parent / "prize-that-became-a-prison/gfx/fonts/archivo/Archivo[wdth,wght].ttf"; f.parent.mkdir(parents=True, exist_ok=True); q = instancer.instantiateVariableFont(TTFont(src), dict(wght=wght, wdth=wdth)); q.save(str(f) + ".tmp"); os.replace(str(f) + ".tmp", f)
        _face[wght, wdth] = (skia.Typeface.MakeFromFile(str(f)), hb.Font(hb.Face(hb.Blob.from_file_path(str(f)))))
    return _face[wght, wdth]


class Line:
    """One line of words as outlines. words[i] = (path, x0, x1); size is the height of the letters' box (font size)."""
    def __init__(s, text, size, wght=600, wdth=100, track=0.0, digits=False):
        tf, hf = face(wght, wdth); upem = hf.face.upem; k = size / upem; b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(hf, b, {"kern": True, "tnum": digits, "lnum": True}); font = skia.Font(tf, size); font.setHinting(skia.FontHinting.kNone)
        s.text, s.size, s.words, x, cur, x0 = text, size, [], 0.0, skia.Path(), 0.0; s.cap = size * .70; s.glyphs = []
        for g, p in zip(b.glyph_infos, b.glyph_positions):
            ch = text[g.cluster]; q = font.getPath(g.codepoint)
            if ch == " ":
                if not cur.isEmpty(): s.words.append((cur, x0, x))
                x += p.x_advance * k + track * size; cur = skia.Path(); x0 = x; continue
            if q is not None:
                m = skia.Path(q); m.offset(x + p.x_offset * k, -p.y_offset * k); cur.addPath(m); s.glyphs.append((m, x, x + p.x_advance * k))
            x += p.x_advance * k + track * size
        if not cur.isEmpty(): s.words.append((cur, x0, x))
        s.w = x - track * size
    def path(s, x, y):
        p = skia.Path()
        for w, *_ in s.words: q = skia.Path(w); q.offset(x, y); p.addPath(q)
        return p


def ink(c, a=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*[int(v) for v in c[:3]], int(255 * clamp(a))))
    if blur > .15: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def say(c, line, x, y, t, times, col=PAPER, align=0.0, rise=.22, gone=None, keycol=None, keys_=(), shade=.55):
    """A line whose words come as they are spoken: times = one start per word (or one number for all, 45 ms apart). gone: when it leaves."""
    x -= line.w * align; n = len(line.words); times = times if isinstance(times, (list, tuple)) else [times + .045 * i for i in range(n)]
    for i, (p, a, b) in enumerate(line.words):
        u = out(times[i] - .07, .34, t); v = 1 - (into(gone + min(.012 * i, .05), .17, t) if gone is not None else 0)
        if u <= 0 or v <= 0: continue
        q = skia.Path(p); dy = (1 - u) * line.size * rise - (1 - v) * line.size * .18; q.offset(x, y + dy); al = min(1, u * 1.5) * v; bl = (1 - u) * line.size * .05 + (1 - v) * line.size * .05
        if shade: c.drawPath(q, ink((0, 0, 0), al * shade, line.size * .16))
        c.drawPath(q, ink(keycol if keycol and i in keys_ else col, al, bl))


# ------------------------------------------------------------------------------------------------ space
def rot(rx, ry, rz):
    a, b, g = np.radians([rx, ry, rz]); ca, sa, cb, sb, cg, sg = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(g), math.sin(g)
    return np.array([[cg, -sg, 0], [sg, cg, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


class Cam:
    """Looks at the point (x, y, z); near > 1 is closer; yaw, pitch, roll in degrees."""
    def __init__(s, x=960, y=540, z=0, near=1.0, yaw=0, pitch=0, roll=0, focus=0.0, lens=0.0):
        R = rot(pitch, yaw, roll).T; s.R = R; s.at = np.array([x, y, z], float); s.d = D0 / near; s.focus, s.lens = focus, lens
        K = np.array([[D0, 0, W / 2], [0, D0, H / 2], [0, 0, 1.0]]); s.P = K @ np.hstack([R, (np.array([0, 0, s.d]) - R @ s.at)[:, None]])
    def plane(s, M):
        """M: 3x4 [right | down | origin] columns of a card -> skia matrix."""
        h = s.P @ np.vstack([np.column_stack(M), [0, 0, 1]]); h = h / h[2, 2]; return skia.Matrix([float(v) for v in h.ravel()])
    def point(s, p): q = s.P @ np.array([*p, 1.0]); return q[:2] / q[2], s.d / q[2]
    def blur(s, z): return abs(z - s.focus) * s.lens


class Card:
    """A flat thing in space: its middle at pos, turned by rx, ry, rz. draw(canvas) paints it in its own pixels (0..w, 0..h)."""
    def __init__(s, w, h, pos, r=(0, 0, 0), scale=1.0):
        s.w, s.h, s.pos, s.R, s.k = w, h, np.array(pos, float), rot(*r), scale
    def M(s, off=(0, 0, 0)):
        a, b = s.R[:, 0] * s.k, s.R[:, 1] * s.k; o = s.pos + np.array(off, float) - a * s.w / 2 - b * s.h / 2; return a, b, o
    def spot(s, u, v): a, b, o = s.M(); return o + a * s.w * u + b * s.h * v
    def put(s, c, cam, draw, alpha=1.0, shadow=.62, floor=170.0, edge=(18, 22, 22), soft=1.0, light=.10):
        if alpha <= 0: return
        if shadow:
            f = np.array([0, 0, 1.0]); a, b, o = s.M((40 * soft, 70 * soft, floor)); m = skia.AutoCanvasRestore(c)
            for sig, al in ((70 * soft, .55), (22 * soft, .45)):
                c.save(); c.concat(cam.plane((a, b, o if sig > 30 * soft else s.M((16 * soft, 26 * soft, floor * .35))[2]))); c.drawRect(skia.Rect(0, 0, s.w, s.h), ink((0, 0, 0), shadow * al * alpha, sig)); c.restore()
            del m
        if edge:
            n = s.R[:, 2] * 7; c.save(); c.concat(cam.plane(s.M(n))); c.drawRect(skia.Rect(-1, -1, s.w + 1, s.h + 1), ink(edge, alpha)); c.restore()
        c.save(); c.concat(cam.plane(s.M())); bl = cam.blur(s.pos[2])
        if alpha < 1 or bl > .4:
            p = skia.Paint(Alphaf=alpha)
            if bl > .4: p.setImageFilter(skia.ImageFilters.Blur(bl, bl))
            c.saveLayer(None, p)
        draw(c)
        if light: p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (s.w * .9, s.h)], [skia.Color(255, 255, 255, int(255 * light)), skia.Color(255, 255, 255, 0), skia.Color(0, 0, 0, int(200 * light))], [0, .45, 1])); c.drawRect(skia.Rect(0, 0, s.w, s.h), p)
        if alpha < 1 or bl > .4: c.restore()
        c.restore()


def picture(img, w, h, border=0, dim=0.0, samp=SAMPLE):
    """Draws an image filling a card of w x h; border: white edge of a print."""
    def go(c):
        if border: c.drawRect(skia.Rect(0, 0, w, h), ink((246, 242, 232)))
        r = skia.Rect(border, border, w - border, h - border); c.save(); c.clipRect(r, True); k = max(r.width() / img.width(), r.height() / img.height()); iw, ih = img.width() * k, img.height() * k
        c.drawImageRect(img, skia.Rect.MakeXYWH(r.centerX() - iw / 2, r.centerY() - ih / 2, iw, ih), samp, skia.Paint(AntiAlias=True)); c.restore()
        if dim: c.drawRect(r, ink((0, 0, 0), dim))
    return go


# ------------------------------------------------------------------------------------------------ ground and light
_weave = None
def weave():
    global _weave
    if _weave is None:
        r = np.random.default_rng(5); n = r.standard_normal((1400, 2400)).astype(np.float32); a = cv2.GaussianBlur(n, (0, 0), 1.1) * 2.2 + cv2.GaussianBlur(n, (41, 1), 9) * 2.6 + cv2.GaussianBlur(n, (1, 41), 0, sigmaY=9) * 2.6
        b = cv2.resize(r.standard_normal((9, 15)).astype(np.float32), (2400, 1400), interpolation=cv2.INTER_CUBIC); g = np.clip(128 + 9 * a + 20 * b, 0, 255).astype(np.uint8); _weave = image(np.dstack([g] * 3))
    return _weave


def ground(c, cam, mood, glow=(), t=0.0, level=1.0, z=420.0):
    """The coloured cloth behind everything. glow: [(image of the recording, x, y, size, strength)], its own light thrown on the cloth."""
    hi, lo = [np.array(v) for v in (GROUND[mood] if isinstance(mood, str) else mood)]; hi, lo = (hi * .40, lo * .42) if DARK else (hi, lo); c.clear(skia.Color(*[int(v * level) for v in lo]))
    (x, y), k = cam.point((960 + 90 * math.sin(t * .11), 430, z)); p = skia.Paint(Shader=skia.GradientShader.MakeRadial((float(x), float(y)), 1500 * k, [skia.Color(*[int(v * level) for v in hi]), skia.Color(*[int(v * level) for v in (hi * .45 + lo * .55)]), skia.Color(*[int(v * level) for v in lo])], [0, .5, 1])); c.drawPaint(p)
    for im, gx, gy, size, s in glow:
        (x, y), k = cam.point((gx, gy, z)); r = size * k; c.save(); q = skia.Paint(Alphaf=s, BlendMode=skia.BlendMode.kScreen); m = skia.Image.fromarray(light_of(im, r), colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType) if isinstance(im, np.ndarray) else im
        c.drawImageRect(m, skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), LIN, q); c.restore()
    h = haze(); (x, y), k = cam.point((960, 540, z * .5)); d = math.sin(t * .05) * 260; c.save(); c.translate(x, y); c.scale(k * 1.5, k * 1.5); c.drawImageRect(h, skia.Rect.MakeXYWH(-1100 + d + t * 7, -640 - t * 4, 2200, 1280), LIN, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.75)); c.restore()
    e = Card(2400, 1400, (960, 540, z), (0, 0, 0), 2.1); c.save(); c.concat(cam.plane(e.M())); c.drawImage(weave(), 0, 0, LIN, skia.Paint(BlendMode=skia.BlendMode.kSoftLight, Alphaf=.55)); c.restore()


_haze = None
def haze():
    """Smoke in the light: it drifts, hardly seen, so that the dark is never a flat colour."""
    global _haze
    if _haze is None:
        r = np.random.default_rng(21); g = np.zeros((360, 620), np.float32)
        for n, w in ((4, 1.0), (8, .6), (16, .32), (32, .15)): g += w * cv2.resize(r.standard_normal((n, n * 2)).astype(np.float32), (620, 360), interpolation=cv2.INTER_CUBIC)
        g = np.clip(118 + 44 * g / g.std(), 0, 255); yy, xx = np.mgrid[-1:1:360j, -1:1:620j]; m = np.clip(1.15 - np.hypot(xx, yy), 0, 1); _haze = image(np.dstack([(128 + (g - 128) * m).astype(np.uint8)] * 3))
    return _haze


def light_of(a, r):
    """What a picture throws on the cloth behind it: itself, very soft, gone at the edge."""
    s = cv2.resize(a, (16, 16), interpolation=cv2.INTER_AREA).astype(np.float32); s = cv2.GaussianBlur(np.pad(s, ((24, 24), (24, 24), (0, 0)), mode="edge"), (0, 0), 7); yy, xx = np.mgrid[-1:1:64j, -1:1:64j]; m = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.5
    o = np.clip(s * m[..., None] * 1.25, 0, 255); return np.ascontiguousarray(np.dstack([o, np.full((64, 64), 255, np.float32)]).astype(np.uint8))


# ------------------------------------------------------------------------------------------------ the thread
_sp = {}
def spline(pts, n=420):
    """A soft line through the points (Catmull-Rom by length)."""
    p = np.array(pts, float); k = (p.tobytes(), n)
    if k not in _sp:
        if len(_sp) > 60: _sp.clear()
        _sp[k] = _spline(p, n)
    return _sp[k]
def _spline(p, n):
    if len(p) == 2: u = np.linspace(0, 1, n)[:, None]; return p[0] * (1 - u) + p[1] * u
    d = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(p, axis=0), axis=1), 1e-3) ** .5)]; q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, d[-1], n); o = np.empty((n, p.shape[1])); e = np.r_[-1, d, d[-1] + 1]
    for _ in (0,):
        k = np.minimum(np.searchsorted(d, u, "right") - 1, len(p) - 2); w = ((u - d[k]) / (d[k + 1] - d[k]))[:, None]; a, b, c_, f = q[k], q[k + 1], q[k + 2], q[k + 3]; o[:] = .5 * (2 * b + (c_ - a) * w + (2 * a - 5 * b + 4 * c_ - f) * w * w + (3 * b - a - 3 * c_ + f) * w ** 3)
    return o


def carry(pts, voice, t, amp=70.0, speed=1500.0, freq=26.0, start=0.0, end=1.0, soft=.10):
    """The voice runs along the line: its loudness leaves the beginning and travels on, and the thread swings as wide as it is loud."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1))]; L = max(d[-1], 1); u = d / L; e = voice(t - d / speed) * np.clip((u - start) / soft, 0, 1) * np.clip((end - u) / soft, 0, 1)
    k = d / freq; y = (np.sin(k * 2.1 - t * 17) * .62 + np.sin(k * 3.7 + 1.3 - t * 24) * .38) * amp * .62 * e; o = pts.copy(); g = np.gradient(pts[:, :2], axis=0); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-6; o[:, 0] -= g[:, 1] * y; o[:, 1] += g[:, 0] * y; return o


def turned(t, *his):
    """The colour of the thread: gold for those who looked for her and answered for her, cold while he speaks. his: (from, to)."""
    u = max([smooth(a - .22, a + .05, t) * (1 - smooth(b - .05, b + .35, t)) for a, b in his] or [0]); return tuple(mix(a, b, u) for a, b in zip(GOLD, COLD))


def thread(c, cam, pts, a=0.0, b=1.0, col=GOLD, wide=6.0, shadow=.5, alpha=1.0, floor=60.0, glow=.16):
    """Draws the part a..b of a line through space."""
    wide *= .62; n = len(pts); i, j = int(clamp(a) * (n - 1)), int(math.ceil(clamp(b) * (n - 1)))
    if j - i < 1 or alpha <= 0: return
    def path(off):
        q = (pts[i:j + 1] + off) @ cam.P[:, :3].T + cam.P[:, 3]; q = q[:, :2] / q[:, 2:]; p = skia.Path(); p.addPoly([skia.Point(float(a), float(b)) for a, b in q], False); return p
    k = cam.point(pts[(i + j) // 2])[1]; z0 = np.zeros(3)
    def pen(cl, w, al, bl=0): p = ink(cl, al * alpha, bl); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w * k); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
    if shadow: c.drawPath(path(np.array([10, 20, floor])), pen((0, 0, 0), wide * 1.3, shadow, 7 * k))
    m = path(z0)
    if glow: c.drawPath(m, pen(col, wide * 3.4, glow, 10 * k))
    dark = tuple(v * .52 for v in col); c.drawPath(m, pen(dark, wide, 1)); hi = tuple(min(255, v * 1.06 + 14) for v in col); c.drawPath(path(np.array([-wide * .12, -wide * .16, 0])), pen(hi, wide * .62, 1))


# ------------------------------------------------------------------------------------------------ pictures
_noise = None
def grained(a, i):
    """The film's grain, as strong as on the other pictures: a little coarse, strongest in the middle tones, another one for every picture."""
    global _noise
    if _noise is None: r = np.random.default_rng(77); g = r.standard_normal((1400, 2240), np.float32); _noise = g * .62 + cv2.GaussianBlur(g, (0, 0), 1.0) * 2.0
    r = np.random.default_rng(i * 7919 + 11); y, x = r.integers(0, 1400 - H), r.integers(0, 2240 - W); g = _noise[y:y + H, x:x + W]; g = g[::-1] if r.random() < .5 else g; g = g[:, ::-1] if r.random() < .5 else g
    l = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY); return cv2.add(a, cv2.merge([g * GRAIN[l]] * 3))
GRAIN = np.array([1.5 + 2.4 * math.sin(math.pi * min(1, (v / 255) ** .7)) for v in range(256)], np.float32)


_vig = None
def finish(a, glow=.10 if DARK else .16, i=0):
    """Light that is brighter than paper spreads a little; the corners fall off."""
    global _vig
    if _vig is None: yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = ((xx / W - .5) ** 2 * 1.15 + (yy / H - .5) ** 2) * 2; _vig = np.clip(1 - (.52 if DARK else .26) * d ** 1.1, 0, 1)[..., None]
    a = a.astype(np.float32); s = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA); s = np.maximum(s - 120, 0); s = cv2.GaussianBlur(s, (0, 0), 5) * .5 + cv2.GaussianBlur(s, (0, 0), 22) * .5; a += cv2.resize(s, (W, H)) * glow
    return np.clip(grained(a * _vig, i) + .5, 0, 255).astype(np.uint8)


def film(scene, sub=3, shutter=.5):
    """scene(canvas, t) -> draw(t, w, h, i) with real blur for what moves: several moments of one picture put together, many more of them where something goes fast."""
    surf = skia.Surface(W, H)
    def one(t):
        c = surf.getCanvas(); c.resetMatrix(); n = c.save(); scene(c, t); c.restoreToCount(n); return surf.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].copy()
    def draw(t, w=W, h=H, i=0):
        d = shutter / FPS; a, b = one(t), one(t + d * .999); far = np.abs(a[::6, ::6].astype(np.int16) - b[::6, ::6]).mean(); n = sub if far < .6 else 5 if far < 2 else 14 if far < 9 else 22
        acc = cv2.addWeighted(a, .5, b, .5, 0, dtype=cv2.CV_32F)
        for k in range(1, n): cv2.accumulate(one(t + d * k / n), acc)
        o = finish(acc / n, i=i or int(t * FPS)); return o if (w, h) == (W, H) else cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA)
    return draw
