"""Redraws the catching palm of master frame 2722 ("Second heel hook and catch").
Run once: writes catch_2722_patch.png (RGBA over the ROI) that fix_catch.py composites.

No neural or generative model is used. The cleanup pass's flat-vector palm is replaced
by a drawing made here in code: a hand-placed silhouette (traced from the cleanup
pass's own palm, with rounded finger ends, a rounded thumb and a smooth heel instead of
the vector points and the jagged bottom), two-tone cel shading (finger shadows from an
inflated silhouette lit from the upper left, one drawn hollow-of-the-palm shadow),
ink drawn with a varying weight, hand-placed tapered creases, and the cleanup pass's
own effect arcs kept on top."""
import sys, numpy as np, cv2

IDX = 2722
ROI = (0, 780, 230, 1360)  # y0, y1, x0, x1 in the 1920x1080 frame
HERE = '/dev/shm/mw/fix_catch'
SS = 4  # supersampling for drawn shapes and strokes

def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def fill_holes(m, amax=30000):
    m = m.astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - m, 4)
    out = m.copy()
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if x > 0 and y > 0 and x + w < m.shape[1] and y + h < m.shape[0] and a < amax:
            out[lab == k] = 1
    return out

def big_components(m, amin):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    keep = np.zeros(m.shape, np.uint8)
    for k in range(1, n):
        if st[k, 4] >= amin:
            keep[lab == k] = 1
    return keep

