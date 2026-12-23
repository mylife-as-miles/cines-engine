"""finish_lut.py: the film's finishing lift, one gentle curve over the whole joined film, as a 3D table for ffmpeg's lut3d.

    python tools/finish_lut.py            writes design/edit/finish.cube, prints the curve and the filter for the join

What the curve does, in picture levels (0 to 255, full range): up to 70 nothing changes, 110 comes out a little brighter, 140
near 170, 200 near 233, white stays under 255. So a lamp, a window, snow and white type get bright, and the night stays night.
How: each colour is multiplied as a whole (red, green and blue by one factor), so its hue and its saturation stay. How far it is
lifted follows its brightness (BT.709 luma), and never more than its strongest channel can take. A full deep orange has its red
near the top already: it stays as it is, it cannot turn yellow or peach. A dark, deep blue wall counts as dark, whatever its blue says.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

ROOT = Path(__file__).resolve().parents[1]
CUBE = "design/edit/finish.cube"
N = 33
POINTS = [(0, 0), (35, 35), (70, 70), (90, 94), (110, 121), (140, 168), (170, 205), (200, 231), (225, 244), (255, 252)]
# 4:2:0 limited range in, 16 bit full range RGB through the table, dithered back to the same 4:2:0 limited range (run from the project folder)
_FLAGS = "accurate_rnd+full_chroma_int+full_chroma_inp"
_IN = "in_color_matrix=bt709:in_range=tv:out_range=pc"
_REST = (f"format=gbrp16le,lut3d=file={CUBE}:interp=tetrahedral,"
         f"scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=bicubic+{_FLAGS},format=yuv420p,setsar=1")
FILTER = f"scale={_IN}:flags=bicubic+{_FLAGS},{_REST}"                        # the film, 1920 x 1080
FILTER_REVIEW = f"scale=1280:720:{_IN}:flags=lanczos+{_FLAGS},{_REST}"        # the review copy, 1280 x 720: made smaller in the same step

_x, _y = np.float64(POINTS).T / 255
curve = PchipInterpolator(_x, _y)


def gain(v):
    """How much brighter a neutral of level v (0 to 1) comes out."""
    v = np.maximum(v, 1e-6)
    return np.where(v < _x[2], 1.0, curve(np.clip(v, 0, 1)) / v)


def lift(rgb):
    """The finished colour of any colour (..., 3), 0 to 1, as it is stored (gamma encoded)."""
    rgb = np.asarray(rgb, np.float64)
    luma = rgb @ np.float64([0.2126, 0.7152, 0.0722])
    return rgb * np.minimum(gain(luma), gain(rgb.max(-1)))[..., None]


def table(n=N):
    g = np.linspace(0, 1, n)
    b, gr, r = np.meshgrid(g, g, g, indexing="ij")            # in the file red runs fastest
    return np.clip(lift(np.stack([r, gr, b], -1)), 0, 1).reshape(-1, 3)


if __name__ == "__main__":
    t = table()
    with open(ROOT / CUBE, "w") as f:
        f.write(f'TITLE "521 days, finishing lift"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        f.write("\n".join("%.6f %.6f %.6f" % tuple(v) for v in t) + "\n")
    print("wrote", CUBE, len(t), "colours")
    print("grey  " + "  ".join(f"{v}>{255 * float(lift([v / 255] * 3)[0]):.0f}" for v in (16, 35, 50, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 255)))
    print("filter", FILTER)
    print("review", FILTER_REVIEW)
