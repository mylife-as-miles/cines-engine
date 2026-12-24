"""LOOK B, "pen hatching": pen-and-ink shading drawn over every frame.

Shader()(idx, rgb) -> shaded uint8 RGB frame (1080x1920x3), deterministic.

Per drawing (seeded with frames.drawing_id and computed from the drawing's first frame, so
a held drawing gets the identical drawing and new drawings boil gently):
- Gloomy grade: darker, desaturated, colder, paper grain and vignette; Lucy's red and the
  purple oil keep their colour.
- Sky: a clean, smooth, gloomy wash (darker at the top), no strokes, no grain.
- Cel shading: on skin and on Lucy's red the soft AI shading and stains are flattened to a
  lit tone and one flat shadow shape (line work kept); elsewhere a flat cel shadow shape.
- Hatching: long tapered pen strokes in parallel rows, only inside the cel shadow, following
  the form; a cross layer only in deep shadow; solid ink at the bottom.  Never on skin, red,
  sky or fine detail; a clear gap is left round dark figures (oil legs).
- Smear map (/dev/shm/mw/smear/smear_ranges.json) drives the redraw, eased over 2 frames:
  grade 3: figures become clean ink silhouettes (Lucy's red kept flat) with a rim of light;
  grade 2: firmer ink and flat shadow, pose kept;  smeared sets: flat, straight-edged
  shapes in two or three values with ruled lines for frames and poles.
"""
import sys
import json
import numpy as np
import cv2

sys.path.insert(0, '/dev/shm/mw/lib')
import frames  # noqa: E402
import subs    # noqa: E402

H, W = 1080, 1920
HH, HW = 540, 960
QH, QW = 270, 480

INK = np.array([20, 19, 30], np.float32) / 255.0          # blue-black pen ink
INK_PURPLE = np.array([46, 22, 68], np.float32) / 255.0   # ink inside the purple oil
RIM = np.array([236, 222, 206], np.float32) / 255.0       # rim light on silhouettes

# hatch layers: cell size, spacing, angle offset (deg), max width, opacity
LAYERS = [
    dict(P=84, s=7.6, off=0.0, w=1.55, a=0.78),
    dict(P=76, s=7.2, off=62.0, w=1.40, a=0.74),
    dict(P=70, s=6.6, off=-34.0, w=1.30, a=0.76),
]
BASE_ANGLE = -57.0  # "/" diagonal of a right-handed pen (image coords, y down)

SMEAR_MAP = '/dev/shm/mw/smear/smear_ranges.json'
BODY_S = {1: 0.0, 2: 0.55, 3: 1.0}
SET_S = {1: 0.6, 2: 0.85, 3: 1.0}
# figure keys and light per stretch; elsewhere the generic key, light from above
KEYS = [(2554, 2599, 'tram', (0.30, -1.0), 95), (2690, 2725, 'rail', (-0.45, -1.0), 60)]
# flat set: number of values, their darkening and the tone strokes read for them
SET_K = 4
SET_DARK = np.array([0.45, 0.66, 0.84, 1.0], np.float32)
SET_TONES = np.array([0.10, 0.30, 0.44, 0.72], np.float32)


def _load_ranges():
    try:
        rs = json.load(open(SMEAR_MAP))
        return [(int(r['start']), int(r['end']), int(r['grade']), set(r.get('smeared') or [])) for r in rs]
    except Exception:
        return [(2557, 2595, 3, {'body', 'set'}), (2714, 2721, 3, {'body'})]


RANGES = _load_ranges()


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def up(a, interp=cv2.INTER_LINEAR):
    return cv2.resize(a, (W, H), interpolation=interp)


def plan_of(idx):
    """Redraw strengths for a frame from the smear map, eased over 2 frames at range edges."""
    sb = ss = 0.0
    for a, b, g, what in RANGES:
        if a <= idx <= b:
            e = 1.0
        elif a - 2 <= idx < a:
            e = (idx - (a - 3)) / 3.0
        elif b < idx <= b + 2:
            e = ((b + 3) - idx) / 3.0
        else:
            continue
        if what & {'body', 'face', 'hands', 'oil'}:
            sb = max(sb, BODY_S.get(g, 0.0) * e)
        if what & {'set', 'glass'}:
            ss = max(ss, SET_S.get(g, 0.0) * e)
    key, light, vmin = 'generic', (0.0, -1.0), 70
    for a, b, k, l, vm in KEYS:
        if a <= idx <= b:
            key, light, vmin = k, l, vm
    light = np.array(light, np.float32) / np.hypot(*light)
    return dict(S=round(sb, 3), Sset=round(ss, 3), key=key, light=light, vmin=vmin,
                sil=sb >= 0.75, needfig=(sb >= 0.75) or (ss > 0))


