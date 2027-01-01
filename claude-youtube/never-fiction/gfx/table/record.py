"""Every shot of the evidence table, by the name it has in the shot plan. One lamp over an old table: dark oak, and green baize where
pins can stand. The lamp is the only light until the film lets go of him (gold_page); from there on a window nobody had noticed.

    <gfx python> gfx/table/record.py final <shot id, as 0.02a>      # out/clips/<id>.mp4: 1920x1080, as long as design/shotplan.json says and one second more
    <gfx python> gfx/table/record.py still <shot> T out.png [--size 1920x1080] [--n 40]
    <gfx python> gfx/table/record.py clip  <shot> out.mp4   [--size 1920x1080] [--n 16] [--step 4] [--from 0] [--to SECONDS]
    <gfx python> gfx/table/record.py list

A shot is a class: still = what lies there, moving(t) = what moves, camera(t), light(t), seconds (the plan's length, if it has one).
Where only the camera and the light move, and slowly, every 4th frame is drawn and the ones between are made from their two neighbours,
turned to their own camera through the table's plane (Between); quick(t) says when something moves too fast for that.
"""
import json
import math
import subprocess
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parents[2] / "edit")]
import halo  # noqa: E402
import film as F  # noqa: E402
import kit as K  # noqa: E402
import chat as C  # noqa: E402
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
WHITE, BRASS = dict(kind=3, base=(.70, .69, .65), rough=.58, spec=.03), dict(kind=3, base=(.86, .44, .065), rough=.55, spec=.035)   # matt heads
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


def drive(at, mat, tilt, t, t0, high=150.0, fall=.25):
    """The same pin going in: it comes straight down, stands at t0 and trembles out."""
    a = t - t0
    if a < -fall: return []
    q = .5 * math.exp(-11 * max(a, 0)) * math.sin(2 * math.pi * 9 * max(a, 0)) * 9; return stick(at, mat, (tilt[0] + q, tilt[1] - .6 * q), high * (1 - (1 + a / fall) ** 2) if a < 0 else 0.0)


# ---------------------------------------------------------------- the record: pins and thread
HIS = [("1022pm", (-112, 58), -2.2), ("1250am", (-66, 53.5), 1.6), ("105am", (-20, 57), -1.0), ("335am", (47, 52), 2.4, 11.5)]
THEIRS = [("blank_a", (-98, -43), 1.8), ("blank_b", (-52, -49), -2.6), ("220am", (-6, -44), 1.1), ("blank_c", (40, -50), -1.7)]
END = (82, 6)
LEANS = [(-5, 4), (3, -6), (-4, -3), (5, 5), (2, -5), (-6, 2), (4, 4), (-3, -5), (-4, 6)]


