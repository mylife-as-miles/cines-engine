"""Air that moves in a finished picture: falling snow, drifting dust, petals.

A shot asks for it in the cut: "air": {"kind": "snow", "many": 1.0, ...}. Every grain has a place in the room in front of the first
camera (metres), so it passes behind the porch post and in front of the wall (the picture's own depth map), slides past like
everything else when the camera moves (the same move as tools/dolly.py), is drawn as the short streak a film shutter makes of it and is
lit by the lamps that stand in the picture. Dust shows only where the air is lit: its light is the picture's own, spread wide.

    lay(frames, src, n)      wraps the raw RGB frames of a shot
"lamps": [{"xy": [x, y] of the frame 0..1, "z": metres, "rgb": [...], "gain": 1, "reach": metres}]
"""
import math, sys
from pathlib import Path
import cv2
import numpy as np
from numba import njit

FPS = 24
KINDS = {                                    # how many, size (m, radius), fall and spread of it (m/s), wind, wobble (m), colour of the ambient light, how solid
    "snow": dict(n=11500, r=(.0038, .0088), fall=(.75, 1.25), wind=(.22, .0), wob=(.03, .09), near=.55, far=24., rgb=(.60, .68, .98), solid=.92, lit=0.),
    "petals": dict(n=90, r=(.005, .010), fall=(.25, .55), wind=(.30, .0), wob=(.08, .20), near=1.2, far=14., rgb=(.95, .72, .80), solid=.85, lit=0.),
    "dust": dict(n=1500, r=(.0005, .0011), fall=(-.012, .030), wind=(.018, .0), wob=(.01, .05), near=.35, far=6., rgb=(1., .98, .94), solid=.55, lit=1.),
}


