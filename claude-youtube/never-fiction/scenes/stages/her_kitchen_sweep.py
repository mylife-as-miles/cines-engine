"""her_kitchen_sweep: a car goes by outside. Its two lamps carry the window's shape over wall and ceiling, past everything that hangs and stands in
the kitchen, and are gone. Worked out at the desk from one render (numpy and numba, no Blender): the render keeps, beside its light layers, how far
everything is, which way it faces, its own colour, and the triangles that can throw a shadow (<picture>.sweep.npz, romania_table_layers.clean_passes
and .shapes).

    <gfx python> -I her_kitchen_sweep.py <x.sweep.npz> <out.png> <seconds,...>          the passing light alone, to look at

In a film: romania_table_layers.py <x.layers.npz> <out.mp4> ... car=0.4 [car_for=3.4] [car_gain=0.5]: the car comes 0.4 s after the start.
"""
import json
import math
import os
import sys

import numba as nb
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import romania_table_alive as live  # noqa: E402

cv2 = live.cv2
WIN = dict(x0=-0.40, x1=0.74, z0=1.08, z1=2.05, y=1.45)            # her_kitchen_room.WIN and the inner face of its wall
COLOUR = np.array((1.0, 0.88, 0.70))
MAP = (900, 766)                                                   # the window as the lamp sees it, in cells


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lamps(q):
    """The two lamps of a car at the share q of its way past the house (0..1): [(where, how strong)]. The same way as her_kitchen_room.headlights."""
    out = []
    for dx in (-0.62, 0.62):
        at = np.array((6.8 - 12.6 * q + dx, WIN["y"] + 3.1 + 1.6 * (2 * q - 1) ** 2, 0.40))
        out.append((at, 1500.0 * smooth(q / 0.16) * smooth((1 - q) / 0.16)))
    return out


@nb.njit(cache=False, fastmath=True)
def _map(T, L, yw, x0, z0, dx, dz, W, H, far):
    """First thing the lamp meets on its way through each cell of the window: 1 / distance along -y, and which triangle."""
    Z = np.zeros((H, W), np.float32)
    N = np.full((H, W), -1, np.int32)
    dw = L[1] - yw
    for t in range(T.shape[0]):
        d0, d1, d2 = L[1] - T[t, 0, 1], L[1] - T[t, 1, 1], L[1] - T[t, 2, 1]
        if d0 < 0.05 or d1 < 0.05 or d2 < 0.05:
            continue
        ax, ay = (L[0] + (T[t, 0, 0] - L[0]) * dw / d0 - x0) / dx, (L[2] + (T[t, 0, 2] - L[2]) * dw / d0 - z0) / dz
        bx, by = (L[0] + (T[t, 1, 0] - L[0]) * dw / d1 - x0) / dx, (L[2] + (T[t, 1, 2] - L[2]) * dw / d1 - z0) / dz
        cx, cy = (L[0] + (T[t, 2, 0] - L[0]) * dw / d2 - x0) / dx, (L[2] + (T[t, 2, 2] - L[2]) * dw / d2 - z0) / dz
        a, b = max(0, int(math.floor(min(ax, bx, cx)))), min(W - 1, int(math.ceil(max(ax, bx, cx))))
        c, e = max(0, int(math.floor(min(ay, by, cy)))), min(H - 1, int(math.ceil(max(ay, by, cy))))
        if a > b or c > e:
            continue
        D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(D) < 1e-9:
            continue
        i0, i1, i2 = 1 / d0, 1 / d1, 1 / d2
        for j in range(c, e + 1):
            for i in range(a, b + 1):
                px, py = i + 0.5, j + 0.5
                u = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / D
                v = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / D
                if u < 0 or v < 0 or u + v > 1:
                    continue
                w = i0 + u * (i1 - i0) + v * (i2 - i0)
                if w > Z[j, i]:
                    Z[j, i] = w
                    N[j, i] = t
    return Z, N


