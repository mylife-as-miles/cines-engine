#!/usr/bin/env python3
"""Q14 shot 3, in clear: mended copies of the still, made from the still as it came. Free; nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/first_frame_q14e.py
        ->  refs/frames/Q14E_first_mended.jpg         the far ship lifted clear of the horizon, at the size it came
            refs/frames/Q14E_first_mended_small.jpg   the same, with the ship at 70 % (nearer the "far off and small" that
                                                      was asked for): a second version for the author to choose between
            out/review/Q14E_first_lamp.jpg            each of the two with the lamp laid in, for the author to see the idea
            out/review/Q14E_first_lamp_small.jpg      (not first frames: the lamp is put into the take afterwards)
        (the still itself stays untouched: refs/candidates/Q14E_plate_t1.jpg)

The still is the frame that was asked for, with one fault: the far flagship's keel lies exactly on the horizon, its
shaded underside running into the dark wall under it. A ship of this fleet flies; one that sits on the horizon line
reads as moored there, or at sea. The prompt asked for "its keel above the horizon". This lifts the ship LIFT pixels,
so that the pale band of the sky shows under its keel:

  1. the ship is cut out by its outline. It is a rigid thing with straight edges, so its body is a polygon traced from
     enlarged crops, and its spire, its masts and its pennant are polygons too. (The pennant was first taken by
     brightness, white on dark cloud: its shaded folds stayed behind and it came out torn into three pieces);
  2. where it stood, the picture behind it is rebuilt as one smooth surface that meets the picture around it on every
     side (see behind()). Under the hull that is the band, the far land and the top of the wall, which all run level
     across the frame; higher up it is cloud, of which only slivers are uncovered (a mast's foot, the pennant's lower
     edge). The still's grain is put on it. A first try filled each row from two samples either side of the ship and
     the cloud with a general fill: the old bow and stern showed as patches of another tone, and a pale rim of the old
     background went up with the ship;
  3. the ship is laid back LIFT pixels higher, its edge pixels cleaned of the background they stood against, with a
     little of the cloud's grey over it and half a pixel of softness: it is a mile off, and laid back sharp and clean
     against soft cloud it was the one thing in the frame that read as a model.

Nothing else is touched: the two men, the slate, the hands, the plain are the still's own.
"""
import os
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
LIFT = 60                                           # pixels of 1,328: the keel goes from the wall's top (y 687) to y 627, 40 px above the horizon (y 667)
HAZE = 0.20                                         # how much of the cloud's grey lies over the far ship
ANCHOR = (2746.0, 687.0)                            # the stern at the keel: the smaller version is scaled about this point
# the ship's body, clockwise from the tip of its bowsprit (3120 x 1328)
BODY = [(1995, 616), (2032, 621.5), (2046, 617), (2059.5, 618), (2059.5, 574), (2063, 570.5), (2067, 572.5), (2115.5, 572.5), (2117, 583),
        (2125, 583), (2125, 577.6), (2379, 577.6), (2379, 582), (2421, 582), (2421, 577.6), (2680.5, 577.6), (2702.5, 591), (2709, 617), (2744, 616.5),
        (2746.5, 624), (2745, 632), (2739, 639), (2729, 647), (2723.5, 653), (2727.5, 660), (2731, 668), (2731, 688), (2112, 688),
        (2100, 685.5), (2088, 681.5), (2072, 673.5), (2060, 661.5), (2048, 645.5), (2039.5, 637), (2031, 626.5), (1996, 619.5)]
SPIRE = [(2379, 583), (2379, 533), (2385, 529), (2395.5, 419), (2401.5, 419), (2417.5, 529), (2422, 533), (2422, 583)]
MASTS = [[(2120.5, 479), (2126.5, 479), (2126.5, 584), (2120.5, 584)], [(2117.5, 522), (2129.5, 522), (2129.5, 531), (2117.5, 531)],      # the forward mast and its crosstree
         [(2702, 503), (2708.5, 503), (2708.5, 620), (2702, 620)], [(2698.5, 535), (2711.5, 535), (2711.5, 543), (2698.5, 543)]]      # the after mast and its crosstree
PENNANT = [(2398, 425), (2421, 433), (2441, 441), (2461, 449), (2481, 455.5), (2501, 461), (2517, 465.5), (2534, 468), (2545, 470), (2553.5, 473.5),
           (2552, 477.5), (2560, 481), (2575, 484.5), (2589.5, 488.5), (2588, 492), (2567, 493), (2551, 492), (2534, 490), (2517, 486), (2501, 480.5),
           (2491, 476), (2477, 470.5), (2462, 464), (2452, 465.5), (2446, 466), (2424, 461), (2404, 457), (2398, 452)]                # the whole cloth, its shaded folds with it
