"""The camera moves of the plan, as pictures.

    m = spec(cut["shots"], i)                              how far shot i goes, which way, and which part of one longer move it is
    u = curve(m["n"], m["soft_start"], m["soft_end"])      where the camera is at each frame, 0..1
    Flat(rgb, m, size).frame(u) or Deep(rgb, m, size, z, lens).frame(u)      -> HxWx3, 8 bit
    move, zoom, share = rig(m, z, lens, size)              the same as numbers for ../521-days-missing/tools/dolly.py, for a clip that makes its own pictures

The plan says "push 3%", "track left 6%", "rise 4%", "pull back 5%", "slide past 8%", "drift right", "still". On a telephone that is a still,
so the film goes further than the plan's words (the lead, 1 January; measured against the last film with speed.py):
  push, pull back     twice the percent, and the camera circles the thing it looks at, 1.05 degrees in every second: 3.7 in a shot of three and a half,
                      never more than 5.5. A third less with a long lens (50 mm and up), a third more with a wide one (28 and down). So near things
                      slide against far ones. Shorter than 2.6 seconds: the plan's own percent.
  drift               the same way round it, to the side the plan says, and 2.5 % closer
  rise                half as far again, and 2.5 % closer
  track, slide        as the plan says
  still               1.5 % closer if nothing in the picture lives (light, mist, a flame come as finished clips and are left alone)
  her photograph      straight in, as the plan says: never round it, never with depth, never bent
Which way it circles stands in moves.json, for every shot: towards what the shot is about to show, and not the same way as its neighbour.
`<gfx python> edit/moves.py` lists it all and names neighbours that go the same way.

The percent are of the frame: how far the thing that the shot is about grows or shifts from the first to the last picture. With the depth of
the same picture (depth.py) a second camera really travels through the set. Without depth the frame moves over the picture. The picture's
border never comes into the frame: a move that would show it is made smaller, first its turn, then the rest.

A move is already going when its shot begins and still going when it ends, at half its speed: nothing starts or stops with a jerk. Where
the plan says "goes on", the speed is the same on both sides of the cut, and with the same camera it is one single move.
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
MOST = dict(zoom=14.0, x=9.0, y=10.0, arc=6.0)                        # no shot goes further than this (percent, degrees)
TURN, ROUND = 1.05, (2.0, 5.5)                                       # degrees round the subject in a second (a quarter more than the last film: its shots are shorter), and at least and at most in a shot
CLOSER, QUICK = 2.5, 2.6                                             # percent that go with a drift or a rise; a shot shorter than this is quick
ROOM = 1.20                                                          # the picture is never made larger than this to keep its border out
MINE = ("_", "hold", "frame", "way", "arc", "push", "still", "straight", "breathe")       # what the table says to this file; all the rest goes to dolly.py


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
    return m


def filmed(s, hand):
    """What the camera does for the plan's words: {"zoom", "x", "y", "arc"}; arc in degrees, + to the right. hand: this shot in the table."""
    t, sec = (s["move"] or "").lower(), s["frames"] / 24
    m, way, quick = {**read(t), "arc": 0.0}, hand.get("way", 0), sec < QUICK
    if s["place"] == "photo": return {**m, "zoom": m["zoom"] or abs(m["x"]), "x": 0.0}      # her photograph: straight, and no further than planned
    turn = min(TURN * sec, ROUND[1]) if quick else min(max(TURN * sec, ROUND[0]), ROUND[1])
    if "push" in t or "pull back" in t: m.update(zoom=m["zoom"] * (1 if quick else 2), arc=way * turn)
    elif "drift" in t: m.update(zoom=CLOSER, arc=(way or (-1 if "left" in t else 1)) * turn)
    elif "rise" in t: m.update(zoom=CLOSER, y=m["y"] * 1.5)
    elif "focus" in t: m["zoom"] = 3.0
    elif not any(m.values()) and not hand.get("still"): m["zoom"] = 1.5      # a still, or what moves in it is not made yet
    if "push" in hand: m["zoom"] = hand["push"]
    if "arc" in hand: m.update(arc=(way or 1) * hand["arc"], exact=True)
    return m


