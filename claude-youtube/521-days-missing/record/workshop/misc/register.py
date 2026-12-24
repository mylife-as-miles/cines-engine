import numpy as np
from PIL import Image
D = "/home/user/cines-engine/claude-youtube/521-days-missing/out/stages/house_exterior/"
def load(n): return np.asarray(Image.open(D + n).convert("RGB")).astype(float)
for cam in ("wide", "approach", "window", "high", "road_far"):
    a, b = load(f"final_{cam}_amber0.png"), load(f"final_{cam}_amber1.png")
    d = np.abs(a - b).max(-1)
    warm = (b[..., 0] - b[..., 2]) - (a[..., 0] - a[..., 2])
    ch = d > 6
    ys, xs = np.nonzero(ch)
    box = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
    print(f"{cam:9s} changed px {ch.sum():6d} ({100*ch.mean():.2f}%) bbox {box} mean|d| {d.mean():.3f} max warm gain {warm.max():.0f}")
a, b = load("final_door_night.png"), load("final_door_afternoon.png")
ga, gb = a.mean(-1), b.mean(-1)
ea = np.abs(np.diff(ga, axis=1)) > 12; eb = np.abs(np.diff(gb, axis=1)) > 40
print("door pair sizes", a.shape, b.shape)