def catmull(pts, n=20, closed=False):
    pts = np.asarray(pts, np.float64)
    if closed:
        P = np.vstack([pts[-1], pts, pts[0], pts[1]])
    else:
        P = np.vstack([pts[0], pts, pts[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-2])
    return np.array(out)


class Canvas:
    """ROI-sized supersampled coverage drawing."""
    def __init__(self, shape, y0, x0):
        self.h, self.w = shape
        self.y0, self.x0 = y0, x0

    def _pts(self, pts):
        return np.round((np.asarray(pts, np.float64) - [self.x0, self.y0]) * SS + (SS - 1) / 2).astype(np.int32)

    def fill(self, polys):
        m = np.zeros((self.h * SS, self.w * SS), np.uint8)
        for p in polys:  # one at a time: a union, not even-odd
            cv2.fillPoly(m, [self._pts(p)], 255, lineType=cv2.LINE_8)
        return cv2.resize(m, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

    def stroke(self, pts, w0, w1, wmid=None, taper=(0.25, 0.25)):
        """tapered brush stroke along a catmull-rom curve. Widths in px at 1x."""
        c = catmull(pts, n=12)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        t = seg / max(seg[-1], 1e-6)
        k = int(max(seg[-1] * SS / 1.5, 2))
        tt = np.linspace(0, 1, k)
        xs = np.interp(tt, t, c[:, 0]); ys = np.interp(tt, t, c[:, 1])
        if wmid is None:
            wmid = max(w0, w1)
        a, b = taper
        wid = np.where(tt < a, w0 + (wmid - w0) * smoothstep(0, a, tt),
                       np.where(tt > 1 - b, wmid + (w1 - wmid) * smoothstep(1 - b, 1, tt), wmid))
        m = np.zeros((self.h * SS, self.w * SS), np.uint8)
        P = self._pts(np.c_[xs, ys])
        for (px, py), wd in zip(P, wid):
            r = max(int(round(wd * SS / 2)), 1)
            cv2.circle(m, (int(px), int(py)), r, 255, -1, lineType=cv2.LINE_8)
        return cv2.resize(m, (self.w, self.h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


# ---------------- the drawing (full-frame coordinates) ----------------
# traced from the cleanup pass's palm; finger ends and the thumb rounded, heel smoothed
INDEX = [(484, 372), (474, 320), (468, 262), (467, 205), (474, 158), (487, 132), (508, 119), (535, 115),
         (558, 120), (573, 134), (583, 165), (591, 205), (598, 240), (614, 270), (634, 300), (640, 340), (560, 390)]
MIDDLE = [(646, 330), (645, 290), (647, 230), (650, 170), (657, 118), (668, 87), (686, 71), (710, 65),
          (732, 70), (745, 87), (749, 120), (746, 165), (746, 210), (752, 240), (760, 262), (775, 330), (700, 360)]
RING = [(758, 300), (762, 256), (772, 220), (788, 172), (805, 134), (826, 99), (850, 78), (878, 70),
        (902, 80), (915, 100), (914, 140), (909, 185), (906, 226), (902, 300), (880, 360), (800, 360)]
LITTLE = [(892, 300), (906, 228), (940, 198), (985, 160), (1032, 122), (1076, 92), (1118, 71), (1152, 62),
          (1178, 66), (1194, 86), (1196, 112), (1182, 140), (1156, 170), (1124, 206), (1094, 256), (1062, 306),
          (1030, 360), (940, 430), (884, 380), (884, 320)]
PALM = [(482, 352), (440, 385), (400, 425), (362, 470), (334, 514), (316, 550), (310, 571),
        (320, 587), (348, 590), (400, 583), (450, 583), (490, 591), (532, 603), (592, 616), (652, 626), (716, 632),
        (800, 642), (850, 600), (905, 470), (930, 380), (900, 300), (840, 300), (780, 290), (700, 310), (640, 312), (520, 340)]
# hollow of the palm (shadow), bounded on the left by the lit ball of the thumb
HOLLOW = [(512, 398), (560, 382), (630, 392), (700, 384), (770, 400), (830, 444), (880, 470), (880, 700),
          (790, 640), (690, 622), (612, 598), (560, 562), (530, 510), (516, 450)]
# creases: (points, start width, end width, mid width)
CREASES = [
    ([(505, 404), (516, 460), (532, 515), (556, 566), (586, 604)], 1.0, 0.8, 3.0),   # life line round the thumb
    ([(842, 438), (790, 424), (730, 420), (672, 428), (624, 440)], 2.6, 0.8, 2.8),   # heart line
    ([(600, 470), (660, 478), (720, 470), (770, 456)], 0.8, 0.8, 2.2),              # head line
    ([(498, 206), (530, 211), (560, 206)], 0.8, 0.8, 2.2),  # index joints
    ([(500, 262), (532, 268), (566, 262)], 0.8, 0.8, 2.0),
    ([(675, 150), (700, 154), (728, 150)], 0.8, 0.8, 2.0),  # middle joints
    ([(668, 214), (697, 219), (728, 214)], 0.8, 0.8, 2.0),
    ([(828, 156), (857, 160), (888, 156)], 0.8, 0.8, 2.0),  # ring joints
    ([(812, 214), (842, 220), (874, 216)], 0.8, 0.8, 2.0),
    ([(1060, 148), (1080, 168), (1092, 192)], 0.8, 0.8, 2.0),  # little-finger joints
    ([(990, 200), (1008, 222), (1018, 246)], 0.8, 0.8, 2.0),
    ([(906, 230), (894, 270), (880, 310), (872, 340)], 3.2, 0.8, 3.0),  # split between the last two fingers
]
# the cleanup pass's effect arcs that cross the hand, kept on top (corridors to find them)
ARCS = [
    [(350, 300), (358, 380), (375, 440), (405, 495), (450, 545), (510, 585), (570, 608), (640, 622)],
    [(322, 495), (380, 522), (440, 556), (500, 600), (540, 642)],
    [(1175, 80), (1080, 130), (1000, 190), (930, 255), (890, 320), (866, 400), (860, 480), (868, 560), (885, 612)],
]


def build(f, params=None):
    p = dict(Rc=34.0, form_thr=0.24, ink=(58, 34, 32), w0=3.4, w_dark=1.6, w_lit=1.0,
             grad=0.07, mott=6.0, grain=2.2, crease_ink=(70, 38, 34), halo_r=80, halo_ymax=560, air=0.10)
    if params:
        p.update(params)
    y0, y1, x0, x1 = ROI
    fr = f[y0:y1, x0:x1].copy()
    F = fr.astype(np.int16)
    H, W = fr.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    yy = yy + y0; xx = xx + x0
    cv_ = Canvas((H, W), y0, x0)

    def near(c, t):
        return np.abs(F - np.array(c, np.int16)).max(2) <= t

    # --- what the cleanup pass drew: the flat palm and the smear in front of it
    BASE, SHAD, HIL, HIL2 = (208, 134, 98), (164, 89, 71), (232, 160, 121), (245, 170, 121)
    SM1, SM2, SM3 = (245, 219, 196), (231, 202, 182), (178, 128, 113)
    box = ((yy < 700) & (xx > 280) & (xx < 1260)).astype(np.uint8)
    FILL = big_components((near(BASE, 9) | near(SHAD, 9) | near(HIL, 9) | near(HIL2, 9)) & box, 150)
    SMEAR = big_components(near(SM1, 12) | near(SM2, 12) | near(SM3, 12), 2000)
    SMEAR = cv2.morphologyEx(SMEAR, cv2.MORPH_CLOSE, disk(4))
    SMEARX = cv2.dilate(SMEAR, disk(5))  # smear with its own ink edge
    P = fill_holes(cv2.morphologyEx(FILL, cv2.MORPH_CLOSE, disk(3)))
    Q = fill_holes((cv2.dilate(P, disk(6)) & (1 - SMEARX)) | (P & SMEARX))  # old palm incl. its ink

    # --- new silhouette
    shapes = [catmull(s, n=16, closed=True) for s in (INDEX, MIDDLE, RING, LITTLE, PALM)]
    A_sil = cv_.fill(shapes) * (1 - SMEAR)
    Qnew = (A_sil > 0.5).astype(np.uint8)

    # background where the old palm was and the new one is not (inpainted from around)
    hole = (cv2.dilate(Q | Qnew, disk(3)) & (1 - SMEAR)).astype(np.uint8)
    bg = cv2.inpaint(fr, hole, 6, cv2.INPAINT_TELEA).astype(np.float32)

    # --- form: inflated silhouette, the hand continuing under the smear, lit from the upper left
    Qd = Qnew | (SMEAR & cv2.dilate(Qnew, disk(40)))
    Qd = cv2.morphologyEx(Qd, cv2.MORPH_CLOSE, disk(9))
    D = cv2.distanceTransform(Qd, cv2.DIST_L2, 5)
    Rc = p['Rc']
    d = np.clip(D, 0, Rc)
    hgt = cv2.GaussianBlur(np.sqrt(np.maximum(d * (2 * Rc - d), 0)), (0, 0), 3.0)
    hx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8
    hy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    nrm = np.dstack([-hx, -hy, np.ones_like(hgt)])
    nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
    L = np.array([-0.55, -0.65, 0.5]); L /= np.linalg.norm(L)
    lam = (nrm * L).sum(2)
    sh_form = smoothstep(p['form_thr'] + 0.025, p['form_thr'] - 0.025, lam)
    hollow = cv_.fill([catmull(HOLLOW, n=16, closed=True)])
    shadow = np.maximum(sh_form, hollow)
    deep = smoothstep(-0.25, -0.40, lam) * shadow

    C_base = np.array([207, 134, 99], np.float32)
    C_shad = np.array([153, 87, 66], np.float32)
    C_deep = np.array([130, 72, 56], np.float32)
    col = np.ones((H, W, 1), np.float32) * C_base
    col = col * (1 - shadow[..., None]) + C_shad * shadow[..., None]
    col = col * (1 - deep[..., None]) + C_deep * deep[..., None]
    gr = np.clip((yy - 80) / 560.0, 0, 1).astype(np.float32)
    col *= (1.0 + p['grad'] * 0.4 - p['grad'] * gr)[..., None]
    # soft airbrush turning away from the light, under the hard cel edges
    air = cv2.GaussianBlur(np.clip(0.55 - lam, 0, 1).astype(np.float32), (0, 0), 6)
    col *= (1.0 - p['air'] * air)[..., None]
    rng = np.random.default_rng(IDX)
    mott = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 7) * p['mott']
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.8) * p['grain']
    col += (mott + grain)[..., None]

    # --- outline: straddles the silhouette edge, heavier where the edge turns from the light
    INK = np.array(p['ink'], np.float32)
    sd = cv2.distanceTransform(Qnew, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - Qnew, cv2.DIST_L2, 5)
    sd = sd - 0.5 * np.sign(sd)  # centre the field on the pixel edge
    sd = cv2.GaussianBlur(sd.astype(np.float32), (0, 0), 0.7)
    Ds = cv2.GaussianBlur(D, (0, 0), 4)
    gx = cv2.Sobel(Ds, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Ds, cv2.CV_32F, 0, 1, ksize=3)
    gn = np.sqrt(gx ** 2 + gy ** 2) + 1e-6
    facing = (-gx * L[0] - gy * L[1]) / gn / np.linalg.norm(L[:2])
    wn = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 16) * 7
    w = p['w0'] + p['w_dark'] * np.clip(-facing, 0, 1) - p['w_lit'] * np.clip(facing, 0, 1) + 0.5 * np.clip(wn, -1, 1)
    lo = -1.0  # the line reaches one pixel outside the fill
    a_ink = np.clip(np.minimum(sd - lo + 0.5, (w + lo) - sd + 0.5), 0, 1)
    a_ink *= (1 - cv2.dilate(SMEARX, disk(2)))  # the smear draws its own edge

    # --- creases (hand-placed, tapered)
    a_cr = np.zeros((H, W), np.float32)
    for pts, w0_, w1_, wm in CREASES:
        a_cr = np.maximum(a_cr, cv_.stroke(pts, w0_, w1_, wm, taper=(0.3, 0.3)))
    a_cr *= smoothstep(1.0, 4.0, sd) * (1 - SMEARX)
    CR = np.array(p['crease_ink'], np.float32)

    # --- the take's orange smudge hugging the old palm outline: sky repainted there
    lum = fr.astype(np.float32).mean(2)
    Fi = fr.astype(np.int16)
    R_, G_, B_ = Fi[..., 0], Fi[..., 1], Fi[..., 2]
    handx = cv2.dilate(Qnew, disk(2))
    zone = (cv2.dilate(Q | Qnew, disk(p['halo_r'])) & (1 - handx) & (1 - SMEARX)).astype(bool)
    # nothing directly below the hand: that is the sleeve
    colb = np.full(W, 10 ** 6)
    for x in range(W):
        ys = np.where(Qnew[:, x])[0]
        if len(ys):
            colb[x] = ys.max() + y0
    zone &= ~((yy > colb[None, :] - 2) & (xx < 830))
    zone &= ~((yy > 600) & (xx < 830))
    skylike = (B_ - R_ > 50) & (B_ > 140) & (lum > 90)
    NAVY = (lum < 100) & (B_ - R_ > 6)
    tophat = lum - cv2.morphologyEx(lum, cv2.MORPH_OPEN, disk(4))
    cream = big_components((tophat > 35) & (lum > 165) & (G_ > 150), 20)  # the thin light effect arc
    cream = cv2.dilate(cream, disk(2)).astype(bool)
    mush = zone & ~skylike & ~cream & ~(NAVY & (yy > 540))
    mush = big_components(mush, 30)
    mush = cv2.dilate(mush, disk(2)) & zone.astype(np.uint8)
    # the stub of the light effect arc that used to cross the thumb: alone it reads as a stray mark
    stub_core = big_components((tophat > 16) & (lum > 125) & (xx > 320) & (xx < 420) & (yy > 250) & (yy < 470), 20)
    stub = cv2.dilate(stub_core, disk(4))
    zone = zone | stub.astype(bool)
    mush = mush | stub
    unknown = (mush | handx | SMEARX | hole | cv2.dilate(cream.astype(np.uint8), disk(4))).astype(np.uint8)
    sky = cv2.inpaint(fr, unknown, 9, cv2.INPAINT_TELEA).astype(np.float32)
    tex = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 3.0) * 7
    sky += tex[..., None] * np.array([0.6, 0.6, 1.0], np.float32)
    a_halo = cv2.GaussianBlur(mush.astype(np.float32), (0, 0), 1.2) * zone

    # --- the sleeve below the heel is carried up to meet the hand (no gap of smudge)
    a_slv = np.zeros((H, W), np.float32)
    slv = np.zeros((H, W, 3), np.float32)
    colv = np.zeros((W, 3), np.float32); have = np.zeros(W, np.float32); ytop = np.zeros(W, int); ybot = np.zeros(W, int)
    for x in range(max(300 - x0, 0), min(830 - x0, W)):
        ys = np.where(Qnew[400 - y0:, x])[0]
        if len(ys) == 0:
            continue
        yb = ys.max() + 400 - y0
        run = 0
        for y in range(yb + 1, min(yb + 70, H - 12)):
            run = run + 1 if NAVY[y, x] else 0
            if run >= 4:
                yn = y - 3
                colv[x] = fr[yn + 3:yn + 16, x].astype(np.float32).mean(0); have[x] = 1
                ytop[x], ybot[x] = yb - 3, yn + 5
                break
    k = cv2.getGaussianKernel(25, 6).ravel()
    num = np.stack([np.convolve(colv[:, c] * have, k, 'same') for c in range(3)], 1)
    den = np.convolve(have, k, 'same')[:, None] + 1e-6
    colv = num / den
    hx_ = np.where(have > 0)[0]
    if len(hx_):
        yb_s = ybot.astype(np.float32).copy()
        yb_s[hx_] = np.convolve(np.pad(ybot[hx_].astype(np.float32), 6, mode='edge'), np.ones(13) / 13, 'valid')
        for x in hx_:
            y_a, y_b = ytop[x], int(round(yb_s[x]))
            a_slv[y_a:y_b, x] = 1
            a_slv[y_b:y_b + 8, x] = np.linspace(0.9, 0.1, 8)[:max(min(8, H - y_b), 0)]
            slv[max(y_a - 4, 0):y_b + 14, x] = colv[x]
    a_slv = cv2.GaussianBlur(a_slv, (0, 0), 1.0)
    a_slv[a_slv < 0.02] = 0
    # the effect arc that comes out from under the heel: carried up to the hand's edge
    arcpx = (R_ - B_ > 5) & (lum < 85) & (yy > 632) & (yy < 720) & (xx > 500) & (xx < 640)
    arcpx = big_components(arcpx, 40).astype(bool)
    a_arc = np.zeros((H, W), np.float32)
    if arcpx.sum() > 40:
        ay, ax = np.nonzero(arcpx)
        coef = np.polyfit(ay + y0, ax + x0, 2)
        arc_col = np.median(fr[arcpx].astype(np.float32), 0)
        ya, yb2 = 560, int(ay.min() + y0 + 14)
        pts = [(np.polyval(coef, y), y) for y in np.linspace(ya, yb2, 5)]
        a_arc = cv_.stroke(pts, 3.8, 3.8, 3.8, taper=(0.01, 0.01)) * (a_slv > 0.3)
    slv += (tex * 0.5)[..., None]

    # --- composite
    src = fr.astype(np.float32)
    under = np.where(hole[..., None] == 1, sky, src)
    under = under * (1 - a_halo[..., None]) + sky * a_halo[..., None]
    under = under * (1 - a_slv[..., None]) + slv * a_slv[..., None]
    if a_arc.any():
        under = under * (1 - a_arc[..., None]) + arc_col * a_arc[..., None]
    out = under * (1 - A_sil[..., None]) + col * A_sil[..., None]
    out = out * (1 - a_cr[..., None]) + CR * a_cr[..., None]
    out = out * (1 - a_ink[..., None]) + INK * a_ink[..., None]
    out = np.where(SMEAR[..., None] == 1, src, out)
    out = np.clip(out + 0.5, 0, 255).astype(np.uint8)
    full = f.copy(); full[y0:y1, x0:x1] = out
    dbg = dict(lam=lam, shadow=shadow, A_sil=A_sil, Q=Q, Qnew=Qnew, a_ink=a_ink, mush=mush, a_slv=a_slv)
    return full, dbg


