"""Engine for the ink impact frames (used by ink_frames.py and the dev scripts).

A frame is redrawn as a two-tone ink drawing: one cool grey paper, one ink black, and
Lucy's red jacket as the only spot colour.  Pixels are sorted into materials, not people:
  SP set paper        SI set ink (flat, straight-edged shapes)
  SK skin  -> paper with an ink outline (both figures), KS its shadow side -> ink
  DK hair, trousers, jeans -> ink        OI oil legs -> ink, kept apart from DK by a paper gap
  LR jacket -> red, LS its shadow side -> ink
  WH sneakers and the drawn sole swooshes -> paper with an ink outline
A paper rim separates figure ink from set ink.

Per stretch a config gives the Lab colour centres found on the stretch's own frames (k-means),
cmap: cluster -> material (or (inside, outside) of the hand-drawn figure zone 'F'), optional
hand-drawn zones (full-res px polygons on key frames, interpolated in time):
  'F' where figures may be (outside it a figure material becomes set of the same tone),
  'X' forced set, and 'force_<PART>' forced material;
thresholds, line widths and ruled speed lines.
"""
import numpy as np, cv2

PAPER = np.array([200, 196, 210], np.float32)
INK = np.array([16, 12, 22], np.float32)
RED = np.array([160, 22, 30], np.float32)
PW, PH = 960, 540
W, H = 1920, 1080
SP, SI, SK, DK, OI, LR, WH, LS, KS = range(9)
NAMES = dict(SP=SP, SI=SI, SK=SK, DK=DK, OI=OI, LR=LR, WH=WH)
FIG = (SK, DK, OI, LR, WH)
TO_SET = {SP: SP, SI: SI, SK: SP, DK: SI, OI: SI, LR: SI, WH: SP}

DEFAULTS = dict(
    lab_w=(0.6, 1.5, 1.5),   # weights of L, a, b in the colour distance
    sigma=2.2,          # label smoothing at 960 px
    up_sigma=2.0,       # soft upsampling of the part map (960 px units)
    amin=dict(SI=900, SK=150, DK=150, OI=80, LR=150, WH=60),   # smallest kept piece, 960 px^2
    skin='hatch',       # 'hatch' or 'ink' (ink silhouette with paper contour lines)
    hole=300,           # holes in a figure smaller than this are filled (960 px^2)
    set_eps=2.5,        # polygon simplification of set shapes (960 px)
    set_open=3, set_close=5,
    red=dict(h=(170, 8), s=110, v=60),   # HSV key of the jacket (OpenCV hue 0-180)
    red_out=SI,         # red outside the figure zone becomes this
    white=dict(L=165, a=14, b=(126, 160)),
    shadow=None,        # jacket shadow: Lab L below this is ink (None: off)
    skin_shadow=None,   # skin shadow: Lab L below this is ink (None: off)
    shadow_amin=80,
    rim=6, gap=4, outline=5,    # full-res px
    hatch=dict(angle=62, step=11, width=3.2),   # skin is a ruled hatch, ink on paper
    lines=dict(k=9, t=26, t_dark=34, amin=60),  # the source's own drawn lines, kept as ink (paper on ink)
    speed=None,         # dict(angle=deg, n=count, w=(min,max), clear=px) ruled speed lines
    twos=False, blue=None, oil=None, dk_strict=dict(L=48, b=125, ab=12),
    cel=dict(q=(30, 88), L=(0.5, 0.72, 0.9), chroma=0.85, gloom=0.18, sigma=3.0, amin=150, contour=3, lsig=6,
             lines=dict(k=9, t=34, amin=220)),
)

_KCACHE = {}
def _disk(r):
    r = int(r)
    if r not in _KCACHE:
        _KCACHE[r] = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return _KCACHE[r]


def interp_polys(keys, f):
    """keys: {frame: [poly, ...]}, poly a flat list x,y,... in full-res px. Linear in time
    between keys with matching point counts, otherwise the nearest key."""
    if not keys:
        return None
    ks = sorted(keys)
    if f in keys:
        return keys[f]
    if f < ks[0]:
        return keys[ks[0]] if len(ks) == 1 or keys.get('hold') else None
    if f > ks[-1]:
        return keys[ks[-1]] if len(ks) == 1 or keys.get('hold') else None
    k0 = max(k for k in ks if k < f); k1 = min(k for k in ks if k > f)
    A, B = keys[k0], keys[k1]
    if len(A) == len(B) and all(len(a) == len(b) for a, b in zip(A, B)):
        t = (f - k0) / (k1 - k0)
        return [[(1 - t) * p + t * q for p, q in zip(a, b)] for a, b in zip(A, B)]
    return A if f - k0 <= k1 - f else B


def chaikin(p, it=3):
    """Corner-cutting: a hand-placed polygon becomes a smooth closed curve."""
    p = np.asarray(p, np.float32).reshape(-1, 2)
    for _ in range(it):
        q = np.roll(p, -1, 0)
        p = np.stack([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], 1).reshape(-1, 2)
    return p


