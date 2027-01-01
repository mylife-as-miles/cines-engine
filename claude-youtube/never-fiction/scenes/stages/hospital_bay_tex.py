"""Wear, painted by code: what feet, trolleys, chairs, mops and tape leave on a floor and on walls over the years.

    $GFXPY scenes/stages/hospital_bay_tex.py <kind> <out.png> [seed]

Runs in the graphics Python (skia, cv2), started by hospital_bay_mats.py when a picture is missing. Each picture is data, not
colour: R dark rubber and dirt, G dull or patched, B scratched or chipped. Nothing repeats: one picture covers one surface.

    floor    5.4 x 10.8 m at 2 mm: x -2.7..2.7, y -1.0..9.8 of hospital_bay (the way of the trolleys from the corridor into the bay)
    wall     10.24 x 2.56 m at 2.5 mm: any wall, u along it, v up
    concrete 2.4 x 12 m at 2.5 mm: the locker corridor's floor
    door     the lockers' sheet-steel doors, 1.0 x 2.1 m at 1 mm, four different ones side by side
"""
import math
import sys

import cv2
import numpy as np
import skia


def noise(h, w, cell, rng, octaves=4, rough=0.5):
    """Smooth noise 0..1, `cell` = size of the largest lumps in pixels (one number or (y, x))."""
    cy, cx = cell if isinstance(cell, tuple) else (cell, cell)
    out, a, t = np.zeros((h, w), np.float32), 1.0, 0.0
    for _ in range(octaves):
        g = rng.random((max(2, int(h / cy) + 3), max(2, int(w / cx) + 3)), np.float32)
        out += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        t += a
        a *= rough
        cy, cx = max(1.0, cy / 2), max(1.0, cx / 2)
    out /= t
    return np.clip((out - 0.5) * 1.6 + 0.5, 0, 1)


class Sheet:
    """A layer in metres: origin at the lower left, y up."""
    def __init__(self, w, h, px, ox=0.0, oy=0.0):
        self.W, self.H, self.px, self.ox, self.oy = round(w / px), round(h / px), px, ox, oy
        self.a = np.zeros((self.H, self.W), np.float32)

    def draw(self, fn, mode="max", k=1.0):
        im = np.zeros((self.H, self.W, 4), np.uint8)
        s = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(self.W, self.H), im, self.W * 4)
        with s as c:
            c.clear(0)
            c.translate(0, self.H)
            c.scale(1 / self.px, -1 / self.px)
            c.translate(-self.ox, -self.oy)
            fn(c)
        v = im[..., 3].astype(np.float32) / 255.0 * k
        self.a = np.maximum(self.a, v) if mode == "max" else 1 - (1 - self.a) * (1 - v)
        return self


def pen(width, alpha, blur=0.0, cap=skia.Paint.kRound_Cap):
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width, StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join, Color4f=skia.Color4f(1, 1, 1, alpha))
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def path(P):
    q = skia.Path()
    q.moveTo(*P[0])
    for a, b in zip(P[1:-1], P[2:]):
        q.quadTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    q.lineTo(*P[-1])
    return q


