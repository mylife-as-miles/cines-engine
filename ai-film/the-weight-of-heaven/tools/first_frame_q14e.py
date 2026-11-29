#!/usr/bin/env python3
"""Q14 shot 3, in clear: a mended copy of the still, made from the still as it came. Free; nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/first_frame_q14e.py
        ->  refs/frames/Q14E_first_mended.jpg     (the still itself stays untouched: refs/candidates/Q14E_plate_t1.jpg)
            out/review/Q14E_first_lamp.jpg        the mended frame with the lamp laid in, for the author to see the idea
                                                  (not a first frame: the lamp is put into the take afterwards)

The still is the frame that was asked for, with one fault: the far flagship's keel lies exactly on the horizon, its
shaded underside running into the dark wall under it. A ship of this fleet flies; one that sits on the horizon line
reads as moored there, or at sea. The prompt asked for "its keel above the horizon". This lifts the ship LIFT pixels,
so that the pale band of the sky shows under its keel:

  1. the ship is cut out by its outline. It is a rigid thing with straight edges, so its body is a polygon traced from
     enlarged crops, its spire and masts are narrow polygons, and its pennant, white on dark cloud, is taken by
     brightness;
  2. where it stood, the picture behind it is rebuilt as one smooth surface that meets the picture around it on every
     side (see behind()). Under the hull that is the band, the far land and the top of the wall, which all run level
     across the frame; higher up it is cloud, of which only slivers are uncovered (a mast's foot, the pennant's lower
     edge). The still's grain is put on it. A first try filled each row from two samples either side of the ship and
     the cloud with a general fill: the old bow and stern showed as patches of another tone, and a pale rim of the old
     background went up with the ship;
  3. the ship is laid back LIFT pixels higher, its edge pixels cleaned of the background they stood against.

Nothing else is touched: the two men, the slate, the hands, the plain are the still's own.
"""
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
LIFT = 60                                           # pixels of 1,328: the keel goes from the wall's top (y 687) to y 627, 40 px above the horizon (y 667)
# the ship's body, clockwise from the tip of its bowsprit (3120 x 1328)
BODY = [(1995, 616), (2032, 621.5), (2046, 617), (2059.5, 618), (2059.5, 574), (2063, 570.5), (2067, 572.5), (2115.5, 572.5), (2117, 583),
        (2125, 583), (2125, 577.6), (2379, 577.6), (2379, 582), (2421, 582), (2421, 577.6), (2680.5, 577.6), (2702.5, 591), (2709, 617), (2744, 616.5),
        (2746.5, 624), (2745, 632), (2739, 639), (2729, 647), (2723.5, 653), (2727.5, 660), (2731, 668), (2731, 688), (2112, 688),
        (2100, 685.5), (2088, 681.5), (2072, 673.5), (2060, 661.5), (2048, 645.5), (2039.5, 637), (2031, 626.5), (1996, 619.5)]
SPIRE = [(2379, 583), (2379, 533), (2385, 529), (2395.5, 419), (2401.5, 419), (2417.5, 529), (2422, 533), (2422, 583)]
MASTS = [[(2120.5, 479), (2126.5, 479), (2126.5, 584), (2120.5, 584)], [(2117.5, 522), (2129.5, 522), (2129.5, 531), (2117.5, 531)],      # the forward mast and its crosstree
         [(2702, 503), (2708.5, 503), (2708.5, 620), (2702, 620)], [(2698.5, 535), (2711.5, 535), (2711.5, 543), (2698.5, 543)]]      # the after mast and its crosstree
PENNANT = (2399, 421, 2594, 498)                    # its box; inside it the cloth is whatever is brighter than the cloud
CLOUD_ROWS, LEVEL_ROWS = 596, 662                   # above the first: cloud. Between them: the pale band. Below: the band's lower edge, the far land, the wall's top
LAMP = (2052, 611)                                  # in the still as it came: on the foredeck, in front of the glass house


