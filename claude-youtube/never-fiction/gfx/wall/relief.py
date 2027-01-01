"""Words as part of a surface: a wall's plaster or snow, kept as a field of heights and lit by lights that move.

Nothing is painted on and nothing floats: the letters have the same paint (or the same snow) as everything round them, so only
light can show them. Light falls on every cell of the field with its own shadow (rays walked over the heights), once for each
fixed light; a frame is the sum of those light pictures with the colours the lights have at that moment, seen through a real
camera with a real lens. Lengths in metres; the field's x goes right, y goes up, heights come towards the viewer.
"""
import sys
from pathlib import Path
import cv2
import numba as nb
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "table"))
from prints import font, mask, fbm  # noqa: E402,F401


def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > .3 else a
def smooth(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)


def words(lines, size, lead, cell, shape, at=(0.0, 0.0), name="serif", wght=560, track=.06, align="left", up=2):
    """Coverage 0..1 of lines of type on the field. size = the capitals' height and lead = line distance (m); `at` = where the block's
    left (or middle) and its vertical middle lie."""
    h, w = shape; f = font(name, 1000, wght); cap = f.getMetrics().fCapHeight or 660; f.setSize(1000 * size / cap / cell * up); tr = track * f.getSize()
    def wide(s): return sum(f.measureText(c) + tr for c in s) - tr
    y0 = h / 2 * up - at[1] / cell * up - ((len(lines) - 1) * lead - size) / cell * up / 2
    def d(c, p):
        for i, s in enumerate(lines):
            x = w / 2 * up + at[0] / cell * up - (wide(s) / 2 if align == "mid" else 0)
            for a, b in zip(s, s[1:] + " "):
                c.drawString(a, x, y0 + i * lead / cell * up, f, p); x += f.measureText(a + b) - f.measureText(b) + tr
    return cv2.resize(mask(w * up, h * up, d), (w, h), interpolation=cv2.INTER_AREA)


def raised(m, cell, depth, round_, foot):
    """Turn coverage into height: a flat top with rounded shoulders, and paint gathered in the corner where the letter meets the wall."""
    ins = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) * cell; outs = cv2.distanceTransform((m <= .5).astype(np.uint8), cv2.DIST_L2, 5) * cell
    u = np.clip(ins / round_, 0, 1); k = np.sqrt(np.maximum(1 - (1 - u) ** 2, 0)) * depth
    return np.maximum(blur(k, .8), depth * .30 * np.exp(-outs / foot) * (m <= .5)).astype(np.float32)


@nb.njit(parallel=True, fastmath=True, cache=True)
def light(H, cell, P, W, far, slack):
    """What each light sample P (x, y, z; the field's middle is the origin) gives to every cell, with shadows: irradiance, float32."""
    h, w = H.shape; E = np.zeros((h, w), np.float32); top = H.max()
    for i in nb.prange(1, h - 1):
        y = (h / 2 - i - .5) * cell
        for j in range(1, w - 1):
            x = (j + .5 - w / 2) * cell; z = H[i, j]
            gx = (H[i, j + 1] - H[i, j - 1]) / (2 * cell); gy = (H[i - 1, j] - H[i + 1, j]) / (2 * cell); gl = 1 / np.sqrt(1 + gx * gx + gy * gy); e = 0.0
            for k in range(P.shape[0]):
                lx, ly, lz = P[k, 0] - x, P[k, 1] - y, P[k, 2] - z; r2 = lx * lx + ly * ly + lz * lz; r = np.sqrt(r2)
                c = (lz - gx * lx - gy * ly) * gl / r
                if c <= 0: continue
                fl = np.sqrt(lx * lx + ly * ly); ux, uy = lx / fl, -ly / fl; rise = lz / fl * cell; v = 1.0; s = 1.0; n = 0
                while n < 400:
                    zr = z + rise * s
                    if zr > top or s * cell > far: break
                    a, b = j + ux * s, i + uy * s
                    if a < 1 or b < 1 or a > w - 2 or b > h - 2: break
                    ja, ib = int(a), int(b); fa, fb = a - ja, b - ib
                    q = (H[ib, ja] * (1 - fa) + H[ib, ja + 1] * fa) * (1 - fb) + (H[ib + 1, ja] * (1 - fa) + H[ib + 1, ja + 1] * fa) * fb
                    g = 1 - (q - zr) / slack
                    if g < v:
                        v = g
                        if v <= 0: v = 0.0; break
                    s += 1.0 + s * .012; n += 1
                e += W[k] * c * v / r2
            E[i, j] = e
    return E


