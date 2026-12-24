"""LOOK C, flat cel repaint, for Mutant World master v3.

Shader()(idx, rgb) -> shaded uint8 RGB frame (1080x1920x3).

What it does to a frame:
  1. grades the picture into a gloomy, limited night palette (3-D LUT): cold, desaturated
     shadows, muted highlights; Lucy's red and the purple-black oil keep their colour.
  2. finds the well-drawn parts (crisp ink lines, sharp detail) and keeps them as drawn.
  3. everywhere else (the AI mush) it segments the frame into regions (edge-preserving
     smoothing + watershed + edge-aware region merging) and repaints each region as one flat
     cel colour with one deliberate form shadow on the side away from the light (crisp,
     following the shape), big quiet areas (sky) as one smooth painted gradient, the
     deepest darks as graphic black blocks, thin dark features (oil tendrils, legs, rails)
     as solid dark strokes, and a drawn ink outline where character shapes meet.
  4. on badly smeared stretches (per-shot smear score) it replaces the smear: the
     environment becomes a few flat straight-edged shapes in three dark values plus ink,
     dark masses become ink silhouettes with a thin rim light on the edge facing the light,
     and Lucy's red and skin stay as flat cel shapes, so the pose reads at a glance.
Deterministic; no randomness. Held drawings (same frames.drawing_id, near-identical input)
reuse the previous output, so holds cannot crawl.
"""
import os
import sys
import csv
import numpy as np
import cv2

sys.path.insert(0, '/dev/shm/mw/lib')
import frames  # noqa: E402
import subs    # noqa: E402

cv2.setNumThreads(1)
H, W = 1080, 1920
h, w = 540, 960          # analysis / segmentation scale
INK = np.array([16, 13, 26], np.float32)   # ink and deep-shadow colour (blue-black)
DEFAULT_LIGHT = np.array([-0.45, -0.89])    # from upper left (x right, y down)
TABLE = '/dev/shm/mw/look_c/smear_table.csv'


def _near(hue, h0, wdt):
    return np.clip(1 - np.abs(((hue - h0 + 180) % 360) - 180) / wdt, 0, 1)


# ----------------------------------------------------------------------------- palette
def _grade_lab(lab):
    """Gloomy night grade on an (N,3) float32 Lab array. Returns Lab."""
    L, a, b = lab[:, 0], lab[:, 1], lab[:, 2]
    C = np.sqrt(a * a + b * b) + 1e-6
    hue = np.degrees(np.arctan2(b, a)) % 360
    red = np.clip((C - 26) / 16, 0, 1) * _near(hue, 32, 22)                 # Lucy's red, blood
    pur = np.clip((C - 10) / 14, 0, 1) * _near(hue, 312, 40) * np.clip((62 - L) / 20, 0, 1)  # oil
    acc = np.maximum(red, pur)
    skin = _near(hue, 62, 25) * np.clip((C - 10) / 10, 0, 1) * np.clip((L - 25) / 15, 0, 1)
    x = L / 100.0
    Ln = 100 * (0.90 * x ** 1.3)
    Ln = np.where(Ln < 12, Ln * (0.6 + 0.4 * Ln / 12), Ln)
    Ln = np.minimum(Ln, 84 + 0.15 * (Ln - 84))
    Ln = Ln + 3.0 * skin * np.clip((L - 35) / 20, 0, 1)                      # faces stay readable
    s = 0.40 + 0.28 * skin * (1 - acc) + 0.55 * acc
    an, bn = a * s, b * s
    warm = np.clip(bn / 25, 0, 1) * (1 - acc) * (1 - 0.7 * skin)            # dusk orange -> dull mauve
    bn = bn - 10 * warm
    an = an + 2 * warm
    sh = np.clip(1 - Ln / 70, 0, 1) ** 1.2 * (1 - 0.75 * acc)              # cold shadows
    an = an + 5 * sh
    bn = bn - 18 * sh
    hl = np.clip((Ln - 55) / 35, 0, 1) * (1 - acc) * (1 - skin)            # faint cold highs
    an = an + 1 * hl
    bn = bn - 6 * hl
    return np.stack([Ln, an, bn], 1).astype(np.float32)


def _build_lut(bits=7):
    n = 1 << bits
    v = (np.arange(n, dtype=np.float32) + 0.5) * (256.0 / n) / 255.0
    r, g, b = np.meshgrid(v, v, v, indexing='ij')
    rgb = np.stack([r.ravel(), g.ravel(), b.ravel()], 1).astype(np.float32)
    lab = cv2.cvtColor(rgb.reshape(-1, 1, 3), cv2.COLOR_RGB2Lab).reshape(-1, 3)
    out = cv2.cvtColor(_grade_lab(lab).reshape(-1, 1, 3), cv2.COLOR_Lab2RGB).reshape(-1, 3)
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)


_LUT = None


