"""The camera moves of the plan, as pictures.

    m = spec(cut["shots"], i)                              how far shot i goes, and which part of one longer move it is
    u = curve(m["n"], m["soft_start"], m["soft_end"])      where the camera is at each frame, 0..1
    Flat(rgb, m, size).frame(u) or Deep(rgb, m, size, z, lens).frame(u)      -> HxWx3, 8 bit

"push 3%", "track left 6%", "rise 4%", "pull back 5%", "slide past 8%", "drift right", "still": how far the thing that the shot is about
grows or shifts in the frame from the first to the last picture, in percent of the frame. With the depth of the same picture (depth.py)
a second camera really travels through the set (../521-days-missing/tools/dolly.py): in and out, sideways, up, never turning, except for
a drift, which circles what it looks at. Without depth the frame moves over the picture. The picture's border never comes into the frame:
a move that would show it is made smaller.

A move is already going when its shot begins and still going when it ends, at half its speed: nothing starts or stops with a jerk. Where
the plan says "goes on", the speed is the same on both sides of the cut, and with the same camera it is one single move.
By hand:  <gfx python> edit/moves.py "track left 6%"
"""
import json
import math
import os
import re
import sys

import numpy as np
from numba import njit, prange

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OLD = os.path.join(ROOT, "..", "521-days-missing", "tools")
SLOW = 0.5                                                           # the speed at a cut, as a share of the speed in the middle
MOST = dict(zoom=9.0, x=9.0, y=10.0)                                  # no shot goes further than this (percent)


# ------------------------------------------------------------------------------------------------ the words of the plan
def read(text):
    """The plan's words -> {"zoom", "x", "y"}: percent of the frame, + is in, right, up."""
    t, m = (text or "").lower(), dict(zoom=0.0, x=0.0, y=0.0)
    n = re.search(r"(\d+(?:\.\d+)?)\s*%", t)
    n = float(n[1]) if n else None
    if t.startswith("still") or not t: return m
    way = -1 if "left" in t else 1
    if "push" in t: m["zoom"] = n or 3.0
    elif "pull back" in t: m["zoom"] = -(n or 5.0)
    elif "track" in t: m["x"] = way * (n or 5.0)
    elif "slide" in t: m["x"] = way * (n or 4.0)
    elif "rise" in t: m["y"] = n or 4.0
    elif "drift" in t: m.update(x=way * (n or 2.5), zoom=1.0, circles=True)
    elif "focus" in t: m["zoom"] = 1.5                               # the focus itself belongs to the picture's own clip
    elif "moves" in t or "turns" in t or "goes in" in t or "closes" in t or "fall" in t: m["zoom"] = 1.0        # what moves is in the clip; a still that stands in for it breathes a little
    return m


def spec(shots, i):
    """The move of shot i of the cut: how far, and which part (u0..u1) of its curve. Shots that go on belong to one move."""
    a = b = i
    while a > 0 and shots[a].get("goes_on"): a -= 1
    while b + 1 < len(shots) and shots[b + 1].get("goes_on"): b += 1
    m, first = read(shots[a]["move"]), shots[a]["frames"]
    c = d = i                                                        # the stretch with the same camera: one picture, one curve
    while c > a and shots[c]["goes_on"] == "same camera": c -= 1
    while d < b and shots[d + 1]["goes_on"] == "same camera": d += 1
    n = sum(s["frames"] for s in shots[c:d + 1])
    circles = m.pop("circles", False)
    far = {k: v * n / first for k, v in m.items()}                    # the same speed as in the shot that the plan gives a number for
    k = min([1.0] + [MOST[q] / abs(v) for q, v in far.items() if v])
    far = {q: round(v * k, 4) for q, v in far.items()}
    before = sum(s["frames"] for s in shots[c:i])
    return dict(far, n=n, at=before, soft_start=c == a, soft_end=d == b, **({"circles": True} if circles else {}))


def curve(n, soft_start=True, soft_end=True):
    """u for each of n frames: 0 at the first, 1 at the last; slower towards an end that is soft."""
    x = (np.arange(4 * n) + .5) / (4 * n)
    rise = lambda q: np.clip(q / .38, 0, 1) ** 2 * (3 - 2 * np.clip(q / .38, 0, 1))
    v = (rise(x) if soft_start else 1.0) * (rise(1 - x) if soft_end else 1.0) * np.ones_like(x)
    v = SLOW + (1 - SLOW) * v
    s = np.concatenate([[0], np.cumsum(v)]); s /= s[-1]
    return np.interp(np.linspace(0, 1, max(n, 2)), np.linspace(0, 1, len(s)), s)[:n]


