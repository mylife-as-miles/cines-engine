"""What a camera move uncovers gets the light of the picture it is seen in.

A second render (scenes/depth.py --moves, tools/dolly.py back()) shows what stands behind the near things. It starts just behind
them, so the lit air before it is missing, and it knows one light only: in a hazy place, or in another state of the light (a game
that colours a wall, a lamp switched off), a dark copy of every figure would appear beside the figure. Where the picture and the
second render show the same surface, a straight line from one to the other (gain and offset, in linear light) is measured in the
surroundings of every pixel and carried in behind the near things. match() is called by tools/assemble.py for every picture of a
shot. By hand, to measure: python3 match_back.py stage/camera [...] [--pic FILE] [--see OUT.jpg]"""
import sys
from pathlib import Path

import cv2
import numpy as np

SCALES = ((14, 1.0), (32, .12), (80, .02), (220, .002))        # pixels of a 1920 picture, and how much each counts beside a nearer one


def lin(a): return (a.astype(np.float32) / 255) ** 2.2
def enc(a): return np.clip(a, 0, 1) ** (1 / 2.2) * 255
def inv(z): return np.where(np.isfinite(z) & (z < 1e6) & (z > 0), 1 / np.maximum(z, 1e-4), 1e-6).astype(np.float32)


def fitted(P, B, ok, size):
    """gain and offset of P against B around every pixel, where ok; carried on to where it is not (measured at a quarter of the size)"""
    x, y = B[ok], P[ok]; t = np.array([np.clip(np.cov(x[:, c], y[:, c])[0, 1] / max(x[:, c].var(), 1e-9), .4, 1.3) for c in range(3)], np.float32)
    h, w = P.shape[:2]; q4 = (w // 4, h // 4); less = lambda a: cv2.resize(a, q4, interpolation=cv2.INTER_AREA)
    G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * size / 4, borderType=cv2.BORDER_REFLECT)
    v = ok.astype(np.float32); parts = [less(v)] + [less(a * v[..., None]) for a in (B, P, B * B, B * P)]
    A = np.zeros((h // 4, w // 4, 3), np.float32); O = np.zeros_like(A); N = np.zeros(A.shape[:2], np.float32)
    for s, share in SCALES:
        n = G(parts[0], s); m = np.maximum(n, 1e-6)[..., None]; mb, mp, bb, bp = (G(a, s) / m for a in parts[1:])
        k = 2e-4; a = np.clip((np.maximum(bp - mb * mp, 0) + k * t) / (np.maximum(bb - mb * mb, 0) + k), .3, 1.4); q = (n * share)[..., None]
        A += q * a; O += q * (mp - a * mb); N += q[..., 0]
    N = np.maximum(N, 1e-9)[..., None]; more = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
    return more(A / N), more(O / N)


def whole(pic, bz):
    """dolly.back() takes over a pixel when its first sample holds. Where thin grass cuts the ground into crumbs, other samples of a
    pixel hold and the pixel stayed black: small black dots around every blade. Such pixels, and a rim around all that holds, get the
    colour beside them."""
    h, w = pic.shape[:2]; n = bz.shape[0] // h; a = (bz > 0)[:h * n, :w * n].reshape(h, n, w, n).any((1, 3)).astype(np.uint8)
    has = pic.max(2) > 0; need = (cv2.dilate(a, np.ones((9, 9), np.uint8)) > 0) & ~has
    if not need.any(): return pic
    c, v = pic.astype(np.float32), has.astype(np.float32)
    for _ in range(9):
        k = need & (v == 0)
        if not k.any(): break
        q = cv2.blur(v, (3, 3)); d = cv2.blur(c * v[..., None], (3, 3)); k &= q > 0; c[k] = d[k] / q[k][:, None]; v[k] = 1
    return np.clip(c + .5, 0, 255).astype(np.uint8)


def closed(pic, bz, bs, z):
    """A second render starts behind the near things, and where that plane passes through a wall or a chest it cuts them open: one looks
    into their black inside. Such a place, and empty black space behind a haze, counts as not rendered: tools/dolly.py then draws the
    surface beside it on. Only what the finished picture does not show there is touched."""
    h, w = pic.shape[:2]; n = bz.shape[0] // h; W, wb = inv(z), inv(bz)
    cell = lambda q: q[:h * n, :w * n].reshape(h, n, w, n)
    there = cell(bz > 0).any((1, 3)); same = cell((bz > 0) & (np.abs(wb - W) <= np.maximum(.015 * W, 2e-6))).any((1, 3))
    k = ((pic.max(2) <= 7) & there & ~same).astype(np.uint8); k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    c, lab, st, _ = cv2.connectedComponentsWithStats(k, connectivity=8); big = st[:, cv2.CC_STAT_AREA] >= 150 * (w / 1920) ** 2; big[0] = False
    k = big[lab]
    if not k.any(): return pic, bz, bs
    k = (cv2.dilate(k.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0) & (pic.max(2) <= 40) & ~same | k            # its rim, where light leaks in
    m = np.zeros(bz.shape, bool); m[:h * n, :w * n] = np.repeat(np.repeat(k, n, 0), n, 1); pic, bz, bs = pic.copy(), bz.copy(), bs.copy()
    pic[k] = 0; bz[m] = 0; bs[m] = 0
    return pic, bz, bs


def match(rgb, z, back, say=None):
    """back = (picture, depth, start) as dolly.back() gives it -> the same with the light of rgb; None stays None"""
    if back is None or back[0] is None: return None            # a move that uncovers nothing has no second renders
    back = closed(whole(back[0], back[1]), back[1], back[2], z)
    if not (back[1] > 0).any(): return None
    pic, bz, bs = back; h, w = rgb.shape[:2]; n = z.shape[0] // h; W, wb = inv(z), inv(bz)
    same = (bz > 0) & (np.abs(wb - W) <= np.maximum(.015 * W, 2e-6))
    ok = same[:h * n, :w * n].reshape(h, n, w, n).all((1, 3)).astype(np.uint8); ok = cv2.erode(ok, np.ones((7, 7), np.uint8))
    _, lab, st, _ = cv2.connectedComponentsWithStats(ok, connectivity=4); big = st[:, cv2.CC_STAT_AREA] >= 5000 * (w / 1920) ** 2; big[0] = False
    ok = big[lab]                                              # what one sees through a pane or a cage has the light of the pane
    if ok.sum() < 3000: return back
    a, b = rgb.astype(np.float32), pic.astype(np.float32); v = ok.astype(np.float32); G = lambda q: cv2.GaussianBlur(q, (0, 0), 10)
    q4 = lambda q: cv2.resize(q, (w // 4, h // 4), interpolation=cv2.INTER_AREA); m = G(q4(v)); off = np.abs(G(q4((a - b) * v[..., None]))) / np.maximum(m, 1e-3)[..., None]
    far = float(np.percentile(off.max(2)[m > .2], 97)) if (m > .2).any() else 0.
    if say is not None: say["off"] = far
    if far < 14: return back                                   # small differences tools/dolly.py evens out by itself
    A, O = fitted(lin(rgb), lin(pic), ok, w / 1920); out = np.clip(enc(A * lin(pic) + O) + .5, 0, 255).astype(np.uint8)
    if say is not None: say["left"] = float(np.abs(a[ok] - out[ok]).mean()); say["before"] = float(np.abs(a[ok] - b[ok]).mean())
    return np.where(pic.max(2, keepdims=True) > 0, out, pic).astype(np.uint8), bz, bs


if __name__ == "__main__":
    import json
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import dolly as D
    R = Path(__file__).resolve().parent.parent; av = sys.argv[1:]; opt = {k: av[av.index(k) + 1] for k in ("--pic", "--see") if k in av}
    moves = json.loads((R / "design/edit/moves.json").read_text())
    for name in [a for a in av if "/" in a and a not in opt.values()]:
        d, cam = R / "out/stages" / name.split("/")[0], name.split("/")[1]; z, _ = D.load(d, cam); b = D.back(d, cam, z, moves.get(name, {})); say = {}
        rgb = cv2.imread(opt.get("--pic", str(d / f"color_{cam}.png")))[..., ::-1].copy(); m = match(rgb, z, b, say); print(name, {k: round(v, 1) for k, v in say.items()})
        if "--see" in opt and m is not None: cv2.imwrite(opt["--see"], np.clip(np.vstack([cv2.resize(q, (960, 540), interpolation=cv2.INTER_AREA) for q in (rgb, b[0], m[0])])[..., ::-1] * 1.6, 0, 255).astype(np.uint8))
