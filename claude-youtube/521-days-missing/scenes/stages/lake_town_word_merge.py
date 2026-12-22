"""The street with its words, laid over the plain street: every pixel that the words do not change is taken from the plain
picture, so the edit can wipe from one to the other and nothing else moves (two renders never carry the same noise).

    python scenes/stages/lake_town_word_merge.py out/stages/lake_town/color_street_night.png out/stages/lake_town/color_street_night_word.png

Both are shoot.py's delivered pictures (ungraded, same size). The second is overwritten with the merged picture and graded
again with shoot.py's own grade; its first state stays beside it as ..._word_full.png until it is deleted by hand.
The words' part is found by comparing the two: the letters, their light, their shadow, their reflection, with a soft edge.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

BOX = (0.03, 0.735, 0.70, 1.0)            # the part of the frame that the words, their shadow and their reflection may touch
STEP = 4.0                                # a change smaller than this (of 255, after a small blur) is noise


def grade():
    """shoot.py's grade, read from the file (importing it would start a render)."""
    s = (Path(__file__).resolve().parents[1] / "shoot.py").read_text()
    return "".join(re.findall(r'"([^"]*)"', re.search(r'^GRADE = \((.*?)\)\n', s, re.S | re.M).group(1)))


def merge(plain, word):
    a, b = (np.asarray(Image.open(p).convert("RGB"), np.float32) for p in (plain, word))
    if a.shape != b.shape:
        raise SystemExit(f"not the same size: {a.shape} and {b.shape}")
    h, w = a.shape[:2]
    d = Image.fromarray(np.clip(np.abs(b - a).max(2) * 8, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 640))
    on = np.asarray(d, np.float32) / 8 > STEP
    x0, y0, x1, y1 = (int(BOX[0] * w), int(BOX[1] * h), int(BOX[2] * w), int(BOX[3] * h))
    keep = np.zeros_like(on)
    keep[y0:y1, x0:x1] = on[y0:y1, x0:x1]
    r = 2 * int(w / 240) + 1
    m = Image.fromarray(keep.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(r)).filter(ImageFilter.GaussianBlur(w / 320))
    m = np.asarray(m, np.float32)[..., None] / 255
    out = np.where(m > 0.004, a * (1 - m) + b * m, a)
    print(f"words' part: {100 * float((m > 0.5).mean()):.1f} % of the frame; left out: {100 * float((on & ~keep).mean()):.2f} % of the frame differs elsewhere (noise)")
    return Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    plain, word = sys.argv[1:3]
    full = word.replace(".png", "_full.png")
    if not Path(full).exists():
        shutil.copy2(word, full)
    merge(plain, full).save(word)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", word, "-vf", grade(), word.replace(".png", "_graded.png")], check=True)
    print("wrote", word)
