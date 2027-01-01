"""What is printed on the evidence table: every texture of the set, drawn with skia from the record's own words.

    <gfx python> gfx/table/prints.py [names ...]          # all, or only: halves slips dial card screens pages

Writes out/gfx/tex/*.png (sRGB, straight alpha). Times and words are only those of the court record (design/FACTS.md). The two
pages of the judge's remarks are the published PDF's own pages (REMARKS, default the copy in the scratchpad), chosen because no
private person is named on them and no crest is on them.
"""
import os, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
import skia
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tear as T

ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / "out/gfx/tex"
FONTS = ROOT / "gfx/fonts"
REMARKS = os.environ.get("REMARKS", "/tmp/claude-0/s/649034347245/scratchpad/official/remarks.pdf")
SLIPS = ["10.22pm", "12.50am", "1.05am", "2.20am", "2.40am", "3.35am", "3.42am"]
SLIP = (33.0, 11.5)
SCREEN = (66.0, 142.0)


def font(name, size, wght=400):
    f = {"serif": "stix/STIXTwoText[wght].ttf", "italic": "stix/STIXTwoText-Italic[wght].ttf", "sans": "publicsans/PublicSans[wght].ttf"}[name]
    t = skia.Typeface.MakeFromFile(str(FONTS / f))
    c = skia.FontArguments.VariationPosition.Coordinates([skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b"wght", "big"), wght)])
    a = skia.FontArguments(); a.setVariationDesignPosition(skia.FontArguments.VariationPosition(c))
    o = skia.Font(t.makeClone(a), size); o.setSubpixel(True); o.setHinting(skia.FontHinting.kNone); o.setEdging(skia.Font.Edging.kAntiAlias)
    return o


def mask(w, h, draw):
    """A coverage picture 0..1 drawn by draw(canvas, paint) in white on black."""
    s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.ColorBLACK); draw(c, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    return s.toarray()[..., 0].astype(np.float32) / 255


def fbm(h, w, res, wl, seed, octaves=4, stretch=(1, 1)):
    """Cloud noise about 0 (sd near 1), features from `wl` mm down."""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); k = 1.0
    for o in range(octaves):
        s = max(1.0, wl * res / 2 ** o); gh, gw = int(h / s / stretch[1]) + 4, int(w / s / stretch[0]) + 4
        g = r.standard_normal((gh, gw)).astype(np.float32)
        out += k * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); k *= .55
    return out / out.std()


def fibres(h, w, res, n, seed, lo=.5, hi=2.4, thick=.022):
    """The felt of the paper: fine hairs lying in every direction (coverage 0..1)."""
    r = np.random.default_rng(seed)
    def d(c, p):
        p.setStyle(skia.Paint.kStroke_Style)
        for _ in range(n):
            x, y, a, L = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.283), r.uniform(lo, hi) * res
            p.setStrokeWidth(float(max(.7, r.uniform(.6, 1.5) * thick * res))); p.setAlphaf(float(r.uniform(.15, .6)))
            b = a + r.uniform(-.7, .7); q = skia.Path(); q.moveTo(x, y); q.quadTo(x + L * .5 * np.cos(a), y + L * .5 * np.sin(a), x + L * .5 * (np.cos(a) + np.cos(b)), y + L * .5 * (np.sin(a) + np.sin(b)))
            c.drawPath(q, p)
    return mask(w, h, d)


def sheet(w_mm, h_mm, res, seed, tone=(.865, .835, .760)):
    """The bare paper, linear light: a warm white with cloudy density, hairs and a few specks."""
    w, h = round(w_mm * res), round(h_mm * res); a = np.array(tone, np.float32)
    v = 1 + .012 * fbm(h, w, res, 9, seed) + .010 * fbm(h, w, res, .9, seed + 1, 3)
    f = fibres(h, w, res, int(w_mm * h_mm * 2.2), seed + 2); v = v * (1 - .055 * f)
    r = np.random.default_rng(seed + 3); g = np.ones((h, w), np.float32)
    for _ in range(int(w_mm * h_mm * .012) + 1):
        cv2.circle(g, (int(r.uniform(0, w)), int(r.uniform(0, h))), max(1, int(r.uniform(.02, .06) * res)), float(r.uniform(.55, .85)), -1, cv2.LINE_AA)
    return a[None, None] * (v * g)[..., None]