# ------------------------------------------------------------------------------------------------ the frame over a flat picture
def _taps(n, a, b, size):
    """For n output pixels over the source stretch a..b: first source pixel and Lanczos weights, exact to the last bit (a slow move
    in steps of 1/32 pixel, as the usual libraries do it, makes fine lines crawl)."""
    k = (b - a) / n
    wide = max(k, 1.0); r = int(math.ceil(3 * wide)); c = a + (np.arange(n) + .5) * k - .5
    i = np.floor(c).astype(np.int64) - r + 1; j = i[:, None] + np.arange(2 * r)[None]
    d = (j - c[:, None]) / wide
    w = np.sinc(d) * np.sinc(d / 3) * (np.abs(d) < 3); w /= w.sum(1, keepdims=True)
    return np.clip(j, 0, size - 1).astype(np.int32), w.astype(np.float32)


@njit(parallel=True, fastmath=True, cache=True)
def _sample(src, jx, wx, jy, wy):
    h, w, t, q = len(jy), len(jx), jx.shape[1], jy.shape[1]
    y0, y1 = jy.min(), jy.max() + 1
    mid = np.empty((y1 - y0, w, 3), np.float32); out = np.empty((h, w, 3), np.uint8)
    for y in prange(y1 - y0):
        for x in range(w):
            r = g = b = np.float32(0)
            for i in range(t):
                p, k = src[y + y0, jx[x, i]], wx[x, i]
                r += p[0] * k; g += p[1] * k; b += p[2] * k
            mid[y, x, 0], mid[y, x, 1], mid[y, x, 2] = r, g, b
    for y in prange(h):
        for x in range(w):
            for c in range(3):
                v = np.float32(0)
                for i in range(q): v += mid[jy[y, i] - y0, x, c] * wy[y, i]
                out[y, x, c] = np.uint8(min(max(v + .5, 0), 255))
    return out


def window(rgb, x, y, k, size):
    """The part of the picture 1/k as wide as the whole, its middle at (x, y) (0..1), as a frame of the given size."""
    h, w = rgb.shape[:2]; a, b = w / k, h / k
    jx, wx = _taps(size[0], x * w - a / 2, x * w + a / 2, w); jy, wy = _taps(size[1], y * h - b / 2, y * h + b / 2, h)
    return _sample(np.ascontiguousarray(rgb), jx, wx, jy, wy)


class Flat:
    """The frame travels over the picture: closer on a straight way to the held point, sideways and up by whole percents."""

    def __init__(s, rgb, m, size, hold=(.5, .5), frame=0.0):
        s.rgb, s.size, s.m, s.hold = rgb, size, m, hold
        z0 = 1 + frame / 100
        need = max(1 + abs(m["x"]) / 100, 1 + abs(m["y"]) / 100) + (.004 if m["x"] or m["y"] else 0)
        s.k0 = max(z0, need) * (1 - m["zoom"] / 100 if m["zoom"] < 0 else 1)
        s.k1 = s.k0 * (1 + m["zoom"] / 100) if m["zoom"] >= 0 else max(z0, need)

    def at(s, u):
        """Middle and size of the window at u."""
        k = math.exp(math.log(s.k0) * (1 - u) + math.log(s.k1) * u)
        out = []
        for h, d in ((s.hold[0], s.m["x"]), (s.hold[1], -s.m["y"])):
            c = h + (.5 - h) / k                                      # the held point keeps its place in the frame
            room = (1 - 1 / k) / 2
            c = .5 + min(max(c - .5, -max(room - abs(d) / 200, 0)), max(room - abs(d) / 200, 0))
            c += d / 100 * (u - .5)                                   # and the frame travels past it
            out.append(.5 + min(max(c - .5, -room), room))
        return out[0], out[1], k

    def frame(s, u): return window(s.rgb, *s.at(u), s.size)


# ------------------------------------------------------------------------------------------------ a real camera in the set
def looked_at(z, lens):
    """What the picture is about: the middle of what lies in focus, and how far away that is. Else the middle of the frame."""
    import cv2
    q = cv2.resize(z, (240, 135), interpolation=cv2.INTER_NEAREST); f = lens.get("focus_m")
    if f:
        y, x = np.mgrid[0:135, 0:240]; x, y = (x + .5) / 240, (y + .5) / 135
        m = (np.abs(q / f - 1) < .06) * np.exp(-((x - .5) / .28) ** 2 - ((y - .5) / .28) ** 2)
        if (m > .05).sum() > 60: return [round(float((m * x).sum() / m.sum()), 4), round(float((m * y).sum() / m.sum()), 4)], float(f)
    m = q[50:85, 90:150]; m = m[m > 0]
    return [.5, .5], float(np.median(m)) if m.size else 10.0


