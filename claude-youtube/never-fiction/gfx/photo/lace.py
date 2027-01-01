"""Crocheted net lace for a kitchen window, drawn thread by thread: a square net, its pattern made of filled squares (eight-pointed
stars, small diamonds and a stepped border, as village curtains have it). Writes out/gfx/tex/lace.png: how much thread there is.

    <gfx python> gfx/photo/lace.py"""
import sys
from pathlib import Path
import cv2
import numpy as np
import skia
ROOT = Path(__file__).resolve().parents[2]
CELL, RES = 3.0, 10                                               # mm, px per mm
STAR = """
.......#.......
......###......
..#..##.##..#..
..##.#.#.#.##..
..###..#..###..
...##..#..##...
.##...###...##.
##.#####.#####.
.##...###...##.
...##..#..##...
..###..#..###..
..##.#.#.#.##..
..#..##.##..#..
......###......
.......#.......""".split()
SMALL = ["..#..", ".###.", "##.##", ".###.", "..#.."]


def cells(nx, ny):
    """Which squares of the net are filled (row 0 = the foot of the curtain)."""
    a = np.zeros((ny, nx), bool)
    def put(m, cx, cy):
        m = np.array([[c == "#" for c in r] for r in m]); h, w = m.shape; y0, x0 = cy - h // 2, cx - w // 2
        for y in range(h):
            for x in range(w):
                if m[y, x] and 0 <= y0 + y < ny and 0 <= x0 + x < nx: a[y0 + y, x0 + x] = True
    for x in range(nx):                                            # the border: steps and a full row
        s = abs((x % 10) - 5); a[2, x] = a[3, x] = True; a[4 + min(s, 3), x] = True; a[11, x] = True
        if x % 2 == 0: a[10, x] = True
    for k, y in enumerate(range(22, ny + 20, 20)):                  # rows of stars, each row set between those below
        for x in range(0, nx + 20, 20): put(STAR, x + 10 * (k % 2 == 0), y); put(SMALL, x + 10 * (k % 2), y)
    return a


def main(nx=100, ny=150):
    r = np.random.default_rng(5); a = cells(nx, ny); W, H = int(nx * CELL * RES), int((ny + 3) * CELL * RES); s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.ColorBLACK)
    jx, jy = r.normal(0, .16, (ny + 1, nx + 1)), r.normal(0, .16, (ny + 1, nx + 1)); px = lambda i, j: (np.clip((j * CELL + jx[i, j]) * RES, 1, W - 1), H - (3 * CELL + i * CELL + jy[i, j]) * RES)
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap)
    def line(a_, b_, w, al): p.setStrokeWidth(float(w * RES * r.uniform(.85, 1.15))); p.setColor(skia.Color4f(1, 1, 1, float(al))); m = ((a_[0] + b_[0]) / 2 + r.normal(0, .8), (a_[1] + b_[1]) / 2 + r.normal(0, .8)); q = skia.Path(); q.moveTo(*a_); q.quadTo(*m, *b_); c.drawPath(q, p)
    for i in range(ny + 1):
        for j in range(nx + 1):
            if j < nx: line(px(i, j), px(i, j + 1), .42, .95)
            if i < ny: line(px(i, j), px(i + 1, j), .46, .95)
    for i, j in zip(*np.nonzero(a)):                                # a filled square: three upright stitches
        A, B, C, D = px(i, j), px(i, j + 1), px(i + 1, j), px(i + 1, j + 1)
        for k in (.25, .5, .75): line(tuple(A[q] + (B[q] - A[q]) * k for q in (0, 1)), tuple(C[q] + (D[q] - C[q]) * k for q in (0, 1)), .74, .92)
    p2 = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, Color=skia.Color4f(1, 1, 1, .95), StrokeWidth=.55 * RES)      # a scalloped foot
    for j in range(0, nx, 5):
        x0, y0 = px(0, j); x1, _ = px(0, min(j + 5, nx))
        for k, d in enumerate((.62, 1.0)): q = skia.Path(); q.moveTo(x0, y0); q.cubicTo(x0 + (x1 - x0) * .12, y0 + 2.7 * CELL * RES * d, x1 - (x1 - x0) * .12, y0 + 2.7 * CELL * RES * d, x1, y0); c.drawPath(q, p2)
    o = s.toarray()[..., 0]; cv2.imwrite(str(ROOT / "out/gfx/tex/lace.png"), o); print("lace", o.shape, "thread %.2f" % (o.mean() / 255))


if __name__ == "__main__": main()
