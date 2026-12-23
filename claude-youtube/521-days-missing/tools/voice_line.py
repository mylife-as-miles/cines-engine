#!/usr/bin/env python3
"""A thin line that moves with a voice, on the glowing laptop of the call room (v2-01-04, v2-07-09).

The call is never shown: no face, no window, no text, only this line, so that the lit screen reads as somebody speaking. It is
drawn in the plane of the screen (the corners beside the picture) and mixed into the finished picture as light:

    <gfx python> tools/voice_line.py [--n 60] [--still OUT.jpg]

writes out/stages/call_room/line/over_%02d.png, a row that runs in a loop (the last state leads into the first)."""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "out/stages/call_room"
SW, SH = 1600, 1000                                   # the screen's own drawing


def loudness(n):
    """How loud the voice is in each of the n states, 0 to 1: a few words, a breath, a few words; the same at both ends."""
    t = np.arange(n) / n
    words = [(.03, .05, .7), (.12, .04, 1.0), (.20, .05, .6), (.29, .04, .85), (.37, .05, .45), (.56, .045, .75), (.65, .04, 1.0), (.73, .05, .65), (.82, .04, .8)]
    out = np.zeros(n)
    for at, wide, much in words:
        d = np.abs((t - at + .5) % 1 - .5)
        out = np.maximum(out, much * np.exp(-(d / wide) ** 2 * 1.6))
    return .06 + .94 * out


def line(i, n, loud):
    """One state of the line on the screen's own plane: brightness 0 to 1."""
    x = np.linspace(-1, 1, SW)
    p = 2 * np.pi * i / n                              # every part runs a whole number of times in the loop
    wave = (.50 * np.sin(13 * x + 5 * p) + .30 * np.sin(23 * x - 7 * p + 1.1) + .18 * np.sin(37 * x + 9 * p + 2.3) + .07 * np.sin(61 * x - 11 * p + .4))
    y = SH * (.5 + .17 * loud[i] * wave * np.exp(-(x / .46) ** 2 * 1.5))
    pts = np.stack([np.linspace(0, SW, SW), y], 1)[int(SW * .1):int(SW * .9)]
    pic = np.zeros((SH, SW), np.float32)
    cv2.polylines(pic, [np.int32(np.round(pts * 16))], False, 1.0, 13, cv2.LINE_AA, 4)
    fade = np.clip((.8 - np.abs(x)) / .28, 0, 1)
    return cv2.GaussianBlur(pic, (0, 0), 1.6) * (fade * fade * (3 - 2 * fade))[None]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=48)
    ap.add_argument("--still")
    a = ap.parse_args()
    base = cv2.imread(str(STAGE / "color_over.png")).astype(np.float32) / 255
    c = json.load(open(STAGE / "color_over.corners.json"))["corners"]
    q = np.float32([c[k] for k in ("top_left", "top_right", "bottom_right", "bottom_left")])
    H = cv2.getPerspectiveTransform(np.float32([[0, 0], [SW, 0], [SW, SH], [0, SH]]), q)
    loud, lin = loudness(a.n), base ** 2.2
    light = np.float32([.42, .80, 1.0])                # pale gold (BGR), a touch lighter than the lit screen
    out = STAGE / "line"
    out.mkdir(exist_ok=True)
    for i in ([4, 15, 27, 39] if a.still else range(a.n)):
        k = line(i, a.n, loud)
        soft = cv2.GaussianBlur(k, (0, 0), 16) * .55
        k, soft = (cv2.warpPerspective(v, H, (1920, 1080), flags=cv2.INTER_AREA) for v in (k, soft))
        pic = lin * (1 - .92 * k[..., None]) + .92 * k[..., None] * light + soft[..., None] * light * .30
        pic = (np.clip(pic, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)
        if a.still:
            crop = pic[400:800, 560:1160]
            sheet = crop if i == 4 else np.hstack([sheet, crop])
        else:
            cv2.imwrite(str(out / f"over_{i:02d}.png"), pic, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    if a.still:
        cv2.imwrite(a.still, sheet, [1, 92])


if __name__ == "__main__":
    sys.exit(main())