@njit(cache=True, fastmath=True)
def draw(img, a, b, r, soft, al, col):
    """Capsules from a to b (pixels), radius r with a soft edge, laid over img (float32, 0..1)."""
    h, w = img.shape[:2]
    for i in range(len(a)):
        if al[i] < .003: continue
        R = r[i] + soft[i]; ax, ay, bx, by = a[i, 0], a[i, 1], b[i, 0], b[i, 1]
        x0, x1 = max(0, int(min(ax, bx) - R - 1)), min(w - 1, int(max(ax, bx) + R + 1)); y0, y1 = max(0, int(min(ay, by) - R - 1)), min(h - 1, int(max(ay, by) + R + 1))
        dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy + 1e-6
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                t = ((x - ax) * dx + (y - ay) * dy) / L; t = 0. if t < 0. else 1. if t > 1. else t
                d = math.sqrt((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2)
                k = (R - d) / (2 * soft[i]); k = 0. if k < 0. else 1. if k > 1. else k
                k = k * k * (3 - 2 * k) * al[i]
                if k > 0:
                    for c in range(3): img[y, x, c] += (col[i, c] - img[y, x, c]) * k


class Air:
    def __init__(s, a, w, h, z=None, meta=None, pose=None, zoom=1.0, frames=48, seed=5):
        """z: the picture's depth (metres, any size), pose(u) -> R, T, lens factor and zoom: the shot's camera (dolly.Dolly), or none."""
        k = {**KINDS[a["kind"]], **{x: a[x] for x in a if x in ("r", "fall", "wind", "wob", "near", "far", "rgb", "solid", "lit")}}
        s.k, s.a, s.w, s.h, s.z, s.pose, s.zoom, s.n = k, a, w, h, z, pose, zoom, frames
        meta = meta or dict(lens_mm=35, sensor_mm=36); s.meta = meta; s.f = meta["lens_mm"] / meta["sensor_mm"] * w
        n = int(k["n"] * a.get("many", 1.0)); g = np.random.default_rng(a.get("seed", seed)); u = g.random(n)
        s.zz = np.sqrt(k["near"] ** 2 + u * (k["far"] ** 2 - k["near"] ** 2)) if a["kind"] != "dust" else k["near"] * (k["far"] / k["near"]) ** u
        s.R = g.uniform(*k["r"], n) * a.get("size", 1.0); s.fall = g.uniform(*k["fall"], n) * a.get("speed", 1.0)
        s.half = np.stack([s.zz * w / (2 * s.f), s.zz * h / (2 * s.f)], 1) * 1.3 + .2
        s.p0 = g.uniform(-1, 1, (n, 2)) * s.half; s.wob = g.uniform(*k["wob"], n); s.fr = g.uniform(.25, .8, n); s.ph = g.uniform(0, 6.283, (n, 2)); s.tone = g.uniform(.75, 1.1, n)
        s.vx = k["wind"][0] * a.get("wind_gain", 1.0) * g.uniform(.6, 1.4, n)
        s.lamps = []
        for l in a.get("lamps", []):
            x, y = (l["xy"][0] - .5) * w / s.f * l["z"], (l["xy"][1] - .5) * h / s.f * l["z"]
            s.lamps.append((np.array([x, y, l["z"]]), np.float32(l.get("rgb", [1., .74, .44])) * l.get("gain", 1.0), l.get("reach", 2.5)))

    def where(s, t):
        """Places at time t in front of the first camera."""
        q = 2 * s.half
        x = (s.p0[:, 0] + s.vx * t + s.wob * np.sin(6.283 * s.fr * t + s.ph[:, 0]) + s.half[:, 0]) % q[:, 0] - s.half[:, 0]
        y = (s.p0[:, 1] + s.fall * t + .4 * s.wob * np.sin(6.283 * s.fr * 1.3 * t + s.ph[:, 1]) + s.half[:, 1]) % q[:, 1] - s.half[:, 1]
        return np.stack([x, y, s.zz + .3 * s.wob * np.cos(6.283 * s.fr * t + s.ph[:, 0])], 1)

    def seen(s, P, u):
        """Pixels of the frame at u, and the distance from the camera there."""
        c = np.array([s.w, s.h]) / 2
        if s.pose is None: return P[:, :2] / P[:, 2:] * s.f * s.zoom + c, P[:, 2]
        R, T, l = s.pose(u); Q = (P - T) @ R.T
        return Q[:, :2] / np.maximum(Q[:, 2:], .05) * s.f * l * s.zoom + c, Q[:, 2]

    def lay(s, img, i):
        """img: float32 0..1 RGB of frame i; draws on it."""
        t, u, k = i / FPS + 20.0, i / max(1, s.n - 1), s.k
        P, P2 = s.where(t), s.where(t + .5 / FPS); a, d = s.seen(P, u); b, _ = s.seen(P2, min(1, u + .5 / max(1, s.n - 1)))
        ok = (d > .3) & (np.abs(b - a).max(1) < .2 * s.w) & (a[:, 0] > -60) & (a[:, 0] < s.w + 60) & (a[:, 1] > -60) & (a[:, 1] < s.h + 60)
        if s.z is not None:                                                                                  # behind something in the picture?
            x, y = P[:, 0] / P[:, 2] * s.f / s.w + .5, P[:, 1] / P[:, 2] * s.f / s.h + .5; H, W = s.z.shape
            zz = s.z[(y * H).astype(int).clip(0, H - 1), (x * W).astype(int).clip(0, W - 1)]; ok &= ~((x > 0) & (x < 1) & (y > 0) & (y < 1) & (zz > 0) & (zz < P[:, 2] * .985))
        r = s.R / d * s.f * s.zoom; m = s.meta; fl = m["lens_mm"] / 1000
        zf = m.get("focus_m"); fs = m.get("fstop")
        if m.get("blur") and zf and fs: c = fl * fl / fs / max(zf - fl, 1e-3) / (m["sensor_mm"] / 1000) * s.w / 2 * np.abs(1 - zf / d)
        else: c = 1.1 * np.maximum(0, 1.6 / d - .4)                                                          # even a deep lens is soft right in front of it
        c = np.minimum(c, 26); rr = np.sqrt(np.maximum(r, .62) ** 2 + c ** 2)
        al = k["solid"] * np.minimum(1, r / .62) ** 1.6 * (np.maximum(r, .62) / rr) ** 1.4 * s.a.get("gain", 1.0)
        al = al / (1 + .35 * np.hypot(*(b - a).T) / (2 * rr))                                                # a streak spreads the grain's light over its length
        col = np.repeat(np.float32(k["rgb"])[None] * s.a.get("ambient", .8), len(P), 0)
        for q, rgb, reach in s.lamps: col = col + rgb[None] / (1 + ((P - q) ** 2).sum(1)[:, None] / reach ** 2)
        if k["lit"]:                                                                                         # dust: as bright as the air behind it, nothing where it is dark
            sm = cv2.GaussianBlur(cv2.resize(img, (s.w // 8, s.h // 8), interpolation=cv2.INTER_AREA), (0, 0), 7); H, W = sm.shape[:2]
            v = sm[(a[:, 1] / 8).astype(int).clip(0, H - 1), (a[:, 0] / 8).astype(int).clip(0, W - 1)]; L = v.max(1)
            al = al * np.clip((L - .16) / .30, 0, 1) ** 1.2; col = np.clip(v * 1.35 + .16, 0, 1) * np.float32(k["rgb"])[None]
        col = np.clip(col * s.tone[:, None], 0, 1).astype(np.float32); o = np.argsort(-d[ok])
        draw(img, a[ok][o].astype(np.float32), b[ok][o].astype(np.float32), rr[ok][o].astype(np.float32) * .55, rr[ok][o].astype(np.float32) * .55 + .25, al[ok][o].astype(np.float32), col[ok][o])
        return img


def camera(src, z, meta):
    """The shot's own camera from tools/dolly.py without building its surfaces."""
    import dolly
    d = dolly.Dolly.__new__(dolly.Dolly); mv, SS = src["cam"], dolly.SS; d.h, d.w = z.shape[0] // SS, z.shape[1] // SS; d.f = meta["lens_mm"] / meta["sensor_mm"] * d.w * SS; d.move = mv
    W = dolly.inv(z)
    if mv.get("wall"): W = np.maximum(W, np.float32(1 / mv["wall"]))
    if mv.get("mirror"): W = np.minimum(W, np.float32(1 / mv["mirror"]))
    hx, hy = mv.get("hold", [.5, .5]); yy, xx = int(np.clip(hy, 0, 1) * (z.shape[0] - 1)), int(np.clip(hx, 0, 1) * (z.shape[1] - 1))
    d.zp = float(mv.get("depth") or 1 / np.median(W[max(0, yy - 8):yy + 9, max(0, xx - 8):xx + 9]))
    d.pivot = np.array([(xx + .5 - d.w * SS / 2) / d.f, (yy + .5 - d.h * SS / 2) / d.f, 1.]) * d.zp
    return d.pose, d.cover(W) if mv.get("frame") is None else 1 + mv["frame"] / 100


def frames(src, n, raw, w, h, root):
    """Wrap a shot's raw RGB frames (bytes, w x h)."""
    a, z, meta, pose, zoom = src["air"], None, None, None, 1.0
    f = src.get("depth") or a.get("depth")
    if f and (root / f).exists():
        sys.path.insert(0, str(root / "tools")); import dolly
        p = root / f; z, meta = dolly.load(p.parent, p.name.removesuffix(".depth.json"))
        if "cam" in src: pose, zoom = camera(src, z, meta)
        z = z[::2, ::2]
    air = Air(a, w, h, z, meta, pose, zoom, n)
    for i, b in enumerate(raw):
        img = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32) / 255
        yield (air.lay(img, i) * 255 + .5).clip(0, 255).astype(np.uint8).tobytes()