@nb.njit(parallel=True, cache=False, fastmath=True)
def _direct(P, n, L, Z, T_, yw, x0, z0, dx, dz, power, taps):
    """What the lamp gives to every point of the picture: (h, w). Soft edges from the size of the lamp."""
    h, w, _ = P.shape
    H, W = Z.shape
    out = np.zeros((h, w), np.float32)
    K = taps.shape[0]
    for j in nb.prange(h):
        for i in range(w):
            vx, vy, vz = L[0] - P[j, i, 0], L[1] - P[j, i, 1], L[2] - P[j, i, 2]
            if vy < 0.06 or P[j, i, 1] > yw + 0.16:
                continue
            r2 = vx * vx + vy * vy + vz * vz
            r = math.sqrt(r2)
            c = (n[j, i, 0] * vx + n[j, i, 1] * vy + n[j, i, 2] * vz) / r
            if c <= 0:
                continue
            s = (L[1] - yw) / vy
            u, v = (L[0] - vx * s - x0) / dx, (L[2] - vz * s - z0) / dz
            if not (-40 <= u <= W + 40 and -40 <= v <= H + 40):
                continue
            g = (vy - (L[1] - yw)) / vy                            # how far a shift of the lamp moves its ray at the window
            e = 0.0
            an = 6.2831853 * ((i * 0.75487766 + j * 0.56984029) % 1.0)        # every point looks at the lamp from its own set of places: no steps in a soft edge
            ca, sa = math.cos(an), math.sin(an)
            for q in range(K):
                a, b = int(u + (ca * taps[q, 0] - sa * taps[q, 1]) * g / dx), int(v + (sa * taps[q, 0] + ca * taps[q, 1]) * g / dz)
                if 0 <= a < W and 0 <= b < H and 1.0 / Z[b, a] >= vy - 0.02 - 0.012 * min(vy, vy - (L[1] - yw) + 3.0) * (1 - c):
                    e += T_[b, a]
            out[j, i] = power / (4 * math.pi * r2) * c * e / K
    return out


@nb.njit(parallel=True, cache=False, fastmath=True)
def _bounce(P, n, Q, m, F):
    """Light that comes back off what the lamp has hit: small lamps at Q facing m, each with the light F (rgb)."""
    h, w, _ = P.shape
    out = np.zeros((h, w, 3), np.float32)
    for j in nb.prange(h):
        for i in range(w):
            for q in range(Q.shape[0]):
                dx, dy, dz = Q[q, 0] - P[j, i, 0], Q[q, 1] - P[j, i, 1], Q[q, 2] - P[j, i, 2]
                r2 = dx * dx + dy * dy + dz * dz
                a = n[j, i, 0] * dx + n[j, i, 1] * dy + n[j, i, 2] * dz
                b = -(m[q, 0] * dx + m[q, 1] * dy + m[q, 2] * dz)
                if a > 0 and b > 0:
                    k = a * b / (math.pi * r2 * (r2 + 0.03))
                    for c in range(3):
                        out[j, i, c] += k * F[q, c]
    return out


