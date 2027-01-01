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
WIDE, EDGE = 118.0, 6.0                                            # the picture's width and its white border, mm
REF = 3.60                                                         # light leaving pure white paper there (irradiance / pi)
BOARD, WALL = (-.36, -.44, .72, .44), (-.42, -.01, .84, .42)       # x, y|z, width, height in metres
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
    print("picture", (w, h), "as paper: 99.9 %% below %.2f, brightest %.2f" % (np.percentile(L, 99.9), L.max())); o = np.empty((h + 2 * e, w + 2 * e, 3), np.float32); o[:] = (.925, .915, .890)
    k = .90; o[e:e + h, e:e + w] = np.where(L > k, k + .70 * (1 - np.exp(-(L - k) / .70)), L);              # above white paper it bends off softly (on screen: .97 becomes .95)
    np.save(CACHE / "photo_print.npy", o.astype(np.float16)); print("print %.1f x %.1f mm" % (o.shape[1] / res, o.shape[0] / res), flush=True); return o.shape[1] / res, o.shape[0] / res


def board():
    """Three pale boards, scrubbed for years: soft early wood worn a little lower than the rings, dents, a cup's faint ring."""
    w, h = round(BOARD[2] * 1000 * BR), round(BOARD[3] * 1000 * BR); X, Y = np.meshgrid((np.arange(w) + .5) / BR, (np.arange(h) + .5) / BR); r = np.random.default_rng(8)
    col, hgt = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); joint = np.ones((h, w), np.float32); y0 = -6.0
    for k, wide in enumerate((150, 158, 162)):
        m = (Y >= y0) & (Y < y0 + wide); ys = np.nonzero(m.any(1))[0]; a, b = ys[0], ys[-1] + 1; y = (Y[a:b] - y0 - wide / 2).astype(np.float32); x = X[a:b].astype(np.float32); n = b - a
        wob = 5.5 * fbm(n, w, BR, 210, 20 + k, 2, (2.4, 1)) + 1.1 * fbm(n, w, BR, 40, 30 + k, 2, (5, 1)); yc, z0 = (-18, 34, -46)[k], (30, 21, 40)[k] + (x - 360) * (.030, -.022, .034)[k]
        rad = np.sqrt((y - yc + wob) ** 2 + z0 ** 2) * (1, .94, 1.07)[k]; rg = rad / 4.3 + .30 * fbm(n, w, BR, 90, 40 + k, 2, (4, 1)); q = rg - np.floor(rg); years = np.random.default_rng(50 + k).uniform(.55, 1.15, 400)[np.clip(np.floor(rg).astype(int), 0, 399)]
        late = np.clip((q - .42) / .50, 0, 1) ** 1.7 * (1 - np.clip((q - .955) / .045, 0, 1)) * years
        f = fbm(n, w, BR, .55, 60 + k, 2, (70, 1)); f2 = fbm(n, w, BR, 2.6, 70 + k, 2, (34, 1)); pores = np.clip(fbm(n, w, BR, .30, 80 + k, 1, (16, 1)) - 1.55, 0, 1)
        early, dark = np.array((.590, .385, .180)) * (1, .955, 1.03)[k], np.array((.370, .195, .068)); c = early[None, None] * (1 - late[..., None] * .62) + dark[None, None] * (late[..., None] * .62); c = c * (1 + .035 * f + .030 * f2 - .20 * pores)[..., None] * (1 + .035 * fbm(n, w, BR, 260, 90 + k, 2))[..., None]
        col[a:b] = c; hgt[a:b] = .050 * late + .010 * f - .03 * pores + .05 * fbm(n, w, BR, 120, 95 + k, 2); e = np.minimum(Y[a:b] - y0, y0 + wide - Y[a:b]); joint[a:b] = np.clip((e - .12) / .55, 0, 1); hgt[a:b] -= .40 * np.exp(-e / .55); y0 += wide
    for _ in range(120):                                                                                  # dents and scratches of use
        x, y, L, a = r.uniform(0, w), r.uniform(0, h), r.uniform(2, 26) * BR, r.uniform(0, 6.28); cv2.line(hgt, (int(x), int(y)), (int(x + L * np.cos(a)), int(y + L * np.sin(a))), float(hgt[int(y), int(x)] - r.uniform(.008, .035)), 1, cv2.LINE_AA)
    col *= (.25 + .75 * joint)[..., None]; cx, cy = (.118 - BOARD[0]) * 1000 * BR, (-.128 - BOARD[1]) * 1000 * BR; d = np.hypot(X * BR - cx, Y * BR - cy) / BR; ring = np.exp(-((d - 34.5) / .85) ** 2) + .35 * np.exp(-((d - 33.2) / 1.6) ** 2)
    ring *= np.clip(.55 + .45 * fbm(h, w, BR, 22, 5, 2), 0, 1); col *= 1 - ring[..., None] * np.array((.10, .16, .22)); gloss = np.clip(.60 + .06 * fbm(h, w, BR, 30, 6, 3), .4, .9)
    bake("board", col, hgt, BR, gloss)


def wall():
    """Limewashed plaster, many coats: cream, never quite flat, a few brush strokes."""
    w, h = round(WALL[2] * 1000 * WR), round(WALL[3] * 1000 * WR); hgt = .55 * fbm(h, w, WR, 170, 1, 2) + .16 * fbm(h, w, WR, 38, 2, 3) + .045 * fbm(h, w, WR, 9, 3, 3) + .009 * fbm(h, w, WR, 1.6, 4, 2) + .018 * fbm(h, w, WR, 3.2, 5, 2, (11, 1))
    c = np.array((.345, .190, .046), np.float32)[None, None] * (1 + .020 * fbm(h, w, WR, 130, 6, 3) + .010 * fbm(h, w, WR, 9, 7, 3))[..., None]; bake("wall", c, hgt, WR, np.full((h, w), .92, np.float32))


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
