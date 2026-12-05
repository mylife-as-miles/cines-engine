#!/usr/bin/env python3
"""Style test: Serath's drawn sheet pushed toward the author's reference style, here, free. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/style_edit_c01.py
        ->  out/refs/STYLE_C01_t1_edit.png          full size
            refs/candidates/STYLE_C01_t1_edit.jpg   the copy kept with the film
            out/review/style_test/STYLE_C01_before_after.jpg   the take as it came, above the edit

The take (refs/candidates/STYLE_C01_t1.jpg) came back as a soft painted portrait with an ink outline. The author's
pictures are flat, hard-edged planes of colour, a dark ink line, halftone dots and hatching in the shadows, violet
light on the shadow side and a lilac edge. The author, 30 November: "No I mean free edit". So this changes how the
take is drawn, by arithmetic on its own pixels:

  planes     each material (skin, white cloth, gold, hair) is smoothed and its tones cut into a few flat steps; the
             flat steps are laid over the smoothed painting, so a plane keeps a little of its own gradient
  colour     the shadow steps turn toward violet-blue; lit skin is warmer and fuller; a lilac edge down the left
  screens    halftone dots in one middle shadow step, fine hatching in the deepest
  line       the take's own ink, a little heavier; nothing invented

A first build cut everything into hard steps and drew a line wherever tone changed: it came out as a woodcut, the
eyes black, the grey gone from her hair. A filter that strong destroys the drawing it is meant to restyle.

What no filter does: redraw her features. The larger eyes and the simplified nose and lips of the reference pictures
are drawing decisions. The take stays untouched beside the edit.
"""
import os
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
SRC, OUT = P('out/refs/STYLE_C01_t1.png'), P('out/refs/STYLE_C01_t1_edit.png')

NAMES = ('skin', 'cloth', 'gold', 'hair', 'grey')
STEPS = {'skin': 4, 'cloth': 3, 'gold': 3, 'hair': 2, 'grey': 3}      # flat tones per material
FLAT = {'skin': 0.62, 'cloth': 0.55, 'gold': 0.35, 'hair': 0.45, 'grey': 0.40}   # how much of the flat step lies over the painting
SHADE = {'skin': 0.50, 'cloth': 0.55, 'gold': 0.15, 'hair': 0.40, 'grey': 0.20}  # how far the darkest tone of a material turns violet
DOT_PITCH, HATCH_PITCH = 11.0, 7.0                                    # px at the take's 2720 px width
VIOLET = np.array([-3.0, 13.0, -28.0], np.float32)                    # where a shadow goes, in L, a, b
LILAC = np.array([82.0, 12.0, -22.0], np.float32)                     # the edge of light
INK = np.array([7.0, 6.0, -10.0], np.float32)                         # near-black, a little violet


