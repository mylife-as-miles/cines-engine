#!/usr/bin/env python3
"""Free edits to an illustrated character sheet, on a copy (the generated sheet stays untouched).

    /home/user/ocio/.venv/bin/python -I tools/sheet_edit.py IN.png OUT.png [--skin TARGET.jpg] [--style]

--skin TARGET  recolour the character's skin to the complexion of TARGET (a photo of the character): the skin is
               found by colour, grown to take in its shadow side and holes, and matched to TARGET's skin by
               histogram on L* and by mean and spread on a*/b*. Shading, freckles and ink lines are kept, and
               the eye whites are left alone (low chroma, bright).
--style        push the drawing toward the author's style references: shadows cooled toward violet, a violet-blue
               rim light on the frame-right edges of each figure, and a halftone dot screen in the shadows.
--scene        with --style, for a location with no plain backdrop: the whole frame is the subject, so no rim light;
               the violet shadows and the halftone only.
"""
import argparse, cv2, numpy as np

def lab(img):
    x = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    return x[..., 0] * 100 / 255, x[..., 1] - 128, x[..., 2] - 128

def to_bgr(L, a, b):
    x = np.dstack([L * 255 / 100, a + 128, b + 128]).clip(0, 255).astype(np.uint8)
    return cv2.cvtColor(x, cv2.COLOR_LAB2BGR)

def figure_mask(img):
    """What is drawn, against a plain backdrop that may be a soft gradient with painted grain.
    The backdrop is every smooth, colourless area that reaches the frame's edge (each panel's backdrop touches it,
    whatever divides the panels); everything else is the figure, so grey cloth enclosed by ink stays figure."""
    L, a, b = lab(img)
    Ls = cv2.GaussianBlur(L, (0, 0), 1.5)
    mu = cv2.blur(Ls, (13, 13)); sd = np.sqrt(np.maximum(cv2.blur(Ls * Ls, (13, 13)) - mu * mu, 0))
    chroma = np.hypot(cv2.GaussianBlur(a, (0, 0), 2), cv2.GaussianBlur(b, (0, 0), 2))
    edge = np.concatenate([sd[:30].ravel(), sd[-30:].ravel(), sd[:, :30].ravel(), sd[:, -30:].ravel()])
    tsd = max(2.5, 2.5 * np.median(edge))                                 # the backdrop's own grain, with room
    bglike = ((chroma < 9) & (sd < tsd)).astype(np.uint8)
    bglike = cv2.morphologyEx(bglike, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lbl = cv2.connectedComponents(bglike)
    border = np.unique(np.concatenate([lbl[0], lbl[-1], lbl[:, 0], lbl[:, -1]]))
    border = border[border > 0]
    bg = np.isin(lbl, border)
    bg = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    m = (1 - bg).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))   # panel dividers are not figures
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] > m.size * 0.001
    return keep[lbl].astype(np.uint8)