@nb.njit(parallel=True, fastmath=True, cache=True)
def see(L, H, cell, eye, R, U, F, lens, w, h, n, ap, dist, seed, walk):
    """The field's light L seen by a camera: n lens points per pixel (ap = the opening's radius, dist = the plane in focus), rays
    walked down onto the heights when the view is slanting (walk > 0)."""
    out = np.zeros((h, w, 3), np.float32); hh, hw = H.shape; top = H.max(); asp = w / h
    for i in nb.prange(h):
        rs = np.uint64(seed * 9781 + i * 6271 + 1) * np.uint64(0x9E3779B97F4A7C15)
        for j in range(w):
            c0 = c1 = c2 = 0.0
            for k in range(n):
                rs ^= rs << np.uint64(13); rs ^= rs >> np.uint64(7); rs ^= rs << np.uint64(17); u1 = float(rs & np.uint64(0xFFFFFF)) / 16777216.0
                u2 = float((rs >> np.uint64(24)) & np.uint64(0xFFFFFF)) / 16777216.0
                sx, sy = ((k % 4) + u1) / 4, (((k // 4) % max(1, (n + 3) // 4)) + u2) / max(1, (n + 3) // 4)
                px, py = ((j + sx) / w * 2 - 1) * asp / lens, (1 - (i + sy) / h * 2) / lens
                rr, th = ap * np.sqrt((k + u2) / n), 2.399963 * k + 6.2831853 * u1; ax, ay = rr * np.cos(th), rr * np.sin(th)
                ox, oy, oz = eye[0] + R[0] * ax + U[0] * ay, eye[1] + R[1] * ax + U[1] * ay, eye[2] + R[2] * ax + U[2] * ay
                dx, dy, dz = F[0] + R[0] * px + U[0] * py, F[1] + R[1] * px + U[1] * py, F[2] + R[2] * px + U[2] * py
                dx, dy, dz = eye[0] + dx * dist - ox, eye[1] + dy * dist - oy, eye[2] + dz * dist - oz
                if dz >= -1e-6: continue
                t = (top - oz) / dz; x, y = ox + dx * t, oy + dy * t; a, b = x / cell + hw / 2 - .5, hh / 2 - y / cell - .5
                if walk > 0:
                    fl = np.sqrt(dx * dx + dy * dy) + 1e-9; st = walk; gx, gy = dx / fl * st, -dy / fl * st; drop = dz / fl * cell * st; z = top; m = 0; pq = 0.0
                    while m < 600:
                        if a < 0 or b < 0 or a > hw - 2 or b > hh - 2: break
                        ja, ib = int(a), int(b); fa, fb = a - ja, b - ib
                        q = (H[ib, ja] * (1 - fa) + H[ib, ja + 1] * fa) * (1 - fb) + (H[ib + 1, ja] * (1 - fa) + H[ib + 1, ja + 1] * fa) * fb
                        if q >= z:
                            e = (q - z) / max(1e-9, (q - z) + (z - drop - pq)) if m else 0.0
                            a -= gx * e; b -= gy * e; break
                        pq = q; a += gx; b += gy; z += drop; m += 1
                if a < 0 or b < 0 or a > hw - 2 or b > hh - 2: continue
                ja, ib = int(a), int(b); fa, fb = a - ja, b - ib; p, q, r, s = (1 - fa) * (1 - fb), fa * (1 - fb), (1 - fa) * fb, fa * fb
                c0 += L[ib, ja, 0] * p + L[ib, ja + 1, 0] * q + L[ib + 1, ja, 0] * r + L[ib + 1, ja + 1, 0] * s
                c1 += L[ib, ja, 1] * p + L[ib, ja + 1, 1] * q + L[ib + 1, ja, 1] * r + L[ib + 1, ja + 1, 1] * s
                c2 += L[ib, ja, 2] * p + L[ib, ja + 1, 2] * q + L[ib + 1, ja, 2] * r + L[ib + 1, ja + 1, 2] * s
            out[i, j, 0], out[i, j, 1], out[i, j, 2] = c0 / n, c1 / n, c2 / n
    return out


class Cam:
    def __init__(s, eye, at, mm, roll=0.0, up=(0, 1, 0)):
        s.eye = np.array(eye, float); f = np.array(at, float) - s.eye; s.dist = float(np.linalg.norm(f)); s.f = f / s.dist
        r = np.cross(s.f, np.array(up, float)); r /= np.linalg.norm(r); u = np.cross(r, s.f); a = np.radians(roll); s.r, s.u = r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a)
        s.lens = mm / 36.0 * 2 * 16 / 9                                       # of the frame's half height, 36 mm wide film

    def view(s, L, H, cell, w, h, n=8, fstop=5.6, mm=50, focus=None, seed=1, walk=0.0):
        return see(L, H, cell, s.eye, s.r, s.u, s.f, s.lens, w, h, n, mm / 2000 / fstop, focus or s.dist, seed, walk)


def patch(x0, x1, y0, y1, z0, z1, nx, ny):
    """Sample points spread over a flat light (corner to corner)."""
    a, b = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(ny) + .5) / ny)
    return np.stack([x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z0 + (z1 - z0) * a], -1).reshape(-1, 3).astype(np.float64)


def sun(to, n=10, size=.006):
    """A far light as n samples over its disc: light(...) then gives cosine x shadow, without falling off."""
    d = np.array(to, float); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1.0)); a /= np.linalg.norm(a); b = np.cross(d, a); k = np.arange(n)
    r, t = size * np.sqrt((k + .5) / n), k * 2.399963; q = d[None] + a[None] * (r * np.cos(t))[:, None] + b[None] * (r * np.sin(t))[:, None]
    return q * 1000.0, np.full(n, 1e6 / n)