def spec(shots, i, hand=None):
    """The move of shot i of the cut: how far, and which part (u0..u1) of its curve. Shots that go on belong to one move."""
    hand = settings() if hand is None else hand
    a = b = i
    while a > 0 and shots[a].get("goes_on"): a -= 1
    while b + 1 < len(shots) and shots[b + 1].get("goes_on"): b += 1
    m, first = filmed(shots[a], of(hand, shots[a])), shots[a]["frames"]
    c = d = i                                                        # the stretch with the same camera: one picture, one curve
    while c > a and shots[c]["goes_on"] == "same camera": c -= 1
    while d < b and shots[d + 1]["goes_on"] == "same camera": d += 1
    n = sum(s["frames"] for s in shots[c:d + 1])
    exact = m.pop("exact", False)
    far = {k: round(min(max(v * n / first, -MOST[k]), MOST[k]), 4) + 0.0 for k, v in m.items()}      # the same speed as in the shot that the plan gives a number for
    before = sum(s["frames"] for s in shots[c:i])
    return dict(far, n=n, at=before, soft_start=c == a, soft_end=d == b, **({"exact": True} if exact else {}))


def settings():
    """moves.json, the table by hand -> {"place", "place/cam" or shot id: {...}}. Ways are written as two lists of shots, because there one sees them."""
    f = os.path.join(HERE, "moves.json")
    if not os.path.exists(f): return {}
    q = json.load(open(f, encoding="utf8")); t = {k: dict(v) for k, v in {**q.get("places", {}), **q.get("cameras", {}), **q.get("shots", {})}.items()}
    for word, k, v in (("right", "way", 1), ("left", "way", -1), ("still", "still", True), ("straight", "straight", True)):
        for i in q.get(word, "").split(): t.setdefault(i, {})[k] = v
    return t


def of(hand, s): return {**hand.get(s["place"], {}), **hand.get(f"{s['place']}/{s['cam']}", {}), **hand.get(s["id"], {})}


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


def rigged():
    """dolly.py's camera that also goes straight up ("lift", metres)."""
    sys.path.insert(0, OLD)
    import dolly

    class Rig(dolly.Dolly):
        def pose(self, u):
            R, T, k = super().pose(u)
            return R, T + np.array([0, -self.move.get("lift", 0) * (u - self.move.get("mid", .5)), 0]), k
    return Rig


def rig(m, z, lens, size, hold=None, **more):
    """A move of spec() as numbers for dolly.py: hold, depth, dolly, arc, truck, lift. Returned with the base zoom that keeps the picture's
    border out, and with how much of the turn and of the rest could be kept (1, 1: all). z, lens: as depth.load() gives them.
    more: what dolly.py knows besides (near, melt, wires, slats, wall, mirror, plain, calm, depth)."""
    w, h = size; at, far = looked_at(z, lens); far = more.pop("depth", far)
    wide = far * lens["sensor_mm"] / lens["lens_mm"]                 # metres across the frame, where the subject is
    mm = lens["lens_mm"] * 36 / lens["sensor_mm"]
    arc = m.get("arc", 0) * (1 if m.get("exact") else 2 / 3 if mm >= 50 else 4 / 3 if mm <= 28 else 1)

    def move(k, turn):
        r = 1 + m["zoom"] * k / 100
        q = dict(hold=list(hold or at), depth=far, dolly=200 * (r - 1) / (r + 1), arc=arc * turn, truck=m["x"] * k / 100 * wide, lift=m["y"] * k / 100 * wide * h / w, **more)
        return {a: v for a, v in q.items() if v}
    k = turn = 1.0
    need = room(z, lens, move(k, turn))
    while need > ROOM and (k > .3 or turn > .3):
        if arc and turn > .55 * k: turn -= .1
        else: k -= .1; turn = min(turn, k)
        need = room(z, lens, move(k, turn))
    return move(k, turn), need + .002, (round(k, 2), round(turn, 2) if arc else 1.0)


