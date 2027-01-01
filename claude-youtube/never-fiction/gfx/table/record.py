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
HIS = [("1022pm", (-112, 58), -2.2), ("1250am", (-66, 53.5), 1.6), ("105am", (-20, 57), -1.0), ("335am", (47, 52), 2.4, 11.5)]
THEIRS = [("blank_a", (-98, -43), 1.8), ("blank_b", (-52, -49), -2.6), ("220am", (-6, -44), 1.1), ("240am", (40, -50), -1.7)]
END = (82, 6)
LEANS = [(-5, 4), (3, -6), (-4, -3), (5, 5), (2, -5), (-6, 2), (4, 4), (-3, -5), (-4, 6)]


class Threads:
    """3.22 The whole record from above: his acts on white pins, the others' on gold ones under them. The threads are drawn in, one way
    after another, and both end taut in 3.42. Two gold slips stay blank: nobody has published those times."""
    seconds = 7.7; mid = (.01, .005, 0.0); wide = 42.0

    def __init__(s, e):
        s.still = [tag(*q) for q in HIS + THEIRS] + [tag("342am", END, -1.5)] + baize(e)
        for k, (n, p, *_) in enumerate(HIS + THEIRS): s.still += stick(p, WHITE if k < 4 else BRASS, LEANS[k])
        s.still += stick(END, WHITE, LEANS[8])
        s.one, s.two = [(-200, 50)] + [q[1] for q in HIS] + [END], [(-200, -52)] + [q[1] for q in THEIRS] + [END]

    def pull(s, t, t0, n=5, step=.50): return [1.0] + [ease(t0 + step * k, t0 + step * k + .62, t) for k in range(n - 1)]

    def moving(s, t):
        e = s.engine; o = []
        for name, way, t0, mat, seed, hold in (("thread_his", s.one, .55, COTTON, 5, 0.0), ("thread_theirs", s.two, 3.35, SILK, 9, .0)):
            w = s.pull(t, t0); end = t0 + .5 * 3 + .62; q = .9 * math.exp(-max(t - end, 0) * 4.5) * math.sin(6.283 * 11 * t) * (t > end); v, i = K.thread(way[1:], w[1:], seed, .17, .60, (way[0], None), q); v[:, 2] += (.0011 if mat is SILK else 0); e.put(name, v, i); o.append(dict(mesh=name, M=np.eye(4), mat=mat))
        return o

    def camera(s, t): u = t / s.seconds; eye, at = orbit((10.5 - 2.5 * u, 2, 0), .388 * (1 + .10 * ease(-.8, s.seconds + .8, t)), 66, -4 + 3 * u); return dict(eye=eye, at=at, mm=50, fstop=11)
    def light(s, t): return dict(lamp=lamp((.050, .112, .400), (.012, .003, 0), 60, 20.0, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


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
    def __init__(s, e, cue, lines, time_, size=7.0, lead=9.0, top=40.0):
        s.e, s.lines, s.time, s.size, s.lead, s.top = e, [q.split() for q in lines], time_, size, lead, top; s.when = cue["words"]; s.wake = cue["wake"]; s.key = None; n = [len(q) for q in s.lines]; s.first = [s.when[sum(n[:i])] for i in range(len(n))]; assert len(s.when) == sum(n), (s.when, n)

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
    what = ("keys", ["I already have", "the keys and", "won\u2019t be needing", "checking,", "thank you"], "3.35am"); seconds = 5.9; hours = 3 + 35 / 60; mid = (.0, .0, 0.0)

    def __init__(s, e):
        n, lines, tm = s.what; s.root = put(26, -18, -7.0); s.m = Message(e, s.cue, lines, tm, *((6.2, 8.5, 32.0) if n == "keys" else (8.0, 10.2, 40.0))); s.still = phone(e, s.root, s.m.mat()) + watch(e, s.hours, put(-66, -4, 26), 20.0) + [oak(e)]
        for it in s.still:
            if "phone_screen" in it["mesh"]: it["live"] = s.m.live

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-8 + 6 * u, 3, 0), .375 - .008 * u, 55, -5 + 3 * u); return dict(eye=eye, at=at, mm=80, fstop=9, focus=reach(eye, at, (22, 4, 8)))
    def light(s, t): return dict(lamp=lamp((-.215, .120, .340), (-.075, .020, 0), 46, 11.0, t), room=(.022, .024, .028), wall=(.010, .011, .013), ground=(.030, .017, .010))


class OwnerPhoneDays(OwnerPhone): what = ("days", ["at least", "2 or 3 days"], "1.05am"); seconds = 6.7; hours = 1 + 5 / 60