def ink(a, cover, res, seed, depth=.012):
    """Lay black toner on the paper: its black a little uneven, a few pinholes where a hair stood up, edges a hair's breadth ragged."""
    h, w = cover.shape
    c = np.clip(cover + (cover * (1 - cover)) * .9 * fbm(h, w, res, .09, seed + 2, 2), 0, 1)
    c = np.clip(c * (1 - .6 * (fbm(h, w, res, .09, seed + 1, 2) > 3.1)), 0, 1)[..., None]
    d = depth * np.clip(1 + .22 * fbm(h, w, res, .6, seed, 4) + .12 * fbm(h, w, res, 6, seed + 3, 2), .5, 1.9)[..., None]
    return a * (1 - c) + np.array([1.04, 1.0, .97], np.float32) * d * c


def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)


def save(name, rgb, alpha=None):
    TEX.mkdir(parents=True, exist_ok=True); o = np.clip(srgb(np.clip(rgb, 0, 1)) * 255 + .5, 0, 255).astype(np.uint8)[..., ::-1]
    if alpha is not None: o = np.dstack([o, (np.clip(alpha, 0, 1) * 255 + .5).astype(np.uint8)])
    cv2.imwrite(str(TEX / f"{name}.png"), o, [cv2.IMWRITE_PNG_COMPRESSION, 3]); print("wrote", TEX / f"{name}.png", o.shape, flush=True)


def whiskers(w, h, res, curve, side, seed, reach=1.0):
    """The felt that stands out of a tear: a soft mat of very fine short hairs, lying every way, and a few long ones. curve(x mm)
    gives the edge in pixels; side +1: it hangs downward in the picture."""
    r = np.random.default_rng(seed)
    def d(c, p):
        p.setStyle(skia.Paint.kStroke_Style)
        for n, lo, hi, wd, al, spread in ((15000, .05, .42, (.007, .016), (.10, .55), 1.25), (420, .4, 1.25, (.007, .013), (.2, .75), 1.05)):
            for _ in range(n):
                x = r.uniform(-T.W / 2, T.W / 2); px, py = (x + T.W / 2 + T.PAD) * res, curve(x)
                L = r.uniform(lo, hi) * reach * res; a = side * np.pi / 2 + r.normal(0, spread); b = a + r.normal(0, 1.1)
                p.setStrokeWidth(float(max(.55, r.uniform(*wd) * res))); p.setAlphaf(float(r.uniform(*al)))
                q = skia.Path(); q.moveTo(px, py - side * .06 * res); q.quadTo(px + L * .5 * np.cos(a), py + L * .5 * np.sin(a), px + L * .5 * (np.cos(a) + np.cos(b)), py + L * .5 * (np.sin(a) + np.sin(b)))
                c.drawPath(q, p)
    return mask(w, h, d)


def halves(res=44):
    """The time of the arrest, 3.42am, torn through the middle: half_top (theirs) and half_bot (his)."""
    wm, hm = T.W + 2 * T.PAD, T.H + 2 * T.PAD; w, h = round(wm * res), round(hm * res)
    big = font("serif", 27.5 * res, 620); small = font("serif", 11.2 * res, 520)
    wd, wa = big.measureText("3.42"), small.measureText("am"); gap = 1.5 * res; x0 = (w - wd - gap - wa) / 2; base = h / 2 + 9.35 * res
    def d(c, p): c.drawString("3.42", x0, base, big, p); c.drawString("am", x0 + wd + gap, base, small, p)
    words = mask(w, h, d); paper = sheet(wm, hm, res, 11)
    printed = ink(paper, words, res, 21)
    X = (np.arange(w) + .5) / res - T.W / 2 - T.PAD; Y = (T.H / 2 + T.PAD - (np.arange(h) + .5) / res)[:, None]
    tr, fc = T.tear(X)[None], T.face(X)[None]
    inside = np.clip((T.W / 2 - np.abs(X)) * res + .5, 0, 1)[None] * np.clip((T.H / 2 - np.abs(Y)) * res + .5, 0, 1)
    yp = lambda f: (lambda x: (T.H / 2 + T.PAD - float(f(x))) * res)
    core = np.array([.93, .915, .865], np.float32)[None, None] * (1 + .03 * fbm(h, w, res, .5, 31, 3) - .10 * fibres(h, w, res, 9000, 32, .3, 1.4))[..., None]
    # the upper half: the face stops at `fc`, under it the white inside of the paper runs on to `tr` and gets thin
    edge = np.clip((Y - fc) * res / 2.2 + .5, 0, 1)[..., None]
    top = printed * edge + core * (1 - edge) * (1 - .22 * np.exp(-np.maximum(fc - Y, 0) / .10))[..., None]
    hair = whiskers(w, h, res, yp(T.tear), 1, 33)
    at = np.clip((Y - tr) * res / 5 + .5, 0, 1); a_top = np.maximum(at, hair * (Y > tr - 2.4))
    save("half_top", top, a_top * np.maximum(inside, (np.abs(X)[None] < T.W / 2) * (Y < tr)))
    # the lower half: the face holds to the very edge, a fine white fringe shows under it
    fr = np.clip((fc - .16 - .12 * T.noise1(X, .7, 77)[None] - Y) * res / 2 + .5, 0, 1)[..., None]
    bot = printed * fr + core * (1 - fr); hair = whiskers(w, h, res, yp(T.face), -1, 35, .7)
    at = np.clip((fc - Y) * res / 3 + .5, 0, 1); a_bot = np.maximum(at, hair * (Y < fc + 1.8))
    save("half_bot", bot, a_bot * np.maximum(inside, (np.abs(X)[None] < T.W / 2) * (Y > fc)))


