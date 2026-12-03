"""Cut-out pipeline for the zine photo library.
usage: python3 -I cut.py [id ...]     (no ids = all recipes)
Reads LIB/orig/<id>.jpg, writes LIB/cut/<id>.png (RGBA or LA) and LIB/bw/<id>.png (LA),
LIB/meta/<id>.cut.json (kind, w, h, method)."""
import sys, os, json, zlib
import numpy as np, cv2
from PIL import Image

LIB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAXSIDE = 1400
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recipes import RECIPES  # noqa: E402


def load(i):
    img = cv2.imread(f'{LIB}/orig/{i}.jpg', cv2.IMREAD_COLOR)
    return img


def is_grey(img):
    b, g, r = [c.astype(np.int16) for c in cv2.split(img)]
    return max(np.abs(b - g).mean(), np.abs(g - r).mean()) < 4


def px(v, n):  # normalised -> pixels
    return int(round(v * n))


def poly_mask(shape, pts):
    h, w = shape[:2]
    m = np.zeros((h, w), np.uint8)
    p = np.array([[px(x, w), px(y, h)] for x, y in pts], np.int32)
    cv2.fillPoly(m, [p], 255)
    return m


def rect_px(shape, r):
    h, w = shape[:2]
    return px(r[0], w), px(r[1], h), px(r[2], w), px(r[3], h)  # x0,y0,x1,y1


# ---------- mask makers ----------
def m_threshold(img, r):
    """object brighter (or darker) than a flat background"""
    if r.get('channel') == 'sat':
        g = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 1]
    else:
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if r.get('blur'): g = cv2.GaussianBlur(g, (0, 0), r['blur'])
    thr = np.full(g.shape, float(r['thr']), np.float32)
    for poly, t in r.get('zones', []):  # per-region thresholds
        thr[poly_mask(g.shape, poly) > 0] = t
    if r.get('dark_object'):
        m = (g < thr).astype(np.uint8) * 255
    else:
        m = (g > thr).astype(np.uint8) * 255
    return m


def m_colordist(img, r):
    """distance from a background colour sampled from given points/borders"""
    h, w = img.shape[:2]
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    if r.get('blur'): lab = cv2.GaussianBlur(lab, (0, 0), r['blur'])
    if 'bg_pts' in r:
        samples = np.array([lab[px(y, h), px(x, w)] for x, y in r['bg_pts']])
    else:
        bw = max(4, int(0.01 * max(h, w)))
        border = np.concatenate([lab[:bw].reshape(-1, 3), lab[-bw:].reshape(-1, 3), lab[:, :bw].reshape(-1, 3), lab[:, -bw:].reshape(-1, 3)])
        samples = np.median(border, axis=0)[None]
    d = np.min(np.stack([np.linalg.norm(lab - s[None, None], axis=2) for s in samples]), axis=0)
    m = (d > r['tol']).astype(np.uint8) * 255
    return m