class Threads:
    """3.22 The whole record from above: his acts on white pins, the others' on gold ones under them. The threads are drawn in, one way
    after another, and both end taut in 3.42. Three gold slips stay blank: nobody has published
    those times."""
    seconds = 5.2; mid = (.01, .005, 0.0); wide = 42.0; begin, step_ = (.30, 2.20), .46
    def quick(s, t): return t < s.begin[1] + 3 * s.step_ + 1.5

    def __init__(s, e):
        s.still = [tag(*q) for q in HIS + THEIRS] + [tag("342am", END, -1.5)] + baize(e)
        for k, (n, p, *_) in enumerate(HIS + THEIRS): s.still += stick(p, WHITE if k < 4 else BRASS, LEANS[k])
        s.still += stick(END, WHITE, LEANS[8])
        s.one, s.two = [(-200, 50)] + [q[1] for q in HIS] + [END], [(-200, -52)] + [q[1] for q in THEIRS] + [END]

    def pull(s, t, t0, n=5): return [1.0] + [ease(t0 + s.step_ * k, t0 + s.step_ * k + .62, t) for k in range(n - 1)]

    def moving(s, t):
        e = s.engine; o = []
        for name, way, t0, mat, seed in (("thread_his", s.one, s.begin[0], COTTON, 5), ("thread_theirs", s.two, s.begin[1], SILK, 9)):
            w = s.pull(t, t0); end = t0 + s.step_ * 3 + .62; q = .9 * math.exp(-max(t - end, 0) * 4.5) * math.sin(6.283 * 11 * t) * (t > end); v, i, fv, fi = K.thread(way[1:], w[1:], seed, .17, .60, (way[0], None), q); v[:, 2] += (.0011 if mat is SILK else 0); e.put(name, v, i); fv[:, 2] += (.0011 if mat is SILK else 0); e.put(name + "_fuzz", fv, fi); o += [dict(mesh=name, M=np.eye(4), mat=mat), dict(mesh=name + "_fuzz", M=np.eye(4), mat=dict(kind=3, base=mat["base"], rough=.8, size=(1, 1)), noshadow=True)]
        return o

    def camera(s, t): u = t / s.seconds; eye, at = orbit((9 - 2.5 * u, 2, 0), .404 * (1 + .10 * ease(-.8, s.seconds + .8, t)), 66, -4.5 + 3.2 * u); return dict(eye=eye, at=at, mm=50, fstop=11)
    def light(s, t): return dict(lamp=lamp((.030, .085, .470), (.012, .003, 0), 52, 27.0, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


class GoldRow(Threads):
    """3.22b Close along the gold row, from its near end. The lamp's head turns from pin to pin, one for each of the four as they are named
    (cue `on`), and the eye goes with it; on "none of them waited till morning" (cue `all`) the light opens, runs on along both threads and
    comes to rest where they meet, on 3.42."""
    seconds = 5.2; mid = (.01, -.005, 0.0); wide = 42.0; quick = None; step = 2; n = 24; level = 3.0; slide = .34; run = 1.55

    def __init__(s, e): Threads.__init__(s, e); s.still = s.still + Threads.moving(s, 99.0)
    def moving(s, t): return []

    def spot(s, t):
        """Where the lamp looks (mm), and how far it has opened."""
        k = sum(ease(q - s.slide, q, t) for q in s.cue["on"][1:]); P = np.array([q[1] for q in THEIRS], float); i = min(int(k), 2); return P[i] + (P[i + 1] - P[i]) * (k - i) + (0, -6), ease(s.cue["all"] - .15, s.cue["all"] + s.run, t)

    def camera(s, t):
        u = t / s.seconds; p, o = s.spot(t); a = np.array((-39 + 11 * u, -47, 3)); a = a + (np.array((74, 1, 3)) - a) * o; eye, at = orbit(a, .248 + .064 * o, 29 + 21 * o, -40 + 3.2 * u + 22 * o); f = lambda q: reach(eye, at, (*q, 5)); return dict(eye=eye, at=at, mm=50, fstop=7.1 + 4 * o, focus=f(p) * (1 - o) + f((84, 4)) * o)

    def light(s, t):
        p, o = s.spot(t); p = p * (1 - o) + np.array((88, 4)) * o; a = ease(s.cue["on"][0] - .30, s.cue["on"][0] + .05, t); w = math.sin(math.pi * o)
        return dict(lamp=lamp((-.030 + .050 * o, .050, .400), (p[0] * MM, p[1] * MM, 0), 23.5 + 6.5 * o + 5.0 * w, (34.0 + 2 * o) * a, t), room=tuple(13.0 * q * k for q, k in zip(ROOM, (.86, 1.0, 1.12))), wall=(.055, .052, .048), ground=(.010, .020, .013))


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


def phone(e, root, screen=None):
    """A phone on `root`. Round a screen with marks on it (chat.py) the black glass is calmer: its rounded edge does not glitter."""
    calm = dict(NAMES["phone glass"], rough=.05, spec=.022); return [dict(it, mat=screen or NAMES["phone glass"]) if "phone_screen" in it["mesh"] else dict(it, mat=calm) if screen and "press" in screen and it["mat"] is NAMES["phone glass"] else it for it in things(e, "phone", root)]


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


def cloth(e, at, rot, size=(150, 130)):
    """A corner of the green cloth on the oak: a loose piece, as thick as felt is."""
    if "cloth" not in e.mesh: a, b = K.slab(*size, 1.3); e.put("cloth", *a); e.put("cloth_edge", *b)
    M = put(*at, rot); return [dict(mesh="cloth", M=M, mat=dict(kind=6, tex="felt", tex2="felt_n", size=(size[0] / 64, size[1] / 64)), map=.36), dict(mesh="cloth_edge", M=M, mat=dict(kind=3, base=(.0075, .0185, .0130), rough=.95, spec=.01), map=.6)]


class OwnerPhone:
    """0.02, 2.22 The owner's phone, face up on the dark oak, and on it the chat with his own words. The camera begins over the whole phone and
    goes down to the last message; the phone shakes once as it arrives."""
    mode, seconds, run, span, foot = "keys", 4.9, (.10, 4.10), (178, 69), -41.5; mid = (.0, .0, 0.0); step = 1; n = 24; grain, halo = .5, .60; AT = (0, 0, -6.0)      # run: when the camera goes; span: how much of the table it sees from top to bottom, first and last (mm)

    def __init__(s, e): s.m = C.Chat(e, s.mode, s.cue); s.still = cloth(e, (-118, 84), 17.0) + [oak(e)]
    def quick(s, t): return True

    def root(s, t):
        a = t - s.m.msg; k = ease(0, .03, a) * (1 - ease(.19, .25, a)); u = np.clip(a / .25, 0, 1); x, y, r = s.AT
        return put(x + .62 * u + .17 * k * math.sin(t * 190), y - .36 * u + .14 * k * math.sin(t * 226 + 1), r - .75 * u + .22 * k * math.sin(t * 205 + 2))

    def moving(s, t): return [dict(q, mat={**s.m.mat(), **s.m.live(t)}) if "phone_screen" in q["mesh"] else dict(q, mat=dict(q["mat"], rough=.05, spec=.022)) if q["mat"] is NAMES["phone glass"] else q for q in phone(s.engine, s.root(t))]

    def go(s, t):
        """0..1: an even way with soft ends, then only a breath further."""
        a, b = s.run; p, q = .7, .9; f = lambda x: 0 if x < 0 else x * x / (2 * p) if x < p else x - p / 2; L = b - a; top = L - p / 2 - q / 2; x = t - a; return (f(x) if x < L - q else top - (max(L - x, 0)) ** 2 / (2 * q)) / top + .010 * max(t - b + .6, 0)

    def camera(s, t):
        u = s.go(t); w = s.span[0] * (s.span[1] / s.span[0]) ** u; v = (w - s.span[1]) / (s.span[0] - s.span[1]); el = 66 - 12 * v; r = math.radians(s.AT[2]); d = w * math.sin(math.radians(el)) / (20.25 / 80) * MM; a = ((1 - v) * -s.foot * math.sin(r), 1.5 * v + (1 - v) * s.foot * math.cos(r), 7)
        eye, at = orbit(a, d, el, s.AT[2] * .85 - 7.0 * v); return dict(eye=eye, at=at, mm=80, fstop=12 + 34 * (1 - v), focus=reach(eye, at, (a[0], a[1], 8)))

    def light(s, t): return dict(lamp=lamp((.063, .281, .330), (.000, .020, 0), 52, 9.5, t, radius=.034), room=(.022, .024, .028), wall=(.010, .011, .013), ground=(.030, .017, .010), even=0.0, screen=s.m.light(s.root(t), t))


class OwnerPhoneDays(OwnerPhone): mode, seconds, run, span = "days", 6.3, (.10, 4.3), (178, 84)


# ---------------------------------------------------------------- one sentence of the judge's, alone on a plain sheet
def paper(at, rot, seed, size=(210, 297), tex="blank", up=0.0, map_=.5, **mat):
    """A plain sheet, its middle at `at` (mm)."""
    n = f"paper_{seed}"; return dict(mesh=n, M=put(*at, rot, up), mat=dict(kind=1, tex=tex, rough=.84, size=size, **mat), map=map_)


def papers(e, *seeds, size=(210, 297), curl=(.9, .7)):
    for k in seeds:
        if f"paper_{k}" not in e.mesh: e.put(f"paper_{k}", *K.leaf(*size, k, curl, .35, step=4.0))


def words(name, at, size, k=.97):
    """An ink picture laid on a sheet: its middle at `at` (mm from the sheet's middle)."""
    w, h = K.inksize(name); W, H = size; return dict(press=.9 if name == "pages" else 0.0, ink="ink_" + name, inkbox=((at[0] - w / 2 + W / 2) / W, (at[1] - h / 2 + H / 2) / H, W / w, H / h))


class Sheet:
    """A plain blank sheet with one line of the judge's on it. The lamp moves along the line."""
    name_, seconds, rot, yaw, dist, sweep, start, end = "decision", 6.1, -3.5, 7.0, .292, (1.1, 4.9), -62, 22
    mid = (.0, .02, 0.0); line_at = (0, 114)

    def __init__(s, e):
        papers(e, 31, 32, 33); x, y = s.line_at; r = math.radians(s.rot); c = (-(x * math.cos(r) - y * math.sin(r)), -(x * math.sin(r) + y * math.cos(r))); s.still = [paper(c, s.rot, 31, up=.35, **words(s.name_, s.line_at, (210, 297))), paper((c[0] + 15, c[1] + 11), s.rot + 7.5, 32)] + [oak(e)]

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-2 + 4 * u, 3, 0), s.dist + .002 - .008 * u, 50, s.yaw + .3 - 3 * u); return dict(eye=eye, at=at, mm=85, fstop=7.1, focus=reach(eye, at, (0, 0, .6)))
    def light(s, t): u = ease(*s.sweep, t); x = s.start + (s.end - s.start) * u; return dict(lamp=lamp((.075, .165, .300), (x * MM, .002 - .002 * u, 0), 25, 5.4, t), room=(.0135, .0150, .0180), wall=(.010, .010, .011), ground=(.030, .017, .010))