def grade(rgb):
    """Apply the night grade to a uint8 RGB image of any size."""
    global _LUT
    if _LUT is None:
        _LUT = _build_lut()
    r = (rgb[..., 0] >> 1).astype(np.int32)
    g = (rgb[..., 1] >> 1).astype(np.int32)
    b = (rgb[..., 2] >> 1).astype(np.int32)
    return _LUT[(r << 14) | (g << 7) | b]


# ----------------------------------------------------------------------------- analysis
def _gmag(a):
    gx = cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3)
    return cv2.magnitude(gx, gy)


def crisp_maps(gray):
    """gray: full-res float32. Returns (keep map at half res, frame smear score 0..1, Rmed).
    keep = where the picture is genuinely drawn (crisp ink lines or sharp detail).
    Rmed = median ratio of fine-scale to coarse-scale edge strength (sharp ~2, smear ~1.2)."""
    g1 = _gmag(cv2.GaussianBlur(gray, (0, 0), 0.8))
    y4 = cv2.resize(gray, (480, 270), interpolation=cv2.INTER_AREA)
    g3 = _gmag(cv2.GaussianBlur(y4, (0, 0), 0.8)) / 4.0
    g1s = cv2.resize(g1, (480, 270), interpolation=cv2.INTER_AREA)
    E1 = cv2.GaussianBlur(g1s, (0, 0), 3)
    E3 = cv2.GaussianBlur(g3, (0, 0), 3)
    R = E1 / (E3 + 0.5)
    act = E3 > 1.0
    Rmed = float(np.median(R[act])) if act.mean() > 0.02 else 1.9
    smear = smear_from_R(Rmed)
    bh = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    line = ((bh > 18) & (g1 > 25)).astype(np.float32)
    ld = cv2.GaussianBlur(cv2.resize(line, (480, 270), interpolation=cv2.INTER_AREA), (0, 0), 3)
    k1 = np.clip((ld - 0.03) / 0.06, 0, 1)
    k2 = np.clip((R - 1.95) / 0.5, 0, 1) * np.clip((E3 - 2.0) / 3.0, 0, 1)
    K = cv2.GaussianBlur(np.maximum(k1, k2), (0, 0), 1.5)
    return cv2.resize(K, (w, h), interpolation=cv2.INTER_LINEAR), smear, Rmed


def smear_from_R(Rmed):
    return float(np.clip((1.72 - Rmed) / 0.42, 0, 1))


_SMEAR = None


def shot_smear(idx):
    """Smear score of frame idx smoothed over its stretch (median of +-6 frames within the same
    frame-log moment), so the treatment does not flip back and forth inside a shot.
    None if the table is missing or idx is outside the film."""
    global _SMEAR
    if _SMEAR is None:
        if not os.path.exists(TABLE):
            _SMEAR = {}
        else:
            R = {}
            for r in list(csv.reader(open(TABLE)))[1:]:
                R[int(r[0])] = float(r[1])
            L = frames.log()
            sm = {}
            for i in R:
                mo = L[i]['moment'] if i in L else ''
                vals = [R[j] for j in range(i - 6, i + 7) if j in R and (L.get(j, {}).get('moment', '') == mo)]
                sm[i] = smear_from_R(float(np.median(vals)))
            _SMEAR = sm
    return _SMEAR.get(idx)


# ----------------------------------------------------------------------------- helpers
def _up_clean(img_h, med_full=2, med_half=3):
    """Half-res piecewise-flat uint8 image -> full res with smooth, crisp, anti-aliased edges."""
    x = cv2.medianBlur(img_h, med_half) if med_half else img_h
    x = cv2.resize(x, (W, H), interpolation=cv2.INTER_NEAREST)
    for _ in range(med_full):
        x = cv2.medianBlur(x, 5)
    return cv2.GaussianBlur(x, (0, 0), 0.7)


def _bmean(idx, vals, n):
    cnt = np.bincount(idx, minlength=n).astype(np.float32)
    out = np.stack([np.bincount(idx, vals[:, c], n) for c in range(vals.shape[1])], 1).astype(np.float32)
    return out / np.maximum(cnt, 1)[:, None], cnt


def _lab_hue(lab_mean):
    L, a, b = lab_mean[:, 0], lab_mean[:, 1], lab_mean[:, 2]
    return L, np.sqrt(a * a + b * b), np.degrees(np.arctan2(b, a)) % 360


def _char_weight(lab_mean):
    """Soft 'this region is a character' weight from its ORIGINAL mean Lab colour:
    skin, Lucy's red, navy trousers, purple-black oil."""
    L, C, hue = _lab_hue(lab_mean)
    skin = _near(hue, 60, 22) * np.clip((C - 14) / 10, 0, 1) * np.clip((L - 30) / 12, 0, 1) * np.clip((88 - L) / 10, 0, 1)
    red = _near(hue, 33, 20) * np.clip((C - 32) / 12, 0, 1)
    navy = _near(hue, 285, 35) * np.clip((C - 8) / 8, 0, 1) * np.clip((40 - L) / 10, 0, 1)
    oil = _near(hue, 315, 45) * np.clip((C - 5) / 8, 0, 1) * np.clip((32 - L) / 10, 0, 1)
    return np.clip(np.maximum.reduce([skin, red, navy, oil]), 0, 1)