def slips(res=44):
    """The times of the night on slips of their own."""
    for i, s in enumerate(SLIPS):
        wm, hm = SLIP; w, h = round(wm * res), round(hm * res); f = font("serif", 8.0 * res, 560); n = f.measureText(s)
        r = np.random.default_rng(90 + i); dx, dy, rot = r.uniform(-.8, .8) * res, r.uniform(-.25, .25) * res, r.uniform(-.7, .7)
        def d(c, p): c.rotate(rot, w / 2, h / 2); c.drawString(s, (w - n) / 2 + dx, h / 2 + 2.62 * res + dy, f, p)
        a = ink(sheet(wm, hm, res, 200 + 9 * i, (.865 - .012 * (i % 3), .835 - .012 * (i % 3), .760 - .016 * (i % 2))), mask(w, h, d), res, 300 + i)
        X, Y = (np.arange(w) + .5) / res, (np.arange(h) + .5) / res
        e = lambda q, k: .10 + .07 * T.noise1(q, 11, 400 + 7 * i + k) + .03 * T.noise1(q, 1.7, 410 + 7 * i + k)
        al = np.clip(np.minimum(Y[:, None] - e(X, 0)[None], hm - e(X, 1)[None] - Y[:, None]) * res + .5, 0, 1)
        al *= np.clip(np.minimum(X[None] - e(Y, 2)[:, None], wm - e(Y, 3)[:, None] - X[None]) * res + .5, 0, 1)
        save("slip_" + s.replace(".", ""), a, al)


def dial(res=64, d=30.0):
    """The watch's face: warm white, a minute track, twelve strokes, no name. Hands are parts of the set."""
    n = round(d * res); c0 = n / 2; a = np.ones((n, n, 3), np.float32) * np.array([.80, .775, .71], np.float32)
    a *= (1 + .006 * fbm(n, n, res, 1.2, 5, 3))[..., None]
    def dr(c, p):
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeCap(skia.Paint.kButt_Cap)
        for m in range(60):
            t = m * np.pi / 30; big = m % 5 == 0; q = m % 15 == 0
            r1, r0 = d / 2 - .75, d / 2 - (5.0 if q else 4.1 if big else 1.9); p.setStrokeWidth((1.05 if q else .72 if big else .16) * res)
            c.drawLine(c0 + r0 * res * np.sin(t), c0 - r0 * res * np.cos(t), c0 + r1 * res * np.sin(t), c0 - r1 * res * np.cos(t), p)
    save("dial", ink(a, mask(n, n, dr), res, 6, .020))


def card(res=24, d=122.0):
    """For the sketch with one pin and two lights: a round card with the night's times round its edge, 10.22 at the top, 3.42 at the foot."""
    n = round(d * res); c0 = n / 2; f = font("serif", 6.6 * res, 540); g = font("serif", 8.6 * res, 640)
    def dr(c, p):
        for s, a, ff in (("10.22pm", 0, f), ("12.50am", -72, f), ("1.05am", -100, f), ("3.35am", -152, f), ("2.20am", 88, f), ("2.40am", 116, f), ("3.42am", 180, g)):
            w = ff.measureText(s); x, y = c0 + 45.5 * res * np.sin(np.radians(a)), c0 - 47 * res * np.cos(np.radians(a)); c.drawString(s, x - w / 2, y + 2.2 * res, ff, p)
        p.setStyle(skia.Paint.kStroke_Style)
        for m in range(64):
            t = m * np.pi / 32; big = m % 8 == 0; p.setStrokeWidth((.30 if big else .14) * res); r0, r1 = 57.0 - (2.6 if big else 1.4), 57.0
            c.drawLine(c0 + r0 * res * np.sin(t), c0 - r0 * res * np.cos(t), c0 + r1 * res * np.sin(t), c0 - r1 * res * np.cos(t), p)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); al = np.clip((60.0 * res - np.hypot(xx - c0 + .5, yy - c0 + .5)) + .5, 0, 1)
    save("card", ink(sheet(d, d, res, 800), mask(n, n, dr), res, 801), al)


