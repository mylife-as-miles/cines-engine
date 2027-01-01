"""Two pictures for the lab, drawn with skia (graphics Python): what lies outside its windows, and what is left on its board.

    $GFXPY teaching_lab_tex.py outside_wide <out.png>     a flat winter sky, the same university across a lawn, bare trees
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
    p = skia.Paint(Color=skia.Color(66, 66, 60, 255 if depth < 5 else 170), Style=skia.Paint.kStroke_Style, StrokeWidth=max(0.5, w), AntiAlias=True, StrokeCap=skia.Paint.kRound_Cap)
    bend = rng.normal(0, 0.10)
    x1, y1 = x + L * math.sin(a), y - L * math.cos(a)
    q = skia.Path()
    q.moveTo(x, y)
    q.quadTo((x + x1) / 2 + L * bend, (y + y1) / 2, x1, y1)
    c.drawPath(q, p)
    for _ in range(2 if rng.random() < 0.62 else 3):
        tree(c, x1, y1, L * rng.uniform(0.66, 0.86), a + rng.normal(0, 0.44) * (1.0 - 0.3 * (depth == 0)), w * 0.66, rng, depth + 1)


def outside_wide(out, W=6144, H=1152):
    """What lies across the lawn, seen from a ground floor: 90 m of the same university under a flat winter sky. 68.3 pixels to the metre,
    the foot of the buildings at 0.2 m, the top of the picture at 14 m. Nothing written anywhere."""
    import cv2
    S, Z1 = W / 90.0, 14.0
    rng = np.random.default_rng(12)
    Y = lambda z: (Z1 - z) * S
    v = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([178, 190, 199.0]) * (1 - v) + np.array([226, 231, 231.0]) * v
    sky = sky * (0.90 + 0.16 * fbm(H, W, 520, rng)[..., None])
    a = np.dstack([np.clip(sky, 0, 255), np.full((H, W), 255.0)]).astype(np.uint8).copy()
    s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a, W * 4)
    c = s.getCanvas()
    clear = a[..., :3].copy()

    def P(rgb, al=255):
        return skia.Paint(Color=skia.Color(*(int(min(255, max(0, q))) for q in rgb), al), AntiAlias=True)

    def R(x0, x1, z0, z1, rgb, al=255):
        c.drawRect(skia.Rect.MakeLTRB(x0 * S, Y(z1), x1 * S, Y(z0)), P(rgb, al))

    def far(rgb, d):                                                                # the damp air between us
        return [q * (1 - d) + w * d for q, w in zip(rgb, (212, 219, 221))]

    def glass(x0, x1, z0, z1, d, on=0.14):
        r = rng.random()
        base = (54, 66, 74) if r > on else (206, 222, 208)
        g = skia.Paint(AntiAlias=True)
        top, low = far([q * 1.55 for q in base] if r > on else base, d), far(base if r > on else [q * 0.84 for q in base], d)
        g.setShader(skia.GradientShader.MakeLinear([skia.Point(0, Y(z1)), skia.Point(0, Y(z0))], [skia.Color(*(int(min(255, q)) for q in top)), skia.Color(*(int(min(255, q)) for q in low))]))
        c.drawRect(skia.Rect.MakeLTRB(x0 * S, Y(z1), x1 * S, Y(z0)), g)
        if rng.random() < 0.45:                                                     # a blind, where somebody left it
            h = (z1 - z0) * rng.uniform(0.15, 0.95)
            R(x0, x1, z1 - h, z1, far((176, 180, 174) if r > on else (222, 226, 214), d), 235)

    def strips(x0, x1, top, d, band, frame, bay=1.25, floor=3.35, base=0.2):
        """A block of the sixties: concrete bands, windows from end to end."""
        R(x0, x1, base, top, far(band, d))
        R(x0 - 0.15, x1 + 0.15, top - 0.25, top + 0.10, far([q * 0.72 for q in band], d))
        n, z = int((x1 - x0 - 0.8) / bay), base + 0.15
        while z + 2.5 < top:
            for i in range(n):
                xa = x0 + 0.4 + i * bay
                glass(xa + 0.05, xa + bay - 0.05, z + 0.95, z + 2.55, d)
                R(xa - 0.04, xa + 0.05, z + 0.95, z + 2.55, far(frame, d))
                if rng.random() < 0.5:
                    R(xa + 0.05, xa + bay - 0.05, z + 2.02, z + 2.09, far(frame, d))
            R(x0, x1, z + 2.55, z + 2.63, far([q * 0.66 for q in band], d))
            R(x0, x1, z + 0.86, z + 0.95, far([q * 1.10 for q in band], d))
            for _ in range(int((x1 - x0) / 1.4)):                                   # rain has run down below the sills for fifty years
                xs, w = rng.uniform(x0, x1), rng.uniform(0.04, 0.22)
                R(xs, xs + w, z - rng.uniform(-0.1, 0.5), z + 0.86, far([q * 0.80 for q in band], d), int(rng.uniform(30, 90)))
            z += floor

    def bricks(x0, x1, top, d, rgb, pitch=2.9, floor=3.5, base=0.2):
        """An older house of the same place: brick, single windows with pale sills, a parapet."""
        R(x0, x1, base, top, far(rgb, d))
        for _ in range(900):
            xs, zs = rng.uniform(x0, x1 - 0.9), rng.uniform(base, top)
            R(xs, xs + rng.uniform(0.25, 0.9), zs, zs + 0.075, far([q * rng.uniform(0.84, 1.12) for q in rgb], d), 120)
        R(x0 - 0.1, x1 + 0.1, top - 0.1, top + 0.22, far((168, 164, 152), d))
        n, z = int((x1 - x0) / pitch), base + 0.25
        while z + 2.6 < top:
            for i in range(n):
                xa = x0 + (x1 - x0 - n * pitch) / 2 + i * pitch + 0.85
                R(xa - 0.08, xa + 1.28, z + 0.85, z + 0.97, far((178, 174, 162), d))
                R(xa - 0.04, xa + 1.24, z + 0.97, z + 2.66, far((206, 208, 200), d))
                glass(xa + 0.04, xa + 0.57, z + 1.05, z + 2.58, d, 0.10)
                glass(xa + 0.63, xa + 1.16, z + 1.05, z + 2.58, d, 0.10)
            z += floor
        for xd in (x0 + 0.35, x1 - 0.45):
            R(xd, xd + 0.10, base, top, far((88, 92, 94), d))

    # the lawn, a path, the far row
    R(-1, 91, -3.5, 0.9, far((96, 108, 74), 0.18))
    strips(-2, 13, 9.3, 0.34, (150, 150, 144), (196, 200, 198))
    bricks(11.5, 27, 7.9, 0.30, (136, 88, 72))
    strips(29.5, 50, 11.6, 0.24, (146, 148, 146), (72, 92, 100))
    for i in range(5):                                                              # one stair tower with coloured panels
        R(50, 53.6, 0.2 + 2.5 * i, 2.5 + 2.5 * i, far((44, 104, 120) if i % 2 else (58, 122, 134), 0.24))
    R(49.9, 53.7, 12.7, 12.95, far((92, 98, 100), 0.24))
    bricks(56, 71, 8.6, 0.32, (148, 104, 82))
    strips(69, 92, 10.4, 0.38, (156, 154, 146), (200, 204, 202))
    lawn = skia.Paint(AntiAlias=True)
    lawn.setShader(skia.GradientShader.MakeLinear([skia.Point(0, Y(0.35)), skia.Point(0, H)], [skia.Color(118, 128, 98), skia.Color(78, 92, 58)]))
    c.drawRect(skia.Rect.MakeLTRB(0, Y(0.35), W, H), lawn)
    q = skia.Path()
    q.moveTo(0, Y(-0.15))
    for x, z in ((W, -0.35), (W, -0.62), (0, -0.36)):
        q.lineTo(x, Y(z))
    q.close()
    c.drawPath(q, P((158, 156, 148)))
    for _ in range(2600):
        x, z = rng.uniform(0, 90), -3.0 + 3.3 * rng.random() ** 0.6
        R(x, x + rng.uniform(0.1, 0.7), z, z + 0.03, (66, 78, 48) if rng.random() < 0.6 else (132, 136, 96), 70)
    for xh in np.arange(-1, 91, 1.1):                                               # a clipped hedge before the old house
        if 9 < xh < 30 or 55 < xh < 72:
            c.drawOval(skia.Rect.MakeXYWH((xh - 0.3) * S, Y(1.15 + 0.1 * rng.random()), 1.9 * S, 1.3 * S), P(far((52, 66, 46), 0.14)))
    for xl in (8.0, 24.0, 41.0, 58.5, 76.0):                                        # lamp posts along the path
        R(xl, xl + 0.09, -0.3, 4.6, far((70, 78, 80), 0.10))
        R(xl - 0.18, xl + 0.40, 4.55, 4.68, far((84, 92, 94), 0.10))
    c.flush()
    built = (np.abs(a[..., :3].astype(np.int16) - clear).max(-1) > 3)[..., None]    # weather on everything that is not sky: large clouds of it, and grain
    grime = (0.84 + 0.30 * fbm(H, W, 260, rng)) * (0.90 + 0.20 * fbm(H, W, 34, rng, 4)) * (0.94 + 0.12 * rng.random((H, W), np.float32))
    run = cv2.resize(rng.random((9, W // 7), np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    a[..., :3] = np.where(built, np.clip(a[..., :3] * (grime * (0.93 + 0.14 * run))[..., None], 0, 255), a[..., :3]).astype(np.uint8)
    for x, L, w in ((4.5, 2.1, 15), (15.5, 2.5, 19), (21.5, 1.7, 11), (28.2, 2.6, 21), (37.0, 1.9, 13), (45.5, 2.4, 18), (54.6, 2.0, 13), (61.0, 2.6, 20), (67.5, 1.8, 11), (74.5, 2.4, 17), (84.0, 2.3, 16)):
        tree(c, x * S, Y(-0.35 - 0.5 * rng.random()), L * S, rng.normal(0, 0.05), w, rng)
    del s
    b = cv2.GaussianBlur(a[..., :3].astype(np.float32), (0, 0), 1.9)
    b += 5.0 * cv2.GaussianBlur(rng.normal(0, 1, (H, W, 1)).astype(np.float32), (0, 0), 1.2)[..., None]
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
    dict(outside_wide=outside_wide, board=board)[sys.argv[1]](sys.argv[2])
