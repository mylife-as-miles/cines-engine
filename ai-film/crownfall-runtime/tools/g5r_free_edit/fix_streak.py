"""Shot 1 of G5R (frames 0-96): rebuild the pale vertical curtain at x 414-514
over the sky and the drum's top band, in coordinates that follow the drum's top edge.
usage: fix_streak.py in.mp4 out_frames.npy   (writes patched frames 0-96, uint8)"""
import numpy as np, sys
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import read_video, smooth, W, H
src, dst = sys.argv[1], sys.argv[2]
V = read_video(src)[:97]
N = len(V)
XA, XB = 414, 514            # the curtain's columns
LB = np.arange(405, 413)     # clean columns left of it
RB = np.arange(516, 524)     # clean columns right of it (chimney starts at 527)
FIT = np.r_[385:414, 515:527, 555:563]
DMAX = 16                    # fill down to 16 px below the top edge (the slit is at ~20)

def edge(Lt, x):
    c = gaussian_filter(Lt[:, x - 1:x + 2].mean(1), 1.0)
    sky = np.median(c[120:140])
    for y in range(140, 300):
        if c[y] < sky - 22 and c[y + 1] < sky - 22 and c[y + 2] < sky - 22:
            return y
    return np.nan

# 1. the drum's top edge per frame: robust quadratic, smoothed over time
coef = []
for t in range(N):
    Lt = V[t].astype(np.float32).mean(2)
    e = np.array([edge(Lt, x) for x in FIT])
    ok = np.isfinite(e)
    for thr in (8, 5, 3):
        c = np.polyfit(FIT[ok] - 464.0, e[ok], 2)
        r = np.abs(np.polyval(c, FIT - 464.0) - e)
        nk = np.isfinite(e) & (r < thr)
        if nk.sum() < 12: break
        ok = nk
    if ok.sum() < 12: print('frame', t, 'few edge points:', int(ok.sum()))
    coef.append(c)
coef = gaussian_filter1d(np.array(coef), 1.5, axis=0)
xs = np.arange(W)
out = np.empty_like(V)
rng = np.random.default_rng(13)
for t in range(N):
    F = V[t].astype(np.float32)
    yt = np.polyval(coef[t], xs - 464.0)                       # top edge y at each column
    gx = np.arange(XA, XB + 1)
    ys_all = np.arange(H)
    # d for every pixel in the gap columns
    d = ys_all[:, None] - yt[None, gx]                 # (H, ngap)
    region = d < DMAX
    # drum part (d >= 0): per d-row, median of the clean columns at the same d, then linear across
    def side(cols, sky):
        vals = []
        for x in cols:
            yy = yt[x] + d if not sky else np.minimum(ys_all[:, None] + 0 * d, yt[x] - 3)
            vals.append(np.stack([map_coordinates(F[..., k], [np.clip(yy, 0, H - 1).ravel(),
                         np.full(yy.size, x, float)], order=1).reshape(yy.shape) for k in range(3)], -1))
        return np.median(np.stack(vals), 0)            # (H, ngap, 3)
    w = ((gx - LB.mean()) / (RB.mean() - LB.mean()))[None, :, None]
    drum = side(LB, False) * (1 - w) + side(RB, False) * w
    drum = gaussian_filter1d(drum, 0.8, axis=0)
    # sky part (d < 0): the same row on both sides (never below that column's own edge)
    sky = side(LB, True) * (1 - w) + side(RB, True) * w
    sky = gaussian_filter1d(sky, 1.0, axis=0)
    ws = smooth(d, 1.0, -1.0)[..., None]               # 1 in the sky, 0 on the drum
    low = sky * ws + drum * (1 - ws)
    # grain matched to the clean sky beside it
    hp = F - gaussian_filter(F, (3, 3, 0))
    smp = hp[20:120, 560:640].reshape(-1, 3)
    sd = 1.4826 * np.median(np.abs(smp - np.median(smp, 0)), 0)   # robust: ignores poles and edges
    nz = gaussian_filter(rng.normal(0, 1, low.shape).astype(np.float32), (0.7, 0.7, 0))
    nz /= nz.std() + 1e-6
    fill = low + nz * sd
    # weights: inside the region, feathered at the sides and the bottom
    wx = np.minimum(smooth(gx, XA - 1, XA + 4), 1 - smooth(gx, XB - 4, XB + 1))[None, :]
    wd = 1 - smooth(d, DMAX - 5, DMAX)
    a = (wx * wd * region)[..., None]
    # keep dark foreground (banner poles, spear tips) that pass in front
    Lg = F[:, gx].mean(2)
    fgk = smooth(Lg, 95, 70)[..., None]                # 1 where darker than 70
    fgk = fgk * (d > -40)[..., None]                   # only near the drum, never the letterbox
    a = a * (1 - fgk)
    G = F.copy()
    G[:, gx] = F[:, gx] * (1 - a) + fill * a
    out[t] = np.clip(G + 0.5, 0, 255).astype(np.uint8)
np.save(dst, out)
print('done', N, 'frames; edge at x=464, t=0/48/96:', [round(float(np.polyval(coef[t], 0.0)), 1) for t in (0, 48, 96)])
