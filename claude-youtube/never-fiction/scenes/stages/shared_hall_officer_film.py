"""The film of scenes/stages/shared_hall_officer.py (0.04a): every picture from the first and the last one, on the real shapes."""
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
import cv2  # noqa: E402
import numba as nb  # noqa: E402
import numpy as np  # noqa: E402

import drive_night_move as mv  # noqa: E402
import shared_hall_officer as so  # noqa: E402

W, H, FPS = 1920, 1080, 24


def frame_of(c):
    """Camera -> (place, right / up / forward, focal length and shift in picture widths)."""
    a, e = math.radians(c["az"]), math.radians(c["el"])
    f = np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
    r = np.array([math.cos(a), -math.sin(a), 0.0])
    return np.array(c["loc"], float), np.stack([r, np.cross(r, f), f]), c["lens"] / 36.0, c["shift"]


def between(u):
    a, b = so.CAMS
    return {k: (tuple(np.array(a[k]) * (1 - u) + np.array(b[k]) * u) if k == "loc" else a[k] * (1 - u) + b[k] * u) for k in a}


def seen(P, cam, w, h):
    at, R, s, sh = frame_of(cam)
    q = (P - at.astype(np.float32)) @ R.T.astype(np.float32)
    z = np.maximum(q[:, 2], 1e-3)
    return np.stack([w / 2 + s * w * q[:, 0] / z, h / 2 - s * w * q[:, 1] / z + sh * w, q[:, 2]], 1).astype(np.float32)


@nb.njit(parallel=True, cache=True, fastmath=True)
def draw(P, T, w, h, bands):
    """Nearest triangle and its weights (true in space) for every pixel. P: x, y, depth."""
    Z, K = np.full((h, w), 1e9, np.float32), np.full((h, w), -1, np.int32)
    A, B = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for band in nb.prange(bands):
        lo, hi = band * h // bands, (band + 1) * h // bands - 1
        for n in range(len(T)):
            i, j, k = T[n, 0], T[n, 1], T[n, 2]
            z0, z1, z2 = P[i, 2], P[j, 2], P[k, 2]
            if z0 < 0.05 or z1 < 0.05 or z2 < 0.05:
                continue
            ay, by, cy = P[i, 1], P[j, 1], P[k, 1]
            y0, y1 = max(int(math.ceil(min(ay, by, cy) - 0.5)), lo), min(int(math.floor(max(ay, by, cy) - 0.5)), hi)
            if y1 < y0:
                continue
            ax, bx, cx = P[i, 0], P[j, 0], P[k, 0]
            x0, x1 = max(int(math.ceil(min(ax, bx, cx) - 0.5)), 0), min(int(math.floor(max(ax, bx, cx) - 0.5)), w - 1)
            if x1 < x0:
                continue
            d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            if abs(d) < 1e-9:
                continue
            for y in range(y0, y1 + 1):
                py = y + 0.5 - ay
                for x in range(x0, x1 + 1):
                    px = x + 0.5 - ax
                    u = (px * (cy - ay) - (cx - ax) * py) / d
                    v = ((bx - ax) * py - px * (by - ay)) / d
                    if u < -1e-5 or v < -1e-5 or u + v > 1.00001:
                        continue
                    z = 1 / ((1 - u - v) / z0 + u / z1 + v / z2)
                    if z < Z[y, x]:
                        Z[y, x], K[y, x], A[y, x], B[y, x] = z, n, u * z / z1, v * z / z2
    return Z, K, A, B


