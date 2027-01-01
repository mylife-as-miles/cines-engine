"""Every shot of the evidence table, by the name it has in the shot plan. One lamp over an old table: dark oak, and green baize where
pins can stand. The lamp is the only light until the film lets go of him (gold_page); from there on a window nobody had noticed.

    <gfx python> gfx/table/record.py still <shot> T out.png [--size 1920x1080] [--n 40]
    <gfx python> gfx/table/record.py clip  <shot> out.mp4   [--size 1920x1080] [--n 14] [--from 0] [--to SECONDS]
    <gfx python> gfx/table/record.py list

A shot is a class: still = what lies there, moving(t) = what moves, camera(t), light(t), seconds (as in design/SHOTPLAN.md).
"""
import json
import math
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import film as F  # noqa: E402
import kit as K  # noqa: E402
from engine import MM, Engine, Window  # noqa: E402
from gl3 import Rx, Ry, Rz, S3, T3, put  # noqa: E402,F401

LAMP, GOLD = (1.0, .815, .585), (1.0, .55, .16)
ROOM = (.030, .030, .031)
ease = F.ease
_e, _s = {}, {}


def engine(w, h):
    if (w, h) not in _e:
        e = _e[w, h] = Engine(w, h); a, b = K.pin(); e.put("pin_head", *a); e.put("pin_stem", *b); e.put("baize", *K.plane(-240, 240, -262, 78, .05)); e.put("bead", *K.bead(-240, 240, 79.2, 1.7))
        for i, n in enumerate(K.TAGS): w_, h_ = K.BIG if n == "342am" else K.TAG; e.put("tag_" + n, *K.leaf(w_, h_, 900 + i, (1.5, .9), .22, pin=K.TAGPIN[n == "342am"]))
    return _e[w, h]


def orbit(aim, dist, elev, yaw):
    e, y = math.radians(elev), math.radians(yaw); a = np.array(aim, float) * MM; return a + dist * np.array((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e))), a


def reach(eye, at, p): f = np.array(at) - eye; return float((np.array(p, float) * MM - eye) @ f / np.linalg.norm(f))
def lamp(at, to, deg, watts, t=0.0, radius=.028, blend=1.0): return dict(at=at, to=to, deg=deg, blend=blend, radius=radius, rgb=LAMP, power=watts * .0796 * (1 + .006 * math.sin(t * 3.1) + .004 * math.sin(t * 7.7)))


# ---------------------------------------------------------------- what lies on the table
PAPER = dict(kind=1, rough=.84, alpha=1)
WHITE, BRASS = dict(kind=3, base=(.78, .765, .72), rough=.16, spec=.05), dict(kind=3, base=(1.0, .56, .095), metal=.35, rough=.24, spec=.05)
STEEL = dict(kind=3, base=(.56, .555, .54), metal=1.0, rough=.27)
COTTON, SILK = dict(kind=7, base=(.66, .635, .57), metal=1.5, rough=.8, spec=.02), dict(kind=7, base=(.86, .42, .060), metal=1.3, rough=.55, spec=.04)


OAK = dict(mesh="table", M=None, mat=dict(kind=2, tex="oak"), map=.6, span=(840, 480))             # span: what the light map (uv 0..1) covers, mm


def oak(e): return dict(OAK, M=e.M0["table"])


def baize(e, map_=.36):
    """The green cloth let into the oak, a dark bead along its far side. Pins stand in it."""
    return [dict(mesh="baize", M=np.eye(4), mat=dict(kind=6, tex="felt", tex2="felt_n", size=(480 / 64, 340 / 64)), map=map_), dict(mesh="bead", M=np.eye(4), mat=dict(kind=3, base=(.060, .026, .012), rough=.34)), oak(e)]


def tag(name, at, rot=0.0, aside=0.0, map_=.16):
    """A tag hanging from a pin that stands at `at` (mm); `aside`: the pin goes through this far right of its middle."""
    big = name == "342am"; px, py = K.TAGPIN[big]; px += aside; return dict(mesh="tag_" + name, M=put(*at, rot) @ T3(-px * MM, -py * MM, .0001), mat=dict(PAPER, tex="tag_" + name, size=K.BIG if big else K.TAG), map=map_)


def stick(at, mat, tilt=(0, 0), up=0.0):
    M = put(*at, 0, up, tilt); return [dict(mesh="pin_head", M=M, mat=mat), dict(mesh="pin_stem", M=M, mat=STEEL)]


