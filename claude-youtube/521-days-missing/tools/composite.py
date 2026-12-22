"""Corner-pin compositing for tools/assemble.py: a page or a screen's contents laid into a plate (ported from the last
film's gfx/doc_composite.py, with what this film needs and nothing of that film's special cases).

The plate's corner pins come from scenes/shoot.py's `final_<cam>.corners.json` (setkit.screen_frame_metadata: top_left,
top_right, bottom_right, bottom_left in the plate's pixels, with the render's `resolution`). Each output frame warps the
texture straight into the frame through one homography (texture corners -> pins -> the plate's move), so text stays sharp
at any zoom, and multiplies it into the lit plate in linear light: a screen's contents scale the blank display's own glow
(an emissive face; `tex_gain` is its backlight), a page is an albedo (paper 1.0, ink about 0.07, a pale marker yellow)
under the plate's lamp, lifted by `page_gain`. The film's grade comes after, in the assembler, with the plate's.

Phrase marks (pages from a PDF only, where the words have boxes): a hand's stroke under each line of a phrase, ending
at the mark's time + dur x lines; lines written in order. Contact details (emails, phone numbers) are erased from every
page's ink and word list, whatever a shot frames. `soft` phrases are blurred in page space (never readable).
"""
import atexit
import json
import os
import re
import subprocess
from html import unescape

import cv2
import numpy as np

W, H = 1920, 1080


def srgb_to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def load_pins(path, plate_w, plate_h, which=None):
    """The four pins as a 4x2 array in the plate image's pixels (scaled from the render's resolution)."""
    cj = json.load(open(path))
    if "pages" in cj:
        pins = cj["pages"][which or 0]["corners"]
    elif "screens" in cj:
        pins = cj["screens"][which or 0]["corners"]
    else:
        pins = cj["corners"]
    rw, rh = cj.get("resolution", [plate_w, plate_h])
    q = np.float64([pins["top_left"], pins["top_right"], pins["bottom_right"], pins["bottom_left"]])
    return q * [plate_w / rw, plate_h / rh]


class PdfPage:
    """A PDF page rasterised once (pdftoppm, grey) with its word boxes (pdftotext -bbox)."""
    def __init__(self, pdf, page=1, dpi=300, cache="/tmp"):
        st = os.stat(pdf)
        stem = os.path.join(cache, f"page_{os.path.basename(pdf)}_{st.st_size}_{int(st.st_mtime)}_{page}_{dpi}")
        if not os.path.exists(stem + ".png"):
            subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-gray", "-png", "-singlefile",
                            pdf, stem], check=True)
        g = cv2.imread(stem + ".png", cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        self.h, self.w = g.shape
        self.ink = np.clip((1.0 - g) * 1.08, 0, 1)
        html = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), "-bbox", pdf, "-"],
                              capture_output=True, text=True, check=True).stdout
        s = dpi / 72.0
        words = [(unescape(m.group(5)), float(m.group(1)) * s, float(m.group(2)) * s, float(m.group(3)) * s, float(m.group(4)) * s)
                 for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', html)]
        contact = re.compile(r'@|^\(?\d{3}\)?[-.\s]?\d{3}[-.]\d{4}$|^\d{3}[-.]\d{4}$')
        self.words = []
        for w in words:
            if contact.search(w[0]):          # a person's contact details never reach the screen
                py, px = 0.06 * (w[4] - w[2]), 0.3 * (w[4] - w[2])
                self.ink[int(max(0, w[2] - py)):int(min(self.h, w[4] + py)), int(max(0, w[1] - px)):int(min(self.w, w[3] + px))] = 0
            else:
                self.words.append(w)

    def find(self, phrase):
        """The word boxes of a phrase (first occurrence), grouped into lines."""
        target = [norm(w) for w in phrase.split() if norm(w)]
        toks = [norm(w[0]) for w in self.words]
        for i in range(len(toks)):
            j, k = i, 0
            while j < len(toks) and k < len(target):
                if not toks[j]:
                    j += 1; continue
                if toks[j] != target[k]:
                    break
                j += 1; k += 1
            if k == len(target):
                lines = []
                for b in [w[1:] for w in self.words[i:j] if norm(w[0])]:
                    if lines and abs(b[1] - lines[-1][-1][1]) < 0.5 * (b[3] - b[1]):
                        lines[-1].append(b)
                    else:
                        lines.append([b])
                return lines
        raise ValueError(f"phrase not found on the page: {phrase!r}")


class ImagePage:
    """A page given as an image (a scan): its ink from its grey levels; no word boxes, so no marks."""
    def __init__(self, path):
        g = cv2.imread(path, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        self.h, self.w = g.shape
        self.ink = np.clip((1.0 - g) * 1.08, 0, 1)
        self.words = []

    def find(self, phrase):
        raise ValueError("an image page has no word boxes: marks need a PDF page")


class Texture:
    """A moving texture (a rendered canvas page) read frame by frame in order; RGB 0..1. Frames past its end hold."""
    def __init__(self, path, alpha=False):
        s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                       "-of", "json", path], capture_output=True, text=True, check=True).stdout)["streams"][0]
        self.w, self.h, self.path = int(s["width"]), int(s["height"]), path
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf",
                                      "scale=in_color_matrix=auto:in_range=auto:flags=bicubic+accurate_rnd+full_chroma_int,format=rgb24",
                                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        atexit.register(self.proc.kill)
        self.i, self.img = -1, None

    def get(self, k):
        while self.i < k:
            b = self.proc.stdout.read(self.w * self.h * 3)
            if len(b) < self.w * self.h * 3:
                break
            self.img, self.i = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3).astype(np.float32) / 255.0, self.i + 1
        return self.img


