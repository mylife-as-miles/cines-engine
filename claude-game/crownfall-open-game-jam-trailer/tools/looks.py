#!/usr/bin/env python3
"""Draw the trailer's candidate looks on the same moments, for the author to choose.

    python3 tools/looks.py --frames wide.png duel.png summon.png --out out/looks/BOARD_looks.jpg

Each frame is graded three ways (A Chronicle, B Epic, C Ember and ash), and a title card is drawn per look in
Crownfall's gold serif (Cinzel). The board is a grid: one row per look, one column per moment, plus the title.
Deterministic: no randomness, no clock. Frames are 1920x1080 (others are scaled to fit).
"""
import argparse
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CINZEL = os.path.join(ROOT, "out", "fonts", "Cinzel-var.ttf")


def load(path):
    im = Image.open(path).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))


def luma(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def s_curve(x, k):
    """Contrast around mid-grey; k=0 is identity."""
    return np.clip(0.5 + (x - 0.5) * (1 + k) - k * 4 * (x - 0.5) ** 3, 0, 1)


def vignette(strength, softness=0.65):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / np.sqrt(2)
    v = 1 - strength * np.clip((d - (1 - softness)) / softness, 0, 1) ** 1.6
    return v[..., None]


def saturation(a, s):
    l = luma(a)[..., None]
    return np.clip(l + (a - l) * s, 0, 1)


def look_a(a):
    """Chronicle: the game as it is, a gentle filmic finish."""
    a = s_curve(a, 0.18)
    a = a * np.array([1.02, 1.0, 0.97], np.float32)
    a = saturation(a, 1.05)
    return np.clip(a * vignette(0.25), 0, 1)


def look_b(a):
    """Epic: 2.39:1, deeper blacks, warm highlights over cool shadows, light haze."""
    a = s_curve(a, 0.32)
    a = np.clip((a - 0.025) / 0.975, 0, 1)
    l = luma(a)[..., None]
    shadow_tint = np.array([0.86, 0.98, 1.10], np.float32)
    high_tint = np.array([1.10, 1.00, 0.84], np.float32)
    w = np.clip((l - 0.15) / 0.6, 0, 1)
    a = a * (shadow_tint * (1 - w) + high_tint * w)
    a = saturation(a, 0.92)
    glow = np.asarray(to_img(np.clip(a - 0.72, 0, 1)).filter(ImageFilter.GaussianBlur(28))).astype(np.float32) / 255
    a = a + glow * 0.35 + 0.018  # bloom on the light, a little haze in the blacks
    a = np.clip(a * vignette(0.42), 0, 1)
    bar = round((H - W / 2.39) / 2)
    a[:bar] = 0
    a[H - bar:] = 0
    return a


def look_c(a):
    """Ember and ash: colour drained to ash, only fire, gold and spell light keep it."""
    mx, mn = a.max(-1), a.min(-1)
    sat = (mx - mn) / (mx + 1e-4)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    warm = np.clip((r - b) * 3.0, 0, 1) * np.clip((r - g * 0.55) * 3.0, 0, 1)  # reds, oranges, golds
    bright = np.clip((mx - 0.72) * 4.0, 0, 1) * np.clip(sat * 2.0, 0, 1)        # spell light
    keep = np.clip(np.maximum(warm, bright), 0, 1)[..., None]
    keep = np.asarray(to_img(np.repeat(keep, 3, -1)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)[..., :1] / 255
    l = luma(a)[..., None]
    ash = l * np.array([0.93, 0.95, 1.0], np.float32)
    a = ash * (1 - keep) + saturation(a, 1.35) * keep
    a = s_curve(a, 0.35)
    return np.clip(a * vignette(0.5), 0, 1)


LOOKS = [("A", "Chronicle", look_a), ("B", "Epic", look_b), ("C", "Ember and ash", look_c)]


def font(size, weight=700):
    f = ImageFont.truetype(CINZEL, size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def gold_text(canvas, text, size, cy, weight=700, tracking=0.12):
    """Forged gold: a vertical bronze-gold-amber fill, a bevel from the blurred mask, a faint warm glow."""
    f = font(size, weight)
    widths = [f.getlength(ch) for ch in text]
    track = size * tracking
    total = sum(widths) + track * (len(text) - 1)
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    x = (W - total) / 2
    asc, desc = f.getmetrics()
    top = cy - (asc + desc) / 2
    for ch, w in zip(text, widths):
        d.text((x, top), ch, font=f, fill=255)
        x += w + track
    m = np.asarray(mask).astype(np.float32) / 255
    ys = np.nonzero(m.max(1) > 0.5)[0]
    y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, H)
    t = np.clip((np.arange(H, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None]
    stops = [(0.0, (0.43, 0.27, 0.10)), (0.38, (0.98, 0.86, 0.55)), (0.52, (0.80, 0.58, 0.24)),
             (0.80, (0.62, 0.40, 0.14)), (1.0, (0.90, 0.70, 0.36))]
    fill = np.zeros((H, 1, 3), np.float32)
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        k = np.clip((t - t0) / (t1 - t0), 0, 1)
        inside = (t >= t0) & (t <= t1)
        fill = np.where(inside[..., None], np.array(c0) * (1 - k[..., None]) + np.array(c1) * k[..., None], fill)
    fill = np.broadcast_to(fill, (H, W, 3))
    blur = np.asarray(mask.filter(ImageFilter.GaussianBlur(max(1, size / 40)))).astype(np.float32) / 255
    gy, gx = np.gradient(blur)
    bevel = np.clip(0.5 + (-gy * 0.8 - gx * 0.3) * size * 0.35, 0, 1)[..., None]
    face = np.clip(fill * (0.65 + 0.7 * bevel), 0, 1)
    glow = np.asarray(mask.filter(ImageFilter.GaussianBlur(size / 6))).astype(np.float32)[..., None] / 255
    canvas = canvas + glow * np.array([0.35, 0.18, 0.04], np.float32) * 0.5
    return np.clip(canvas * (1 - m[..., None]) + face * m[..., None], 0, 1)


def plain_text(canvas, text, size, cy, colour=(0.86, 0.80, 0.68), weight=500, tracking=0.28):
    """Words in the picture: light lettering over a soft dark shadow, so they hold 3:1 on bright frames."""
    f = font(size, weight)
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    widths = [f.getlength(ch) for ch in text]
    track = size * tracking
    total = sum(widths) + track * (len(text) - 1)
    x = (W - total) / 2
    asc, desc = f.getmetrics()
    top = cy - (asc + desc) / 2
    for ch, w in zip(text, widths):
        d.text((x, top), ch, font=f, fill=255)
        x += w + track
    m = np.asarray(mask).astype(np.float32)[..., None] / 255
    shadow = np.asarray(mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(size * 0.45))).astype(np.float32)[..., None] / 255
    canvas = canvas * (1 - np.clip(shadow * 1.6, 0, 0.78))
    return np.clip(canvas * (1 - m) + np.array(colour, np.float32) * m, 0, 1)


def title_card(key, bg):
    """The end title per look: CROWNFALL in forged gold, the call to action below it."""
    if key == "A":
        canvas = np.zeros((H, W, 3), np.float32) + np.array([0.035, 0.03, 0.028], np.float32)
    elif key == "B":
        canvas = look_b(bg) * 0.32
    else:
        canvas = look_c(bg) * 0.38
    canvas = gold_text(canvas, "CROWNFALL", 150, H / 2 - 30)
    canvas = plain_text(canvas, "PLAY FREE IN YOUR BROWSER", 38, H / 2 + 100)
    return canvas


def card_line(canvas, key, text):
    """A line of words in the picture, placed by the look's rule."""
    if key == "B":
        bar = round((H - W / 2.39) / 2)
        return plain_text(canvas, text, 34, H - bar / 2, weight=600, tracking=0.32)
    return plain_text(canvas, text, 46, H * 0.84, weight=600, tracking=0.30)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--frames", nargs="+", required=True, help="moments to grade, 1920x1080")
    p.add_argument("--labels", nargs="*", default=None)
    p.add_argument("--line", default="EVERY CAPTURE IS A BATTLE", help="words drawn on the second moment")
    p.add_argument("--out", required=True)
    p.add_argument("--full", default=None, help="also write every graded frame at full size into this folder")
    a = p.parse_args()
    frames = [load(f) for f in a.frames]
    labels = a.labels or [os.path.splitext(os.path.basename(f))[0] for f in a.frames]
    tw, th = 640, 360
    pad, head, side = 16, 64, 300
    cols = len(frames) + 1
    board = Image.new("RGB", (side + cols * (tw + pad) + pad, head + 3 * (th + pad) + pad), (14, 13, 12))
    d = ImageDraw.Draw(board)
    lab = ImageFont.truetype(CINZEL, 26)
    for j, name in enumerate(labels + ["title"]):
        d.text((side + pad + j * (tw + pad), 20), name.upper(), font=lab, fill=(200, 190, 170))
    for i, (key, name, fn) in enumerate(LOOKS):
        y = head + pad + i * (th + pad)
        d.text((24, y + th / 2 - 34), key, font=ImageFont.truetype(CINZEL, 40), fill=(226, 190, 120))
        d.text((24, y + th / 2 + 14), name, font=lab, fill=(200, 190, 170))
        outs = [fn(f) for f in frames]
        if len(outs) > 1:
            outs[1] = card_line(outs[1], key, a.line)
        outs.append(title_card(key, frames[-1]))
        for j, o in enumerate(outs):
            im = to_img(o)
            if a.full:
                os.makedirs(a.full, exist_ok=True)
                im.save(os.path.join(a.full, f"{key}-{(labels + ['title'])[j]}.png"))
            board.paste(im.resize((tw, th), Image.LANCZOS), (side + pad + j * (tw + pad), y))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    board.save(a.out, quality=92)
    print(a.out, board.size)


if __name__ == "__main__":
    main()
