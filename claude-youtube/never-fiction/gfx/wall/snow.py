"""Snow in front of a house at night, words pressed into it. The house is never seen, only what its windows do to the snow: to the
left the moving blue of a television, to the right a lamp behind a window with glazing bars. Snow is soft: light goes a few
millimetres into it, and single crystals flash as the eye moves. Same engine as wall.py."""
import hashlib
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import relief as R  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "out/gfx/cache"
GOLD = np.array([1.0, .555, .165], np.float32)
SKY = np.array([.045, .085, .150], np.float32)
WHITE = np.array([.90, .92, .93], np.float32)


def drift(h, w, cell, seed=9):
    res = 1 / cell / 1000
    H = .022 * R.fbm(h, w, res, 1500, seed, 2) + .0062 * R.fbm(h, w, res, 420, seed + 1, 2) + .0011 * R.fbm(h, w, res, 95, seed + 2, 2) + .00034 * R.fbm(h, w, res, 9, seed + 3, 2)
    return H.astype(np.float32)


class Snow:
    def __init__(s, lines, size=.205, lead=.345, at=(-1.06, -.16), cell=.0021, field=(5.6, 4.9), depth=.040, lamp=(.30, 4.95, 2.05), window=None, **type_):
        s.cell, (w, h) = cell, (round(field[0] / cell), round(field[1] / cell)); s.lamp = np.array(lamp, float); s.window = window or dict(y=2.75, x0=-.44, x1=.70, z0=.88, z1=1.52, cols=3, rows=2, bar=.034)
        key = hashlib.sha1(repr((lines, size, lead, at, cell, field, depth, lamp, type_, Path(__file__).read_text()[:3600], Path(R.__file__).read_text())).encode()).hexdigest()[:16]; f = CACHE / f"snow_{key}.npz"
        if f.exists(): z = np.load(f); s.H, s.T, s.S, s.A = z["H"], z["T"], z["S"], z["A"]
        else:
            m = R.words(lines, size, lead, cell, (h, w), at, **type_); m = R.blur(m + .10 * R.fbm(h, w, 1 / cell / 1000, 16, 41, 3) * (R.blur(m, 4) * (1 - R.blur(m, 4)) * 4), .8)
            H = drift(h, w, cell); k = R.raised(np.clip(m, 0, 1), cell, depth, .026, .009); u = np.clip(k / depth, 0, 1)
            rim = R.blur((u > .3).astype(np.float32), .020 / cell) * (1 - R.smooth(.0, .5, u)); s.H = (H - k + .012 * rim + .0016 * u * R.fbm(h, w, 1 / cell / 1000, 30, 43, 3)).astype(np.float32); s.H -= s.H.mean(); T = []
            for a in range(4):
                P = R.patch(-1.75 + .30 * a, -1.45 + .30 * a, 2.75, 2.75, .9, .9, 3, 1); P = np.concatenate([P + [0, 0, z] for z in (.12, .45, .78)]); T.append(R.light(s.H, cell, P, np.full(len(P), 1 / 4 / len(P)), 1.2, .004))
            s.T = np.stack(T); r = np.arange(7); L = s.lamp[None] + .035 * np.sqrt((r + .5) / 7)[:, None] * np.stack([np.cos(r * 2.4), 0 * r, np.sin(r * 2.4)], -1); s.S = R.light(s.H, cell, L, np.full(7, 1 / 7), 1.2, .003)
            A = np.ones((h, w), np.float32)
            for q, g in ((.02, 7), (.06, 3.5), (.16, 1.0)): A -= np.clip((R.blur(s.H, q / cell) - s.H) * g, -.12, .5)
            s.A = np.clip(A, .25, 1.2); CACHE.mkdir(parents=True, exist_ok=True); np.savez(f, H=s.H, T=s.T, S=s.S, A=s.A)
        h, w = s.H.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.X, s.Y = (xx + .5 - w / 2) * cell, (h / 2 - yy - .5) * cell
        r = np.random.default_rng(8); s.spark = (r.random((h, w)) ** 420).astype(np.float32); s.phase = r.random((h, w)).astype(np.float32) * 6.283

    def gobo(s):
        q, l = s.window, s.lamp; k = (l[1] - q["y"]) / (l[1] - s.Y); x = l[0] + (s.X - l[0]) * k; z = l[2] + (s.H - l[2]) * k; pen = .011 + 0 * k
        e = lambda v, a: R.smooth(-1, 1, (v - a) / pen); g = e(x, q["x0"]) * (1 - e(x, q["x1"])) * e(z, q["z0"]) * (1 - e(z, q["z1"]))
        for i in range(1, q["cols"]): c = q["x0"] + (q["x1"] - q["x0"]) * i / q["cols"]; g *= 1 - e(x, c - q["bar"] / 2) * (1 - e(x, c + q["bar"] / 2))
        for i in range(1, q["rows"]): c = q["z0"] + (q["z1"] - q["z0"]) * i / q["rows"]; g *= 1 - e(z, c - q["bar"] / 2) * (1 - e(z, c + q["bar"] / 2))
        return g

    def radiance(s, t, tv, lamp, night=1.0):
        L = np.multiply.outer(s.A * night, SKY * .62)
        if tv is not None: L += np.tensordot(np.moveaxis(s.T, 0, -1), np.asarray(tv, np.float32), 1)
        if lamp > 0: L += (s.S * s.gobo() * lamp)[..., None] * GOLD + (s.A * lamp * .0011)[..., None] * GOLD
        L = np.stack([.40 * L[..., c] + .60 * R.blur(L[..., c], m / s.cell) for c, m in ((0, .0110), (1, .0085), (2, .0065))], -1)
        f = s.spark * (.5 + .5 * np.sin(s.phase + t * 1.3)) ** 6
        return (L * WHITE * (1 + 18 * f[..., None])).astype(np.float32)

    def beam(s, p, lamp):
        """Whether a point in the air stands in the window's light, and how bright."""
        q, l = s.window, s.lamp; k = (l[1] - q["y"]) / np.maximum(l[1] - p[:, 1], 1e-3); x, z = l[0] + (p[:, 0] - l[0]) * k, l[2] + (p[:, 2] - l[2]) * k
        return ((x > q["x0"]) & (x < q["x1"]) & (z > q["z0"]) & (z < q["z1"]) & (p[:, 1] < q["y"])) * lamp / ((p - l) ** 2).sum(-1)

    def flakes(s, img, cam, t, tv, lamp, mm, fstop, n=1500, size=.0032):
        """Snow still coming down, seen only where light finds it. Added to the linear picture."""
        r = np.random.default_rng(21); h, w = img.shape[:2]; top = 2.9; v = r.uniform(.45, .85, n); ph = r.uniform(0, 6.28, (n, 2)); p0 = np.stack([r.uniform(-3, 3, n), r.uniform(-3.7, 2.4, n), r.uniform(0, top, n)], -1)
        def at(t): z = (p0[:, 2] - v * t) % top; return np.stack([p0[:, 0] + .10 * np.sin(t * 1.1 + ph[:, 0]) + .05 * t, p0[:, 1] + .07 * np.sin(t * .9 + ph[:, 1]), z], -1)
        p, q = at(t), at(t + .5 / 24); ok = np.abs(p[:, 2] - q[:, 2]) < .5; g = s.beam(p, lamp) * .42; b = (np.asarray(tv).mean(0) if tv is not None else np.zeros(3)) * .030 + SKY * .05
        for i in np.nonzero(ok)[0]:
            e = [p[i] - cam.eye, q[i] - cam.eye]; z = e[0] @ cam.f
            if z < .25: continue
            xy = [((d @ cam.r) / (d @ cam.f) * cam.lens * h / 2 + w / 2, h / 2 - (d @ cam.u) / (d @ cam.f) * cam.lens * h / 2) for d in e]
            f = cam.lens * h / 2; coc = mm / 2000 / fstop * abs(1 / z - 1 / cam.dist) * f; rad = float(np.hypot(size * (.6 + .8 * (i % 7) / 7) / z * f, coc * .9) + .45); L = float(np.hypot(xy[1][0] - xy[0][0], xy[1][1] - xy[0][1]))
            m = int(rad * 2.2 + L) + 2; cx, cy = (xy[0][0] + xy[1][0]) / 2, (xy[0][1] + xy[1][1]) / 2; x0, x1, y0, y1 = int(cx) - m, int(cx) + m + 1, int(cy) - m, int(cy) + m + 1
            if x1 < 0 or y1 < 0 or x0 >= w or y0 >= h: continue
            x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h); yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); ux, uy = ((xy[1][0] - xy[0][0]) / (L + 1e-6), (xy[1][1] - xy[0][1]) / (L + 1e-6)); a = (xx - cx) * ux + (yy - cy) * uy; d = np.hypot(np.maximum(np.abs(a) - L / 2, 0), -(xx - cx) * uy + (yy - cy) * ux)
            k = np.clip((rad - d) / max(.9, rad * .35) + .5, 0, 1); sz = (size / z * f) ** 2 / (rad * rad + rad * L); c = np.minimum(1.0, 1.5 * sz) * k; img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - c[..., None] * .8) + c[..., None] * (g[i] * GOLD + b).astype(np.float32)
        return img
