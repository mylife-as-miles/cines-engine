"""The lit lip of the television: two of the picture's lamps meet half way down it, and a hard step showed there. This blends them over `over` pixels
of the delivered picture, in the kept layers; the light of the lip stays the same in sum. No new render.

    $GFX -I scenes/stages/student_room_seam.py <final>.layers.npz <first copy, untouched>
"""
import os
import shutil
import sys

import numpy as np

COLS, SEAM, OVER = (478, 499), 488, 150                                             # of 1280x720; OVER of 1920x1080
npz, first = sys.argv[1:3]
if not os.path.exists(first):
    shutil.copy2(npz, first)
with np.load(first) as z:
    L = {n: z[n] for n in z.files}
up, low = (L[n].astype(np.float32) for n in ("tv6", "tv3"))
h = int(OVER / 1.5 / 2)
y = np.arange(SEAM - h, SEAM + h + 1)
c = np.s_[y[0]:y[-1] + 1, COLS[0]:COLS[1]]
S = up[c] + low[c]
lit = np.clip((S.mean(2) - 0.5) / 0.6, 0, 1)[..., None]                                 # only the lip itself, not the wall beside it
s = np.clip((y - y[0]) / (2 * h), 0, 1)
s = (s * s * (3 - 2 * s))[:, None, None]
a0, a1 = (up[k, COLS[0]:COLS[1]] / np.maximum(up[k, COLS[0]:COLS[1]] + low[k, COLS[0]:COLS[1]], 1e-4) for k in (y[0], y[-1]))
share = a0[None] * (1 - s) + a1[None] * s
up[c], low[c] = up[c] * (1 - lit) + S * share * lit, low[c] * (1 - lit) + S * (1 - share) * lit
L["tv6"], L["tv3"] = up.astype(np.float16), low.astype(np.float16)
np.savez_compressed(npz, **L)
print("SEAM", npz, [f"{up[q, 487].mean():.2f}/{low[q, 487].mean():.2f}" for q in range(SEAM - h - 10, SEAM + h + 11, 20)])