def m_grabcut(img, r):
    h, w = img.shape[:2]
    gm = np.full((h, w), cv2.GC_BGD, np.uint8)
    x0, y0, x1, y1 = rect_px(img.shape, r['rect'])
    gm[y0:y1, x0:x1] = cv2.GC_PR_FGD
    for p in r.get('fg', []):
        gm[poly_mask(img.shape, p) > 0] = cv2.GC_FGD
    for p in r.get('bg', []):
        gm[poly_mask(img.shape, p) > 0] = cv2.GC_BGD
    for p in r.get('prbg', []):
        gm[poly_mask(img.shape, p) > 0] = cv2.GC_PR_BGD
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inside = gm != cv2.GC_BGD
    if r.get('fg_hi') is not None:   # bright pixels inside the rect are sure foreground
        gm[inside & (g > r['fg_hi'])] = cv2.GC_FGD
    if r.get('fg_lo') is not None:   # dark pixels inside the rect are sure foreground
        gm[inside & (g < r['fg_lo'])] = cv2.GC_FGD
    if r.get('bg_band'):             # grey band = probable background
        lo, hi = r['bg_band']
        gm[inside & (g >= lo) & (g <= hi) & (gm != cv2.GC_FGD)] = cv2.GC_PR_BGD
    if r.get('gc_clip'):             # outside these polygons = sure background
        c = np.zeros(g.shape, np.uint8)
        for p in r['gc_clip']: c |= poly_mask(g.shape, p)
        gm[c == 0] = cv2.GC_BGD
    for p in r.get('fg2', []):
        gm[poly_mask(img.shape, p) > 0] = cv2.GC_FGD
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    src = img
    if r.get('gc_blur'): src = cv2.GaussianBlur(img, (0, 0), r['gc_blur'])
    cv2.grabCut(src, gm, None, bgd, fgd, r.get('iters', 6), cv2.GC_INIT_WITH_MASK)
    m = np.where((gm == cv2.GC_FGD) | (gm == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    return m


def m_poly(img, r):
    h, w = img.shape[:2]
    m = np.zeros(img.shape[:2], np.uint8)
    for p in r.get('polys', []):
        m |= poly_mask(img.shape, p)
    for cx, cy, rr in r.get('circles', []):
        cv2.circle(m, (px(cx, w), px(cy, h)), px(rr, w), 255, -1)
    if r.get('and_threshold') is not None:  # optionally intersect with a threshold
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        m &= ((g > r['and_threshold']) * 255).astype(np.uint8)
    return m


def m_circle(img, r):
    """disc fit: threshold then min enclosing circle of largest blob, shrunk a hair"""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = (cv2.GaussianBlur(g, (0, 0), 2) > r['thr']).astype(np.uint8) * 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    blob = (lab == k).astype(np.uint8) * 255
    if r.get('full_disc'):
        cnts, _ = cv2.findContours(blob, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        (cx, cy), rad = cv2.minEnclosingCircle(max(cnts, key=cv2.contourArea))
        out = np.zeros_like(blob)
        cv2.circle(out, (int(cx), int(cy)), int(rad * r.get('shrink', 0.995)), 255, -1)
        return out
    return blob


MAKERS = {'threshold': m_threshold, 'colordist': m_colordist, 'grabcut': m_grabcut, 'poly': m_poly, 'circle': m_circle}


# ---------- clean-up ----------
def fill_holes(m):
    h, w = m.shape
    ff = m.copy()
    pad = np.zeros((h + 2, w + 2), np.uint8)
    # flood from all border background pixels
    inv = (m == 0).astype(np.uint8)
    n, lab = cv2.connectedComponents(inv)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    holes = np.isin(lab, [k for k in range(1, n) if k not in border])
    ff[holes] = 255
    return ff


def fill_small_holes(m, max_area):
    inv = (m == 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    h, w = m.shape
    out = m.copy()
    for k in range(1, n):
        x, y, ww, hh, a = st[k]
        touches = x == 0 or y == 0 or x + ww >= w or y + hh >= h
        if not touches and a <= max_area:
            out[lab == k] = 255
    return out


def keep_components(m, keep, min_frac=0.002):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1: return m
    areas = st[1:, cv2.CC_STAT_AREA]
    order = np.argsort(-areas)
    if keep == 'largest':
        ks = [order[0] + 1]
    elif isinstance(keep, int):
        ks = [o + 1 for o in order[:keep]]
    else:  # 'big'
        ks = [o + 1 for o in order if areas[o] >= min_frac * m.size]
    return np.isin(lab, ks).astype(np.uint8) * 255


def clean(m, r):
    if r.get('open'):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r['open'], r['open']))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    if r.get('close'):
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r['close'], r['close']))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
    if r.get('clip'):  # restrict to polygon(s)
        c = np.zeros_like(m)
        for p in r['clip']: c |= poly_mask(m.shape, p)
        m = m & c
    for p in r.get('add', []):
        m |= poly_mask(m.shape, p)
    for p in r.get('sub', []):
        m &= ~poly_mask(m.shape, p)
    m = keep_components(m, r.get('keep', 'largest'), r.get('min_frac', 0.002))
    if r.get('fill', True) is True:
        m = fill_holes(m)
    elif r.get('fill'):
        m = fill_small_holes(m, int(r['fill'] * m.size))
    for p in r.get('sub_after', []):
        m &= ~poly_mask(m.shape, p)
    return m


