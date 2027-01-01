"""The shots of the evidence table in which somebody's hand does something. The table, its light and its printing are record.py's; the hand is
hand.py's. Times come from times.json, lengths from design/shotplan.json.

    <gfx python> gfx/table/acts.py final 2.07a        (and still, clip, list, as record.py has them)
"""
import math
import sys
from pathlib import Path
import cv2
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import hand as H  # noqa: E402
import kit as K  # noqa: E402
import record as R  # noqa: E402
from gl3 import MM, Rx, Ry, Rz, T3, put  # noqa: E402,F401
ease, orbit, reach, lamp = R.ease, R.orbit, R.reach, R.lamp
DOWN = T3(0, 0, -.0039)                                                  # a phone's own origin is its foot; the holds count from its middle
HIS, OWNER = (.133, .188, .254), (.245, .190, .135)                      # sleeves: his grey-blue sweatshirt (the cast's own colour); the owner's jumper, oat wool
BOX = (36.5, 75.0, 4.0)

def about(axis, deg):
    """Rotation about any axis, 4 x 4."""
    a = np.array(axis, float); a /= np.linalg.norm(a); t = math.radians(deg); k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); m = np.eye(4); m[:3, :3] += math.sin(t) * k + (1 - math.cos(t)) * k @ k; return m

def cradle(h):
    """A phone lying in the right hand: three fingers round its left edge, the first behind it, the thumb along its right edge."""
    return H.hold(h, "cradle", dict(middle=(-37.5, 20, 1, 1, 0, -.1), ring=(-37.5, 0, 1, 1, 0, -.1), pinky=(-37.5, -19, 0, 1, 0, 0), index=(-27, 45, -4.2, .3, 0, 1), thumb=(37.5, 34, 3.5, -1, 0, -.35)), at=(20, 2, -25), along=(-.84, .55, .05), back=(.1, .1, -1), box=BOX)

def laid(h, c):
    """The same hand when the phone has come to lie on its face: the fingertips have slid up to its back edge, clear of the table."""
    return H.hold(h, "laid", dict(middle=(-38.5, 20, -4.5, 1, 0, .3), ring=(-38.5, 0, -4.5, 1, 0, .3), pinky=(-38, -19, -5, 1, 0, .3), index=(-29, 45, -4.5, .3, 0, 1), thumb=(38.5, 32, -4.5, -1, 0, .3)), at=c["at"], along=c["along"], back=c["back"], pose={q: c[q] for q in (*H.FINGERS, "thumb")}, box=BOX, floor=(0, 0, -1, -3.9), keep=(2.0, 2.0))

def over(h):
    """A grip from above, across a phone that lies on the table: thumb on the near side of its right edge, three fingers round the left one."""
    return H.hold(h, "over", dict(index=(-37.5, -12, 3.5, 1, 0, 0), middle=(-37.5, 8, 3.5, 1, 0, 0), ring=(-37.5, 27, 3.5, 1, 0, 0), thumb=(37.5, -16, 3.5, -1, 0, 0)), at=(4, 6, 52), along=(-.92, .35, -.15), back=(.12, 0, 1), pose=dict(index=(36, 42, 20, 0), middle=(38, 46, 20, 0), ring=(40, 46, 20, 0), pinky=(36, 46, 20, 0), thumb=(4, 8, 10, 8)), box=BOX, floor=-3.9)

def lowest(h, e, pose): o = h.items(**pose); return min(float(np.frombuffer(e.mesh[q["mesh"]]["vb"].read(), "f4").reshape(-1, 8)[:, 2].min()) for q in o[:1])

def shine(M, rgb): return dict(at=(M @ DOWN @ np.array([0, 0, 7.8 * MM, 1]))[:3], x=M[:3, 0] * K.SCREEN[0] * MM, y=M[:3, 1] * K.SCREEN[1] * MM, normal=M[:3, 2], rgb=np.array(rgb, float), live=True)

