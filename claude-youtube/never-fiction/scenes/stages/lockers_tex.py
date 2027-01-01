"""Wear pictures for `lockers` and `pavement`, painted by code (see hospital_bay_tex.py for the idea).

    $GFXPY scenes/stages/lockers_tex.py <kind> <out.png> [seed]

    concrete  2.4 x 12 m at 2.5 mm: the power-floated floor of a storage corridor: R tyre marks, stains, dirt; G where it is still
              polished; B hairline cracks, pits, a chipped joint
    doors     4 different steel doors side by side, each 1.0 x 2.1 m at 1.5 mm: R rubbed and dirty, G scratches to the steel,
              B dents (height, 0.5 = flat)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import cv2
import numpy as np
import skia

from hospital_bay_tex import Sheet, beside, curve, heel, noise, path, pen, rubber, save


def crack(rng, x, y, a, L, step=0.012):
    """A hairline that wanders and now and then forks."""
    P, out = [(x, y)], []
    for k in range(int(L / step)):
        a += rng.normal(0, 0.22)
        x, y = x + step * math.cos(a), y + step * math.sin(a)
        P.append((x, y))
        if rng.random() < 0.015:
            out += crack(rng, x, y, a + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), L * 0.35, step)
    return out + [np.array(P)]


def concrete(out, seed=4):
    rng = np.random.default_rng(seed)
    W, H, px = 2.4, 12.0, 0.0025
    S = lambda: Sheet(W, H, px, -1.2, 0.0)                                                        # noqa: E731
    h, w = S().a.shape
    m = S()

    def marks(c):
        for _ in range(34):                                                                       # cage trolleys and sack trucks, roughly along
            x = rng.normal(0, 0.30)
            P = curve([(x + rng.normal(0, 0.07), y) for y in np.linspace(-1, 13, 8)], 60)
            for side in (-0.24, 0.24):
                i = int(rng.uniform(0, 0.9) * len(P))
                j = min(len(P), i + int(rng.uniform(0.03, 0.22) * len(P)))
                if j - i > 5 and rng.random() < 0.8:
                    rubber(c, beside(P, side)[i:j], rng.uniform(0.014, 0.036), rng.uniform(0.15, 0.7), rng, hairs=8)
        for _ in range(38):                                                                       # turned in front of a door
            x, y, r, a0 = rng.uniform(-0.7, 0.7), rng.uniform(0, 12), rng.uniform(0.15, 0.6), rng.uniform(0, 6.28)
            th = np.linspace(a0, a0 + rng.uniform(0.4, 1.7), 20)
            rubber(c, np.stack([x + r * np.cos(th), y + r * np.sin(th)], 1), rng.uniform(0.010, 0.030), rng.uniform(0.2, 0.9), rng, hairs=8)
        for _ in range(380):
            heel(c, rng.normal(0, 0.45), rng.uniform(0, 12), rng.uniform(0, 6.28), rng, rng.uniform(0.7, 1.6), 0.8)
        for _ in range(26):                                                                       # things dragged
            x, y, a, L = rng.uniform(-0.8, 0.8), rng.uniform(0, 12), rng.normal(0.2, 0.7), rng.uniform(0.2, 0.9)
            c.drawPath(path(np.stack([np.linspace(x, x + L * math.cos(a), 9), np.linspace(y, y + L * math.sin(a), 9)], 1) + rng.normal(0, 0.004, (9, 2))), pen(rng.uniform(0.002, 0.006), rng.uniform(0.3, 0.8), 0.001))
    m.draw(marks)
    br = noise(h, w, 22, rng, 4, 0.6)
    dark = m.a * np.clip((br - 0.3) / 0.28, 0.1, 1)
    st = S()

    def stains(c):
        for _ in range(26):                                                                       # drips, a spilt tin, rings
            x, y, r = rng.uniform(-1, 1), rng.uniform(0, 12), rng.exponential(0.022) + 0.006
            for _ in range(int(rng.integers(1, 8))):
                k = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, rng.uniform(0.2, 0.6)))
                k.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.12))
                c.drawOval(skia.Rect.MakeXYWH(x + rng.normal(0, 3 * r), y + rng.normal(0, 3 * r), r * rng.uniform(0.4, 1.6), r * rng.uniform(0.4, 1.6)), k)
    st.draw(stains)
    dark = np.maximum(dark, st.a * (0.5 + 0.5 * br))
    x = np.linspace(-1.2, 1.2, w)[None]
    edge = np.clip((np.abs(x) - 0.66) / 0.14, 0, 1)                                                # dust and dirt where the wheels never go
    dark = np.maximum(dark, 0.34 * edge * np.clip((noise(h, w, 60, rng, 5, 0.6) - 0.3) / 0.4, 0, 1))
    gloss = np.clip(1.05 - edge * 1.3, 0, 1) * np.clip((noise(h, w, (260, 120), rng, 5, 0.58) - 0.26) / 0.42, 0, 1)
    gloss *= 1 - 0.7 * m.a
    cr = S()

    def cracks(c):
        for _ in range(7):
            for P in crack(rng, rng.uniform(-1.1, 1.1), rng.uniform(0, 12), rng.uniform(0, 6.28), rng.uniform(0.4, 1.9)):
                if len(P) > 3:
                    c.drawPath(path(P), pen(rng.uniform(0.0016, 0.0030), rng.uniform(0.5, 1.0)))
        for _ in range(700):
            r = rng.exponential(0.0016) + 0.0009
            c.drawCircle(rng.uniform(-1.2, 1.2), rng.uniform(0, 12), r, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, rng.uniform(0.3, 1))))
        for yj in np.arange(1.35, 12, 3.0):                                                       # the sawn joints lose their edge
            for _ in range(46):
                xx, r = rng.uniform(-1.2, 1.2), rng.exponential(0.006) + 0.002
                c.drawOval(skia.Rect.MakeXYWH(xx, yj - r * 0.5 + rng.normal(0, 0.002), r * 2.2, r), skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, rng.uniform(0.4, 1))))
    cr.draw(cracks)
    save(out, dark, gloss, cr.a)


def doors(out, seed=6):
    rng = np.random.default_rng(seed)
    px, W, H, n = 0.0015, 1.0, 2.1, 4
    R, G, B = [], [], []
    for k in range(n):
        S = lambda: Sheet(W, H, px)                                                               # noqa: E731
        h, w = S().a.shape
        s = S()

        def rub(c):
            for _ in range(rng.integers(26, 48)):                                                 # boxes and trolley corners
                z, x = rng.choice([0.22, 0.38, 0.62, 0.9]) + rng.normal(0, 0.06), rng.uniform(0, W)
                L = rng.exponential(0.10) + 0.02
                P = np.stack([np.linspace(x, x + L, 10), z + np.cumsum(rng.normal(0, 0.0022, 10))], 1)
                rubber(c, P, rng.uniform(0.003, 0.018), rng.uniform(0.15, 0.7), rng, hairs=6)
            for _ in range(rng.integers(20, 40)):
                heel(c, rng.uniform(0, W), abs(rng.normal(0, 0.13)) + 0.02, rng.normal(0, 0.5), rng, 1.0, 0.7)
        s.draw(rub)
        br = noise(h, w, 20, rng, 4, 0.6)
        dirt = s.a * np.clip((br - 0.32) / 0.25, 0.1, 1)
        v, u = np.meshgrid(np.linspace(H, 0, h), np.linspace(0, W, w), indexing="ij")
        hand = np.exp(-(((u - 0.86) / 0.10) ** 2 + ((v - 1.08) / 0.17) ** 2)) * np.clip((noise(h, w, 60, rng, 5, 0.62) - 0.35) / 0.3, 0, 1)
        dirt = np.maximum(dirt, 0.42 * hand)
        low = np.clip((0.22 - v) / 0.22, 0, 1) ** 1.5 * np.clip((noise(h, w, 40, rng, 5, 0.66) - 0.35) / 0.35, 0, 1)
        dirt = np.maximum(dirt, 0.45 * low)
        g = S()

        def scr(c):
            for _ in range(rng.integers(60, 110)):
                x, z, a, L = rng.uniform(0, W), rng.beta(1.3, 2.2) * 1.9, rng.normal(0, 0.55), rng.exponential(0.05) + 0.006
                c.drawLine(x, z, x + L * math.cos(a), z + L * math.sin(a), pen(rng.uniform(0.0009, 0.0026), rng.uniform(0.2, 0.9)))
            for _ in range(rng.integers(30, 60)):                                                 # where the padlock and the bolt knock
                x, z, a, L = rng.normal(0.885, 0.030), rng.normal(0.99, 0.035), rng.normal(1.4, 0.5), rng.exponential(0.018) + 0.004
                c.drawLine(x, z, x + L * math.cos(a), z + L * math.sin(a), pen(rng.uniform(0.0008, 0.0020), rng.uniform(0.4, 1.0)))
        g.draw(scr)
        d = np.full((h, w), 0.5, np.float32)
        for _ in range(rng.integers(3, 8)):
            cx, cz, r, e = rng.uniform(0.05, 0.95), rng.uniform(0.15, 1.2), rng.uniform(0.02, 0.10), rng.uniform(-0.45, 0.2)
            q = ((u - cx) / r) ** 2 + ((v - cz) / (r * rng.uniform(0.6, 1.5))) ** 2
            d += e * np.exp(-q * 1.5)
        R.append(dirt), G.append(g.a), B.append(np.clip(d, 0, 1))
    save(out, np.concatenate(R, 1), np.concatenate(G, 1), np.concatenate(B, 1))


KINDS = dict(concrete=concrete, doors=doors)
if __name__ == "__main__":
    kind, out, *s = sys.argv[1:]
    KINDS[kind](out, *(int(v) for v in s))
