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
