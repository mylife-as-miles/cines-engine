#!/usr/bin/env python3
"""Style test: the cathedral, drawn on. Free, here. Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/style_draw_env.py
        ->  out/refs/STYLE_E01_cathedral_drawn.png          full size
            refs/candidates/STYLE_E01_cathedral_drawn.jpg   the copy kept with the film
            out/review/style_test/STYLE_E01_cathedral_drawn_sheet.jpg   filter only above, drawn below, and close views

tools/style_edit_env.py is a filter: every shape in its picture is whatever the arithmetic left. The author's word on it:
"It is a filter, not a drawing. The tone shapes in the haze and clouds are soft blots that nobody chose, and the petals
are small inked ovals." This tool draws over the same picture. Each thing below is a shape built on purpose:

  clouds   the sky and cloud seen through the arches and the far opening are painted out and a cloud sea is drawn in
           their place: rows of round heads receding to one horizon, each head a lit plane with a shadow crescent on the
           side away from the light and a tapered ink line over its top; the rows grow smaller, paler and thinner in line
           toward the horizon. One sea for the whole picture, so every opening looks out on the same sky.
  haze     a flat step is kept only where the reference has a form to hang it on. Where it has none (the haze under the
           vault, the far end of the nave) the tone is one clean fall, with no steps and no screens.
  petals   found in the reference (small, bright, compact, brighter than what is around them on every side), the
           filter's marks for them taken out, and a petal drawn at each: a pointed leaf shape, cream, a lilac shadow
           along the under edge, a crease, an ink line heavier underneath. Sixteen are placed by hand; the reference's own
           petals are painted out first, so no mark or glow of them is left under the drawn ones.

The architecture's own line and planes are the filter's still: this does not redraw the building. (A step that
merged tone patches with no edge round them back into their surroundings was tried on the piers: it changed half a
per cent of the building, the mottle on the piers stayed, and it was taken out.)
"""
import os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)
sys.path.insert(0, P('tools'))
import style_edit_env as E

REF = 'refs/ENV_E01_cathedral.jpg'
W0, H0 = 3276.0, 1404.0                 # the reference's size: every place and size below is in its pixels
U = 2                                   # the drawing is made at twice the size and brought down, so its edges are clean
HORIZON = 772.0                         # where the cloud sea ends, in every opening
LIGHT = np.array([0.55, -0.83])         # toward the light: up and to the right

# colours, L a b: far (at the horizon) and near (at the bottom of the frame)
SKY_TOP, SKY_LOW = np.array([89.0, 3.0, -9.0]), np.array([96.0, 0.8, -0.5])
LIT = (np.array([96.8, 0.3, 0.0]), np.array([98.5, 0.0, 5.0]))
CRESCENT = (np.array([93.5, 2.0, -4.0]), np.array([87.5, 5.5, -10.0]))
BODY = (np.array([90.5, 3.0, -6.0]), np.array([79.5, 8.0, -14.5]))
PETAL, PETAL_SHADE = np.array([98.5, 0.0, 6.0]), np.array([85.0, 6.0, -13.0])
PETAL_DIM, PETAL_DIM_SHADE = np.array([80.0, 7.0, -14.0]), np.array([66.0, 9.0, -19.0])     # a petal seen against the sky is in shade

# the nave (floor, far wall, the haze under the vault) is pale and cool like the sky, and is not open air
NAVE = [(1090, 0), (2190, 0), (2190, 1000), (2330, 1100), (3276, 1404), (0, 1404), (1000, 1100), (1090, 1000)]
FAR = (1548, 135, 1731, 1042)           # the far opening behind the bell: x0 y0 x1 y1
CHALICE = (2150, 470, 2215, 540)        # small things that are kept
FIGURE = (1596, 1135, 1686, 1275)
BELL_X = 1640.0
# petals placed by hand, each read off the reference: x, y, length, angle (degrees, clockwise from pointing right),
# width / length. The twelve the finder gets wrong in size or misses (the largest are out of focus), and four against
# the open sky, where a pale thing on a pale ground cannot be found by its brightness: those four are in shade (one of
# them moved 12 px up and left, off the line of the cloud head drawn under it)
HAND = [(254, 1150, 170, 36, 0.42), (2664, 1020, 113, -21, 0.42), (2121, 349, 56, -27, 0.50), (933, 96, 48, 41, 0.42), (846, 1233, 56, 33, 0.45),
        (1155, 1127, 43, -24, 0.55), (600, 932, 36, 29, 0.45), (2363, 198, 32, -49, 0.32), (2020, 509, 31, -27, 0.42), (1920, 580, 28, -4, 0.45),
        (2054, 1380, 30, 5, 0.60), (1868, 1335, 26, 20, 0.70)]