def _off_frame(p):
    """Vertices on the frame edge move well outside it, so rounding never cuts the frame's corners."""
    q = np.asarray(p, np.float32).reshape(-1, 2).copy()
    q[q[:, 0] <= 0, 0] = -300; q[q[:, 0] >= W, 0] = W + 300
    q[q[:, 1] <= 0, 1] = -300; q[q[:, 1] >= H, 1] = H + 300
    return q.reshape(-1)


def raster(polys, w, h, scale):
    m = np.zeros((h, w), np.uint8)
    if polys:
        pts = [np.round(chaikin(_off_frame(p)) * scale).astype(np.int32) for p in polys]
        cv2.fillPoly(m, pts, 1)
    return m.astype(bool)


def nearest_fill(lab, unknown):
    """Give every unknown pixel the label of its nearest known pixel."""
    if not unknown.any() or unknown.all():
        return lab
    src = unknown.astype(np.uint8)
    _, lbl = cv2.distanceTransformWithLabels(src, cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    known = np.flatnonzero(src.ravel() == 0)
    out = lab.ravel().copy()
    u = np.flatnonzero(src.ravel())
    out[u] = lab.ravel()[known[lbl.ravel()[u] - 1]]
    return out.reshape(lab.shape)


def small_parts(mask, amin):
    n, cc, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    small = np.zeros(n, bool); small[1:] = st[1:, cv2.CC_STAT_AREA] < amin
    return small[cc]


def holes(mask, amax):
    inv = (~mask).astype(np.uint8)
    n, cc, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    h, w = mask.shape
    sel = np.zeros(n, bool)
    for k in range(1, n):
        x, y, bw, bh, a = st[k]
        if a < amax and x > 0 and y > 0 and x + bw < w and y + bh < h:
            sel[k] = True
    return sel[cc]


_PMEMO = [None, None]


def prep(rgb):
    key = (rgb.shape, rgb[::37, ::41].tobytes())
    if _PMEMO[0] == key:
        return _PMEMO[1]
    r = _prep(rgb)
    _PMEMO[0], _PMEMO[1] = key, r
    return r


def _prep(rgb):
    s = cv2.resize(rgb, (PW, PH), interpolation=cv2.INTER_AREA)
    for _ in range(2):
        s = cv2.bilateralFilter(s, 7, 28, 5)
    lab = cv2.cvtColor(s, cv2.COLOR_RGB2Lab)
    hsv = cv2.cvtColor(s, cv2.COLOR_RGB2HSV)
    return s, lab, hsv


def zone(cfg, name, f):
    z = cfg.get('zones', {}).get(name)
    if not z:
        return None
    p = interp_polys(z, f)
    return raster(p, PW, PH, 0.5) if p else np.zeros((PH, PW), bool)


def auto_cmap(C, over=None):
    """Default material of each colour centre (Lab, OpenCV 8-bit); `over` replaces entries."""
    m = {}
    for i, (l, a, b) in enumerate(np.asarray(C, np.float32)):
        if b < 108 and b < a - 30:
            v = 'SP'                       # blue/violet sky, glass
        elif l >= 175:
            v = 'SP'                       # light sky, glare
        elif a >= 142 and b >= 132 and l >= 62:
            v = ('SK', 'SP')               # skin (and its look-alikes outside the figure zone)
        elif l < 95:
            v = ('DK', 'SI')               # dark: hair, trousers, oil / dark set
        else:
            v = 'SP'
        m[i] = v
    if over:
        m.update(over)
    return m


def classify(cfg, f, lab, hsv):
    C = np.asarray(cfg['centres'], np.float32)
    L = lab.astype(np.float32)
    wt = np.asarray(cfg['lab_w'], np.float32)   # chroma tells skin from dark cloth better than lightness
    X = (L * wt).reshape(-1, 3); Cw = C * wt   # nearest centre, |x|^2 - 2x.c + |c|^2 as one product
    cl = ((Cw ** 2).sum(1)[None] - 2 * X @ Cw.T).argmin(1).reshape(L.shape[:2])
    k = len(C)
    lin = np.zeros(k, np.uint8); lout = np.zeros(k, np.uint8)
    cm = cfg.get('cmap') or auto_cmap(C, cfg.get('cmap_over'))
    for c in range(k):
        v = cm.get(c, 'SP')
        a, b = (v if isinstance(v, (tuple, list)) else (v, None))
        lin[c] = NAMES[a]; lout[c] = NAMES[b] if b else TO_SET[NAMES[a]]
    zF = zone(cfg, 'F', f)
    if zF is None:
        label = lin[cl]
    else:
        label = np.where(zF, lin[cl], lout[cl])
    r = cfg['red']
    hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    h0, h1 = r['h']
    hue = (hh >= h0) | (hh <= h1) if h0 > h1 else (hh >= h0) & (hh <= h1)
    red = hue & (ss >= r['s']) & (vv >= r['v'])
    if r.get('ab') is not None:   # jacket red is redder than it is yellow; skin is not
        red &= (L[..., 1] - L[..., 2]) >= r['ab']
    if zF is None:
        label[red] = LR
    else:
        label[red & zF] = LR; label[red & ~zF] = cfg['red_out']
    ds = cfg.get('dk_strict')
    if ds and zF is not None:   # figure ink only where it is a figure's dark: hair-black, navy/denim, oil
        dk = (label == DK) & zF
        keep = (L[..., 0] < ds['L']) | (L[..., 2] <= ds['b']) | (((L[..., 1] - L[..., 2]) >= ds['ab']) & (L[..., 2] < 128))
        label[dk & ~keep] = SI
    sab = cfg.get('skin_ab')
    if sab is not None:   # warm skin is as yellow as it is red; a pink sunset sky is not
        label[(label == SK) & ((L[..., 2] - L[..., 1]) < sab)] = SP
    bk = cfg.get('blue')
    if bk and zF is not None:   # jeans / navy trousers: dark and blue, kept as figure ink inside F
        bl = (L[..., 0] < bk['L']) & (L[..., 2] <= bk['b']) & (L[..., 1] < bk['a'])
        label[bl & zF & ~red] = DK
    ok = cfg.get('oil')
    if ok:   # the purple oil legs: far more red than yellow and blue-leaning
        oi = ((L[..., 1] - L[..., 2]) >= ok['ab']) & (L[..., 1] >= ok['a']) & (L[..., 0] < ok.get('L', 256))
        if zF is None:
            label[oi] = SI
        else:
            label[oi & zF] = OI; label[oi & ~zF] = SI
    wk = cfg.get('white')
    if wk:   # sneakers, bandages, the drawn sole swooshes: light and nearly grey
        wh = (L[..., 0] >= wk['L']) & (np.abs(L[..., 1] - 128) <= wk['a']) & (L[..., 2] >= wk['b'][0]) & (L[..., 2] <= wk['b'][1])
        label[wh & (zF if zF is not None else True)] = WH
    for zn, remap in (cfg.get('zmaps') or {}).items():   # zone-specific material swaps
        z = zone(cfg, zn, f)
        if z is not None:
            lut = np.arange(9, dtype=np.uint8)
            for a_, b_ in remap.items():
                lut[NAMES[a_]] = NAMES[b_]
            label = np.where(z, lut[label], label)
    zX = zone(cfg, 'X', f)
    if zX is not None:
        label = np.where(zX, np.array([TO_SET.get(i, i) for i in range(9)], np.uint8)[label], label)
    for name, part in NAMES.items():
        z = zone(cfg, 'force_' + name, f)
        if z is not None:
            label[z] = part
    return label.astype(np.uint8)


def clean(cfg, label):
    parts = (SP, SI, SK, DK, OI, LR, WH)
    s = cfg['sigma']
    if s > 0:
        stack = np.stack([cv2.GaussianBlur((label == p).astype(np.float32), (0, 0), s) for p in parts])
        label = np.array(parts, np.uint8)[stack.argmax(0)]
    unknown = np.zeros(label.shape, bool)
    for name, a in cfg['amin'].items():
        unknown |= small_parts(label == NAMES[name], a)
    label = nearest_fill(label, unknown)
    hl = holes(np.isin(label, FIG), cfg['hole'])
    if hl.any():
        label = nearest_fill(label, hl)   # a hole is ringed by figure
    return label


def set_layer(cfg, label):
    """Set ink as straight-edged flat shapes -> anti-aliased alpha at full res (uint8)."""
    m = (label == SI).astype(np.uint8)
    if cfg['set_open']:
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, _disk(cfg['set_open']))
    if cfg['set_close']:
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, _disk(cfg['set_close']))
    cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    polys = []
    for c in cs:
        if abs(cv2.contourArea(c)) < cfg['amin']['SI'] * 0.5:
            continue
        a = cv2.approxPolyDP(c, cfg['set_eps'], True)
        polys.append((a.reshape(-1, 2).astype(np.float32) * 2 + 0.5) * 16)
    out = np.zeros((H, W), np.uint8)
    if polys:
        cv2.fillPoly(out, [np.round(p).astype(np.int32) for p in polys], 255, cv2.LINE_AA, shift=4)
    return out