def to_lab(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    return np.dstack([lab[..., 0] * 100.0 / 255.0, lab[..., 1] - 128.0, lab[..., 2] - 128.0])


def to_bgr(lab):
    x = np.dstack([lab[..., 0] * 255.0 / 100.0, lab[..., 1] + 128.0, lab[..., 2] + 128.0])
    return cv2.cvtColor(np.clip(x + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def figure(lab):
    """everything that is not the flat grey ground"""
    bg = np.median(np.vstack([lab[10:70, 10:70].reshape(-1, 3), lab[10:70, -70:-10].reshape(-1, 3), lab[-70:-10, 10:70].reshape(-1, 3)]), axis=0)
    m = (np.linalg.norm(lab - bg, axis=2) > 9).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab_, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 4000:
            keep[lab_ == i] = 1
    ff = (1 - keep).copy(); h, w = ff.shape; cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 2)     # holes inside the figure belong to it
    keep[ff == 1] = 1
    return keep.astype(bool), bg


def materials(sm, fig, s):
    """which stuff each pixel is, from its smoothed colour; small islands of one stuff inside another are taken away"""
    L, a, b = sm[..., 0], sm[..., 1], sm[..., 2]; C = np.hypot(a, b)
    lab = np.zeros(L.shape, np.uint8)
    gold = (b > 28) & (L > 40) & (a < 24) & (a > -2)
    skin = (a > 7) & (b > 6) & (L >= 17) & (L < 74) & ~gold
    hair = (L < 17)
    cloth = (L >= 68) & (C < 17) & ~gold & ~skin
    lab[fig] = 5; lab[fig & cloth] = 2; lab[fig & skin] = 1; lab[fig & gold] = 3; lab[fig & hair] = 4
    k = int(2 * round(5 * s) + 1); lab = cv2.medianBlur(lab, k); lab[~fig] = 0
    big = cv2.medianBlur(lab, int(2 * round(24 * s) + 1))                 # what surrounds each place
    for c, small in ((2, 900), (3, 900), (5, 900), (1, 3500)):               # a warm shadow in the coat read as "skin" is not skin
        n, cc, st, _ = cv2.connectedComponentsWithStats((lab == c).astype(np.uint8), 8)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] < small * s * s:
                sel = cc == i; lab[sel] = np.where(big[sel] > 0, big[sel], lab[sel])
    lab[~fig] = 0
    return lab


def steps(L, m, k):
    """cut one material's tones into k flat steps, where the tones themselves fall into groups"""
    v = L[m]; smp = v[:: max(1, v.size // 60000)].reshape(-1, 1).astype(np.float32)
    _, _, cen = cv2.kmeans(smp, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.1), 3, cv2.KMEANS_PP_CENTERS)
    cen = np.sort(cen.ravel()); edges = (cen[1:] + cen[:-1]) / 2
    lev = np.zeros(L.shape, np.uint8); lev[m] = np.searchsorted(edges, v)
    return lev, len(edges) + 1


def main():
    src = cv2.imread(SRC); assert src is not None, SRC
    H, W = src.shape[:2]; s = W / 2720.0
    lab0 = to_lab(src); fig, bg = figure(lab0)
    sm_bgr = cv2.bilateralFilter(cv2.pyrMeanShiftFiltering(src, sp=int(22 * s), sr=34, maxLevel=2), 11, 36, 11)     # the painting without its brushwork
    sm = to_lab(sm_bgr); which = materials(sm, fig, s)
    out = sm.copy(); out[~fig] = bg
    rel = np.zeros((H, W), np.float32)                                   # 0 the darkest step of its material, 1 the lightest
    for idx, name in enumerate(NAMES, 1):
        m = which == idx
        if m.sum() < 200:
            continue
        L = sm[..., 0]; lo, hi = np.percentile(L[m], [3, 97]); span = max(hi - lo, 1.0)
        depth = np.clip((hi - L) / span, 0, 1) ** 1.3                    # how deep in shadow, by the painting itself
        base = sm + (depth * SHADE[name])[..., None] * VIOLET            # the painting, its shadows turned violet
        lev, n = steps(L, m, STEPS[name]); k = int(2 * round(7 * s) + 1)
        lev = cv2.medianBlur(cv2.medianBlur(lev, k), k)                   # clean, simple shapes
        flat = np.zeros_like(sm)
        for i in range(n):
            sel = m & (lev == i)
            if sel.any():
                flat[sel] = base[sel].mean(0)
        mix = FLAT[name]; o = flat * mix + base * (1 - mix)
        if name == 'skin':
            lit = (1 - depth)[..., None]; o[..., 1:] *= (1.0 + 0.28 * lit)   # warmer, fuller browns where the light is
            o[..., 0] += 2.5 * (1 - depth)
        if name == 'gold':
            o[..., 1:] *= 1.18; o[..., 0] += 2.0
        out[m] = o[m]; rel[m] = lev[m] / max(n - 1, 1)
    # --- where the take draws something small and exact (the eyes, the line of the lips, the collar's catch), its own drawing
    #     is kept, in the new colours: a filter that flattens an eye has lost the face
    g0 = lab0[..., 0]; det = np.abs(cv2.Laplacian(cv2.GaussianBlur(g0, (0, 0), 1.2 * s), cv2.CV_32F, ksize=3))
    det = cv2.GaussianBlur(det, (0, 0), 6 * s); det = np.clip((det - 0.55) / 0.9, 0, 1) * 0.85
    det[(which == NAMES.index('hair') + 1) | (which == NAMES.index('cloth') + 1) | ~fig] = 0
    det = cv2.GaussianBlur(det, (0, 0), 2 * s)[..., None]
    keepd = lab0.copy(); lo_, hi_ = np.percentile(g0[which == 1], [3, 97]); dp = np.clip((hi_ - g0) / max(hi_ - lo_, 1), 0, 1) ** 1.3
    keepd = keepd + (dp * 0.35)[..., None] * VIOLET; keepd[..., 1:] *= 1.12
    out = out * (1 - det) + keepd * det
    # --- screens: dots in a middle shadow step, hatching in the deepest
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = DOT_PITCH * s; u = (xx + yy) * 0.7071 / p; v = (yy - xx) * 0.7071 / p
    d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5)
    hatch = (((xx * 0.5 + yy * 0.866) / (HATCH_PITCH * s)) % 1.0) < 0.26
    for name, lo, hi, r, dl in (('skin', 0.30, 0.40, 0.26, +6.0), ('cloth', 0.45, 0.55, 0.24, -5.0)):
        m = (which == NAMES.index(name) + 1) & (rel >= lo) & (rel <= hi) & (d < r) & (det[..., 0] < 0.12)      # no dots over the eyes and the lips
        out[m, 0] += dl; out[m, 1] += 2.0; out[m, 2] -= 5.0
    for name, dl in (('skin', -4.0), ('cloth', -5.0)):
        m = (which == NAMES.index(name) + 1) & (rel <= 0.05) & hatch
        out[m, 0] += dl; out[m, 2] -= 4.0
    # --- the edge of light: a lilac band just inside the figure's left-facing outline
    fm = cv2.GaussianBlur(fig.astype(np.float32), (0, 0), 5 * s); gx = cv2.Sobel(fm, cv2.CV_32F, 1, 0); gy = cv2.Sobel(fm, cv2.CV_32F, 0, 1)
    din = cv2.distanceTransform(fig.astype(np.uint8), cv2.DIST_L2, 5)
    rim = fig & (din > 2.5 * s) & (din < 9 * s) & (gx > 0.02) & (gx > np.abs(gy) * 0.8)
    rim = cv2.morphologyEx(rim.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32)
    rim = cv2.GaussianBlur(rim, (0, 0), 0.8 * s)[..., None] * 0.7
    out = out * (1 - rim) + LILAC * rim
    # --- the line: only what is ink in the take, a little heavier
    g = lab0[..., 0]; ke = int(13 * s) | 1
    bh = cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (ke, ke)))
    ink = fig & (which != NAMES.index('hair') + 1) & (((bh > 15) & (g < 20)) | (g < 7.5))
    ink = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    ink |= cv2.morphologyEx(fig.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(bool)
    ink = cv2.dilate(ink.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(np.float32)
    ink = np.clip(cv2.GaussianBlur(ink, (0, 0), 0.8 * s) * 1.35, 0, 1)[..., None]
    out = out * (1 - ink) + INK * ink
    res = cv2.GaussianBlur(to_bgr(out), (0, 0), 0.5)                     # take the stair-steps off the plane edges
    os.makedirs(P('out/refs'), exist_ok=True); cv2.imwrite(OUT, res)
    cv2.imwrite(P('refs/candidates/STYLE_C01_t1_edit.jpg'), res, [cv2.IMWRITE_JPEG_QUALITY, 94])
    os.makedirs(P('out/review/style_test'), exist_ok=True)
    cv2.imwrite(P('out/review/style_test/STYLE_C01_before_after.jpg'), np.vstack([src, np.full((24, W, 3), 20, np.uint8), res]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('wrote', os.path.relpath(OUT, HERE), res.shape, '| share of the figure by material:', {n: round(float((which == i + 1).sum() / fig.sum()), 3) for i, n in enumerate(NAMES)})


if __name__ == '__main__':
    main()
