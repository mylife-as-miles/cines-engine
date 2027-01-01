"""What stands round the photograph, and the photograph as a print. All surfaces are linear reflectance, drawn by code.

    <gfx python> gfx/photo/surfaces.py [print] [board] [wall]        # writes out/gfx/cache/photo_*.npy

The print. The released picture is used whole and as it is. Everything in this film goes through one curve (film.finish) on its way
to the screen, and that curve would change her colours. So the picture is first put through the same curve backwards: a print lying
in plain white light of the brightness REF then comes out with exactly the colours of the file. Only the light of the place, and
nothing else, is added to it. check() measures how far a finished frame is from the file.
"""
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[1] / "table")]
from prints import fbm  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "out/gfx/cache"
PHOTO = ROOT / "out/archive/photos/maria_released_wmp.jpg"
WIDE, EDGE = 118.0, 4.2                                            # the picture's width and its white border, mm
REF = 3.60                                                         # light leaving pure white paper there (irradiance / pi)
BOARD, WALL = (-.36, -.44, .72, .44), (-.42, -.01, .84, .42)       # x, y|z, width, height in metres
BORDER = (.400, .333, .232)                                       # its paper, yellowed: less light than her face
BR, WR = 6.0, 5.0                                                  # texels per mm


def curve():
    x = np.linspace(0, 1, 8192); y = 15.5 * x ** 6 - 40.14 * x ** 5 + 31.96 * x ** 4 - 6.868 * x ** 3 + .4298 * x ** 2 + .1191 * x - .00232; return x, np.maximum.accumulate(y)


IN = np.array([[.842479062253094, .0784335999999992, .0792237451477643], [.0423282422610123, .878468636469772, .0791661274605434], [.0423756549057051, .0784336, .879142973793104]])
OUT = np.array([[1.19687900512017, -.0980208811401368, -.0990297440797205], [-.0528968517574562, 1.15190312990417, -.0989611768448433], [-.0529716355144438, -.0980434501171241, 1.15107367264116]])


def unprint(rgb):
    """Screen colours 0..1 -> the light that film.finish(sat=1, lift=0) turns into exactly those."""
    x, y = curve(); q = rgb.reshape(-1, 3) @ np.linalg.inv(OUT).T; p = 2.0 ** (np.interp(q, y, x) * 16.5 - 12.47393); return np.maximum(p @ np.linalg.inv(IN).T, 0).reshape(rgb.shape).astype(np.float32)


def photo():
    a = cv2.imread(str(PHOTO))[..., ::-1].astype(np.float64) / 255; h, w = a.shape[:2]; res = w / WIDE; e = round(EDGE * res); L = unprint(a) / REF
    print("picture", (w, h), "as paper: 99.9 %% below %.2f, brightest %.2f" % (np.percentile(L, 99.9), L.max())); o = np.empty((h + 2 * e, w + 2 * e, 3), np.float32); o[:] = BORDER
    k = .90; o[e:e + h, e:e + w] = np.where(L > k, k + .70 * (1 - np.exp(-(L - k) / .70)), L);              # above white paper it bends off softly (on screen: .97 becomes .95)
    np.save(CACHE / "photo_print.npy", o.astype(np.float16)); print("print %.1f x %.1f mm" % (o.shape[1] / res, o.shape[0] / res), flush=True); return o.shape[1] / res, o.shape[0] / res


def board():
    """The top of an old cupboard: two wide boards under a brown varnish, darker in the grain, rubbed pale where hands and things have been."""
    w, h = round(BOARD[2] * 1000 * BR), round(BOARD[3] * 1000 * BR); X, Y = np.meshgrid((np.arange(w) + .5) / BR, (np.arange(h) + .5) / BR); r = np.random.default_rng(8)
    col, hgt = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); rough = np.zeros((h, w), np.float32); joint = np.ones((h, w), np.float32); y0 = -40.0
    for k, wide in enumerate((268, 260)):
        m = (Y >= y0) & (Y < y0 + wide); ys = np.nonzero(m.any(1))[0]; a, b = ys[0], ys[-1] + 1; y = (Y[a:b] - y0 - wide / 2).astype(np.float32); x = X[a:b].astype(np.float32); n = b - a
        wob = 9 * fbm(n, w, BR, 230, 20 + k, 2, (2.2, 1)) + 1.6 * fbm(n, w, BR, 46, 30 + k, 2, (5, 1)); rad = np.sqrt((y - (-30, 52)[k] + wob) ** 2 + ((24, 30)[k] + (x - 360) * (.034, -.026)[k]) ** 2); rg = rad / 5.6 + .30 * fbm(n, w, BR, 90, 40 + k, 2, (4, 1)); q = rg - np.floor(rg)
        late = np.clip((q - .30) / .62, 0, 1) ** 1.5 * (1 - np.clip((q - .95) / .05, 0, 1)); f = fbm(n, w, BR, .55, 60 + k, 2, (70, 1)); f2 = fbm(n, w, BR, 2.6, 70 + k, 2, (34, 1)); pores = np.clip(fbm(n, w, BR, .32, 80 + k, 1, (18, 1)) - 1.25, 0, 1); rub = np.clip(.5 * fbm(n, w, BR, 95, 90 + k, 3) + .25 * fbm(n, w, BR, 12, 92 + k, 2, (6, 1)) + .18, 0, 1)
        g = np.clip(.62 * late + .10 * f + .09 * f2 + .16, 0, 1)[..., None]; c = np.array((.054, .0245, .0100)) * (1, 1.10)[k] * (1 - g) + np.array((.0150, .0062, .0029)) * g; c = c * (1 - .45 * pores)[..., None]; c = c + (np.array((.072, .039, .0185)) - c) * (.42 * rub * (1 - .6 * g[..., 0]))[..., None]
        col[a:b] = c; hgt[a:b] = .030 * late + .008 * f - .045 * pores + .05 * fbm(n, w, BR, 120, 95 + k, 2); rough[a:b] = .47 + .05 * f2 + .16 * rub + .10 * pores; e = np.minimum(Y[a:b] - y0, y0 + wide - Y[a:b]); joint[a:b] = np.clip((e - .15) / .7, 0, 1); hgt[a:b] -= .35 * np.exp(-e / .6); y0 += wide
    for _ in range(170):                                                                                  # dents and scratches of use
        x, y, L, a = r.uniform(0, w), r.uniform(0, h), r.uniform(2, 34) * BR, r.normal(0, .5) + (1.57 if r.random() < .2 else 0); d = (int(x), int(y)), (int(x + L * np.cos(a)), int(y + L * np.sin(a))); cv2.line(hgt, *d, float(hgt[int(y), int(x)] - r.uniform(.008, .03)), 1, cv2.LINE_AA); cv2.line(rough, *d, .62, 1, cv2.LINE_AA)
    col *= (.18 + .82 * joint)[..., None] * (1 + .06 * fbm(h, w, BR, 150, 6, 3))[..., None]; bake("board", col, hgt, BR, np.clip(rough, .36, .8))


