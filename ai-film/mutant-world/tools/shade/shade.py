"""LOOK A - "cel shadow and ink" for Mutant World master v3.

Every frame: a drawn shadow layer laid over the picture the way a cel painter
cuts shadow shapes.  The shading comes from the frame's own light (broad
luminance against a wide base), cut into two cold violet tones with crisp
anti-aliased edges; islands and specks are deleted or merged so only big,
simple shapes remain; skin, the red jacket and the sky resist the cut (no
blotches on lit faces, no camouflage on the jacket, no patches in the sky);
the deepest values become flat ink.  Where the picture is mush the shadow
takes the area over with hatching and a thin ink contour.  The sky gets a
smooth gloomy gradient, darker and colder at the top.

The worst smears (confirmed ranges, SEVERE) are redrawn flat: the frame is
cut into a few value classes (sky, light, mid, ink, red), each traced as
simplified polygons (approxPolyDP + Chaikin: straight runs and a few
deliberate curves), filled with flat colour, the mid set hatched, the dark
figures as ink silhouettes with one thin crisp rim line on the lit edge,
Lucy's red as a flat red shape, the sky left smooth; any real line drawing
(a face with its lines) keeps the normal pass.

A gloomy grade (lower key, desaturated, colder, heavy vignette) keeps Lucy's
red jacket and the purple oil as accents.  Subtitles are restored with
subs.protect; the monochrome flash frames come out black and white.

Contract: Shader()(idx, rgb uint8 1080x1920x3) -> uint8 1080x1920x3.
Deterministic; seeded by frames.drawing_id(idx); a held drawing reuses the
analysis of its first exposure, so holds do not crawl.
"""
import os
import sys
import json
import numpy as np
import cv2

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'framefix', 'lib'))
import frames  # noqa: E402
import subs  # noqa: E402

cv2.setNumThreads(1)

H, W = 1080, 1920
SW, SH = 480, 270          # analysis resolution (1/4)
SC = W / SW                # full-res pixels per analysis pixel
AREA = cv2.CC_STAT_AREA
SHIFT = 4                  # sub-pixel bits for polygon fills

DEFAULTS = dict(
    T_ABS=0.34, A=2.5, B=4.0,
    L_SIGMA=2.6, BASE_SIGMA=24.0,
    T1=0.12, T2=0.62,
    AMIN1=1000, AMIN2=650, AMIN_INK=350,
    SKIN_PUSH=0.70, SKY_PUSH=1.2, MUSH_PULL=0.0,
    T_INK=0.085, AA=0.9,
    TONE1=(0.69, 0.67, 0.78), TONE2=(0.44, 0.42, 0.54), INK=(0.045, 0.040, 0.075),
    INK_KEEP=0.14, FLAT1=0.06, FLAT_MUSH=0.0,
    LINE_W=1.6, LINE_MUSH=0.9, LINE_EDGE=0.5,
    HATCH_SP=7.0, HATCH_W=1.25, HATCH_K=0.0, LINE_K=0.0, SOFT_W=0.45, TERM_G0=0.007, TERM_G1=0.018, LAST_L0=0.55, LAST_L1=0.85, LAST_K=0.6, LAST_LIFT=1.12, SUN_L0=0.84, SUN_L1=0.95, SUN_COL=(1.24, 0.93, 0.72), DEPTH_B1=0.06, DEPTH_B5=0.13, DEPTH_MAX=1.6, SUB_ON=0, SUB_PAD=8, SUB_FEATHER=8.0, SOFT_K1=0.65, SOFT_K2=0.5,
    GAIN=0.92, GAMMA=1.10, DESAT=0.48, COOL=(0.93, 0.97, 1.07),
    SHADOW_TINT=(0.22, 0.22, 0.34), SHADOW_TINT_K=0.10,
    ND=(0.58, 0.60, 0.80), ND_Y=0.62,
    VIG=0.20, VIG_R0=0.40, VIG_R1=1.10,
    # set-only smear: the set pushed into deep, low-contrast dusk shadow (round 7)
    WHIP_LIGHT=(0.66, 0.66, 0.74), GLOW_KNEE=0.30, GLOW_SLOPE=0.50, SS_RS0=135.0, SS_RS1=175.0, SS_LO=0.045, SS_K=0.30, SS_DET=0.35, SS_INK=0.75, SS_LMIN=40.0, SS_G0=7.0, SS_G1=12.0, SS_CH=0.22, SS_COL=(0.36, 0.34, 0.56), SS_TOP=1.14, SS_BOT=0.84,
    # drawn form shadow on figures and objects (round 7)
    FORM_T=0.075, FORM_SKIN=(0.72, 0.64, 0.74), FORM_OTHER=(0.70, 0.67, 0.80), FORM_AMIN=30,
    FORM_TX=16.0, FORM_LIGHT=(0.45, 0.89), FORM_EST=4.0, FORM_FRAC=0.30, FORM_LK=0.8, CAST_W=5.0, CAST_FR=0.30, CAST_ON=0, FORM_TOUCH=0.25, FORM_AMIN960=150, FORM_MAXW=13.0, FORM_LLEN=48.0, FORM_CLOSED=0.45, FORM_LTH=2.4, FORM_DT=0.14, FORM_DK=0.0,
    # flat redraw of the worst smears
    S_INK=0.21, S_LIGHT=0.50, S_EPS=1.3, S_EPS_SET=2.2,
    RIM=(0.86, 0.84, 1.00), RIM_W=1.6, OUT_W=2.2,
    WARM=(1.04, 0.99, 0.93), EXPO_T=0.245, CHROMA_T=0.15,
)

# graded smear map (smear_ranges.json, 20 Dec): grade 3 = flat silhouette redraw,
# grade 2 = firm ink and flat shadow over the soft parts, grade 1 = the normal pass.
# The file is read when present; this is the copy it held when the look was made.
GRADES_FALLBACK = [(0, 79, 1), (392, 419, 1), (722, 725, 2), (726, 731, 1), (736, 737, 2), (2162, 2174, 2), (2175, 2181, 1), (2201, 2207, 1), (2223, 2240, 1), (2336, 2342, 3), (2343, 2369, 2), (2370, 2375, 3), (2376, 2385, 2), (2426, 2439, 3), (2458, 2461, 2), (2462, 2469, 1), (2470, 2473, 3), (2489, 2496, 3), (2497, 2509, 1), (2536, 2537, 1), (2538, 2541, 2), (2542, 2553, 1), (2554, 2556, 2), (2557, 2595, 3), (2596, 2599, 2), (2600, 2606, 1), (2652, 2659, 2), (2660, 2684, 1), (2685, 2692, 1), (2693, 2702, 3), (2703, 2713, 2), (2714, 2721, 3), (2722, 2722, 2), (2746, 2747, 1), (2748, 2749, 2), (2750, 2752, 3), (2753, 2757, 2), (2758, 2780, 1), (2848, 2849, 2), (2850, 2851, 3), (2852, 2858, 2), (2860, 2873, 2), (2874, 2883, 3), (2884, 2888, 1), (2889, 2889, 2), (2890, 2890, 3), (2891, 2893, 2), (2894, 2896, 3), (2897, 2907, 2), (2908, 2911, 3), (2912, 2914, 2), (2944, 2949, 1), (2950, 2953, 3), (2954, 2955, 2), (2962, 2962, 1), (3013, 3039, 1), (3085, 3086, 1), (3087, 3089, 2), (3090, 3090, 1), (3146, 3159, 1), (3160, 3163, 2)]
# per-range art direction for the flat redraw (by range start)
# per-shot options for the flat redraw: (first, last, opts)
SEVERE_OPTS = [(2555, 2558, dict(noskin=True, redwide=True)),          # tram outside: the red body is one shape
               (2559, 2597, dict(noskin=True, redtight=True)),         # tram inside: only Lucy's red
               (2948, 2955, dict(noskin=True, body=1.25, anchor='small', planes=True)),
               (3146, 3159, dict(anchor='city'))]                       # navy jeans, indigo legs, pink city
# art direction on top of the map: the moving-roof fall (3146) gets the firm pass, so the
# city behind is cut as flat straight-edged shapes
GRADE_EXTRA = []          # round 5: 3146 is grade 1 again (normal pass)
# the moving-roof fall: the motion-smeared city is redrawn as a flat straight-edged silhouette
# (full on 3146-3148, eased out over the next two frames as the sharp roof comes in)
CITY = []                 # round 5: the block city is retired
# painterly texture that is NOT smear (director): these moments keep their detail
DETAIL = [(378, 419), (549, 569), (1312, 1355), (2781, 2858), (2979, 3012), (3040, 3078)]
SMEAR_JSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'smear_ranges.json')
TRUE_WHIP = [(2462, 2469)]
# set shadow outside the smear map: the fist's rush into camera (318-319 lead in; 324 is a cut)
SS_EXTRA = [(320, 323, 2, 0)]  # the only set smear still repainted as streaked flat tones
FORM_OFF = True             # round 8: invented form/cast bands read as stray marker strokes
CLEAN = True                # round 8: no cover work; one clean grade + cel shadow everywhere
SS_RAMP = 5                 # set shadow eases in/out over this many frames at stretch edges


def _in(idx, ranges):
    return any(a <= idx <= b for a, b in ranges)


def _luma(f):
    return f[..., 0] * 0.2126 + f[..., 1] * 0.7152 + f[..., 2] * 0.0722


def _smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _value_noise(seed, shape, cells):
    rng = np.random.default_rng(seed)
    gh = max(2, int(round(cells * shape[0] / shape[1])) + 2)
    g = rng.random((gh, cells + 2)).astype(np.float32)
    return cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)


def _clean(f, t, amin, ahole=None, bounded=False):
    """Delete shapes (f > t) smaller than amin and fill holes smaller than ahole,
    by pushing the smooth field, so the kept edges stay exact smooth curves.
    bounded: push only just past t, so a hole filled at the light tone is not read as a
    tiny deep-tone shape (and erased again) by the next cut."""
    b = (f > t).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    small = st[:, AREA] < amin
    small[0] = False
    rem = small[lab].astype(np.uint8)
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(1 - b, connectivity=8)
    holes = st2[:, AREA] < (amin if ahole is None else ahole)
    holes[0] = False
    fill = holes[lab2].astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    if bounded:
        if rem.any():
            w = cv2.GaussianBlur(cv2.dilate(rem, k).astype(np.float32), (0, 0), 1.0)
            f = f + (np.minimum(f, t - 0.12) - f) * np.clip(w * 1.6, 0, 1)
        if fill.any():
            w = cv2.GaussianBlur(cv2.dilate(fill, k).astype(np.float32), (0, 0), 1.0)
            f = f + (np.maximum(f, t + 0.12) - f) * np.clip(w * 1.6, 0, 1)
        return f
    if rem.any():
        f = f - 3.0 * cv2.GaussianBlur(cv2.dilate(rem, k).astype(np.float32), (0, 0), 1.0)
    if fill.any():
        f = f + 3.0 * cv2.GaussianBlur(cv2.dilate(fill, k).astype(np.float32), (0, 0), 1.0)
    return f