class Deep:
    """A second camera in the set itself, over the depth of the same picture."""

    def __init__(s, rgb, m, size, z, lens, hold=None, **more):
        """more: what dolly.py knows besides (near, melt, wires, slats, wall, mirror, plain, calm, depth)."""
        sys.path.insert(0, OLD)
        import dolly
        w, h = size
        if rgb.shape[:2] != (h, w): rgb = window(rgb, .5, .5, 1, size)
        at, far = looked_at(z, lens)
        far = more.pop("depth", far)
        wide = far * lens["sensor_mm"] / lens["lens_mm"]             # metres across the frame, where the subject is

        class Rig(dolly.Dolly):
            """Also goes straight up ("lift", metres)."""
            def pose(self, u):
                R, T, k = super().pose(u)
                return R, T + np.array([0, -self.move.get("lift", 0) * (u - self.move.get("mid", .5)), 0]), k

        def move(k):
            r, x, up = 1 + m["zoom"] * k / 100, m["x"] * k / 100 * wide, m["y"] * k / 100 * wide * h / w
            turn = dict(arc=math.degrees(math.atan(x / far))) if m.get("circles") else dict(truck=x)
            return {q: v for q, v in dict(hold=list(hold or at), depth=far, dolly=200 * (r - 1) / (r + 1), lift=up, **turn, **more).items() if v}
        k = 1.0
        while k > .3 and s.room(Rig, z, lens, move(k)) > 1.13: k -= .1
        s.move, s.share = move(k), k
        s.d = Rig(rgb, z, lens, s.move)
        s.d.zoom = max(s.d.zoom, s.room(Rig, z, lens, s.move) + .002)

    @staticmethod
    def room(Rig, z, lens, move):
        """How much larger the picture must be so that its border stays outside at both ends, even for what stands nearest at the border."""
        import dolly
        q = Rig.__new__(Rig); n = max(1, z.shape[1] // 480); d = z[n // 2::n, n // 2::n]
        q.h, q.w, q.move = d.shape[0] // dolly.SS, d.shape[1] // dolly.SS, move
        q.f = lens["lens_mm"] / lens["sensor_mm"] * q.w * dolly.SS; hx, hy = move["hold"]
        q.zp = move["depth"]; q.pivot = np.array([(hx - .5) * q.w * dolly.SS / q.f, (hy - .5) * q.h * dolly.SS / q.f, 1.0]) * q.zp
        H, K = q.h * dolly.SS, q.w * dolly.SS; W = dolly.inv(d[:H, :K]); need = 1.0
        for u in (0.0, 1.0):
            R, T, l = q.pose(u)
            for yy, xx, ax in ((np.arange(H), 0, 0), (np.arange(H), K - 1, 0), (0, np.arange(K), 1), (H - 1, np.arange(K), 1)):
                yy, xx = np.broadcast_arrays(yy, xx); edge = np.where(xx == 0, 0, xx + 1) if ax == 0 else xx + .5; top = yy + .5 if ax == 0 else np.where(yy == 0, 0, yy + 1)
                p = np.stack([(edge - K / 2) / q.f, (top - H / 2) / q.f, np.ones(len(xx))], 1) / W[yy, xx][:, None]; v = (p - T) @ R.T
                side = np.abs(v[:, ax] / v[:, 2]) * q.f * l / ((K, H)[ax] / 2); along = np.abs(v[:, 1 - ax] / v[:, 2]) * q.f * l / ((H, K)[ax] / 2)
                i = along < 1.05
                if i.any(): need = max(need, float(np.percentile(1 / np.maximum(side[i], .5), 99)))
        return need

    def frame(s, u): return s.d.frame(float(u))


def settings():
    f = os.path.join(HERE, "moves.json")
    return json.load(open(f, encoding="utf8")) if os.path.exists(f) else {}


if __name__ == "__main__":
    for t in sys.argv[1:]: print(f"{t!r}: {read(t)}")
    print("speed at the cut and in the middle:", np.round(np.diff(curve(144))[[0, 72]] * 143, 2))
