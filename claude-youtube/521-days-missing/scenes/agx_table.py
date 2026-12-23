"""The film's tone curve (Blender's AgX, "Base Contrast") as a table, so that a program outside Blender can develop light
layers frame by frame. Needs no render.

    <bpy python> -I scenes/agx_table.py <out.npz> [points per side, default 81]

lut[r, g, b] = display 0..1 for scene-linear values 0.18 * 2 ** (lo + (hi - lo) * i / (n - 1)), exposure already applied.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "stages"))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import light_layers as ll  # noqa: E402

LO, HI = -12.5, 5.0
out = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 81
v = (0.18 * 2.0 ** (LO + (HI - LO) * np.arange(n) / (n - 1))).astype(np.float32)
r, g, b = np.meshgrid(v, v, v, indexing="ij")
img = np.stack([r, g, b], axis=-1).reshape(n * n, n, 3)
d = ll.view(img, 0.0).reshape(n, n, n, 3)
np.savez(out, lut=d.astype(np.float32), lo=LO, hi=HI, n=n)
print("AGX", out, d.shape, "18 % grey ->", ll.view(np.full((2, 2, 3), 0.18, np.float32), 0.0)[0, 0])