def save_views(f, full, tag=''):
    c = np.hstack([f[0:760, 250:1350], full[0:760, 250:1350]])
    cv2.imwrite(HERE + f'/dev_cmp{tag}.jpg', c[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 92])
    for name, (a, b, c0, c1) in dict(A=(50, 430, 420, 980), B=(330, 700, 280, 880), C=(40, 420, 840, 1260)).items():
        z = np.hstack([f[a:b, c0:c1], full[a:b, c0:c1]])
        cv2.imwrite(HERE + f'/dev_zoom{name}{tag}.png', z[..., ::-1])


if __name__ == '__main__':
    sys.path.insert(0, '/dev/shm/mw/lib')
    import frames
    f = frames.read(IDX, 1)[0] if '--fresh' in sys.argv else np.load(HERE + '/m2722.npy')
    full, dbg = build(f)
    y0, y1, x0, x1 = ROI
    changed = np.any(full[y0:y1, x0:x1] != f[y0:y1, x0:x1], axis=2)
    rgba = np.dstack([full[y0:y1, x0:x1], (changed * 255).astype(np.uint8)])
    cv2.imwrite(HERE + '/catch_2722_patch.png', cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    np.save(HERE + '/dev_out.npy', full)
    save_views(f, full)
    print('changed px', int(changed.sum()))