def ease_stroke(u, a=0.2):
    u = min(max(u, 0.0), 1.0)
    v = 1.0 / (1.0 - a)
    if u < a:
        return 0.5 * v * u * u / a
    if u > 1 - a:
        return 1.0 - 0.5 * v * (1 - u) ** 2 / a
    return 0.5 * v * a + v * (u - a)


def stroke_band(line, i, n, pad=(0.25, 0.25)):
    x0 = min(b[0] for b in line); x1 = max(b[2] for b in line)
    y0 = min(b[1] for b in line); y1 = max(b[3] for b in line)
    em = y1 - y0
    x0 -= pad[0] * em; x1 += (pad[1] if i == n - 1 else 0.25) * em
    base, xh = y0 + 0.77 * em, 0.42 * em
    return x0, x1, base - 1.12 * xh, base + 0.20 * xh, em


def stroke_mask(line, i, n, p, sigma, seed):
    """Coverage of one line's marker stroke written to fraction p, as (box, y0, x0) in page pixels; a dry edge."""
    if p <= 0:
        return None
    x0, x1, y0, y1, em = stroke_band(line, i, n)
    rng = np.random.default_rng(seed)
    knots = rng.normal(0, 0.035 * em, size=(2, max(4, int((x1 - x0) // 160) + 2)))
    xe = x0 + (x1 - x0) * p
    xs = np.arange(int(np.floor(x0)), int(np.ceil(xe)))
    if len(xs) < 2:
        return None
    kx = np.linspace(x0, x1, knots.shape[1])
    top = y0 + np.interp(xs + 0.5, kx, knots[0]); bot = y1 + np.interp(xs + 0.5, kx, knots[1])
    m = int(np.ceil(3 * sigma)) + 2
    ry0, ry1 = int(np.floor(top.min())) - m, int(np.ceil(bot.max())) + m
    rx0, rx1 = xs[0] - m, xs[-1] + 1 + m
    ys = np.arange(ry0, ry1)[:, None].astype(np.float32)
    cov = np.clip(np.minimum(bot[None, :], ys + 1) - np.maximum(top[None, :], ys), 0, 1)
    colw = np.clip(np.minimum(xs + 1, xe) - np.maximum(xs, x0), 0, 1)
    box = np.zeros((ry1 - ry0, rx1 - rx0), np.float32)
    box[:, m:m + len(xs)] = cov * colw[None, :]
    if sigma > 0.05:
        box = cv2.GaussianBlur(box, (0, 0), sigma)
    return box, ry0, rx0


MARKER_RGB = [1.0, 1.0, 0.35]


class Composite:
    """Everything for one shot: the plate (RGB u8), its pins, the texture or page, the marks. frame(k, A) gives the
    output frame k for the plate-to-output affine A (2x3), ungraded, RGB u8."""

    def __init__(self, plate_rgb, pins, kind, tex=None, page=None, marks=(), soft=(), fps=24, tex_gain=1.0, page_gain=1.6,
                 glow=None, tex_blur_px=0.6):
        self.plate = plate_rgb.astype(np.float32) / 255.0
        self.plate_lin = srgb_to_lin(self.plate)
        self.pins, self.kind, self.tex, self.page, self.fps = pins, kind, tex, page, fps
        self.gain = tex_gain if kind == "screen" else page_gain
        self.glow, self.blur = glow, tex_blur_px
        src = tex or page
        self.src_q = np.float32([[0, 0], [src.w, 0], [src.w, src.h], [0, src.h]])
        self.H_pp = cv2.getPerspectiveTransform(self.src_q, np.float32(pins)).astype(np.float64)
        self.yellow = srgb_to_lin(np.float32(MARKER_RGB))
        self.ink = None
        self.strokes = []
        if page is not None:
            ink = page.ink.copy()
            for phrase in soft:
                for line in page.find(phrase):
                    y0 = int(min(b[1] for b in line) - 6); y1 = int(max(b[3] for b in line) + 6)
                    ink[y0:y1] = cv2.GaussianBlur(ink[y0:y1], (0, 0), 14) * 0.85
            self.ink = ink
            for mi, mk in enumerate(marks):           # each line's stroke spends `swipe` frames, the lines in order
                lines = page.find(mk["phrase"])
                n, d, swipe = len(lines), mk.get("dur", 0.5), mk.get("swipe_frames", 20)
                te = mk["t"] + d * n
                for i in reversed(range(n)):
                    T = swipe / fps
                    self.strokes.append(dict(line=lines[i], i=i, n=n, t=te - T, T=T, seed=7 + 31 * mi + i))
                    te = te - T - 2 / fps

    def page_albedo(self, t, scale):
        mk = np.zeros((self.page.h, self.page.w), np.float32)
        sigma = 0.35 / max(scale, 1e-3)              # the marker's edge feather: about 0.35 px on screen
        for st in self.strokes:
            u = (t - st["t"]) / st["T"]
            r = stroke_mask(st["line"], st["i"], st["n"], ease_stroke(u), sigma, st["seed"]) if u > 0 else None
            if r is None:
                continue
            box, by, bx = r
            ya, yb, xa, xb = max(by, 0), min(by + box.shape[0], self.page.h), max(bx, 0), min(bx + box.shape[1], self.page.w)
            if ya < yb and xa < xb:
                mk[ya:yb, xa:xb] = np.maximum(mk[ya:yb, xa:xb], box[ya - by:yb - by, xa - bx:xb - bx])
        ink_lin = 1.0 - 0.93 * self.ink
        return np.stack([ink_lin * (1 - mk + mk * self.yellow[i]) for i in range(3)], -1)

    def frame(self, k, A):
        A3 = np.vstack([A, [0, 0, 1]])
        Ht = A3 @ self.H_pp
        base = cv2.warpAffine(self.plate_lin, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        scale = np.sqrt(abs(np.linalg.det(Ht[:2, :2])))
        if self.tex is not None:
            alb = srgb_to_lin(self.tex.get(k)).astype(np.float32)
        else:
            alb = self.page_albedo(k / self.fps, scale)
        edge = dict(borderMode=cv2.BORDER_REPLICATE) if self.kind == "screen" else dict(borderValue=(1, 1, 1))
        if scale < 0.8:                               # pre-scale near the output scale so the warp does not alias
            f = max(scale * 1.25, 0.05)
            small = cv2.resize(alb, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            alb_w = cv2.warpPerspective(small, Ht @ np.diag([1 / f, 1 / f, 1.0]), (W, H), flags=cv2.INTER_LINEAR, **edge)
        else:
            alb_w = cv2.warpPerspective(alb, Ht, (W, H), flags=cv2.INTER_LINEAR, **edge)
        alb_w = cv2.GaussianBlur(alb_w, (0, 0), self.blur)
        q = cv2.perspectiveTransform(self.src_q[None].astype(np.float64), Ht)[0]
        pm = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(pm, np.int32(np.round(np.clip(q, -1e5, 1e5) * 16)), 255, lineType=cv2.LINE_AA, shift=4)
        if self.kind == "screen":                     # the blank display's own light must not stand as a line round the picture
            pm = cv2.dilate(pm, np.ones((5, 5), np.uint8))
        pm = cv2.GaussianBlur(pm.astype(np.float32) / 255.0, (0, 0), 0.8)
        lit = base * (1 + (alb_w - 1) * pm[..., None])
        if self.gain != 1.0:                          # the screen's backlight or the page's own exposure, a hue-keeping shoulder
            lit *= (1.0 + (self.gain - 1.0) * pm)[..., None]
            mx = lit.max(-1, keepdims=True)
            knee = 0.8
            soft = knee + (1 - knee) * np.tanh((mx - knee) / (1 - knee))
            lit = np.where(mx > knee, lit * soft / np.maximum(mx, 1e-6), lit)
        if self.glow:                                 # the face's light spilling past its edge (sigma in output px)
            spill = cv2.GaussianBlur(lit * pm[..., None], (0, 0), self.glow.get("sigma_px", 14) * max(scale, 0.3))
            lit = lit + self.glow.get("gain", 0.12) * spill * (1 - pm)[..., None]
        return (lin_to_srgb(lit) * 255 + 0.5).astype(np.uint8)
