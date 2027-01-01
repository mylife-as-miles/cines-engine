"""Was an ungraded render really denoised? The denoiser gives up without a word when memory runs short, and the picture keeps its grain.

    python scenes/grain_raw.py out/stages/her_kitchen/final_phone_lit.png ...

Immerkaer's noise estimate, taken from the calm parts of the picture, in steps of 0..255. Measured on 1 January 2027: all 20 finished pictures lay
at 0.55 or less, the one whose denoising had failed at 6.0. LIMIT stands between them. shoot.py asks after every final picture.
"""
import subprocess
import sys

import numpy as np

LIMIT = 1.5


def noise(path):
    size = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
    w, h = (int(v) for v in size.strip().split(",")[:2])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "gray16le", "-"], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint16).reshape(h, w).astype(np.float32) / 257
    edge = g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    corner = g[:-2, :-2] + g[:-2, 2:] + g[2:, :-2] + g[2:, 2:]
    n = 24
    hh, ww = (h - 2) // n * n, (w - 2) // n * n
    tiles = lambda a: a[:hh, :ww].reshape(hh // n, n, ww // n, n).transpose(0, 2, 1, 3).reshape(-1, n * n).mean(1)
    rough, light = tiles(np.abs(corner - 2 * edge + 4 * g[1:-1, 1:-1])), tiles(g[1:-1, 1:-1])
    rough = rough[light > 6]                                          # black hides grain
    return float(np.percentile(rough, 30) * np.sqrt(np.pi / 2) / 6) if len(rough) else 0.0


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        v = noise(p)
        bad += v > LIMIT
        print(f"{'GRAIN' if v > LIMIT else 'clean'}  {v:.2f}  {p}")
    sys.exit(1 if bad else 0)