def _extend(x1, y1, x2, y2):
    """The segment's line, clipped to the frame (full-res px)."""
    ok, a, b = cv2.clipLine((0, 0, W, H), (int(x1 - (x2 - x1) * 50), int(y1 - (y2 - y1) * 50)),
                            (int(x2 + (x2 - x1) * 50), int(y2 + (y2 - y1) * 50)))
    return (a, b) if ok else None


def build_set(cfg, label, rgb, f=None, carry=None):
    """The set constructed, not traced: the minority tone of the set becomes a few rotated
    rectangles / few-sided straight polygons placed where the source has them (window bays,
    beams, sky), plus ruled structure lines found in the source (poles as ink bars,
    2-4 perspective lines in the opposite tone).  `carry` holds the previous drawing's shapes
    moved by the camera: one that this drawing missed is kept, so the set does not pop.
    Returns (ink alpha, opposite-tone line alpha, this drawing's own shapes)."""
    b = cfg['build']
    base_ink = b.get('base', 'ink') == 'ink'
    figs = np.isin(label, FIG)
    sl = nearest_fill(label, figs)                 # the set behind the figures, from round about
    m0 = ((sl != SI) if base_ink else (sl == SI)).astype(np.uint8)
    m = cv2.morphologyEx(m0, cv2.MORPH_OPEN, _disk(b.get('open', 4))) if b.get('open', 4) else m0
    found = []

    def shapes(mm, depth):
        n, cc, st, _ = cv2.connectedComponentsWithStats(mm, connectivity=8)
        for k in sorted(range(1, n), key=lambda k: -st[k][4]):
            if st[k][4] < b.get('amin', 1500):
                break
            ck = (cc == k).astype(np.uint8)
            cs, _ = cv2.findContours(ck, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            c = max(cs, key=cv2.contourArea)
            r = cv2.minAreaRect(c)
            fill = cv2.contourArea(c) / max(1.0, r[1][0] * r[1][1])
            if fill >= b.get('rect', 0.62):
                (cx, cy), (rw, rh), ang = r
                g = 2 * b.get('split', 6) * (2 - depth)   # give back what the split erosion took
                found.append((st[k][4], cv2.boxPoints(((cx, cy), (rw + g, rh + g), ang))))
            elif depth > 0:   # two bays run together: split at the narrow join and try again
                shapes(cv2.erode(ck, _disk(b.get('split', 6))), depth - 1)
            elif not b.get('rect_only', True):
                hl = cv2.convexHull(c) if b.get('hull', True) else c   # a big plane that is no rectangle: a few-sided straight polygon
                found.append((st[k][4], cv2.approxPolyDP(hl, b.get('eps', 0.03) * cv2.arcLength(hl, True), True).reshape(-1, 2)))

    shapes(m, 2)
    found.sort(key=lambda t: -t[0])
    own = [np.asarray(q, np.float32) * 2 + 0.5 for _, q in found[:b.get('n', 6)]]   # full-res px
    polys = list(own)
    if carry and carry.get('polys'):
        cur = np.zeros((PH, PW), np.uint8)
        for q in polys:
            cv2.fillPoly(cur, [np.round(q / 2).astype(np.int32)], 1)
        for q in carry['polys']:
            cm = np.zeros((PH, PW), np.uint8)
            cv2.fillPoly(cm, [np.round(q / 2).astype(np.int32)], 1)
            a = int(cm.sum())
            if a < b.get('amin', 1500) * 0.5:
                continue
            if (cm & cur).sum() < 0.3 * a and (cm & m0).sum() >= 0.5 * a:   # missed here, and the tone is still there
                polys.append(q); cur |= cm
    alpha = np.full((H, W), 255 if base_ink else 0, np.uint8)
    if polys:
        cv2.fillPoly(alpha, [np.round(q * 16).astype(np.int32) for q in polys], 0 if base_ink else 255, cv2.LINE_AA, shift=4)
    xl = np.zeros((H, W), np.uint8)
    poles = []
    if rgb is not None and (b.get('poles') or b.get('persp')):
        g = cv2.cvtColor(cv2.resize(rgb, (PW, PH), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        e = cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.5), 30, 90)
        ls = cv2.HoughLinesP(e, 1, np.pi / 360, 50, minLineLength=int(0.18 * PH), maxLineGap=20)
        ls = [] if ls is None else [tuple(float(v) * 2 for v in l) for l in ls.reshape(-1, 4)]
        zF = zone(cfg, 'F', f) if f is not None else None
        if zF is not None:   # structure lines come from the set, never from the figures or the oil
            zF = cv2.dilate(zF.astype(np.uint8), _disk(12)) > 0
            def _inF(l):
                return any(zF[min(PH - 1, int((l[1] + (l[3] - l[1]) * t) / 2)), min(PW - 1, int((l[0] + (l[2] - l[0]) * t) / 2))]
                           for t in (0.25, 0.5, 0.75))
            ls = [l for l in ls if not _inF(l)]
        ls.sort(key=lambda l: -np.hypot(l[2] - l[0], l[3] - l[1]))
        pp = b.get('poles')
        if pp:   # near-vertical long lines -> straight ink bars, floor to ceiling
            for x1, y1, x2, y2 in ls:
                ln = np.hypot(x2 - x1, y2 - y1)
                if ln < pp.get('len', 0.45) * H or abs(x2 - x1) > ln * np.sin(np.radians(pp.get('tilt', 22))):
                    continue
                if all(abs(_xmid(l) - _xmid((x1, y1, x2, y2))) > pp.get('sep', 60) for l in poles):
                    poles.append((x1, y1, x2, y2))
                if len(poles) >= pp.get('n', 4):
                    break
            allp = list(poles)
            if carry:
                for l in carry.get('poles', []):
                    if all(abs(_xmid(l) - _xmid(q)) > pp.get('sep', 60) for q in allp):
                        allp.append(l)
            for x1, y1, x2, y2 in allp:
                seg = _extend(x1, y1, x2, y2)
                if seg:
                    cv2.line(alpha, seg[0], seg[1], 255, pp.get('w', 14), cv2.LINE_AA)
        pr = b.get('persp')
        if pr:   # the longest non-vertical structure lines, ruled across the frame in the opposite tone
            keep = []
            for x1, y1, x2, y2 in ls:
                ln = np.hypot(x2 - x1, y2 - y1)
                if ln < pr.get('len', 0.3) * W:
                    continue
                ang = np.degrees(np.arctan2(y2 - y1, x2 - x1)) % 180
                if abs(ang - 90) < 25:
                    continue
                d = ((x1 + x2) / 2 - W / 2) * np.sin(np.radians(ang)) - ((y1 + y2) / 2 - H / 2) * np.cos(np.radians(ang))
                if all(min(abs(ang - a), 180 - abs(ang - a)) > 5 or abs(d - dd) > 60 for a, dd in keep):
                    keep.append((ang, d))
                    seg = _extend(x1, y1, x2, y2)
                    if seg:
                        cv2.line(xl, seg[0], seg[1], 255, pr.get('w', 4), cv2.LINE_AA)
                if len(keep) >= pr.get('n', 3):
                    break
    return alpha, xl, dict(polys=own, poles=poles)


def _xmid(l):
    x1, y1, x2, y2 = l
    return (x1 + x2) / 2 + (H / 2 - (y1 + y2) / 2) * (x2 - x1) / max(1e-3, (y2 - y1))


def warp_shapes(raw, M):
    """The previous drawing's shapes moved by the camera (affine M, full-res px)."""
    if raw is None or M is None:
        return None
    A, t = M[:, :2], M[:, 2]
    tp = lambda q: (np.asarray(q, np.float32).reshape(-1, 2) @ A.T + t).astype(np.float32)
    polys = [tp(q) for q in raw['polys']]
    poles = [tuple(tp([l[0], l[1], l[2], l[3]]).reshape(-1)) for l in raw['poles']]
    return dict(polys=polys, poles=poles)


def direction(gray):
    """Streak angle (radians, image axes) and coherence of the source's own motion blur, from the
    structure tensor of its luminance (after /dev/shm/mw/main/speed/speed.py)."""
    g = cv2.resize(gray, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA).astype(np.float32)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=5); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=5)
    jxx, jyy, jxy = (gx * gx).mean(), (gy * gy).mean(), (gx * gy).mean()
    th = 0.5 * np.arctan2(2 * jxy, jxx - jyy)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-6)
    return th + np.pi / 2, coh