def _warm_weight(lab_mean):
    """Regions that keep their own colour as flat cel on smeared shots: Lucy's red, skin."""
    L, C, hue = _lab_hue(lab_mean)
    red = _near(hue, 32, 22) * np.clip((C - 22) / 10, 0, 1) * np.clip((L - 18) / 8, 0, 1)
    skin = _near(hue, 60, 22) * np.clip((C - 14) / 10, 0, 1) * np.clip((L - 35) / 10, 0, 1) * np.clip((88 - L) / 10, 0, 1)
    return np.maximum(red, skin)


def _shift(img, dx, dy, interp=cv2.INTER_NEAREST):
    """out(p) = img(p - (dx, dy))."""
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=interp, borderMode=cv2.BORDER_REPLICATE)


def light_direction(Lh):
    """Unit vector toward the light (x right, y down), from the brightness centroid of the frame,
    leaning toward upper left."""
    q = cv2.resize(Lh, (96, 54), interpolation=cv2.INTER_AREA)
    wgt = np.clip(q - 30, 0, None) ** 2
    if wgt.sum() < 1e-3:
        return DEFAULT_LIGHT.copy()
    ys, xs = np.mgrid[0:54, 0:96]
    cx = (wgt * xs).sum() / wgt.sum() / 95 - 0.5
    cy = (wgt * ys).sum() / wgt.sum() / 53 - 0.5
    v = np.array([cx, cy]) * 2.0 + 0.35 * DEFAULT_LIGHT
    n = float(np.hypot(*v))
    return v / n if n > 1e-6 else DEFAULT_LIGHT.copy()


def _quad_fill(mask, img, step=4):
    """Least-squares quadratic colour surface over mask (h, w) of img (h, w, 3) -> values at mask."""
    yy, xx = np.nonzero(mask[::step, ::step])
    if len(yy) < 30:
        return np.broadcast_to(img[mask].mean(0), (int(mask.sum()), 3))
    vals = img[::step, ::step][yy, xx].astype(np.float64)
    xs = xx * step / (w / 2.0) - 1; ys = yy * step / (h / 2.0) - 1
    X = np.stack([np.ones_like(xs), xs, ys, xs * xs, xs * ys, ys * ys], 1)
    coef, *_ = np.linalg.lstsq(X, vals, rcond=None)
    Y, Xp = np.nonzero(mask)
    xs = Xp / (w / 2.0) - 1; ys = Y / (h / 2.0) - 1
    Xf = np.stack([np.ones_like(xs), xs, ys, xs * xs, xs * ys, ys * ys], 1)
    return Xf @ coef


def ELL(k):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))


def _fill_holes(m, amax=None):
    """Fill holes of a binary mask (only holes smaller than amax px, if given)."""
    m = np.ascontiguousarray(m, np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out = np.zeros_like(m)
    cv2.drawContours(out, cs, -1, 1, -1)
    if amax is None:
        return out.astype(bool)
    holes = out.astype(bool) & ~m.astype(bool)
    return m.astype(bool) | (holes & ~_drop_small(holes, amax))


def _drop_small(m, amin):
    n, cc, st, _ = cv2.connectedComponentsWithStats(np.ascontiguousarray(m, np.uint8), connectivity=8)
    keep = st[:, cv2.CC_STAT_AREA] >= amin
    keep[0] = False
    return keep[cc]


def _pix(lab):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.sqrt(a * a + b * b)
    return L, C, np.degrees(np.arctan2(b, a)) % 360, C / (L + 10)


def _smooth_mask(m, sigma):
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), sigma) > 0.5


def _far_band(m, ldir, d):
    """Pixels of mask m within d px of its edge on the side away from the light."""
    return m & ~_shift(m.astype(np.uint8), d * ldir[0], d * ldir[1]).astype(bool)


def _form_shadow(m, ldir, k=0.15, dmin=6, dmax=30):
    """One shadow shape per connected part of m, down its far side; width grows with the part."""
    n, cc, st, _ = cv2.connectedComponentsWithStats(np.ascontiguousarray(m, np.uint8), connectivity=8)
    out = np.zeros(m.shape, bool)
    for i in range(1, n):
        x, y, ww_, hh_, a = st[i]
        d = float(np.clip(k * np.sqrt(a), dmin, dmax))
        p = int(d) + 2
        x0, y0 = max(0, x - p), max(0, y - p)
        x1, y1 = min(m.shape[1], x + ww_ + p), min(m.shape[0], y + hh_ + p)
        sub = cc[y0:y1, x0:x1] == i
        out[y0:y1, x0:x1] |= _far_band(sub, ldir, d)
    return _smooth_mask(out, 2.0) & m


