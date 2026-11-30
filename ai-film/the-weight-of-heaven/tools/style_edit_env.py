#!/usr/bin/env python3
"""Style test: one of the film's environment references pushed toward the author's reference style, here, free.
Nothing generated.

    /root/leonxlnx/earshot/.venv/bin/python tools/style_edit_env.py [refs/ENV_E01_cathedral.jpg]
        ->  out/refs/STYLE_<name>_edit.png          full size
            refs/candidates/STYLE_<name>_edit.jpg   the copy kept with the film
            out/review/style_test/STYLE_<name>_before_after.jpg   the reference as it is, above the edit

The author's pictures (portraits) are flat, hard-edged planes of colour, a dark ink line, halftone dots and hatching
in the shadows, violet-blue light on the shadow side. For a place, with no face to lose, that is done here by
arithmetic on the reference's own pixels:

  planes     the picture is smoothed and its tones cut into a few flat steps, laid over the smoothed picture
  colour     lit stone goes a warm cream; shadow steps turn lilac, then violet-blue; a little more contrast
  line       an ink line where the picture's own forms have an edge, heavier at the strong edges
  screens    halftone dots in one middle shadow step, fine hatching in the deepest

A build that tried to keep the petals as white flecks (anything small and pale, by a top-hat) also whitened every
highlight on the bell, the steps and the column edges, and broke the line beside them: taken out. The petals are small
outlined shapes.

The reference itself is not changed: this writes a new file beside it.
"""
import os, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(HERE, *a)

STEPS = 7                 # flat tones
FLAT = 0.72               # how much of the flat step lies over the smoothed picture
SHADE = 0.85              # how far the darkest tones turn violet
VIOLET = np.array([-4.0, 15.0, -30.0], np.float32)
WARM = np.array([0.0, 2.0, 9.0], np.float32)          # lit stone: a warm cream
INK = np.array([9.0, 7.0, -12.0], np.float32)
DOT_PITCH, HATCH_PITCH = 12.0, 7.5                    # px at 2720 px width
CURVE = [16, 34, 60, 80, 90, 96.5, 99]                # where this picture's 1st, 5th, 25th, 50th, 75th, 95th and 99.5th percentile of tone go


def to_lab(bgr):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    return np.dstack([lab[..., 0] * 100.0 / 255.0, lab[..., 1] - 128.0, lab[..., 2] - 128.0])


def to_bgr(lab):
    x = np.dstack([lab[..., 0] * 255.0 / 100.0, lab[..., 1] + 128.0, lab[..., 2] + 128.0])
    return cv2.cvtColor(np.clip(x + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def planes(src):
    """The picture smoothed, its tones spread and cut into flat steps, and coloured. Returns the parts, so that
    tools/style_draw_env.py can draw on them before the line goes on."""
    H, W = src.shape[:2]; s = W / 2720.0
    sm_bgr = cv2.bilateralFilter(cv2.pyrMeanShiftFiltering(src, sp=int(18 * s), sr=30, maxLevel=2), 9, 30, 9)
    sm = to_lab(sm_bgr)
    # the reference is photographed in soft even light: its lit marble is a middle grey (L 70) and its shade hardly darker
    # (L 67). A drawn picture separates them. So the tones are first spread: the upper middle goes up to a cream white,
    # the lower middle stays, the darks go down a little. The curve is set from this picture's own spread of tones
    q = np.percentile(sm[..., 0], [1, 5, 25, 50, 75, 95, 99.5])
    L = np.interp(sm[..., 0], q, CURVE).astype(np.float32); sm[..., 0] = L
    depth = np.clip((95.0 - L) / 62.0, 0, 1)                             # 0 in the light, 1 in the deepest shadow
    edges = np.array([38, 54, 67, 77, 86, 93], np.float32)[-(STEPS - 1):]   # white, cream, pale, lilac, middle, violet, deep
    lev = np.searchsorted(edges, L).astype(np.uint8); k = int(2 * round(8 * s) + 1)
    lev = cv2.medianBlur(cv2.medianBlur(lev, k), k); n = len(edges) + 1
    # colour: lights warm, shadows lilac then violet-blue; a little more distance between light and shadow
    col = sm.copy()
    col[..., 0] = L
    col += (depth ** 1.5 * SHADE)[..., None] * VIOLET                    # only real shadow turns violet
    col += ((1 - depth) ** 1.5)[..., None] * WARM                        # lit stone: a warm cream
    flat = np.zeros_like(col)
    for i in range(n):
        sel = lev == i
        if sel.any():
            flat[sel] = col[sel].mean(0)
    return dict(H=H, W=W, s=s, q=q, L=L, lev=lev, n=n, col=col, flat=flat)


def screens(out, lev, s, where=None):
    """Halftone dots in one middle shadow step, fine hatching in the deepest. In place."""
    H, W = lev.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    p = DOT_PITCH * s; u = (xx + yy) * 0.7071 / p; v = (yy - xx) * 0.7071 / p
    d = np.hypot(u - np.floor(u) - 0.5, v - np.floor(v) - 0.5)
    hatch = (((xx * 0.5 + yy * 0.866) / (HATCH_PITCH * s)) % 1.0) < 0.26
    ok = True if where is None else where
    m = (lev == 2) & (d < 0.27) & ok; out[m, 0] -= 7.0; out[m, 1] += 2.0; out[m, 2] -= 5.0      # the middle shadow step
    m = (lev == 0) & hatch & ok; out[m, 0] += 7.0; out[m, 2] -= 4.0
    return d


def inkline(src, q, s):
    """The line: where the picture's own forms have an edge, heavier at the strong edges. 0..1."""
    g = cv2.GaussianBlur(np.interp(to_lab(cv2.bilateralFilter(src, 7, 28, 7))[..., 0], q, CURVE).astype(np.float32), (0, 0), 1.1 * s)
    g8 = np.clip(g * 2.55, 0, 255).astype(np.uint8)
    fine = cv2.Canny(g8, 26, 60) > 0; strong = cv2.Canny(g8, 60, 130) > 0
    strong = cv2.dilate(strong.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))).astype(bool)
    return fine, strong


def soften(fine, strong, s):
    ink = np.maximum(fine.astype(np.float32) * 0.6, strong.astype(np.float32) * 1.0)
    return np.clip(cv2.GaussianBlur(ink, (0, 0), 0.6 * s) * 1.25, 0, 1)


def restyle(src):
    c = planes(src); s = c['s']
    out = c['flat'] * FLAT + c['col'] * (1 - FLAT)
    screens(out, c['lev'], s)
    ink = soften(*inkline(src, c['q'], s), s)[..., None]
    out = out * (1 - ink) + INK * ink
    return cv2.GaussianBlur(to_bgr(out), (0, 0), 0.5)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'refs/ENV_E01_cathedral.jpg'
    name = os.path.splitext(os.path.basename(path))[0].replace('ENV_', '')
    src = cv2.imread(P(path)); assert src is not None, path
    res = restyle(src)
    os.makedirs(P('out/refs'), exist_ok=True); os.makedirs(P('out/review/style_test'), exist_ok=True)
    cv2.imwrite(P('out/refs/STYLE_%s_edit.png' % name), res)
    cv2.imwrite(P('refs/candidates/STYLE_%s_edit.jpg' % name), res, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(P('out/review/style_test/STYLE_%s_before_after.jpg' % name), np.vstack([src, np.full((24, src.shape[1], 3), 20, np.uint8), res]), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print('wrote refs/candidates/STYLE_%s_edit.jpg' % name, res.shape)


if __name__ == '__main__':
    main()