PENNANT_BOX = (2390, 415, 2600, 500)
CLOUD_ROWS, LEVEL_ROWS = 596, 662                   # above the first: cloud. Between them: the pale band. Below: the band's lower edge, the far land, the wall's top
FLAT_FROM = 572                                     # from this row down the fill runs along the rows only: the cloud's fill and the rows' fill agree here (measured), lower they do not
LAMP = (2052, 611)                                  # in the still as it came: on the foredeck, in front of the glass house
GLASS = (2060, 574, 2078, 620)                      # the glass house's near face, which the lamp lights a little


def raster(polys, shape):
    m = np.zeros(shape, np.uint8)
    for p in polys:
        cv2.fillPoly(m, [np.round(np.array(p, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    return m.astype(np.float32) / 255


def matte(shape):
    return np.clip(cv2.GaussianBlur(raster([BODY, SPIRE, PENNANT] + MASTS, shape), (0, 0), 0.6), 0, 1)


def behind(A, hole):
    """What lies behind the ship, rebuilt inside `hole` from the picture around it: a smooth surface that meets the
    picture at the hole's edge on every side. In the cloud it spreads evenly; from the band down it runs only along the
    rows, because there everything behind the ship is level (the band, the far land, the top of the wall) and nothing
    may leak from one row into the next (a first try let a little through, and the cloud's grey came down under the
    hull as far as it was let: a step across the band). Between the two the change is gradual, over forty rows, and it
    ends above the band, at a row where the cloud's fill and the rows' fill come to the same grey: cut off at the band's
    top they did not meet (the sky is already pale twenty rows higher than the fill from above knew), and where the
    smaller ship uncovers that row it showed as a ruled line. The picture's grain is taken off the edge values first (each is
    the mean of its neighbours outside the hole, along the row), or every grain speck on the edge would be drawn out
    into a streak"""
    from scipy import sparse
    from scipy.sparse.linalg import spsolve
    H, W = hole.shape; Af = A.astype(np.float32); keep = (~hole).astype(np.float32)
    k = (41, 3); den = cv2.GaussianBlur(keep, k, sigmaX=8, sigmaY=0.8)
    edge = cv2.GaussianBlur(Af * keep[..., None], k, sigmaX=8, sigmaY=0.8) / np.maximum(den, 1e-4)[..., None]
    ys, xs = np.where(hole); n = len(ys); idx = -np.ones((H, W), np.int64); idx[ys, xs] = np.arange(n)
    wy_row = (np.clip((FLAT_FROM - np.arange(H)) / 40.0, 0, 1) ** 2).astype(np.float64)         # 1 in the cloud, falling to 0 over the forty rows above FLAT_FROM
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
    y0, y1 = FLAT_FROM - 16, FLAT_FROM + 16                                                        # where the two ways of filling meet, a hair's dip was left along one row: the rows around it are run together
    soft = cv2.GaussianBlur(out[y0 - 12:y1 + 12], (1, 0), sigmaX=0.1, sigmaY=3.5)[12:-12]
    sel = hole[y0:y1]; out[y0:y1][sel] = soft[sel]
    return out


def place(pt, scale):
    """where a point of the ship as it came stands after the mend"""
    return (ANCHOR[0] + scale * (pt[0] - ANCHOR[0]), ANCHOR[1] - LIFT + scale * (pt[1] - ANCHOR[1]))


def lamp(img, at, scale=1.0, glass=None):
    """the flagship's lamp, lit: one round clipped point of white with a soft edge no wider than the glass house, and a
    little of its light on the glass house's near face"""
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt((xx - at[0]) ** 2 + (yy - at[1]) ** 2)
    r, halo = 5.0 * scale ** 0.5, 8.0 * scale ** 0.5
    add = np.clip(1.5 - d / r, 0, 1) + np.exp(-d ** 2 / (2 * halo ** 2)) * 0.55
    out = img.astype(np.float32) + add[..., None] * 255 * np.array([1.0, 0.98, 0.93], np.float32)
    if glass is not None:
        x0, y0, x1, y1 = glass; face = np.zeros((H, W), np.float32); face[int(y0):int(y1), int(x0):int(x1)] = 1
        fall = np.exp(-d / (26.0 * scale)); out += (cv2.GaussianBlur(face, (0, 0), 1.2) * fall)[..., None] * np.array([58, 54, 44], np.float32)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def mend(A, scale=1.0):
    from scipy import ndimage
    H, W = A.shape[:2]; Af = A.astype(np.float32); rs = np.random.RandomState(7)
    M = matte((H, W)); hole = cv2.dilate((M > 0.02).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    x0, y0, x1, y1 = PENNANT_BOX                                                                    # the pennant's faint edges and tail, which the matte does not need but the hole does
    faint = cv2.GaussianBlur(Af[y0:y1, x0:x1].mean(2), (0, 0), 1.0) > 112
    hole[y0:y1, x0:x1] |= cv2.dilate(faint.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    fine = Af - cv2.GaussianBlur(Af, (0, 0), 1.1); grain = float(fine[600:660, 2800:3080].std())
    g = cv2.GaussianBlur(rs.normal(0, 1, (H, W, 3)).astype(np.float32), (0, 0), 0.6); g *= grain / g.std()
    # 1 and 2. what was behind the ship, with the still's grain on it, and in the band a little of the band's own slow unevenness
    bg = behind(A, hole)
    band = Af[CLOUD_ROWS:LEVEL_ROWS, 2790:3100]; amp = float((cv2.GaussianBlur(band, (0, 0), sigmaX=24, sigmaY=6) - band.mean(1, keepdims=True)).std())
    wob = cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=30, sigmaY=7); wob *= 0.5 * amp / wob.std()
    deep = np.clip(ndimage.distance_transform_edt(hole) / 40.0, 0, 1).astype(np.float32)          # none at the hole's edge, so that the fill still meets the picture
    inband = np.zeros(H, np.float32); inband[CLOUD_ROWS - 50:LEVEL_ROWS] = 1; inband = cv2.GaussianBlur(inband[:, None], (1, 0), sigmaX=0.1, sigmaY=4)[:, 0]
    bg += (wob * deep * inband[:, None])[..., None] * np.array([1.0, 0.95, 0.9], np.float32) + g
    bg = np.where(hole[..., None], bg, Af)
    # 3. the ship, laid back higher. Its edge pixels are a mix of ship and of what was behind it (the pale band, the
    # dark wall): each takes the colour of the nearest pixel that is wholly ship, so that no rim of the old background
    # goes up with it
    inner = M > 0.9
    _, (iy, ix) = ndimage.distance_transform_edt(~inner, return_indices=True)
    col = np.where((M > 0.02)[..., None] & ~inner[..., None], Af[iy, ix], Af)
    slate = np.median(Af[440:500, 2180:2360].reshape(-1, 3), 0)                                    # the cloud's grey behind the ship
    col = col * (1 - HAZE) + slate * HAZE
    Mt = np.clip((M - 0.25) / 0.6, 0, 1)                                                          # a slightly tighter edge
    T = np.array([[scale, 0, ANCHOR[0] * (1 - scale)], [0, scale, ANCHOR[1] * (1 - scale) - LIFT]], np.float32)
    if scale == 1.0:
        Ms = np.zeros_like(Mt); Ms[:-LIFT] = Mt[LIFT:]; ship = np.zeros_like(col); ship[:-LIFT] = col[LIFT:]
    else:                                                                                         # smaller: the picture is averaged down first, then set in place, so that nothing shimmers
        pre = max(0.6, 0.5 / scale - 0.3)
        ship = cv2.warpAffine(cv2.GaussianBlur(col, (0, 0), pre), T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        Ms = np.clip(cv2.warpAffine(cv2.GaussianBlur(Mt, (0, 0), pre), T, (W, H), flags=cv2.INTER_CUBIC), 0, 1)
        ship = ship + g * 0.6                                                                      # averaging took the grain off it
    ship = cv2.GaussianBlur(ship, (0, 0), 0.5); Ms = cv2.GaussianBlur(Ms, (0, 0), 0.5)
    ky = int(round(ANCHOR[1] - LIFT))                                                             # the keel's cut edge, a pixel softer
    Ms[ky - 6:ky + 6] = cv2.GaussianBlur(Ms[ky - 6:ky + 6], (1, 0), sigmaX=0.1, sigmaY=1.0)
    out = np.clip(bg * (1 - Ms[..., None]) + ship * Ms[..., None] + 0.5, 0, 255).astype(np.uint8)
    d = np.abs(out.astype(np.int16) - A.astype(np.int16)).max(2); yy, xx = np.where(d > 2)
    print('scale %.2f: changed pixels %d (%.2f %% of the picture), within x %d-%d, y %d-%d; keel y 687 -> y %d; grain %.2f' % (scale, len(yy), 100.0 * len(yy) / d.size, xx.min(), xx.max(), yy.min(), yy.max(), ky, grain))
    return out


def main():
    A = np.asarray(Image.open(P('out/refs/Q14E_plate_t1.png')).convert('RGB')).copy()
    os.makedirs(P('refs/frames'), exist_ok=True)
    for scale, tag in ((1.0, ''), (0.7, '_small')):
        out = mend(A, scale)
        Image.fromarray(out).save(P('refs/frames/Q14E_first_mended%s.jpg' % tag), quality=96); print('wrote refs/frames/Q14E_first_mended%s.jpg' % tag)
        a, b = place(GLASS[:2], scale), place(GLASS[2:], scale)
        lit = lamp(out, place(LAMP, scale), scale, (a[0], a[1], b[0], b[1]))
        Image.fromarray(lit).save(P('out/review/Q14E_first_lamp%s.jpg' % tag), quality=95); print('wrote out/review/Q14E_first_lamp%s.jpg' % tag)


if __name__ == '__main__':
    main()