def figure_mask(sq, key, vmin):
    """Figures: colour keys seed GrabCut (quarter res). Returns 0/1 float (quarter res)."""
    hsv = cv2.cvtColor(sq, cv2.COLOR_RGB2HSV).astype(np.int32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    R, B = sq[..., 0].astype(np.int32), sq[..., 2].astype(np.int32)
    redh = (h <= 7) | (h >= 172)
    if key == 'tram':
        fg = (redh & (s > 150) & (v > vmin + 5)) | ((h >= 118) & (h <= 165) & (s > 40) & (v < 120) & (B >= R))
        bg = (v > 170) & (s < 130)                                       # windows, glints
        bg |= redh & (s > 100) & (v < 92)                                 # seats
        bg |= (h >= 8) & (h <= 30) & (s < 125) & (v > 40) & (v < 160)     # walls, pillars, floor
    elif key == 'rail':
        fg = ((redh & (s > 150) & (v > 55)) | ((h >= 4) & (h <= 22) & (s > 70) & (v > 85))
              | ((h >= 120) & (h <= 135) & (s > 60) & (s < 125) & (v < 90)))
        bg = (h >= 100) & (h <= 128) & (s > 80) & (v > 100)               # sky
        bg |= (h >= 134) & (h <= 170) & (s > 125) & (v < 80)              # rail wood
    else:
        fg = ((redh & (s > 140) & (v > 55)) | ((h >= 118) & (h <= 165) & (s > 60) & (v < 120) & (B > R))
              | ((h >= 4) & (h <= 22) & (s > 80) & (s < 190) & (v > 95)))
        bg = ((s < 38) & (v > 45)) | ((h >= 98) & (h <= 128) & (s > 80) & (v > 110)) | ((v > 190) & (s < 110))
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    bg = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    if fg.sum() < 30 or bg.sum() < 30:
        return fg.astype(np.float32)
    near = cv2.dilate(fg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))
    m = np.full(fg.shape, cv2.GC_PR_BGD, np.uint8)
    m[near > 0] = cv2.GC_PR_FGD
    m[(bg > 0) & (fg == 0)] = cv2.GC_BGD
    m[fg > 0] = cv2.GC_FGD
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(cv2.cvtColor(sq, cv2.COLOR_RGB2BGR), m, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK)
    out = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(out, 8)
    has = np.zeros(n, bool)
    has[np.unique(lab[fg > 0])] = True
    has[0] = False
    has &= st[:, cv2.CC_STAT_AREA] > 25
    return has[lab].astype(np.float32)


def snap_poly(p, tol=12.0):
    """Polygon (N,2): edges within tol degrees of level or plumb are ruled exactly so."""
    n = len(p)
    if n < 3:
        return p
    q = p.copy()
    for i in range(n):
        j = (i + 1) % n
        dx, dy = q[j] - q[i]
        a = np.degrees(np.arctan2(dy, dx)) % 180
        if min(a, 180 - a) < tol:
            m = 0.5 * (q[i, 1] + q[j, 1])
            q[i, 1] = q[j, 1] = m
        elif abs(a - 90) < tol:
            m = 0.5 * (q[i, 0] + q[j, 0])
            q[i, 0] = q[j, 0] = m
    return q


def confident_shape(mask_q, sigma_h=3.0, eps=1.3, min_area=60):
    """Quarter-res 0/1 mask -> full-res crisp mask with smooth curves and straight runs."""
    mh = cv2.GaussianBlur(cv2.resize(mask_q, (HW, HH), interpolation=cv2.INTER_LINEAR), (0, 0), sigma_h)
    b = (mh > 0.5).astype(np.uint8)
    cs, hier = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = np.zeros((H, W), np.uint8)
    polys = []
    for c in cs:
        if abs(cv2.contourArea(c)) < min_area:
            continue
        a = cv2.approxPolyDP(c, eps, True)
        polys.append(np.round(a.reshape(-1, 2) * 2.0 * 16.0).astype(np.int32))
    if polys:
        cv2.fillPoly(out, polys, 255, cv2.LINE_AA, shift=4)  # even-odd: holes stay holes
    return out.astype(np.float32) * (1.0 / 255.0)