# ---------------------------------------------------------------- one sentence of the judge's, alone on a plain sheet
def paper(at, rot, seed, size=(210, 297), tex="blank", up=0.0, map_=.5, **mat):
    """A plain sheet, its middle at `at` (mm)."""
    n = f"paper_{seed}"; return dict(mesh=n, M=put(*at, rot, up), mat=dict(kind=1, tex=tex, rough=.84, size=size, **mat), map=map_)


def papers(e, *seeds, size=(210, 297), curl=(.9, .7)):
    for k in seeds:
        if f"paper_{k}" not in e.mesh: e.put(f"paper_{k}", *K.leaf(*size, k, curl, .35, step=4.0))


def words(name, at, size, k=.97):
    """An ink picture laid on a sheet: its middle at `at` (mm from the sheet's middle)."""
    w, h = K.inksize(name); W, H = size; return dict(ink="ink_" + name, inkbox=((at[0] - w / 2 + W / 2) / W, (at[1] - h / 2 + H / 2) / H, W / w, H / h))


class Sheet:
    """A plain blank sheet with one line of the judge's on it. The lamp moves along the line."""
    name_, seconds, rot, yaw, dist, sweep, start, end = "decision", 6.1, -3.5, 7.0, .292, (1.1, 4.9), -62, 22
    mid = (.0, .02, 0.0); line_at = (0, 114)

    def __init__(s, e):
        papers(e, 31, 32, 33); x, y = s.line_at; r = math.radians(s.rot); c = (-(x * math.cos(r) - y * math.sin(r)), -(x * math.sin(r) + y * math.cos(r))); s.still = [paper(c, s.rot, 31, up=.35, **words(s.name_, s.line_at, (210, 297))), paper((c[0] + 15, c[1] + 11), s.rot + 7.5, 32)] + [oak(e)]

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-2 + 4 * u, 3, 0), s.dist - .006 * u, 50, s.yaw - 2.5 * u); return dict(eye=eye, at=at, mm=85, fstop=7.1, focus=reach(eye, at, (0, 0, .6)))
    def light(s, t): u = ease(*s.sweep, t); x = s.start + (s.end - s.start) * u; return dict(lamp=lamp((.075, .165, .300), (x * MM, .002 - .002 * u, 0), 25, 5.4, t), room=(.0135, .0150, .0180), wall=(.010, .010, .011), ground=(.030, .017, .010))


class SheetProtect(Sheet): name_, seconds, rot, yaw, dist, sweep, start, end = "protect", 6.9, 4.0, -8.0, .262, (.9, 4.4), -70, 12
class SheetHomicide(Sheet): name_, seconds, rot, yaw, dist, sweep, start, end = "homicide", 5.9, -2.0, 4.0, .280, (.5, 3.2), -60, 26


# ---------------------------------------------------------------- calendar, watch
class Calendar:
    """2.12 A paper calendar. The lamp moves to the 20th."""
    seconds = 5.0; mid = (.0, .0, 0.0)

    def __init__(s, e):
        papers(e, 41, size=K.CAL["size"], curl=(.8, 1.1)); x, y = K.day(20); s.rot = -5.0; r = math.radians(s.rot); c = (-(x * math.cos(r) - y * math.sin(r)), -(x * math.sin(r) + y * math.cos(r))); s.at = lambda n: (c[0] + K.day(n)[0] * math.cos(r) - K.day(n)[1] * math.sin(r), c[1] + K.day(n)[0] * math.sin(r) + K.day(n)[1] * math.cos(r))
        s.still = [paper(c, s.rot, 41, K.CAL["size"], "calendar", .7), paper((c[0] + .5, c[1] - .8), s.rot - .15, 41, K.CAL["size"], up=.35), paper((c[0] - .4, c[1] - 1.5), s.rot + .15, 41, K.CAL["size"]), oak(e)]

    def camera(s, t): u = ease(-.6, s.seconds + .8, t); eye, at = orbit((-10 + 6 * u, 6, 0), .335 - .018 * u, 54, 9 - 4 * u); return dict(eye=eye, at=at, mm=80, fstop=5.6, focus=reach(eye, at, (-2, 2, .8)))
    def light(s, t): u = ease(.7, 4.1, t); a, b = np.array(s.at(8)), np.array(s.at(20)); p = a + (b - a) * u; return dict(lamp=lamp((.095, .150, .320), (p[0] * MM, p[1] * MM, 0), 24, 8.0, t), room=(.0135, .0150, .0180), wall=(.010, .010, .011), ground=(.030, .017, .010))