IN_AIR = [(138, 752, 36, 45, 0.32), (522, 1083, 32, 24, 0.32), (3132, 668, 45, -43, 0.35), (3128, 860, 66, -43, 0.33)]
# what the finder takes for a petal and is not one (looked at one by one, out/review/style_test/_petal_found.jpg): drape
# ends, column bases, a baluster, the sky through the loops of the bell's crown
NOT_PETALS = [(511, 27), (1959, 921), (1828, 1116), (1434, 927), (3081, 1399), (1381, 934), (951, 1238), (1182, 1318), (1881, 941), (1328, 1200),
              (1890, 948), (1653, 530), (1627, 530), (1142, 1402), (1357, 657), (2635, 1041), (606, 930), (2053, 1379), (1876, 1332)]


def air_mask(src):
    """Where the reference shows sky or cloud through an opening. 0/1."""
    H, W = src.shape[:2]; k = W / W0
    lab = E.to_lab(src); Ls = cv2.GaussianBlur(lab[..., 0], (0, 0), 2.0 * k); bs = cv2.GaussianBlur(lab[..., 2], (0, 0), 3.0 * k)
    air = ((Ls > 72) & (bs < 1.8)).astype(np.uint8)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); xx /= k; yy /= k
    low = (Ls > 60) & (bs < 1.0) & (yy > 900) & ((xx < 260) | (xx > 3000))        # the near arches' cloud, in shade below
    air |= low.astype(np.uint8)
    nave = np.zeros((H, W), np.uint8); cv2.fillPoly(nave, [(np.array(NAVE) * k).astype(np.int32)], 1)
    far = np.zeros((H, W), np.uint8); x0, y0, x1, y1 = [int(round(v * k)) for v in FAR]; far[y0:y1, x0:x1] = 1
    # above the gallery the sky is only haze between the tall columns, with no edge of its own: that is haze, not air
    gallery = np.where(xx < W0 / 2, 390 + xx * (430.0 / 1100.0), 390 + (W0 - xx) * (430.0 / 1100.0))
    side = (yy > np.minimum(gallery, 800)).astype(np.uint8)
    air = air & (((1 - nave) & side) | far)
    air = cv2.morphologyEx(air, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, cc, st, _ = cv2.connectedComponentsWithStats(air, 8); keep = np.zeros_like(air)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 2500 * k * k: keep[cc == i] = 1
    n2, c2, s2, _ = cv2.connectedComponentsWithStats(1 - keep, 4)                # petals and specks inside a piece of air are air
    for i in range(1, n2):
        if s2[i, cv2.CC_STAT_AREA] < 9000 * k * k: keep[c2 == i] = 1
    return keep


def arc(ink, c, r, a0, a1, wmax, val):
    """A stroke along a circle from angle a0 to a1 (degrees, 0 = right, -90 = up), thin at its ends, full in its middle."""
    n = max(8, int(abs(a1 - a0) / 360.0 * 2 * np.pi * r / 3.0))
    th = np.radians(np.linspace(a0, a1, n + 1)); pts = np.stack([c[0] + r * np.cos(th), c[1] + r * np.sin(th)], 1)
    for i in range(n):
        u = (i + 0.5) / n; w = wmax * (0.18 + 0.82 * np.sin(np.pi * u) ** 0.7)
        cv2.line(ink, tuple(np.round(pts[i]).astype(int)), tuple(np.round(pts[i + 1]).astype(int)), int(val), max(1, int(round(w))), cv2.LINE_AA)


LAYERS = [(780, 11), (797, 16), (822, 24), (858, 36), (910, 52), (985, 74), (1090, 100), (1235, 132), (1420, 165)]   # each bank: its line, the size of its heads


def stroke(ink, pts, wts, val):
    """A line through pts whose weight changes along it."""
    for (x, y), w in zip(pts, wts):
        if w > 0.35: cv2.circle(ink, (int(x), int(y)), max(0, int(round(w * 0.5))), int(val), -1, cv2.LINE_AA)


def cloud_sea(W, H, seed=11):
    """The cloud sea, drawn at U times the size: banks of cloud one behind another to the horizon. Each bank is one shape
    (round heads of different sizes heaped along a heaving line), lit along its top, in shade below, and inked along its
    silhouette only: heavy on the side away from the light, thin toward it, lifted where the light is full on it.
    Returns tone (0 sky, 1 lit, 2 shade, 3 deep shade), depth (0 far .. 255 near) and ink (0..255)."""
    rng = np.random.default_rng(seed); k = W / W0 * U; M = int(420 * k)            # M: a margin round the drawing, cut off at the end
    w, h = W * U + 2 * M, H * U + M
    tone = np.zeros((h, w), np.uint8); dep = np.zeros((h, w), np.uint8); ink = np.zeros((h, w), np.uint8)
    xs = np.arange(-900, W0 + 900, 4.0); o = np.array([M, M], np.float32)
    for li, (y, r) in enumerate(LAYERS):
        t = li / (len(LAYERS) - 1.0); d8 = int(round(255 * t))
        ph = rng.uniform(0, 2 * np.pi, 3); wl = rng.uniform(9.0, 13.0) * r
        heave = lambda x: np.clip(0.42 + 0.38 * np.sin(x / wl * 2 * np.pi + ph[0]) + 0.22 * np.sin(x / (wl * 0.41) * 2 * np.pi + ph[1]), 0, 1)
        clear = lambda x: 1.0 - 0.55 * np.exp(-((x - BELL_X) / 200.0) ** 2)      # the bell hangs against clear sky: the banks stay low behind it
        heave = (lambda f: (lambda x: f(x) * clear(x)))(heave)
        base = lambda x: y - 1.9 * r * heave(x) ** 1.5                           # heaps and the low saddles between them
        Um = np.zeros((h, w), np.uint8)
        poly = np.vstack([np.stack([xs, base(xs) + 0.45 * r], 1), [[W0 + 900, H0 + 80], [-900, H0 + 80]]])
        cv2.fillPoly(Um, [(poly * k + o).astype(np.int32)], 1)
        heads = []; x = -800 + rng.uniform(0, r)
        while x < W0 + 800:
            big = heave(x) ** 1.2; rp = r * (0.45 + 0.95 * big) * rng.uniform(0.8, 1.2)
            heads.append((x, base(x) + rng.uniform(-0.15, 0.25) * rp, rp))
            if big > 0.72 and rng.random() < 0.75:                                # a heap's crown, and sometimes a second
                c2 = (x + rng.uniform(-0.5, 0.5) * rp, heads[-1][1] - rng.uniform(0.7, 0.95) * rp, rp * rng.uniform(0.55, 0.8)); heads.append(c2)
                if rng.random() < 0.4: heads.append((c2[0] + rng.uniform(-0.5, 0.5) * c2[2], c2[1] - rng.uniform(0.6, 0.9) * c2[2], c2[2] * rng.uniform(0.5, 0.75)))
            x += rp * rng.uniform(0.75, 1.25)
        for cx, cy, rp in heads:
            cv2.circle(Um, (int(round(cx * k + M)), int(round(cy * k + M))), int(round(rp * k)), 1, -1)
        # light: a point of the bank is lit if, going toward the light, it is soon out of the bank
        def toward(dist):
            T = -LIGHT * dist * k
            return cv2.warpAffine(Um, np.float32([[1, 0, T[0]], [0, 1, T[1]]]), (w, h), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        shade = Um & toward(0.95 * r); deep = Um & toward(2.5 * r)
        m = Um.astype(bool)
        tone[m] = 1; tone[shade.astype(bool)] = 2
        if t > 0.3: tone[deep.astype(bool)] = 3
        dep[m] = d8; ink[m] = 0
        wmax = float(np.clip(0.9 + 0.036 * r, 1.2, 6.0)) * k; val = 255 * (0.38 + 0.62 * t ** 0.5)
        # the billows inside the bank: a short line over the shoulder of some of the larger heads, in the lit plane only
        if r >= 24:
            tmp = np.zeros_like(ink)
            for cx, cy, rp in heads:
                if rp > 0.8 * r and rng.random() < 0.6:
                    a0 = -90 - rng.uniform(55, 85); arc(tmp, (cx * k + M, cy * k + M), rp * k, a0, a0 + rng.uniform(45, 75), wmax * 0.6, val * 0.85)
            tmp[tone != 1] = 0; tmp[dep != d8] = 0
            ink = np.maximum(ink, tmp)
        # the silhouette
        cs, _ = cv2.findContours(Um, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        g = cv2.GaussianBlur(Um.astype(np.float32), (0, 0), max(2.0, 0.10 * r * k))
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        for c in cs:
            pts = c[:, 0, :]
            if len(pts) < 40: continue
            ok = (pts[:, 0] > 1) & (pts[:, 0] < w - 2) & (pts[:, 1] > 1) & (pts[:, 1] < h - 2)
            nx, ny = -gx[pts[:, 1], pts[:, 0]], -gy[pts[:, 1], pts[:, 0]]; nn = np.hypot(nx, ny) + 1e-6
            facing = (nx * LIGHT[0] + ny * LIGHT[1]) / nn                        # 1 where the edge looks at the light
            wt = 0.30 + 0.70 * np.clip(0.5 - 0.62 * facing, 0, 1) ** 0.8
            n = len(pts); s1 = np.arange(n) / k                                   # along the line, in the reference's pixels
            lift = np.sin(s1 / (rng.uniform(2.2, 3.4) * r) * 2 * np.pi + rng.uniform(0, 6.28)) + 0.6 * np.sin(s1 / (0.9 * r) * 2 * np.pi + rng.uniform(0, 6.28))
            if r >= 36: wt = np.where((facing > 0.55) & (lift > 0.75), 0.0, wt)   # the line lifts here and there where the light is on it (not far off: broken, a far line reads as a flock of birds)
            else: wt = np.maximum(wt, 0.55)
            ksz = int(max(5, 0.35 * r * k)) | 1
            wt = cv2.GaussianBlur(np.tile(wt.astype(np.float32), 3)[None, :], (ksz, 1), 0)[0, n:2 * n]
            wt = np.where(ok, wt, 0.0)
            stroke(ink, pts, wt * wmax, val)
    return tone[M:, M:w - M], dep[M:, M:w - M], ink[M:, M:w - M]


def colour_sea(tone, dep, W, H, s):
    """The sea's colours and line at the picture's own size."""
    h, w = tone.shape; t = (dep.astype(np.float32) / 255.0)[..., None] ** 0.8
    yy = (np.arange(h, dtype=np.float32) / U * (H0 / H))[:, None, None]
    g = np.clip(yy / HORIZON, 0, 1) ** 1.6
    col = np.broadcast_to(SKY_TOP + (SKY_LOW - SKY_TOP) * g, (h, w, 3)).astype(np.float32).copy()
    for i, (far, near) in ((1, LIT), (2, CRESCENT), (3, BODY)):
        m = tone == i; c = far + (near - far) * t; col[m] = c[m]
    col = cv2.resize(col, (W, H), interpolation=cv2.INTER_AREA)
    t1, d1 = tone[::U, ::U], dep[::U, ::U]
    # the screen: dots in the near rows' under planes
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); p = E.DOT_PITCH * s
    u = (xx + yy) * 0.7071 / p; v = (yy - xx) * 0.7071 / p; d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5)
    m = (t1 == 3) & (d < 0.27); col[m, 0] -= 6.0; col[m, 1] += 2.0; col[m, 2] -= 5.0
    return col


def find_petals(src, air):
    """The reference's petals: small, bright, compact, and brighter than what is round them on every side (a highlight
    on a column or a rail runs on along it, and fails that). x, y, length, angle, width / length, in the reference's pixels."""
    H, W = src.shape[:2]; k = W / W0
    L = cv2.GaussianBlur(E.to_lab(src)[..., 0], (0, 0), 1.2 * k)
    th = cv2.morphologyEx(L, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(46 * k) | 1, int(46 * k) | 1)))
    n, cc, st, cen = cv2.connectedComponentsWithStats(((th > 4.5) & (L > 80)).astype(np.uint8), 8); out = []
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if not (10 * k * k <= ar <= 2600 * k * k) or max(w, h) > 80 * k or min(w, h) < 3 * k: continue
        cx, cy = cen[i] / k
        if air[int(cen[i][1]), int(cen[i][0])]: continue
        if any(abs(cx - b[0]) < b[2] * 0.8 and abs(cy - b[1]) < b[2] * 0.8 for b in HAND + IN_AIR): continue
        if any(abs(cx - b[0]) < 6 and abs(cy - b[1]) < 6 for b in NOT_PETALS): continue
        if FIGURE[0] < cx < FIGURE[2] and FIGURE[1] < cy < FIGURE[3]: continue
        pad = int(max(w, h) * 0.7 + 5 * k); x0, y0, x1, y1 = max(x - pad, 0), max(y - pad, 0), min(x + w + pad, W), min(y + h + pad, H)
        m = (cc[y0:y1, x0:x1] == i).astype(np.uint8)
        hull = cv2.convexHull(cv2.findNonZero(m)); 
        if ar / max(cv2.contourArea(hull), 1.0) < 0.72: continue
        ring = cv2.dilate(m, np.ones((2 * pad + 1, 2 * pad + 1), np.uint8)) - cv2.dilate(m, np.ones((int(5 * k) | 1, int(5 * k) | 1), np.uint8))
        Lr = L[y0:y1, x0:x1]
        if Lr[m > 0].mean() - np.percentile(Lr[ring > 0], 92) < 2.5: continue
        ys, xs = np.nonzero(m); pts = np.stack([xs, ys], 1).astype(np.float32); pts -= pts.mean(0)
        ev, evec = np.linalg.eigh(np.cov(pts.T) + np.eye(2) * 1e-3)
        ln, wd = 4.0 * np.sqrt(ev[1]) / k, 4.0 * np.sqrt(ev[0]) / k
        if ln / max(wd, 1e-3) > 4.5: continue
        ang = float(np.degrees(np.arctan2(evec[1, 1], evec[0, 1])))
        out.append((float(cx), float(cy), float(max(ln * 1.25, 7.0)), ang, float(np.clip(wd / ln * 1.1, 0.36, 0.62))))
    return out