# ---------------------------------------------------------------- the record: pins and thread
HIS = [("1022pm", (-113, 44), -2.2), ("1250am", (-67, 39.5), 1.6), ("105am", (-21, 43), -1.0), ("335am", (48, 39), 2.4, 11.5)]
THEIRS = [("blank_a", (-96, -13), 1.8), ("blank_b", (-50, -18), -2.6), ("220am", (-5, -14), 1.1), ("240am", (40, -19.5), -1.7)]
END = (88, 13)
LEANS = [(-5, 4), (3, -6), (-4, -3), (5, 5), (2, -5), (-6, 2), (4, 4), (-3, -5), (-4, 6)]


class Threads:
    """3.22 The whole record from above: his acts on white pins, the others' on gold ones under them. The threads are drawn in, one way
    after another, and both end taut in 3.42. Two gold slips stay blank: nobody has published those times."""
    seconds = 7.7; mid = (.01, .005, 0.0); wide = 42.0

    def __init__(s, e):
        s.still = [tag(*q) for q in HIS + THEIRS] + [tag("342am", END, -1.5)] + baize(e)
        for k, (n, p, *_) in enumerate(HIS + THEIRS): s.still += stick(p, WHITE if k < 4 else BRASS, LEANS[k])
        s.still += stick(END, WHITE, LEANS[8])
        s.one, s.two = [(-190, 36)] + [q[1] for q in HIS] + [END], [(-190, -22)] + [q[1] for q in THEIRS] + [END]

    def pull(s, t, t0, n=5, step=.50): return [1.0] + [ease(t0 + step * k, t0 + step * k + .62, t) for k in range(n - 1)]

    def moving(s, t):
        e = s.engine; o = []
        for name, way, t0, mat, seed, hold in (("thread_his", s.one, .55, COTTON, 5, 0.0), ("thread_theirs", s.two, 3.35, SILK, 9, .0)):
            w = s.pull(t, t0); end = t0 + .5 * 3 + .62; q = .9 * math.exp(-max(t - end, 0) * 4.5) * math.sin(6.283 * 11 * t) * (t > end); v, i = K.thread(way[1:], w[1:], seed, .17, .60, (way[0], None), q); v[:, 2] += (.0011 if mat is SILK else 0); e.put(name, v, i); o.append(dict(mesh=name, M=np.eye(4), mat=mat))
        return o

    def camera(s, t): u = t / s.seconds; eye, at = orbit((16.5 - 4 * u, 8, 0), .386 * (1 + .10 * ease(-.8, s.seconds + .8, t)), 66, -5 + 3.5 * u); return dict(eye=eye, at=at, mm=50, fstop=11)
    def light(s, t): return dict(lamp=lamp((.155, .125, .355), (.034, .006, 0), 47, 21.0, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


# ---------------------------------------------------------------- phones
PHONE = dict(kind=0, base=(.020, .021, .023), rough=.36)
NAMES = {"phone body": PHONE, "phone glass": dict(kind=0, base=(.0025, .0026, .003), rough=.11, spec=.045), "watch steel": STEEL, "watch hands": dict(kind=0, base=(.010, .010, .012), rough=.32), "watch strap": dict(kind=0, base=(.040, .020, .012), rough=.5), "watch glass": dict(kind=4),
         "watch face": dict(kind=1, tex="dial", rough=.5, size=(30, 30)), "clock enamel": dict(kind=3, base=(.018, .024, .023), rough=.36, size=(30, 30))}


def things(e, kind, root, over=None, **mats):
    """The clock, the watch or a phone: all its parts under one matrix. over(part) gives a part its own turn (a clock's hands)."""
    o = []
    for n in e.mesh:
        if n.startswith(kind + "/"): q = over(n) if over else None; m = {**NAMES, **mats}.get(e.mat[n], PHONE); o.append(dict(mesh=n, M=root @ (np.eye(4) if q is None else q) @ e.M0[n], mat=m, **({"map": .2} if e.mat[n] in ("phone glass", "watch face") and m["kind"] not in (4,) else {})))
    return o


def clock(e, hours, root):
    m = hours * 60; inv = np.linalg.inv(e.stand)
    def over(n): a = 30 * hours if "clock_hour" in n else 6 * (m % 60) if "clock_minute" in n else 150.0 if "clock_second" in n else None; return None if a is None else e.stand @ Rz(-a) @ inv
    return things(e, "clock", root, over)


def phone(e, root, screen=None): return [dict(it, mat=screen or NAMES["phone glass"]) if "phone_screen" in it["mesh"] else it for it in things(e, "phone", root)]


TIMES = json.loads((Path(__file__).with_name("times.json")).read_text())      # when each word is read, in seconds of its shot: the voice's clock


class Message:
    """What is on a phone: words that are in the record, coming up as they are read."""
    def __init__(s, e, name, lines, time_, wake, size=7.0, lead=9.0, top=40.0):
        s.e, s.lines, s.time, s.size, s.lead, s.top = e, [q.split() for q in lines], time_, size, lead, top; T_ = TIMES[name]; s.when = T_["words"]; s.wake = T_.get("wake", wake); s.key = None; n = [len(q) for q in s.lines]; s.first = [s.when[sum(n[:i])] for i in range(len(n))]; assert len(s.when) == sum(n), name

    def on(s, t): return ease(s.wake, s.wake + .20, t) * (1 + .10 * math.exp(-max(t - s.wake - .2, 0) * 5))

    def picture(s, t):
        seen = [round(ease(a - .05, a + .11, t), 2) for a in s.when]; tall = round(sum(ease(a - .16, a + .06, t) for a in s.first), 3)
        if s.key != (seen, tall):
            s.key = (seen, tall); a = K.message(s.lines, seen, s.time, tall=tall, size=s.size, lead=s.lead, top=s.top); s.mean = a.reshape(-1, 3).mean(0)
            if getattr(s, "tx", None): s.tx.release()
            s.tx = s.e.tex((np.clip(K.P.srgb(a), 0, 1) * 255 + .5).astype(np.uint8), srgb=True)
        return s.tx

    def mat(s): return dict(kind=5, tex="none", rough=.11, spec=.045)
    def live(s, t, bright=1.5): return dict(tex=s.picture(t), glow=bright * s.on(t))

    def light(s, root, t, bright=1.5):
        s.picture(t); M = root; x, y = M[:3, 0] * K.SCREEN[0] * MM, M[:3, 1] * K.SCREEN[1] * MM; return dict(at=(M @ np.array([0, 0, 7.8 * MM, 1]))[:3], x=x, y=y, normal=M[:3, 2], rgb=s.mean * bright * s.on(t))


class OwnerPhone:
    """0.02, 2.22 The owner's phone, face up on the dark oak: it lights, and his own words come up as they are read."""
    what = ("keys", ["I already have", "the keys and", "won\u2019t be", "needing checking,", "thank you"], "3.35am"); seconds = 5.9; hours = 3 + 35 / 60; mid = (.0, .01, 0.0)

    def __init__(s, e):
        n, lines, tm = s.what; s.root = put(24, -16, -7.0); s.m = Message(e, "owner_phone:" + n, lines, tm, .3, *((6.7, 8.8, 32.0) if n == "keys" else (8.0, 10.2, 40.0))); s.still = phone(e, s.root, s.m.mat()) + clock(e, s.hours, put(-82, 46, 24) @ S3(.80)) + [oak(e)]
        for it in s.still:
            if "phone_screen" in it["mesh"]: it["live"] = s.m.live

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-7 + 5.5 * u, 4, 0), .385 - .008 * u, 53, -6 + 3 * u); return dict(eye=eye, at=at, mm=80, fstop=9, focus=reach(eye, at, (22, 4, 8)))
    def light(s, t): return dict(lamp=lamp((-.215, .120, .340), (-.085, .030, 0), 44, 9.0, t), room=(.020, .022, .026), wall=(.010, .011, .013), ground=(.030, .017, .010), screen=s.m.light(s.root, t))