def stand(z, lens, move):
    """The travelling camera without its picture, for reckoning only: pose(u) and points(u, xy, z). Returned with 1/depth on a small grid."""
    Rig = rigged(); import dolly
    q = Rig.__new__(Rig); n = max(1, z.shape[1] // 480); d = z[n // 2::n, n // 2::n]
    q.h, q.w, q.move, q.zoom = d.shape[0] // dolly.SS, d.shape[1] // dolly.SS, move, 1.0
    q.f = lens["lens_mm"] / lens["sensor_mm"] * q.w * dolly.SS; hx, hy = move["hold"]
    q.zp = move["depth"]; q.pivot = np.array([(hx - .5) * q.w * dolly.SS / q.f, (hy - .5) * q.h * dolly.SS / q.f, 1.0]) * q.zp
    return q, dolly.inv(d[:q.h * dolly.SS, :q.w * dolly.SS])


def room(z, lens, move):
    """How much larger the picture must be so that its border stays outside at both ends, even for what stands nearest at the border."""
    q, W = stand(z, lens, move); H, K = W.shape; need = 1.0
    for u in (0.0, 1.0):
        R, T, l = q.pose(u)
        for yy, xx, ax in ((np.arange(H), 0, 0), (np.arange(H), K - 1, 0), (0, np.arange(K), 1), (H - 1, np.arange(K), 1)):
            yy, xx = np.broadcast_arrays(yy, xx); edge = np.where(xx == 0, 0, xx + 1) if ax == 0 else xx + .5; top = yy + .5 if ax == 0 else np.where(yy == 0, 0, yy + 1)
            p = np.stack([(edge - K / 2) / q.f, (top - H / 2) / q.f, np.ones(len(xx))], 1) / W[yy, xx][:, None]; v = (p - T) @ R.T
            side = np.abs(v[:, ax] / v[:, 2]) * q.f * l / ((K, H)[ax] / 2); along = np.abs(v[:, 1 - ax] / v[:, 2]) * q.f * l / ((H, K)[ax] / 2)
            i = along < 1.05
            if i.any(): need = max(need, float(np.percentile(1 / np.maximum(side[i], .5), 99)))
    return need


class Deep:
    """A second camera in the set itself, over the depth of the same picture. back: what stands behind the near things (depth.behind())."""

    def __init__(s, rgb, m, size, z, lens, hold=None, back=None, **more):
        Rig = rigged(); w, h = size
        if rgb.shape[:2] != (h, w): rgb = window(rgb, .5, .5, 1, size)
        s.move, zoom, s.share = rig(m, z, lens, size, hold, **more)
        s.d = Rig(rgb, z, lens, s.move, back=back)
        s.d.zoom = max(s.d.zoom, zoom)

    def frame(s, u): return s.d.frame(float(u))


# ------------------------------------------------------------------------------------------------ look at the whole table
def listed(cut):
    """Every shot with its move, and the neighbours that go the same way although the move does not go on. What comes as a clip brings its own camera."""
    hand, S, same, last = settings(), cut["shots"], [], (None, 0, "")
    named = lambda t: re.search(r"(drift|track|slide) (left|right)", t or "")
    for i, s in enumerate(S):
        m = spec(S, i, hand); t = s["move"] or "footage"; w = (m["arc"] > 0) - (m["arc"] < 0) or (m["x"] > 0) - (m["x"] < 0)
        if w and w == last[1] and not s.get("goes_on") and not (named(t) and named(last[2])): same.append(f"{last[0]} and {s['id']} both go to the {'right' if w > 0 else 'left'}")
        if "push" in t and not w and s["place"] != "photo" and not of(hand, s).get("straight"): same.append(f"{s['id']} has no side yet")
        last = (s["id"], w, t)
        print(f"{s['id']:7s} {s['frames'] / 24:5.2f} s  {t:32s} {'in' if m['zoom'] >= 0 else 'out'} {abs(m['zoom']):4.1f} %  {'round %+.1f' % m['arc'] if m['arc'] else '          '}  {'across %+.1f %%' % m['x'] if m['x'] else ''}{'up %.1f %%' % m['y'] if m['y'] else ''}{'  goes on' if s.get('goes_on') else ''}")
    print("\n".join(same) or "no two neighbours go the same way, unless the plan itself says so")


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "cut.json")
    listed(json.load(open(f, encoding="utf8")))
    print("speed at a cut and in the middle of a move:", np.round(np.diff(curve(144))[[0, 72]] * 143, 2))
