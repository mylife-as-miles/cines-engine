"""The film's grain, one for every tool that prints a picture: it moves, and it follows the brightness as it does on film: strongest in the middle tones,
weak in deep black and near white (.30 + .70 * sqrt(4y(1-y))). On average it is as strong as the number in the stage's GRADE says.

    vf = moving(GRADE, seed, level(rgb))      a GRADE that ends in "noise=alls=10:allf=u" -> the same print with this grain, for ffmpeg's -vf or a part of a
                                              -filter_complex; seed: another number for every shot; rgb: one picture of the shot (uint8)
Order: camera move, halo.py, print, grain. Once. Never a second time on a clip that has it.
"""
import re

import numpy as np

Y = (.2126, .7152, .0722)


def level(rgb):
    """How much of the full grain a picture lets through on average: dark pictures less. The grain is raised by that, so its average stays."""
    y = rgb[::4, ::4].astype(np.float32) @ np.float32(Y) / 255
    return float(np.mean(.30 + .70 * np.sqrt(np.clip(4 * y * (1 - y), 0, 1))))


def grain(strength, seed, level=.8):
    same = ":0:".join([":".join(str(v) for v in Y)] * 3)                # the three colours become the brightness
    f = "255*(0.30+0.70*sqrt(4*min(val\\,255)/255*(1-min(val\\,255)/255)))"
    return (f"format=rgb24,split=3[gr_c][gr_n][gr_y];[gr_n]noise=all_seed={seed}:alls={min(100, round(strength / level))}:allf=t+u,format=gbrp[gr_m];"
            f"[gr_y]colorchannelmixer={same},lutrgb=r='{f}':g='{f}':b='{f}',format=gbrp[gr_k];[gr_c]format=gbrp[gr_p];[gr_p][gr_m][gr_k]maskedmerge")


def moving(grade, seed, level=.8):
    m = re.search(r",?noise=alls=(\d+):allf=u$", grade.strip())
    if not m: raise SystemExit(f"this print does not end in its grain: ...{grade[-60:]}")
    return f"{grade.strip()[:m.start()]},{grain(int(m[1]), seed, level)}"