# ---------------------------------------------------------------- 2.07
class FaceDown:
    """2.07 A phone in a hand on the oak, turned away from us: only its pale light is seen, on the fingers and on the wood. The hand lays it on
    its face and goes."""
    seconds = 6.0; mid = (0, -.02, .06); wide = 54.0; step = 4; n = 20; level = 60.0
    AXIS = (-.707, .707, 0.0); TILT, FROM, TURN = 42.0, 10.0, -38.0; PALM = 40.0; A, B = np.array((16.0, -14.0)), np.array((-4.0, 4.0)); BEND = (38.0, -12.0)

    def __init__(s, e):
        s.h = H.Hand(e, sleeve=HIS); s.c = cradle(s.h); s.l = laid(s.h, s.c); s.still = [R.oak(e)]; s.lit = dict(kind=5, tex=e.tex(np.full((4, 4, 3), 1.0, np.float16)), rough=.1, glow=0.0); s.at = s.cue["turn"]
        u = np.linspace(0, 1, 33); z = np.array([s.need(q) for q in u]); z[-1] = 3.9; w = np.pad(z, 6, mode="edge"); w = np.array([w[i:i + 7].max() for i in range(len(w) - 6)]); w = np.convolve(np.pad(w, 3, mode="edge"), np.hanning(9)[1:-1] / np.hanning(9).sum(), "valid")[3:-3]; k = np.clip((u - .80) / .20, 0, 1); s.path = u, w * (1 - k * k * (3 - 2 * k)) + z * k * k * (3 - 2 * k)

    def need(s, u):
        """How high the phone's middle must be at u so that neither it nor the hand nor the sleeve goes into the table."""
        M = s.turned(u); o = s.h.items(**s.hold(u, float(u > .9), M)); v = [np.frombuffer(s.engine.mesh[q["mesh"]]["vb"].read(), "f4").reshape(-1, 8)[:, 2].min() / MM for q in o]; c = [(M @ np.array([x, y, z, 0]))[2] for x in (-36.5, 36.5) for y in (-75, 75) for z in (-3.9, 3.9)]; return .5 - min(*v, *c)

    def quick(s, t): return s.at - .05 < t < s.at + 2.35
    def turned(s, u): return Rz(s.FROM + s.TURN * u) @ Rx(s.TILT * (1 - u)) @ about(s.AXIS, -180 * u)

    def hold(s, u, w, M):
        p = H.placed(H.between(s.c, s.l, w), M); return dict(p, wrist=np.array((s.BEND[0] + (s.BEND[1] - s.BEND[0]) * u, 0, 0)))

    def root(s, u):
        """The phone's own frame, u = 0 in the hand .. 1 on its face."""
        r = s.turned(u); p = s.A + (s.B - s.A) * u + (r[:2, 2] * s.PALM) * math.sin(math.pi * min(u, 1)) * .6; return T3(p[0] * MM, p[1] * MM, float(np.interp(u, *s.path)) * MM) @ r

    def glow(s, t): return 1 - ease(s.at + 1.75, s.at + 1.95, t)

    def moving(s, t):
        a = t - s.at; u = ease(0, 1.02, a); M = s.root(u); M = M @ T3(0, 0, .0004 * math.sin(t * 1.7) * (1 - u)) @ Rx(.25 * math.sin(t * 1.3) * (1 - u)); w = ease(.80, 1.0, a); p = s.hold(u, w, M)
        if a > 1.08: q = dict(H.placed(H.opened(s.l, 1.1, (0, 0, -16)), M), wrist=p["wrist"]); p = H.between(p, q, ease(1.08, 1.42, a)); v = ease(1.26, 2.25, a) ** 1.25; p = dict(p, at=np.array(p["at"]) + v * np.array((150, -300, 78)), along=np.array(p["along"]) + v * np.array((-.10, 0, .25)))
        return R.phone(s.engine, M @ DOWN, dict(s.lit, glow=1.1 * s.glow(t), base=(1, 1, 1))) + s.h.items(**p)

    def camera(s, t): u = t / s.seconds; eye, at = orbit((8 - 4 * u, -8, 52), .690 - .024 * u, 21, 165 - 3.4 * u); return dict(eye=eye, at=at, mm=62, fstop=6.3, focus=reach(eye, at, (0, 4, 60)))
    def light(s, t): M = s.root(ease(0, 1.02, t - s.at)); return dict(lamp=lamp((.260, .070, .400), (.020, -.010, .030), 50, 13.0, t), room=(.024, .028, .034), wall=(.018, .020, .024), ground=(.030, .017, .010), screen=shine(M, np.array((.74, .93, 1.0)) * 1.9 * s.glow(t)))

# ---------------------------------------------------------------- the owner
def notice(kind="gold"):
    """What the owner's phone shows when it is woken: something has come, with three pictures. Nothing to read."""
    g, d = (np.array(q, np.float32) for q in R.Call.INK[kind]); w, h = 528, 1136; y, x = np.mgrid[0:h, 0:w].astype(np.float32); k = w / K.SCREEN[0]
    def box(cx, cy, a, b, r): q = np.maximum(np.stack([np.abs(x / k - cx) - a + r, np.abs(y / k - cy) - b + r]), 0); return np.clip((r - np.hypot(*q)) * k / 1.5 + .5, 0, 1)
    c = K.SCREEN[0] / 2; m = .26 * box(c, 50, 28.5, 16.5, 4.5) + sum(q * box(c + j * 17.6, 50, 7.9, 10.5, 2.2) for j, q in ((-1, .50), (0, .62), (1, .44))); return (g * (1.15 - .5 * y / h)[..., None] + d * m[..., None]).astype(np.float32)