def dots(w, h):
    """The paper's pattern: small lozenges in a half drop, 17 mm apart. How much ink, 0..1. (No leaves: on this wall they look like shadows.)"""
    X, Y = np.meshgrid((np.arange(w) + .5) / WR, (np.arange(h) + .5) / WR); a = np.zeros((h, w), np.float32)
    for dx, dy in ((0, 0), (8.5, 11.0)): x, y = (X + dx) % 17 - 8.5, (Y + dy) % 22 - 11; d = np.abs(x) / 1.25 + np.abs(y) / 2.1; a = np.maximum(a, np.clip((1 - d) * 4, 0, 1)); a = np.maximum(a, .55 * np.clip(1.6 - np.hypot(x, np.abs(y) - 3.6) * 3.2, 0, 1))
    return a.astype(np.float32)


def wall():
    """The wall of the village room, close: dark green paper over uneven plaster, its small pattern worn thin long ago."""
    w, h = round(WALL[2] * 1000 * WR), round(WALL[3] * 1000 * WR); slow, mid, fine = fbm(h, w, WR, 150, 6, 3), fbm(h, w, WR, 17, 7, 4), fbm(h, w, WR, 1.9, 8, 3); hgt = .70 * fbm(h, w, WR, 170, 1, 2) + .24 * fbm(h, w, WR, 38, 2, 3) + .060 * fbm(h, w, WR, 9, 3, 3) + .014 * fbm(h, w, WR, 1.6, 4, 2) + .024 * fbm(h, w, WR, 3.2, 5, 2, (11, 1))
    c = np.array((.0118, .0203, .0143), np.float32)[None, None] * np.clip(1 + .09 * slow + .07 * mid + .05 * fine, .5, 1.6)[..., None]; thin = np.clip(.62 + .30 * mid + .34 * fine, 0, 1) * np.clip(.8 + .3 * slow, .3, 1); a = cv2.GaussianBlur(dots(w, h), (0, 0), .8) * np.clip(thin * 1.25, 0, 1) * .72
    c = c + (np.array((.0300, .0365, .0205), np.float32) - c) * a[..., None]; bake("wall", c, hgt + .012 * a, WR, np.full((h, w), .90, np.float32))


def bake(name, col, hgt, res, rough):
    """Colour + roughness, and the relief as a normal picture (both with the first row at the foot)."""
    gy, gx = np.gradient(hgt.astype(np.float32), 1 / res); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    np.save(CACHE / f"photo_{name}.npy", np.dstack([np.clip(np.clip(col, 0, 1) ** (1 / 2.2), 0, 1) * 255, rough * 255]).astype(np.uint8)); np.save(CACHE / f"photo_{name}_n.npy", ((n * .5 + .5) * 255 + .5).astype(np.uint8)); print(name, col.shape, "mean", col.mean((0, 1)).round(3), flush=True)


def check(frame, uv, name=""):
    """frame: a finished picture; uv: for every pixel where on the picture it looks (0..1, nan elsewhere). Mean difference to the file, in
    CIELAB, over blocks: (lightness, colour)."""
    a = cv2.imread(str(PHOTO)).astype(np.float32) / 255; h, w = a.shape[:2]; m = np.isfinite(uv[..., 0]); k = np.sqrt(w * h / max(1, m.sum())); small = cv2.GaussianBlur(a, (0, 0), max(.5, k * .6))
    see = cv2.remap(small, (uv[..., 0] * w - .5).astype(np.float32), (uv[..., 1] * h - .5).astype(np.float32), cv2.INTER_LINEAR); A, B = cv2.cvtColor(see, cv2.COLOR_BGR2LAB), cv2.cvtColor(frame[..., ::-1].astype(np.float32) / 255, cv2.COLOR_BGR2LAB); d = (B - A)[m]
    print(name, "light %+.1f (sd %.1f)   a %+.1f   b %+.1f   (CIELAB, on %d pixels)" % (d[:, 0].mean(), d[:, 0].std(), d[:, 1].mean(), d[:, 2].mean(), m.sum())); return d


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True); q = sys.argv[1:] or ["print", "board", "wall"]
    for n in q: dict(print=photo, board=board, wall=wall)[n]()