@nb.njit(parallel=True, cache=True, fastmath=True)
def look_up(K, A, B, T, Q, at, R, s, sh, w, h, hi, him, first, tol):
    """Where the points of a picture lie in a plate of w x h, and whether the plate sees them (hi: the farthest the plate's surface
    may be at each pixel; him: where he stands in it)."""
    hh, ww = K.shape
    X, Y, C = np.zeros((hh, ww), np.float32), np.zeros((hh, ww), np.float32), np.zeros((hh, ww), np.float32)
    for y in nb.prange(hh):
        for x in range(ww):
            n = K[y, x]
            if n < 0:
                X[y, x], Y[y, x], C[y, x] = (x + 0.5) * w / ww - 0.5, (y + 0.5) * h / hh - 0.5, 0.02
                continue
            a, b = A[y, x], B[y, x]
            i, j, k = T[n, 0], T[n, 1], T[n, 2]
            p0 = (1 - a - b) * Q[i, 0] + a * Q[j, 0] + b * Q[k, 0] - at[0]
            p1 = (1 - a - b) * Q[i, 1] + a * Q[j, 1] + b * Q[k, 1] - at[1]
            p2 = (1 - a - b) * Q[i, 2] + a * Q[j, 2] + b * Q[k, 2] - at[2]
            z = R[2, 0] * p0 + R[2, 1] * p1 + R[2, 2] * p2
            if z < 0.03:
                C[y, x] = 0.001
                continue
            fx = w / 2 + s * w * (R[0, 0] * p0 + R[0, 1] * p1 + R[0, 2] * p2) / z
            fy = h / 2 - s * w * (R[1, 0] * p0 + R[1, 1] * p1 + R[1, 2] * p2) / z + sh * w
            X[y, x], Y[y, x] = fx - 0.5, fy - 0.5
            ix, iy = int(fx), int(fy)
            if fx < 0 or fy < 0 or ix >= w or iy >= h:
                C[y, x] = 0.01 if -6 < fx < w + 6 and -6 < fy < h + 6 else 0.001
            elif z > hi[iy, ix] + tol or him[iy, ix] != (n >= first):
                C[y, x] = 0.002                                                                    # something else stands there
            else:
                C[y, x] = 1.0
    return X, Y, C


CONE = 1920 / 36.0 * (22 / 4.0) * 22 / (2923 - 22)                                            # the lens's softness: pixels of a 1920 picture x |z - 2.92| / z


LINE = np.s_[852:908, 904:1214]