def jacket_mask(lab_s):
    """Lucy's red jacket (half res, bool), with the dark stains and blotches inside it absorbed,
    so it can be painted as one flat red with one form shadow."""
    L, C, hue, s = _pix(lab_s)
    red = _near(hue, 25, 25) * np.clip((C - 18) / 8, 0, 1) * np.clip((L - 8) / 6, 0, 1) * np.clip((s - 0.6) / 0.25, 0, 1)
    red = cv2.morphologyEx((red > 0.5).astype(np.uint8), cv2.MORPH_OPEN, ELL(3))
    red = _drop_small(red, 150)
    if red.sum() < 150:
        return red
    hull = _fill_holes(cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_CLOSE, ELL(25)))
    stain = (L >= 9) & (L < 40) & (s < 0.95) & ((_near(hue, 40, 45) > 0) | (C < 8))
    jac = red | (hull & stain)
    jac = cv2.morphologyEx(jac.astype(np.uint8), cv2.MORPH_CLOSE, ELL(5))
    return _drop_small(jac, 300)


def _long_lines(la, m_full, amin=60, lmin=24):
    """Drawn lines (soft alpha la, full res) inside mask m_full, without small specks."""
    ys, xs = np.nonzero(m_full[::8, ::8])
    out = np.zeros_like(la)
    if len(ys) == 0:
        return out
    y0, y1 = ys.min() * 8, min(H, ys.max() * 8 + 8)
    x0, x1 = xs.min() * 8, min(W, xs.max() * 8 + 8)
    sub = la[y0:y1, x0:x1]
    n, cc, st, _ = cv2.connectedComponentsWithStats((sub > 0.35).astype(np.uint8), connectivity=8)
    keep = (st[:, cv2.CC_STAT_AREA] >= amin) & (np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT]) >= lmin)
    keep[0] = False
    out[y0:y1, x0:x1] = sub * cv2.dilate(keep[cc].astype(np.uint8), np.ones((3, 3), np.uint8))
    return out


_qy, _qx = np.mgrid[0:270, 0:480].astype(np.float32)
_qx = (_qx + 0.5) * 2 / 480 - 1
_qy = (_qy + 0.5) * 2 / 270 - 1
_QB4 = np.stack([np.ones_like(_qx), _qx, _qy, _qx * _qx, _qx * _qy, _qy * _qy], -1).reshape(-1, 6)
del _qy, _qx


def _quad_coef(mask, img, step=4):
    yy, xx = np.nonzero(mask[::step, ::step])
    if len(yy) < 30:
        return None
    vals = img[::step, ::step][yy, xx].astype(np.float64)
    xs = (xx * step + 0.5) / (w / 2.0) - 1
    ys = (yy * step + 0.5) / (h / 2.0) - 1
    X = np.stack([np.ones_like(xs), xs, ys, xs * xs, xs * ys, ys * ys], 1)
    coef, *_ = np.linalg.lstsq(X, vals, rcond=None)
    return coef.astype(np.float32)


def _simplify(c, frac):
    """Contour -> few-vertex polygon; near-rectangular shapes become exact rectangles."""
    peri = cv2.arcLength(c, True)
    p = cv2.approxPolyDP(c, max(2.5, frac * peri), True).reshape(-1, 2)
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(c)
    if rw * rh > 0 and cv2.contourArea(c) / (rw * rh) > 0.82:
        a = ang % 90
        if a < 8 or a > 82:
            x, y, bw, bh = cv2.boundingRect(c)
            p = np.array([[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]])
        else:
            p = cv2.boxPoints(((cx, cy), (rw, rh), ang))
    return p.astype(np.float32)