class Sweep:
    def __init__(self, path, size=None):
        with np.load(path) as z:
            self.meta = json.loads(str(z["meta"]))
            self.T = z["shapes"].astype(np.float64)
            dep, nor, alb = z["s_depth"][..., 0].astype(np.float32), z["s_normal"].astype(np.float32), z["s_albedo"].astype(np.float32)
        cam = dict(self.meta["cam"])
        win = self.win = dict(WIN, **(self.meta.get("window") or {}))
        h, w = dep.shape
        if size and size[0] != w:
            dep = cv2.resize(np.minimum(dep, 400.0), tuple(size), interpolation=cv2.INTER_NEAREST)
            nor, alb = (cv2.resize(a, tuple(size), interpolation=cv2.INTER_LINEAR) for a in (nor, alb))
            cam["f"] *= size[0] / w
            cam["res"] = list(size)
            h, w = dep.shape
        self.cam = cam
        X, Y = np.meshgrid((np.arange(w) + 0.5 - w / 2) / cam["f"], (h / 2 - np.arange(h) - 0.5) / cam["f"])
        ray = np.array(cam["fwd"]) + X[..., None] * np.array(cam["right"]) + Y[..., None] * np.array(cam["up"])
        self.P = (np.array(cam["loc"]) + ray * dep[..., None]).astype(np.float32)
        nor = nor / np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6)
        self.n = np.where(((nor * ray).sum(2) > 0)[..., None], -nor, nor).astype(np.float32)
        self.a, self.dep = np.clip(alb, 0, 0.95), dep
        if win.get("behind"):                                      # the window is at our back: the whole room is turned round, left stays left
            win["y"] = -win["y"]
            self.P[..., 1] *= -1
            self.n[..., 1] *= -1
            self.T[..., 1] *= -1
            self.T = self.T[(self.T[..., 1].max(1) < win["y"] - 0.02) | (np.ptp(self.T[..., 1], axis=1) > 0.3)]      # not its own wall
            self.a = np.where(self.P[..., 1:2] < -win["last"], 0, self.a).astype(np.float32)       # nor what lies past the other window
        W, H = MAP
        self.x0, self.z0 = win["x0"] - 0.01, win["z0"] - 0.01
        self.dx, self.dz = (win["x1"] - win["x0"] + 0.02) / W, (win["z1"] - win["z0"] + 0.02) / H
        v = (np.arange(H) + 0.5)[:, None] / H
        u = (np.arange(W) + 0.5)[None] / W
        mist = live.fractal(u * 7 + 0 * v, v * 5 + 0 * u, 77, 4, 0.55)
        self.clear = (0.80 - 0.42 * np.clip((0.40 + 0.25 * mist - v) / 0.30, 0, 1)).astype(np.float32)     # two panes, and the breath of a warm kitchen on them
        if win.get("bars"):                                        # a clear sash window: its frame and bars
            n, m = win["bars"]
            X, Y = (u[0] * W * self.dx)[None], (v[:, 0] * H * self.dz)[:, None]
            a, b = W * self.dx, H * self.dz
            d = np.minimum(np.min([np.abs(X - a * i / n) - (0.045 if i in (0, n) else 0.011) for i in range(n + 1)], 0), np.min([np.abs(Y - b * i / m) - (0.050 if i in (0, m) else 0.022) for i in range(m + 1)], 0))
            self.clear = (0.85 * np.clip(d / 0.002, 0, 1)).astype(np.float32)
        k = np.arange(24)
        r, a = 0.055 * np.sqrt((k + 0.5) / 24), k * 2.39996
        self.taps = np.stack([r * np.cos(a), r * np.sin(a)], 1).astype(np.float32)
        E = np.cross(self.T[:, 1] - self.T[:, 0], self.T[:, 2] - self.T[:, 0])
        self.tn = E / np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-12)
        self.small = (cv2.resize(self.P, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST), cv2.resize(self.n, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST))

    def at(self, q, ways=lamps, colour=COLOUR):
        """The car's light in the picture (h, w, 3), scene linear, at the share q of its way. `ways`: another light than a car's, as `lamps`."""
        h, w = self.dep.shape
        yw = self.win["y"]
        if q <= 0.0 or q >= 1.0:
            return None
        E = np.zeros((h, w), np.float32)
        vq, vn, vf = [], [], []
        W, H = MAP
        for L, power in ways(q):
            if power < 1:
                continue
            L = L.astype(np.float64)
            Z, N = _map(self.T, L, yw, self.x0, self.z0, self.dx, self.dz, W, H, 30.0)
            Z = np.maximum(Z, 1 / 60.0)
            E += _direct(self.P, self.n, L, Z, self.clear, yw, self.x0, self.z0, self.dx, self.dz, power, self.taps)
            s = 45                                                 # what comes back: one small lamp for every patch of the window
            for j in range(s // 2, H, s):
                for i in range(s // 2, W, s):
                    t = N[j, i]
                    d = 1 / Z[j, i]
                    if t < 0 or L[1] - d > yw - 0.05:
                        continue
                    pw = np.array((self.x0 + (i + 0.5) * self.dx, yw, self.z0 + (j + 0.5) * self.dz))
                    ray = (pw - L) / (L[1] - yw)
                    hit = L + ray * d
                    n = self.tn[t] if self.tn[t] @ ray < 0 else -self.tn[t]
                    o = s * s * self.dx * self.dz / (L[1] - yw) ** 2 / np.linalg.norm(ray) ** 3       # the solid angle of the patch
                    vq.append(hit + n * 0.01)
                    vn.append(n)
                    vf.append(power / (4 * math.pi) * o * self.clear[j, i] * colour * np.array((0.58, 0.47, 0.30)))
        E = cv2.GaussianBlur(E, (0, 0), 0.0009 * w)
        out = E[..., None] * colour.astype(np.float32)
        if vq:
            b = _bounce(self.small[0], self.small[1], np.array(vq, np.float32), np.array(vn, np.float32), np.array(vf, np.float32))
            out = out + cv2.resize(cv2.GaussianBlur(b, (0, 0), 1.2), (w, h), interpolation=cv2.INTER_LINEAR)
        out = (out * self.a / math.pi).astype(np.float32)
        return self.lens(out)

    def lens(self, a):
        """Out of focus where the lens is: three depths of blur laid over each other."""
        c = live.coc(self.cam, np.maximum(self.dep, 0.05))
        top = float(np.percentile(c, 99))
        if top < 0.8:
            return a
        out, steps = a, [s for s in (top * 0.33, top * 0.66, top) if s > 0.8]
        was = 0.0
        for s in steps:
            b = live.disc_blur(a, s)
            k = np.clip((c - was) / (s - was), 0, 1)[..., None].astype(np.float32)
            out = out * (1 - k) + b * k
            was = s
        return out


def far_car(q):
    """A car that comes up a street from far away, seen from one floor up (friend_room, turned round): its lamps climb the wall and cross the ceiling."""
    out = []
    for dx in (-0.66, 0.66):
        far = 46.0 - 33.0 * q ** 0.8
        at = np.array((9.5 - 14.5 * q ** 1.15 + dx, 2.30 + far, -2.45))
        out.append((at, 32.0 * 4 * math.pi * far ** 1.55 * smooth(q / 0.14) * smooth((1 - q) / 0.14)))
    return out


def sun(q):
    """The low sun of a short November day in the kitchen window, twelve metres away for the numbers' sake: it goes to the right and sinks,
    so its patch climbs from the floor over the table to the wall."""
    az, el = math.radians(20.0 + 33.0 * q), math.radians(25.0 - 14.5 * q ** 1.3)
    c = np.array((0.17, WIN["y"], 1.55))
    d = np.array((math.sin(az), math.cos(az), math.tan(el)))
    return [(c + d / np.linalg.norm(d) * 12.0, 4 * math.pi * 144.0 * smooth(q / 0.06) * smooth((1 - q) / 0.25))]


WAYS = {"": lamps, "far_car": far_car, "sun": sun}


def passing(path, begins, lasts, much=1.0, way="", size=None, colour=COLOUR):
    """f(seconds since the start of the shot) -> the passing light in the picture or None; f.depth: how far everything in it is."""
    S = Sweep(path, size)

    def f(s):
        a = S.at((s - begins) / lasts, WAYS[way], np.asarray(colour(s) if callable(colour) else colour, float))
        return None if a is None else a * np.float32(much)
    f.depth = np.where(S.dep < 1e4, S.dep, 0)
    return f


if __name__ == "__main__":
    import romania_table_layers as lay
    src, dst, ts = sys.argv[1:4]
    S = Sweep(src)
    P = []
    import time
    for t in ts.split(","):
        t0 = time.time()
        a = S.at(float(t))
        print("share", t, "mean", 0 if a is None else float(a.mean()), f"{time.time() - t0:.2f} s", flush=True)
        P.append(lay.picture(np.zeros(S.P.shape, np.float32) + (0 if a is None else a) + 0.004, 0.0))
    lay.write(np.vstack(P) if len(P) < 3 else np.vstack([np.hstack(P[i:i + 2]) for i in range(0, len(P) - 1, 2)]), dst)
