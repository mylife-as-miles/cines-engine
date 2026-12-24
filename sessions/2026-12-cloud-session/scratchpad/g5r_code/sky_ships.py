"""Hang ships from the R15 sheet in the sky of a G6 frame, behind everything that is not sky.
A ship: dict(sprite='hero'|'side', cx, cy, w (px at 1470 wide), haze 0..1, flip=False).
"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
import os
HERE = os.environ.get('SKYDIR', '.')
_SPR = {}
def sprite(name):
    if name not in _SPR:
        a = np.array(Image.open(os.path.join(HERE, f'ship_{name}.png'))).astype(np.float32) / 255
        _SPR[name] = a
    return _SPR[name]

def sky_model(F, horizon):
    """Per-row sky colour (median of bright pixels), and a 0..1 sky matte above the horizon."""
    H, W = F.shape[:2]
    L = F.mean(2)
    S = np.zeros((H, 3), np.float32)
    last = None
    for y in range(H):
        m = L[y] > 150
        if m.sum() > 40:
            last = np.median(F[y][m], 0)
        S[y] = last if last is not None else F[y].mean(0)
    S = gaussian_filter1d(S, 6, axis=0)
    d = np.abs(F - S[:, None, :]).max(2)
    sky = np.clip((26 - d) / 12, 0, 1)
    yy = np.arange(H)[:, None]
    hz = np.asarray(horizon, np.float32)
    sky *= np.clip((hz[None, :] if hz.ndim else hz) - yy, 0, 4) / 4
    sky = gaussian_filter(sky, 0.7)
    return S, sky

def place(F, ships, horizon, blur, dark=0.48, tint=(1.0, 1.0, 1.02)):
    """Return F with ships composited in the sky (far to near: list in that order)."""
    F = F.astype(np.float32)
    H, W = F.shape[:2]
    S, sky = sky_model(F, horizon)
    acc_c = np.zeros_like(F)          # premultiplied ship colour
    acc_a = np.zeros((H, W), np.float32)
    for s in ships:
        sp = sprite(s['sprite'])
        if s.get('flip'):
            sp = sp[:, ::-1]
        w = max(4, int(round(s['w'])))
        h = max(2, int(round(sp.shape[0] * w / sp.shape[1])))
        # subpixel placement: resize to size, then shift by the fractional part
        img = np.array(Image.fromarray((sp * 255).astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
        x0 = s['cx'] - w / 2; y0 = s['cy'] - h / 2
        ix, iy = int(np.floor(x0)), int(np.floor(y0))
        fx, fy = x0 - ix, y0 - iy
        pad = np.zeros((h + 2, w + 2, 4), np.float32); pad[1:-1, 1:-1] = img
        from scipy.ndimage import shift as ndshift
        pad = ndshift(pad, (fy, fx, 0), order=1)
        a = pad[..., 3]
        col = pad[..., :3] * dark * np.array(tint, np.float32)
        # haze toward the sky colour of the rows it hangs in
        ys = np.clip(np.arange(iy - 1, iy - 1 + h + 2), 0, H - 1)
        skyc = S[ys][:, None, :] / 255
        col = col * (1 - s['haze']) + skyc * s['haze']
        # paste into the accumulator (over), clipped to the frame
        X0, Y0 = ix - 1, iy - 1
        xa, ya = max(0, X0), max(0, Y0)
        xb, yb = min(W, X0 + w + 2), min(H, Y0 + h + 2)
        if xb <= xa or yb <= ya:
            continue
        sa = a[ya - Y0:yb - Y0, xa - X0:xb - X0]
        sc = col[ya - Y0:yb - Y0, xa - X0:xb - X0] * 255
        acc_c[ya:yb, xa:xb] = sc * sa[..., None] + acc_c[ya:yb, xa:xb] * (1 - sa[..., None])
        acc_a[ya:yb, xa:xb] = sa + acc_a[ya:yb, xa:xb] * (1 - sa)
    if blur > 0:
        acc_c = gaussian_filter(acc_c, (blur, blur, 0))
        acc_a = gaussian_filter(acc_a, blur)
    A = acc_a * sky
    out = F * (1 - A[..., None]) + acc_c * sky[..., None]
    return np.clip(out, 0, 255), A
