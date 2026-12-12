#!/usr/bin/env python3
"""King of Kings, RUN:TIME cut: the title card (1:26 to 1:30), 4 s at 24 fps.

The bible (p.18): "Titles. Small capitals, widely spaced, bone on black." The screenplay ends:
CUT TO BLACK. A great mechanical lock CLOSES. SUPER: "CROWNFALL: KING OF KINGS". One deep engine STROKE.
So the card is black for the lock, the title appears on the cut after it, with the credit smaller
beneath, and holds to the end. The sounds are laid in the edit from an AI sound model.

Font: Cormorant Garamond (SIL Open Font Licence), fetched into out/fonts/ on first use; nothing is
committed. Size follows the frame (default 1920x816, 2.35:1, matching a 21:9 delivery).

  python3 tools/make_title.py out/title/title.mp4 [--size 1920x816] [--black 0.75] [--still out/title/title.png]
"""
import argparse, os, subprocess, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_URL = ("https://raw.githubusercontent.com/google/fonts/main/ofl/cormorantgaramond/"
            "CormorantGaramond%5Bwght%5D.ttf")
FONT = os.path.join(ROOT, "out", "fonts", "CormorantGaramond-wght.ttf")
FPS = 24
BLACK = (8, 8, 8)
BONE = (217, 210, 194)     # #D9D2C2
TITLE = "CROWNFALL: KING OF KINGS"
CREDIT = "A FILM BY OSITA MILES"


def font(px, weight):
    if not os.path.exists(FONT):
        os.makedirs(os.path.dirname(FONT), exist_ok=True)
        urllib.request.urlretrieve(FONT_URL, FONT)
    f = ImageFont.truetype(FONT, px)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def spaced(d, text, f, track_em, cx, y, fill):
    track = track_em * f.size
    widths = [d.textlength(c, font=f) for c in text]
    x = cx - (sum(widths) + track * (len(text) - 1)) / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + track


def card(W, H, show=True):
    img = Image.new("RGB", (W, H), BLACK)
    if not show:
        return img
    d = ImageDraw.Draw(img)
    big = font(round(H * 0.058), 500)       # cap height about 3.9 % of the frame
    small = font(round(H * 0.027), 500)
    top, bottom = big.getbbox("H")[1], big.getbbox("H")[3]
    cap = bottom - top
    y = (H - cap) / 2 - top - cap * 0.6
    spaced(d, TITLE, big, 0.22, W / 2, y, BONE)
    s_top = small.getbbox("H")[1]
    spaced(d, CREDIT, small, 0.30, W / 2, y + top + cap * 2.4 - s_top, BONE)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--size", default="1920x816")
    ap.add_argument("--seconds", type=float, default=4.0)
    ap.add_argument("--black", type=float, default=0.75, help="seconds of black before the title (the lock)")
    ap.add_argument("--still")
    a = ap.parse_args()
    W, H = (int(v) for v in a.size.split("x"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.still:
        os.makedirs(os.path.dirname(os.path.abspath(a.still)), exist_ok=True)
        card(W, H).save(a.still)
    n, nb = round(a.seconds * FPS), round(a.black * FPS)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    black, full = card(W, H, False).tobytes(), card(W, H).tobytes()
    for i in range(n):
        p.stdin.write(black if i < nb else full)
    p.stdin.close()
    sys.exit(p.wait())


if __name__ == "__main__":
    main()