def petal(fill, ink, x, y, ln, ang, ratio, rng, k, shaded=False):
    """One petal, drawn at U times the size, as the reference's are: a leaf pointed at both ends, widest past its
    middle, one edge arched and the other nearly straight. Cream, a crescent of shadow lying along the under edge, a
    short crease from the base, a line that is heavy underneath and light on top. shaded: the whole petal is in shade
    (those seen against the sky)."""
    u = np.linspace(-1, 1, 49); wd = ln * ratio; flip = 1.0 if rng.random() < 0.5 else -1.0
    f = (1 - u ** 2) ** 0.72 * (1 + 0.25 * u)
    top, bot = wd * 0.66 * f, -wd * 0.34 * f                                  # the arched edge and the straighter one
    mid = 0.5 * (top + bot)
    ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    def place(v):
        px, py = u * ln * 0.5, (v - wd * 0.16) * flip
        return np.stack([(x + px * ca - py * sa) * k, (y + px * sa + py * ca) * k], 1)
    T, B = place(top), place(bot); body = np.vstack([T, B[::-1]]).astype(np.int32)
    cv2.fillPoly(fill, [body], 3 if shaded else 1); cv2.fillPoly(ink, [body], 0)
    if ln >= 14:                                                              # the crescent of shadow along the under edge
        inner = bot + (top - bot) * 0.30 * (1 - u ** 2) ** 0.5
        cv2.fillPoly(fill, [np.vstack([place(inner), B[::-1]]).astype(np.int32)], 4 if shaded else 2)
    wmax = float(np.clip(0.8 + 0.030 * ln, 1.1, 5.2)) * k; val = 255 * float(np.clip(0.45 + ln / 40.0, 0.5, 1.0))
    taper = 0.22 + 0.78 * (1 - u ** 2) ** 0.5
    lift = rng.uniform(0.1, 0.5) if (ln >= 24 and rng.random() < 0.5) else 9.0  # the top line lifts once on some
    for pts, wt, isTop in ((B, 1.0, False), (T, 0.48, True)):
        for i in range(len(u) - 1):
            if isTop and abs(u[i] - lift) < 0.13: continue
            w = wmax * wt * 0.5 * (taper[i] + taper[i + 1])
            cv2.line(ink, tuple(np.round(pts[i]).astype(int)), tuple(np.round(pts[i + 1]).astype(int)), int(val), max(1, int(round(w))), cv2.LINE_AA)
    if ln >= 30:                                                              # the crease, from the base to the middle
        V = place(mid + (top - mid) * 0.12 * (u + 1))
        for i in range(1, 24):
            w = wmax * 0.36 * (1 - i / 26.0)
            cv2.line(ink, tuple(np.round(V[i]).astype(int)), tuple(np.round(V[i + 1]).astype(int)), int(val * 0.85), max(1, int(round(w))), cv2.LINE_AA)


