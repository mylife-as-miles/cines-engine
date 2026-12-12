#!/usr/bin/env python3
"""SISYPHUS title card (shot 14): black, `SISYPHUS` centred in off-white, 2 s at 24 fps, 1920x1080.

The bible: "BLACK. SISYPHUS. One title, centred, off-white on black. No quotation, explanation or ending
statement." The title is on the cut (no fade in) unless --fade-in is given; it holds to the end.

Font: Cormorant Garamond (SIL Open Font Licence), fetched into out/fonts/ on first use from Google Fonts'
repository; nothing is committed.

  python3 tools/make_title.py out/title/S14_title.mov [--seconds 2] [--fade-in 0] [--still out/title/S14.png]
"""
import argparse, os, subprocess, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_URL = ("https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/"
            "CormorantGaramond%5Bwght%5D.ttf")
FONT = os.path.join(ROOT, "out", "fonts", "CormorantGaramond-wght.ttf")
W, H, FPS = 1920, 1080, 24
BLACK = (6, 6, 6)          # warm-neutral black, never zero (the bible's blacks)
OFF_WHITE = (236, 232, 223)
TEXT = "SISYPHUS"
SIZE = 78                  # px; cap height about 4.6 % of the frame
TRACK = 0.24               # letter spacing, in em
WEIGHT = 500


def font():
    if not os.path.exists(FONT):
        os.makedirs(os.path.dirname(FONT), exist_ok=True)
        urllib.request.urlretrieve(FONT_URL, FONT)
    f = ImageFont.truetype(FONT, SIZE)
    try:
        f.set_variation_by_axes([WEIGHT])
    except Exception:
        pass
    return f


def card(alpha=1.0):
    f = font()
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)
    track = TRACK * SIZE
    widths = [d.textlength(c, font=f) for c in TEXT]
    total = sum(widths) + track * (len(TEXT) - 1)
    # centre on the capitals' optical middle, not the font's line box
    top, bottom = f.getbbox("H")[1], f.getbbox("H")[3]
    y = (H - (bottom - top)) / 2 - top
    x = (W - total) / 2
    col = tuple(round(b + (o - b) * alpha) for o, b in zip(OFF_WHITE, BLACK))
    for c, w in zip(TEXT, widths):
        d.text((x, y), c, font=f, fill=col)
        x += w + track
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--seconds", type=float, default=2.0)
    ap.add_argument("--fade-in", type=int, default=0, help="frames of fade in from black (0: on the cut)")
    ap.add_argument("--still")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    n = round(a.seconds * FPS)
    if a.still:
        os.makedirs(os.path.dirname(os.path.abspath(a.still)), exist_ok=True)
        card().save(a.still)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    full = card().tobytes()
    for i in range(n):
        if a.fade_in and i < a.fade_in:
            p.stdin.write(card((i + 1) / (a.fade_in + 1)).tobytes())
        else:
            p.stdin.write(full)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == "__main__":
    main()