@nb.njit(parallel=True, cache=True)
def borders(Z, him, scale, out, inn):
    """Where a nearer thing ends before a farther one, and the pixels beside that line which a print mixes from both (out: on the
    far thing, inn: on the near one, in pixels of a 1920 picture, more where the lens is soft). Only what moves against what lies behind
    it: him, and things far before others; a handle or a groove in the door stays as printed. Gives marks and the near thing's depth."""
    h, w = Z.shape
    J, Mk, N = np.zeros((h, w), np.uint8), np.zeros((h, w), np.uint8), np.zeros((h, w), np.float32)
    for band in nb.prange(8):
        for y in range(band * h // 8, (band + 1) * h // 8):
            for x in range(w):
                for dy, dx in ((0, 1), (1, 0)):
                    y1, x1, y0, x0, y2, x2 = y + dy, x + dx, max(y - dy, 0), max(x - dx, 0), min(y + 2 * dy, h - 1), min(x + 2 * dx, w - 1)
                    if y1 >= h or x1 >= w:
                        continue
                    a, b = Z[y, x], Z[y1, x1]
                    if abs(a - b) <= 0.022 + 3 * min(abs(a - Z[y0, x0]), abs(b - Z[y2, x2])):
                        continue
                    if not (him[y, x] or him[y1, x1]) and abs(a - b) < 0.4:
                        continue
                    J[y, x] = J[y1, x1] = 1
                    near, far = min(a, b), max(a, b)
                    c = CONE * abs(near - 2.923) / near / 2
                    ro, ri = (out + c) * scale, (inn + c) * scale
                    r = int(max(ro, ri))
                    for yy in range(max(y - r, 0), min(y + r + 1, h)):
                        for xx in range(max(x - r, 0), min(x + r + 1, w)):
                            d = (yy - y) ** 2 + (xx - x) ** 2
                            beyond = Z[yy, xx] > near + 0.4 * (far - near)
                            if d <= (ro * ro if beyond else ri * ri):
                                Mk[yy, xx] = 1
                                if N[yy, xx] == 0 or near < N[yy, xx]:
                                    N[yy, xx] = near
    return J, Mk, N


@nb.njit(parallel=True, cache=True)
def beside(want, good, Z, him, K, N, far):
    """For every wanted pixel the nearest good one of the same surface (own depth, him or the place, and for the place the same way
    it faces, N of triangle K): flat index, -1 if none."""
    h, w = Z.shape
    I = np.full((h, w), -1, np.int32)
    for y in nb.prange(h):
        for x in range(w):
            if not want[y, x]:
                continue
            best = 1e9
            for r in range(1, far + 1):
                if best < r * r:
                    break
                for k in range(-r, r + 1):
                    for yy, xx in ((y - r, x + k), (y + r, x + k), (y + k, x - r), (y + k, x + r)):
                        if 0 <= yy < h and 0 <= xx < w and good[yy, xx] and him[yy, xx] == him[y, x] and abs(Z[yy, xx] - Z[y, x]) < 0.05 * Z[y, x]:
                            d = (yy - y) ** 2 + (xx - x) ** 2 + (200 * (Z[yy, xx] - Z[y, x])) ** 2    # a groove is not the board beside it
                            if not him[y, x]:
                                a, b = K[y, x], K[yy, xx]
                                c = N[a, 0] * N[b, 0] + N[a, 1] * N[b, 1] + N[a, 2] * N[b, 2]
                                d += 400 * (1 - c)
                            if d < best:
                                best, I[y, x] = d, yy * w + xx
    return I


def taken(im, I):
    """The picture with its wanted pixels taken from beside."""
    at = np.flatnonzero(I.ravel() >= 0)
    out = im.reshape(-1, 3).copy()
    out[at] = out[I.ravel()[at]]
    return out.reshape(im.shape)


def halved(V, T, least=0.06):
    """Triangles that reach from before a camera to behind it are halved until only a few centimetres are lost beside the lens."""
    V, T = V.astype(np.float32), T.astype(np.int64)
    for _ in range(40):
        cut = np.zeros(len(T), bool)
        e = np.stack([np.linalg.norm(V[T[:, (i + 1) % 3]] - V[T[:, i]], axis=1) for i in range(3)], 1)
        for c in so.CAMS:
            at, R, _, _ = frame_of(c)
            z = ((V - at) @ R[2])[T]
            cut |= (z.min(1) < 0.08) & (z.max(1) > 0.05)
        cut &= e.max(1) > least
        if not cut.any():
            break
        t, k = T[cut], e[cut].argmax(1)
        r = np.arange(len(t))
        a, b, c = t[r, k], t[r, (k + 1) % 3], t[r, (k + 2) % 3]
        m = len(V) + r
        V = np.concatenate([V, (V[a] + V[b]) / 2])
        T = np.concatenate([T[~cut], np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return V.astype(np.float32), T


class Shot:
    def __init__(self, folder, fine=2):
        q = np.load(os.path.join(folder, "him_shape.npz"))
        self.MV, self.fine = q["MV"], fine
        self.V, near = halved(q["V"], q["T"])                                                       # walls and handrail run past the camera
        self.T = np.concatenate([near, q["MT"] + len(self.V)]).astype(np.int32)
        self.first = len(near)
        self.kind = np.concatenate([np.zeros(self.first, np.uint8), q["MK"]]) if "MK" in q else np.zeros(len(self.T), np.uint8)
        self.at = [np.concatenate([self.V, so.way(self.MV, **p)]) for p in so.POSES]
        self.cams = [frame_of(c) for c in so.CAMS]
        self.size = (W, H)
        a, b, c = (np.concatenate([self.V, self.MV])[self.T[:, i]] for i in range(3))
        self.N = np.cross(b - a, c - a).astype(np.float32)
        self.N /= np.maximum(np.linalg.norm(self.N, axis=1, keepdims=True), 1e-12)
        self.plate, self.silver = [], []
        for P, c in zip(self.at, so.CAMS):
            Z, K, _, _ = draw(seen(P, c, *self.size), self.T, *self.size, 8)
            him = K >= self.first
            self.silver.append(((self.kind[np.maximum(K, 0)] == 1) & (K >= 0)).astype(np.float32))
            J, Mk, _ = borders(Z, him, 1.0, 3.2, 2.6)
            Mk[:, :9] = 1                                                                           # a stick just outside the picture is soft into it
            E = np.pad(Z, 1, mode="edge")
            slope = np.minimum(abs(E[1:-1, 2:] - Z), abs(Z - E[1:-1, :-2])) + np.minimum(abs(E[2:, 1:-1] - Z), abs(Z - E[:-2, 1:-1]))
            round_ = cv2.dilate(Z, np.ones((3, 3), np.uint8))
            hi = np.maximum(Z + 1.5 * slope, np.where((round_ - Z < 0.4) & ~him, round_, 0))
            Mk[LINE], J[LINE], hi[LINE] = 0, 0, Z[LINE] + 0.25                                      # the light under the door glows into what is beside it: left as printed
            n = self.N[np.maximum(K, 0)]                                                            # near the lens a stick's top runs softly into the rail: no clean colour there
            fold = np.zeros(Z.shape, np.uint8)
            fold[:, 1:] |= (n[:, 1:] * n[:, :-1]).sum(-1) < 0.4
            fold[1:] |= (n[1:] * n[:-1]).sum(-1) < 0.4
            fold = cv2.dilate(fold * (Z < 1.7).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
            I = beside(Mk == 1, (Mk == 0) & (fold == 0), Z, him, K, self.N, 24)
            hi[:, :9][I[:, :9] < 0] = -1                                                            # nothing clean left at the picture's edge: not seen
            self.plate.append((I, cv2.dilate(J, np.ones((3, 3), np.uint8)), hi, him))

    def maps(self, u, **how):
        """For the picture at camera u (0..1) and this state of him: for each plate x, y and whether it sees; and where he is."""
        w, h = W * self.fine, H * self.fine
        P = np.concatenate([self.V, so.way(self.MV, **how)])
        Z, K, A, B = draw(seen(P, between(u), w, h), self.T, w, h, 8)
        M = [look_up(K, A, B, self.T, Q, c[0], c[1], c[2], c[3], *self.size, d[2], d[3], self.first, 0.03) for Q, c, d in zip(self.at, self.cams, self.plate)]
        self.Z, self.him, self.K = Z, K >= self.first, K
        _, self.soft, self.near = borders(Z, self.him, float(self.fine), 1.5, 1.5)
        return M, K

    def mixed(self, M, lin, s):
        """The two plates (linear, already W x H) laid on the shapes and mixed: s of the second. Each plate first gets clean edges
        (what a print mixes at an outline is taken from the same surface beside it); the outline itself is drawn anew here."""
        tot, den = None, None
        c0, c1 = M[0][2] > 0.5, M[1][2] > 0.5
        good, both = c0 | c1, c0 & c1
        for (X, Y, C), L, k, (I, J, _, _) in zip(M, lin, (1 - s, s), self.plate):
            L = taken(L, I)
            g = np.where(C > 0.5, k + 0.004, C * 1e-5).astype(np.float32)                           # what a plate does not see counts only where nobody sees it
            hard = cv2.remap(J, X, Y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)[..., None] > 0
            p = np.where(hard, cv2.remap(L, X, Y, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE), cv2.remap(L, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)) * g[..., None]
            tot, den = (p, g) if tot is None else (tot + p, den + g)
        q, f = (tot / den[..., None]).astype(np.float32), self.fine
        lost = np.where(c0 & ~c1, s, np.where(c1 & ~c0, 1 - s, 0.0))                                 # seen by one plate alone, in which his shadow lies elsewhere:
        lost = np.clip((lost - 0.08) / 0.4, 0, 1).astype(np.float32)                                # a narrow strip takes the light of what lies beside it
        I = beside(lost > 0, both, self.Z, self.him, self.K, self.N, 12 * f)
        at = np.flatnonzero(I.ravel() >= 0)
        of = I.ravel()[at]
        w = q.shape[1]
        far = np.hypot(at // w - of // w, at % w - of % w) / f
        g = (lost.ravel()[at] * np.clip((11 - far) / 5, 0, 1))[:, None]
        v = q.reshape(-1, 3)
        v[at] = v[at] * (1 - g) + v[of] * g
        q = taken(q, beside(~good, good, self.Z, self.him, self.K, self.N, 110))                                    # the lens: near things end softly, he almost sharply
        m = cv2.GaussianBlur(self.soft.astype(np.float32), (0, 0), 0.6 * f)
        n = np.where(self.near > 0, self.near, 2.5)
        k = np.clip((CONE * np.abs(n - 2.923) / n - 1.0) / 5.0, 0, 1).astype(np.float32)
        k = cv2.GaussianBlur(k * self.soft, (0, 0), 0.6 * f) / np.maximum(m, 1e-3)
        a, b = cv2.GaussianBlur(q, (0, 0), 0.55 * f), cv2.GaussianBlur(q, (0, 0), 1.75 * f)
        q += np.minimum(m, 1)[..., None] * (a + (b - a) * k[..., None] - q)
        return cv2.resize(q, (W, H), interpolation=cv2.INTER_AREA)


def acting(t, T):
    """What he does, seconds -> state: he stands, breathes, lets his weight go to the other foot, and looks a little more to the door."""
    e = lambda a, b: float(so.step(a, b, t))                                                       # noqa: E731
    s = e(1.35, 3.05) * 1.06 - 0.06 * e(2.95, 3.70)
    b = 0.5 - 0.5 * math.cos(2 * math.pi * (t + 0.9) / 3.9)
    return dict(s=s, breath=b ** 1.25, head=e(0.55, 1.50) * 0.55 + e(3.5, 4.6) * 0.45)


def grey(S, u, size=(960, 540), cam=None, **how):
    """The shapes alone, lit from the side: to see place and clothes without a render."""
    w, h = size
    P = np.concatenate([S.V, so.way(S.MV, **how)])
    Z, K, A, B = draw(seen(P, cam or between(u), w, h), S.T, w, h, 4)
    a, b, c = (P[S.T[np.maximum(K, 0), i]] for i in range(3))
    n = np.cross(b - a, c - a)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
    v = 0.25 + 0.75 * np.abs(n @ np.array([0.35, -0.75, 0.55]))
    im = v[..., None] * np.where((K >= S.first)[..., None], (1.0, 0.8, 0.5), (0.75, 0.8, 0.85))
    im = im * np.array(((1, 1, 1), (0.5, 1.1, 2.0), (0.3, 1.2, 0.5), (1, 0.75, 1.5)))[S.kind[np.maximum(K, 0)]]
    return (np.clip(im, 0, 1) * 255).astype(np.uint8)


def depth_of(S, png):
    """The depth beside the still, for the editor's camera: as scenes/stages/drive_night_depth.py writes it."""
    import json
    w, h = 3840, 2160
    Z = draw(seen(S.at[0], so.CAMS[0], w, h), S.T, w, h, 8)[0]
    np.savez_compressed(png.replace(".png", ".depth.npz"), w=np.where(Z < 1e8, 1 / np.maximum(Z, 1e-3), 0.05).astype(np.float16))
    p = png.replace(".png", ".depth.json")
    j = json.load(open(p))
    at, R, lens, shift = S.cams[0]
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R[0], R[1], -R[2], at
    for k, v in dict(lens=so.CAMS[0]["lens"], shift_y=shift, matrix=M.round(6).tolist(), focus=round(float((np.array((1.36, so.LONG, so.UP + 0.4)) - at) @ R[2]), 4)).items():
        q = next((n for n in j if n.startswith(k)), None)
        if q is None:
            raise KeyError(f"{k} in {sorted(j)}")
        j[q] = v
    json.dump(j, open(p, "w"), indent=1)


def main(a):
    o = lambda k, d: a[a.index(k) + 1] if k in a else d                                            # noqa: E731
    folder = a[1]
    S = Shot(folder, int(o("--fine", 2)))
    if a[0] == "grey":
        t = [grey(S, 0.0, **so.POSES[0]), grey(S, 1.0, **so.POSES[1])]
        cv2.imwrite(a[2], np.hstack(t)[..., ::-1])
        return
    T, out, amount = float(o("--seconds", 6.1)), os.path.abspath(a[2]), float(o("--amount", 0.5))
    mix = {**so.MIX, **{q.split(":")[0]: float(q.split(":")[1]) for q in o("--mix", "").split(",") if ":" in q}}
    F = [mv.Film([q for q in (os.path.join(folder, f"him_{k}{i}.npz") for k in ("base", "blue", "hand_base", "hand_blue", "head_base", "head_blue")) if os.path.exists(q)], mix) for i in (0, 1)]
    dull = float(o("--bands", 0.30))                                                                # the silver bands in the base light; the blue finds them as they are
    for f, k in zip(F, S.silver):
        f.frame(mv.sweep(0.0, T, 0.0))
        f.still *= 1 - (1 - dull) * cv2.resize(k, (f.w, f.h), interpolation=cv2.INTER_AREA)[..., None]
    sys.path.insert(0, os.path.join(HERE, "..", "..", "edit"))
    import moves
    n = int(round(T * FPS))
    U = np.zeros(n) if "--hold" in a else moves.curve(n)                                            # 2.28a: the opening's picture once more, the camera still
    big = lambda q: np.maximum(cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC), 0)            # noqa: E731
    enc = lambda x: (np.clip((np.log2(np.maximum(x, 2.0 ** mv.LO)) - mv.LO) / (mv.HI - mv.LO), 0, 1) * 65535 + 0.5).astype(np.uint16)      # noqa: E731

    torch = None
    if "--torch" in a:                                                                              # "gain[,file]": his torch is on
        g_, f_ = (o("--torch", "") + ",him_torch0.npz").split(",")[:2]
        torch = big(np.load(os.path.join(folder, f_))["torch"].astype(np.float32)) * float(g_) * np.float32((0.84, 0.95, 1.08))             # cold: nothing in this house is gold

    def picture(j, blue=True):
        t = j / FPS
        how = acting(t, T)
        if "--hold" in a:                                                                           # he only breathes
            how = dict(how, s=0.0, head=0.0)
        M, _ = S.maps(float(U[j]), **how)
        g = {k: (v if blue else 0.0) for k, v in mv.sweep(t, T, amount).items()}
        q = S.mixed(M, [big(f.frame(g)) for f in F], min(max(how["s"], 0.0), 1.0))
        return q if torch is None else q + torch
    lut = mv.cube(os.path.join(tempfile.mkdtemp(prefix="him_"), "a.cube"))
    vf = f"lut3d=file={lut}:interp=tetrahedral,unsharp=5:5:0.35:5:5:0"
    if "--still" in a or "--sheet" in a:
        def one(q, png, size=None, grade=True):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-i", "-", "-vf", vf + ("," + mv.grade() if grade else "") + (f",scale={size}:flags=area" if size else ""),
                            "-frames:v", "1", "-pix_fmt", "rgb24", png], input=enc(q).tobytes(), check=True)
        if "--still" in a:
            t, png = float(o("--still", 0)), a[a.index("--still") + 2]
            q = picture(int(round(t * FPS)), "--noblue" not in a)
            one(q, png.replace(".png", "_graded.png"))
            one(q, png, None, False)
            if "--depth" in a:
                depth_of(S, png)
            print("OFFICER still", png)
            return
        tmp, t = tempfile.mktemp(suffix=".png"), []
        for j in np.linspace(0, n - 1, 12).astype(int):
            one(picture(j), tmp, "640:360")
            t.append(cv2.imread(tmp))
            print(f"  {j / FPS:.2f} s mean {(t[-1] @ np.array((.0722, .7152, .2126))).mean():.1f}", flush=True)
        cv2.imwrite(o("--sheet", ""), np.vstack([np.hstack(t[k:k + 3]) for k in range(0, 12, 3)]))
        return
    if "--share" in a:                                                                              # "k/n": my share of the pictures, kept beside the others; who ends last prints them all
        i, m = (int(q) for q in o("--share", "").split("/"))
        keep = o("--keep", "")
        os.makedirs(keep, exist_ok=True)
        mine = os.path.join(keep, f"share{i}.u16")
        with open(mine + ".part", "wb") as fh:
            for j in range(n * i // m, n * (i + 1) // m):
                fh.write(enc(picture(j)).tobytes())
                if j % 12 == 0:
                    print(f"  picture {j}", flush=True)
        os.replace(mine + ".part", mine)
        P = [os.path.join(keep, f"share{q}.u16") for q in range(m)]
        if not all(os.path.exists(q) for q in P):
            print("OFFICER share", i, "done", flush=True)
            return
        try:
            os.mkdir(os.path.join(keep, "printing"))
        except FileExistsError:
            return

        def pictures():
            for q in P:
                x = np.memmap(q, np.uint16, "r").reshape(-1, H, W, 3)
                for y in x:
                    yield np.array(y)
        k = mv.roll(pictures(), (W, H), out, vf, FPS, (W, H))
        for q in P:
            os.remove(q)
        os.rmdir(os.path.join(keep, "printing"))
    else:
        k = mv.roll((enc(picture(j)) for j in range(n)), (W, H), out, vf, FPS, (W, H))
    print(f"OFFICER film {out}: {k} pictures", flush=True)