class SheetProtect(Sheet): name_, seconds, rot, yaw, dist, sweep, start, end = "protect", 6.9, 4.0, -8.0, .262, (.9, 4.4), -70, 12
class SheetHomicide(Sheet): name_, seconds, rot, yaw, dist, sweep, start, end = "homicide", 5.9, -2.0, 4.0, .280, (1.35, 3.7), -60, 26


# ---------------------------------------------------------------- calendar, watch
class Calendar:
    """2.12 A paper calendar. Day after day is struck off in pencil, and the lamp goes along, until only the 20th is left in its light."""
    seconds = 5.0; mid = (.0, .0, 0.0); step = 1; n = 20

    def __init__(s, e):
        papers(e, 41, size=K.CAL["size"], curl=(.8, 1.1)); x, y = K.day(20); s.rot = -5.0; r = math.radians(s.rot); c = (-(x * math.cos(r) - y * math.sin(r)), -(x * math.sin(r) + y * math.cos(r))); s.at = lambda n: (c[0] + K.day(n)[0] * math.cos(r) - K.day(n)[1] * math.sin(r), c[1] + K.day(n)[0] * math.sin(r) + K.day(n)[1] * math.cos(r))
        s.still = [paper(c, s.rot, 41, K.CAL["size"], "calendar", .7, ink="none", inkbox=(0, 0, 1, 1)), paper((c[0] + .5, c[1] - .8), s.rot - .15, 41, K.CAL["size"], up=.35), paper((c[0] - .4, c[1] - 1.5), s.rot + .15, 41, K.CAL["size"]), oak(e)]; s.still[0]["live"] = s.pencil; s.now = None; w, f, r_ = s.cue["weeks"], s.cue["each"], np.random.default_rng(3); s.when = [w[k // 7] + f * (k % 7) + r_.uniform(-.03, .03) for k in range(19)]

    def quick(s, t): return s.when[0] - .1 < t < s.when[-1] + .3
    def pencil(s, t):
        d = tuple(round(float(np.clip((t - a) / .13, 0, 1)), 2) for a in s.when)
        if d != s.now:
            if s.now is not None: s.tx.release()
            s.now = d; s.tx = s.engine.tex(K.strokes(12, d)[..., None])
        return dict(ink=s.tx)

    def camera(s, t): u = ease(-.6, s.seconds + .8, t); eye, at = orbit((-11 + 8 * u, 6, 0), .338 - .020 * u, 54, 9 - 4 * u); return dict(eye=eye, at=at, mm=80, fstop=5.6, focus=reach(eye, at, (-2, 2, .8)))
    def light(s, t): u = ease(.5, s.when[-1] + .5, t); a, b = np.array(s.at(4)), np.array(s.at(20)); p = a + (b - a) * u; return dict(lamp=lamp((.095, .150, .320), (p[0] * MM, p[1] * MM, 0), 24 - 5.5 * ease(s.when[-1] + .1, s.when[-1] + 1.0, t), 8.0, t), room=(.0135, .0150, .0180), wall=(.010, .010, .011), ground=(.030, .017, .010))


def watch(e, hours, root, second=0.0):
    m = hours * 60
    def over(n): a = 30 * hours if "watch_hour" in n else 6 * (m % 60) if "watch_minute" in n else second if "watch_second" in n else None; return None if a is None else Rz(-a)
    return things(e, "watch", root, over)


# ---------------------------------------------------------------- gold pins close to
class TwoPins:
    """3.16 Two gold pins go in side by side: on the blank slip, and on 2.40am. The gold thread runs on to each and tightens."""
    seconds = 3.8; mid = (.0, .0, 0.0); n = 20; level = 3.0
    def quick(s, t): return s.cue["pins"][0] - .3 < t < s.cue["pins"][1] + 1.9

    def __init__(s, e):
        s.still = [tag("blank_b", (-26, 7), -2.6), tag("240am", (24, 4.5), 2.0)] + baize(e)

    def moving(s, t):
        a, b = s.cue["pins"]; o = drive((-26, 7), BRASS, (4, 4), t, a) + drive((24, 4.5), BRASS, (3, -5), t, b); run = lambda q: ease(q + .12, q + .55, t); tight = lambda q: ease(q + .50, q + .92, t)
        z = lambda q: .8 * math.exp(-max(t - q - .92, 0) * 5) * math.sin(6.283 * 11 * t) * (t > q + .92); upto = .02 + .53 * run(a) + .45 * run(b)
        v, i, fv, fi = K.thread([(-26, 7), (24, 4.5)], [tight(a), tight(b)], 9, .15, .44, ((-120, 2), None), z(b) if t > b else z(a), held=(ease(a + .45, a + .7, t), ease(b + .45, b + .7, t)), upto=min(upto, 1.0)); v[:, 2] += .0006; fv[:, 2] += .0006; s.engine.put("thread_pair", v, i); s.engine.put("thread_fuzz", fv, fi); return o + [dict(mesh="thread_pair", M=np.eye(4), mat=SILK), dict(mesh="thread_fuzz", M=np.eye(4), mat=dict(kind=3, base=SILK["base"], rough=.8, size=(1, 1)), noshadow=True)]

    def camera(s, t): u = t / s.seconds; eye, at = orbit((-3.5 + 5 * u, 1, 3), .262, 47, -9 + 3.6 * u); return dict(eye=eye, at=at, mm=80, fstop=7.1, focus=reach(eye, at, (0, 0, 2)))
    def light(s, t): return dict(lamp=lamp((.085, .075, .370), (.004, .002, 0), 32, 13.5, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


# ---------------------------------------------------------------- three phones
class Call:
    """What a phone shows while somebody calls: a soft disc and slow rings around it, nothing to read. White is his, gold the others'."""
    INK = dict(white=((.036, .050, .060), (.66, .77, .82)), gold=((.060, .030, .0085), (.94, .55, .165)))

    def __init__(s, e, kind, since):
        s.e, s.since, (g, d) = e, since, s.INK[kind]; s.g, s.d = np.array(g, np.float32), np.array(d, np.float32); s.tx = None; w, h = 264, 568; y, x = np.mgrid[0:h, 0:w].astype(np.float32); s.r = np.hypot(x - w / 2 + .5, y - h * .33) / w * K.SCREEN[0]; s.fall = (1.15 - .5 * y / h)[..., None]
        s.low = [np.hypot(x - w * q, y - h * .84) / w * K.SCREEN[0] for q in (.28, .72)]; s.disc = lambda r, q, soft=.35: np.clip((q - r) / soft + .5, 0, 1)

    def live(s, t):
        a = max(t - s.since, 0); k = .88 * s.disc(s.r, 12.0) + .10 * np.exp(-((s.r - 12) / 9) ** 2) * (s.r > 12)
        for j in range(3): p = (a / 2.1 + j / 3) % 1.0; k = k + .17 * (1 - p) ** 1.3 * min(a * 1.5, 1) * np.exp(-((s.r - 12 - 17 * p) / .55) ** 2)
        k = k + .30 * s.disc(s.low[0], 5.2) + .30 * (s.disc(s.low[1], 5.2) - s.disc(s.low[1], 4.3)); o = s.g * s.fall + s.d * k[..., None]
        if s.tx: s.tx.release()
        s.tx = s.e.tex((np.clip(K.P.srgb(np.clip(o, 0, 1)) * 255 + .5, 0, 255)).astype(np.uint8), srgb=True); return dict(tex=s.tx, glow=1.55 * ease(s.since, s.since + .22, t) * (1 + .12 * math.exp(-max(a - .22, 0) * 4)))


class ThreePhones:
    """3.08 Three plain phones in a row wake one after another, and each calls: his in a cool light, the two others' in a warm one. Each is answered."""
    seconds = 9.0; mid = (.0, .0, 0.0); wide = 46.0; step = 1; n = 18; level = 7.8; PLACES = [(-83, 2, 3.5), (1, -3, -2.0), (85, 3, -4.5)]; grain = .5

    def __init__(s, e):
        s.still, s.calls = [oak(e)], []
        for k, (x, y, r) in enumerate(s.PLACES):
            ph = phone(e, put(x, y, r), dict(C.Chat.mat(None), press=.45)); c = C.Screen(e, "call_cool" if k == 0 else "call_warm", "answer=1.450", LONG["three_phones"] + 1.2 - s.cue["on"][k], s.cue["on"][k]); s.calls.append((c, put(x, y, r)))
            for it in ph:
                if "phone_screen" in it["mesh"]: it["live"] = c.live
            s.still += ph

    def camera(s, t): u = ease(-1.0, s.seconds + 1.0, t); eye, at = orbit((-9 + 17 * u, -1, 0), .408 - .018 * u, 47, -11 + 6 * u); return dict(eye=eye, at=at, mm=48, fstop=8, focus=reach(eye, at, (0, 0, 8)))
    def light(s, t): return dict(lamp=lamp((-.285, .170, .440), (.006, .020, 0), 78, 33.0, t), room=(.062, .066, .076), wall=(.016, .016, .018), ground=(.030, .017, .010))


# ---------------------------------------------------------------- the twelve pages
class Twelve:
    """4.00 Twelve pages: the last ones are laid on, one after another, and then they lie there closed, the blank back page up. The
    chapter's name."""
    seconds = 5.5; mid = (.0, .0, 0.0); n = 20; level = 1.5; LAID = (.0, .30, .62, 1.0); wide = 52.0
    def quick(s, t): return t < s.LAID[-1] + .75

    def __init__(s, e):
        papers(e, 51, curl=(.18, .14)); e.put("edge_12", *K.skirt(209.6, 296.6, 1.05)); r = np.random.default_rng(5); s.still = []; s.last = []
        for k in range(12): top = k == 11; (s.still if k < 8 else s.last).append(paper((10 + r.uniform(-.5, .5) * (not top), 96 + r.uniform(-.7, .7) * (not top)), 9 + r.uniform(-.25, .25) * (not top), 51, up=.13 * k, map_=.5 if k in (7, 11) else 1.5, **(words("pages", (-8, -88), (210, 297)) if top else {})))
        s.still += [dict(mesh="edge_12", M=put(10, 96, 9), mat=dict(kind=3, base=(.66, .64, .58), rough=.85), map=1.0), oak(e)]

    def moving(s, t):
        o = []
        for k, (it, a) in enumerate(zip(s.last, s.LAID)):
            p = (t - a) / .62
            if p <= 0: continue
            q = (1 - min(p, 1)) ** 2.2; w = (1 - min(p, 1)) ** 1.5; o.append(dict(it, M=T3(.300 * q, -.085 * q, .050 * w) @ it["M"] @ Rz((9 - 5 * (k % 2)) * q) @ Ry(-4.0 * w)))
        return o

    def camera(s, t): u = ease(-.8, s.seconds + .8, t); eye, at = orbit((6.5 - 1.5 * u, 4, 0), .462 - .028 * u, 45, -12.5 + 3.4 * u); return dict(eye=eye, at=at, mm=62, fstop=8, focus=reach(eye, at, (8, 6, 4)))
    def light(s, t): return dict(lamp=lamp((-.160, -.215, .345), (.004, .004, 0), 46, 8.0, t), room=(.022, .024, .028), wall=(.016, .016, .018), ground=(.030, .017, .010))


# ---------------------------------------------------------------- his police photograph, once
LOOK = dict(sat=1.18, lift=.018, con=.22)                                # how every table shot is printed
CUST = (40.0, 40.0 * 1944 / 1674); EDGE = 3.2; WHITE_AT = 1.25            # the picture on its paper, its white border (mm); the light that shows as white


def custody_print():
    """out/archive/photos/day_custody_wmp.jpg as a small print: under the lamp's full light it shows its own colours, nothing changed."""
    if not (K.P.TEX / "custody.npy").exists():
        a = cv2.imread(str(K.P.ROOT / "out/archive/photos/day_custody_wmp.jpg")); a = cv2.resize(a, (1128, round(1128 * a.shape[0] / a.shape[1])), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; L = F.untone(a, **LOOK) / 2.0 ** -1 / (WHITE_AT * 2); res = a.shape[1] / CUST[0]; e = round(EDGE * res); o = np.empty((a.shape[0] + 2 * e, a.shape[1] + 2 * e, 3), np.float32); o[:] = (.74, .73, .70); o[e:-e, e:-e] = np.where(L > .85, .85 + .15 * (1 - np.exp(-(L - .85) / .15)), L); np.save(K.P.TEX / "custody.npy", o.astype(np.float16)); print("custody print", o.shape, "brightest %.2f" % L.max())
    return np.load(K.P.TEX / "custody.npy")


class Custody:
    """3.20 His police photograph as it is: a small print on paper under the row of his own times, at the edge of the light. The slip of
    his last booking is pushed in under the lamp, above it. Nothing lies on the photograph, nothing is pinned to it, no thread crosses it."""
    seconds = 1.9; mid = (.0, .0, 0.0); wide = 44.0; step = 1; n = 20

    def __init__(s, e):
        size = (CUST[0] + 2 * EDGE, CUST[1] + 2 * EDGE)
        if "custody" not in e.tx: e.tx["custody"] = e.tex(custody_print())
        if "print_c" not in e.mesh: e.put("print_c", *K.leaf(*size, 77, (.5, .4), .12, step=1.5))
        papers(e, 61, size=(148, 105), curl=(.8, .6)); papers(e, 62, size=(105, 74), curl=(.7, .5)); row = [("1022pm", (-148, 40), -2.2), ("1250am", (-99, 36), 1.6), ("105am", (-50, 41), -1.0), ("335am", (1, 37), 2.0)]
        s.still = [dict(mesh="print_c", M=put(56, -27, -6.5), mat=dict(kind=1, tex="custody", rough=.60, size=size), map=.3), paper((-150, -108), 8.0, 61, (148, 105)), paper((-176, -52), -17, 62, (105, 74), up=1.6, base=(.74, .58, .40))] + [tag(*q) for q in row[:3]] + baize(e); s.slip = tag(*row[3])
        for (n, q, _), l in zip(row[:3], LEANS): s.still += stick(q, WHITE, l)
        v, i, fv, fi = K.thread([q for _, q, _ in row[:3]] + [(140, 62)], [1.0] * 4, 5, .17, .44, ((-230, 44), None)); e.put("thread_row", v, i); e.put("thread_row_fuzz", fv, fi); s.still += [dict(mesh="thread_row", M=np.eye(4), mat=COTTON), dict(mesh="thread_row_fuzz", M=np.eye(4), mat=dict(kind=3, base=COTTON["base"], rough=.8, size=(1, 1)), noshadow=True)]

    def moving(s, t): q = (1 - np.clip((t - s.cue["slip"]) / .95, 0, 1)) ** 3; return [dict(s.slip, M=T3(.150 * q, .008 * q, .0002) @ s.slip["M"] @ Rz(-13 * q))]
    def camera(s, t): u = t / s.seconds; eye, at = orbit((-9 + 17 * u, 2, 0), .385, 57, -5.5 + 1.5 * u); return dict(eye=eye, at=at, mm=55, fstop=8, focus=reach(eye, at, (30, 0, .5)))
    def light(s, t): return dict(lamp=lamp((-.010, .100, .440), (.004, .008, 0), 46, 23.0, t), room=ROOM, wall=(.055, .048, .040), ground=(.010, .020, .013))


# ---------------------------------------------------------------- the small screen that is turned away from us
class Monitor:
    """4.02 The far end of the table: a small plain screen, its back to us, is switched on. Only its light is seen, on the oak."""
    seconds = 4.8; on = .9; mid = (.03, .05, 0.0); turn = 38.0; wide = 46.0

    def __init__(s, e):
        if "mon" not in e.mesh: e.put("mon", *K.block(236, 15, 142, 1.6)); e.put("mon_foot", *K.block(92, 74, 5, 1.2)); e.put("mon_neck", *K.block(26, 9, 40, .8)); e.put("mon_face", *K.grid(np.stack(np.meshgrid(np.linspace(-112, 112, 3), [0.0], np.linspace(6, 136, 3)), -1).reshape(3, 3, 3).transpose(1, 0, 2) * MM))
        papers(e, 61, size=(148, 105), curl=(.8, .6)); gx, gz = np.meshgrid(np.linspace(-900, 900, 19), np.linspace(-40, 900, 12)); e.put("back_wall", *K.grid(np.stack([gx, gx * 0 + 620, gz], -1) * MM)); s.root = put(58, 70, s.turn); dark = dict(kind=3, base=(.022, .022, .024), rough=.42); up = T3(0, 0, .030) @ Rx(-6)
        s.still = [dict(mesh="mon", M=s.root @ up, mat=dark), dict(mesh="mon_foot", M=s.root, mat=dark), dict(mesh="mon_neck", M=s.root @ T3(0, .006, .002), mat=dark), paper((-128, -18), 12, 61, (148, 105)), dict(mesh="back_wall", M=np.eye(4), mat=dict(kind=3, base=(.30, .29, .27), rough=.9), map=3.0), oak(e)]; M = s.root @ up; s.M = M

    def glow(s, t): a = max(t - s.on, 0); return ease(s.on, s.on + .12, t) * (1 + .5 * math.exp(-a * 9)) * (1 + .035 * math.sin(t * 2.3) + .025 * math.sin(t * 5.1 + 1) + .02 * math.sin(t * 9.7))
    def camera(s, t): u = ease(-.8, s.seconds + .8, t); eye, at = orbit((-6, 70, 42), .775 - .048 * u, 24, -3.6 - 3.4 * u); return dict(eye=eye, at=at, mm=50, fstop=5.6, focus=reach(eye, at, (-10, 50, 60)))

    def light(s, t):
        M = s.M; return dict(lamp=lamp((-.220, -.060, .400), (-.075, -.035, 0), 60, 8.5, t), room=(.044, .050, .061), wall=(.010, .011, .013), ground=(.030, .017, .010), screen=dict(at=(M @ np.array([0, .0085, .072, 1]))[:3], normal=M[:3, 1], x=M[:3, 0] * .224, y=M[:3, 2] * .130, rgb=np.array((.62, .86, 1.0)) * 34.0 * s.glow(t)))


class MonitorVoice(Monitor):
    """4.03 The same screen, closer to the oak: his two words and the question are heard, their captions stand in the dark on the right."""
    seconds = 9.0; on = -5.0
    def camera(s, t): u = t / s.seconds; eye, at = orbit((40 + 10 * u, 52, 26), .562 - .008 * u, 20, -11 - 3 * u); return dict(eye=eye, at=at, mm=50, fstop=4.0, focus=reach(eye, at, (-20, 30, 10)))
    def light(s, t): L = Monitor.light(s, t); return dict(L, lamp=lamp((-.220, -.060, .400), (-.060, -.030, 0), 62, 9.0, t), room=(.050, .056, .068))


# ---------------------------------------------------------------- a slip for every headline
class Slips:
    """4.14 One blank slip of paper for every headline that was counted (N, from design/HEADLINES.md) comes down on the oak until they cover
    it. Then the sun gets in, low. The slips of the headlines with her name in them (HERS) stand up a little at one end: they take the gold.
    The two numbers stand here and nowhere else."""
    N, HERS = 174, 29
    seconds = 7.9; n = 12; mid = (.0, .0, .01); wide = 46.0; fall, sun = (.15, 4.5), (5.5, 7.7); size = (26.0, 11.0)

    def __init__(s, e):
        r = np.random.default_rng(12); C = 13; R = -(-s.N // C); x, y = np.meshgrid(np.arange(C) - (C - 1) / 2, np.arange(R) - (R - 1) / 2); x, y = x.ravel(), y.ravel(); far = np.hypot(x / C, y / R) + r.uniform(0, .05, len(x)); k = np.sort(np.argsort(far)[:s.N]); n = s.N
        s.at = np.stack([x[k] * 31.2 + r.uniform(-1.3, 1.3, n) + ((y[k] % 2) > .6) * 5.0, y[k] * 17.4 + r.uniform(-.9, .9, n)], -1); s.rot = np.radians(np.clip(r.normal(0, 3.2, n), -6.5, 6.5)); inner = np.nonzero((np.abs(x[k]) < C / 2 - .6) & (np.abs(y[k]) < R / 2 - .6))[0]
        pick = [int(inner[np.argmin(np.hypot(*(s.at[inner] - (-120, 40)).T))])]
        while len(pick) < s.HERS: d = np.min(np.hypot(s.at[inner][:, None, 0] - s.at[pick][None, :, 0], (s.at[inner][:, None, 1] - s.at[pick][None, :, 1]) * 1.25), 1) * r.uniform(.72, 1.0, len(inner)); pick.append(int(inner[np.argmax(d)]))
        s.hers = np.zeros(n, bool); s.hers[pick] = True; assert s.hers.sum() == s.HERS and n == s.N
        s.t0 = np.empty(n); s.t0[r.permutation(n)] = s.fall[0] + (s.fall[1] - s.fall[0]) * np.linspace(0, 1, n) ** .60; s.dur = r.uniform(.62, .84, n); s.ax = r.uniform(0, 2 * np.pi, n); s.sp = r.uniform(70, 170, n) * r.choice([-1, 1], n); s.way = r.uniform(-34, 34, (n, 2)); s.turn = r.uniform(-60, 60, n); s.bend = r.uniform(.10, .30, n)
        u, v = np.meshgrid(np.linspace(-.5, .5, 11), np.linspace(-.5, .5, 4)); s.u, s.v = u.ravel(), v.ravel(); i = np.arange(44).reshape(4, 11); s.tri = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[:-1, :-1], i[1:, 1:], i[1:, :-1]], -1).reshape(-1); s.still = [oak(e)] + s.more(e)

    def quick(s, t): return t < s.fall[1] + .9
    def more(s, e): return []

    def sheet(s, t):
        """All slips that are in the air or down by now, as one mesh."""
        on = t >= s.t0; p = np.clip((t - s.t0) / s.dur, 0, 1)[on]; n = int(on.sum())
        if not n: return None
        q = 1 - p; z = 250 * q ** 1.25; w = np.radians(s.sp[on]) * q ** 1.35; a = s.rot[on] + np.radians(s.turn[on]) * q; x0, y0 = (s.at[on] + s.way[on] * (q ** 1.5)[:, None]).T; X, Y = s.u * s.size[0], s.v * s.size[1]
        up = np.where(s.hers[on], 7.8, 0.0)[:, None] * (np.clip((s.u + .22) / .72, 0, 1) ** 2)[None] + s.bend[on][:, None] * (2 * s.u[None]) ** 2 + .10
        P = np.stack([np.broadcast_to(X, (n, 44)), np.broadcast_to(Y, (n, 44)), up], -1).astype(float); g = np.gradient(up.reshape(n, 4, 11), axis=2).reshape(n, 44) / (s.size[0] / 10); N = np.stack([-g, g * 0, g * 0 + 1], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
        ax = np.stack([np.cos(s.ax[on]), np.sin(s.ax[on]), 0 * w], -1)[:, None]; c, d = np.cos(w)[:, None, None], np.sin(w)[:, None, None]; spin = lambda V: V * c + np.cross(ax, V) * d + ax * (V * ax).sum(-1, keepdims=True) * (1 - c); P, N = spin(P), spin(N); ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; rot = lambda V: np.stack([V[..., 0] * ca - V[..., 1] * sa, V[..., 0] * sa + V[..., 1] * ca, V[..., 2]], -1); P, N = rot(P), rot(N)
        P += np.stack([x0, y0, z], -1)[:, None]; uv = np.broadcast_to(np.stack([s.u + .5, s.v + .5], -1), (n, 44, 2)); v = np.concatenate([P * MM, N, uv], -1).reshape(-1, 8).astype("f4"); return v, (s.tri[None] + 44 * np.arange(n)[:, None]).ravel().astype("i4")

    def moving(s, t):
        m = s.sheet(t)
        if m is None: return []
        s.engine.put("slips", *m); return [dict(mesh="slips", M=np.eye(4), mat=dict(kind=1, tex="blank", rough=.84, size=(26, 11), base=(.97, .97, .97)))]

    def camera(s, t): u = t / s.seconds; eye, at = orbit((0, 1, 0), .668 - .016 * u, 66, -2 + 3.2 * u); return dict(eye=eye, at=at, mm=50, fstop=6.3, focus=reach(eye, at, (0, 0, 1)))

    def light(s, t):
        g = ease(*s.sun, t); W = Window((-420, -300), (900, 0), (0, 700), 1, 1, -74, 4.8, src=.02); return dict(lamp=lamp((.0, .100, .600), (0, 0, 0), 60, .001, t), room=(.52, .58, .64), wall=(.10, .115, .13), ground=(.030, .017, .010), window=W, gold=np.array((1.0, .52, .135)) * 11.5 * g / W.k, panes=0,
                    screen=dict(at=(-.34, .30, .40), normal=unit3(.34, -.30, -.40), x=np.array((.30, .30, 0)), y=np.array((.14, -.14, .24)), rgb=np.array((.74, .89, 1.0)) * 6.5))


def unit3(*v): v = np.array(v, float); return v / np.linalg.norm(v)


class ThisFilm(Slips):
    """4.15 The last slip comes down: it has this film's own title on it, and no gold. Then the phone beside it lights, and on it is the first
    shot of this film."""
    seconds = 3.4; level = 9.0; n = 24; own, lit = .10, 1.80; OWN = (2, -55, -1.6); fall, sun = (-9.0, -5.0), (-5.0, -4.0); dark = 99.0; root = put(4, -4, 83.0, 2.2)

    def more(s, e):
        ph = phone(e, s.root, dict(kind=5, tex="none", rough=.055, spec=.045)); a = s.lit if s.lit > 0 else ThisFilm.lit - LONG["this_film"]; s.film = C.Film(e, first_shot(), a, seconds=LONG["this_film"] + 1.2 - ThisFilm.lit)      # in 4.16 it goes on where 4.15 was cut
        if not (K.P.TEX / "slip_title.png").exists(): K.own_title()
        e.put("slip_title", *K.leaf(116, 12, 991, (1.0, .3), .2)); x, y = ((s.at - np.array(s.OWN[:2])) @ np.array([[math.cos(math.radians(s.OWN[2])), -math.sin(math.radians(s.OWN[2]))], [math.sin(math.radians(s.OWN[2])), math.cos(math.radians(s.OWN[2]))]])).T; s.hers[(np.abs(x) < 73) & (np.abs(y) < 13)] = False      # none of the raised slips is under it: the gold ones stand elsewhere in this frame
        for it in ph:
            if "phone_screen" in it["mesh"]: it["live"] = s.face
            elif it["mat"] is NAMES["phone glass"]: it["live"] = s.rim
        return ph

    def rim(s, t): return {}
    def face(s, t): o = s.film.live(t); return dict(o, glow=o["glow"] * (1.0 - ease(s.dark, s.dark + .16, t)))
    def quick(s, t): return s.own - .1 < t < s.own + 1.0 or s.lit - .1 < t
    def moving(s, t):
        p = np.clip((t - s.own) / .80, 0, 1); q = 1 - p; x, y, r = s.OWN; o = Slips.moving(s, t)
        return o if t < s.own else o + [dict(mesh="slip_title", M=T3((x + 34 * q ** 1.5) * MM, (y - 40 * q ** 1.5) * MM, (1.1 + 190 * q ** 1.25) * MM) @ Rz(r - 34 * q) @ Rx(58 * q ** 1.3 * math.cos(3.2 * p)) @ Ry(-16 * q ** 1.2), mat=dict(kind=1, tex="slip_title", rough=.84, press=.8, size=(116, 12)))]

    def camera(s, t, more=0.0): u = ease(-.6, LONG["this_film"] + .8, t) + more; eye, at = orbit((5, -13 + 6 * ease(1.3, 3.5, t) + 5 * ease(0, .75, more), 6), .342 - .027 * u, 50, -3.2 - 3.4 * u); return dict(eye=eye, at=at, mm=60, fstop=5.6, focus=reach(eye, at, (4, -4, 10)))


class DarkGlass(ThisFilm):
    """4.16 The phone goes dark. In the black glass there is a gold window; the eye goes to it."""
    seconds = 3.9; dark = .40; n = 64; step = 6; own, lit = -9.0, -4.0
    def quick(s, t): return t < 1.05
    def rim(s, t): return dict(spec=.002 + .043 * ease(.36, 1.0, t))
    def face(s, t): return {**ThisFilm.face(s, t), **s.rim(t)}      # the window comes up in the glass as the picture goes
    def camera(s, t): C = ThisFilm.camera(s, LONG["this_film"], .75 * (t / s.seconds)); f = ease(1.3, 3.4, t); return dict(C, focus=1 / ((1 - f) / C["focus"] + f / 1.9))
    def light(s, t): return dict(Slips.light(s, t), pic=(.17, 2.11, .44, .35))


def first_shot():
    """The film's own first shot, for the phone's face: at(seconds) -> its picture. From out/clips, else a still of the same place."""
    v = next((q for q in (K.P.ROOT / "out/clips/0.01a.mp4",) if q.exists()), None); cap = cv2.VideoCapture(str(v)) if v else None; keep = {}

    def at(t):
        i = max(int(t * F.FPS + .5), 0) if cap else 0
        if i not in keep:
            if cap: cap.set(cv2.CAP_PROP_POS_FRAMES, min(i, int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) - 1)); a = cap.read()[1]
            else: a = cv2.imread(str(next(q for q in (K.P.ROOT / f"out/stages/hospital_bay/{n}_graded.png" for n in ("final_him_night", "look_him")) if q.exists())))
            keep.clear(); keep[i] = a
        return keep[i]
    return at


class PageSix:
    """4.18 The foot of the real page six. Only its number is in the light; what stands above it is general (the sentencing guideline)."""
    seconds = 1.3; mid = (.0, .0, 0.0); sun = (0, 1); n = 32; step = 6

    def __init__(s, e):
        papers(e, 31, 33); s.still = [paper((0, 126), 0.0, 31, tex="page_6", up=.35), paper((9, 131), 3.5, 33), oak(e)]

    def camera(s, t): u = t / s.seconds; eye, at = orbit((0, 2, 0), .218 - .003 * u, 52, -5); return dict(eye=eye, at=at, mm=85, fstop=5.0, focus=reach(eye, at, (0, 0, .6)))
    def light(s, t): W = Window((-19 + 1.5 * t, -15), (66, 5), (-10, 38), 2, 1, -52, 27, bar=3.0); return dict(Slips.light(s, 99.0), window=W, gold=np.array((1.0, .54, .15)) * 9.0 / W.k, panes=1)


SHOTS = {"threads": Threads, "gold_row": GoldRow, "owner_phone": OwnerPhone, "owner_phone_days": OwnerPhoneDays, "sheet_decision": Sheet, "sheet_protect": SheetProtect, "sheet_homicide": SheetHomicide, "calendar": Calendar, "two_pins": TwoPins, "three_phones": ThreePhones, "twelve": Twelve, "custody": Custody, "monitor": Monitor, "monitor_voice": MonitorVoice, "slips": Slips, "this_film": ThisFilm, "dark_glass": DarkGlass, "page_six": PageSix}


IDS = {"0.02a": "owner_phone", "2.06a": "sheet_decision", "2.12a": "calendar", "2.22a": "owner_phone_days", "3.08ba": "three_phones", "3.16a": "two_pins", "3.20a": "custody", "3.22a": "threads", "3.22b": "gold_row", "4.00a": "twelve",
       "4.06a": "sheet_protect", "4.07b": "sheet_homicide", "4.02a": "monitor", "4.03a": "monitor_voice", "4.14a": "slips", "4.15a": "this_film", "4.16a": "dark_glass", "4.18a": "page_six"}
PLAN = {q["id"]: q["sec"] for q in json.loads((K.P.ROOT / "design/shotplan.json").read_text())["shots"]}
if (K.P.ROOT / "edit/cut.json").exists(): PLAN.update({q["id"]: q["seconds"] for q in json.loads((K.P.ROOT / "edit/cut.json").read_text())["shots"] if q["id"] in PLAN})      # the cut knows the recorded voice
LONG = {n: max(PLAN[i], TIMES.get(n, {}).get("seconds", 0)) for i, n in IDS.items() if i in PLAN}


def shot(name, w, h):
    if (name, w, h) not in _s: c = SHOTS[name]; s = _s[name, w, h] = c.__new__(c); s.cue, s.seconds, s.engine, s.name = TIMES.get(name, {}), LONG.get(name, c.seconds), engine(w, h), name; s.__init__(engine(w, h))
    return _s[name, w, h]


def many(q, t, n):
    """How many moments make one picture. swift(t): a leaf or a cover flies past the lamp, and its shadow would be seen in stripes."""
    return n * 3 if getattr(q, "swift", None) and q.swift(t) else n


class Between:
    """Frames of a slow shot: every `step`th is drawn, the others come from the two drawn ones beside them, each turned to this frame's
    camera through a level plane at the height of what matters (shot.level, mm). Light and fading words go over linearly."""
    def __init__(s, name, w, h, n, step, t0=0.0): s.q, s.w, s.h, s.n, s.step, s.t0, s.keep = shot(name, w, h), w, h, n, step, t0, {}

    def key(s, k):
        if k not in s.keep:
            for q in [q for q in s.keep if q < k - 1]: del s.keep[q]
            s.keep[k] = s.q.engine.draw(s.q, s.t0 + k * s.step / F.FPS, s.n)
        return s.keep[k]

    def seen(s, t, at):
        """Where four places of the table are in the picture at t. They must be the same four for a frame and for both its neighbours, or what
        the aim has moved in between goes missing and everything is seen twice."""
        C = s.q.camera(t); e = s.q.engine; z = getattr(s.q, "level", .4) * MM; P = np.array([(at[0] + x, at[1] + y, z, 1) for x, y in ((-.06, -.04), (.06, -.04), (.06, .04), (-.06, .04))]); q = P @ e.lens(C, 0, 1, still=True)[1].T
        return np.stack([(q[:, 0] / q[:, 3] * .5 + .5) * s.w - .5, (.5 - q[:, 1] / q[:, 3] * .5) * s.h - .5], -1).astype(np.float32)

    def __call__(s, t, w, h, i):
        k, r = divmod(i, s.step); quick = getattr(s.q, "quick", None)
        if s.step == 1 or (quick and quick(t)): return s.q.engine.draw(s.q, t, many(s.q, t, s.n))
        if r == 0: return s.key(k)
        o = 0; at = np.array(s.q.camera(t)["at"]); me = s.seen(t, at)
        for j, a in ((k, 1 - r / s.step), (k + 1, r / s.step)): o = o + a * cv2.warpPerspective(s.key(j), cv2.getPerspectiveTransform(me, s.seen(s.t0 + j * s.step / F.FPS, at)), (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        return np.maximum(o, 0)


def printed(q, a, i, t, grain=0):
    """A finished picture. A lit screen (q.halo) spreads a little over what lies round it, as lamps do in the other places, never over its own letters
    and its black edge; white paper does not: its print would turn grey."""
    o = F.finish(a, i, ev=-1.0, glow=0 if q.name == "custody" else .03, grain=grain, **LOOK); k = getattr(q, "halo", 0)
    if not k: return o
    h, w = o.shape[:2]; M = q.root(t); P = [(x, y) for cx, cy, a0 in ((27, 65.5, 0), (-27, 65.5, 90), (-27, -65.5, 180), (27, -65.5, 270)) for b in range(0, 91, 15) for x, y in ((cx + 10 * math.cos(math.radians(a0 + b)), cy + 10 * math.sin(math.radians(a0 + b))),)]
    p = (np.array([(x * MM, y * MM, z, 1) for x, y in P for z in (.0078, 0)]) @ M.T) @ q.engine.lens(q.camera(t), 0, 1, still=True)[1].T; p = np.stack([(p[:, 0] / p[:, 3] + 1) * w / 2, (1 - p[:, 1] / p[:, 3]) * h / 2], -1)
    m = np.zeros((h, w), np.float32); cv2.fillPoly(m, [np.round(cv2.convexHull(p.astype(np.float32)) * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4); m = (1 - .9 * cv2.GaussianBlur(m, (0, 0), 2.0 * w / 1920))[..., None]; return (o + (halo.halo(o, k, .03).astype(np.float32) - o) * m + .5).astype(np.uint8)


def clip(name, path, w, h, n, step, t0, t1): b = Between(name, w, h, n, step, t0); F.clip(lambda t, w, h, i: printed(b.q, b(t, w, h, i), i, t), t1 - t0, path, (w, h), t0, vf="grain", lit=getattr(b.q, "grain", 1.0))      # no light is added round his photograph


def draw(name, t, w=1920, h=1080, frame=0, n=14): q = shot(name, w, h); return printed(q, engine(w, h).draw(q, t, many(q, t, n)), frame, t, .010 * getattr(q, "grain", 1.0))


def waits(i):
    """A shot that shows or needs something that has to be looked at first: out/gfx/ok/<name> is laid down by hand once the lead has said yes. The phone of
    4.15 and 4.16 plays 0.01a: its clip must be whole and not newer than that yes."""
    ok = K.P.ROOT / "out/gfx/ok"; need = {"4.15a": "0.01a", "4.16a": "0.01a", "3.12a": "3.12a"}.get(i); v = K.P.ROOT / "out/clips/0.01a.mp4"
    if need is None: return
    if not (ok / need).exists(): sys.exit(f"{i} waits for the lead's yes to {need} (out/gfx/ok/{need})")
    if need == "0.01a":
        if not v.exists() or v.stat().st_mtime > (ok / need).stat().st_mtime: sys.exit(f"{i}: out/clips/0.01a.mp4 is missing or newer than the lead's yes")
        r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(v)], capture_output=True, text=True)
        if r.returncode or r.stderr.strip() or int((r.stdout.strip().strip(",") or "0")) < 60: sys.exit(f"{i}: out/clips/0.01a.mp4 cannot be read whole")


def main(a):
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d; w, h = (int(q) for q in opt("--size", "1920x1080").split("x"))
    if a[0] == "list": print("\n".join(f"{k:18s} {LONG.get(k, c.seconds):5.1f} s  {next((i for i, n in IDS.items() if n == k), ""):6s}  {(c.__doc__ or '').split('.')[0]}" for k, c in SHOTS.items()))
    elif a[0] == "still": F.still(draw(a[1], float(a[2]), w, h, 0, int(opt("--n", 40))), a[3])
    elif a[0] == "final":
        for i in a[1:]:
            waits(i)
            if i in IDS: c = SHOTS[IDS[i]]; clip(IDS[i], K.P.ROOT / f"out/clips/{i}.mp4", 1920, 1080, getattr(c, "n", 16), getattr(c, "step", 4), 0.0, LONG[IDS[i]] + 1.0)
    else: clip(a[1], a[2], w, h, int(opt("--n", 16)), int(opt("--step", getattr(SHOTS[a[1]], "step", 4))), float(opt("--from", 0)), float(opt("--to", shot(a[1], w, h).seconds)))


if __name__ == "__main__": main(sys.argv[1:])