def skin_mask(img, fig):
    L, a, b = lab(img)
    core = ((a > 9) & (b > 6) & (L > 35) & (L < 92) & (fig > 0)).astype(np.uint8)
    core = cv2.morphologyEx(core, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    broad = ((a > 3) & (L > 14) & (fig > 0)).astype(np.uint8)            # the shadow side, lips, ears
    n, lbl = cv2.connectedComponents(broad)
    keep = np.unique(lbl[core > 0]); keep = keep[keep > 0]
    region = np.isin(lbl, keep).astype(np.uint8) | core
    region = cv2.morphologyEx(region, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    # fill holes (eyes, brows, highlights) inside each skin area
    inv = (1 - region).astype(np.uint8)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if x > 0 and y > 0 and x + w < img.shape[1] and y + h < img.shape[0] and area < 40000:
            region[lbl == i] = 1
    region &= fig
    return region

def target_stats(photo):
    L, a, b = lab(photo)
    h, w = L.shape
    box = np.zeros_like(L, bool); box[int(h * .12):int(h * .62), int(w * .12):int(w * .62)] = True
    sk = box & (a > 5) & (b > 8) & (L > 20) & (L < 85)
    return L[sk], a[sk], b[sk]

def match_hist(src, ref):
    s = np.sort(src); r = np.sort(ref)
    q = np.linspace(0, 1, 256)
    sq = np.quantile(s, q); rq = np.quantile(r, q)
    return np.interp(src, sq, rq)

def recolour_skin(img, photo):
    fig = figure_mask(img)
    reg = skin_mask(img, fig)
    L, a, b = lab(img)
    tL, ta, tb = target_stats(photo)
    chroma = np.hypot(a, b)
    eyewhite = (chroma < 6) & (L > 70)
    use = (reg > 0) & ~eyewhite & (L > 12)
    srcL = L[use]
    # match the skin-coloured pixels' L to the photo's skin; ink and very dark marks keep their own L
    core = use & (chroma > 6)
    sq = np.quantile(L[core], np.linspace(0, 1, 256)); rq = np.quantile(tL, np.linspace(0, 1, 256))
    newL = L.copy(); newL[use] = np.interp(L[use], sq, rq)
    newL = np.where(L < 18, L, newL)                                       # keep the ink
    na = a.copy(); nb = b.copy()
    for ch, t, out in ((a, ta, na), (b, tb, nb)):
        mu, sd = ch[core].mean(), ch[core].std() + 1e-6
        out[use] = ((ch[use] - mu) / sd * t.std() + t.mean()) * 1.15            # a little richer, as the style refs
    w = cv2.GaussianBlur(use.astype(np.float32), (0, 0), 2.0)
    w = np.where(eyewhite, 0, w)
    Lo = L * (1 - w) + newL * w; ao = a * (1 - w) + na * w; bo = b * (1 - w) + nb * w
    return to_bgr(Lo, ao, bo), reg

def style_push(img, scene=False, scene_rim=False):
    fig = np.ones(img.shape[:2], np.uint8) if scene else figure_mask(img)
    out = img.astype(np.float32)
    L, a, b = lab(img)
    figf = cv2.GaussianBlur(fig.astype(np.float32), (0, 0), 1.0)
    # 1. shadows cooled toward violet: the darker than its neighbourhood, the more violet
    local = cv2.GaussianBlur(L, (0, 0), 25)
    shade = np.clip((local - L) / 18.0, 0, 1) * (L > 12) * figf
    violet = np.array([150, 60, 90], np.float32)                           # BGR, a muted violet
    out = out * (1 - 0.28 * shade[..., None]) + violet * (0.28 * shade[..., None])
    # 2b. the character rim, for a scene: a violet-blue edge on the frame-right side of
    #     dark shapes (where it gets brighter to the right), on the shape's own side
    if scene and scene_rim:
        Lb = cv2.GaussianBlur(L, (0, 0), 1.5)
        gx = cv2.Sobel(Lb, cv2.CV_32F, 1, 0, ksize=3)
        e = np.clip((gx - 6.0) / 30.0, 0, 1)                               # a clear step up to the right
        rim = np.zeros_like(e)
        for k in range(1, 9):                                              # carry it a few pixels into the shape
            rim = np.maximum(rim, np.roll(e, -k, axis=1) * (1 - (k - 1) / 8.0))
        rim *= np.clip(1.0 - Lb / 70.0, 0, 1)                              # only on the darker side of the step
        rim = cv2.GaussianBlur(rim, (0, 0), 1.2)
        rimc = np.array([255, 120, 140], np.float32)                       # BGR violet-blue, as the characters
        out = 255 - (255 - out) * (1 - 0.75 * rim[..., None] * (1 - (255 - rimc) / 255))
    # 2. a violet-blue rim on the frame-right edge of each figure (not for a scene)
    if not scene:
        dist = cv2.distanceTransform(fig, cv2.DIST_L2, 5)
        gx = cv2.Sobel(cv2.GaussianBlur(dist, (0, 0), 3), cv2.CV_32F, 1, 0, ksize=5)
        right = np.clip(-gx / (np.abs(gx).max() * 0.15 + 1e-6), 0, 1)    # distance falls toward the right edge
        rim = np.clip(1 - dist / 22.0, 0, 1) ** 0.8 * right * (fig > 0)
        rim = cv2.GaussianBlur(rim, (0, 0), 2.0)
        rimc = np.array([255, 120, 140], np.float32)                       # BGR violet-blue
        out = 255 - (255 - out) * (1 - 0.85 * rim[..., None] * (1 - (255 - rimc) / 255))   # screen
    # 3. a halftone dot screen in the shadows, 45 degrees
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    per = 9.0
    u = (xx + yy) / np.sqrt(2) / per; v = (xx - yy) / np.sqrt(2) / per
    dd = np.hypot(u - np.round(u), v - np.round(v))                       # 0 at dot centres, ~0.7 at corners
    radius = 0.12 + 0.30 * shade
    dots = (dd < radius).astype(np.float32) * (shade > 0.15) * figf
    dots = cv2.GaussianBlur(dots, (0, 0), 0.6)
    out = out * (1 - 0.22 * dots[..., None])
    return out.clip(0, 255).astype(np.uint8)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--skin'); ap.add_argument('--style', action='store_true'); ap.add_argument('--mask')
    ap.add_argument('--scene', action='store_true')
    ap.add_argument('--rim', action='store_true', help='with --scene: the characters\' violet-blue rim on dark shapes')
    o = ap.parse_args()
    img = cv2.imread(o.inp)
    if o.skin:
        img, reg = recolour_skin(img, cv2.imread(o.skin))
        if o.mask: cv2.imwrite(o.mask, reg * 255)
    if o.style:
        img = style_push(img, scene=o.scene, scene_rim=o.rim)
    cv2.imwrite(o.out, img, [cv2.IMWRITE_JPEG_QUALITY, 95] if o.out.endswith('.jpg') else [])
    print('wrote', o.out)

if __name__ == '__main__':
    main()