class OwnerPhoneDays(OwnerPhone): what = ("days", ["at least", "2 or 3 days"], "1.05am"); seconds = 6.7; hours = 1 + 5 / 60


SHOTS = {"threads": Threads, "owner_phone": OwnerPhone, "owner_phone_days": OwnerPhoneDays}


def shot(name, w, h):
    if (name, w, h) not in _s: s = _s[name, w, h] = SHOTS[name](engine(w, h)); s.engine = engine(w, h); s.name = name
    return _s[name, w, h]


def draw(name, t, w=1920, h=1080, frame=0, n=14, ev=-1.0): return F.finish(engine(w, h).draw(shot(name, w, h), t, n), frame, ev=ev, con=.22, sat=1.18, glow=.03)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; w, h = (int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "list": print("\n".join(f"{k:18s} {c.seconds:5.1f} s  {(c.__doc__ or '').split('.')[0]}" for k, c in SHOTS.items()))
    elif a[0] == "still": F.still(draw(a[1], float(a[2]), w, h, 0, int(opt("--n", 40))), a[3])
    else: t0 = float(opt("--from", 0)); n = int(opt("--n", 14)); F.clip(lambda t, w, h, i: draw(a[1], t, w, h, i, n), float(opt("--to", SHOTS[a[1]].seconds)) - t0, a[2], (w, h), t0)
