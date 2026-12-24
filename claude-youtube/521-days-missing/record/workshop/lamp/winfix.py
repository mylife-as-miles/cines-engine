"""The wall round the big window lay on the same plane as the end of the air and was not seen: stars and planet are taken out of the kept layers where the wall stands."""
import numpy as np, os, shutil
f = "$WORK/layers/lamp/lantern_window_1600.npz"
b = f.replace(".npz", "_before.npz"); shutil.copyfile(f, b) if not os.path.exists(b) else None
z = np.load(b); L = {k: z[k] for k in z.files}; print({k: v.shape for k, v in L.items()})
H, W = next(v for v in L.values() if v.ndim == 3).shape[:2]; k = W / 1280; yy, xx = np.mgrid[0:H, 0:W] / k
x0, x1, y0, y1, r = 122, 1158, 133, 512, 66                                       # the frame, halfway between its outer and its inner edge
d = np.hypot(np.maximum(np.maximum(x0 + r - xx, xx - (x1 - r)), 0), np.maximum(np.maximum(y0 + r - yy, yy - (y1 - r)), 0)) - r
inside = np.clip(.5 - d * k / 2, 0, 1).astype(np.float32); below = np.clip((yy - 500) / 14, 0, 1).astype(np.float32); m = np.maximum(inside, below)[..., None]
for q in ("stars", "planet"): L[q] = (L[q] * m).astype(L[q].dtype)
np.savez_compressed(f, **L); print("saved")
