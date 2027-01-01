"""The evidence table's moving shots. Each is a function of time that lays out the table: what lies where, where the lamps are, what the
unseen television does, where the camera is. draw(name, t, w, h) gives a finished picture.

    <gfx python> gfx/table/shots.py still <shot> T out.png [--size 1920x1080] [--n 64]
    <gfx python> gfx/table/shots.py clip  <shot> out.mp4   [--size 1280x720] [--from 0] [--to 8] [--n 32]

  threads:FROM:TO   the torn time, one return of the night: threads:2.20:2.40, threads:3.35:3.42 ...
  phone:days, phone:keys   the phone leaning on the papers, one real message
  page:6, page:12   a page of the judge's remarks, one sentence in focus
"""
import math
import sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import film as F  # noqa: E402
import gl3 as G  # noqa: E402
from gl3 import put, Rz, Rx, T3, S3  # noqa: E402

LAMP, GOLD = (1.0, .865, .70), (1.0, .55, .16)
PAPER = dict(kind=1, rough=.84, alpha=1)
MATS = {"steel": dict(kind=3, base=(.56, .555, .54), metal=1.0, rough=.27, size=(30, 30)), "hand": dict(kind=0, base=(.010, .010, .012), rough=.32), "leather": dict(kind=0, base=(.022, .014, .011), rough=.5), "glass": dict(kind=4),
        "dial": dict(kind=1, tex="dial", rough=.5, size=(30, 30)), "enamel": dict(kind=3, base=(.018, .024, .023), rough=.36, size=(30, 30)), "phone": dict(kind=0, base=(.018, .020, .023), rough=.38), "black_glass": dict(kind=0, base=(.0025, .0026, .003), rough=.10)}
NAMES = {"watch steel": "steel", "watch hands": "hand", "watch strap": "leather", "watch glass": "glass", "watch face": "dial", "clock enamel": "enamel", "phone body": "phone", "phone glass": "black_glass"}
STATE = {"10.22": (10 + 22 / 60 - 12, 46.0, (9.0, 5.5), (-10.0, -5.0)), "12.50": (50 / 60, 36.0, (7.5, 4.6), (-8.0, -4.2)), "1.05": (1 + 5 / 60, 27.0, (6.0, 3.9), (-6.5, -3.4)), "2.20": (2 + 20 / 60, 17.5, (4.4, 3.2), (-5.0, -2.8)),
         "2.40": (2 + 40 / 60, 12.5, (3.0, 2.5), (-3.6, -2.1)), "3.35": (3 + 35 / 60, 3.2, (.8, .9), (-.9, -.7)), "3.42": (3 + 42 / 60, 0.0, (0.0, 0.0), (0.0, 0.0))}
HIS = {"1250am": (-38, -38.5, -3.4, .83), "105am": (1.5, -41.0, 2.2, 1.08), "335am": (40.5, -38.0, -2.0, 3.58)}
THEIRS = {"220am": (-20, 40.0, 2.6, 2.33), "240am": (20.5, 42.5, -2.4, 2.66)}
_t = {}


def table(w, h):
    if (w, h) not in _t: _t[w, h] = G.Table(w, h)
    return _t[w, h]


