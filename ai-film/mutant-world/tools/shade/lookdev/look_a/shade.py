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
import sys
import json
import numpy as np
import cv2

sys.path.insert(0, '/dev/shm/mw/lib')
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
    SKIN_PUSH=0.70, SKY_PUSH=1.2, MUSH_PULL=0.50,
    T_INK=0.085, AA=0.9,
    TONE1=(0.68, 0.66, 0.82), TONE2=(0.42, 0.40, 0.58), INK=(0.045, 0.040, 0.075),
    INK_KEEP=0.14, FLAT1=0.06, FLAT_MUSH=0.50,
    LINE_W=1.6, LINE_MUSH=0.9, LINE_EDGE=0.5,
    HATCH_SP=7.0, HATCH_W=1.25, HATCH_K=0.50,
    GAIN=0.92, GAMMA=1.10, DESAT=0.48, COOL=(0.93, 0.97, 1.07),
    SHADOW_TINT=(0.22, 0.22, 0.34), SHADOW_TINT_K=0.10,
    ND=(0.58, 0.60, 0.80), ND_Y=0.62,
    VIG=0.46, VIG_R0=0.35, VIG_R1=1.05,
    # flat redraw of the worst smears
    S_INK=0.21, S_LIGHT=0.50, S_EPS=1.3, S_EPS_SET=2.2,
    RIM=(0.86, 0.84, 1.00), RIM_W=1.6, OUT_W=2.2,
)

# worst AI smears, confirmed by eye (coordinator / director, 20 Dec): flat redraw
SEVERE = [(722, 725), (2336, 2343), (2370, 2375), (2426, 2439), (2458, 2461),
          (2557, 2595), (2714, 2722), (2876, 2883), (2894, 2899), (2908, 2911),
          (2949, 2955), (3086, 3089),
          (3146, 3159)]   # 3146: the city behind becomes a flat straight-edged silhouette
# painterly texture that is NOT smear: these moments keep their detail (no mush treatment)
DETAIL = [(378, 419), (549, 569), (1312, 1355), (2781, 2858), (2979, 3012), (3040, 3078)]
SMEAR_JSON = '/dev/shm/mw/smear/smear_ranges.json'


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


def _clean(f, t, amin, ahole=None):
    """Delete shapes (f > t) smaller than amin and fill holes smaller than ahole,
    by pushing the smooth field, so the kept edges stay exact smooth curves."""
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


def _trace(b, eps, it=2, min_len=6):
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
        a = _chaikin(a, it) * SC + (SC - 1) / 2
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


def _load_smear():
    try:
        d = json.load(open(SMEAR_JSON))
        return [(int(x['start']), int(x['end'])) for x in d if int(x.get('grade', 0)) >= 3]
    except Exception:
        return []


