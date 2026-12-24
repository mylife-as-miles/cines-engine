"""Stats and crops for void stage previews: python3 look.py <prefix> (e.g. p1)."""
import sys
from PIL import Image
import numpy as np

D = "/home/user/cines-engine/claude-youtube/prize-that-became-a-prison/out/stages/void_stage/"
OUT = "$WORK/void/"
pre = sys.argv[1]
crops = {  # fractional boxes (x0, y0, x1, y1)
    "dawn": [(0.40, 0.22, 0.60, 0.92)],
    "dawn_high": [(0.40, 0.20, 0.62, 0.70)],
    "cell_close": [(0.0, 0.0, 0.5, 0.5), (0.5, 0.0, 1.0, 0.5), (0.0, 0.5, 0.5, 1.0), (0.5, 0.5, 1.0, 1.0)],
    "cell_far": [(0.33, 0.22, 0.67, 0.78)],
    "bags": [(0.25, 0.3, 0.8, 0.85)],
}
for cam, boxes in crops.items():
    for suffix in ("", "_graded"):
        try:
            im = Image.open(f"{D}{pre}_{cam}{suffix}.png").convert("RGB")
        except FileNotFoundError:
            continue
        a = np.asarray(im).astype(float)
        if not suffix:
            lum = a.mean(axis=2)
            print(f"{cam}: raw mean {lum.mean():.1f}  p99 {np.percentile(lum, 99):.0f}  max {lum.max():.0f}  "
                  f"clipped {(lum > 250).mean() * 100:.2f}%  black<4 {(lum < 4).mean() * 100:.0f}%")
            continue
        w, h = im.size
        for i, (x0, y0, x1, y1) in enumerate(boxes):
            c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
            k = 900 / max(c.size)
            c = c.resize((int(c.size[0] * k), int(c.size[1] * k)), Image.LANCZOS)
            c.save(f"{OUT}{pre}_{cam}_crop{i}.png")
