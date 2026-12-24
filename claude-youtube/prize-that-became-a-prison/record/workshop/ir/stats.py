"""Frame statistics: crushed blacks in the graded frame, clipping in the raw, and mean values of named regions.

    python3 stats.py out_prefix [cam ...]          regions are given in 1280x720 coordinates and scaled
"""
import sys
import numpy as np
from PIL import Image

REGIONS = {
    "overhead": {"bench_top": (380, 230, 880, 420)},
    "two_shot": {},
    "empty": {},
    "wide": {"left_wall": (0, 60, 200, 400)},
    "tag": {},
}


def load(p):
    return np.asarray(Image.open(p).convert("RGB")).astype(np.float32)


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def main():
    pre = sys.argv[1]
    cams = sys.argv[2:] or list(REGIONS)
    for c in cams:
        try:
            raw = load(f"{pre}_{c}.png")
            gr = load(f"{pre}_{c}_graded.png")
        except FileNotFoundError:
            try:
                raw = load(f"{pre}.png")
                gr = load(f"{pre}_graded.png")
            except FileNotFoundError:
                continue
        h, w = raw.shape[:2]
        L, G = luma(raw), luma(gr)
        print(f"== {c} {w}x{h}: raw p1 {np.percentile(L, 1):.0f} p50 {np.percentile(L, 50):.0f} p99 {np.percentile(L, 99):.0f} "
              f"max {L.max():.0f} clipped(>=250) {100 * (raw.max(axis=2) >= 250).mean():.2f}%  graded <8: {100 * (G < 8).mean():.1f}%  "
              f"<12: {100 * (G < 12).mean():.1f}%")
        k = w / 1280
        for n, (x0, y0, x1, y1) in REGIONS.get(c, {}).items():
            r = L[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]
            print(f"   {n}: mean {r.mean():.0f} p99 {np.percentile(r, 99):.0f} max {r.max():.0f} >245 {100 * (r > 245).mean():.2f}%")


if __name__ == "__main__":
    main()