class Shader:
    def __init__(self, use_smear_json=False, **kw):
        self.p = dict(DEFAULTS)
        self.p.update(kw)
        p = self.p
        self.severe = list(SEVERE) + (_load_smear() if use_smear_json else [])
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.47) / (H / 2)) ** 2) / np.sqrt(2) * 1.25
        self.vig = (1.0 - p['VIG'] * _smoothstep(p['VIG_R0'], p['VIG_R1'], r)).astype(np.float32)[..., None]
        self.ndramp = (1 - _smoothstep(0.0, p['ND_Y'], yy[:, :1] / H)).astype(np.float32)
        self.hu = ((xx + yy) / np.sqrt(2)).astype(np.float32)
        self.hv = ((xx - yy) / np.sqrt(2)).astype(np.float32)
        self._k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        self.cache = {}

    def mode(self, idx):
        if _in(idx, DETAIL):
            return 'detail'
        if _in(idx, self.severe):
            return 'severe'
        return 'normal'

    # ---------------------------------------------------------------- analysis
    def analyse(self, rgb, mode='normal'):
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
        skin = cv2.GaussianBlur(skin, (0, 0), 3.0)
        texs = cv2.resize(cv2.GaussianBlur(lap, (0, 0), 3), (SW, SH), interpolation=cv2.INTER_AREA)
        skyhue = np.maximum(_smoothstep(92, 100, hh) * (1 - _smoothstep(136, 142, hh)),
                            (1 - _smoothstep(60, 110, ss)) * _smoothstep(120, 160, vv))
        cand = (skyhue > 0.5) & (texs < 6.0) & (L > 0.28) & (skin < 0.5)
        cand = cv2.morphologyEx(cand.astype(np.uint8), cv2.MORPH_OPEN, self._k3)
        skyb = _top_connected(cand)
        sky = cv2.GaussianBlur(cv2.dilate(skyb.astype(np.float32), self._k3), (0, 0), 3.0)

        redh = np.maximum(1 - _smoothstep(4, 9, hh), _smoothstep(164, 170, hh))
        red = redh * _smoothstep(95, 140, ss) * _smoothstep(35, 70, vv)
        purple = _smoothstep(124, 132, hh) * (1 - _smoothstep(176, 180, hh)) * \
            np.maximum(_smoothstep(35, 60, ss) * (1 - _smoothstep(110, 150, vv)), _smoothstep(120, 160, ss))
        acc = np.clip(cv2.GaussianBlur(np.maximum(red, purple), (0, 0), 1.0) * 1.3, 0, 1)
        redb = np.clip(cv2.GaussianBlur(red, (0, 0), 3.0) * 1.5, 0, 1)

        # shadow field: mush and the red jacket are cut from a broader light (big simple shapes)
        Lb = cv2.GaussianBlur(L, (0, 0), 6.0)
        big = np.maximum(mush, 0.9 * redb)
        Lm = Ls + (Lb - Ls) * big
        s = p['A'] * (p['T_ABS'] - Lm) + p['B'] * (base - Lm) + p['MUSH_PULL'] * mush * (1 - 0.8 * skin) \
            - p['SKIN_PUSH'] * skin - p['SKY_PUSH'] * sky - 0.25 * redb
        s1 = _clean(s, p['T1'], p['AMIN1'])
        s1 = _clean(s1, p['T2'], p['AMIN2'])
        s1 = cv2.GaussianBlur(s1, (0, 0), 0.8)
        ink = _clean(p['T_INK'] - Ls, 0.0, p['AMIN_INK'])
        ink = cv2.GaussianBlur(ink, (0, 0), 0.8)

        flat = cv2.bilateralFilter(small, 7, 0.12, 4)
        F = dict(s=s1, ink=ink, mush=mush, edge=edge, acc=acc, flat=flat, sky=sky)
        if mode == 'severe':
            F['flatdraw'] = self._analyse_flat(small, L, hh, ss, vv, skin, skyb, lines, rgb)
        return {k: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype != np.uint8 else v)
                for k, v in F.items()}

    def _analyse_flat(self, small, L, hh, ss, vv, skin, skyb, lines, rgb):
        """Value classes of a smeared frame, traced into simplified polygons."""
        p = self.p
        Ld = cv2.GaussianBlur(L, (0, 0), 1.5)
        sky = skyb | ((hh > 96) & (hh < 140) & (ss > 60) & (vv > 120) &
                      (cv2.GaussianBlur(L, (0, 0), 4) > 0.30))
        sky = _bin_clean(sky, 300, 150, r=2)
        oil = (hh >= 118) & (hh <= 166) & (ss > 45) & (vv < 175)
        navy = (hh >= 100) & (hh <= 128) & (ss > 70) & (Ld < 0.30)
        ink = ((Ld < p['S_INK']) | oil | navy) & (sky == 0)
        red = (((hh >= 166) | (hh <= 3)) & (ss > 125) & (vv > 60)) & (sky == 0)
        light = (Ld > p['S_LIGHT']) & (sky == 0)
        drawn = (_smoothstep(0.06, 0.14, lines) * _smoothstep(0.2, 0.5, skin)) > 0.5
        drawn = _bin_clean(drawn, 40, 200, r=1)
        drawn = cv2.dilate(drawn, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))

        ink = _bin_clean(ink, 60, 25, r=2)
        red = _bin_clean(red & (ink == 0), 60, 30, r=2)
        light = _bin_clean(light, 120, 60, r=2)

        def comp_means(b):
            n, lab = cv2.connectedComponents(b, connectivity=8)
            cnt = np.bincount(lab.ravel(), minlength=n).astype(np.float32) + 1e-3
            mean = np.stack([np.bincount(lab.ravel(), small[..., c].ravel(), minlength=n) / cnt
                             for c in range(3)], 1)
            return lab, mean
        layers = {}
        eps = {'sky': p['S_EPS_SET'], 'light': p['S_EPS_SET'], 'ink': p['S_EPS'], 'red': p['S_EPS']}
        for name, b in (('light', light), ('sky', sky), ('ink', ink), ('red', red)):
            polys = _trace(b, eps[name])
            lab, mean = comp_means(b)
            layers[name] = (polys, [mean[lab[pt[1], pt[0]]] for (_, _, pt) in polys])
        midb = _bin_clean(((sky == 0) & (light == 0)).astype(np.uint8), 80, 80, r=2)
        polys = _trace(midb, p['S_EPS_SET'])
        lab, mean = comp_means(midb)
        layers['mid'] = (polys, [mean[lab[pt[1], pt[0]]] for (_, _, pt) in polys])
        yf = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        th = cv2.morphologyEx(yf, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        gl = _smoothstep(30, 60, th.astype(np.float32)) * _smoothstep(165, 200, yf.astype(np.float32))
        glass = (gl * 255).astype(np.uint8) if gl.mean() > 1e-4 else None
        return dict(layers=layers, drawn=drawn, glass=glass)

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
        rng = np.random.default_rng(seed)
        off = rng.random() * 0.25 * sp
        d = np.abs(((coord + off) / sp) % 1.0 - 0.5) * sp
        return np.clip(w * 0.5 + 0.5 - (0.5 * sp - d), 0, 1)

    def _grade(self, x, desat, mono):
        p = self.p
        x = x + (_luma(x)[..., None] - x) * desat
        x = np.power(np.clip(x * p['GAIN'], 0, 1), p['GAMMA'])
        if not mono:
            x = x * np.array(p['COOL'], np.float32)
        return x

    def render(self, rgb, F, seed, mono=False):
        p = self.p
        f = rgb.astype(np.float32) * (1 / 255.0)
        acc = self._up(F['acc'])[..., None]
        desat = p['DESAT'] * (1 - 0.85 * acc)
        g = self._grade(f, desat, mono)
        if not mono:
            gl = _luma(g)[..., None]
            k = p['SHADOW_TINT_K'] * (1 - _smoothstep(0.05, 0.55, gl))
            g = g + (np.array(p['SHADOW_TINT'], np.float32) - g) * k

        s_full, gs_full = self._field(F['s'])
        m1 = self._cut(s_full, gs_full, p['T1'])
        m2 = self._cut(s_full, gs_full, p['T2'])
        i_full, gi_full = self._field(F['ink'])
        mi = self._cut(i_full, gi_full, 0.0)
        mush = self._up(F['mush'])

        flat = self._grade(self._up(F['flat']), desat, mono)
        kf = (m1 * (p['FLAT1'] + p['FLAT_MUSH'] * mush))[..., None]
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
        out = g2 * mult

        hk = p['HATCH_K'] * m2 * _smoothstep(0.25, 0.7, mush)
        if hk.max() > 0.01:
            h1 = self._hatch(self.hu, seed, p['HATCH_SP'], p['HATCH_W'])
            out = out + (ic - out) * (h1 * hk)[..., None]

        d2 = np.abs(s_full - p['T2']) / gs_full
        d1 = np.abs(s_full - p['T1']) / gs_full
        press = self._up(0.7 + 0.6 * _value_noise(seed, (H // 8, W // 8), 9))
        wl = p['LINE_W'] * press
        line2 = np.clip(wl * 0.5 + 0.6 - d2, 0, 1)
        line1 = np.clip(wl * 0.4 + 0.6 - d1, 0, 1)
        where = np.clip(p['LINE_MUSH'] * mush + p['LINE_EDGE'] * self._up(F['edge']) * mush, 0, 1)
        la = np.maximum(line2 * where, line1 * where * 0.6 * mush)
        ia = np.maximum(mi * (1 - p['INK_KEEP']), la * 0.85)[..., None]
        out = out + (ic - out) * ia

        if 'flatdraw' in F and not mono:
            out = self._flatdraw(g, out, F, seed, ic)

        sky = self._up(F['sky'])[..., None]
        kn = self.ndramp[..., None] * (0.35 + 0.65 * sky)
        out = out * (1 + (nd - 1) * kn)
        out = out * self.vig
        if mono:
            out = np.repeat(_luma(out)[..., None], 3, axis=2)
        return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)

    def _flatdraw(self, g, out, F, seed, ic):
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

        canvas = np.ascontiguousarray(out.astype(np.float32))
        _fill(canvas, Ly['mid'][0], [gcol(c, t1 * 0.80) for c in Ly['mid'][1]])
        midm = mask_of('mid')
        _fill(canvas, Ly['light'][0], [gcol(c, 0.95) for c in Ly['light'][1]])
        midm = midm * (1 - mask_of('light'))
        h1 = self._hatch(self.hu, seed, p['HATCH_SP'], p['HATCH_W'])
        canvas = canvas + (ic - canvas) * (h1 * midm * 0.42)[..., None]
        skym = mask_of('sky')
        canvas = canvas + (g - canvas) * skym[..., None]
        inkm = mask_of('ink')
        canvas = canvas + (ic - canvas) * inkm[..., None]
        _fill(canvas, Ly['red'][0], [gcol(np.asarray(c) * np.array([1.0, 0.75, 0.8]), 0.92, keep_sat=0.9)
                                     for c in Ly['red'][1]])
        line = np.zeros((H, W), np.float32)
        rim = np.zeros((H, W), np.float32)
        ow = p['OUT_W']
        for name, w in (('red', ow), ('light', ow * 0.8)):
            for a, holes, _ in Ly[name][0]:
                for poly in [a] + holes:
                    cv2.polylines(line, [np.round(poly * (1 << SHIFT)).astype(np.int32)], True, 1.0,
                                  thickness=max(1, int(round(w))), lineType=cv2.LINE_AA, shift=SHIFT)
        for a, holes, _ in Ly['ink'][0] + Ly['red'][0]:
            self._rim(rim, a, outer=True)
            for hpoly in holes:
                self._rim(rim, hpoly, outer=False)
        canvas = canvas + (ic - canvas) * line[..., None]
        canvas = canvas + (np.array(p['RIM'], np.float32) - canvas) * (rim * 0.9)[..., None]
        if D['glass'] is not None:
            ga = (D['glass'].astype(np.float32) / 255)[..., None]
            canvas = canvas + (np.maximum(g, 0.75) - canvas) * ga * 0.9
        dm = np.zeros((H, W), np.float32)
        tr = _trace(D['drawn'], 1.5)
        _fill(dm, tr, [1.0] * len(tr))
        dm = cv2.GaussianBlur(dm, (0, 0), 2.0)
        canvas = canvas + (out - canvas) * dm[..., None]
        return canvas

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

    def fields_for(self, idx, rgb, mode):
        did = frames.drawing_id(idx)
        th = self._thumb(rgb)
        key = (did, mode)
        c = self.cache.get(key)
        if c is None and did != idx:
            try:
                ref = frames.read(did, 1)[0]
                rth = self._thumb(ref)
                if np.abs(rth - th).max() < 6.0:
                    c = (rth, self.analyse(ref, mode))
                    self.cache = {key: c}
            except Exception:
                c = None
        if c is not None and np.abs(c[0] - th).max() < 6.0:
            return did, c[1]
        Fd = self.analyse(rgb, mode)
        if c is None:
            self.cache = {key: (th, Fd)}
        return did, Fd

    def __call__(self, idx, rgb):
        mono = (idx in frames.MONO_FLASH) or int((rgb[::8, ::8].max(2).astype(np.int16)
                                                   - rgb[::8, ::8].min(2)).max()) <= 6
        mode = 'normal' if mono else self.mode(idx)
        did, Fd = self.fields_for(idx, rgb, mode)
        out = self.render(rgb, Fd, 1000003 + did, mono=mono)
        return subs.protect(idx, rgb, out)