def screen_words(lines, res, w, h, size, lead, top, left, colour, wght=440):
    f = font("sans", size * res, wght)
    def d(c, p):
        for i, t in enumerate(lines): c.drawString(t, left * res, (top + i * lead) * res, f, p)
    return mask(w, h, d)[..., None] * np.array(colour, np.float32)


def screens(res=18):
    """His phone: nothing but the words that are in the record, in a plain bubble on a plain ground. Linear light, 1 = the glass's white."""
    w, h = round(SCREEN[0] * res), round(SCREEN[1] * res)
    for name, lines in (("days", ["at least", "2 or 3 days"]), ("keys", ["I already have", "the keys and", "won\u2019t be needing", "checking,", "thank you"]), ("idle", [])):
        g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]; a = np.ones((h, w, 3), np.float32) * ((1 - g) * np.array([.42, .58, .70]) + g * np.array([.30, .45, .57])).astype(np.float32)
        if lines:
            size, lead = (7.4, 9.6) if len(lines) < 3 else (6.5, 8.6); f = font("sans", size * res, 440); wd = max(f.measureText(t) for t in lines) / res
            bw, bh = wd + 9.0, lead * len(lines) + 6.4; x1 = SCREEN[0] - 3.6; x0 = x1 - bw; y0 = 46.0 - bh * .18
            b = mask(w, h, lambda c, p: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 * res, y0 * res, x1 * res, (y0 + bh) * res), 5.2 * res, 5.2 * res), p))[..., None]
            a = a * (1 - b) + np.array([.93, .97, 1.0], np.float32) * b
            k = screen_words(lines, res, w, h, size, lead, y0 + 3.2 + size * .93, x0 + 4.5, (1, 1, 1)); a = a * (1 - k) + np.array([.012, .016, .022], np.float32) * k
        save("screen_" + name, a)


def pages(res=24, which=(6, 12)):
    """Two pages of the judge's published remarks on their paper."""
    tmp = ROOT / "out/gfx/tex/.pdf"; tmp.mkdir(parents=True, exist_ok=True)
    for n in which:
        subprocess.run(["pdftoppm", "-r", str(round(res * 25.4)), "-gray", "-png", "-singlefile", "-f", str(n), "-l", str(n), REMARKS, str(tmp / f"p{n}")], check=True)
        g = cv2.imread(str(tmp / f"p{n}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255; g = cv2.resize(g, (210 * res, 297 * res), interpolation=cv2.INTER_AREA)
        save(f"page_{n}", ink(sheet(210, 297, res, 500 + n, (.850, .830, .775)), 1 - g, res, 600 + n))
        (tmp / f"p{n}.png").unlink()


def soft(res=5, blur=1.5, which=(1, 2, 3, 4, 5, 6)):
    """The judge's pages with their lines melted together (blur in mm: far more than a letter's height is wide), for leaves that only turn.
    They carry private names and a street, so nothing of them can be read at any size."""
    tmp = ROOT / "out/gfx/tex/.pdf"; tmp.mkdir(parents=True, exist_ok=True)
    for n in which:
        subprocess.run(["pdftoppm", "-r", str(round(res * 25.4)), "-gray", "-png", "-singlefile", "-f", str(n), "-l", str(n), REMARKS, str(tmp / f"s{n}")], check=True)
        g = cv2.imread(str(tmp / f"s{n}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255; g = cv2.GaussianBlur(cv2.resize(g, (210 * res, 297 * res), interpolation=cv2.INTER_AREA), (0, 0), blur * res)
        save(f"soft_{n}", sheet(210, 297, res, 560 + n, (.850, .830, .775)) * (1 - 1.15 * (1 - g))[..., None]); (tmp / f"s{n}.png").unlink()


if __name__ == "__main__":
    for k in sys.argv[1:] or ["halves", "slips", "dial", "card", "screens", "pages", "soft"]: globals()[k]()
