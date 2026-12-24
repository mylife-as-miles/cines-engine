"""Sequence sheet + frame-to-frame change for a preview frames folder."""
import os, sys
import numpy as np
from PIL import Image
d, out = sys.argv[1], sys.argv[2]
pick = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
fs = sorted(int(f[:4]) for f in os.listdir(d) if f.endswith(".png") and not f.startswith("."))
sel = [f for f in fs if f in pick] if pick else fs[::max(1, len(fs) // 10)][:10]
ims = [Image.open(f"{d}/{f:04d}.png").convert("RGB").resize((320, 180)) for f in sel]
cols = 5
S = Image.new("RGB", (320 * cols, 180 * ((len(ims) + cols - 1) // cols)))
for k, i in enumerate(ims):
    S.paste(i, ((k % cols) * 320, (k // cols) * 180))
S.save(out, quality=90)
prev = None
steps = []
for f in fs:
    a = np.asarray(Image.open(f"{d}/{f:04d}.png").convert("L").resize((160, 90)), float)
    if prev is not None:
        steps.append((f, round(np.abs(a - prev[1]).mean() / (f - prev[0]), 2)))
    prev = (f, a)
print("sheet frames", sel)
print("per-frame change", steps)