def curve(keys, n=60):
    """A smooth way through key points (Catmull-Rom)."""
    K = np.array([keys[0]] + list(keys) + [keys[-1]], float)
    out = []
    for i in range(1, len(K) - 2):
        p0, p1, p2, p3 = K[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(K[-2])
    return np.array(out)


def beside(P, d):
    t = np.gradient(P, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    return P + np.stack([-t[:, 1], t[:, 0]], 1) * d


def rubber(c, P, width, alpha, rng, hairs=7):
    """A rubber mark: a bundle of fine lines, each coming and going."""
    for _ in range(hairs):
        off = rng.normal(0, width * 0.32)
        a = alpha * rng.uniform(0.25, 1.0)
        n = len(P)
        i = int(rng.uniform(0, 0.5) * n)
        j = int(min(n, i + rng.uniform(0.25, 1.0) * n))
        if j - i < 3:
            continue
        c.drawPath(path(beside(P, off)[i:j]), pen(width * rng.uniform(0.10, 0.42), a, width * 0.06, skia.Paint.kButt_Cap))


def heel(c, x, y, ang, rng, size=1.0, alpha=0.7):
    """One short arc from a shoe."""
    L, r = rng.uniform(0.025, 0.12) * size, rng.uniform(0.06, 0.5)
    th = np.linspace(-L / r / 2, L / r / 2, 14)
    P = np.stack([r * np.sin(th), r * (1 - np.cos(th))], 1)
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    P = P @ R.T + (x, y)
    rubber(c, P, rng.uniform(0.003, 0.014) * size, alpha * rng.uniform(0.3, 1.0), rng, hairs=rng.integers(3, 8))


def save(out, r, g, b):
    cv2.imwrite(out, np.clip(np.stack([b, g, r], 2) * 255 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 4])
    print("TEX", out, r.shape, f"R {r.mean():.3f} G {g.mean():.3f} B {b.mean():.3f}", flush=True)


# ---------------------------------------------------------------- hospital
def floor(out, seed=3):
    rng = np.random.default_rng(seed)
    W, H, px, ox, oy = 5.4, 10.8, 0.002, -2.7, -1.0
    S = lambda: Sheet(W, H, px, ox, oy)                                                          # noqa: E731
    h, w = S().a.shape
    # the trolleys' ways: along the corridor, and round the corner into the bay (x, y)
    lanes = [[(1.5, 9.8), (1.45, 6.5), (1.35, 3.6), (1.1, 0.5), (1.0, -1.0)], [(1.2, 9.8), (1.25, 6.0), (1.0, 3.9), (0.1, 2.35), (-0.75, 2.6), (-1.12, 3.6), (-1.18, 5.6)],
             [(1.9, 9.8), (1.8, 5.0), (1.5, 1.0), (1.6, -1.0)], [(0.9, -1.0), (0.3, 0.8), (-0.6, 1.9), (-1.05, 3.1), (-1.2, 5.4)]]
    marks = S()

    def wheels(c):
        for L in lanes:
            for _ in range(5):
                k = np.array(L) + rng.normal(0, 0.09, (len(L), 2))
                P = curve(k, 50)
                for side in (-0.29, 0.29):
                    if rng.random() < 0.75:
                        i = int(rng.uniform(0, 0.75) * len(P))
                        j = int(min(len(P), i + rng.uniform(0.06, 0.34) * len(P)))
                        if j - i > 5:
                            rubber(c, beside(P, side)[i:j], rng.uniform(0.012, 0.030), rng.uniform(0.22, 0.75), rng, hairs=8)
        # where a trolley is swung round on braked castors: short tight arcs before the bay
        for _ in range(26):
            x, y = rng.normal(-0.7, 0.65), rng.normal(3.1, 0.75)
            r, a0 = rng.uniform(0.10, 0.45), rng.uniform(0, 6.28)
            th = np.linspace(a0, a0 + rng.uniform(0.3, 1.5), 18)
            rubber(c, np.stack([x + r * np.cos(th), y + r * np.sin(th)], 1), rng.uniform(0.010, 0.028), rng.uniform(0.35, 0.95), rng, hairs=9)
    way = S()
    way.draw(wheels)

    def heels(c):
        for _ in range(620):
            if rng.random() < 0.6:
                L = lanes[rng.integers(len(lanes))]
                p = curve(L, 30)[rng.integers(len(L) * 30 - 40)] + rng.normal(0, 0.33, 2)
            else:
                p = (rng.normal(-1.3, 0.8), rng.normal(2.7, 0.7))
            heel(c, p[0], p[1], rng.uniform(0, 6.28), rng, rng.uniform(0.7, 1.7), 0.95)
        for _ in range(260):                                                                      # along the walls and under the chairs
            x, y = (rng.uniform(-2.5, -1.1), rng.normal(2.6, 0.35)) if rng.random() < 0.5 else (rng.uniform(0.38, 0.75), rng.uniform(3.3, 9.8))
            heel(c, x, y, rng.uniform(0, 6.28), rng, 0.8, 0.5)
    marks.draw(heels)
    br = noise(h, w, 26, rng, 4, 0.6)
    dark = marks.a * np.clip((br - 0.30) / 0.28, 0.12, 1)
    # a wheel's band comes and goes over half a metre, never in dashes; near the camera in the corridor hardly any
    r2 = np.random.default_rng(seed + 90)
    slow, fine = noise(h, w, (420, 260), r2, 3, 0.5), noise(h, w, 7, r2, 3, 0.6)
    y_, x_ = np.mgrid[0:h, 0:w].astype(np.float32)
    x_, y_ = ox + x_ * px, oy + (h - y_) * px
    near = np.clip((x_ - 0.55) / 0.35, 0, 1) * np.clip((7.0 - y_) / 1.5, 0, 1)
    dark = np.maximum(dark, way.a * np.clip((slow - 0.40) / 0.40, 0, 1) * (0.5 + 0.5 * fine) * 0.72 * (1 - 0.94 * near))
    # the dull ways in the polish, and what the mop leaves: wide arcs, side by side
    lane = S()
    lane.draw(lambda c: [c.drawPath(path(curve(L, 40)), pen(0.95, 0.85, 0.16)) for L in lanes])
    worn = lane.a * (0.55 + 0.45 * noise(h, w, 180, rng, 4))
    mop = S()

    def arcs(c):
        for k in range(210):                                                                      # a hand's sweep, never twice the same
            x, y = rng.uniform(-2.6, 2.6), rng.uniform(-1.2, 10.0)
            r, a0 = rng.uniform(0.7, 2.6), rng.normal(1.45, 0.45) + (math.pi if rng.random() < 0.35 else 0)
            th = np.linspace(a0, a0 + rng.uniform(0.25, 0.9), 24)
            P = np.stack([x + r * (np.cos(th) - math.cos(a0)), y + r * (np.sin(th) - math.sin(a0))], 1)
            fade = rng.uniform(0.3, 1.0)
            for _ in range(13):
                i, j = sorted(rng.integers(0, 24, 2))
                if j - i > 4:
                    c.drawPath(path(beside(P, rng.normal(0, 0.10))[i:j]), pen(rng.uniform(0.002, 0.022), fade * rng.uniform(0.03, 0.22), 0.0025))
    mop.draw(arcs, "screen")
    film = noise(h, w, 70, rng, 5, 0.6)
    dull = np.clip(worn * 0.62 + mop.a * 0.42 * (0.4 + 0.6 * film) + 0.16 * (film - 0.4), 0, 1)
    # fine scratches, all ways; grit under a chair's foot draws pairs of short ones
    scr = S()

    def lines(c):
        for _ in range(2600):
            x, y, a, L = rng.uniform(-2.7, 2.7), rng.uniform(-1, 9.8), rng.uniform(0, 6.28), rng.exponential(0.07) + 0.01
            c.drawLine(x, y, x + L * math.cos(a), y + L * math.sin(a), pen(rng.uniform(0.0008, 0.0020), rng.uniform(0.15, 0.75)))
        for _ in range(150):
            x, y, a = rng.uniform(-2.45, -1.15), rng.normal(2.55, 0.28), rng.normal(1.57, 0.5)
            L = rng.uniform(0.03, 0.22)
            c.drawLine(x, y, x + L * math.cos(a), y + L * math.sin(a), pen(rng.uniform(0.0015, 0.0035), rng.uniform(0.3, 0.9)))
    scr.draw(lines)
    save(out, dark, dull, scr.a)


def wall(out, seed=5, tapes_left=1.0):
    rng = np.random.default_rng(seed)
    W, H, px = 10.24, 2.56, 0.0025
    S = lambda: Sheet(W, H, px)                                                                  # noqa: E731
    h, w = S().a.shape
    sc = S()

    def scuffs(c):
        for _ in range(150):                                                                      # trolley ends and rails: long level ones
            z, x, L = rng.choice([0.62, 0.80, 0.93, 1.02]) + rng.normal(0, 0.022), rng.uniform(0, W), rng.exponential(0.22) + 0.03
            P = np.stack([np.linspace(x, x + L, 12), z + np.cumsum(rng.normal(0, 0.0016, 12))], 1)
            rubber(c, P, rng.uniform(0.003, 0.016), rng.uniform(0.12, 0.62), rng, hairs=6)
        for _ in range(260):                                                                      # shoes and bins, low
            z, x, a = abs(rng.normal(0.0, 0.17)) + 0.12, rng.uniform(0, W), rng.normal(0, 0.5)
            heel(c, x, z, a, rng, 1.0, 0.55)
        for _ in range(60):                                                                       # anything else, anywhere
            heel(c, rng.uniform(0, W), rng.uniform(0.9, 2.0), rng.uniform(-0.8, 0.8), rng, 0.8, 0.35)
    sc.draw(scuffs)
    br = noise(h, w, 20, rng, 4, 0.6)
    dark = sc.a * np.clip((br - 0.32) / 0.25, 0.10, 1)
    # hands: broad grey bloom at shoulder and hip height
    hand = noise(h, w, 120, rng, 5, 0.58)
    v = np.linspace(H, 0, h)[:, None]
    dark = np.maximum(dark, 0.20 * np.clip((hand - 0.50) / 0.22, 0, 1) * np.exp(-((v - 1.18) / 0.20) ** 2))
    # patches: made good and painted again by somebody with a roller and nearly the right colour; ghosts of taped notices
    pat = S()

    def patches(c):
        for _ in range(11):
            x, z, a, b = rng.uniform(0, W), rng.uniform(1.15, 2.2), rng.uniform(0.18, 0.75), rng.uniform(0.15, 0.55)
            k = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, rng.uniform(0.25, 0.75)))
            k.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.005))
            q = skia.Path()
            n = 26
            for i in range(n):
                t = i / n * 2 * math.pi
                sx, sz = np.sign(math.cos(t)) * abs(math.cos(t)) ** 0.35, np.sign(math.sin(t)) * abs(math.sin(t)) ** 0.35
                p = (x + sx * a / 2 + rng.normal(0, 0.012), z + sz * b / 2 + rng.normal(0, 0.012))
                q.moveTo(*p) if i == 0 else q.lineTo(*p)
            q.close()
            c.drawPath(q, k)
    pat.draw(patches)
    tape = S()

    def tapes(c):
        for _ in range(16):
            x, z = rng.uniform(0, W), rng.uniform(1.25, 1.95)
            w_, h_ = (0.21, 0.297) if rng.random() < 0.7 else (0.297, 0.42)
            for dx, dz in ((0, 0), (w_, 0), (0, h_), (w_, h_)):
                if rng.random() < 0.72:
                    c.save()
                    c.translate(x + dx, z + dz)
                    c.rotate(rng.normal(0, 12) + (45 if rng.random() < 0.4 else 0))
                    c.drawRect(skia.Rect.MakeXYWH(-0.022, -0.009, 0.044, 0.018), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, rng.uniform(0.25, 0.8))))
                    c.restore()
    tape.draw(tapes)
    g = np.clip(pat.a * (0.7 + 0.3 * noise(h, w, (60, 8), rng, 2)) * 0.55 + tape.a * (0.5 + 0.5 * br) * 0.95 * tapes_left, 0, 1)
    chip = S()

    def chips(c):
        for _ in range(120):
            x, z, r = rng.uniform(0, W), rng.choice([rng.uniform(0.1, 1.05), rng.uniform(1.2, 2.3)]), rng.exponential(0.0035) + 0.0012
            q, n = skia.Path(), 9
            for i in range(n):
                t = i / n * 6.283
                p = (x + r * rng.uniform(0.5, 1.7) * math.cos(t) * 1.4, z + r * rng.uniform(0.5, 1.5) * math.sin(t))
                q.moveTo(*p) if i == 0 else q.lineTo(*p)
            q.close()
            c.drawPath(q, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, 1)))
        for _ in range(26):                                                                       # old screw holes, in pairs
            x, z, d = rng.uniform(0, W), rng.uniform(1.2, 2.0), rng.uniform(0.05, 0.32)
            for k in (0, 1):
                c.drawCircle(x + k * d, z, rng.uniform(0.0025, 0.0045), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, 1)))
        for _ in range(240):
            x, z, L, a = rng.uniform(0, W), rng.uniform(0.1, 1.5), rng.exponential(0.06) + 0.01, rng.normal(0, 0.4)
            c.drawLine(x, z, x + L * math.cos(a), z + L * math.sin(a), pen(rng.uniform(0.001, 0.003), rng.uniform(0.2, 0.7)))
    chip.draw(chips)
    save(out, dark, g, chip.a)


KINDS = dict(floor=floor, wall=wall, bare=lambda out, seed=5: wall(out, seed, 0.0))                                # bare: nobody ever taped a notice there
if __name__ == "__main__":
    kind, out, *s = sys.argv[1:]
    KINDS[kind](out, *(int(v) for v in s))