def speed_lines(cfg, seed, F_full, rgb=None):
    sp = cfg['speed']
    out = np.zeros((H, W), np.uint8)
    if not sp:
        return out
    rng = np.random.default_rng(int(seed) * 7919 + 13)
    if sp['angle'] == 'auto':   # along the drawing's own motion
        if rgb is None:
            return out
        th, coh = direction(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
        if coh < sp.get('coh', 0.08):
            return out
    else:
        th = np.deg2rad(sp['angle'])
    d = np.array([np.cos(th), np.sin(th)]); n = np.array([-d[1], d[0]])
    c = np.array([W / 2, H / 2])
    span = abs(n[0]) * W + abs(n[1]) * H
    length_all = abs(d[0]) * W + abs(d[1]) * H
    for _ in range(sp['n']):
        off = rng.uniform(-0.5, 0.5) * span
        L = rng.uniform(0.3, 0.65) * length_all
        start = -0.5 * length_all + rng.uniform(0, 0.35) * length_all
        wid = rng.uniform(*sp.get('w', (4, 10)))
        p0 = c + n * off + d * start
        p1 = p0 + d * L
        poly = np.array([p0 + n * wid / 2, p0 - n * wid / 2, p1], np.float32)
        cv2.fillPoly(out, [np.round(poly * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    keep = cv2.dilate(F_full.astype(np.uint8), _disk(sp.get('clear', 30))) == 0
    return out * keep


_HCACHE = {}
def hatch(angle, step, width):
    key = (angle, step, width)
    if key not in _HCACHE:
        th = np.deg2rad(angle)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = xx * np.cos(th) + yy * np.sin(th)
        dist = np.abs((u % step) - step / 2)          # distance to the line centre
        _HCACHE[key] = np.clip(width / 2 + 0.5 - dist, 0, 1).astype(np.float32)
    return _HCACHE[key]


def line_art(rgb, lp):
    """Thin dark strokes of the source (its drawn line work) at full res, bool."""
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    g = cv2.GaussianBlur(g, (3, 3), 0.8)
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, _disk(lp['k'] // 2)).astype(np.int16)
    m = bh > lp['t']
    m = m & ~small_parts(m, lp['amin'])
    return m, bh


def _sub(label, Lch, part, thr, amin, sig=1.5):
    if thr is None:
        return np.zeros(label.shape, bool)
    Ls = cv2.GaussianBlur(Lch, (0, 0), sig)
    m = (label == part) & (Ls < thr)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5) > 0.5
    m &= label == part
    return m & ~small_parts(m, amin)


def analyse(cfg, f, rgb):
    s, lab, hsv = prep(rgb)
    label = clean(cfg, classify(cfg, f, lab, hsv))
    if (cfg.get('puppet') or {}).get(f):   # drawn as a posed silhouette instead
        oil = label == OI   # the oil legs stay, drawn as cel
        label = np.array([TO_SET.get(i, i) for i in range(9)], np.uint8)[label]
        label[oil] = OI
    elif cfg.get('solid'):   # one closed silhouette per figure: close the gaps, fill it solid with ink
        fm = np.isin(label, FIG)
        fm = cv2.morphologyEx(fm.astype(np.uint8), cv2.MORPH_CLOSE, _disk(cfg['solid'])) > 0
        zF = zone(cfg, 'F', f)
        if zF is not None:
            fm &= zF
        fm |= holes(fm, cfg.get('solid_hole', 1500))
        fm &= ~small_parts(fm, cfg['amin']['DK'])
        label = label.copy()
        label[fm & ~np.isin(label, FIG)] = DK
        label[~fm & np.isin(label, FIG)] = SI
    Lch = lab[..., 0].astype(np.float32)
    ls = _sub(label, Lch, LR, cfg['shadow'], cfg['shadow_amin'])
    ks = _sub(label, Lch, SK, cfg['skin_shadow'], cfg['shadow_amin'])
    label = label.copy(); label[ls] = LS; label[ks] = KS
    return label


def cel_regions(label, lab):
    """Figure parts -> cel regions: 1 skin, 2 red jacket, 3 hair/brown, 4 denim/navy, 5 oil, 6 white."""
    r = np.zeros(label.shape, np.uint8)
    r[np.isin(label, (SK, KS))] = 1
    r[np.isin(label, (LR, LS))] = 2
    dk = label == DK
    blue = lab[..., 2].astype(np.int16) < 127
    r[dk & ~blue] = 3; r[dk & blue] = 4
    r[label == OI] = 5
    r[label == WH] = 6
    return r


def cel(cfg, label, lab):
    """The figure as a 3-tone cel from the source's own colour: per region, light / mid / shadow
    in its own hue, graded into the gloom.  Returns (index map at proc res, colour table, region of index)."""
    cp = cfg['cel']
    reg = cel_regions(label, lab)
    L = lab[..., 0].astype(np.float32)
    idx = np.zeros(label.shape, np.uint8)
    lut = np.zeros((19, 3), np.float32); rof = np.zeros(19, np.uint8)
    for rg in range(1, 7):
        m = reg == rg
        if m.sum() < 20:
            continue
        Lr = L
        ls = cp.get('lsig', 0)
        if ls:   # tier on the region's large-scale shading, not the source's texture
            mf = m.astype(np.float32)
            Lr = cv2.GaussianBlur(L * mf, (0, 0), ls) / np.maximum(cv2.GaussianBlur(mf, (0, 0), ls), 1e-3)
        q1, q2 = np.percentile(Lr[m], cp.get('q', (35, 75)))
        tier = (Lr > q1).astype(np.uint8) + (Lr > q2)
        for t in range(3):
            mt = m & (tier == t)
            if not mt.any():
                continue
            k = 1 + (rg - 1) * 3 + t
            idx[mt] = k; rof[k] = rg
            lb = lab[mt].astype(np.float32).mean(0)
            gl = cp.get('L', (0.5, 0.72, 0.9))[t]
            ch = cp.get('chroma', 0.85)
            c = np.array([[[np.clip(lb[0] * gl, 8, 235), 128 + (lb[1] - 128) * ch, 128 + (lb[2] - 128) * ch]]], np.uint8)
            rgbc = cv2.cvtColor(c, cv2.COLOR_LAB2RGB)[0, 0].astype(np.float32)
            lut[k] = rgbc * (1 - cp.get('gloom', 0.18)) + INK * cp.get('gloom', 0.18)
            if rg == 2:   # the jacket is the film's one spot colour: keep it red in all three tones
                lut[k] = (RED * 0.55 + INK * 0.45, RED, np.minimum(RED * 1.3 + 10, 255))[t]
    fig = idx > 0
    if fig.any():   # clean tiers: smooth each, keep the strongest, drop fragments
        ks = [k for k in range(1, 19) if (idx == k).any()]
        st = np.stack([cv2.GaussianBlur((idx == k).astype(np.float32), (0, 0), cp.get('sigma', 1.6)) for k in ks])
        idx2 = np.where(fig, np.array(ks, np.uint8)[st.argmax(0)], 0).astype(np.uint8)
        bad = np.zeros(fig.shape, bool)
        for k in ks:
            bad |= small_parts(idx2 == k, cp.get('amin', 40))
        idx2[bad] = 0
        idx = nearest_fill(idx2, (idx2 == 0) & fig) if (idx2 > 0).any() else idx
        idx[~fig] = 0
    return idx, lut, rof


def puppet(cfg, f):
    """Hand-posed clean silhouette for a figure too small to read in the source: ellipses and
    thick strokes.  Returns {colour name: AA mask uint8} at full res, or None."""
    pz = (cfg.get('puppet') or {}).get(f)
    if not pz:
        return None
    ms = {}
    for col, kind, d, w in pz:
        m = ms.setdefault(col, np.zeros((H, W), np.uint8))
        if kind == 'e':
            cx, cy, rx, ry, an = d
            cv2.ellipse(m, ((cx, cy), (2 * rx, 2 * ry), an), 255, -1, cv2.LINE_AA)
        else:
            pts = np.round(np.asarray(d, np.float32).reshape(-1, 2)).astype(np.int32)
            cv2.polylines(m, [pts], False, 255, int(w), cv2.LINE_AA)
            for x, y in pts:   # round joints and ends
                cv2.circle(m, (int(x), int(y)), int(w) // 2, 255, -1, cv2.LINE_AA)
    return ms


def draw(cfg, label, seed, rgb=None, f=None, carry=None):
    xl = None; raw = None
    if cfg.get('build'):
        alpha_set, xl, raw = build_set(cfg, label, rgb, f, carry)
    else:
        alpha_set = set_layer(cfg, label)
    fparts = (SK, DK, OI, LR, WH, LS, KS)
    us = cfg['up_sigma']
    F = cv2.resize(cv2.GaussianBlur(np.isin(label, fparts).astype(np.float32), (0, 0), us), (W, H),
                   interpolation=cv2.INTER_LINEAR) > 0.5   # smooth figure contour at full res
    pm = puppet(cfg, f)
    Fp = F.copy()
    if pm:
        for m in pm.values():
            Fp |= m > 127
    out = np.empty((H, W, 3), np.float32); out[:] = PAPER
    a = alpha_set.astype(np.float32)[..., None] / 255
    out = out * (1 - a) + INK * a
    if xl is not None and xl.any():   # ruled structure lines: paper over ink, ink over paper, never over a figure
        if Fp.any():
            xl = np.where(cv2.dilate(Fp.astype(np.uint8), _disk(cfg['rim'] + 10)) > 0, 0, xl).astype(np.uint8)
        x = xl.astype(np.float32)[..., None] / 255
        flip = np.where((alpha_set > 127)[..., None], PAPER, INK).astype(np.float32)
        out = out * (1 - x) + flip * x
    sl = speed_lines(cfg, seed, Fp, rgb)
    if sl.any():
        b = (sl.astype(np.float32) / 255 * (alpha_set < 128))[..., None]
        out = out * (1 - b) + INK * b
    flash = f is not None and f in cfg.get('flash', ())
    if F.any() and flash:   # notan flash at the hit: figures solid ink, Lucy's jacket red, sneakers paper
        def up(m):
            return cv2.resize(cv2.GaussianBlur(m.astype(np.float32), (0, 0), us), (W, H),
                              interpolation=cv2.INTER_LINEAR) > 0.5
        # each figure takes the tone opposite its ground: ink on paper, paper on ink
        n, cc = cv2.connectedComponents(F.astype(np.uint8), connectivity=8)
        ring = (cv2.dilate(F.astype(np.uint8), _disk(14)) > 0) & ~F
        ink_g = np.bincount(cv2.dilate(cc.astype(np.float32), _disk(14)).astype(np.int32)[ring],
                            weights=(alpha_set[ring] > 127).astype(np.float32), minlength=n)
        all_g = np.bincount(cv2.dilate(cc.astype(np.float32), _disk(14)).astype(np.int32)[ring], minlength=n)
        on_ink = (ink_g / np.maximum(all_g, 1)) > 0.85
        on_ink[0] = False
        pf = on_ink[cc] & F
        out[F] = INK
        out[pf] = PAPER
        out[F & up(np.isin(label, (LR, LS)))] = RED
        out[F & ~pf & up(label == WH)] = PAPER
        la, _ = line_art(rgb, cfg['cel'].get('lines', dict(k=9, t=34, amin=220))) if rgb is not None else (None, None)
        if la is not None:   # the source's strongest strokes, in the opposite tone inside each figure
            dIn = cv2.distanceTransform(F.astype(np.uint8), cv2.DIST_L2, 3)
            la = cv2.GaussianBlur((la & (dIn > 6)).astype(np.float32), (0, 0), 1.0) > 0.42
            la &= ~small_parts(la, 220)
            out[la & pf] = INK
            out[la & ~pf & ~up(np.isin(label, (LR, LS)))] = PAPER
    elif F.any() and rgb is not None:
        _, lab, _ = prep(rgb)
        idx, lut, rof = cel(cfg, label, lab)
        idf = cv2.medianBlur(cv2.resize(nearest_fill(idx, idx == 0) if (idx > 0).any() else idx, (W, H),
                                        interpolation=cv2.INTER_NEAREST), 5)
        out[F] = lut[idf[F]]
        cp = cfg['cel']
        # ink where the cel regions meet (hair / face / jacket / hands), not between tones of one region
        rg = rof[idf]
        k3 = np.ones((3, 3), np.uint8)
        seam = (cv2.dilate(rg, k3) != cv2.erode(rg, k3)) & F
        out[seam] = INK
        # the source's strongest inner strokes, smoothed, short bits dropped
        lp = cp.get('lines', dict(k=9, t=34, amin=220))
        la, _ = line_art(rgb, lp)
        dIn = cv2.distanceTransform(F.astype(np.uint8), cv2.DIST_L2, 3)
        inner = dIn > 5
        la = cv2.GaussianBlur((la & inner).astype(np.float32), (0, 0), 1.0) > 0.42
        la &= ~small_parts(la, lp['amin'])
        out[la] = INK
        # solid ink contour round the whole figure
        cw = cp.get('contour', 3)
        out[F & (dIn <= cw)] = INK
    if pm:   # clean posed silhouette: ink body, red jacket, paper sneakers, ink contour
        cont = np.zeros((H, W), np.uint8)
        for m in pm.values():
            cont = np.maximum(cont, m)
        cont = cv2.dilate(cont, _disk(2))
        x = cont.astype(np.float32)[..., None] / 255
        out = out * (1 - x) + INK * x
        for col, rgbv in (('ink', INK), ('red', RED), ('paper', PAPER)):
            if col in pm:
                x = pm[col].astype(np.float32)[..., None] / 255
                out = out * (1 - x) + rgbv * x
    # paper rim where a figure meets set ink
    rr = cfg['rim'] * (2 if flash else 1)
    dOut = cv2.distanceTransform((~Fp).astype(np.uint8), cv2.DIST_L2, 3)
    rim = (dOut > 2) & (dOut <= rr + 2) & (alpha_set > 100)
    if f is not None:   # not where the hand-drawn zone cut a figure (it runs on into set ink there)
        z = cfg.get('zones', {}).get('F')
        p = interp_polys(z, f) if z else None
        if p:
            zf = raster(p, W, H, 1.0).astype(np.uint8)
            cut = F & ~(cv2.erode(zf, _disk(3)) > 0)
            if cut.any():
                rim &= cv2.distanceTransform((~cut).astype(np.uint8), cv2.DIST_L2, 3) > rr + 10
    out[rim] = PAPER
    out = cv2.GaussianBlur(out, (3, 3), 0.6)
    return np.clip(out + 0.5, 0, 255).astype(np.uint8), raw


def carry_warp(src_a, src_b):
    """Camera move from drawing a to drawing b for carrying set shapes: identity if they match,
    None at a cut (ECC fails or the move is implausible)."""
    ga = cv2.cvtColor(cv2.resize(src_a, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
    gb = cv2.cvtColor(cv2.resize(src_b, (480, 270), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
    if np.abs(ga - gb).mean() < 0.6:
        return np.eye(2, 3, dtype=np.float32)
    return cam_warp(src_a, src_b, 320)


def cam_warp(src_a, src_b, w=480):
    """Affine taking frame a's picture onto frame b's (ECC on grey at w px), or None."""
    ga = cv2.cvtColor(cv2.resize(src_a, (w, w * 9 // 16), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
    gb = cv2.cvtColor(cv2.resize(src_b, (w, w * 9 // 16), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
    if np.abs(ga - gb).mean() < 0.6:
        return None
    M = np.eye(2, 3, dtype=np.float32)
    try:
        _, M = cv2.findTransformECC(ga, gb, M, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), None, 5)
    except cv2.error:
        return None
    M = M.copy(); M[:, 2] *= W / w
    A = M[:, :2]
    sv = np.linalg.svd(A, compute_uv=False)
    if sv.max() > 1.25 or sv.min() < 0.8 or np.abs(M[:, 2]).max() > 400:   # a whip ECC cannot follow: plain hold
        return None
    return M
