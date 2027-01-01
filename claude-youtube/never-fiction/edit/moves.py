"""The camera moves of the plan, as pictures.

    from moves import Shot;  s = Shot(rgb, spec, size, depth=(z, meta) or None);  frame = s.frame(u)       u = 0..1 -> HxWx3, 8 bit

"push 3%", "track left 6%", "rise 4%", "pull back 5%", "slide past 8%", "drift right", "still": how far the thing that the shot is
about grows or shifts in the frame from the first to the last picture, in percent of the frame. With the depth of the same camera
(edit/depth.py) a second camera really moves through the picture (../521-days-missing/tools/dolly.py); without it the frame moves
over the picture. Either way the picture's border never comes into the frame.

A move is already going when its shot begins and still going when it ends, at half its speed: nothing starts or stops with a jerk.
Where the plan says "goes on", the speed is the same on both sides of the cut, and with the same camera it is one single move.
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
    elif "drift" in t: m.update(x=way * (n or 2.5), zoom=1.0)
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
    far = {k: v * n / first for k, v in m.items()}                    # the same speed as in the shot that the plan gives a number for
    k = min([1.0] + [MOST[q] / abs(v) for q, v in far.items() if v])
    far = {q: round(v * k, 4) for q, v in far.items()}
    before = sum(s["frames"] for s in shots[c:i])
    return dict(far, n=n, at=before, soft_start=c == a, soft_end=d == b)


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
class Deep:
    """A second camera in the set itself, over the depth of the same picture."""

    def __init__(s, rgb, m, size, depth, stage_dir, cam, hold=(.5, .5), **more):
        import cv2
        sys.path.insert(0, OLD)
        import dolly
        from match_back import match
        z, meta = depth
        w, h = size
        if rgb.shape[:2] != (h, w): rgb = window(rgb, .5, .5, 1, size)
        if z.shape != (h * dolly.SS, w * dolly.SS):
            q = cv2.resize(dolly.inv(z), (w * dolly.SS, h * dolly.SS), interpolation=cv2.INTER_NEAREST); z = np.where(q > 2e-6, 1 / q, 0).astype(np.float32)
        wide = meta["sensor_mm"] / meta["lens_mm"]                    # the frame's width, one metre away
        deg = lambda p, ratio=1.0: math.degrees(math.atan(p / 100 * wide * ratio))
        s.move = dict(hold=list(hold), arc=round(deg(m["x"]), 4), rise=round(deg(m["y"], h / w), 4), dolly=round(100 * (1 - 1 / (1 + m["zoom"] / 100)), 4), **more)
        s.move = {k: v for k, v in s.move.items() if v not in (0, None) or k == "hold"}
        back = dolly.back(stage_dir, cam, z, s.move) if w == 1920 else None
        s.d = dolly.Dolly(rgb, z, meta, s.move, back=match(rgb, z, back) if back is not None else None)

    def frame(s, u): return s.d.frame(float(u))


def settings():
    f = os.path.join(HERE, "moves.json")
    return json.load(open(f, encoding="utf8")) if os.path.exists(f) else {}


if __name__ == "__main__":
    for t in sys.argv[1:]: print(f"{t!r}: {read(t)}")
    print("speed at the cut and in the middle:", np.round(np.diff(curve(144))[[0, 72]] * 143, 2))
