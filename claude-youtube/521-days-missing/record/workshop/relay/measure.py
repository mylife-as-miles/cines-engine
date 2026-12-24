"""Measure graded frames: phone screen centre, line saturation, laptop screen."""
import json, sys, os
import numpy as np
from PIL import Image


def hsv_s(a):
    mx = a.max(-1); mn = a.min(-1)
    return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)


def screen_stats(img, corners_path):
    if not os.path.exists(corners_path):
        return None
    c = json.load(open(corners_path))
    W, H = c["resolution"]
    h, w = img.shape[:2]
    sx, sy = w / W, h / H
    pts = np.array([c["corners"][k] for k in ("top_left", "top_right", "bottom_right", "bottom_left")])
    pts = pts * [sx, sy]
    cen = pts.mean(0)
    # inner region: shrink polygon toward centre by 40%
    inner = cen + (pts - cen) * 0.45
    yy, xx = np.mgrid[0:h, 0:w]
    X = xx + .5; Y = yy + .5
    sgn = []
    for i in range(4):
        x0, y0 = inner[i]; x1, y1 = inner[(i + 1) % 4]
        sgn.append((x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0))
    sgn = np.stack(sgn)
    m = np.all(sgn >= 0, 0) | np.all(sgn <= 0, 0)
    px = img[m].astype(float)
    if len(px) == 0:
        cx, cy = int(cen[0]), int(cen[1])
        px = img[cy - 1:cy + 2, cx - 1:cx + 2].reshape(-1, 3).astype(float)
    mean = px.mean(0)
    return dict(centre=[round(v, 1) for v in cen], n=int(len(px)), rgb=[round(v) for v in mean],
                r_minus_b=round(mean[0] - mean[2], 1), S=round(float(hsv_s(mean[None] / 255)[0]), 2))


def warm_line(img):
    a = img.astype(float) / 255
    s = hsv_s(a); v = a.max(-1)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    warm = (r > g) & (g > b) & (v > 0.35)
    if warm.sum() == 0:
        return None
    sc = s[warm]
    top = np.sort(sc)[::-1]
    k = max(1, min(200, len(top) // 20))
    # brightest warm pixels
    vv = v[warm]
    idx = np.argsort(vv)[::-1][:200]
    br = a[warm][idx].mean(0) * 255
    return dict(n_warm=int(warm.sum()), S_top200=round(float(top[:200].mean()), 2),
                S_p95=round(float(np.percentile(sc, 95)), 2),
                n_S_over_05=int((sc > 0.5).sum()),
                brightest_warm_rgb=[round(x) for x in br])


def brightest(img, n=300):
    a = img.astype(float)
    lum = a @ [0.2126, 0.7152, 0.0722]
    idx = np.argsort(lum.ravel())[::-1][:n]
    ys, xs = np.unravel_index(idx, lum.shape)
    return dict(rgb=[round(x) for x in a.reshape(-1, 3)[idx].mean(0)], x=int(np.median(xs)), y=int(np.median(ys)))


for p in sys.argv[1:]:
    img = np.array(Image.open(p).convert("RGB"))
    base = p.replace("_graded.png", "").replace(".png", "")
    out = dict(file=os.path.basename(p), size=img.shape[1::-1])
    out["screen"] = screen_stats(img, base + ".corners.json")
    out["warm"] = warm_line(img)
    out["brightest"] = brightest(img)
    print(json.dumps(out))
