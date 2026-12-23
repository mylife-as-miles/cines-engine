"""house_photos.py: the photographs of houses that the other player's mother sends, on a laptop on a table (v2-06-10h wide, v2-06-10n close).

Both houses are pictures of our own sets (lake_town turned round and repainted; house_exterior by day), never a real house. No window,
no names, no site: a dark page and the photographs. The laptop is one finished frame of tools/photo_clips.py s2 (out/screens/src).
    python tools/house_photos.py <wide|close> <out.mp4> [--frames N] [--only f,f OUT.png]"""
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

W, H, FPS = 1920, 1080, 24
SRC = Path(__file__).resolve().parent.parent / "out/screens/src"
PINS = np.float32([[352.3, 385.0], [1118.9, 472.5], [1075.4, 968.3], [323.6, 863.5]])      # the page's corners in the plate
PW, PH = 1440, 900
BOX = (64, 150, 920, 540)                                                                   # the photograph on the page: x, y, w, h


def read(n):
    return cv2.cvtColor(cv2.imread(str(SRC / n)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255


def cover(a, w, h):
    k = max(w / a.shape[1], h / a.shape[0])
    b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    y, x = (b.shape[0] - h) // 2, (b.shape[1] - w) // 2
    return b[y:y + h, x:x + w]


def ss(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def page(items):
    """The dark page with photographs: (picture, shift in page widths, light 0..1)."""
    x0, y0, w, h = BOX
    p = np.empty((PH, PW, 3), np.float32)
    p[:] = (0.050, 0.055, 0.066)
    cv2.rectangle(p, (x0, y0), (x0 + w - 1, y0 + h - 1), (0.075, 0.081, 0.096), -1)
    for pic, shift, light in items:
        if light <= 0:
            continue
        x = x0 + int(round(shift * PW))
        a, b = max(x, 0), min(x + w, PW)
        if b > a:
            old = p[y0:y0 + h, a:b]
            p[y0:y0 + h, a:b] = old + (pic[:, a - x:b - x] * 0.86 - old) * light
    return p


def view(plate, pg, cx, cy, s, soft):
    A = np.array([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s], [0, 0, 1]], np.float64)
    Q = cv2.getPerspectiveTransform(np.float32([[0, 0], [PW, 0], [PW, PH], [0, PH]]), PINS)
    base = cv2.warpAffine(plate, A[:2], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if soft:
        base = cv2.GaussianBlur(base, (0, 0), soft)
    up = np.diag([2.0, 2.0, 1.0])
    M = up @ A @ Q
    big = cv2.warpPerspective(pg, M, (2 * W, 2 * H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpPerspective(np.ones((PH, PW), np.float32), M, (2 * W, 2 * H), flags=cv2.INTER_LINEAR)
    big, m = (cv2.resize(v, (W, H), interpolation=cv2.INTER_AREA) for v in (big, m))
    m = m[..., None]
    lit = big * m
    out = base * (1 - m) + lit
    small = cv2.resize(lit, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    glow = sum(w * cv2.GaussianBlur(small, (0, 0), r / 8, borderType=cv2.BORDER_REFLECT) for r, w in ((30, .07), (150, .16)))
    glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_CUBIC)
    return 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(glow, 0, 1))


def main():
    what, dst = sys.argv[1:3]
    arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    n = int(arg("--frames", 140 if what == "wide" else 122))
    plate = read("laptop_plate.png")
    one, two = (cover(read(f), BOX[2], BOX[3]) for f in ("house1.png", "house2.png"))
    # the plate still carries the picture it was made with: its page is taken out, the photograph's own light comes from `view`
    cv2.fillConvexPoly(plate, np.int32(np.round(PINS)), (0.030, 0.033, 0.040))
    only = [int(f) for f in arg("--only", "").split(",") if f]
    p = None if only else subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf",
         "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-r", str(FPS), "-c:v", "libx264",
         "-profile:v", "high", "-crf", "11", "-preset", "veryfast", "-aq-mode", "3", "-threads", "2", "-colorspace", "bt709", "-color_primaries",
         "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", dst + ".part.mp4"], stdin=subprocess.PIPE)
    shots = []
    for f in only or range(n):
        u = f / max(n - 1, 1)
        if what == "wide":                                     # "...photos" is said 1.45 s into the shot
            pg = page([(one, 0, ss((f - 26) / 10))])
            a = view(plate, pg, 1046 - 14 * u, 600, 1.16 * math.exp(math.log(1.06) * u), 0)
        else:                                                  # the first goes, the second comes: "And once she saw THE SECOND HOUSE" at 3.4 s
            g = ss((f - 62) / 22)
            pg = page([(one, -g * 0.72, 1 - 0.75 * g), (two, (1 - g) * 0.72, 0.35 + 0.65 * ss((f - 66) / 24) if g > 0 else 0)])
            a = view(plate, pg, 812 - 10 * u, 668 - 4 * u, 2.02 * math.exp(math.log(1.055) * u), 1.4)
        if only:
            shots.append(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8))
        else:
            p.stdin.write((np.clip(a, 0, 1) * 65535 + .5).astype("<u2").tobytes())
    if only:
        cv2.imwrite(dst, cv2.cvtColor(np.hstack([cv2.resize(x, (960, 540), interpolation=cv2.INTER_AREA) for x in shots]), cv2.COLOR_RGB2BGR))
        return
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    Path(dst + ".part.mp4").replace(dst)
    print("wrote", dst, n)


main()