def scissor(m, r, seed):
    """straight scissor segments + slight inward jitter, never outside the (eroded) object"""
    h, w = m.shape
    er = r.get('erode', 2)
    if er > 0:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * er + 1, 2 * er + 1))
        me = cv2.erode(m, k)
    else:
        me = m
    rng = np.random.default_rng(seed)
    S = 4
    eps = r.get('eps', 0.0035) * max(h, w)
    cnts, hier = cv2.findContours(me, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    big = np.zeros((h * S, w * S), np.uint8)
    if hier is not None:
        hier = hier[0]
        # outer contours first, then holes
        for pass_holes in (False, True):
            for ci, c in enumerate(cnts):
                is_hole = hier[ci][3] >= 0
                if is_hole != pass_holes: continue
                if cv2.contourArea(c) < 30: continue
                a = cv2.approxPolyDP(c, eps, True).reshape(-1, 2).astype(np.float64)
                if len(a) < 3: continue
                # inward jitter: move vertices toward local centroid a little
                jit = r.get('jitter', 0.0015) * max(h, w)
                cen = a.mean(axis=0)
                d = cen - a; nrm = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
                a = a + d / nrm * rng.uniform(0, jit, (len(a), 1)) * (-1 if is_hole else 1)
                pts = np.round(a * S + S / 2).astype(np.int32)
                cv2.fillPoly(big, [pts], 0 if is_hole else 255, lineType=cv2.LINE_8)
    poly = cv2.resize(big, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    soft = cv2.GaussianBlur(me.astype(np.float32) / 255, (0, 0), 0.7)
    alpha = np.minimum(poly, soft)
    return (np.clip(alpha, 0, 1) * 255).astype(np.uint8)


def frame_alpha(shape, r):
    a = np.zeros(shape[:2], np.uint8)
    x0, y0, x1, y1 = rect_px(shape, r['rect'])
    a[y0:y1, x0:x1] = 255
    return a


def levels(gray, alpha, r):
    g = gray.copy()
    if r.get('clahe'):
        cl = cv2.createCLAHE(clipLimit=r['clahe'], tileGridSize=(8, 8))
        g = cl.apply(g)
    sel = g[alpha > 128] if (alpha > 128).sum() > 100 else g.ravel()
    if r.get('fixed'):  # absolute levels, for near-uniform pictures such as silhouettes
        lo, hi = r['fixed']
    else:
        lo, hi = np.percentile(sel, r.get('lo', 1.5)), np.percentile(sel, r.get('hi', 98.5))
    f = np.clip((g.astype(np.float32) - lo) / max(1.0, hi - lo), 0, 1)
    f = f ** r.get('gamma', 1.0)
    # gentle S curve for photocopy punch
    s = r.get('s', 0.35)
    f = (1 - s) * f + s * (f * f * (3 - 2 * f))
    out = (f * 255).astype(np.uint8)
    # unsharp
    bl = cv2.GaussianBlur(out, (0, 0), 2.0)
    out = cv2.addWeighted(out, 1.6, bl, -0.6, 0)
    return out


def run(i):
    r = RECIPES[i]
    img = load(i)
    h, w = img.shape[:2]
    kind = r.get('kind', 'cutout')
    if r.get('rotate'):
        img = cv2.rotate(img, {90: cv2.ROTATE_90_CLOCKWISE, -90: cv2.ROTATE_90_COUNTERCLOCKWISE, 180: cv2.ROTATE_180}[r['rotate']])
    if kind == 'frame':
        alpha = frame_alpha(img.shape, r)
    else:
        m = MAKERS[r['method']](img, r)
        m = clean(m, r)
        alpha = scissor(m, r, zlib.crc32(i.encode()))
    ys, xs = np.where(alpha > 8)
    pad = 6 if kind != 'frame' else 0
    x0, x1 = max(0, xs.min() - pad), min(img.shape[1], xs.max() + 1 + pad)
    y0, y1 = max(0, ys.min() - pad), min(img.shape[0], ys.max() + 1 + pad)
    crop = img[y0:y1, x0:x1]; a = alpha[y0:y1, x0:x1]
    sc = min(1.0, MAXSIDE / max(crop.shape[:2]))
    if sc < 1:
        size = (int(round(crop.shape[1] * sc)), int(round(crop.shape[0] * sc)))
        crop = cv2.resize(crop, size, interpolation=cv2.INTER_AREA)
        a = cv2.resize(a, size, interpolation=cv2.INTER_AREA)
    grey = r.get('grey') or is_grey(crop)  # 'grey': store toned (sepia) prints as plain grey
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    if grey:
        Image.fromarray(np.dstack([gray, a]), 'LA').save(f'{LIB}/cut/{i}.png', optimize=True)
    else:
        rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        Image.fromarray(np.dstack([rgb, a]), 'RGBA').save(f'{LIB}/cut/{i}.png', optimize=True)
    bw = levels(gray, a, r.get('bw', {}))
    Image.fromarray(np.dstack([bw, a]), 'LA').save(f'{LIB}/bw/{i}.png', optimize=True)
    info = {'id': i, 'kind': kind, 'w': int(crop.shape[1]), 'h': int(crop.shape[0]),
            'method': ('rectangle crop for a rounded-corner frame' if kind == 'frame' else r['method']), 'note': r.get('note', '')}
    json.dump(info, open(f'{LIB}/meta/{i}.cut.json', 'w'), indent=1)
    print('cut', i, kind, info['w'], info['h'], 'grey' if grey else 'colour')


if __name__ == '__main__':
    os.makedirs(f'{LIB}/cut', exist_ok=True); os.makedirs(f'{LIB}/bw', exist_ok=True)
    ids = sys.argv[1:] or list(RECIPES)
    for i in ids:
        run(i)