def _bin_clean(b, amin, ahole, r=2):
    """Binary mask: open/close with a disc, drop small shapes, fill small holes."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    b = cv2.morphologyEx(b.astype(np.uint8), cv2.MORPH_OPEN, k)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
    keep = st[:, AREA] >= amin
    keep[0] = False
    b = keep[lab].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - b, connectivity=8)
    hole = st[:, AREA] < ahole
    hole[0] = False
    return (b | hole[lab]).astype(np.uint8)


def _top_connected(mask, rows=3):
    n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)
    top = np.unique(lab[:rows])
    top = top[top > 0]
    return np.isin(lab, top)


def _chaikin(p, it=2):
    for _ in range(it):
        q = np.roll(p, -1, axis=0)
        p = np.concatenate([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], axis=1).reshape(-1, 2)
    return p


def _snap(a, tol=0.35):
    """Make near-vertical / near-horizontal runs exactly straight (buildings, frames)."""
    a = a.copy()
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        dx, dy = a[j, 0] - a[i, 0], a[j, 1] - a[i, 1]
        ln = np.hypot(dx, dy)
        if ln < 6:
            continue
        if abs(dx) / ln < tol:
            a[i, 0] = a[j, 0] = 0.5 * (a[i, 0] + a[j, 0])
        elif abs(dy) / ln < tol:
            a[i, 1] = a[j, 1] = 0.5 * (a[i, 1] + a[j, 1])
    return a


def _trace(b, eps, it=2, min_len=6, snap=False, sc=SC, tol=0.35):
    """Simplified, smoothed polygons of a binary mask (analysis res), in full-res px.
    Returns a list of (outer, [holes], (x, y) boundary pixel at analysis res)."""
    cs, hier = cv2.findContours(b.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if hier is None:
        return out
    hier = hier[0]
    polys = {}
    for i, c in enumerate(cs):
        if len(c) < min_len:
            continue
        a = cv2.approxPolyDP(c, eps, True).reshape(-1, 2).astype(np.float32)
        if len(a) < 3:
            continue
        if snap:
            a = _chaikin(_snap(a, tol), 1) if it else _snap(a, tol)
        else:
            a = _chaikin(a, it)
        a = a * sc + (sc - 1) / 2
        polys[i] = (a, tuple(int(v) for v in c[0, 0]))
    for i, (a, pt) in polys.items():
        if hier[i][3] == -1:
            holes = [polys[j][0] for j in polys if hier[j][3] == i]
            out.append((a, holes, pt))
    return out


def _fill(canvas, polys, colors, aa=True):
    lt = cv2.LINE_AA if aa else cv2.LINE_8
    for (a, holes, _), col in zip(polys, colors):
        pts = [np.round(x * (1 << SHIFT)).astype(np.int32) for x in [a] + holes]
        cv2.fillPoly(canvas, pts, col, lineType=lt, shift=SHIFT)


def _region_fill(mask, img):
    """Every pixel gets the flat mean colour of the nearest connected shape of mask."""
    n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=8)
    if n <= 1:
        return None
    lr = lab.ravel()
    cnt = np.bincount(lr, minlength=n).astype(np.float32) + 1e-3
    mean = np.stack([np.bincount(lr, img[..., c].ravel(), minlength=n) / cnt for c in range(3)], 1)
    src = lab > 0
    _, lbl = cv2.distanceTransformWithLabels(np.where(src, 0, 1).astype(np.uint8), cv2.DIST_L2, 3,
                                             labelType=cv2.DIST_LABEL_PIXEL)
    order = lab[src]                                 # zero pixels are labelled in raster order
    full = order[np.clip(lbl - 1, 0, len(order) - 1)]
    return mean[full].astype(np.float32)


def _nearest_ids(ids):
    """Every pixel gets the id of the nearest pixel with a nonzero id (None if there is none)."""
    src = ids > 0
    if not src.any():
        return None
    _, lbl = cv2.distanceTransformWithLabels(np.where(src, 0, 1).astype(np.uint8), cv2.DIST_L2, 3,
                                             labelType=cv2.DIST_LABEL_PIXEL)
    order = ids[src]
    return order[np.clip(lbl - 1, 0, len(order) - 1)].astype(np.int32)


def _line_kernel(n, th):
    """Normalised line kernel of length n along angle th (radians)."""
    k = np.zeros((n, n), np.float32)
    c = (n - 1) / 2.0
    dx, dy = np.cos(th) * c, np.sin(th) * c
    cv2.line(k, (int(round(c - dx)), int(round(c - dy))), (int(round(c + dx)), int(round(c + dy))), 1.0, 1,
             cv2.LINE_AA)
    return k / max(k.sum(), 1e-6)


_CONST = {}


def _mix(a, b, m):
    """a + (b - a) * m in one C pass: a (H, W, 3) float32, b the same or one colour, m (H, W)."""
    if np.ndim(b) == 1:
        key = tuple(float(x) for x in b)
        c = _CONST.get(key)
        if c is None or c.shape != a.shape:
            if len(_CONST) > 6:
                _CONST.clear()
            c = np.empty(a.shape, np.float32)
            c[:] = np.asarray(b, np.float32)
            _CONST[key] = c
        b = c
    m = np.clip(m, 0, 1).astype(np.float32, copy=False)
    return cv2.blendLinear(np.ascontiguousarray(a, np.float32), np.ascontiguousarray(b, np.float32),
                           1.0 - m, m)


def _otsu3(v):
    """Two thresholds splitting values in 0..1 into three classes (max between-class variance)."""
    hist, ed = np.histogram(v, 64, (0.0, 1.0))
    pr = hist / max(1, hist.sum())
    c = 0.5 * (ed[:-1] + ed[1:])
    P = np.cumsum(pr)
    M = np.cumsum(pr * c)
    mt = M[-1]
    i, j = np.meshgrid(np.arange(1, 63), np.arange(1, 63), indexing='ij')
    ok = j > i
    w0, w1, w2 = P[i], P[j] - P[i], 1 - P[j]
    ok &= (w0 > 0.06) & (w1 > 0.06) & (w2 > 0.06)
    m0 = M[i] / np.maximum(w0, 1e-6)
    m1 = (M[j] - M[i]) / np.maximum(w1, 1e-6)
    m2 = (mt - M[j]) / np.maximum(w2, 1e-6)
    sb = np.where(ok, w0 * (m0 - mt) ** 2 + w1 * (m1 - mt) ** 2 + w2 * (m2 - mt) ** 2, -1)
    a, b = np.unravel_index(np.argmax(sb), sb.shape)
    return float(ed[i[a, b] + 1]), float(ed[j[a, b] + 1])


def _rectilinear(b, a, l, amin):
    """Union of upright and lying rectangles that fit the mask: only vertical and
    horizontal edges, like a drawn city silhouette."""
    b = b.astype(np.uint8)
    r = cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (a, l))) | \
        cv2.morphologyEx(b, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (l, a)))
    r = cv2.morphologyEx(r, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (a + 2, a + 2)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(r, connectivity=4)
    keep = st[:, AREA] >= amin
    keep[0] = False
    r = keep[lab].astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - r, connectivity=4)
    hole = st[:, AREA] < amin
    hole[0] = False
    return (r | hole[lab]).astype(np.uint8)


def _load_grades():
    try:
        d = json.load(open(SMEAR_JSON))
        return [(int(x['start']), int(x['end']), int(x['grade'])) for x in d]
    except Exception:
        return list(GRADES_FALLBACK)


def _load_whip():
    """Ranges the smear notes call a whip: the cover streaks along the motion."""
    try:
        d = json.load(open(SMEAR_JSON))
        return [(int(x['start']), int(x['end'])) for x in d
                if int(x['grade']) < 3 and 'whip' in str(x.get('what', '')).lower()]
    except Exception:
        return []


def _load_setwash():
    """Ranges where only the set is smeared (figures lined): the set gets a few broad shadow shapes."""
    try:
        d = json.load(open(SMEAR_JSON))
        return [(int(x['start']), int(x['end'])) for x in d
                if int(x['grade']) < 3 and list(x.get('smeared') or []) == ['set']]
    except Exception:
        return []


LEVEL = {1: 0.0, 2: 0.5, 3: 1.0}
_DBG = None


class Shader:
    def __init__(self, **kw):
        self.p = dict(DEFAULTS)
        self.p.update(kw)
        p = self.p
        self.grades = _load_grades() + list(GRADE_EXTRA)
        self.setwash = _load_setwash()
        self.whipr = list(TRUE_WHIP)
        self.ssr = [(a, b, SS_RAMP, SS_RAMP) for a, b in self.setwash
                    if not any(a <= wb and wa <= b for wa, wb in TRUE_WHIP)] + list(SS_EXTRA)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.ssgrad = (p['SS_TOP'] + (p['SS_BOT'] - p['SS_TOP']) * yy[:, :1] / H).astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.47) / (H / 2)) ** 2) / np.sqrt(2) * 1.25
        self.vig = (1.0 - p['VIG'] * _smoothstep(p['VIG_R0'], p['VIG_R1'], r)).astype(np.float32)[..., None]
        self.ndramp = (1 - _smoothstep(0.0, p['ND_Y'], yy[:, :1] / H)).astype(np.float32)
        self.hu = ((xx + yy) / np.sqrt(2)).astype(np.float32)
        self.hv = ((xx - yy) / np.sqrt(2)).astype(np.float32)
        self._k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        self.cache = {}
        self._hcache = {}
        # fixed city strips (the same on every frame): widths 22..63 px at analysis size
        rs = np.random.default_rng(31)
        xs, x = [], 0
        while x < SW:
            w = int(rs.integers(22, 64))
            xs.append((x, min(SW, x + w)))
            x += w
        self._strips = xs
        self.skip3 = os.environ.get('MW_SKIP_GRADE3', '') == '1'

    def strength(self, idx):
        """Redraw strength 0..1 (grade 2 = 0.5, grade 3 = 1), eased over 2 frames
        outside each range edge. Taken at the drawing's first exposure, so holds match."""
        v = 0.0
        for a, b, gde in self.grades:
            lv = LEVEL.get(gde, 0.0)
            if lv <= v:
                continue
            if a <= idx <= b:
                v = lv
            elif a - 2 <= idx < a:
                v = max(v, lv * (1 - (a - idx) / 3.0))
            elif b < idx <= b + 2:
                v = max(v, lv * (1 - (idx - b) / 3.0))
        return v

    def setshade(self, did):
        """Set-shadow strength 0..1: 1 inside a set-only smear stretch, eased over SS_RAMP frames
        on both sides (the same shot keeps one look)."""
        v = 0.0
        for a, b, rb, ra in self.ssr:
            if a <= did <= b:
                return 1.0
            if a - rb <= did < a:
                v = max(v, (did - (a - rb - 1)) / (rb + 1.0))
            elif b < did <= b + ra:
                v = max(v, ((b + ra + 1) - did) / (ra + 1.0))
        return v

    def opts(self, idx):
        for a, b, o in SEVERE_OPTS:
            if a <= idx <= b:
                return o
        return {}

    def city(self, idx):
        for a, b in CITY:
            if a <= idx <= b:
                return 1.0
            if b < idx <= b + 2:
                return 1 - (idx - b) / 3.0
        return 0.0

    def _gcol(self, c, tone=1.0, keep_sat=0.0):
        p = self.p
        c = np.asarray(c, np.float32)
        c = c + (c.mean() - c) * p['DESAT'] * (1 - keep_sat)
        c = np.power(np.clip(c * p['GAIN'], 0, 1), p['GAMMA']) * np.array(p['COOL'], np.float32) * tone
        return np.clip(c, 0, 1).astype(np.float32)

    def mode(self, idx):
        sv = self.strength(idx)
        if sv > 0.5:
            return 'severe'
        if sv > 0:
            return 'firm'
        if _in(idx, DETAIL):
            return 'detail'
        return 'normal'

    # ---------------------------------------------------------------- analysis
    def analyse(self, rgb, mode='normal', opts=None):
        p = self.p
        small = cv2.resize(rgb, (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        L = _luma(small)
        Ls = cv2.GaussianBlur(L, (0, 0), p['L_SIGMA'])
        base = cv2.GaussianBlur(L, (0, 0), p['BASE_SIGMA'])
        hsv = cv2.cvtColor((small * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]

        mid = cv2.resize(rgb, (960, 540), interpolation=cv2.INTER_AREA)
        y = cv2.cvtColor(mid, cv2.COLOR_RGB2GRAY).astype(np.float32)
        gm = cv2.magnitude(cv2.Sobel(y, cv2.CV_32F, 1, 0), cv2.Sobel(y, cv2.CV_32F, 0, 1))
        g = cv2.GaussianBlur(gm, (0, 0), 6)
        lap = np.abs(cv2.Laplacian(y, cv2.CV_32F))
        tex = cv2.GaussianBlur(lap, (0, 0), 6)
        m = _smoothstep(3.0, 6.0, g) * (1 - _smoothstep(2.2, 4.0, tex)) * \
            _smoothstep(30, 50, y) * (1 - _smoothstep(190, 215, y))
        m = cv2.resize(m, (SW, SH), interpolation=cv2.INTER_AREA)
        gf = cv2.resize(cv2.dilate(gm / 8, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 9))),
                        (240, 135), interpolation=cv2.INTER_AREA)
        q = cv2.resize(y, (240, 135), interpolation=cv2.INTER_AREA)
        gc = cv2.magnitude(cv2.Sobel(q, cv2.CV_32F, 1, 0), cv2.Sobel(q, cv2.CV_32F, 0, 1)) / 32
        gc = cv2.dilate(gc, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
        ratio = (gf + 0.3) / (gc + 0.3)
        sm = _smoothstep(0.8, 1.6, gc) * (1 - _smoothstep(1.8, 2.6, ratio))
        sm = cv2.resize(sm, (SW, SH), interpolation=cv2.INTER_LINEAR)
        mush = np.clip(cv2.GaussianBlur(np.maximum(m, 0.8 * sm), (0, 0), 6) * 1.6, 0, 1)
        if mode == 'detail':
            mush = mush * 0.0
        bh = cv2.morphologyEx(y, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        lines = cv2.GaussianBlur(cv2.resize((bh > 35).astype(np.float32), (SW, SH), interpolation=cv2.INTER_AREA),
                                 (0, 0), 3.0)
        e = cv2.resize(cv2.GaussianBlur(gm, (0, 0), 1.5), (SW, SH), interpolation=cv2.INTER_AREA)
        edge = _smoothstep(20, 70, e)

        skin = _smoothstep(2, 6, hh) * (1 - _smoothstep(20, 26, hh)) * _smoothstep(45, 75, ss) * \
            (1 - _smoothstep(185, 225, ss)) * _smoothstep(80, 120, vv)
        skin0 = skin
        skin = cv2.GaussianBlur(skin, (0, 0), 3.0)
        sb = cv2.morphologyEx((skin > 0.35).astype(np.uint8), cv2.MORPH_CLOSE,
                              cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        n_, lab_, st_, _ = cv2.connectedComponentsWithStats(1 - sb, connectivity=4)
        hole_ = st_[:, AREA] < 700
        hole_[0] = False
        sb = sb | hole_[lab_].astype(np.uint8)
        # a big, bright, unlined warm mass is the sun's glow in the sky, not a face
        lnq = cv2.resize((bh > 35).astype(np.float32), (SW, SH), interpolation=cv2.INTER_AREA)
        ng_, lg_, sg_, _ = cv2.connectedComponentsWithStats(sb, connectivity=8)
        Ag_ = np.maximum(sg_[:, AREA], 1)
        gl_ = (np.bincount(lg_.ravel(), weights=L.ravel().astype(np.float64), minlength=ng_) / Ag_ > 0.60) & \
            (np.bincount(lg_.ravel(), weights=lnq.ravel().astype(np.float64), minlength=ng_) / Ag_ < 0.045) & \
            (sg_[:, AREA] > 3000)
        gl_[0] = False
        if gl_.any():
            gm_ = gl_[lg_]
            sb = sb & (~gm_).astype(np.uint8)
            skin = skin * (1 - cv2.GaussianBlur(gm_.astype(np.float32), (0, 0), 2.0))
            skin0 = skin0 * (1 - gm_)
        skin = np.maximum(skin, 0.9 * cv2.GaussianBlur(sb.astype(np.float32), (0, 0), 2.0))
        # eyes, brows, nostrils: the dark inside a closed face (they stay solid black)
        # (a big close-up eye is a hole in the skin larger than the small-hole fill above)
        ne_, le_, se_, _ = cv2.connectedComponentsWithStats((sb == 0).astype(np.uint8), connectivity=4)
        bt_ = np.zeros(ne_, bool)
        bt_[np.unique(np.concatenate([le_[0], le_[-1], le_[:, 0], le_[:, -1]]))] = True
        he_ = (se_[:, AREA] < 3000) & (~bt_)
        he_[0] = False
        sbe = (sb > 0) | he_[le_]
        eyes = cv2.GaussianBlur(cv2.dilate((sbe & (L < 0.16)).astype(np.uint8), self._k3).astype(np.float32),
                                (0, 0), 1.0)
        texs = cv2.resize(cv2.GaussianBlur(lap, (0, 0), 3), (SW, SH), interpolation=cv2.INTER_AREA)
        skyhue = np.maximum(_smoothstep(92, 100, hh) * (1 - _smoothstep(136, 142, hh)),
                            (1 - _smoothstep(60, 110, ss)) * _smoothstep(120, 160, vv))
        tmax = 6.0
        if mode in ('firm', 'severe'):     # textured cloud is still sky: no shadow shapes in it
            tmax = 6.0 + 7.0 * ((hh > 95) & (hh < 140) & (ss > 40) & (L > 0.35))
        cand = (skyhue > 0.5) & (texs < tmax) & (L > 0.28) & (skin < 0.5)
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, self._k3)
        if mode in ('firm', 'severe'):    # upside-down and tilted shots: sky can touch any border
            n_, lab_ = cv2.connectedComponents(cand.astype(np.uint8), connectivity=8)
            bd = np.unique(np.concatenate([lab_[:3].ravel(), lab_[-3:].ravel(), lab_[:, :3].ravel(), lab_[:, -3:].ravel()]))
            skyb = np.isin(lab_, bd[bd > 0])
        else:
            skyb = _top_connected(cand)
            # sky seen through a gap (between legs, under an arm) is sky too
            n_, lab_, st_, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=8)
            okg = st_[:, AREA] >= 300
            okg[0] = False
            if skyb.any() and okg.any():
                skyb = skyb | okg[lab_]
        sky = cv2.GaussianBlur(cv2.dilate(skyb.astype(np.float32), self._k3), (0, 0), 3.0)

        redh = np.maximum(1 - _smoothstep(4, 9, hh), _smoothstep(164, 170, hh))
        red = redh * _smoothstep(95, 140, ss) * _smoothstep(35, 70, vv)
        purple = _smoothstep(124, 132, hh) * (1 - _smoothstep(176, 180, hh)) * \
            np.maximum(_smoothstep(35, 60, ss) * (1 - _smoothstep(110, 150, vv)), _smoothstep(120, 160, ss))
        acc = np.clip(cv2.GaussianBlur(np.maximum(red, purple), (0, 0), 1.0) * 1.3, 0, 1)
        redb = np.clip(cv2.GaussianBlur(red, (0, 0), 3.0) * 1.5, 0, 1)

        wash = (opts or {}).get('setwash', 0)
        if wash:
            # smeared warm set (brick, earth, dusk city) is not skin: only lined skin stays lit
            skin = skin * (1 - _smoothstep(0.35, 0.7, mush))
        # shadow field: mush and the red jacket are cut from a broader light (big simple shapes)
        Lb = cv2.GaussianBlur(L, (0, 0), 6.0)
        # a big red plane (a wall, not the jacket): its texture is left alone, no shade cut in it
        nrw, lrw, strw, _ = cv2.connectedComponentsWithStats((redb > 0.5).astype(np.uint8), connectivity=8)
        okrw = strw[:, AREA] > 0.12 * SW * SH
        okrw[0] = False
        rwall = cv2.GaussianBlur(okrw[lrw].astype(np.float32), (0, 0), 3.0) if okrw.any() else np.zeros_like(L)
        big = np.maximum(mush, 0.9 * redb)
        Lm = Ls + (Lb - Ls) * big
        # tight skin for the push: a wide one left a lit halo round every figure
        skin_t = np.maximum(cv2.GaussianBlur(skin0, (0, 0), 1.0),
                            0.9 * cv2.GaussianBlur(sb.astype(np.float32), (0, 0), 1.0))
        s = p['A'] * (p['T_ABS'] - Lm) + p['B'] * (base - Lm) + p['MUSH_PULL'] * mush * (1 - 0.8 * skin_t) \
            - p['SKIN_PUSH'] * skin_t - p['SKY_PUSH'] * sky - 0.25 * redb - 1.2 * rwall
        # textured masses (grass, foliage): the shadow edge follows their broad light in big simple
        # curves, never lobes that drip along the blades
        tw = cv2.GaussianBlur(_smoothstep(6.0, 10.0, texs) * (1 - skin_t), (0, 0), 2.0)
        s = s + (cv2.GaussianBlur(s, (0, 0), 6.0) - s) * tw
        if wash:
            # smeared set: the shadow follows the broad light only, so it falls in a few big shapes
            # instead of round islands that trace the smear
            wset = cv2.GaussianBlur(np.clip(mush * 1.4, 0, 1) * (1 - skin) * (1 - redb), (0, 0), 2.0)
            s = s + (cv2.GaussianBlur(s, (0, 0), 9.0) - s) * wset
        cm = 4.0 if wash else 1.0
        if mode in ('firm', 'severe'):
            # blue sky (textured cloud included, any shape) never takes shadow shapes; the red
            # jacket stays lit with one shadow shape; fewer, bigger shapes overall
            skyish = _smoothstep(93, 99, hh) * (1 - _smoothstep(136, 142, hh)) * _smoothstep(25, 45, ss) * \
                _smoothstep(0.30, 0.38, L) * (1 - skin)
            skyish = cv2.GaussianBlur(skyish, (0, 0), 2.0)
            s = s - p['SKY_PUSH'] * skyish - 0.35 * redb
            s1 = _clean(s, p['T1'], p['AMIN1'] * 2.5 * cm, p['AMIN1'] * 2.5 * cm, bounded=True)
            s1 = _clean(s1, p['T2'], p['AMIN2'] * 2.5 * cm, p['AMIN2'] * 2.5 * cm, bounded=True)
        elif wash:
            s1 = _clean(s, p['T1'], p['AMIN1'] * cm, p['AMIN1'] * 2 * cm, bounded=True)
            s1 = _clean(s1, p['T2'], p['AMIN2'] * cm, p['AMIN2'] * 2 * cm, bounded=True)
        else:
            s1 = _clean(s, p['T1'], p['AMIN1'], p['AMIN1'] * 2.5, bounded=True)
            s1 = _clean(s1, p['T2'], p['AMIN2'], p['AMIN2'] * 2.5, bounded=True)
        s1 = cv2.GaussianBlur(s1, (0, 0), 0.8)
        ink = _clean(p['T_INK'] - Ls, 0.0, p['AMIN_INK'])
        ink = cv2.GaussianBlur(ink, (0, 0), 0.8)

        flat = cv2.bilateralFilter(small, 7, 0.12, 4)
        # figure colours (navy / denim, red, skin) never take the ruled hatch
        navy = _smoothstep(98, 104, hh) * (1 - _smoothstep(150, 158, hh)) * _smoothstep(45, 70, ss) * \
            (1 - _smoothstep(150, 190, vv))
        # dark coloured cloth (navy, plum, maroon trousers) takes no ruled hatch either
        cloth = (1 - _smoothstep(85, 125, vv)) * _smoothstep(35, 60, ss)
        figc = cv2.GaussianBlur(np.maximum(np.maximum(np.maximum(navy, red), skin), cloth), (0, 0), 2.0)
        F = dict(s=s1, ink=ink, mush=mush, edge=edge, acc=acc, flat=flat, sky=sky, skin=skin, figc=figc,
                 eyes=eyes, rwall=rwall)
        if CLEAN:
            soft = None
            # where the source has a crisp edge, the shadow is cut hard (a drawn terminator);
            # where the edges are soft (smear, haze), it is a smooth tonal shade, never a blob
            def _gmc(sg):
                b_ = cv2.GaussianBlur(y, (0, 0), sg)
                return cv2.magnitude(cv2.Sobel(b_, cv2.CV_32F, 1, 0), cv2.Sobel(b_, cv2.CV_32F, 0, 1)) / 8
            g1c = _gmc(1.0)
            g4c = _gmc(4.0)
            cr = _smoothstep(1.5, 2.4, (g1c + 0.5) / (g4c + 0.5)) * _smoothstep(1.0, 3.0, g1c)
            cr = cv2.dilate(cr, np.ones((5, 5), np.uint8))
            cr = cv2.resize(cr, (SW, SH), interpolation=cv2.INTER_AREA)
            # ...and only where the light itself steps there (a terminator), not on a slow ramp
            gyl, gxl = np.gradient(Ls)
            ct = _smoothstep(p['TERM_G0'], p['TERM_G1'], np.sqrt(gxl * gxl + gyl * gyl))
            F_crisp = np.clip(cv2.GaussianBlur(cv2.dilate(cr * ct, np.ones((3, 3), np.uint8)), (0, 0), 1.5) * 1.5, 0, 1)
        elif mode != 'severe' and mode != 'detail':
            # smear = edges that are soft: fine-scale gradient no stronger than the coarse one
            def _gm(sg):
                b_ = cv2.GaussianBlur(y, (0, 0), sg)
                return cv2.magnitude(cv2.Sobel(b_, cv2.CV_32F, 1, 0), cv2.Sobel(b_, cv2.CV_32F, 0, 1)) / 8
            g1 = cv2.dilate(_gm(1.0), np.ones((7, 7), np.uint8))
            g4 = _gm(4.0)
            se = np.clip((2.6 - (g1 + 0.5) / (g4 + 0.5)) / 1.1, 0, 1)
            we = np.clip((g4 - 1.5) / 2.0, 0, 1)
            a_ = cv2.GaussianBlur(cv2.resize(we * se, (240, 135), interpolation=cv2.INTER_AREA), (0, 0), 6)
            b_ = cv2.GaussianBlur(cv2.resize(we, (240, 135), interpolation=cv2.INTER_AREA), (0, 0), 6)
            soft = cv2.resize(a_ / (b_ + 1e-3) * _smoothstep(0.02, 0.06, b_), (SW, SH), interpolation=cv2.INTER_LINEAR)
            F['soft'] = soft
            F['cov'] = self._analyse_cover(small, L, mid, y, bh, mush, skin, sky, red, texs, soft, lines, mode, navy,
                                           opts or {})
        else:
            soft = None
        if CLEAN:
            F['crisp'] = F_crisp
        if F.get('cov') is None and not CLEAN:
            ssd = self._analyse_ss(small, L, mid, y, bh, skin, sky, texs, soft, lines, mode, opts or {})
            if ssd is not None:
                F['ss'] = ssd
        if mode != 'severe' and not (opts or {}).get('whip') and not FORM_OFF:
            fm_ = self._analyse_form(L, bh, sky, skin, texs, figc, y)
            if fm_ is not None:
                F['form'] = fm_
                F['ln960'] = (bh > 35).astype(np.uint8)
        if not CLEAN and (mush.max() > 0.4 or mode in ('firm', 'severe')):
            # in the mush the set is cut as straight-edged flat shapes, not round blobs
            F['poly1'] = _trace((s1 > p['T1']).astype(np.uint8), 2.4, it=1, snap=True)
            F['poly2'] = _trace((s1 > p['T2']).astype(np.uint8), 2.4, it=1, snap=True)
        if not CLEAN and (mode == 'severe' or (opts and opts.get('city'))):
            F['fig'] = self._figure(mid, y, bh, opts or {})
        if mode == 'severe' and not CLEAN:
            F['flatdraw'] = self._analyse_flat(small, L, hh, ss, vv, skin, skyb, lines, rgb, opts or {})
        if opts and opts.get('city'):
            F['city'] = self._analyse_city(small, L, rgb, float(opts['city']), F['fig'])
        return {k: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype != np.uint8 else v)
                for k, v in F.items()}

    def _analyse_cover(self, small, L, mid, y, bh, mush, skin, sky, red, texs, soft, lines, mode, navy, opts):
        """Drawn cover over smear. The smeared parts (and, in set-only smear stretches, the whole
        set behind the masked characters) are repainted opaque: 2-3 flat cel tones cut from the
        frame's broad light (heavy low-res median), each shape one flat colour, the few strong
        straight structural edges inked; on a whip the tones streak along the motion with ruled
        speed lines. Grass and tree masses become flat silhouettes with a cut edge."""
        wash = bool(opts.get('setwash'))
        if not (wash and opts.get('whip')):
            return None                     # round 7: the flat repaint is kept for the true whips only
        kop = 1.0
        u8 = (np.clip(small, 0, 1) * 255).astype(np.uint8)
        k7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        # skin and the red jacket are protected where they are drawn (crisp), not where a warm
        # set (brick, earth, a dusk city) merely has their colour
        # skin is a face or a hand where it is crisp (not grass, earth or a soft tree mass); hair is
        # the crisp dark next to it
        crisp = soft < 0.15
        skin_d = cv2.dilate(((skin > 0.3) & (texs < 6.5) & crisp).astype(np.uint8), k7)
        hair = cv2.dilate(skin_d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))) & \
            (L < 0.22).astype(np.uint8) & crisp.astype(np.uint8)
        skin_d = np.maximum(skin_d, cv2.dilate(hair, k7))
        red_d = cv2.dilate((red > 0.35).astype(np.uint8), k7)
        navy_d = cv2.dilate(((navy > 0.4) & crisp).astype(np.uint8), k7)       # drawn trousers
        prot = np.maximum(np.maximum(skin_d, red_d), navy_d).astype(np.float32)
        # skies take no cel cut at all, only the grade
        skyh = cv2.dilate((sky > 0.5).astype(np.uint8), k7).astype(np.float32)
        if wash or opts.get('whip'):
            # set-only smear stretches: "sky" found in a smeared set (an aerial pan) is only the
            # smooth part; the smeared rest is set and is repainted
            skyh = ((sky > 0.5) & (soft < 0.18)).astype(np.float32)
        # whip: one strong orientation over the whole frame
        q = cv2.resize(L, (240, 135), interpolation=cv2.INTER_AREA)
        gx = cv2.Sobel(q, cv2.CV_32F, 1, 0)
        gy = cv2.Sobel(q, cv2.CV_32F, 0, 1)
        wq = 1 - cv2.resize(skyh, (240, 135), interpolation=cv2.INTER_AREA)
        jxx, jyy, jxy = float((gx * gx * wq).sum()), float((gy * gy * wq).sum()), float((gx * gy * wq).sum())
        coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-6)
        th = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2          # along the streaks
        # in a set-only stretch the whip is the smear map's call (no speed lines popping per frame)
        whip = bool(opts.get('whip')) if wash else bool((coh > 0.6 and skyh.mean() < 0.6) or opts.get('whip'))
        fig = None
        mass = np.zeros_like(L)
        if wash:
            # a drawn face or hand (crisp, untextured skin) is a character even if the figure finder
            # misses it (a small figure far below)
            prot = cv2.dilate(((skin > 0.3) & (texs < 6.5) & (soft < 0.12)).astype(np.uint8), k7)
            n_, l_, st_, _ = cv2.connectedComponentsWithStats(prot, connectivity=8)
            okp = st_[:, AREA] >= 40
            okp[0] = False
            prot = okp[l_].astype(np.float32)
            fo = dict(opts)
            fo.pop('setwash', None)
            fo['maxfig'] = 0.06             # a red or navy mass bigger than this is set, not a figure
            fg = self._figure(mid, y, bh, fo)
            if fg is not None:
                fig = (cv2.resize(fg['M'].astype(np.float32), (SW, SH), interpolation=cv2.INTER_AREA) > 0.2)
                n, lab, st, _ = cv2.connectedComponentsWithStats(fig.astype(np.uint8), connectivity=8)
                lin = np.bincount(lab.ravel(), weights=lines.ravel().astype(np.float64), minlength=n) / \
                    np.maximum(st[:, AREA], 1)
                ok = lin > 0.022                    # a figure is drawn; a smeared ledge is not
                ok[0] = False
                fig = cv2.dilate(ok[lab].astype(np.uint8), self._k3).astype(np.float32)   # tight: no halo
                prot = np.maximum(prot, fig)
            cf = (1 - skyh) * (1 - prot)
        elif whip:
            cf = (1 - skyh)
        else:
            # only a frame with real smear in it gets cover (clean frames keep their drawing)
            nsk = skyh < 0.5
            score = float(np.percentile(soft[nsk], 90)) if nsk.sum() > 500 else 0.0
            if score < 0.19:
                return None
            # the more smeared the frame, the further the cover reaches into its softer parts
            lo_ = float(np.clip(0.12 - 0.5 * (score - 0.20), 0.06, 0.12))
            cm_ = _smoothstep(lo_, lo_ + 0.08, soft)
            # texture masses (grass, a tree crown): one flat silhouette each; never next to skin (hair)
            ms = cv2.GaussianBlur((_smoothstep(6.0, 10.0, texs) * (L > 0.07)).astype(np.float32), (0, 0), 3.0)
            mb_ = ((ms > 0.5) & (skyh < 0.5)).astype(np.uint8)
            n, lab, st, _ = cv2.connectedComponentsWithStats(mb_, connectivity=8)
            if n > 1:
                near = cv2.dilate(np.maximum(skin_d, red_d), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
                touch = np.bincount(lab.ravel(), weights=near.ravel().astype(np.float64), minlength=n)
                lm_ = np.bincount(lab.ravel(), weights=L.ravel().astype(np.float64), minlength=n) / \
                    np.maximum(st[:, AREA], 1)
                ok = (st[:, AREA] >= 1500) & ((touch < 25) | (lm_ > 0.22))       # hair stays drawn
                ok[0] = False
                mass = ok[lab].astype(np.float32)
            else:
                mass = np.zeros_like(L)
            cf = np.maximum(cm_, mass) * (1 - skyh) * (1 - prot)
            kop = float(_smoothstep(0.19, 0.21, score))       # cover is opaque or absent
        cb = _bin_clean(cf > 0.5, 1500 if wash else 700, 900, r=2)
        if int(cb.sum()) < 1500:
            return None
        cfield = cv2.GaussianBlur(cb.astype(np.float32), (0, 0), 1.2) - 0.5
        # broad light: heavy low-res median (set stretches, whips) or a double median
        if wash or whip:
            lo = cv2.medianBlur(cv2.resize(u8, (120, 68), interpolation=cv2.INTER_AREA), 5)
            C = cv2.resize(lo, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        else:
            C = cv2.medianBlur(cv2.medianBlur(u8, 5), 5).astype(np.float32) / 255
        if whip:
            # long streaks: the tones smear out along the motion, as in a drawn pan
            kl = _line_kernel(71, th)
            C = cv2.filter2D(cv2.filter2D(C, -1, kl, borderType=cv2.BORDER_REFLECT), -1, kl,
                             borderType=cv2.BORDER_REFLECT)
        Lc = cv2.GaussianBlur(_luma(C), (0, 0), 2.5 if (wash or whip) else 1.2)
        vals = Lc[cb > 0]
        t_lo, t_hi = _otsu3(np.clip(vals, 0, 1))
        amin = 1500 if (wash or whip) else 450
        fa = _clean(t_hi - Lc, 0.0, amin, amin, bounded=True)
        fb = _clean(t_lo - Lc, 0.0, amin, amin, bounded=True)
        fb = np.minimum(fb, fa + 0.02)
        fa = cv2.GaussianBlur(fa, (0, 0), 0.8)
        fb = cv2.GaussianBlur(fb, (0, 0), 0.8)
        cls = (fa > 0).astype(np.uint8) + (fb > 0).astype(np.uint8)
        cbd = cv2.dilate(cb, k7)
        p = self.p
        if not (wash or whip):
            # spot cover: each shape takes the flat mean of the finished picture under it (taken at
            # render time), split by hue as well as by light, so a tone never differs from its place
            lab3 = cv2.cvtColor(cv2.medianBlur(u8, 5), cv2.COLOR_RGB2LAB)
            ab = lab3[..., 1:3].astype(np.float32)
            pts = ab[cbd > 0]
            K = 3 if len(pts) > 3000 else 1
            hcl = np.zeros((SH, SW), np.int32)
            if K > 1:
                cv2.setRNGSeed(7)
                _, _, ctr = cv2.kmeans(pts, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0),
                                       1, cv2.KMEANS_PP_CENTERS)
                d = ((ab[..., None, :] - ctr[None, None]) ** 2).sum(-1)
                oh = np.stack([cv2.GaussianBlur((d.argmin(-1) == j).astype(np.float32), (0, 0), 2.0)
                               for j in range(K)], -1)
                hcl = oh.argmax(-1).astype(np.int32)
            seg = np.zeros((SH, SW), np.int32)
            nid = 1
            for k in range(3):
                for h in range(K):
                    n_, l_ = cv2.connectedComponents(((cls == k) & (hcl == h) & (cbd > 0)).astype(np.uint8),
                                                     connectivity=8)
                    if n_ > 1:
                        seg[l_ > 0] = l_[l_ > 0] + nid - 1
                        nid += n_ - 1
            near = [_nearest_ids(np.where(cls == k, seg, 0)) for k in range(3)]
            fm, nearm = None, None
            if mass.any():
                mb2 = _bin_clean((mass > 0.5) & (cb > 0), 700, 900, r=2)
                if int(mb2.sum()) > 700:
                    n_, l_ = cv2.connectedComponents(mb2, connectivity=8)
                    seg[l_ > 0] = l_[l_ > 0] + nid - 1
                    mids = np.where(l_ > 0, l_ + nid - 1, 0).astype(np.int32)
                    nid += n_ - 1
                    nearm = _nearest_ids(mids)
                    fm = (cv2.GaussianBlur(mb2.astype(np.float32), (0, 0), 1.2) - 0.5).astype(np.float32)
            seg_d = dict(seg=seg, nseg=nid, near=near, fm=fm, nearm=nearm)
        else:
            seg_d = None
        cols = []
        meanc = small[cb > 0].mean(0)
        for k in range(3):
            rf = _region_fill((cls == k) & (cbd > 0), small)
            if rf is None:
                rf = np.empty_like(small)
                rf[:] = meanc * (1.0, 0.75, 0.55)[k]
            cols.append(rf)
        lines_ = []
        if not whip:
            yy = cv2.medianBlur(cv2.cvtColor(mid, cv2.COLOR_RGB2GRAY), 5)
            ed = cv2.Canny(yy, 40, 110)
            ls = cv2.HoughLinesP(ed, 1, np.pi / 180, 50, minLineLength=(110 if wash else 170), maxLineGap=6)
            if ls is not None:
                ls = ls.reshape(-1, 4).astype(np.float32)
                ln = np.hypot(ls[:, 2] - ls[:, 0], ls[:, 3] - ls[:, 1])
                seen = []
                # a structural line is inked only where it runs along an edge of the drawn tones
                # (never floating across a flat tone)
                bdm = cv2.dilate(cv2.morphologyEx(cls, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)),
                                 np.ones((5, 5), np.uint8)) > 0
                tt = np.linspace(0.05, 0.95, 24)
                for i in np.argsort(-ln):
                    x1, y1, x2, y2 = ls[i]
                    mx, my = int((x1 + x2) / 4), int((y1 + y2) / 4)
                    if not (0 <= mx < SW and 0 <= my < SH) or cb[my, mx] == 0:
                        continue
                    a = np.arctan2(y2 - y1, x2 - x1) % np.pi
                    rho = (x1 * np.sin(a) - y1 * np.cos(a))
                    if any(abs(a - a0) < 0.07 and abs(rho - r0) < 12 for a0, r0 in seen):
                        continue
                    px = np.clip(((x1 + (x2 - x1) * tt) / 2).astype(int), 0, SW - 1)
                    py = np.clip(((y1 + (y2 - y1) * tt) / 2).astype(int), 0, SH - 1)
                    if bdm[py, px].mean() < 0.6:
                        continue
                    seen.append((a, rho))
                    lines_.append((x1 * 2, y1 * 2, x2 * 2, y2 * 2))
                    if len(lines_) >= (8 if wash else 4):
                        break
        return dict(cf=cfield.astype(np.float32), fa=fa.astype(np.float32), fb=fb.astype(np.float32),
                    cols=cols, lines=lines_, whip=whip, th=float(th), cb=cb, coh=float(coh), kop=kop, spot=seg_d)

    def _analyse_ss(self, small, L, mid, y, bh, skin, sky, texs, soft, lines, mode, opts):
        """Set-only smear: which pixels are set (characters masked out first) and the few strong,
        straight structural edges actually in the source. No segmentation of the set itself, so
        nothing can jump from frame to frame: the set's treatment is a function of its pixels."""
        p = self.p
        ks = float(opts.get('ss', 0.0))
        if ks <= 0.01:
            return None
        sft = soft if soft is not None else np.zeros_like(L)
        # what stays out of the shadow is decided per pixel by its own colour (the jacket's and the
        # tram's saturated red), never by a segmentation that could change shape between frames
        hsv = cv2.cvtColor(mid, cv2.COLOR_RGB2HSV).astype(np.float32)
        h_, s_, v_ = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        rh = np.maximum(1 - _smoothstep(6, 11, h_), _smoothstep(165, 170, h_))
        rw = rh * _smoothstep(p['SS_RS0'], p['SS_RS1'], s_) * _smoothstep(100, 135, v_)
        prot = cv2.resize(rw, (SW, SH), interpolation=cv2.INTER_AREA)
        figm = cv2.GaussianBlur(prot.astype(np.float32), (0, 0), 0.5)
        # structural edges: sharp, long contours actually in the source (road edge, car bodies,
        # roof and building tops); each fades in with its length and sharpness, no ranking,
        # so an edge does not pop in or out between frames
        yy = cv2.medianBlur(cv2.cvtColor(mid, cv2.COLOR_RGB2GRAY), 5)
        ed = cv2.Canny(yy, 70, 160)
        b1 = cv2.GaussianBlur(y, (0, 0), 1.0)
        g1 = cv2.magnitude(cv2.Sobel(b1, cv2.CV_32F, 1, 0), cv2.Sobel(b1, cv2.CV_32F, 0, 1)) / 8
        ne, le, ste, _ = cv2.connectedComponentsWithStats(ed, connectivity=8)
        cnt = ste[:, AREA].astype(np.float64)
        gm_ = np.bincount(le.ravel(), weights=g1.ravel().astype(np.float64), minlength=ne) / np.maximum(cnt, 1)
        al = np.clip((cnt - p['SS_LMIN']) / p['SS_LMIN'], 0, 1) * _smoothstep(p['SS_G0'], p['SS_G1'], gm_)
        al[0] = 0.0
        fl = cv2.resize(figm, (960, 540), interpolation=cv2.INTER_LINEAR)
        lmap = (al[le] * (fl < 0.3)).astype(np.float32)
        return dict(ks=ks, fig=figm.astype(np.float32), lmap=lmap)

    def _charmask(self, mid, bh, sft):
        """The characters on a set-only smear frame, at 480: the jacket red, navy/denim and oil
        anchors with the skin, hair-dark and small white bits that touch them; nothing grows
        into the set (a pale roof, a warm wall). Lined, not smeared."""
        hsv = cv2.cvtColor(mid, cv2.COLOR_RGB2HSV)
        h, s_, v = [hsv[..., c].astype(np.int16) for c in range(3)]
        red = ((h >= 168) | (h <= 8)) & (s_ > 110) & (v > 70)
        blue = (h >= 100) & (h <= 158) & (s_ > 55) & (s_ < 150) & (v > 30) & (v < 150)
        oil = (h >= 122) & (h <= 179) & (s_ > 90) & (s_ < 150) & (v > 25) & (v < 120)
        skin = (h >= 3) & (h <= 24) & (s_ > 60) & (s_ < 225) & (v > 55)
        dark = v < 60
        white = (v > 150) & (s_ < 90)
        A = cv2.morphologyEx((red | blue | oil).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(A, connectivity=8)
        ln = (bh > 35).astype(np.float64)
        lin = np.bincount(lab.ravel(), weights=cv2.dilate(ln, np.ones((5, 5), np.uint8)).ravel(), minlength=n) / \
            np.maximum(st[:, AREA], 1)
        sf = cv2.resize(sft, (960, 540), interpolation=cv2.INTER_LINEAR).ravel().astype(np.float64)
        smr = np.bincount(lab.ravel(), weights=sf, minlength=n) / np.maximum(st[:, AREA], 1)
        ok = (st[:, AREA] >= 60) & (st[:, AREA] < 0.08 * A.size) & (lin > 0.08) & (smr < 0.35)
        ok[0] = False
        A = ok[lab].astype(np.uint8)
        if not A.any():
            return np.zeros((SH, SW), np.uint8)
        G = A.copy()
        for c_, it, amax in ((skin, 10, 0.04), (dark, 4, 0.02), (white, 3, 0.004)):
            m_ = c_.astype(np.uint8)
            nc, lc, stc, _ = cv2.connectedComponentsWithStats(m_, connectivity=8)
            small = (stc[:, AREA] < amax * A.size)
            small[0] = False
            m_ = small[lc].astype(np.uint8)
            g_ = A.copy()
            for _i in range(it):
                g_ = cv2.dilate(g_, np.ones((3, 3), np.uint8)) & (m_ | A)
            G = G | g_
        G = cv2.morphologyEx(G, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        nh, lh, sth, _ = cv2.connectedComponentsWithStats(1 - G, connectivity=4)
        hole = sth[:, AREA] < 150
        hole[0] = False
        G = G | hole[lh].astype(np.uint8)
        return (cv2.resize(G.astype(np.float32), (SW, SH), interpolation=cv2.INTER_AREA) > 0.5).astype(np.uint8)

    def _analyse_form(self, L, bh, sky, skin, texs, figc, y=None):
        """Drawn form shadow on the figures, from one light direction for the shot:
        - each region closed by the line art takes a hard-edged shadow band on its side away from
          the light, as deep as a share of its own width along the light (wider where the source
          is darker), so it runs down the shadow side of an arm, a torso, a finger, a cheek;
        - under an occluding shape (hair, brow, jaw, a sleeve) the region takes a cast band whose
          edge is that shape's edge pushed along the light.
        An open crease does not cut a region (line pixels belong to the nearest region)."""
        p = self.p
        ln = cv2.resize((bh > 35).astype(np.float32), (SW, SH), interpolation=cv2.INTER_AREA) > 0.2
        skyb = sky >= 0.5
        free = ((~ln) & (~skyb)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(free, connectivity=4)
        A = st[:, AREA].astype(np.float64)
        li = lab.ravel()
        bc = lambda w: np.bincount(li, weights=w, minlength=n)
        S1 = np.maximum(A, 1)
        tx = bc(texs.ravel().astype(np.float64)) / S1
        skm = bc(skin.ravel().astype(np.float64)) / S1
        fgm = bc(figc.ravel().astype(np.float64)) / S1
        Lv = cv2.GaussianBlur(L, (0, 0), 1.2)
        m = bc(Lv.ravel().astype(np.float64)) / S1
        skym = bc(sky.ravel().astype(np.float64)) / S1       # slivers of sky margin round a figure
        # a drawn shape is closed by ink along most of its outline (a glowing sky is not)
        lnf = ln.astype(np.float64)
        tb = np.zeros(n)
        lbn = np.zeros(n)
        for a_, b_, la_, lb_ in ((lab[:, :-1], lab[:, 1:], lnf[:, :-1], lnf[:, 1:]),
                                 (lab[:-1], lab[1:], lnf[:-1], lnf[1:])):
            d_ = a_ != b_
            for r_, q_ in ((a_, lb_), (b_, la_)):
                rr_ = r_[d_]
                tb += np.bincount(rr_, minlength=n)
                lbn += np.bincount(rr_, weights=q_[d_], minlength=n)
        closed = lbn / np.maximum(tb, 1)
        ok = (A >= 60) & (A <= np.where(skm > 0.45, 0.9, 0.35) * SW * SH) & (tx < p['FORM_TX']) & (skym < 0.3) & \
            (closed >= p['FORM_CLOSED']) & \
            (np.maximum(skm, fgm) > 0.45) & (m > np.where(skm > 0.45, 0.20, 0.28))
        ok[0] = False
        if not ok.any():
            return None
        # the shot's light: luminance falls along it across the lit figure regions
        if not hasattr(self, '_fxy'):
            yy_, xx_ = np.mgrid[0:SH, 0:SW].astype(np.float64)
            self._fxy = (xx_.ravel() / 100.0, yy_.ravel() / 100.0)
        X, Y = self._fxy
        wv = ok[lab].ravel().astype(np.float64)
        Sw = bc(wv) + 1e-6
        mx, my = bc(wv * X) / Sw, bc(wv * Y) / Sw
        dx, dy = X - mx[li], Y - my[li]
        Sxx, Sxy, Syy = bc(wv * dx * dx), bc(wv * dx * dy), bc(wv * dy * dy)
        Lf = Lv.ravel().astype(np.float64)
        SxL, SyL = bc(wv * dx * Lf), bc(wv * dy * Lf)
        det = Sxx * Syy - Sxy ** 2 + 1e-9
        gb = (Syy * SxL - Sxy * SyL) / det
        gc = (Sxx * SyL - Sxy * SxL) / det
        ext = np.sqrt((Sxx + Syy) / Sw)
        wr = np.where(ok, A * ext, 0.0)
        vx = -float((wr * gb / np.maximum(m, 0.08)).sum() / max(wr.sum(), 1e-6))
        vy = -float((wr * gc / np.maximum(m, 0.08)).sum() / max(wr.sum(), 1e-6))
        dv = np.array(p['FORM_LIGHT'], np.float64)
        v = dv / np.linalg.norm(dv) + p['FORM_EST'] * np.array([vx, vy])
        v = v / max(np.linalg.norm(v), 1e-6)
        # ids everywhere: sky has its own id, line pixels take the nearest region's id
        ids = lab.astype(np.int32).copy()
        ids[skyb & (~ln)] = n
        # white lettering and pin highlights are seen through (they close no shape)
        ids[cv2.dilate((L > 0.80).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0] = 0
        full = _nearest_ids(ids)
        if full is None:
            return None
        # a long contour (arm against chest, jaw over neck) is a boundary even where it is open;
        # a short crease is not
        lb = (bh > 35).astype(np.uint8)
        if y is not None:
            # the burned-in subtitle's dark glow is no contour
            y0, y1, x0, x1 = [v // 2 for v in subs.BOX]
            tx_ = np.zeros_like(lb)
            tx_[y0:y1, x0:x1] = (y[y0:y1, x0:x1] > 200)
            lb[cv2.dilate(tx_, np.ones((11, 11), np.uint8)) > 0] = 0
        nl, ll, stl, _ = cv2.connectedComponentsWithStats(lb, connectivity=8)
        dia = np.hypot(stl[:, cv2.CC_STAT_WIDTH], stl[:, cv2.CC_STAT_HEIGHT])
        lng = (dia >= p['FORM_LLEN']) & (stl[:, AREA] / np.maximum(dia, 1) >= p['FORM_LTH'])
        lng[0] = False
        if lng.any():
            bar = cv2.resize(lng[ll].astype(np.float32), (SW, SH), interpolation=cv2.INTER_AREA) > 0.2
            full = np.where(bar, n + 1, full).astype(np.int32)
        # turn the picture so the light travels straight down, then measure runs down each column
        D = int(np.ceil(np.hypot(SW, SH))) + 2
        ang = float(np.degrees(np.arctan2(v[0], v[1])))
        for a_ in (-ang, ang, 180 - ang, 180 + ang):
            M = cv2.getRotationMatrix2D((SW / 2.0, SH / 2.0), a_, 1.0)
            r_ = M[:, :2] @ v
            if abs(r_[0]) < 0.02 and r_[1] > 0:
                break
        M[0, 2] += D / 2.0 - SW / 2.0
        M[1, 2] += D / 2.0 - SH / 2.0
        R = cv2.warpAffine(full.astype(np.float32), M, (D, D), flags=cv2.INTER_NEAREST,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=-1.0)
        Lr = cv2.warpAffine(Lv, M, (D, D), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        Ri = R.astype(np.int32)
        idx = np.arange(D, dtype=np.int32)[:, None]
        chg = np.ones(R.shape, bool)
        chg[1:] = Ri[1:] != Ri[:-1]
        st_ = np.maximum.accumulate(np.where(chg, idx, 0), axis=0)
        chg2 = np.ones(R.shape, bool)
        chg2[:-1] = Ri[:-1] != Ri[1:]
        en_ = np.minimum.accumulate(np.where(chg2, idx, D - 1)[::-1], axis=0)[::-1]
        d_up = (idx - st_).astype(np.float32)
        d_dn = (en_ - idx).astype(np.float32)
        chord = d_up + d_dn + 1
        above = np.where(st_ > 0, np.take_along_axis(Ri, np.maximum(st_ - 1, 0), axis=0), -1)
        # across a contour line, the occluder is what lies beyond it
        ab2 = np.where(st_ > 3, np.take_along_axis(Ri, np.maximum(st_ - 4, 0), axis=0), -1)
        above = np.where(above == n + 1, ab2, above)
        below = np.where(en_ < D - 1, np.take_along_axis(Ri, np.minimum(en_ + 1, D - 1), axis=0), -1)
        okx = np.zeros(n + 2, bool)
        okx[:n] = ok
        solid = np.zeros(n + 2, bool)
        solid[:n] = ((np.maximum(skm, fgm) > 0.35) | (m < 0.22)) & (skym < 0.3)
        solid[0] = False
        mm = np.ones(n + 2, np.float32)
        mm[:n] = np.maximum(m, 0.08)
        own = np.where(Ri >= 0, Ri, n + 1)       # n + 1: outside the picture, or a contour line
        oko = okx[own]
        rel = (mm[own] - Lr) / mm[own]
        frac = p['FORM_FRAC'] + p['FORM_LK'] * np.clip(rel, -0.3, 0.4)
        f_form = np.where(oko & (below >= 0) & (chord >= 12),
                          np.minimum(frac * chord, p['FORM_MAXW']) - d_dn, -4.0)
        cw = np.minimum(p['CAST_W'], p['CAST_FR'] * chord)
        abv = np.where(above >= 0, above, n + 1)
        f_cast = np.where(oko & (above >= 0) & solid[abv] & (chord >= 12) & (p['CAST_ON'] > 0), cw - d_up, -4.0)
        fr = np.maximum(f_form, f_cast).astype(np.float32)
        # the run lengths jump from column to column on a ragged outline: smooth across the light
        # (inside each region only), so the shadow edge is one clean stroke
        wo = oko.astype(np.float32)
        fr = cv2.GaussianBlur(fr * wo, (0, 0), sigmaX=2.5, sigmaY=0.6) / \
            np.maximum(cv2.GaussianBlur(wo, (0, 0), sigmaX=2.5, sigmaY=0.6), 1e-3)
        fr = np.where(oko, fr, -4.0).astype(np.float32) * 0.25
        if _DBG is not None:
            _DBG.update(ok=ok, v=v, n=n, A=A, tx=tx, skm=skm, fgm=fgm, m=m, R=R, fr=fr, full=full)
        Mi = cv2.invertAffineTransform(M)
        f_ = cv2.warpAffine(fr, Mi, (SW, SH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                            borderValue=-1.0)
        okf = okx[np.where(full >= 0, full, n + 1)]
        # and wherever the source itself is clearly darker than its region, cut hard
        wq = okf.astype(np.float32)
        Ls_ = cv2.GaussianBlur(Lv * wq, (0, 0), 2.0) / np.maximum(cv2.GaussianBlur(wq, (0, 0), 2.0), 1e-3)
        mf_ = mm[np.where(full >= 0, full, n + 1)]
        f_dark = ((mf_ - Ls_) / mf_ - p['FORM_DT']) * p['FORM_DK']
        if p['FORM_DK'] > 0:
            f_ = np.maximum(f_, f_dark)
        f_ = np.where(okf, f_, -1.0).astype(np.float32)
        f_ = _clean(f_, 0.0, p['FORM_AMIN'], p['FORM_AMIN'], bounded=True)
        # the band runs right up to its ink line: the analysis-size line pixels are wider than
        # the drawn line, so the band is carried over them (the line stays on top)
        for _ in range(2):
            d_ = cv2.dilate(f_, np.ones((3, 3), np.uint8))
            f_ = np.where(ln & (f_ <= 0) & (d_ > 0), d_, f_).astype(np.float32)
        return cv2.GaussianBlur(f_, (0, 0), 0.7).astype(np.float32)

    def _analyse_flat(self, small, L, hh, ss, vv, skin, skyb, lines, rgb, opts):
        """Value classes of a smeared frame, traced into simplified polygons.
        Figures (oil, navy / denim, the darkest darks) become ink; Lucy's red a flat red;
        the set a few flat shapes in three values; the sky stays smooth."""
        p = self.p
        Ld = cv2.GaussianBlur(L, (0, 0), 1.5)
        sky = skyb | ((hh > 96) & (hh < 140) & (ss > 60) & (vv > 120) &
                      (cv2.GaussianBlur(L, (0, 0), 4) > 0.30))
        sky = _bin_clean(sky, 300, 150, r=2)
        # real line drawing (a face with its lines) is kept: dense crisp dark lines
        drawn = (lines > 0.16) & (sky == 0)
        drawn = _bin_clean(drawn, 30, 200, r=1)
        n, lab, st, _ = cv2.connectedComponentsWithStats(drawn, connectivity=8)
        ok = (st[:, AREA] <= 2500)
        ok[0] = False
        drawn = ok[lab].astype(np.uint8)
        drawn = cv2.dilate(drawn, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        if opts.get('redtight'):
            red = (((hh >= 168) | (hh <= 1)) & (ss > 150) & (vv > 90)) & (sky == 0)
        elif opts.get('redwide'):
            red = (((hh >= 164) | (hh <= 6)) & (ss > 90) & (vv > 30)) & (sky == 0)
        else:
            red = (((hh >= 166) | (hh <= 3)) & (ss > 125) & (vv > 55)) & (sky == 0)
        red = _bin_clean(red, 60, 40, r=2)
        # light: the sky and the brightest of the set (windows, lit walls)
        skin = (hh >= 3) & (hh <= 22) & (ss > 50) & (ss < 200) & (vv > 80) & (red == 0) & (sky == 0)
        skin = _bin_clean(skin, 80, 120, r=3) * (0 if opts.get('noskin') else 1)
        skin = skin.astype(np.uint8)
        L3 = cv2.GaussianBlur(L, (0, 0), 3.0)
        tl = max(0.36, float(np.percentile(L3, 62)))
        light = _bin_clean(((L3 > tl) | (sky > 0)) & (red == 0) & (skin == 0), 200, 150, r=3)
        oil = (hh >= 118) & (hh <= 166) & (ss > 45) & (vv < 175)
        oilc = (hh >= 128) & (hh <= 166) & (ss > 70) & (vv < 175) & (vv > 25)
        navy = (hh >= 100) & (hh <= 128) & (ss > 70) & (Ld < 0.32)
        ink = (oil | navy | (Ld < 0.11)) & (light == 0) & (red == 0) & (skin == 0)
        ink = _bin_clean(ink, 80, 260, r=3)        # one silhouette: no sky-coloured holes punched in it
        # the oil inside the ink: a deep violet accent, so it does not merge with the bodies
        oilb = _bin_clean(cv2.GaussianBlur(oilc.astype(np.float32), (0, 0), 1.2) > 0.5, 40, 20, r=1) & ink

        def comp_means(b):
            n, lab = cv2.connectedComponents(b, connectivity=8)
            cnt = np.bincount(lab.ravel(), minlength=n).astype(np.float32) + 1e-3
            mean = np.stack([np.bincount(lab.ravel(), small[..., c].ravel(), minlength=n) / cnt
                             for c in range(3)], 1)
            return lab, mean
        layers = {}
        for name, b, eps in (('light', light, p['S_EPS_SET']), ('skin', skin, p['S_EPS']),
                             ('ink', ink, p['S_EPS']), ('oil', oilb.astype(np.uint8), p['S_EPS']),
                             ('red', red, p['S_EPS'])):
            polys = _trace(b, eps, snap=(name == 'light'))
            lab, mean = comp_means(b)
            layers[name] = (polys, [mean[lab[pt[1], pt[0]]] for (_, _, pt) in polys])
        yf = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        th = cv2.morphologyEx(yf, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        gl = _smoothstep(30, 60, th.astype(np.float32)) * _smoothstep(165, 200, yf.astype(np.float32))
        glass = (gl * 255).astype(np.uint8) if gl.mean() > 1e-4 else None
        D = dict(layers=layers, drawn=drawn, glass=glass, body=float(opts.get('body', 1.0)))
        if opts.get('planes'):
            D['planes'] = self._analyse_planes(small, L, rgb)
        return D

    def _analyse_planes(self, small, L, rgb):
        """A big set seen in perspective (the facade): three flat values cut with straight edges,
        and its window rows and ledges as ruled ink lines along the picture's own long lines."""
        Lp = cv2.GaussianBlur(L, (0, 0), 3.0)
        t1, t2 = _otsu3(Lp)
        polys, cols = [], []
        for b in ((Lp > t2), (Lp < t1)):
            b = _bin_clean(b, 300, 200, r=2)
            tr = _trace(b, 3.0, it=0)
            polys.append(tr)
            m = b.astype(bool)
            cols.append(small[m].mean(0) if m.any() else small.reshape(-1, 3).mean(0))
        mid = (Lp >= t1) & (Lp <= t2)
        cols.insert(0, small[mid].mean(0) if mid.any() else small.reshape(-1, 3).mean(0))
        y = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(rgb, (960, 540), interpolation=cv2.INTER_AREA),
                                          cv2.COLOR_RGB2GRAY), (0, 0), 1.2)
        ed = cv2.Canny(y, 25, 70)
        ls = cv2.HoughLinesP(ed, 1, np.pi / 180, threshold=70, minLineLength=110, maxLineGap=6)
        segs = []
        if ls is not None:
            ls = ls.reshape(-1, 4).astype(np.float32)
            ln = np.hypot(ls[:, 2] - ls[:, 0], ls[:, 3] - ls[:, 1])
            segs = (ls[np.argsort(-ln)[:70]] * 2 + 0.5).tolist()
        return dict(light=polys[0], dark=polys[1], cols=cols, segs=segs)

    def _figure(self, mid, y, bh, opts):
        """Character mask, built first on every redrawn frame: Lucy (skin, hair, red jacket,
        jeans, sneakers), Gaku (skin, navy) and the oil legs. Anchors are the red, navy/denim
        and oil colours; skin, hair-dark and white grow from them along connected pixels, so the
        head, hands and feet stay attached. Inside it the figure is the source flattened into
        cel tones of its own colours, with its own line drawing; an ink contour runs on the edge."""
        p = self.p
        hsv = cv2.cvtColor(mid, cv2.COLOR_RGB2HSV)
        h, s_, v = [hsv[..., c].astype(np.int16) for c in range(3)]
        if opts.get('redwide'):
            red = np.zeros(h.shape, bool)              # the red is the tram, not a jacket
        elif opts.get('redtight') or opts.get('anchor') == 'city':
            red = ((h >= 170) | (h <= 3)) & (s_ > 150) & (v > 80)
        else:
            red = ((h >= 168) | (h <= 8)) & (s_ > 110) & (v > 70)
        anc = opts.get('anchor', 'default')
        if anc == 'city':        # navy jeans and indigo oil legs against a pink city
            blue = (h >= 100) & (h <= 150) & (s_ > 60) & (v > 18)
            oil = np.zeros(h.shape, bool)
        elif anc == 'small':     # a small dark figure on a big set (down the facade)
            blue = ((h >= 140) | (h <= 10)) & (s_ > 50) & (v > 20) & (v < 100)
            oil = np.zeros(h.shape, bool)
        else:
            blue = (h >= 100) & (h <= 158) & (s_ > 55) & (s_ < 150) & (v > 30) & (v < 150)
            oil = (h >= 122) & (h <= 179) & (s_ > 90) & (s_ < 150) & (v > 25) & (v < 120)
        # skin runs from tan to a reddish brown that wraps round the red end of the hue circle
        skin = ((h >= 3) & (h <= 24) & (s_ > 60) & (s_ < 225) & (v > 55)) | \
            (((h >= 165) | (h < 3)) & (s_ > (130 if anc == 'city' else 110)) & (v > 40) & (v < 150))
        dark = v < 60
        white = (v > 150) & (s_ < 90)            # cuffs, sneakers, the white streak
        A = (red | blue | oil).astype(np.uint8)
        A = cv2.morphologyEx(A, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(A, connectivity=8)
        hasred = np.bincount(lab.ravel(), weights=red.ravel().astype(np.float64), minlength=n) > 30
        # a huge purple / blue mass with no jacket in it is set (a beam, the floor), not a figure
        big = 2500 if anc == 'small' else 0.12 * A.size
        ok = (st[:, AREA] >= 40) & ((st[:, AREA] < big) | hasred)
        if opts.get('maxfig'):
            ok &= st[:, AREA] < opts['maxfig'] * A.size
        ok[0] = False
        A = ok[lab].astype(np.uint8)
        cand = (A > 0) | skin | dark | white
        cand = cand.astype(np.uint8)
        G = A.copy()
        kx = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
        k3 = np.ones((3, 3), np.uint8)
        for it in range(36 if anc == 'city' else 20):
            G = cv2.dilate(G, k3 if it % 2 else kx) & cand
        G = cv2.morphologyEx(G, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        n, lab, st, _ = cv2.connectedComponentsWithStats(1 - G, connectivity=4)
        hole = (st[:, AREA] < 1500)
        hole[0] = False
        G = G | hole[lab].astype(np.uint8)
        n, lab = cv2.connectedComponents(G, connectivity=8)
        cnt = np.bincount(lab.ravel(), weights=A.ravel().astype(np.float64), minlength=n)
        keep = cnt > max(80.0, 0.05 * float(cnt[1:].max() if n > 1 else 0))
        if anc == 'city' and n > 1:          # one falling figure: the awning's red is not her
            keep = cnt >= cnt[1:].max()
        keep[0] = False
        G = keep[lab].astype(np.uint8)
        M = cv2.dilate(G, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
        if not M.any():
            return None
        if opts.get('mask_only'):
            return dict(M=M)
        # cel version: regions of one colour class each, flat mean colour, two shadow tones
        cls = np.zeros(h.shape, np.uint8)
        for c, m in ((6, dark), (5, white), (4, skin), (3, blue), (2, oil), (1, red)):
            cls[m] = c
        cls = cv2.medianBlur(cls, 7)
        cls[M == 0] = 0
        reg = np.zeros(h.shape, np.int32)
        nreg = 1
        ccls = [0]
        for c in range(1, 7):
            nc, lc, stc, _ = cv2.connectedComponentsWithStats((cls == c).astype(np.uint8), connectivity=8)
            if nc > 1:
                tiny = stc[:, AREA] < 120              # specks join the shape around them
                tiny[0] = False
                lc[tiny[lc]] = 0
                reg[lc > 0] = lc[lc > 0] + nreg - 1
                ccls += [c] * (nc - 1)
                nreg += nc - 1
        unl = ((reg == 0) & (M > 0)).astype(np.uint8)
        if unl.any() and nreg > 1:
            src = (reg > 0)
            _, lbl = cv2.distanceTransformWithLabels(np.where(src, 0, 1).astype(np.uint8), cv2.DIST_L2, 3,
                                                     labelType=cv2.DIST_LABEL_PIXEL)
            order = reg[src]                         # zero pixels are labelled in raster order
            fillr = order[np.clip(lbl - 1, 0, len(order) - 1)]
            reg = np.where(unl > 0, fillr, reg)
        elif nreg == 1:
            reg = M.astype(np.int32)
            ccls = [0, 0]
            nreg = 2
        f = mid.astype(np.float32) / 255
        Lm = _luma(f)
        rr = reg.ravel()
        cntr = np.bincount(rr, minlength=nreg).astype(np.float32) + 1e-3
        mean = np.stack([np.bincount(rr, f[..., c].ravel(), minlength=nreg) / cntr for c in range(3)], 1)
        meanL = np.bincount(rr, Lm.ravel(), minlength=nreg) / cntr
        # grade the region colours (red keeps its saturation, skin some)
        keep_sat = np.array([0.0, 0.9, 0.5, 0.3, 0.3, 0.0, 0.0], np.float32)[np.array(ccls)]
        g = mean + (mean.mean(1, keepdims=True) - mean) * (p['DESAT'] * (1 - keep_sat))[:, None]
        g = np.power(np.clip(g * p['GAIN'], 0, 1), p['GAMMA']) * np.array(p['COOL'], np.float32)
        # big simple cel shapes: a smooth light, small islands and holes removed
        ratio = cv2.GaussianBlur(Lm, (0, 0), 3.0) / np.maximum(meanL[reg], 0.02)
        sh1 = _bin_clean((ratio < 0.80) & (M > 0), 160, 160, r=2)
        sh2 = _bin_clean((ratio < 0.52) & (M > 0), 160, 160, r=2)
        # faces and hands stay light: skin is lifted a little and never takes the deep tone
        isskin = np.array(ccls) == 4
        g = np.where(isskin[:, None], np.minimum(g * 1.15, 1.0), g)
        sh2 = sh2 & ~isskin[reg]
        base = g[reg].astype(np.float32)
        t1 = np.array(p['TONE1'], np.float32)
        t2 = np.array(p['TONE2'], np.float32)
        t1s = np.where(isskin[reg][..., None], 0.5 + 0.5 * t1, t1)
        tone = np.where(sh2[..., None] > 0, t2, np.where(sh1[..., None] > 0, t1s, 1.0)).astype(np.float32)
        cel = base * tone
        lines = _smoothstep(16, 40, bh.astype(np.float32)) * (M > 0)     # the figure's own line art
        polys = _trace(M, 1.2, it=2, sc=2)
        # the contour is inked where the mask edge sits on a real edge of the picture
        gm = cv2.magnitude(cv2.Sobel(y, cv2.CV_32F, 1, 0), cv2.Sobel(y, cv2.CV_32F, 0, 1))
        edge = _smoothstep(25.0, 70.0, cv2.dilate(cv2.GaussianBlur(gm, (0, 0), 1.0), np.ones((9, 9), np.uint8)))
        return dict(M=M, cel=cel, lines=lines.astype(np.float32), polys=polys, edge=edge.astype(np.float32))

    def _analyse_city(self, small, L, rgb, k, fg=None):
        """The figure (navy, oil legs, red, skin and its own ink lines) is kept; the smeared
        city behind becomes three flat values with straight vertical and horizontal edges."""
        mid = cv2.resize(rgb, (960, 540), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(mid, cv2.COLOR_RGB2HSV)
        h, s_, v = [hsv[..., c].astype(np.int16) for c in range(3)]
        blue = (h >= 100) & (h <= 140) & (s_ > 60) & (v > 18)
        jacket = ((h <= 8) | (h >= 168)) & (s_ > 165) & (v > 100)
        core = (blue | jacket).astype(np.uint8)
        core = cv2.morphologyEx(core, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        near = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
        y = cv2.cvtColor(mid, cv2.COLOR_RGB2GRAY)
        bh = cv2.morphologyEx(y, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 40
        skin = (h >= 3) & (h <= 22) & (s_ > 60) & (s_ < 230) & (v > 60)
        seed = (core > 0) | ((bh | skin) & (near > 0))
        seed = cv2.morphologyEx(seed.astype(np.uint8), cv2.MORPH_CLOSE,
                                cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        cs, _ = cv2.findContours(seed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filled = np.zeros_like(seed)
        cv2.drawContours(filled, cs, -1, 1, -1)
        n, lab = cv2.connectedComponents(filled, connectivity=8)
        cnt = np.bincount(lab.ravel(), weights=core.ravel().astype(np.float64), minlength=n)
        keep = cnt > 150
        keep[0] = False
        fig = cv2.dilate(keep[lab].astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        if fg is not None:
            fig = fg['M']
        figf = cv2.GaussianBlur(fig.astype(np.float32), (0, 0), 0.8)
        # the city behind the figure
        fs = cv2.dilate((cv2.resize(figf, (SW, SH), interpolation=cv2.INTER_AREA) > 0.15).astype(np.uint8),
                        self._k3)
        wb = 1.0 - fs.astype(np.float32)
        den = cv2.GaussianBlur(wb, (0, 0), 5) + 1e-3
        bgL = np.where(fs > 0, cv2.GaussianBlur(L * wb, (0, 0), 5) / den, L)
        bgc = np.where(fs[..., None] > 0, cv2.GaussianBlur(small * wb[..., None], (0, 0), 5) / den[..., None], small)
        bgL = cv2.GaussianBlur(bgL, (0, 0), 4.0)
        t1, t2 = _otsu3(bgL[wb > 0])
        dark = (bgL < t1).astype(np.uint8)
        light = (bgL > t2).astype(np.uint8)
        # dark = upright towers and pillars only; light = lit bands and faces
        # towers: fixed vertical strips (the same on every frame), each cut by level horizontal
        # edges where its value changes, runs of at least 12 px (48 px on screen)
        cm = np.zeros((SH, SW), np.uint8)               # 0 far, 1 light, 2 dark
        cls3 = np.where(bgL > t2, 1, np.where(bgL < t1, 2, 0)).astype(np.uint8)
        ker = np.ones(7) / 7
        for x0, x1 in self._strips:
            col = cls3[:, x0:x1]
            votes = np.stack([np.convolve((col == c).mean(1), ker, 'same') for c in range(3)], 1)
            lab = votes.argmax(1)
            runs = []
            st0 = 0
            for yy in range(1, SH + 1):
                if yy == SH or lab[yy] != lab[st0]:
                    runs.append([st0, yy, int(lab[st0])])
                    st0 = yy
            merged = []
            for r in runs:                      # a short run joins the run above it
                if merged and (r[1] - r[0] < 22 or merged[-1][2] == r[2]):
                    merged[-1][1] = r[1]
                else:
                    merged.append(r)
            if len(merged) > 1 and merged[0][1] - merged[0][0] < 22:
                merged[1][0] = 0
                merged.pop(0)
            for a0, a1, c in merged:
                cm[a0:a1, x0:x1] = c
        light = (cls3 == 1).astype(np.uint8)
        dark = (cls3 == 2).astype(np.uint8)
        farm = (1 - dark) & (1 - light)
        cols = []
        for m in (farm, light, dark):
            m = m.astype(bool)
            cols.append(bgc[m].mean(0) if m.any() else bgc.reshape(-1, 3).mean(0))
        # straight runs only: big simplification, then near-axis runs snapped exactly upright / level
        return dict(k=k, fig=figf, cm=cm, cols=cols)

    def _city(self, C, seed, ic):
        p = self.p
        cf, cl, cd = C['cols']
        far = self._gcol(cf) * 1.02
        lit = np.minimum(self._gcol(cl) * 1.15, 1.0)
        drk = self._gcol(cd) * np.array(p['TONE1'], np.float32) * 1.15
        canvas = np.empty((H, W, 3), np.float32)
        canvas[:] = far
        # the light (sky and lit faces): one smooth vertical dusk ramp, no texture
        cm = cv2.resize(C['cm'], (W, H), interpolation=cv2.INTER_NEAREST)
        ramp = (0.86 + 0.22 * np.linspace(0, 1, H, dtype=np.float32))[:, None, None]
        canvas = np.where((cm == 1)[..., None], lit * ramp, canvas)
        canvas = np.where((cm == 2)[..., None], drk, canvas).astype(np.float32)
        k3 = np.ones((3, 3), np.uint8)
        line = (cv2.dilate(cm, k3) != cv2.erode(cm, k3)).astype(np.float32)
        return _mix(canvas, ic, line * 0.85)

    # ---------------------------------------------------------------- render
    @staticmethod
    def _up(a, interp=cv2.INTER_LINEAR):
        return cv2.resize(a, (W, H), interpolation=interp)

    def _cut(self, field_full, grad_full, t):
        return np.clip((field_full - t) / (grad_full * 2 * self.p['AA']) + 0.5, 0, 1)

    def _field(self, f):
        fy, fx = np.gradient(f)
        gr = np.maximum(self._up(np.sqrt(fx * fx + fy * fy) / SC), 1e-3)
        return self._up(f, cv2.INTER_CUBIC), gr

    def _hatch(self, coord, seed, sp, w):
        """Parallel ink hatch lines; the phase (one of 8, from the seed) is per drawing."""
        rng = np.random.default_rng(seed)
        q = int(rng.random() * 8)
        key = (id(coord), sp, w, q)
        hc = self._hcache.get(key)
        if hc is None:
            off = q / 8.0 * 0.25 * sp
            d = np.abs(((coord + off) / sp) % 1.0 - 0.5) * sp
            hc = np.clip(w * 0.5 + 0.5 - (0.5 * sp - d), 0, 1).astype(np.float32)
            if len(self._hcache) >= 12:
                self._hcache.pop(next(iter(self._hcache)))
            self._hcache[key] = hc
        return hc

    def _grade(self, x, desat, mono):
        p = self.p
        x = x + (_luma(x)[..., None] - x) * desat
        x = cv2.pow(np.clip(x * p['GAIN'], 0, 1).astype(np.float32), p['GAMMA'])
        if not mono:
            x = x * np.array(p['COOL'], np.float32)
        return x

    def render(self, rgb, F, seed, mono=False, sv=0.0):
        p = self.p
        f = rgb.astype(np.float32) * (1 / 255.0)
        acc = self._up(F['acc'])[..., None]
        sk = self._up(F['skin'])[..., None]
        desat = p['DESAT'] * (1 - 0.85 * acc) * (1 - 0.55 * sk)
        g = self._grade(f, desat, mono)
        if not mono:
            # skin keeps its warmth (the cold grade must not turn faces grey)
            warm = np.array(p['WARM'], np.float32) / np.array(p['COOL'], np.float32)
            g = g * (1 + (warm - 1) * (0.75 * sk))
            gl = _luma(g)[..., None]
            k = p['SHADOW_TINT_K'] * (1 - _smoothstep(0.05, 0.55, gl)) * (1 - 0.7 * sk) * _smoothstep(0.015, 0.08, gl)
            g = g + (np.array(p['SHADOW_TINT'], np.float32) - g) * k

        if not mono:
            skc = cv2.GaussianBlur(cv2.erode((F['sky'] > 0.5).astype(np.uint8), self._k3).astype(np.float32),
                                   (0, 0), 1.0)
            if skc.max() > 0.01:
                gh = cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
                gh = cv2.medianBlur(np.clip(gh * 255, 0, 255).astype(np.uint8), 5).astype(np.float32) / 255
                g = _mix(g, cv2.resize(gh, (W, H), interpolation=cv2.INTER_LINEAR), self._up(skc))
        s_full, gs_full = self._field(F['s'])
        m1 = self._cut(s_full, gs_full, p['T1'])
        m2 = self._cut(s_full, gs_full, p['T2'])
        i_full, gi_full = self._field(F['ink'])
        mi = self._cut(i_full, gi_full, 0.0)
        if 'crisp' in F:
            # soft source edges: the same shade as a smooth ramp of the field (no blob outline)
            cu = self._up(F['crisp'])
            sw_ = p['SOFT_W']
            m1 = m1 * cu + _smoothstep(p['T1'] - sw_, p['T1'] + sw_, s_full) * (1 - cu) * p['SOFT_K1']
            m2 = m2 * cu + _smoothstep(p['T2'] - sw_, p['T2'] + sw_, s_full) * (1 - cu) * p['SOFT_K2']
            mi = mi * cu                    # soft dark mass is graded, not filled with ink
        mush = self._up(F['mush'])
        g2l = min(1.0, sv * 2.0)            # grade 2 and up: firm ink and flat shadow over soft parts
        if g2l > 0:
            mush = np.clip(mush * (1 + 0.5 * g2l), 0, 1)
            # faces and hands keep their features: no flattening, no hatch, shadow a light multiply
            # (the red jacket too: its own folds stay, no camouflage islands on it)
            skf = self._up(np.maximum(F['skin'], 0.85 * np.clip(F['acc'] * 1.2, 0, 1))) * g2l
        if 'poly1' in F:
            w = _smoothstep(0.45, 0.8, mush)
            if w.max() > 0.01:
                pm1 = np.zeros((H, W), np.float32)
                _fill(pm1, F['poly1'], [1.0] * len(F['poly1']))
                pm2 = np.zeros((H, W), np.float32)
                _fill(pm2, F['poly2'], [1.0] * len(F['poly2']))
                m1 = m1 + (pm1 - m1) * w
                m2 = m2 + (pm2 - m2) * w

        if CLEAN:
            g2 = g                          # no flattening: the drawing's own texture stays
        else:
            flat = self._grade(self._up(F['flat']), desat, mono)
            kf = m1 * (p['FLAT1'] + p['FLAT_MUSH'] * mush)
            if g2l > 0:
                kf = kf * (1 - skf)
            kf = kf[..., None]
            g2 = g + (flat - g) * kf

        t1c = np.array(p['TONE1'], np.float32)
        t2c = np.array(p['TONE2'], np.float32)
        ic = np.array(p['INK'], np.float32)
        nd = np.array(p['ND'], np.float32)
        if mono:
            t1c, t2c, ic, nd = [np.full(3, c.mean(), np.float32) for c in (t1c, t2c, ic, nd)]
        a3 = acc * 0.5
        t1a = t1c + (t1c.mean() - t1c) * a3
        t2a = t2c + (t2c.mean() - t2c) * a3
        mult = 1 + (t1a - 1) * m1[..., None]
        mult = mult + (t2a - mult) * m2[..., None]
        if g2l > 0:
            mult = 1 + (mult - 1) * (1 - 0.45 * skf)[..., None]
        if not mono:
            # darks keep their drawing (hair strands, navy trousers): the shadow barely deepens them
            dk = _smoothstep(0.02, 0.26, _luma(g2))[..., None]
            mult = 1 + (mult - 1) * (0.25 + 0.75 * dk)
        out = g2 * mult
        if 'form' in F and not mono:
            # drawn form shadow: hard-edged, multiplied, lines stay on top (drawn after)
            ff, gf = self._field(F['form'])
            mf = self._cut(ff, gf, 0.0) * (1 - m1)
            mf = mf * self._touching(mf, F['ln960'])
            ft = np.array(p['FORM_OTHER'], np.float32) + \
                (np.array(p['FORM_SKIN'], np.float32) - np.array(p['FORM_OTHER'], np.float32)) * sk
            out = out * (1 + (ft - 1) * mf[..., None])

        hk = None
        if p['HATCH_K'] > 0:
            hk = p['HATCH_K'] * m2 * _smoothstep(0.25, 0.7, mush) * (1 - self._up(np.clip(F['figc'] * 1.5, 0, 1)))
            if g2l > 0:
                hk = hk * (1 - skf)
        if hk is not None and hk.max() > 0.01:
            h1 = self._hatch(self.hu, seed, p['HATCH_SP'], p['HATCH_W'])
            out = _mix(out, ic, h1 * hk)

        if p['LINE_K'] > 0:
            d2 = np.abs(s_full - p['T2']) / gs_full
            d1 = np.abs(s_full - p['T1']) / gs_full
            press = self._up(0.7 + 0.6 * _value_noise(seed, (H // 8, W // 8), 9))
            wl = p['LINE_W'] * press
            line2 = np.clip(wl * 0.5 + 0.6 - d2, 0, 1)
            line1 = np.clip(wl * 0.4 + 0.6 - d1, 0, 1)
            where = _smoothstep(0.45, 0.85, self._up(F['edge'])) * np.clip(1.5 * mush, 0, 1)
            la = np.maximum(line2 * where, line1 * where * 0.6 * mush) * p['LINE_K']
            if g2l > 0:
                la = la * (1 - 0.8 * skf)
            rw = F.get('rwall')
            if rw is not None and rw.max() > 0.01:
                la = la * (1 - self._up(rw))
            ia = np.maximum(mi * (1 - p['INK_KEEP']), la * 0.85)
        else:
            ia = mi * (1 - p['INK_KEEP'])
        out = _mix(out, ic, ia)

        mcov = None
        if F.get('cov') is not None and not mono:
            out, mcov = self._cover(out, F['cov'], F, desat, ic, seed)
        elif F.get('ss') is not None and not mono:
            out, mcov = self._setshadow(out, f, F['ss'], ic)

        if 'city' in F and not mono:
            C = F['city']
            fig = cv2.resize(C['fig'], (W, H), interpolation=cv2.INTER_LINEAR)
            k = C['k']
            # full on the worst frames; on the way out only where the set is still smeared (opaque)
            wc = (1 - fig) * (1.0 if k >= 1 else _smoothstep(0.45, 0.7, self._up(F['mush'])) * min(1.0, 1.5 * k))
            out = _mix(out, self._city(C, seed, ic), wc)
            fgd = F.get('fig')
            if fgd is not None:
                Mf = np.zeros((H, W), np.float32)
                _fill(Mf, fgd['polys'], [1.0] * len(fgd['polys']))
                Mf = cv2.GaussianBlur(Mf, (0, 0), 1.5)
                out = _mix(out, self._draw_figure(out.copy(), fgd, Mf, ic), np.full((H, W), min(1.0, k), np.float32))

        if 'flatdraw' in F and not mono and sv > 0.5:
            fa = min(1.0, (sv - 0.5) * 2.0)
            fd = self._flatdraw(g, out, F, seed, ic, m1, m2)
            out = fd if fa >= 1.0 else out + (fd - out) * fa

        sky = self._up(F['sky'])[..., None]
        kn = self.ndramp[..., None] * 0.8          # a plain graduated filter: no halo round figures
        out = out * (1 + (nd - 1) * kn)
        out = out * self.vig
        if not mono:
            out = self._expose(out)
            # one dusk: bright glow (orange sun, pale horizon) comes down; skin keeps its light
            Lo = _luma(out)
            wk = (1 - 0.85 * sk[..., 0])
            if float(Lo.max()) > p['GLOW_KNEE']:
                # a soft shoulder, never a flat cap: the glow keeps its gradient and its warmth
                Lt = np.where(Lo > p['GLOW_KNEE'], p['GLOW_KNEE'] + p['GLOW_SLOPE'] * (Lo - p['GLOW_KNEE']), Lo)
                kL = 1 + (Lt / np.maximum(Lo, 1e-3) - 1) * wk
                hw = _smoothstep(p['GLOW_KNEE'], 0.75, Lo) * wk
                Lo3 = Lo[..., None]
                out = (Lo3 + (out - Lo3) * (1 - 0.25 * hw)[..., None]) * kL[..., None]
            Lsb = cv2.GaussianBlur(cv2.resize(_luma(f), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 1.0)
            if float(Lsb.max()) > p['LAST_L0']:
                # the last light: bright warm sky low in the frame keeps a dim warm glow (the same
                # rule in every exterior), and the sun itself is a muted warm disc, never a cold one
                fq = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                nsk = 1 - cv2.resize(F['skin'], (W // 4, H // 4))
                wrm = fq[..., 0] - fq[..., 2]
                ws = _smoothstep(p['SUN_L0'], p['SUN_L1'], Lsb) * _smoothstep(-0.02, 0.04, wrm)
                wg = _smoothstep(p['LAST_L0'], p['LAST_L1'], Lsb) * _smoothstep(0.03, 0.12, wrm) * p['LAST_K']
                ws = self._up(cv2.GaussianBlur(ws * nsk, (0, 0), 1.5))[..., None]
                wg = self._up(cv2.GaussianBlur(wg * nsk, (0, 0), 2.0))[..., None]
                Lo3 = _luma(out)[..., None]
                out = out + (Lo3 * np.array(p['SUN_COL'], np.float32) * p['LAST_LIFT'] - out) * wg
                Lo3 = _luma(out)[..., None]
                out = out + (Lo3 * np.array(p['SUN_COL'], np.float32) - out) * ws
            out = self._floor(rgb, out, sv, mcov)
            # depth: a low-contrast frame (bright sky, no blacks) is opened up round its mean, so
            # its darkest drawing reads dark instead of a milky veil
            tq = _luma(cv2.resize(out, (120, 68), interpolation=cv2.INTER_AREA))
            mq, p1q, p5q = float(tq.mean()), float(np.percentile(tq, 1)), float(np.percentile(tq, 5))
            cq = max(1.0, (mq - p['DEPTH_B1']) / max(mq - p1q, 1e-3), (mq - p['DEPTH_B5']) / max(mq - p5q, 1e-3))
            cq = min(cq, p['DEPTH_MAX'])
            if cq > 1.01:
                Lo = _luma(out)
                Ln = mq + (Lo - mq) * cq
                Ln = np.where(Ln < 0.04, 0.04 * np.exp((Ln - 0.04) / 0.04), Ln)     # a soft toe, no clipping
                out = out * (Ln / np.maximum(Lo, 1e-3))[..., None]
            # a dark shot stays legible: lifted towards 80 % of its source brightness
            ms_ = float(_luma(cv2.resize(f, (120, 68), interpolation=cv2.INTER_AREA)).mean())
            if ms_ < 0.26:
                mo_ = float(_luma(cv2.resize(out, (120, 68), interpolation=cv2.INTER_AREA)).mean())
                gl_ = float(np.clip(0.8 * ms_ / max(mo_, 1e-3), 1.0, 1.45))
                if gl_ > 1.001:
                    out = out * gl_
            Lf = _luma(f)
            ey = self._up(F['eyes'])
            # hair and other near-black drawing: its own dark hue, lifted a little, strands kept
            Lfs = self._up(cv2.GaussianBlur(cv2.resize(Lf, (SW, SH), interpolation=cv2.INTER_AREA), (0, 0), 1.5))
            dkm = _smoothstep(0.17, 0.10, Lfs) * (1 - ey) * (1 - _smoothstep(0.3, 0.6, self._up(F['sky'])))
            if mcov is not None:
                dkm = dkm * (1 - mcov)          # the drawn cover is never undone
            if dkm.max() > 0.01:
                gl = Lf[..., None]
                d = (gl + (f - gl) * 0.7) * np.array((0.96, 0.98, 1.06), np.float32)
                fh = cv2.resize(f, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
                fb_ = cv2.resize(cv2.GaussianBlur(fh, (0, 0), 1.25), (W, H), interpolation=cv2.INTER_LINEAR)
                d = d * 1.08 + (f - fb_) * 0.9
                out = _mix(out, np.clip(d, 0, 1), dkm * 0.85)
            # eyes and pupils stay solid black, never navy or ringed
            bk = _smoothstep(0.135, 0.105, Lf) * ey
            if bk.max() > 0:
                out = _mix(out, np.array((0.032, 0.028, 0.030), np.float32), bk)
        if mono:
            out = np.repeat(_luma(out)[..., None], 3, axis=2)
        return cv2.convertScaleAbs(out, alpha=255.0)

    def _flatdraw(self, g, out, F, seed, ic, m1=None, m2=None):
        """Worst smears: flat traced shapes. Set = a few flat straight-edged shapes
        (mid hatched), dark figures = ink silhouettes with a thin rim on the lit edge,
        red kept flat, sky smooth, real line drawing kept."""
        p = self.p
        D = F['flatdraw']
        Ly = D['layers']
        t1 = np.array(p['TONE1'], np.float32)
        cool = np.array(p['COOL'], np.float32)

        def gcol(c, tone=1.0, keep_sat=0.0):
            c = np.asarray(c, np.float32)
            d = p['DESAT'] * (1 - keep_sat)
            c = c + (c.mean() - c) * d
            c = np.power(np.clip(c * p['GAIN'], 0, 1), p['GAMMA']) * cool * tone
            return tuple(float(v) for v in np.clip(c, 0, 1))

        def mask_of(name):
            m = np.zeros((H, W), np.float32)
            _fill(m, Ly[name][0], [1.0] * len(Ly[name][0]))
            return m

        if 'planes' in D:
            canvas = self._planes(D['planes'], ic)
        else:
            flat = self._up(F['flat'])
            flat = flat + (_luma(flat)[..., None] - flat) * p['DESAT']
            flat = cv2.pow(np.clip(flat * p['GAIN'], 0, 1).astype(np.float32), p['GAMMA']) * cool
            # the set: one dark hatched shadow body over everything, a little of the picture through it
            body = cv2.addWeighted(flat, 0.55, g, 0.45, 0) * (t1 * (0.78 * D.get('body', 1.0)))
            h1 = self._hatch(self.hu, seed, p['HATCH_SP'], p['HATCH_W'])
            h2 = self._hatch(self.hv, seed + 7, p['HATCH_SP'] * 1.4, p['HATCH_W'])
            darker = _smoothstep(0.30, 0.12, _luma(flat))
            body = _mix(body, ic, np.maximum(h1 * 0.42, h2 * 0.35 * darker))
            canvas = np.ascontiguousarray(body)
            litm = mask_of('light')
            lightc = cv2.addWeighted(g, 0.55, flat, 0.45, 0)
            canvas = _mix(canvas, lightc, litm)
            # skin: one flat base colour per shape, one cel shadow shape from the frame's light
            _fill(canvas, Ly['skin'][0], [gcol(c, 1.0, keep_sat=0.3) for c in Ly['skin'][1]])
            if m1 is not None:
                skm = mask_of('skin')
                sh = (m1 * 0.55 + m2 * 0.45) * skm
                canvas = canvas * (1 + (t1 * 0.85 - 1) * sh[..., None])
            inkm = mask_of('ink')
            canvas = _mix(canvas, ic, inkm)
            _fill(canvas, Ly['oil'][0], [(0.10, 0.045, 0.15)] * len(Ly['oil'][0]))
            for a, holes, _ in Ly['oil'][0]:
                for poly in [a] + holes:
                    cv2.polylines(canvas, [np.round(poly * (1 << SHIFT)).astype(np.int32)], True, tuple(float(v) for v in ic),
                                  thickness=2, lineType=cv2.LINE_AA, shift=SHIFT)
            _fill(canvas, Ly['red'][0], [gcol(np.asarray(c) * np.array([1.0, 0.75, 0.8]), 0.95, keep_sat=0.9)
                                         for c in Ly['red'][1]])
            line = np.zeros((H, W), np.float32)
            rim = np.zeros((H, W), np.float32)
            ow = p['OUT_W']
            for name, w in (('red', ow), ('skin', ow), ('light', ow * 0.7)):
                for a, holes, _ in Ly[name][0]:
                    for poly in [a] + holes:
                        cv2.polylines(line, [np.round(poly * (1 << SHIFT)).astype(np.int32)], True, 1.0,
                                      thickness=max(1, int(round(w))), lineType=cv2.LINE_AA, shift=SHIFT)
            for a, holes, _ in Ly['ink'][0] + Ly['red'][0] + Ly['skin'][0]:
                self._rim(rim, a, outer=True)
                for hpoly in holes:
                    self._rim(rim, hpoly, outer=False)
            canvas = _mix(canvas, ic, line)
            canvas = _mix(canvas, np.array(p['RIM'], np.float32), rim * 0.9)
            if D['glass'] is not None:
                ga = (D['glass'].astype(np.float32) / 255)[..., None]
                canvas = canvas + (np.maximum(g, 0.75) - canvas) * ga * 0.9
        dm = np.zeros((H, W), np.float32)
        tr = _trace(D['drawn'], 1.5)
        _fill(dm, tr, [1.0] * len(tr))
        dm = cv2.GaussianBlur(dm, (0, 0), 2.0)
        fg = F.get('fig')
        if fg is not None:
            Mf = np.zeros((H, W), np.float32)
            _fill(Mf, fg['polys'], [1.0] * len(fg['polys']))
            Mf = cv2.GaussianBlur(Mf, (0, 0), 1.5)
            dm = dm * (1 - Mf)
        canvas = _mix(canvas, out, dm)
        if fg is not None:
            canvas = self._draw_figure(canvas, fg, Mf, ic)
        return canvas

    def _planes(self, P, ic):
        p = self.p
        cm, cl, cd = P['cols']
        canvas = np.empty((H, W, 3), np.float32)
        canvas[:] = self._gcol(cm) * 1.05
        _fill(canvas, P['light'], [tuple(float(x) for x in np.minimum(self._gcol(cl) * 1.15, 1))] * len(P['light']))
        _fill(canvas, P['dark'], [tuple(float(x) for x in self._gcol(cd) * np.array(p['TONE1'], np.float32))]
              * len(P['dark']))
        line = np.zeros((H, W), np.float32)
        for a, holes, _ in P['light'] + P['dark']:
            for poly in [a] + holes:
                cv2.polylines(line, [np.round(poly * (1 << SHIFT)).astype(np.int32)], True, 1.0,
                              thickness=2, lineType=cv2.LINE_AA, shift=SHIFT)
        ruled = np.zeros((H, W), np.float32)
        for x0, y0, x1, y1 in P['segs']:
            cv2.line(ruled, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), 1.0,
                     thickness=1, lineType=cv2.LINE_AA, shift=4)
        canvas = _mix(canvas, ic, line * 0.85)
        return _mix(canvas, ic, ruled * 0.6)

    def _touching(self, mf, ln960):
        """Keep-mask (full size) for the form shadow: only shapes whose outline lies on an ink
        line along at least FORM_TOUCH of its length (one whole side), and not tiny."""
        p = self.p
        b = (cv2.resize(mf, (960, 540), interpolation=cv2.INTER_AREA) > 0.5).astype(np.uint8)
        if not b.any():
            return np.zeros((H, W), np.float32)
        n, lab, st, _ = cv2.connectedComponentsWithStats(b, connectivity=8)
        rim = (b - cv2.erode(b, np.ones((3, 3), np.uint8), borderType=cv2.BORDER_CONSTANT, borderValue=0)) > 0
        near = cv2.dilate(ln960, np.ones((3, 3), np.uint8)) > 0
        ce = np.bincount(lab[rim], minlength=n).astype(np.float64)
        ct = np.bincount(lab[rim & near], minlength=n).astype(np.float64)
        keep = (ct / np.maximum(ce, 1) >= p['FORM_TOUCH']) & (st[:, AREA] >= p['FORM_AMIN960'])
        keep[0] = False
        if os.environ.get('MW_FDBG'):
            print('touch', [(int(st[i, AREA]), round(ct[i] / max(ce[i], 1), 2)) for i in range(1, n)], file=sys.stderr)
        km = cv2.dilate(keep[lab].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
        return cv2.resize(km, (W, H), interpolation=cv2.INTER_LINEAR)

    def _expose(self, out):
        """One dusk for the whole film: a frame brighter than the navy dusk of 613 / 3127 is
        brought down (luminance gamma), and a very saturated one loses some colour."""
        sm = cv2.resize(out, (120, 68), interpolation=cv2.INTER_AREA)
        Ls = _luma(sm)
        Lm = float(Ls.mean())
        ch = float((sm.max(2) - sm.min(2)).mean())
        if Lm > self.p['EXPO_T']:
            # mids and lights come down, darks keep their level (no crushed trousers or hair)
            r = float(np.clip(self.p['EXPO_T'] / Lm, 0.45, 1.0)) ** 1.2
            Lf = _luma(out)
            k = 1 - (1 - r) * _smoothstep(0.03, 0.30, Lf)
            out = out * k[..., None]
            ch = ch * r
        if ch > self.p['CHROMA_T']:
            k = self.p['CHROMA_T'] / ch
            Lf = _luma(out)[..., None]
            out = Lf + (out - Lf) * k
        return out

    def _cover(self, out, Cv, F, desat, ic, seed):
        """Composite the opaque drawn cover (see _analyse_cover) over the smeared parts."""
        p = self.p
        cf, gcf = self._field(Cv['cf'])
        Mc = self._cut(cf, gcf, 0.0) * Cv.get('kop', 1.0)
        fa, ga = self._field(Cv['fa'])
        ma = self._cut(fa, ga, 0.0)
        fb, gb = self._field(Cv['fb'])
        mb = self._cut(fb, gb, 0.0)
        t1 = np.array(p['TONE1'], np.float32)
        t2 = np.array(p['TONE2'], np.float32)
        sp = Cv.get('spot')
        cs = []
        if sp is not None:
            # flat means of the finished picture under each shape (hue- and light-consistent)
            os_ = cv2.resize(out, (SW, SH), interpolation=cv2.INTER_AREA)
            sid = sp['seg'].ravel()
            cnt = np.maximum(np.bincount(sid, minlength=sp['nseg']), 1).astype(np.float32)
            means = np.stack([np.bincount(sid, os_[..., c].ravel(), minlength=sp['nseg']) / cnt
                              for c in range(3)], 1).astype(np.float32)
            fac = [np.ones(3, np.float32), (1 + (t1 / t1.mean() - 1) * 0.5) * 0.95,
                   (1 + (t2 / t2.mean() - 1) * 0.5) * 0.86]
            lum = means @ np.array([0.299, 0.587, 0.114], np.float32)
            for k in range(3):
                nr = sp['near'][k]
                if nr is None:
                    cs.append(self._up(os_))
                    continue
                if k > 0:
                    # a shadow shape is never lighter than its class: a light gap caught in a dark
                    # shape is brought down to the class's level (no pale slivers)
                    ids = np.unique(sp['seg'][sp['near'][k] == sp['seg']])
                    ids = ids[ids > 0]
                    if len(ids):
                        w_ = np.bincount(sid, minlength=sp['nseg'])[ids].astype(np.float32)
                        lk = float((lum[ids] * w_).sum() / max(w_.sum(), 1))
                        sc_ = np.minimum(1.0, lk * 1.1 / np.maximum(lum, 1e-3))
                        means_k = means * sc_[:, None]
                    else:
                        means_k = means
                else:
                    means_k = means
                c = means_k[nr] * fac[k]
                cs.append(self._up(c.astype(np.float32)))
        else:
            # the light tone of a whip sits a step under the sky beside it (no pale rim)
            tint = [np.array(p['WHIP_LIGHT'], np.float32), t1 / t1.mean() * 0.88, t2 / t2.mean() * 0.78]
            for k in range(3):
                c = self._grade(Cv['cols'][k], p['DESAT'], False) * tint[k]
                cs.append(self._up(c.astype(np.float32)))
        cov = _mix(cs[0], cs[1], ma)
        cov = _mix(cov, cs[2], mb)
        if sp is not None and sp['fm'] is not None:
            # grass and tree masses: one flat dark silhouette each, with a cut edge
            fmf, gmf = self._field(sp['fm'])
            mm = self._cut(fmf, gmf, 0.0)
            cm = self._up((means[sp['nearm']] * (t2 / t2.mean()) * 0.6).astype(np.float32))
            cov = _mix(cov, cm, mm)
        if sp is not None:
            # spot cover draws shadow shapes and silhouettes only: a light smeared patch keeps the
            # grade (a flat light tone there reads as a stain)
            Mc = Mc * (np.maximum(ma, mm) if sp['fm'] is not None else ma)
        # ink where a tone edge sits on a real edge of the picture
        edge = self._up(F['edge'])
        wl = p['LINE_W']
        la = np.maximum(np.clip(wl * 0.5 + 0.6 - np.abs(fa) / ga, 0, 1), np.clip(wl * 0.5 + 0.6 - np.abs(fb) / gb, 0, 1))
        la = la * _smoothstep(0.35, 0.8, edge) * 0.8
        out = _mix(out, cov, Mc)
        lm = np.zeros((H, W), np.uint8)
        for x1, y1, x2, y2 in Cv['lines']:
            cv2.line(lm, (int(x1 * 4), int(y1 * 4)), (int(x2 * 4), int(y2 * 4)), 255, 3, cv2.LINE_AA, shift=2)
        if Cv['whip']:
            rng = np.random.default_rng(seed + 7)
            ys, xs = np.nonzero(Cv['cb'])
            th = Cv['th']
            dx, dy = np.cos(th), np.sin(th)
            light = np.zeros((H, W), np.uint8)
            for i in range(34):
                j = int(rng.integers(0, len(xs)))
                cx, cy = (xs[j] + rng.random()) * SC, (ys[j] + rng.random()) * SC
                ln = rng.uniform(0.10, 0.42) * W
                a = (int((cx - dx * ln / 2) * 4), int((cy - dy * ln / 2) * 4))
                b = (int((cx + dx * ln / 2) * 4), int((cy + dy * ln / 2) * 4))
                cv2.line(light if i % 3 == 0 else lm, a, b, 150 if i % 3 else 120, 1 + int(rng.random() < 0.3),
                         cv2.LINE_AA, shift=2)
            lc = np.clip(cs[0] * 1.35 + 0.03, 0, 1)
            out = _mix(out, lc, light.astype(np.float32) / 255 * Mc)
        la = np.maximum(la, lm.astype(np.float32) / 255 * 0.85)
        return _mix(out, ic, la * Mc), Mc

    def _setshadow(self, out, f, S, ic):
        """Set-only smear: the set stays itself but sinks into deep, low-contrast dusk shadow (range
        compressed towards navy-violet, lighter at the top), blur reading as atmosphere in the dark;
        the strong straight edges actually in the source are inked. Per pixel, from the source only."""
        p = self.p
        ks = S['ks']
        Lf = _luma(f)
        c0 = np.array(p['SS_COL'], np.float32)
        c0 = c0 / float(c0 @ np.array([0.299, 0.587, 0.114], np.float32))
        ratio = np.clip(f / np.maximum(Lf, 0.03)[..., None], 0, 3)
        col = c0 * (1 - p['SS_CH']) + ratio * p['SS_CH']
        Lsm = _luma(cv2.resize(f, (SW, SH), interpolation=cv2.INTER_AREA))
        Lbl = self._up(cv2.GaussianBlur(Lsm, (0, 0), 3.0))
        Lc = p['SS_LO'] + p['SS_K'] * Lf + p['SS_DET'] * (Lf - Lbl)     # range pressed, shapes kept
        sset = col * (np.maximum(Lc, 0.012) * self.ssgrad)[..., None]
        if S['lmap'].max() > 0.02:
            lm = cv2.resize(S['lmap'], (W, H), interpolation=cv2.INTER_LINEAR)
            sset = _mix(sset, ic, np.clip(lm * 1.4, 0, 1) * p['SS_INK'])
        m = (ks * (1 - self._up(S['fig']))).astype(np.float32)
        # at a figure's edge the set's own light never shows as a fringe: the darker of the two
        o2 = _mix(out, np.minimum(out, sset), np.clip(3.0 * m, 0, 1))
        return _mix(o2, sset, m), m

    def _floor(self, rgb, out, sv, mcov=None):
        """Gloom, never mud: locally the picture may not fall below 62 % of the source's
        brightness. Smooth (lines and hatching keep their contrast); on for dark frames and all
        grade 2-3 frames, off for frames of ordinary brightness."""
        sm = cv2.resize(rgb, (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        Lin = _luma(sm)
        w = 1.0                     # capped below, so it lifts mud only, never a bright frame
        if w <= 0:
            return out
        Lo = _luma(cv2.resize(out, (SW, SH), interpolation=cv2.INTER_AREA))
        # (a floor, not a lift: bright frames still come down to the navy dusk). The cap is
        # taken per pixel before the blur, so a dark figure against a capped bright sky gets
        # no lifted rim: where the picture is above its floor everywhere nearby, k stays 1.
        Tg = cv2.GaussianBlur(np.minimum(0.62 * Lin, 0.19), (0, 0), 3.0)
        Lo = cv2.GaussianBlur(Lo, (0, 0), 3.0)
        k = np.clip(Tg / np.maximum(Lo, 0.01), 1.0, 2.5)
        k = 1 + (k - 1) * w
        if mcov is not None:
            # the drawn cover and the set shadow keep their own values (no lift that follows the smear)
            mc = cv2.resize(mcov, (SW, SH), interpolation=cv2.INTER_AREA)
            k = k + (1.0 - k) * mc
        if k.max() <= 1.001:
            return out
        return out * self._up(k.astype(np.float32))[..., None]

    def _draw_figure(self, canvas, fg, Mf, ic):
        """The figure over the redrawn set: its cel version inside the mask (no set shape or
        black is ever painted there), its own lines, one ink contour, a thin rim on the lit side."""
        p = self.p
        cel = cv2.resize(fg['cel'], (W, H), interpolation=cv2.INTER_LINEAR)
        canvas = _mix(canvas, cel, Mf)
        ln = cv2.resize(fg['lines'], (W, H), interpolation=cv2.INTER_LINEAR)
        canvas = _mix(canvas, ic, ln * Mf)
        line = np.zeros((H, W), np.float32)
        rim = np.zeros((H, W), np.float32)
        for a, holes, _ in fg['polys']:
            for poly in [a] + holes:
                cv2.polylines(line, [np.round(poly * (1 << SHIFT)).astype(np.int32)], True, 1.0,
                              thickness=3, lineType=cv2.LINE_AA, shift=SHIFT)
            self._rim(rim, a, outer=True)
        ed = cv2.resize(fg['edge'], (W, H), interpolation=cv2.INTER_LINEAR)
        canvas = _mix(canvas, ic, line * ed)
        return _mix(canvas, np.array(p['RIM'], np.float32), rim * 0.9 * ed)

    def _rim(self, rim, poly, outer=True):
        """One thin crisp line just inside the edge that faces the light (up)."""
        p = self.p
        n = len(poly)
        if n < 3:
            return
        area = 0.5 * np.sum(poly[:, 0] * np.roll(poly[:, 1], -1) - np.roll(poly[:, 0], -1) * poly[:, 1])
        q = np.roll(poly, -1, axis=0)
        d = q - poly
        ln = np.sqrt((d ** 2).sum(1)) + 1e-6
        nx, ny = d[:, 1] / ln, -d[:, 0] / ln          # outward for one orientation
        sgn = 1.0 if area > 0 else -1.0
        if not outer:
            sgn = -sgn                                   # a hole's outside is the shape's inside
        nx, ny = nx * sgn, ny * sgn
        # nx, ny now point away from the filled shape
        up = ny < -0.45
        off = 2.6
        a = poly - np.stack([nx, ny], 1) * off
        b = q - np.stack([nx, ny], 1) * off
        segs, cur = [], []
        for i in range(n):
            if up[i]:
                if not cur:
                    cur = [a[i]]
                cur.append(b[i])
            elif cur:
                segs.append(cur)
                cur = []
        if cur:
            segs.append(cur)
        for sgm in segs:
            sg = np.array(sgm)
            if len(sg) >= 2 and np.sum(np.sqrt(np.sum(np.diff(sg, axis=0) ** 2, 1))) > 18:
                cv2.polylines(rim, [np.round(sg * (1 << SHIFT)).astype(np.int32)], False, 1.0,
                              thickness=max(1, int(round(p['RIM_W']))), lineType=cv2.LINE_AA, shift=SHIFT)

    # ---------------------------------------------------------------- call
    @staticmethod
    def _thumb(rgb):
        return cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), (240, 135),
                          interpolation=cv2.INTER_AREA).astype(np.float32)

    def grade3(self, idx):
        return any(a <= idx <= b and gde == 3 for a, b, gde in self.grades)

    def __call__(self, idx, rgb):
        if self.skip3 and self.grade3(idx):
            return rgb                    # MW_SKIP_GRADE3=1: grade-3 frames are left to the ink-frame pass
        mono = (idx in frames.MONO_FLASH) or int((rgb[::8, ::8].max(2).astype(np.int16)
                                                   - rgb[::8, ::8].min(2)).max()) <= 6
        did = frames.drawing_id(idx)
        mode = 'normal' if mono else self.mode(did)
        sv = 0.0 if mono else self.strength(did)
        if self.skip3 and sv > 0.5:       # neighbours of an ink-frame stretch ease in as grade 2
            sv, mode = 0.5, 'firm'
        opts = dict(self.opts(did))
        if CLEAN:
            # one treatment for every frame: no smear cover, no set shadow, no per-range strength
            mode = 'detail' if (not mono and _in(did, DETAIL)) else 'normal'
            sv, opts = 0.0, {}
        elif not mono and any(a <= did <= b for a, b in self.whipr):
            opts['setwash'] = 1
            opts['whip'] = 1
        elif not mono:
            ks = self.setshade(did)
            if ks > 0:
                opts['ss'] = ks
            if ks >= 1.0:
                opts['setwash'] = 1
        ck = 0.0 if (mono or CLEAN) else self.city(did)
        if ck > 0:
            opts['city'] = ck
            opts['anchor'] = 'city'
        seed = 1000003 + did
        # a held drawing is drawn once, from its first exposure, and repeated exactly (no crawl)
        key = (did, mode, mono)
        th = self._thumb(rgb)
        c = self.cache.get(key)
        if c is None and did != idx:
            try:
                ref = frames.read(did, 1)[0]
                rth = self._thumb(ref)
                if np.abs(rth - th).max() < 6.0:
                    c = (rth, self.render(ref, self.analyse(ref, mode, opts), seed, mono=mono, sv=sv))
                    self.cache = {key: c}
            except Exception:
                c = None
        if c is not None and np.abs(c[0] - th).max() < 6.0:
            out = c[1]
        else:
            out = self.render(rgb, self.analyse(rgb, mode, opts), seed, mono=mono, sv=sv)
            if c is None:
                self.cache = {key: (th, out)}
        if CLEAN and self.p['SUB_ON'] and frames.in_subtitle(idx):
            # optional (SUB_ON=1): a padded, feathered zone round the subtitles takes no colour work.
            # Off by default: subs.protect already pastes the source round each letter, and widening
            # that zone turned the thin rim into a soft cloud of ungraded colour (dev/sub_zoom.jpg).
            # The real fix is in the lib: dev/subs_proposal.py protect2.
            sm_ = subs.mask(rgb)
            if sm_.max() > 0:
                y0, y1, x0, x1 = subs.BOX
                pad = 40
                ya, yb, xa, xb = max(0, y0 - pad), min(H, y1 + pad), max(0, x0 - pad), min(W, x1 + pad)
                r_ = (sm_[ya:yb, xa:xb] > 0.02).astype(np.uint8)
                r_ = cv2.dilate(r_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (p_sub := int(self.p['SUB_PAD']) * 2 + 1, p_sub)))
                r_ = np.clip(cv2.GaussianBlur(r_.astype(np.float32), (0, 0), self.p['SUB_FEATHER']) * 1.6, 0, 1)[..., None]
                o_ = out[ya:yb, xa:xb].astype(np.float32)
                out = out.copy()
                out[ya:yb, xa:xb] = np.clip(o_ + (rgb[ya:yb, xa:xb].astype(np.float32) - o_) * r_ + 0.5, 0, 255).astype(np.uint8)
        return subs.protect(idx, rgb, out)
