#!/usr/bin/env python3
"""The trailer's few editorial lines, set and moved with Cinetic v3's kinetic type (github.com/Leonxlnx/cinetic).

    out/cinetic-py tools/cinetic_type.py        # writes out/v7/type/<name>/0000.png ... (RGBA, 1920x1080)

Cinetic's rules as applied (research/cinetic-playbook.md §3): one optically centred line at a time, a few words,
ink about 6 % of frame height; word groups cut on in their final slots and settle up into place out of focus
(Phrase.read with a short half-life, blur falling with the remaining motion); no cross-dissolves: each line holds
and cuts out on the picture cut. The face is Cinzel 400 in gold, the game's own title look (option B, chosen by the
author: "Gold serif is fine"). A soft dark pool behind the words keeps them legible over busy gameplay.
"""
import os
import sys

sys.path.insert(0, "/home/user/leonxlnx/cinetic/skills/cinetic-studio/scripts")
import kinetic as kt  # noqa: E402
import skia as sk  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FACE = os.path.join(ROOT, "out", "fonts", "Cinzel-var.ttf")
OUT = os.path.join(ROOT, "out", "v7", "type")
W, H = 1920, 1080
GOLD, SHADOW = 0xFFF2DAA0, 0xD0000000

# name: (text, groups, onsets in frames, length in frames, size)
LINES = {
    "capture": ("EVERY CAPTURE IS A BATTLE", ["EVERY CAPTURE", "IS A BATTLE"], [0, 10], 66, 80),
    "spell": ("EVERY SPELL, A STORM", ["EVERY SPELL,", "A STORM"], [0, 10], 80, 84),
    "mobile": ("DESKTOP AND MOBILE", ["DESKTOP", "AND MOBILE"], [0, 9], 60, 84),
    "browser": ("NO DOWNLOAD. JUST PLAY.", ["NO DOWNLOAD.", "JUST PLAY."], [0, 12], 64, 80),
}


def render(name, text, groups, onsets, length, size):
    run = kt.title(FACE, text, size=size, center=(0.5, 0.5), axes={"wght": 550})
    phrase = kt.Phrase(run, groups)
    l, t, r, b = run.ink if hasattr(run, "ink") else (W * 0.2, H * 0.45, W * 0.8, H * 0.55)
    folder = os.path.join(OUT, name)
    os.makedirs(folder, exist_ok=True)
    for f in range(length):
        surface = sk.Surface(W, H)
        canvas = surface.getCanvas()
        canvas.clear(sk.ColorTRANSPARENT)
        # A soft pool of shade behind the line, there from the first word.
        pool = sk.Paint(AntiAlias=True, Color=0xC8000000)
        pool.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 56))
        canvas.drawRRect(sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(l - 120, t - 60, r + 120, b + 60), 70, 70), pool)
        for g in phrase.read(f, onsets, half=1.6, offset=(0, 14)):
            canvas.save()
            canvas.translate(0, 3)
            g.draw(canvas, SHADOW, blur=16)
            g.draw(canvas, 0xFF000000, blur=4)
            canvas.restore()
            g.draw(canvas, GOLD, start_color=0x00EBD299, blur=7)
        surface.makeImageSnapshot().save(os.path.join(folder, f"{f:04d}.png"), sk.kPNG)
    print(name, length, "frames", [round(v) for v in (l, t, r, b)])


if __name__ == "__main__":
    for key, spec in LINES.items():
        render(key, *spec)