def watch(e, hours, root, second=0.0):
    m = hours * 60
    def over(n): a = 30 * hours if "watch_hour" in n else 6 * (m % 60) if "watch_minute" in n else second if "watch_second" in n else None; return None if a is None else Rz(-a)
    return things(e, "watch", root, over)


class Dial:
    """2.23 A plain watch. The minute hand goes from five past one to twenty to three: about an hour and a half."""
    seconds = 3.5; a, b = 1 + 5 / 60, 2 + 40 / 60; mid = (.0, .0, 0.0)

    def __init__(s, e):
        papers(e, 31); s.root = put(0, 0, 14); al = watch(e, s.a, s.root); s.still = [it for it in al if not any(k in it["mesh"] for k in ("hour", "minute", "second", "glass"))] + [paper((96, 128), -11, 31), oak(e)]; s.hands = [n for n in e.mesh if n.startswith("watch/") and any(k in n for k in ("hour", "minute", "second", "glass"))]

    def moving(s, t): h = s.a + (s.b - s.a) * ease(.35, 3.3, t); return [it for it in watch(s.engine, h, s.root, 6 * (17 + t * 8.0)) if it["mesh"] in s.hands]
    def camera(s, t): u = t / s.seconds; eye, at = orbit((1, 1, 5), .185 - .004 * u, 58, -10 + 3 * u); return dict(eye=eye, at=at, mm=90, fstop=9, focus=reach(eye, at, (0, 0, 6.3)))
    def light(s, t): return dict(lamp=lamp((-.150, .135, .300), (0, 0, 0), 30, 8.0, t), room=(.022, .024, .028), wall=(.016, .016, .018), ground=(.030, .017, .010))