class OwnerPicksUp:
    """3.12 The owner's phone lights and shakes on the oak, without a sound of its own. A hand comes and takes it away."""
    seconds = 5.3; mid = (.02, .0, .02); wide = 52.0; step = 2; n = 20; level = 7.0; AT = (-4, 6, -9.0)

    def __init__(s, e):
        s.h = H.Hand(e, sleeve=OWNER, skin=(.93, .86, .80)); s.o = over(s.h); s.still = [R.oak(e)]; a = notice(); s.mean = a.reshape(-1, 3).mean(0); s.lit = dict(kind=5, tex=e.tex((np.clip(K.P.srgb(np.clip(a, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8), srgb=True), rough=.11, spec=.045)
        s.wake, s.take = s.cue["wake"], s.cue["take"]; s.buzz = [(s.wake + .08, s.wake + .46), (s.wake + .72, s.wake + 1.10)]

    def quick(s, t): return s.wake - .05 < t < s.take + 1.9
    def on(s, t): return ease(s.wake, s.wake + .14, t) * (1 + .12 * math.exp(-max(t - s.wake - .14, 0) * 4))

    def root(s, t):
        k = sum(ease(a, a + .05, t) * (1 - ease(b - .05, b, t)) for a, b in s.buzz); crept = sum(np.clip((t - a) / (b - a), 0, 1) for a, b in s.buzz); x, y, r = s.AT; a = t - s.take - .42
        M = put(x + .9 * crept + .20 * k * math.sin(t * 190), y - .5 * crept + .16 * k * math.sin(t * 226 + 1), r - 1.5 * crept + .34 * k * math.sin(t * 205 + 2)) @ T3(0, 0, .0039)
        if a > 0: u = ease(0, 1.25, a); M = T3(*(np.array((150 * u ** 1.3, -215 * u ** 1.5, 105 * u ** .9)) * MM)) @ M @ Rz(-16 * u) @ Ry(-24 * u) @ Rx(26 * u)
        return M

    def moving(s, t):
        M = s.root(t); o = R.phone(s.engine, M @ DOWN, dict(s.lit, glow=1.5 * s.on(t))); a = t - s.take
        if a > -.62:
            g = H.placed(s.o, M); near = H.placed(H.opened(s.o, 1.0, (6, -3, 15)), M); far = dict(H.placed(H.opened(s.o, .7, (0, 0, 0)), M)); far["at"] = np.array(far["at"]) + (215, -120, 66); far["along"] = np.array(far["along"]) + (.1, .2, .10)
            p = H.between(far, near, ease(-.60, .16, a)); p = H.between(p, g, ease(.10, .38, a)); o += s.h.items(**p)
        return o

    def camera(s, t): u = t / s.seconds; eye, at = orbit((8 - 4 * u, 2, 8), .498 - .014 * u, 33, 14 - 3.4 * u); return dict(eye=eye, at=at, mm=56, fstop=6.3, focus=reach(eye, at, (0, 0, 8)))
    def light(s, t): return dict(lamp=lamp((-.130, .160, .400), (.004, .006, 0), 50, 11.5, t), room=(.022, .024, .028), wall=(.016, .016, .018), ground=(.030, .017, .010), screen=shine(s.root(t), s.mean * 1.5 * s.on(t)))

class OwnerReads:
    """3.17 The owner's phone in the owner's hand, the right way up for the one who reads it."""
    seconds = 4.2; mid = (.01, .0, .07); wide = 50.0; step = 3; n = 24; level = 104.0

    def __init__(s, e):
        n, lines, tm = R.OwnerPhone.what; s.h = H.Hand(e, sleeve=OWNER, skin=(.93, .86, .80)); s.c = cradle(s.h); w = sum(len(q.split()) for q in lines); s.m = R.Message(e, dict(wake=-9.0, words=[-9.0] * w), lines, tm, 6.2, 8.5, 32.0); s.still = [R.oak(e)]

    def root(s, t): return T3(.000, .004 + .0005 * math.sin(t * .9), .108 + .0007 * math.sin(t * 1.25)) @ Rz(5 + .25 * math.sin(t * .8)) @ Rx(50 + .35 * math.sin(t * 1.1 + 1)) @ Ry(2)
    def moving(s, t): M = s.root(t); return R.phone(s.engine, M @ DOWN, {**s.m.mat(), **s.m.live(t, 1.5)}) + s.h.items(**H.placed(s.c, M))
    def camera(s, t): u = ease(-.6, s.seconds + .8, t); eye, at = orbit((7 - 1 * u, 0, 101), .384 * (1 - .066 * u), 41, -1.5 - 3.6 * u); return dict(eye=eye, at=at, mm=66, fstop=5.6, focus=reach(eye, at, (0, 0, 108)))
    def light(s, t): M = s.root(t); return dict(lamp=lamp((-.190, .110, .430), (.010, -.010, .060), 42, 8.5, t), room=(.022, .024, .028), wall=(.014, .015, .017), ground=(.030, .017, .010), screen=dict(s.m.light(M @ DOWN, t), live=True))

R.SHOTS.update(face_down=FaceDown, owner_picks_up=OwnerPicksUp, owner_reads=OwnerReads)
R.IDS.update({"2.07a": "face_down", "3.12a": "owner_picks_up", "3.17b": "owner_reads"})
R.LONG.update({n: R.PLAN[i] for i, n in R.IDS.items() if i in R.PLAN})
if __name__ == "__main__": R.main(sys.argv[1:])
