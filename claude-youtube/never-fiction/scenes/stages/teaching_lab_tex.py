"""Two pictures for the lab, drawn with skia (graphics Python): what lies outside its windows, and what is left on its board.

    $GFXPY teaching_lab_tex.py outside <out.png>     a flat winter sky, a block of the same university, bare trees
    $GFXPY teaching_lab_tex.py board <out.png>       R wiped ink, G the wiper's film, B scratches: curves and rings, never a word
"""
import math
import sys

import numpy as np
import skia


def fbm(h, w, cell, rng, octaves=5):
    import cv2
    out, amp = np.zeros((h, w), np.float32), 1.0
    for _ in range(octaves):
        g = rng.random((max(2, int(h / cell) + 2), max(2, int(w / cell) + 2)), np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        amp *= 0.5
        cell = max(1.5, cell / 2)
    return (out - out.min()) / (out.max() - out.min())


def tree(c, x, y, L, a, w, rng, depth=0):
    if depth > 9 or L < 2.2:
        return
    p = skia.Paint(Color=skia.Color(30, 42, 46, 255 if depth < 5 else 190), Style=skia.Paint.kStroke_Style, StrokeWidth=max(0.5, w), AntiAlias=True, StrokeCap=skia.Paint.kRound_Cap)
    bend = rng.normal(0, 0.10)
    x1, y1 = x + L * math.sin(a), y - L * math.cos(a)
    q = skia.Path()
    q.moveTo(x, y)
    q.quadTo((x + x1) / 2 + L * bend, (y + y1) / 2, x1, y1)
    c.drawPath(q, p)
    for _ in range(2 if rng.random() < 0.62 else 3):
        tree(c, x1, y1, L * rng.uniform(0.66, 0.86), a + rng.normal(0, 0.44) * (1.0 - 0.3 * (depth == 0)), w * 0.66, rng, depth + 1)


def outside(out, W=2048, H=1152):
    import cv2
    rng = np.random.default_rng(5)
    v = np.linspace(0, 1, H)[:, None, None]
    top, low = np.array([150, 176, 190.0]), np.array([206, 220, 220.0])
    sky = top * (1 - v) + low * v
    cl = fbm(H, W, 420, rng)[..., None]
    sky = sky * (0.86 + 0.22 * cl)
    a = np.dstack([np.clip(sky, 0, 255), np.full((H, W), 255.0)]).astype(np.uint8).copy()
    s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a, W * 4)
    c = s.getCanvas()
    P = lambda *q, al=255: skia.Paint(Color=skia.Color(*q, al), AntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(0, 820, W, H), P(66, 84, 78))
    for x0, x1, y0, rgb in ((-20, 760, 470, (96, 116, 122)), (700, 1290, 590, (116, 96, 92)), (1420, 2080, 520, (88, 110, 120))):
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, 900), P(*rgb))
        c.drawRect(skia.Rect.MakeLTRB(x0 - 6, y0 - 8, x1 + 6, y0 + 4), P(70, 84, 90))
        n = int((x1 - x0) / 62)
        for i in range(n):
            for j in range(int((880 - y0) / 78)):
                on = rng.random() < 0.16
                c.drawRect(skia.Rect.MakeXYWH(x0 + 18 + 62 * i, y0 + 26 + 78 * j, 38, 44), P(*((196, 214, 206) if on else (52, 68, 78))))
    for x, L, w in ((330, 118, 15), (930, 142, 19), (1310, 104, 13), (1790, 132, 17), (1560, 84, 9), (620, 76, 9)):
        tree(c, x, 905, L, rng.normal(0, 0.05), w, rng)
    del s
    haze = (0.20 * np.clip((v - 0.3) / 0.5, 0, 1))
    b = a[..., :3].astype(np.float32) * (1 - haze) + np.array([196, 212, 214.0]) * haze
    b = cv2.GaussianBlur(b, (0, 0), 1.6)
    cv2.imwrite(out, np.clip(b[..., ::-1], 0, 255).astype(np.uint8))


def board(out, W=2048, H=1024):
    import cv2
    rng = np.random.default_rng(9)
    ink = np.zeros((H, W, 4), np.uint8)
    s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), ink, W * 4)
    c = s.getCanvas()

    def stroke(P, w, al):
        q = skia.Path()
        q.moveTo(*P[0])
        for a, b in zip(P[1:], P[2:]):
            q.quadTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        c.drawPath(q, skia.Paint(Color=skia.Color(255, 255, 255, al), Style=skia.Paint.kStroke_Style, StrokeWidth=w, AntiAlias=True, StrokeCap=skia.Paint.kRound_Cap))
    for cx, cy, r, al in ((420, 420, 210, 120), (440, 430, 92, 110), (1180, 380, 250, 90), (1700, 560, 170, 105)):
        t = np.linspace(0, 2 * math.pi * 1.03, 60)
        k = 1 + 0.05 * np.sin(3 * t + cx) + 0.03 * np.sin(5 * t)
        stroke([(cx + r * 1.15 * q * math.cos(a), cy + r * q * math.sin(a)) for a, q in zip(t, k)], 7, al)
    for k in range(9):
        x, y = rng.uniform(150, 1900), rng.uniform(140, 900)
        stroke([(x + 40 * i, y + rng.normal(0, 14) + 10 * i * rng.normal()) for i in range(rng.integers(3, 8))], 6, int(rng.uniform(50, 110)))
    del s
    a = ink[..., 3].astype(np.float32) / 255
    wipe = fbm(H, W, 90, rng)
    wipe = cv2.GaussianBlur(wipe, (0, 0), sigmaX=60, sigmaY=3)
    wipe = (wipe - wipe.min()) / (wipe.max() - wipe.min())
    smear = cv2.GaussianBlur(a, (0, 0), sigmaX=34, sigmaY=5) * 1.6
    R = np.clip(a * np.clip(wipe * 1.6 - 0.45, 0, 1) * 0.75 + smear * 0.35, 0, 1)
    arcs = np.zeros((H, W), np.float32)
    for _ in range(26):                                                            # the wiper's own long arcs
        x, y, r = rng.uniform(-200, W), rng.uniform(H * 0.6, H * 2.0), rng.uniform(500, 1300)
        cv2.ellipse(arcs, (int(x), int(y)), (int(r), int(r * 0.72)), 0, 215, 325, float(rng.uniform(0.15, 0.55)), int(rng.uniform(20, 74)), cv2.LINE_AA)
    G = np.clip(cv2.GaussianBlur(arcs, (0, 0), 5) * 0.8 + 0.3 * wipe, 0, 1)
    B = np.zeros((H, W), np.float32)
    for _ in range(50):
        x, y, t = rng.uniform(0, W), rng.uniform(0, H), rng.normal(0, 0.5)
        L = rng.uniform(20, 180)
        cv2.line(B, (int(x), int(y)), (int(x + L * math.cos(t)), int(y + L * math.sin(t))), float(rng.uniform(0.2, 0.8)), 1, cv2.LINE_AA)
    cv2.imwrite(out, (np.dstack([B, G, R]) * 255).astype(np.uint8))


if __name__ == "__main__":
    dict(outside=outside, board=board)[sys.argv[1]](sys.argv[2])