def raster(polys, shape):
    m = np.zeros(shape, np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.round(np.array(p, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    return m.astype(np.float32) / 255


def matte(A):
    H, W = A.shape[:2]
    m = raster([BODY, SPIRE] + MASTS, (H, W))
    x0, y0, x1, y1 = PENNANT
    L = cv2.GaussianBlur(A[y0:y1, x0:x1].astype(np.float32).mean(2), (0, 0), 0.8)
    pen = np.clip((L - 122) / 22.0, 0, 1)                                           # the cloud behind it is under 110, the cloth over 150
    pen = cv2.morphologyEx(pen, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], pen)
    return np.clip(cv2.GaussianBlur(m, (0, 0), 0.6), 0, 1)


def lamp(img, at, r=3.2, halo=11.0, gain=1.0):
    """one clipped point of white with a soft edge, added to the picture"""
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d2 = (xx - at[0]) ** 2 + (yy - at[1]) ** 2
    core = np.clip(1.6 - np.sqrt(d2) / r, 0, 1); glow = np.exp(-d2 / (2 * halo ** 2)) * 0.55 + np.exp(-d2 / (2 * (halo * 3.2) ** 2)) * 0.10
    out = img.astype(np.float32)
    out += (core[..., None] * 255 + glow[..., None] * 255 * np.array([1.0, 0.98, 0.93], np.float32)) * gain
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def behind(A, hole):
    """What lies behind the ship, rebuilt inside `hole` from the picture around it: a smooth surface that meets the
    picture at the hole's edge on every side. In the cloud it spreads evenly; from the band down it runs only along the
    rows, because there everything behind the ship is level (the band, the far land, the top of the wall) and nothing
    may leak from one row into the next (a first try let a little through, and the cloud's grey came down under the
    hull as far as it was let: a step across the band). The
    picture's grain is taken off the edge values first (each is the mean of its neighbours outside the hole, along the
    row), or every grain speck on the edge would be drawn out into a streak"""
    from scipy import sparse
    from scipy.sparse.linalg import spsolve
    H, W = hole.shape; Af = A.astype(np.float32); keep = (~hole).astype(np.float32)
    k = (41, 3); den = cv2.GaussianBlur(keep, k, sigmaX=8, sigmaY=0.8)
    edge = cv2.GaussianBlur(Af * keep[..., None], k, sigmaX=8, sigmaY=0.8) / np.maximum(den, 1e-4)[..., None]
    ys, xs = np.where(hole); n = len(ys); idx = -np.ones((H, W), np.int64); idx[ys, xs] = np.arange(n)
    wy_row = np.where(np.arange(H) < CLOUD_ROWS, 1.0, 0.0).astype(np.float64)
    rows, cols, vals = [], [], []; diag = np.zeros(n); rhs = np.zeros((n, 3))
    for dy, dx in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        yy, xx = ys + dy, xs + dx
        w = np.ones(n) if dy == 0 else np.minimum(wy_row[ys], wy_row[yy])
        j = idx[yy, xx]; inside = j >= 0
        diag += w
        rows.append(np.arange(n)[inside]); cols.append(j[inside]); vals.append(-w[inside])
        out_ = ~inside; rhs[out_] += w[out_, None] * edge[yy[out_], xx[out_]]
    L = sparse.csr_matrix((np.concatenate(vals + [diag]), (np.concatenate(rows + [np.arange(n)]), np.concatenate(cols + [np.arange(n)]))), shape=(n, n))
    sol = np.stack([spsolve(L.tocsc(), rhs[:, c]) for c in range(3)], 1)
    out = Af.copy(); out[ys, xs] = sol
    return out


def main():
    from scipy import ndimage
    A = np.asarray(Image.open(P('out/refs/Q14E_plate_t1.png')).convert('RGB')).copy(); H, W = A.shape[:2]
    Af = A.astype(np.float32); rs = np.random.RandomState(7)
    M = matte(A); hole = cv2.dilate((M > 0.02).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    x0, y0, x1, y1 = PENNANT                                                                       # the pennant's faint edges and tail, which the matte does not need but the hole does
    faint = cv2.GaussianBlur(Af[y0 - 8:y1 + 8, x0 - 8:x1 + 12].mean(2), (0, 0), 1.0) > 112
    hole[y0 - 8:y1 + 8, x0 - 8:x1 + 12] |= cv2.dilate(faint.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    fine = Af - cv2.GaussianBlur(Af, (0, 0), 1.1); grain = float(fine[600:660, 2800:3080].std())
    g = cv2.GaussianBlur(rs.normal(0, 1, (H, W, 3)).astype(np.float32), (0, 0), 0.6); g *= grain / g.std()
    # 1 and 2. what was behind the ship, with the still's grain on it, and in the band a little of the band's own slow unevenness
    bg = behind(A, hole)
    band = Af[CLOUD_ROWS:LEVEL_ROWS, 2790:3100]; amp = float((cv2.GaussianBlur(band, (0, 0), sigmaX=24, sigmaY=6) - band.mean(1, keepdims=True)).std())
    wob = cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=30, sigmaY=7); wob *= 0.5 * amp / wob.std()
    deep = np.clip(ndimage.distance_transform_edt(hole) / 40.0, 0, 1).astype(np.float32)          # none at the hole's edge, so that the fill still meets the picture
    inband = np.zeros(H, np.float32); inband[CLOUD_ROWS:LEVEL_ROWS] = 1; inband = cv2.GaussianBlur(inband[:, None], (1, 0), sigmaX=0.1, sigmaY=4)[:, 0]
    bg += (wob * deep * inband[:, None])[..., None] * np.array([1.0, 0.95, 0.9], np.float32) + g
    bg = np.where(hole[..., None], bg, Af)
    # 3. the ship, LIFT pixels higher. Its edge pixels are a mix of ship and of what was behind it (the pale band, the
    # dark wall): each takes the colour of the nearest pixel that is wholly ship, so that no rim of the old background
    # goes up with it
    inner = M > 0.9
    _, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
    col = np.where((M > 0.02)[..., None] & ~inner[..., None], Af[iy, ix], Af)
    Mt = np.clip((M - 0.25) / 0.6, 0, 1)                                                          # a slightly tighter edge
    Ms = np.zeros_like(Mt); Ms[:-LIFT] = Mt[LIFT:]
    ship = np.zeros_like(Af); ship[:-LIFT] = col[LIFT:]
    out = np.clip(bg * (1 - Ms[..., None]) + ship * Ms[..., None] + 0.5, 0, 255).astype(np.uint8)
    os.makedirs(P('refs/frames'), exist_ok=True)
    Image.fromarray(out).save(P('refs/frames/Q14E_first_mended.jpg'), quality=96)
    d = np.abs(out.astype(np.int16) - A.astype(np.int16)).max(2); yy, xx = np.where(d > 2)
    print('changed pixels: %d (%.2f %% of the picture), within x %d-%d, y %d-%d' % (len(yy), 100.0 * len(yy) / d.size, xx.min(), xx.max(), yy.min(), yy.max()))
    print('keel: y 687 -> y %d; horizon at y 667; grain %.2f; band unevenness %.2f' % (687 - LIFT, grain, amp))
    print('wrote refs/frames/Q14E_first_mended.jpg')
    lit = lamp(out, (LAMP[0], LAMP[1] - LIFT))
    Image.fromarray(lit).save(P('out/review/Q14E_first_lamp.jpg'), quality=95); print('wrote out/review/Q14E_first_lamp.jpg')


if __name__ == '__main__':
    main()