class Shader:
    def __init__(self):
        cv2.setNumThreads(1)
        rng = np.random.default_rng(20261220)
        fine = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.7)
        fine /= fine.std() + 1e-6
        fib = cv2.blur(rng.standard_normal((H, W)).astype(np.float32), (13, 1))
        fib = cv2.GaussianBlur(fib, (0, 0), 0.6)
        fib /= fib.std() + 1e-6
        blot = cv2.resize(rng.standard_normal((34, 60)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        blot /= blot.std() + 1e-6
        self.grain = (0.016 * fine + 0.009 * fib + 0.018 * blot).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        self.vign = (1.0 - 0.20 * np.clip(r2 / 2.0, 0, 1) ** 1.3).astype(np.float32)
        self.skygrad = (0.66 + 0.34 * smoothstep(0.0, 0.8 * H, yy[:, :1])).astype(np.float32)
        g = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.9)
        g /= g.std() + 1e-6
        self.inktex = np.clip(0.90 + 0.10 * g, 0.7, 1.0).astype(np.float32)
        self.cache = {}

    # ------------------------------------------------------------------ grade
    @staticmethod
    def grade(f, accent):
        """f float RGB 0..1; accent mask (2-D, same size)."""
        y = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)[..., None]
        sat = (0.52 + 0.43 * accent)[..., None]
        col = np.clip(y + sat * (f - y), 0, 1)
        col = cv2.pow(col, 1.08) * 0.94
        cool = 1.0 - y  # shadows and mids go colder
        return col * (1.0 + cool * np.array([-0.08, -0.025, 0.06], np.float32))

    @staticmethod
    def tone(f):
        """Shading value: half luma, half value (a saturated sky or a red jacket in light
        does not count as shadow)."""
        return 0.5 * cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) + 0.5 * f.max(2)

    @staticmethod
    def flatten_ratio(th, region_h, lit_pct, drop, shade, sig_shape, lo, hi, strength):
        """Two-tone cel flatten of a region (half res): multiply ratio that maps the soft
        shading to a lit tone and one flat shadow shape, keeping line work."""
        sk = region_h > 0.5
        if sk.sum() < 400:
            return None
        ts4 = cv2.GaussianBlur(th, (0, 0), 4.0)
        lit = float(np.percentile(ts4[sk], lit_pct))
        big = cv2.GaussianBlur(th, (0, 0), sig_shape)
        sh = np.clip(((lit - drop) - big) / 0.014 + 0.5, 0, 1)
        target = lit * (1.0 - shade * sh)
        ratio = np.clip(target / np.maximum(ts4, 0.02), lo, hi)
        return (1.0 + (ratio - 1.0) * strength * region_h).astype(np.float32), lit

    def flatten_set(self, sq, sqf, set_q):
        """Smeared set -> a few flat shapes in K values with straight, ruled edges.
        Values come from a small k-means in Lab (so red seats and grey walls of the same
        tone stay apart); the lightest value is a smooth wash (windows, sky).
        Returns (dict(flat=uint8 full-res RGB, edge=uint8 outline), rank map at quarter res)."""
        reg = set_q > 0.4
        if reg.sum() < 400:
            return None
        lab = cv2.cvtColor(cv2.GaussianBlur(sq, (0, 0), 2.0), cv2.COLOR_RGB2LAB).astype(np.float32)
        lab[..., 1:] = (lab[..., 1:] - 128.0) * 1.5
        X = lab[reg][::3]
        order = np.argsort(X[:, 0], kind='stable')
        C = np.stack([X[order[int(len(order) * (k + 0.5) / SET_K)]] for k in range(SET_K)])
        for _ in range(8):
            d = ((X[:, None, :] - C[None]) ** 2).sum(-1)
            a = d.argmin(1)
            for k in range(SET_K):
                if (a == k).any():
                    C[k] = X[a == k].mean(0)
        rank = np.argsort(np.argsort(C[:, 0], kind='stable'), kind='stable')   # 0 = darkest
        d = ((lab[..., None, :] - C[None, None]) ** 2).sum(-1)
        lq = rank[d.argmin(-1)].astype(np.uint8)
        # mode filter so shapes are big and few
        soft = np.stack([cv2.GaussianBlur((lq == k).astype(np.float32), (0, 0), 2.5) for k in range(SET_K)], -1)
        lq = soft.argmax(-1).astype(np.uint8)
        full = cv2.resize(lq, (W, H), interpolation=cv2.INTER_NEAREST)
        for k in range(SET_K):
            m = ((lq == k) & (set_q > 0.15)).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
            polys = []
            for c in cs:
                if abs(cv2.contourArea(c)) < 90:
                    continue
                p = snap_poly(cv2.approxPolyDP(c, 2.2, True).reshape(-1, 2).astype(np.float32))
                polys.append(np.round(p * 64.0 + 24).astype(np.int32))
            if polys:
                cv2.fillPoly(full, polys, int(k), cv2.LINE_8, shift=4)   # even-odd: holes stay
        # colours: flat per value, gloomier the darker; lightest value a smooth wash
        pal = np.zeros((SET_K, 3), np.float32)
        for k in range(SET_K):
            mk = (lq == k) & reg
            c = sqf[mk].mean(0) if mk.sum() > 10 else sqf[reg].mean(0)
            c = 0.72 * c + 0.28 * c.mean()
            pal[k] = c * SET_DARK[k]
        mtop = ((lq == SET_K - 1) & (set_q > 0.15)).astype(np.float32)
        wl = cv2.GaussianBlur(mtop, (0, 0), 14) + 1e-4
        wash = cv2.GaussianBlur(sqf * mtop[..., None], (0, 0), 14) / wl[..., None]
        wash = 0.8 * wash + 0.2 * wash.mean(2, keepdims=True)
        flat = pal[full]
        top = full == SET_K - 1
        flat[top] = (up(wash, cv2.INTER_CUBIC) * self.skygrad[..., None])[top]
        flat = cv2.GaussianBlur(flat, (0, 0), 0.8)
        edge = (cv2.dilate(full, np.ones((3, 3), np.uint8)) != cv2.erode(full, np.ones((2, 2), np.uint8)))
        edge = cv2.GaussianBlur(edge.astype(np.float32), (0, 0), 0.6)
        return (dict(flat=np.clip(flat * 255 + 0.5, 0, 255).astype(np.uint8),
                     edge=np.clip(edge * 255, 0, 255).astype(np.uint8)), lq)

    # --------------------------------------------------------------- analysis
    def analyse(self, src, did, pl):
        S, Sset = pl['S'], pl['Sset']
        rng = np.random.default_rng([did, 4242])
        sh = cv2.resize(src, (HW, HH), interpolation=cv2.INTER_AREA)
        shf = sh.astype(np.float32) * (1.0 / 255.0)
        th = self.tone(shf)
        sq = cv2.resize(sh, (QW, QH), interpolation=cv2.INTER_AREA)
        sqf = sq.astype(np.float32) * (1.0 / 255.0)
        tq = cv2.resize(th, (QW, QH), interpolation=cv2.INTER_AREA)
        gh = cv2.cvtColor(sh, cv2.COLOR_RGB2GRAY).astype(np.float32)
        lap = cv2.Laplacian(gh, cv2.CV_32F)
        tex = cv2.GaussianBlur(np.abs(lap), (0, 0), 6)
        gx = cv2.Sobel(gh, cv2.CV_32F, 1, 0)
        gy = cv2.Sobel(gh, cv2.CV_32F, 0, 1)
        gm = cv2.GaussianBlur(np.sqrt(gx * gx + gy * gy), (0, 0), 6)
        mid = ((gh > 30) & (gh < 210)).astype(np.float32)
        mush = smoothstep(2.0, 5.0, gm) * (1.0 - smoothstep(2.2, 4.5, tex)) * mid
        mush = cv2.GaussianBlur(cv2.resize(mush, (QW, QH), interpolation=cv2.INTER_AREA), (0, 0), 3)
        det = cv2.resize(cv2.GaussianBlur(np.abs(lap), (0, 0), 2.0), (QW, QH), interpolation=cv2.INTER_AREA)
        detn = smoothstep(10.0, 28.0, det)
        # ---- colour masks (quarter res)
        hsv = cv2.cvtColor(sq, cv2.COLOR_RGB2HSV).astype(np.float32)
        hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        R, G, B = [sq[..., i].astype(np.float32) for i in range(3)]
        red = (((hh <= 7) | (hh >= 172)).astype(np.float32) * smoothstep(110, 150, ss)
               * smoothstep(pl['vmin'] - 15, pl['vmin'] + 15, vv))
        purple = (smoothstep(4, 18, B - R) * smoothstep(8, 22, R - G) * smoothstep(60, 100, ss)
                  * (1 - smoothstep(140, 180, vv)))
        skin = (((hh >= 4) & (hh <= 24)).astype(np.float32) * smoothstep(38, 60, ss) * (1 - smoothstep(175, 205, ss))
                * smoothstep(90, 130, vv))
        # cloth crimson (Lucy's jacket): redder than skin (G-B small against R-G), not purple
        rg, gbd = R - G, G - B
        crim = (smoothstep(16, 30, rg) * (1 - smoothstep(0.13, 0.24, gbd / (rg + 1.0)))
                * smoothstep(90, 120, ss) * smoothstep(32, 50, vv) * smoothstep(4, 18, R - B))
        red = cv2.GaussianBlur(red, (0, 0), 1.0)
        purple = cv2.GaussianBlur(purple, (0, 0), 1.0)
        skin = cv2.GaussianBlur(skin, (0, 0), 1.2)
        accent = np.clip(red + purple, 0, 1)
        # ---- sky: smooth, blue/violet/pink regions of real size
        cand = (((hh >= 95) & (hh <= 178) & (ss > 15) & (vv > 105)) | ((hh >= 100) & (hh <= 135) & (ss > 40) & (vv > 70)))
        cand = (cand & (detn < 0.35 + 0.3 * max(S, Sset)) & (purple < 0.3) & (skin < 0.5) & (red < 0.5)).astype(np.uint8)
        cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(cand, 4)
        big = np.zeros(n, np.uint8)
        big[1:] = st[1:, cv2.CC_STAT_AREA] > 600
        skym = big[lab].astype(np.float32)
        # ---- figures (smear ranges): GrabCut from colour keys
        figq = figure_mask(sq, pl['key'], pl['vmin']) if pl['needfig'] else None
        if figq is not None:
            skym *= 1 - cv2.dilate(figq, np.ones((3, 3), np.uint8))
        sky = cv2.GaussianBlur(skym, (0, 0), 1.0)
        wsum = cv2.GaussianBlur(skym, (0, 0), 16) + 1e-4
        skyc = cv2.GaussianBlur(sqf * skym[..., None], (0, 0), 16) / wsum[..., None]
        # ---- direction field: shading gradient (round the form), edge flow, hand diagonal
        tb = cv2.GaussianBlur(tq, (0, 0), 7)
        bx = cv2.Sobel(tb, cv2.CV_32F, 1, 0)
        by = cv2.Sobel(tb, cv2.CV_32F, 0, 1)
        w_tone = 0.75 * smoothstep(0.004, 0.02, np.sqrt(bx * bx + by * by))
        th_tone = np.arctan2(by, bx)
        gq = cv2.cvtColor(sq, cv2.COLOR_RGB2GRAY).astype(np.float32)
        sx = cv2.Sobel(gq, cv2.CV_32F, 1, 0)
        sy = cv2.Sobel(gq, cv2.CV_32F, 0, 1)
        j11 = cv2.GaussianBlur(sx * sx, (0, 0), 5)
        j22 = cv2.GaussianBlur(sy * sy, (0, 0), 5)
        j12 = cv2.GaussianBlur(sx * sy, (0, 0), 5)
        coh = np.sqrt((j11 - j22) ** 2 + 4 * j12 * j12) / (j11 + j22 + 1e-3)
        w_edge = 0.6 * coh * smoothstep(20.0, 300.0, j11 + j22) * (1 - w_tone)
        th_tan = 0.5 * np.arctan2(2 * j12, j11 - j22) + np.pi / 2
        base = np.deg2rad(BASE_ANGLE + rng.normal(0, 2.0))
        w_base = np.clip(1 - w_tone - w_edge, 0, 1)
        vx = w_tone * np.cos(2 * th_tone) + w_edge * np.cos(2 * th_tan) + w_base * np.cos(2 * base)
        vy = w_tone * np.sin(2 * th_tone) + w_edge * np.sin(2 * th_tan) + w_base * np.sin(2 * base)
        vx = cv2.GaussianBlur(vx.astype(np.float32), (0, 0), 5)
        vy = cv2.GaussianBlur(vy.astype(np.float32), (0, 0), 5)
        theta = 0.5 * np.arctan2(vy, vx)
        # ---- smeared set: flat, straight-edged shapes in three values
        setflat = None
        set_q = None
        lvl_q = None
        if Sset > 0:
            region = (1 - sky) * (1 - (figq if figq is not None else 0))
            gate = Sset * (1.0 if Sset >= 0.95 else smoothstep(0.15, 0.5, mush) * 0.6 + 0.4 * (Sset >= 0.8))
            set_q = (region * gate).astype(np.float32)
            ts = cv2.GaussianBlur(tq, (0, 0), 2.5)
            lv = np.full((QH, QW), 1, np.uint8)
            lv[ts > 0.50] = 0
            lv[ts < 0.27] = 2
            lvl_full = np.full((H, W), 1, np.uint8)
            lvl_q = np.full((QH, QW), 1, np.uint8)
            for k in (0, 2):
                b = cv2.morphologyEx((lv == k).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                cs, _ = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
                polys = [np.round(cv2.approxPolyDP(c, 2.2, True).reshape(-1, 2) * 4.0 * 16.0 + 24).astype(np.int32)
                         for c in cs if abs(cv2.contourArea(c)) > 20]
                if polys:
                    cv2.fillPoly(lvl_full, polys, k, cv2.LINE_8, shift=4)
                    cv2.fillPoly(lvl_q, [np.round((p - 24) / 64.0).astype(np.int32) for p in polys], k)
            cols = []
            for k in range(3):
                m = (lvl_q == k) & (set_q > 0.3)
                cols.append(sqf[m].mean(0) if m.sum() > 20 else np.array([0.3, 0.28, 0.3], np.float32))
            pal = np.array(cols, np.float32)
            pal = 0.6 * pal + 0.4 * pal.mean(1, keepdims=True)   # duller
            pal *= np.array([0.95, 0.82, 0.62], np.float32)[:, None]  # light, mid, dark values
            setflat = dict(lvl=lvl_full, pal=pal)
        # ---- thresholds and hatching
        nz = cv2.GaussianBlur(rng.standard_normal((QH, QW)).astype(np.float32), (0, 0), 6)
        nz *= 0.012 / (nz.std() + 1e-6)
        ts_q = cv2.GaussianBlur(tq, (0, 0), 1.0) + nz
        if lvl_q is not None:   # in the flat set, strokes follow the flat shapes
            lvl_t = np.array([0.62, 0.34, 0.12], np.float32)[lvl_q]
            ts_q = ts_q + (lvl_t - ts_q) * set_q
        Wm = (mush * (1 - skin) * (1 - sky) * (1 - S)).astype(np.float32)
        dark_el = ((purple > 0.5) | (tq < 0.11)).astype(np.uint8)
        dark_el = cv2.morphologyEx(dark_el, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        halo = cv2.dilate(dark_el, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))).astype(np.float32) - dark_el
        halo = cv2.GaussianBlur(np.clip(halo, 0, 1), (0, 0), 0.8) * (1 - S)
        if set_q is not None:
            halo *= 1 - set_q
        off_draw = np.clip(1.0 * sky + 1.0 * skin + 1.0 * red + 0.6 * detn + 1.0 * halo, 0, 1)
        if figq is not None and pl['sil']:
            off_draw = np.clip(off_draw + figq, 0, 1)   # silhouettes are solid, no strokes
        normal = [0.36, 0.20, -1.0]
        heavy = [0.62, 0.45, 0.32] if pl['sil'] else [0.50, 0.36, 0.27]
        layers = []
        shadow_thr = None
        for k, L in enumerate(LAYERS):
            thr = normal[k] + (heavy[k] - normal[k]) * S - 0.03 * Wm
            if set_q is not None:
                thr = thr + (np.float32(heavy[k] if k < 2 else 0.2) - thr) * set_q
            if k == 0:
                shadow_thr = thr
            if np.max(thr) < 0:
                continue
            D = (ts_q - thr + 0.5 * off_draw).astype(np.float32)
            cov = self.hatch_layer(D, theta, np.maximum(Wm, S), L, rng)
            if cov is not None:
                layers.append((cov, L['a']))
        # ---- skin and red: two flat cel tones; a few long strokes along the skin's shadow edge
        skin_h = cv2.resize(skin, (HW, HH), interpolation=cv2.INTER_LINEAR)
        red_h = cv2.resize(red, (HW, HH), interpolation=cv2.INTER_LINEAR)
        fl = self.flatten_ratio(th, skin_h, 85, 0.12, 0.24, 4.0, 0.72, 1.30, 0.85)
        skin_ratio = fl[0] if fl else None
        if fl:
            lit = fl[1]
            ts1 = cv2.GaussianBlur(tq, (0, 0), 1.0)
            edge = np.abs(ts1 - (lit - 0.12))
            D = (edge - 0.022 + 2.0 * (1 - skin) + 1.0 * detn + 2.0 * (ts1 > lit - 0.115)).astype(np.float32)
            cov = self.hatch_layer(D, theta, np.zeros_like(D), dict(P=96, s=9.0, off=90.0, w=1.3, a=0.55), rng)
            if cov is not None:
                layers.append((cov, 0.55))
        fr = self.flatten_ratio(th, red_h, 80, 0.10, 0.30, 12.0, 0.6, 2.2, 0.95)
        red_ratio = fr[0] if fr else None
        # ---- cel shadow shape elsewhere (crisp edge)
        t2 = cv2.GaussianBlur(th, (0, 0), 1.6)
        thr_h = cv2.resize(shadow_thr.astype(np.float32), (HW, HH), interpolation=cv2.INTER_LINEAR)
        shadow_h = np.clip((thr_h - t2) / 0.016 + 0.5, 0, 1)
        excl = np.clip(sky + skin + red + halo + (set_q if set_q is not None else 0), 0, 1)
        shadow_h *= 1 - cv2.resize(excl, (HW, HH), interpolation=cv2.INTER_LINEAR)
        shadow_h *= 1 - 0.6 * cv2.resize(Wm, (HW, HH), interpolation=cv2.INTER_LINEAR)
        # ---- solid ink at the bottom
        sol_lvl = 0.07 + (0.10 if pl['sil'] else 0.17) * S
        ink_thr = (sol_lvl + 0.02 * Wm) * (1.0 - 0.97 * accent) * (1 - sky)
        thr_h = cv2.resize(ink_thr.astype(np.float32), (HW, HH), interpolation=cv2.INTER_LINEAR)
        tsol = cv2.GaussianBlur(th, (0, 0), 1.2)
        solid_h = np.clip((thr_h - tsol) / (0.012 if S > 0 else 0.02) + 0.5, 0, 1)
        if set_q is not None:
            solid_h *= 1 - cv2.resize(set_q, (HW, HH), interpolation=cv2.INTER_LINEAR)
        solid = np.clip((up(solid_h) - 0.5) * 1.6 + 0.5, 0, 1)
        # ---- grade-3 silhouettes: confident ink shapes, red kept flat, faces kept, rim light
        fig = rim = figred = None
        if figq is not None and pl['sil']:
            fig = confident_shape(figq)
            fk = cv2.morphologyEx((detn > 0.6).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            fk = cv2.GaussianBlur(cv2.dilate(fk, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
            face = up(np.clip(np.maximum(skin * detn, fk) * (1 - red), 0, 1))
            rq = (crim > 0.45).astype(np.float32) * figq
            figred = confident_shape(rq, sigma_h=2.0, eps=1.0, min_area=30) * fig
            solid = np.maximum(solid, fig * (1.0 - figred) * (1.0 - face))
            sb = cv2.GaussianBlur(fig, (0, 0), 1.4)
            nx_ = -cv2.Sobel(sb, cv2.CV_32F, 1, 0, ksize=3)
            ny_ = -cv2.Sobel(sb, cv2.CV_32F, 0, 1, ksize=3)
            mag = np.sqrt(nx_ * nx_ + ny_ * ny_) + 1e-6
            lt = pl['light']
            facing = smoothstep(0.30, 0.75, (nx_ * lt[0] + ny_ * lt[1]) / mag)
            band = smoothstep(0.08, 0.30, mag) * smoothstep(0.50, 0.80, sb)
            rim = (band * facing * 0.95).astype(np.float32)
        # ---- ruled lines for the flat set (window frames, poles, seat backs)
        ruled = None
        if set_q is not None and Sset >= 0.8:
            e = cv2.Canny(cv2.GaussianBlur(sh, (0, 0), 1.5), 40, 110)
            ls = cv2.HoughLinesP(e, 1, np.pi / 180, 60, minLineLength=70, maxLineGap=6)
            if ls is not None:
                ls = ls[:, 0, :].astype(np.float32)
                lens = np.hypot(ls[:, 2] - ls[:, 0], ls[:, 3] - ls[:, 1])
                ls = ls[np.argsort(-lens)][:36]
                ruled = np.zeros((H, W), np.uint8)
                for x0, y0, x1, y1 in ls:
                    cx, cy = int((x0 + x1) / 8), int((y0 + y1) / 8)
                    if set_q[min(cy, QH - 1), min(cx, QW - 1)] < 0.5:
                        continue
                    p0 = (int(x0 * 2 * 16), int(y0 * 2 * 16))
                    p1 = (int(x1 * 2 * 16), int(y1 * 2 * 16))
                    cv2.line(ruled, p0, p1, 255, 2, cv2.LINE_AA, shift=4)
        an = dict(layers=layers, solid=(solid * 255).astype(np.uint8),
                  shadow=(up(shadow_h) * 255).astype(np.uint8), fig=fig, figred=figred, rim=rim,
                  halo=halo, Wm=Wm, accent=accent, purple=purple, red=red, sky=sky, skyc=skyc,
                  setflat=setflat, set_q=set_q, ruled=ruled, S=S,
                  skin_ratio=None if skin_ratio is None else up(skin_ratio),
                  red_ratio=None if red_ratio is None else up(red_ratio))
        return an

    def hatch_layer(self, D, theta, Wq, L, rng):
        """Long parallel pen strokes where D < 0 (D at quarter res). Returns uint8 coverage."""
        P, s0, wmax = L['P'], L['s'], L['w']
        off = np.deg2rad(L['off'])
        pitch = P * 0.80
        kq = max(3, int(round(P / 4 * 0.9)) | 1)
        Dmin = cv2.erode(D, cv2.getStructuringElement(cv2.MORPH_RECT, (kq, kq)))
        ny, nx = int(H / pitch) + 2, int(W / pitch) + 2
        cy, cx = np.mgrid[0:ny, 0:nx].astype(np.float32)
        jit = rng.uniform(-0.25, 0.25, (2,) + cx.shape) * pitch
        cx = ((cx - 0.5) * pitch + jit[0]).ravel()
        cy = ((cy - 0.5) * pitch + jit[1]).ravel()
        cell_rand = rng.random((cx.size, 2))
        inb = (cx > -20) & (cx < W + 20) & (cy > -20) & (cy < H + 20)
        qx = np.clip(cx / 4, 0, QW - 1).astype(np.int32)
        qy = np.clip(cy / 4, 0, QH - 1).astype(np.int32)
        act = inb & (Dmin[qy, qx] < 0)
        cx, cy, qx, qy, cell_rand = cx[act], cy[act], qx[act], qy[act], cell_rand[act]
        if cx.size == 0:
            return None
        th = theta[qy, qx] + off + (cell_rand[:, 0] - 0.5) * np.deg2rad(6)
        wloc = Wq[qy, qx]
        s = s0 * (1.0 - 0.15 * wloc)
        n = np.ceil(P * 1.0 / s).astype(np.int32) + 1
        ci = np.repeat(np.arange(cx.size), n)
        j = (np.arange(ci.size) - np.repeat(np.cumsum(n) - n, n)).astype(np.float32)
        N = ci.size
        r = rng.random((N, 6)).astype(np.float32)
        nn = n[ci].astype(np.float32)
        v = (j - (nn - 1) / 2) * s[ci] + (r[:, 0] - 0.5) * 0.30 * s[ci]
        u = (r[:, 1] - 0.5) * 0.22 * P
        ang = th[ci] + (r[:, 2] - 0.5) * np.deg2rad(2.5)
        dx, dy = np.cos(ang), np.sin(ang)
        px, py = -dy, dx
        mx = cx[ci] + u * dx + v * px
        my = cy[ci] + u * dy + v * py
        length = P * (0.85 + 0.30 * r[:, 3])
        K = 11
        tt = np.linspace(-0.5, 0.5, K, dtype=np.float32)
        sx = (mx[:, None] + tt[None] * length[:, None] * dx[:, None]) / 4.0 - 0.375
        sy = (my[:, None] + tt[None] * length[:, None] * dy[:, None]) / 4.0 - 0.375
        Ds = cv2.remap(D, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_REPLICATE)
        inside = Ds < 0
        c = K // 2
        keep = inside[:, c]
        right = np.cumprod(inside[:, c:], axis=1).sum(1) - 1
        left = np.cumprod(inside[:, c::-1], axis=1).sum(1) - 1
        step = length / (K - 1)
        a0 = -(left + 0.35 * r[:, 4]) * step
        a1 = (right + 0.35 * r[:, 5]) * step
        keep &= (a1 - a0) > 0.5 * length
        if not keep.any():
            return None
        a0, a1 = a0[keep], a1[keep]
        mx, my, dx, dy, px, py = mx[keep], my[keep], dx[keep], dy[keep], px[keep], py[keep]
        M = a0.size
        r2 = rng.random((M, 3)).astype(np.float32)
        KP = 8
        t = np.linspace(0, 1, KP, dtype=np.float32)
        along = a0[:, None] + (a1 - a0)[:, None] * t[None]
        bow = (r2[:, 0] - 0.5)[:, None] * 3.0 * 4 * t * (1 - t)
        prof = np.power(np.clip(np.sin(np.pi * np.power(t, 0.85)), 0, 1), 0.45)
        wid = np.maximum((wmax * (0.8 + 0.3 * r2[:, 1]))[:, None] * prof[None], 0.15)
        ox = mx[:, None] + along * dx[:, None] + bow * px[:, None]
        oy = my[:, None] + along * dy[:, None] + bow * py[:, None]
        hw = wid * 0.5
        polx = np.concatenate([ox + hw * px[:, None], (ox - hw * px[:, None])[:, ::-1]], 1)
        poly = np.concatenate([oy + hw * py[:, None], (oy - hw * py[:, None])[:, ::-1]], 1)
        pts = np.round(np.stack([polx, poly], -1) * 16.0)
        pts = np.clip(pts, -16 * 200, 16 * (W + 200)).astype(np.int32)
        cov = np.zeros((H, W), np.uint8)
        for p in pts:
            cv2.fillPoly(cov, [p], 255, cv2.LINE_AA, shift=4)
        return cov

    # ------------------------------------------------------------- per frame
    def get_drawing(self, idx, rgb, pl):
        did = frames.drawing_id(idx)
        row = frames.log()[idx]
        tag = (pl['S'], pl['Sset'], pl['key'])
        if did == idx or row['camera']:
            key = (idx, 'own', tag) if did != idx else (did, 'drw', tag)
            src = rgb
        else:
            key = (did, 'drw', tag)
            src = None
        if key in self.cache:
            return self.cache[key]
        if src is None:
            src = frames.read(did, 1)[0]
        an = self.analyse(src, did, pl)
        while len(self.cache) > 1:
            self.cache.pop(next(iter(self.cache)))
        self.cache[key] = an
        return an

    def __call__(self, idx, rgb):
        pl = plan_of(idx)
        an = self.get_drawing(idx, rgb, pl)
        S = pl['S']
        f = rgb.astype(np.float32) * (1.0 / 255.0)
        acc_full = up(an['accent'])
        col = self.grade(f, acc_full)
        if an['skin_ratio'] is not None:
            col *= an['skin_ratio'][..., None]
        if an['red_ratio'] is not None:
            col *= an['red_ratio'][..., None]
        shadow = an['shadow'].astype(np.float32) * (1.0 / 255.0)
        col *= (1.0 - (0.16 + 0.12 * S) * shadow)[..., None]
        if an['fig'] is not None:
            col *= (1.0 - 0.30 * S * (1.0 - an['fig']))[..., None]
        else:
            col *= (1.0 + 0.14 * up(an['halo']) + 0.08 * up(an['Wm']))[..., None]
        # smeared set: flat straight-edged shapes
        if an['setflat'] is not None:
            sf = an['setflat']
            palg = self.grade(sf['pal'][None], np.zeros((1, 3), np.float32))[0]
            flat = palg[sf['lvl']]
            a = up(an['set_q'])
            if an['fig'] is not None:
                a *= 1.0 - an['fig']
            col += (flat - col) * a[..., None]
        # sky: clean gloomy wash
        sky = up(an['sky'])
        if sky.max() > 0.01:
            skyc = self.grade(an['skyc'].astype(np.float32), np.zeros(an['sky'].shape, np.float32))
            skyc = 0.75 * skyc + 0.25 * cv2.cvtColor(skyc, cv2.COLOR_RGB2GRAY)[..., None]
            skyc = up(skyc, cv2.INTER_CUBIC) * self.skygrad[..., None]
            d = np.abs(col - skyc).max(2)
            a = sky * (1.0 - smoothstep(0.20, 0.34, d))
            col += (skyc - col) * a[..., None]
            grain = self.grain * (1.0 - 0.8 * a)
        else:
            grain = self.grain
        col *= (self.vign * (1.0 + grain))[..., None]
        # ink: layers multiply like real ink
        keep = np.ones((H, W), np.float32)
        for cov, al in an['layers']:
            keep *= 1.0 - cov.astype(np.float32) * (al / 255.0) * self.inktex
        keep *= 1.0 - an['solid'].astype(np.float32) * (0.93 / 255.0)
        if an['ruled'] is not None:
            keep *= 1.0 - an['ruled'].astype(np.float32) * (0.85 / 255.0)
        if S > 0:
            g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
            lw = smoothstep(25.0, 65.0, bh.astype(np.float32)) * (S * 0.85)
            if an['set_q'] is not None:
                lw *= 1.0 - up(an['set_q'])
            keep *= 1.0 - lw
        inkA = (1.0 - keep)[..., None]
        purp = up(an['purple'])[..., None]
        ink = INK + (INK_PURPLE - INK) * purp
        out = col * (1.0 - inkA) + ink * inkA
        if an['rim'] is not None:
            out += (RIM - out) * an['rim'][..., None]
        out = np.clip(out * 255.0 + 0.5, 0, 255).astype(np.uint8)
        row = frames.log()[idx]
        if row['mono'] or idx in frames.MONO_FLASH:
            gr = cv2.cvtColor(out, cv2.COLOR_RGB2GRAY)
            out = np.repeat(gr[..., None], 3, 2)
        return subs.protect(idx, rgb, out)