def without_petals(src, pets):
    """The reference with its petals painted out, so that the building is drawn without their marks and their glow and
    the drawn petals lie on a clean ground. The building's forms are upright, so each hole is filled column by column
    from what is just above it to what is just below it: a pier's edge runs straight on through. (A general fill pinched
    the pier under the largest petal into a waist.)"""
    H, W = src.shape[:2]; k = W / W0; out = src.astype(np.float32)
    for x, y, ln, ang, ratio in sorted(pets, key=lambda q: -q[2]):
        big = 1.30 if ln > 100 else 1.0                                       # the two largest are out of focus, and spread
        ax = (int(ln * 0.60 * big * k + 4 * k), int(max(ln * ratio * 0.62 * big, ln * 0.30) * k + 4 * k))
        m = np.zeros((H, W), np.uint8); cv2.ellipse(m, (int(x * k), int(y * k)), ax, ang, 0, 360, 1, -1)
        x0, y0, w, h = cv2.boundingRect(m)
        for cx in range(x0, x0 + w):
            ys = np.flatnonzero(m[:, cx])
            if not len(ys): continue
            a, b = ys[0], ys[-1]; ta, tb = max(a - 3, 0), min(b + 3, H - 1)
            top = out[max(ta - 2, 0):ta + 1, cx].mean(0); bot = out[tb:min(tb + 3, H), cx].mean(0)
            if ta == 0: top = bot
            if tb == H - 1: bot = top
            f = np.linspace(0, 1, tb - ta + 1)[:, None]; out[ta:tb + 1, cx] = top * (1 - f) + bot * f
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def main():
    src = cv2.imread(P(REF)); assert src is not None, REF
    H, W = src.shape[:2]; k = W / W0
    air = air_mask(src)
    found = find_petals(src, air); pets = found + HAND + IN_AIR
    ref = src; src = without_petals(src, pets)                               # from here on the building is read from the reference without its petals
    c = E.planes(src); s = c['s']
    # haze: a flat step only where the reference has a form to hang it on (a change of tone of more than 0.16 L a pixel
    # close by). Elsewhere one clean fall of tone: the picture smoothed wide, from its formless parts only
    g = cv2.GaussianBlur(c['L'], (0, 0), 3 * s)
    mag = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) / 8.0
    sup = cv2.GaussianBlur((mag > 0.16).astype(np.float32), (0, 0), 9 * s)
    wf = np.clip((sup - 0.10) / 0.18, 0, 1); wf = wf * wf * (3 - 2 * wf)
    wf = np.maximum(wf, np.clip((74.0 - cv2.GaussianBlur(c['L'], (0, 0), 6 * s)) / 12.0, 0, 1))[..., None]     # haze is pale: a dark soffit keeps its steps and its hatching
    soft = cv2.GaussianBlur(c['col'] * (1 - wf + 1e-3), (0, 0), 22 * s) / cv2.GaussianBlur(1 - wf + 1e-3, (0, 0), 22 * s)[..., None]
    out = c['flat'] * E.FLAT + c['col'] * (1 - E.FLAT)
    E.screens(out, c['lev'], s, where=wf[..., 0] > 0.5)
    out = out * wf + soft * (1 - wf)
    # the cloud sea, inside the open air only
    tone, dep, cink = cloud_sea(W, H)
    sea = colour_sea(tone, dep, W, H, s)
    a = cv2.GaussianBlur(air.astype(np.float32), (0, 0), 0.8)[..., None]
    out = out * (1 - a) + sea * a
    # petals: drawn at each place, the smallest first so that the large lie over them
    rng = np.random.default_rng(3)
    pf = np.zeros((H * U, W * U), np.uint8); pi = np.zeros((H * U, W * U), np.uint8)
    for x, y, ln, ang, ratio in sorted(pets, key=lambda q: q[2]):
        petal(pf, pi, x, y, ln, ang, ratio, rng, k * U, shaded=(x, y, ln, ang, ratio) in IN_AIR)
    pf1 = np.stack([cv2.resize((pf == i).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) for i in (1, 2, 3, 4)], -1)
    # the line: the building's own, without the filter's marks for petals and specks; inside the air only the drawn clouds'
    fine, strong = E.inkline(src, c['q'], s)
    inner = cv2.erode(air, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * k) | 1, int(9 * k) | 1))).astype(bool)
    both = (fine | strong) & ~inner
    n, cc, st, _ = cv2.connectedComponentsWithStats(both.astype(np.uint8), 8)
    small = np.zeros(n, bool)
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if max(w, h) < 44 * k:
            cx, cy = (x + w / 2) / k, (y + h / 2) / k
            small[i] = not any(b[0] < cx < b[2] and b[1] < cy < b[3] for b in (CHALICE, FIGURE))
    both &= ~small[cc]
    fine &= both; strong &= both
    ink = E.soften(fine, strong, s)
    ci = cv2.resize(cink, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    ink = np.maximum(ink, ci * cv2.erode(air, np.ones((3, 3), np.uint8)))[..., None]
    out = out * (1 - ink) + E.INK * ink
    # the petals lie over everything
    out = out * (1 - pf1.sum(-1, keepdims=True)) + PETAL * pf1[..., 0:1] + PETAL_SHADE * pf1[..., 1:2] + PETAL_DIM * pf1[..., 2:3] + PETAL_DIM_SHADE * pf1[..., 3:4]
    pk = (cv2.resize(pi, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0)[..., None]
    out = out * (1 - pk) + E.INK * pk
    res = cv2.GaussianBlur(E.to_bgr(out), (0, 0), 0.5)
    os.makedirs(P('out/refs'), exist_ok=True); os.makedirs(P('out/review/style_test'), exist_ok=True)
    cv2.imwrite(P('out/refs/STYLE_E01_cathedral_drawn.png'), res)
    cv2.imwrite(P('refs/candidates/STYLE_E01_cathedral_drawn.jpg'), res, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print('wrote refs/candidates/STYLE_E01_cathedral_drawn.jpg', res.shape, '· petals drawn:', len(pets), '(found %d, by hand %d)' % (len(found), len(HAND) + len(IN_AIR)))
    # the sheet: filter only above, drawn below, then close views of both
    old = cv2.imread(P('out/refs/STYLE_E01_cathedral_edit.png'))
    if old is not None and old.shape == res.shape:
        bar = lambda w: np.full((20, w, 3), 20, np.uint8)
        rows = [old, bar(W), res]
        for x0, y0, x1, y1 in ((0, 430, 1100, 1404), (1250, 60, 2030, 1100), (2176, 430, 3276, 1404)):
            pair = np.hstack([old[y0:y1, x0:x1], np.full((y1 - y0, 20, 3), 20, np.uint8), res[y0:y1, x0:x1]])
            pair = cv2.resize(pair, (W, int(pair.shape[0] * W / pair.shape[1])), interpolation=cv2.INTER_AREA); rows += [bar(W), pair]
        cv2.imwrite(P('out/review/style_test/STYLE_E01_cathedral_drawn_sheet.jpg'), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
    return pets


if __name__ == '__main__':
    main()
