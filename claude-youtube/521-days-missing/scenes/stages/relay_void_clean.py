"""Clean the finals of relay_void's `phones` and `phone_one` cameras in 2D (22 Dec): the denoiser had drawn the floor's
hairlines as worm-like squiggles, the glass's wipe marks as short dashes and the thin rims with a serrated edge. (The
materials have since lost those scales; a new render may not need this. After one, delete the *_uncleaned.png first.)

    python3 scenes/stages/relay_void_clean.py        # system python: numpy, Pillow, ffmpeg

One pass, the same masks and kernels for both states of a pair, so it stays registered to the pixel. From the untouched
raws (kept as final_<camera>_<state>_uncleaned.png) it writes final_<camera>_<state>.png and _graded.png with shoot.py's
own grade. phone_one has only the first step, a faint mottling on the dim floor behind the pool; phones has all three:
  floor   from the near edge of the lit ellipse down, the phones and their contact shadows left out (they neither change nor
          bleed): a horizontal-leaning blur, 34 x 5 px, narrowed to 9 x 4 px along the upright edges of the reflections
  glass   inside the left phone's bezel: blurred within the mask only, so it becomes a clean dark gradient
  rims    the straight part of the phones' upright edges: a blur along the edge only
"""
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "out", "stages", "relay_void")
W, H = 1920, 1080
LEFT, RIGHT = (496, 401, 691, 799), (1229, 401, 1424, 799)          # the phones' boxes: x0, y0, x1, y1
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def ramp(v, a, b):
    t = np.clip((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def rounded(box, grow, r, feather):
    """1 inside the rounded box grown by `grow`, falling to 0 over `feather` px outside it."""
    x0, y0, x1, y1 = box[0] - grow, box[1] - grow, box[2] + grow, box[3] + grow
    qx = np.abs(xx - (x0 + x1) / 2) - ((x1 - x0) / 2 - r)
    qy = np.abs(yy - (y0 + y1) / 2) - ((y1 - y0) / 2 - r)
    d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
    return 1.0 - ramp(d, 0.0, feather)


def blur1(a, s, axis):
    if s <= 0:
        return a
    k = np.exp(-0.5 * (np.arange(-int(3 * s), int(3 * s) + 1) / s) ** 2).astype(np.float32)
    k /= k.sum()
    p = len(k) // 2
    a = np.moveaxis(a, axis, 0)
    b = np.pad(a, [(p, p)] + [(0, 0)] * (a.ndim - 1), mode="reflect")
    out = np.zeros_like(a)
    for i, w in enumerate(k):
        out += w * b[i:i + a.shape[0]]
    return np.moveaxis(out, 0, axis)


def masked_blur(img, w, sx, sy):
    """Blur that takes nothing from where w is 0."""
    n = blur1(blur1(img * w[..., None], sx, 1), sy, 0)
    d = blur1(blur1(w, sx, 1), sy, 0)
    return n / np.maximum(d, 1e-4)[..., None]


def masks():
    keep = np.maximum(rounded(LEFT, 1, 28, 3), rounded(RIGHT, 1, 28, 3))
    for x0, _, x1, y1 in (LEFT, RIGHT):                                # the contact shadow under each phone
        keep = np.maximum(keep, ramp(xx, x0 + 2, x0 + 18) * ramp(-xx, -(x1 - 2), -(x1 - 18)) * ramp(-yy, -(y1 + 14), -(y1 + 4))
                          * ramp(yy, y1 - 12, y1 - 4))
    floor = ramp(yy, 676, 722) * (1.0 - keep)
    near = np.zeros((H, W), np.float32)                                # the upright edges of the reflections
    for x in (LEFT[0], LEFT[2], RIGHT[0], RIGHT[2]):
        near = np.maximum(near, 1.0 - ramp(np.abs(xx - x), 14, 60))
    near *= ramp(yy, 792, 812)
    glass = rounded((LEFT[0] + 11, LEFT[1] + 11, LEFT[2] - 11, LEFT[3] - 11), 0, 18, 2.5)
    rims = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in (LEFT, RIGHT):
        along = ramp(yy, y0 + 34, y0 + 60) * ramp(-yy, -(y1 - 34), -(y1 - 60))
        for x in (x0, x1):
            rims = np.maximum(rims, along * (1.0 - ramp(np.abs(xx - x), 4, 7)))
    return floor, 1.0 - keep, near, glass, rims


PHONE1 = (912, 622, 1006, 960)


def masks_phone_one():
    outside = 1.0 - rounded(PHONE1, 1, 14, 3)
    floor = ramp(yy, 728, 762) * (1.0 - ramp(yy, 868, 905)) * outside
    return floor, outside


def grade():
    src = open(os.path.join(HERE, "..", "shoot.py")).read()
    return "".join(re.findall(r'"([^"]*)"', re.search(r"^GRADE = \((.*?)\)\s*(#.*)?$", src, re.S | re.M).group(1)))


def save(a, path, dither):
    Image.fromarray(np.clip(np.round(a + dither), 0, 255).astype(np.uint8)).save(path)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", grade(), path.replace(".png", "_graded.png")],
                   check=True)
    print("cleaned", os.path.basename(path))


def load(camera, state):
    path = os.path.join(OUT, f"final_{camera}_{state}.png")
    raw = path.replace(".png", "_uncleaned.png")
    if not os.path.exists(raw):
        os.rename(path, raw)
    return path, np.asarray(Image.open(raw).convert("RGB")).astype(np.float32)


def main(which):
    dither = np.random.default_rng(5).random((H, W, 1), np.float32) - 0.5
    if "phones" in which:
        floor, outside, near, glass, rims = (m[..., None] for m in masks())
        for state in ("00", "01"):
            path, a = load("phones", state)
            a = a * (1 - rims) + blur1(a, 12.0, 0) * rims
            a = a * (1 - glass) + masked_blur(a, (glass[..., 0] > 0.98).astype(np.float32), 26.0, 34.0) * glass
            soft = (masked_blur(a, outside[..., 0], 34.0, 5.0) * (1 - near) + masked_blur(a, outside[..., 0], 9.0, 4.0) * near)
            save(a * (1 - floor) + soft * floor, path, dither)
    if "phone_one" in which:
        floor, outside = masks_phone_one()
        for state in ("on", "off"):
            path, a = load("phone_one", state)
            f = floor[..., None]
            save(a * (1 - f) + masked_blur(a, outside, 26.0, 5.0) * f, path, dither)


if __name__ == "__main__":
    main(sys.argv[1:] or ("phones", "phone_one"))
