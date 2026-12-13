"""Remove the station's thin vertical white lines (pre-crop x ~430-436, 447-454, 475-491, from the
top of the frame down to y ~200) that show over and above the ship in shot 2 of G5R.
The lines are added light, so each one is modelled as   I = base + colour * p(x) * g(y):
p(x) is the line's cross-section (median over rows of the frame minus a per-row interpolation between
clean columns just outside the line), g(y) its strength down the frame (per-row projection onto p,
lightly smoothed). Subtracting that model takes the line out and leaves the hull's stone texture,
the steel bands, the engine glow and the plate's own grain underneath untouched. Where there is no
line, p and g come out near zero and nothing changes."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter
from common import smooth

# (first, last) columns of each line incl. its halo, and the clean side columns used for the base
LINES = [((427, 439), (422, 425), (441, 443)),
         ((444, 457), (440, 442), (459, 462)),
         ((472, 494), (467, 470), (496, 499))]
Y0, Y1 = 7, 260               # rows touched: below the take's black top line (cropped off later) to y 260
T0, T1 = 108, 160             # frames considered
LUMA = np.array([0.299, 0.587, 0.114], np.float32)

def paint(F, t):
    """F: uint8 (H, W, 3) pre-crop frame. Returns (new frame, subtracted luma (H, W)) or (F, None)."""
    if not (T0 <= t <= T1):
        return F, None
    G = F.astype(np.float32)
    out = G.copy()
    sub = np.zeros(F.shape[:2], np.float32)
    n_rows = Y1 - Y0
    wy = (1 - smooth(np.arange(Y0, Y1, dtype=np.float32), Y1 - 40, Y1))
    Gs = G[Y0:Y1]                                                 # rows below the black top line only
    for (xa, xb), (la, lb), (ra, rb) in LINES:
        Ls = gaussian_filter1d(Gs[:, la:lb + 1].mean(1), 1.5, axis=0)
        Rs = gaussian_filter1d(Gs[:, ra:rb + 1].mean(1), 1.5, axis=0)
        xs = np.arange(xa, xb + 1, dtype=np.float32)
        w = ((xs - (la + lb) / 2) / ((ra + rb) / 2 - (la + lb) / 2))[None, :, None]
        base = Ls[:, None] * (1 - w) + Rs[:, None] * w          # (rows, n, 3)
        R = Gs[:, xa:xb + 1] - base                               # line light + texture residue
        Rl = R @ LUMA
        p = np.clip(np.median(Rl[:63], 0) - 2.0, 0, None)         # first guess: the lines always reach the top
        if p.max() < 4:                                           # no line in this frame
            continue
        p /= p.max()
        def strength(p):
            g = (Rl * p[None]).sum(1) / (p ** 2).sum()
            g = gaussian_filter1d(median_filter(g, 9, mode='nearest'), 1.0)   # robust to brick edges
            g = np.clip(g, 0, None)
            k = int(np.argmax(gaussian_filter1d(g, 4)))
            g[k:] = np.minimum.accumulate(g[k:])                 # the line only fades going down
            return g
        for _ in range(3):                                        # rank-1 fit: Rl ~ g(y) p(x)
            g = strength(p)
            p = (Rl * g[:, None]).sum(0) / ((g ** 2).sum() + 1e-6)
            p = np.clip(p, 0, None); p /= p.max() + 1e-6
        g = strength(p) * wy
        # per-channel cross-section given g (the line's own colour and halo)
        pk = np.stack([(R[..., k] * g[:, None]).sum(0) / ((g ** 2).sum() + 1e-6) for k in range(3)], -1)
        pk = np.clip(pk, 0, None) * smooth(p, 0.02, 0.08)[:, None]  # only where the line actually is
        m3 = g[:, None, None] * pk[None]                          # (rows, n, 3)
        out[Y0:Y1, xa:xb + 1] -= m3
        sub[Y0:Y1, xa:xb + 1] += m3 @ LUMA
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), sub