def mix(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def orbit(aim, dist, elev, yaw):
    e, y = math.radians(elev), math.radians(yaw); return [a * G.MM + dist * d for a, d in zip(aim, (math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))], [a * G.MM for a in aim]


def wood(tb): return dict(mesh="table", M=tb.M0["table"], mat=dict(kind=2, tex="oak"))


def things(tb, kind, root, over=None):
    """The clock, phone or watch: all its parts under one matrix."""
    return [dict(mesh=n, M=root @ (over(n) if over and over(n) is not None else np.eye(4)) @ tb.M0[n], mat=MATS[NAMES.get(tb.mat[n], "phone")]) for n in tb.mesh if n.startswith(kind + "/")]


def clock(tb, hours, root, sec=None):
    """hours since midnight; the second hand ticks unless `sec` is given."""
    m = hours * 60; s = (hours * 3600) % 60 if sec is None else sec; inv = np.linalg.inv(tb.stand)
    def over(n):
        a = 30 * hours if "clock_hour" in n else 6 * (m % 60) if "clock_minute" in n else 6 * s if "clock_second" in n else None; return None if a is None else tb.stand @ Rz(-a) @ inv
    return things(tb, "clock", root, over)


def lights(t, window=None, door=None, lamp=11.0, gold=3.7, blue=2.0, seed=11, room=(.030, .032, .037)):
    """The three lights, in the Blender stage's watts. The television's band carries the colours of its screen's parts; the lamp is
    steady but for the breath of a real bulb."""
    tv = F.television(t, 4, 2, seed); tv = tv * .55 + tv.mean(0) * .45
    return dict(lamp=dict(at=(-.170, -.055, .365), to=(.030, .004, .008), deg=27, blend=1.0, radius=.028, rgb=LAMP, power=lamp * .0796 * (1 + .006 * math.sin(t * 3.1) + .004 * math.sin(t * 7.7))),
                window=window, gold=np.array(GOLD) * gold, door=door, blue=(tv + .10 * np.array((.20, .46, 1.0))) * blue, room=room)


def threads(tb, t, a="2.20", b="2.40", seconds=8.0):
    """One return to the table. The night runs on by itself: the clock's hands, the window's light creeping, the halves drawn closer."""
    u = F.ease(.9, seconds - 1.6, t); A, B = STATE[a], STATE[b]; hr, gap, top, bot = (mix(x, y, u) for x, y in zip(A, B)); s = t / seconds
    I = [wood(tb), dict(mesh="half_top", M=put(top[0], gap / 2, top[1]), mat=dict(PAPER, tex="half_top", size=(92, 44))), dict(mesh="half_bot", M=put(bot[0], -gap / 2, bot[1], .16), mat=dict(PAPER, tex="half_bot", size=(92, 44)))]
    for where, sg in ((HIS, -1), (THEIRS, 1)):
        for n, (x, y, r, when) in where.items():
            if STATE[b][0] + 1e-6 >= when: I.append(dict(mesh="slip_" + n, M=put(x, y + sg * (gap - 12.5) / 2, r), mat=dict(PAPER, tex="slip_" + n, size=(33, 11.5))))
    I += clock(tb, hr + (t / 3600 if a == b else 0), put(97, 24, -20) @ S3(.80)); W = G.Window((-27 + 5 * (s - .5), 1.0), (88, 2.5), (-20, 70), 3, 2, 17, 33); D = G.Window((-118, -63), (186, 7), (10, 47), 1, 1, -118, 30, bar=0, dist=.36, far=1.2, src=.055); eye, at = orbit((22 + 1.5 * s, 14, 0), .362 - .016 * s, 41 - .6 * s, -5 + 4 * s)
    return dict(items=I, cam=dict(eye=eye, at=at, mm=60, fstop=11.0), **lights(t, W, D))


def scene(name, tb, t):
    k, *q = name.split(":"); return globals()[k](tb, t, *q)


def draw(name, t, w=1920, h=1080, frame=0, n=32, ev=-1.0):
    tb = table(w, h); return F.finish(tb.draw(lambda x: scene(name, tb, x), t, n, seed=frame % 7), frame, ev=ev)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; n = int(opt("--n", 32)); w, h = (int(q) for q in opt("--size", "1920x1080" if a[0] == "still" else "1280x720").split("x"))
    if a[0] == "still": F.still(draw(a[1], float(a[2]), w, h, 0, n), a[3])
    else: t0 = float(opt("--from", 0)); F.clip(lambda t, w, h, i: draw(a[1], t, w, h, i, n), float(opt("--to", 8)) - t0, a[2], (w, h), t0)