# ---------------------------------------------------------------- gold pins close to
class TwoPins:
    """3.16 Two gold pins side by side: the blank slip, and 2.40am."""
    seconds = 3.8; mid = (.0, .0, 0.0)

    def __init__(s, e):
        s.still = [tag("blank_b", (-26, 7), -2.6), tag("240am", (24, 4.5), 2.0)] + stick((-26, 7), BRASS, (4, 4)) + stick((24, 4.5), BRASS, (3, -5)) + baize(e)
        v, i = K.thread([(-26, 7), (24, 4.5)], [1.0, 1.0, 1.0], 9, .17, .52, ((-150, 1), (88, 34))); v[:, 2] += .0011; e.put("thread_pair", v, i); s.still.append(dict(mesh="thread_pair", M=np.eye(4), mat=SILK))

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-3 + 4 * u, 1, 3), .262, 47, -9 + 4 * u); return dict(eye=eye, at=at, mm=80, fstop=7.1, focus=reach(eye, at, (0, 0, 2)))
    def light(s, t): return dict(lamp=lamp((.120, .125, .300), (.004, .002, 0), 36, 11.0, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


# ---------------------------------------------------------------- three phones
def face(e, name, rgb, top=1.25, foot=.75):
    """A plain lit face: no words, no signs."""
    if name not in e.tx: g = np.linspace(top, foot, 64, dtype=np.float32)[:, None, None]; e.tx[name] = e.tex(np.clip(K.P.srgb(np.clip(np.ones((64, 32, 3), np.float32) * g * np.array(rgb, np.float32), 0, 1)) * 255 + .5, 0, 255).astype(np.uint8), srgb=True)
    return name


class ThreePhones:
    """3.08 Three plain phones in a row wake one after another, a call each: his in white, the two others' in gold."""
    seconds = 8.6; mid = (.0, .0, 0.0); wide = 46.0; PLACES = [(-98, 2, 5.0), (2, -3, -3.0), (101, 4, -7.0)]; lit = [("white", (.52, .60, .64)), ("gold", (.86, .47, .12)), ("gold", (.86, .47, .12))]

    def __init__(s, e):
        s.still = [oak(e)]
        for k, (x, y, r) in enumerate(s.PLACES):
            on = s.lit[k]; ph = phone(e, put(x, y, r), dict(kind=5, tex=face(e, "face_" + on[0], on[1]), rough=.11, spec=.045))
            for it in ph:
                if "phone_screen" in it["mesh"]: it["live"] = lambda t, k=k: dict(glow=s.up(t, s.cue["on"][k]))
            s.still += ph

    @staticmethod
    def up(t, a): return ease(a, a + .22, t) * (1 + .12 * math.exp(-max(t - a - .22, 0) * 4))
    def camera(s, t): u = ease(-1.0, s.seconds + 1.0, t); eye, at = orbit((-16 + 26 * u, 4, 0), .470, 40, -9 + 6 * u); return dict(eye=eye, at=at, mm=48, fstop=5.6, focus=reach(eye, at, (0, -8, 8)))
    def light(s, t): return dict(lamp=lamp((-.100, .170, .420), (.0, .010, 0), 52, 13.0, t), room=(.022, .024, .028), wall=(.016, .016, .018), ground=(.030, .017, .010))


# ---------------------------------------------------------------- the twelve pages
class Twelve:
    """4.00 Twelve pages, closed, squared up, the blank back page up. The chapter's name."""
    seconds = 5.5; mid = (.0, .0, 0.0)

    def __init__(s, e):
        papers(e, 51, curl=(.5, .4)); r = np.random.default_rng(5); s.still = []
        for k in range(12): top = k == 11; s.still.append(paper((10 + r.uniform(-.5, .5) * (not top), 96 + r.uniform(-.7, .7) * (not top)), 9 + r.uniform(-.25, .25) * (not top), 51, up=.32 * k, map_=.5 if top else 1.5, **(words("father", (-8, -88), (210, 297)) if top else {})))
        s.still += [oak(e)]

    def camera(s, t): u = ease(-.8, s.seconds + .8, t); eye, at = orbit((8, 1, 0), .430 - .015 * u, 33, -14 + 3 * u); return dict(eye=eye, at=at, mm=62, fstop=8, focus=reach(eye, at, (10, 6, 4)))
    def light(s, t): return dict(lamp=lamp((-.160, -.215, .345), (.004, .004, 0), 46, 8.0, t), room=(.022, .024, .028), wall=(.016, .016, .018), ground=(.030, .017, .010))


# ---------------------------------------------------------------- his police photograph, once
LOOK = dict(sat=1.18, lift=.018, con=.22)                                # how every table shot is printed
CUST = (40.0, 40.0 * 1944 / 1674); EDGE = 3.2; WHITE_AT = 1.25            # the picture on its paper, its white border (mm); the light that shows as white


def custody_print():
    """out/archive/photos/day_custody_wmp.jpg as a small print: under the lamp's full light it shows its own colours, nothing changed."""
    if not (K.P.TEX / "custody.npy").exists():
        a = cv2.imread(str(K.P.ROOT / "out/archive/photos/day_custody_wmp.jpg")); a = cv2.resize(a, (1128, round(1128 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; L = F.untone(a, **LOOK) / 2.0 ** -1 / (WHITE_AT * 2); res = a.shape[1] / CUST[0]; e = round(EDGE * res); o = np.empty((a.shape[0] + 2 * e, a.shape[1] + 2 * e, 3), np.float32); o[:] = (.90, .885, .85); o[e:-e, e:-e] = np.where(L > .85, .85 + .15 * (1 - np.exp(-(L - .85) / .15)), L); np.save(K.P.TEX / "custody.npy", o.astype(np.float16)); print("custody print", o.shape, "brightest %.2f" % L.max())
    return np.load(K.P.TEX / "custody.npy")


class Custody:
    """3.20 His police photograph as it is: a small print on paper, one among others on the green cloth, at the edge of the light. The camera
    slides past it. Nothing lies on it, nothing is pinned to it."""
    seconds = 6.1; mid = (.0, .0, 0.0); wide = 44.0

    def __init__(s, e):
        size = (CUST[0] + 2 * EDGE, CUST[1] + 2 * EDGE)
        if "custody" not in e.tx: e.tx["custody"] = e.tex(custody_print())
        if "print_c" not in e.mesh: e.put("print_c", *K.leaf(*size, 77, (.5, .4), .12, step=1.5))
        papers(e, 31, 51); papers(e, 61, size=(148, 105), curl=(.8, .6)); papers(e, 62, size=(105, 74), curl=(.7, .5))
        s.still = [dict(mesh="print_c", M=put(66, -18, -6.5), mat=dict(kind=1, tex="custody", rough=.60, size=size), map=.3), paper((-52, -28), 7.0, 61, (148, 105)), paper((-118, 34), -14, 62, (105, 74), up=1.6, base=(.86, .66, .42)), tag("335am", (26, 60), 3.0), tag("1250am", (-32, 64), -3.0)] + stick((26, 60), WHITE, (4, -4)) + stick((-32, 64), WHITE, (-5, 3)) + baize(e)

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-26 + 44 * u, 2, 0), .385, 58, -4); return dict(eye=eye, at=at, mm=55, fstop=8, focus=reach(eye, at, (0, 0, .5)))
    def light(s, t): return dict(lamp=lamp((-.090, .145, .360), (-.048, .004, 0), 43, 11.5, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


# ---------------------------------------------------------------- the small screen that is turned away from us
class Monitor:
    """4.02 The far end of the table: a small plain screen, its back to us, is switched on. Only its light is seen, on the oak."""
    seconds = 4.8; on = .9; mid = (.03, .05, 0.0); turn = 38.0; wide = 46.0

    def __init__(s, e):
        if "mon" not in e.mesh: e.put("mon", *K.block(236, 15, 142, 1.6)); e.put("mon_foot", *K.block(92, 74, 5, 1.2)); e.put("mon_neck", *K.block(26, 9, 40, .8)); e.put("mon_face", *K.grid(np.stack(np.meshgrid(np.linspace(-112, 112, 3), [0.0], np.linspace(6, 136, 3)), -1).reshape(3, 3, 3).transpose(1, 0, 2) * MM))
        papers(e, 61, size=(148, 105), curl=(.8, .6)); gx, gz = np.meshgrid(np.linspace(-900, 900, 19), np.linspace(-40, 900, 12)); e.put("back_wall", *K.grid(np.stack([gx, gx * 0 + 620, gz], -1) * MM)); s.root = put(58, 70, s.turn); dark = dict(kind=3, base=(.022, .022, .024), rough=.42); up = T3(0, 0, .030) @ Rx(-6)
        s.still = [dict(mesh="mon", M=s.root @ up, mat=dark), dict(mesh="mon_foot", M=s.root, mat=dark), dict(mesh="mon_neck", M=s.root @ T3(0, .006, .002), mat=dark), paper((-128, -18), 12, 61, (148, 105)), dict(mesh="back_wall", M=np.eye(4), mat=dict(kind=3, base=(.30, .29, .27), rough=.9), map=3.0), oak(e)]; M = s.root @ up; s.M = M

    def glow(s, t): a = max(t - s.on, 0); return ease(s.on, s.on + .12, t) * (1 + .5 * math.exp(-a * 9)) * (1 + .035 * math.sin(t * 2.3) + .025 * math.sin(t * 5.1 + 1) + .02 * math.sin(t * 9.7))
    def camera(s, t): u = ease(-.8, s.seconds + .8, t); eye, at = orbit((-6, 70, 42), .760 - .024 * u, 24, -6 + 2 * u); return dict(eye=eye, at=at, mm=50, fstop=5.6, focus=reach(eye, at, (-10, 50, 60)))

    def light(s, t):
        M = s.M; return dict(lamp=lamp((-.220, -.060, .400), (-.135, -.060, 0), 40, 6.0, t), room=(.012, .014, .018), wall=(.010, .011, .013), ground=(.030, .017, .010), screen=dict(at=(M @ np.array([0, .0085, .072, 1]))[:3], normal=M[:3, 1], x=M[:3, 0] * .224, y=M[:3, 2] * .130, rgb=np.array((.62, .86, 1.0)) * 34.0 * s.glow(t)))


SHOTS = {"threads": Threads, "owner_phone": OwnerPhone, "owner_phone_days": OwnerPhoneDays, "sheet_decision": Sheet, "sheet_protect": SheetProtect, "sheet_homicide": SheetHomicide, "calendar": Calendar, "dial": Dial, "two_pins": TwoPins, "three_phones": ThreePhones, "twelve": Twelve, "custody": Custody, "monitor": Monitor}


def shot(name, w, h):
    if (name, w, h) not in _s: c = SHOTS[name]; q = TIMES.get(name, {}); s = _s[name, w, h] = c.__new__(c); s.cue, s.seconds, s.engine, s.name = q, q.get("seconds", c.seconds), engine(w, h), name; s.__init__(engine(w, h))
    return _s[name, w, h]


def draw(name, t, w=1920, h=1080, frame=0, n=14, ev=-1.0): return F.finish(engine(w, h).draw(shot(name, w, h), t, n), frame, ev=ev, glow=.03, **LOOK)


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: a[a.index(k) + 1] if k in a else d; w, h = (int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "list": print("\n".join(f"{k:18s} {TIMES.get(k, {}).get('seconds', c.seconds):5.1f} s  {(c.__doc__ or '').split('.')[0]}" for k, c in SHOTS.items()))
    elif a[0] == "still": F.still(draw(a[1], float(a[2]), w, h, 0, int(opt("--n", 40))), a[3])
    else: t0 = float(opt("--from", 0)); n = int(opt("--n", 14)); F.clip(lambda t, w, h, i: draw(a[1], t, w, h, i, n), float(opt("--to", shot(a[1], w, h).seconds)) - t0, a[2], (w, h), t0)