def set_layer(hg, envm, contrast=0.5, min_frac=0.004, frac=0.012):
    """The set, repainted: one smooth painted gradient, plus a few big flat straight-edged shapes
    where the set is clearly darker (seats, rails, buildings) or lighter (windows) than it.
    Smaller blotches drop into the gradient. hg: graded half-res RGB; envm: half-res bool.
    Returns (full-res float32 layer, half-res level map) or (None, None)."""
    hf = hg.astype(np.float32)
    coef = _quad_coef(envm, hf)
    if coef is None:
        return None, None
    base_q = np.clip((_QB4 @ coef).reshape(270, 480, 3), 0, 255)
    base_h = cv2.resize(base_q, (w, h), interpolation=cv2.INTER_LINEAR)
    e = envm.astype(np.float32)

    def nblur(v, s):
        return cv2.GaussianBlur(v * e, (0, 0), s) / np.maximum(cv2.GaussianBlur(e, (0, 0), s), 1e-3)
    Y = hf.mean(2)
    cov = cv2.GaussianBlur(e, (0, 0), 4)
    Yf = np.where(cov > 0.3, nblur(Y, 4), nblur(Y, 24))
    r = Yf - base_h.mean(2)
    T = max(7.0, 0.55 * float(r[envm].std()))
    lv = np.ones((h, w), np.uint8)
    lv[r < -T] = 0
    lv[r > T] = 2
    ind = np.stack([cv2.GaussianBlur((lv == k).astype(np.float32), (0, 0), 3) for k in range(3)], 0)
    lv = np.argmax(ind, 0).astype(np.uint8)
    base = 0.94 * base_h
    layer = cv2.resize(base, (W, H), interpolation=cv2.INTER_LINEAR)
    amin = min_frac * h * w
    rect = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9))
    for k in (2, 0):
        m = _drop_small(lv == k, amin).astype(np.uint8)
        m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, rect), cv2.MORPH_CLOSE, rect)
        n, cc, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        if n <= 1:
            continue
        mb = np.stack([np.bincount(cc.ravel(), base[..., c].ravel(), n) for c in range(3)], 1) / np.maximum(st[:, 4], 1)[:, None]
        mh = np.stack([np.bincount(cc.ravel(), hf[..., c].ravel(), n) for c in range(3)], 1) / np.maximum(st[:, 4], 1)[:, None]
        if k == 0:
            cols = mb * (1 - contrast) * 0.7 + LEVEL_RGB[0] * 0.3
        else:
            cols = 0.5 * mh + 0.5 * mb * (1 + 0.6 * contrast)
        for i in range(1, n):
            if st[i, 4] < amin:
                continue
            x, y, bw, bh, _a = st[i]
            sub = (cc[y:y + bh, x:x + bw] == i).astype(np.uint8)
            cs, _ = cv2.findContours(sub, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            polys = []
            for c in cs:
                if cv2.contourArea(c) < amin * 0.5:
                    continue
                p = _simplify(c, frac) + np.float32([x, y])
                polys.append(((p * 2 + 0.5) * 8).astype(np.int32))
            if not polys:
                continue
            X0, Y0, X1, Y1 = 2 * x - 8, 2 * y - 8, 2 * (x + bw) + 8, 2 * (y + bh) + 8
            X0, Y0, X1, Y1 = max(0, X0), max(0, Y0), min(W, X1), min(H, Y1)
            A = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
            cv2.fillPoly(A, [pp - np.int32([X0 * 8, Y0 * 8]) for pp in polys], 255, cv2.LINE_AA, 3)
            a_ = A.astype(np.float32)[..., None] / 255
            layer[Y0:Y1, X0:X1] = layer[Y0:Y1, X0:X1] * (1 - a_) + cols[i] * a_
    return layer, lv


PAL_FIG = np.array([[150, 32, 42], [178, 130, 118], [48, 50, 88], [16, 13, 26]], np.float32)   # red, skin, cloth, ink
PAL_FIG_SH = np.array([[86, 17, 33], [112, 76, 88], [29, 29, 56], [16, 13, 26]], np.float32)  # their shadow side
RIM_COL = np.array([218, 198, 228], np.float32)


def _blood(lab_s, lab_g, F):
    """Small deep-red accents (blood, wounds, stripes) whose red the flat paint lost: returns a
    half-res keep alpha so they come back as drawn, or None. Red that the paint kept is left."""
    L, C, H, s = _pix(lab_s)
    m = (((H < 36) | (H > 345)) & (C >= 30) & (s >= 0.8) & (L >= 12) & (L <= 48)).astype(np.uint8)
    if m.sum() < 30:
        return None
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, ELL(3))
    n, cc, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    Fh = cv2.resize(F, (w, h), interpolation=cv2.INTER_AREA)
    lf = cv2.cvtColor(np.ascontiguousarray(Fh, np.float32) / 255, cv2.COLOR_RGB2Lab)
    ix = cc.ravel()
    af = np.bincount(ix, lf[..., 1].ravel(), n)
    ag = np.bincount(ix, lab_g[..., 1].ravel(), n)
    ar = st[:, cv2.CC_STAT_AREA].astype(np.float64)
    lost = (af < 0.6 * ag) & (ag / np.maximum(ar, 1) >= 12) & (ar >= 30) & (ar <= 0.03 * h * w)
    lost[0] = False
    if not lost.any():
        return None
    return cv2.GaussianBlur(lost[cc].astype(np.float32), (0, 0), 0.8)


