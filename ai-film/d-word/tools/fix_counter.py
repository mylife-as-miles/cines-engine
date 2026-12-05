"""Redraw a screen counter's digits in code, for free, when the model garbles them.

Made for take 3's terminal insert (CapCut take, 1 December 2026): the screen is held still, SOUL INTAKE reads 024 on
its first frame and 000 from its flash at frame 109 on, but in between the model's digits are garbled and count up
(025, 028, 051, 094...). Here every frame of the insert has its digits taken out (the dark pixels in the digits' box,
filled from the flat red bar around them) and drawn again in a bold sans (Inter Display ExtraBold, each digit centred in a fixed-width cell, fitted to the model's
own 024: the same height, right edge and baseline), in that frame's own digit colour, so the flash still reads. The
count: 024 held, then down on twos to 001, then 000 at the flash, as the prompt asked ("rolls down from 024 ... to
000").

Usage: fix_counter.py IN.mp4 OUT.mp4 [--pix-fmt yuv444p] [--check DIR]
"""
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
BOX = (908, 174, 1034, 238)          # x0, y0, x1, y1: around the digits, inside the red bar
TOP, BOTTOM, RIGHT = 182, 229, 1024  # the model's own 024: glyph top, bottom and right edge
FIRST, FLASH, LAST = 79, 109, 130    # the insert's frames; the flash where it reaches 000
ROLL = ["022", "020", "018", "016", "013", "011", "009", "007", "005", "003", "002", "001"]  # frames 85-108, twos
SWS = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]


def count_for(i):
    if i < 85:
        return "024"
    if i < FLASH:
        return ROLL[min(len(ROLL) - 1, (i - 85) // 2)]
    return "000"


def glyphs(text, colour, scale=4):
    """The digits drawn large and shrunk (smooth edges), fitted to the model's glyph height; each digit centred in a
    cell as wide as a 0 (fixed-width figures, so the count never shifts sideways as it rolls)."""
    font = ImageFont.truetype(FONT, 100 * scale)
    l, t, r, b = font.getbbox("024")
    size = int(100 * scale * (BOTTOM - TOP) * scale / (b - t))
    font = ImageFont.truetype(FONT, size)
    l0, t0, r0, b0 = font.getbbox("0")
    cell = font.getlength("0")
    pad = 4 * scale
    img = Image.new("L", (int(cell * len(text)) + 2 * pad, b0 - t0 + 2 * pad), 0)
    d = ImageDraw.Draw(img)
    for k, ch in enumerate(text):
        w = font.getlength(ch)
        d.text((pad + k * cell + (cell - w) / 2, pad - t0), ch, font=font, fill=255)
    a = np.array(img.resize((img.width // scale, img.height // scale), Image.LANCZOS)).astype(np.float32) / 255.0
    return a, 4  # alpha, and its margin in pixels


def fix(frame, i):
    x0, y0, x1, y1 = BOX
    reg = frame[y0:y1, x0:x1]
    gray = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bar = np.percentile(gray, 75)  # the red bar's own grey (about 105; brighter in the flash)
    dark = gray < bar * 0.72       # the digits (about 40; lighter in the flash, where a fixed threshold missed them)
    colour = np.median(reg[dark], 0) if dark.sum() > 50 else np.array([42, 36, 60])
    mask = np.zeros(frame.shape[:2], np.uint8)
    mask[y0:y1, x0:x1] = cv2.dilate(dark.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    out = cv2.inpaint(frame, mask, 3, cv2.INPAINT_TELEA).astype(np.float32)
    a, m = glyphs(count_for(i), colour)
    h, w = a.shape
    gy, gx = TOP - m, RIGHT + m - w
    out[gy:gy + h, gx:gx + w] = out[gy:gy + h, gx:gx + w] * (1 - a[:, :, None]) + colour[None, None, :] * a[:, :, None]
    return np.clip(out, 0, 255).astype(np.uint8)


def main():
    inp, outp = sys.argv[1], sys.argv[2]
    pix = sys.argv[sys.argv.index("--pix-fmt") + 1] if "--pix-fmt" in sys.argv else "yuv420p"
    check = sys.argv[sys.argv.index("--check") + 1] if "--check" in sys.argv else None
    cap = cv2.VideoCapture(inp)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w, h = int(cap.get(3)), int(cap.get(4))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(fps), "-i", "-", "-i", inp, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "12", "-preset", "slow", *SWS, "-pix_fmt", pix, "-c:a", "copy", outp],
                           stdin=subprocess.PIPE)
    i, strip = 0, []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        if FIRST <= i <= LAST:
            g = fix(f, i)
            if check and i % 3 == 1:
                strip.append(np.hstack([f[160:255, 880:1060], g[160:255, 880:1060]]))
            f = g
        enc.stdin.write(f.tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    if check:
        cv2.imwrite(f"{check}/counter_check.png", cv2.resize(np.vstack(strip), None, fx=2, fy=2,
                                                             interpolation=cv2.INTER_NEAREST))
    print("counter redrawn in frames", FIRST, "to", LAST)


if __name__ == "__main__":
    main()