def figure_classes(lab_s):
    """Grade-3 smears: find the characters by colour, starting from Lucy's red and growing
    through the skin, cloth and hair touching it. Returns (fig, cls) at half res: fig bool,
    cls 0 red, 1 skin, 2 dark cloth, 3 ink (hair, oil). None if nothing is found."""
    lb = cv2.GaussianBlur(lab_s, (0, 0), 1.5)
    L, C, hue, s = _pix(lb)
    hred = (_near(hue, 25, 25) > 0.3) & (C >= 18) & (L >= 8)
    sv = s[hred]
    thr = float(np.clip(0.85 * np.percentile(sv, 95), 0.7, 1.0)) if sv.size > 300 else 0.8
    core = _drop_small(cv2.morphologyEx((hred & (s >= thr)).astype(np.uint8), cv2.MORPH_OPEN, ELL(3)), 120)
    redm = core.astype(np.uint8)
    allow = (hred & (s >= 0.7)).astype(np.uint8)
    for _ in range(4):
        redm = (cv2.dilate(redm, ELL(5)) & allow) | redm
    redm = redm.astype(bool)
    skin = (_near(hue, 45, 32) > 0) & (C >= 12) & (L >= 25) & (L <= 85) & ~redm
    navy = (_near(hue, 300, 32) > 0) & (L < 32) & (C >= 8) & ~redm
    ink = (L < 11) & ~redm
    seeds = _drop_small(redm, 300)
    if not seeds.any():
        seeds = _drop_small(navy | skin, int(0.01 * h * w))
        if not seeds.any():
            return None
    A = (redm | skin | navy).astype(np.uint8)
    fig = seeds.astype(np.uint8)
    for _ in range(8):
        fig = (cv2.dilate(fig, ELL(9)) & A) | fig
    zone = cv2.dilate(fig, ELL(25)).astype(np.float32)
    n, cc, st, _ = cv2.connectedComponentsWithStats(ink.astype(np.uint8), connectivity=8)
    inz = np.bincount(cc.ravel(), zone.ravel(), n) / np.maximum(st[:, cv2.CC_STAT_AREA], 1)
    ok = inz > 0.6
    ok[0] = False
    fig = fig.astype(bool) | ok[cc]
    fig = cv2.morphologyEx(fig.astype(np.uint8), cv2.MORPH_CLOSE, ELL(9))
    fig = _fill_holes(fig, 600).astype(np.uint8)
    fig = cv2.morphologyEx(fig, cv2.MORPH_OPEN, ELL(7))
    fig = _smooth_mask(_drop_small(fig, 800), 2.0)
    if fig.sum() < 800:
        return None
    ind = np.stack([redm, skin, navy, ink], 0).astype(np.float32)
    ind = np.stack([cv2.GaussianBlur(x, (0, 0), 3) for x in ind], 0)
    ind[0] *= 1.3
    cls = np.argmax(ind, 0).astype(np.uint8)
    cls[ind.max(0) < 0.05] = 2
    return fig, cls


_BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16 - 0.5
_DITHER = np.tile(_BAYER, (H // 4, W // 4))[..., None]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = (1 - 0.20 * np.clip((((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2), 0, 1.6))[..., None].astype(np.float32)
del _yy, _xx
LEVEL_T = np.array([15.0, 27.0, 40.0])                       # graded L thresholds of the night values
LEVEL_RGB = np.array([[16, 13, 26], [33, 31, 52], [54, 52, 82], [86, 82, 116]], np.float32)


# ----------------------------------------------------------------------------- shader
class Shader:
    def __init__(self, hold_cache=True, debug=False):
        grade(np.zeros((1, 1, 3), np.uint8))   # build the LUT once
        self.hold_cache = hold_cache
        self.debug = debug
        self._last = None
        self.last_info = {}
        self.dbg = {}

    def __call__(self, idx, rgb):
        rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
        if idx in frames.MONO_FLASH:
            return rgb.copy()      # the deliberate black-and-white impact frames stay as they are
        did = frames.drawing_id(idx) if 0 <= idx < frames.N_FRAMES else idx
        thumb = cv2.resize(rgb, (240, 135), interpolation=cv2.INTER_AREA).astype(np.int16)
        if self.hold_cache and self._last is not None and self._last[0] == did:
            d = np.abs(thumb - self._last[1])
            if d.max() <= 10 and d.mean() <= 0.8:
                return self._last[2].copy()
        out = self._shade(idx, rgb)
        out = subs.protect(idx, rgb, out) if 0 <= idx < frames.N_FRAMES else out
        if self.hold_cache:
            self._last = (did, thumb, out.copy())
        return out

    def _shade(self, idx, rgb):
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
        K, smear_f, Rmed = crisp_maps(gray)
        ss = shot_smear(idx)
        smear = smear_f if ss is None else ss
        sev = float(np.clip((smear - 0.62) / 0.25, 0, 1))     # 0 normal .. 1 replace the smear
        K = K * (1 - 0.75 * sev)
        self.last_info = dict(smear=smear, smear_frame=smear_f, sev=sev)

        G = grade(rgb)                                         # graded full-res original
        hr = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA)
        hg = grade(hr)                                         # graded half-res
        sm = cv2.bilateralFilter(hr, 5, 24, 3)
        sm = cv2.bilateralFilter(sm, 5, 24, 3)
        lab_s = cv2.cvtColor(sm.astype(np.float32) / 255, cv2.COLOR_RGB2Lab)
        grad = _gmag(lab_s[..., 0]) + 0.6 * (_gmag(lab_s[..., 1]) + _gmag(lab_s[..., 2]))
        grad = cv2.GaussianBlur(grad, (0, 0), 1.0)
        lab, N, N0 = segment(np.ascontiguousarray(sm[..., ::-1]), lab_s, grad, smear)
        flat = lab.ravel()
        self.last_info['regions'] = (N0, N)

        # ---- region statistics
        lab_g = cv2.cvtColor(hg.astype(np.float32) / 255, cv2.COLOR_RGB2Lab)
        hgf = hg.reshape(-1, 3).astype(np.float32)
        rmean, area = _bmean(flat, hgf, N)
        rL = np.bincount(flat, lab_g[..., 0].ravel(), N) / np.maximum(area, 1)
        mg = np.bincount(flat, grad.ravel(), N) / np.maximum(area, 1)
        omean, _ = _bmean(flat, lab_s.reshape(-1, 3), N)       # original (ungraded) mean Lab
        cw = _char_weight(omean)
        warm = _warm_weight(omean)
        frac = area / (h * w)
        lo, hi, strength, cnt = _pairs(lab, N, grad)
        ldir = light_direction(lab_g[..., 0])
        self.last_info['light'] = tuple(np.round(ldir, 2))

        # ---- sky: big quiet regions, grouped when they touch, each group one smooth gradient
        sky = (frac > 0.01) & (mg < 6.0) & (cw < 0.5) & (warm < 0.5)
        par = list(range(N))
        for a_, b_ in zip(lo[sky[lo] & sky[hi]], hi[sky[lo] & sky[hi]]):
            r1, r2 = _find(par, int(a_)), _find(par, int(b_))
            if r1 != r2:
                par[r2] = r1
        groups = {}
        for r in np.nonzero(sky)[0]:
            groups.setdefault(_find(par, int(r)), []).append(int(r))

        # ---- flat colours; small dark/odd patches inside a bigger shape are pulled to it
        col = rmean.copy()
        src = np.concatenate([lo, hi]); dst = np.concatenate([hi, lo]); cc = np.concatenate([cnt, cnt])
        main = np.full(N, -1, np.int64)
        o = np.argsort(cc, kind='stable')
        main[src[o]] = dst[o]
        mm = np.maximum(main, 0)
        pull = (main >= 0) & (frac < 0.004) & (area[mm] > 3 * area) & ~sky & ~sky[mm] & (rL > 10)
        col[pull] = 0.4 * col[pull] + 0.6 * rmean[mm[pull]]

        # ---- one deliberate form shadow per shape, on the side away from the light
        labf = lab.astype(np.float32)
        d1, d2 = 9.0, 20.0
        s1 = _shift(labf, -d1 * ldir[0], -d1 * ldir[1]) != labf      # lab(p - d*l) != lab(p)
        s2 = _shift(labf, -d2 * ldir[0], -d2 * ldir[1]) != labf
        bigr = area > 9000
        shadow = np.where(bigr[lab], s2, s1) & ~sky[lab] & (area[lab] > 250)
        shadow = cv2.medianBlur(shadow.astype(np.uint8), 5).astype(bool)
        scol = col * 0.68 + np.array([2, 3, 12], np.float32)
        F_h = np.where(shadow[..., None], scol[lab], col[lab])

        # sky gradients (with a gloomy darkening toward the top of each group)
        for g in groups.values():
            m = np.isin(lab, g)
            F_h[m] = _quad_fill(m, hg.astype(np.float32)) * 0.94
        F_h = np.clip(F_h, 0, 255).astype(np.uint8)

        # ---- region colour image for outlines (sky groups one colour: no lines in the sky)
        rcol = col.copy()
        for g in groups.values():
            rcol[g] = (rmean[g] * area[g, None]).sum(0) / area[g].sum()
        R_h = np.clip(rcol, 0, 255).astype(np.uint8)[lab]

        F = _up_clean(F_h).astype(np.float32)
        Rf = _up_clean(R_h)
        Cw = _up_clean((np.clip(np.maximum(cw, warm), 0, 1) * 255).astype(np.uint8)[lab]).astype(np.float32) / 255
        nearc = cv2.dilate(Cw, np.ones((7, 7), np.uint8))

        # ---- smeared stretches: replace the environment with straight-edged night values
        if sev > 0:
            env = ~sky & (warm < 0.5)
            level = np.digitize(rL, LEVEL_T)                    # 0 ink .. 3 lightest
            envpix = env[lab]
            emw = area * env
            tint = (rmean * emw[:, None]).sum(0) / max(emw.sum(), 1)
            pal = LEVEL_RGB.copy()
            lum = pal.mean(1, keepdims=True)
            pal = 0.8 * pal + 0.2 * tint[None, :] * lum / max(float(tint.mean()), 1.0)
            layer = np.empty((H, W, 3), np.uint8)
            layer[:] = np.clip(pal[3], 0, 255).astype(np.uint8)
            lvpix = np.where(envpix, level[lab], 3)
            for k in (2, 1, 0):
                m = (lvpix <= k).astype(np.uint8)
                m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
                cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
                polys = []
                for c in cs:
                    if cv2.contourArea(c) < 90:
                        continue
                    p = cv2.approxPolyDP(c, 2.6, True).astype(np.float32)
                    polys.append(((p * 2 + 0.5) * 8).astype(np.int32))
                if polys:
                    cv2.fillPoly(layer, polys, tuple(float(v) for v in np.clip(pal[k], 0, 255)), cv2.LINE_AA, 3)
            ea = _up_clean(envpix.astype(np.uint8) * 255).astype(np.float32)[..., None] / 255 * sev
            F = F * (1 - ea) + layer.astype(np.float32) * ea

        # ---- ink outline where shapes meet (not on tone boundaries); quiet in the environment
        mgr = cv2.morphologyEx(Rf, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        ink = np.clip((mgr.max(2).astype(np.float32) - 14) / 16, 0, 1)
        ink = ink * (0.22 * (1 - sev) + (1 - 0.22 * (1 - sev)) * nearc)
        ink = cv2.GaussianBlur(ink, (0, 0), 0.6)

        # ---- composite: repaint the mush, keep what is drawn
        Kf = cv2.resize(K, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        out = F * (1 - Kf) + G.astype(np.float32) * Kf
        ia = (ink * (1 - Kf[..., 0]) * 0.92)[..., None]
        out = out * (1 - ia) + INK * ia

        # ---- thin dark features (oil tendrils, spider legs, rails) as solid dark strokes
        bh = cv2.morphologyEx(lab_s[..., 0], cv2.MORPH_BLACKHAT,
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        hard = (bh > 11).astype(np.uint8)
        hard = cv2.morphologyEx(hard, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        n_, cc_, st_, _ = cv2.connectedComponentsWithStats(hard, connectivity=8)
        big_ = st_[:, cv2.CC_STAT_AREA] >= 30
        big_[0] = False
        hard = big_[cc_].astype(np.uint8)
        if hard.any():
            td = np.clip((bh - 8) / 7, 0, 1) * cv2.dilate(hard, np.ones((3, 3), np.uint8))
            td = cv2.GaussianBlur(td, (0, 0), 0.8)
            tdu = cv2.resize(td, (W, H), interpolation=cv2.INTER_CUBIC)
            ta = np.clip((tdu - 0.3) * 3.0, 0, 1) * (1 - Kf[..., 0])
            dcol = cv2.resize(cv2.GaussianBlur(hg, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_LINEAR)
            dcol = dcol.astype(np.float32) * (0.45 * (1 - sev)) + INK * (0.55 + 0.45 * sev)
            ta = ta[..., None]
            out = out * (1 - ta) + dcol * ta

        # ---- graphic black shadow blocks on the deepest tones (smooth shapes, no specks)
        Lc = cv2.GaussianBlur(lab_g[..., 0], (0, 0), 3.0)
        T = 12 + 4 * smear
        hb = (Lc < T).astype(np.uint8)
        hb = cv2.morphologyEx(hb, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        if hb.any():
            gate = cv2.dilate(hb, np.ones((5, 5), np.uint8)).astype(np.float32)
            Lu = cv2.resize(Lc, (W, H), interpolation=cv2.INTER_CUBIC)
            gu = cv2.resize(gate, (W, H), interpolation=cv2.INTER_LINEAR)
            da = np.clip((T - Lu) / 1.2 + 0.5, 0, 1) * gu
            da = (da * (1 - 0.9 * Kf[..., 0]))[..., None]
            out = out * (1 - da) + INK * da

        # ---- smeared stretches: a thin rim light on the edge of dark masses facing the light
        if sev > 0:
            Y = out.mean(2)
            dark = (Y < 42).astype(np.uint8)
            dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            r = 3.5
            ahead = _shift(dark, r * ldir[0], r * ldir[1])        # dark(p + r*l)
            ahead = _shift(dark, -r * ldir[0], -r * ldir[1])
            rim = (dark & (1 - ahead)).astype(np.float32)
            rim = cv2.GaussianBlur(rim, (0, 0), 0.7) * sev * 0.85
            rcolr = np.array([132, 128, 182], np.float32)
            out = out * (1 - rim[..., None]) + rcolr * rim[..., None]

        out = out * _VIG + _DITHER
        if self.debug:
            self.dbg = dict(lab=lab, cw=cw[lab], K=K, smooth=sky[lab], band=shadow, warm=warm[lab])
        return np.clip(out + 0.5, 0, 255).astype(np.uint8)
