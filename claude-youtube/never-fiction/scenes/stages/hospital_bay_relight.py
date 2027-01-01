"""Light that moves, from one render: mixes the kept light layers of a picture (see hospital_bay_layers.py) into stills or clips.
No Blender at mixing time: runs in the graphics Python, a few pictures a second.

    $GFXPY scenes/stages/hospital_bay_relight.py shot  <id> [<id> ...]         a shot of the plan: out/clips/<id>.mp4, its length plus one second
    $GFXPY scenes/stages/hospital_bay_relight.py still <x.layers.npz> <out.png> [--gains "bay=1,hall=.5,flicker=.2/.3/.4"] [--exposure -2]
    $GFXPY scenes/stages/hospital_bay_relight.py clip  <x.layers.npz> <out.mp4> --program tube|walk|tv|beacon|hold [--seconds 6] [--fps 24]
            [--seed 1] [--gains ...] [--deliver 1920x1080] [--move push:3] [--sheet 6 out.jpg]

A gain is a number or r/g/b. Programs:
    hold    nothing moves but the camera
    tube    hospital_bay: the unsteady tube: long steady spells, a dip, a stutter, it catches again
    walk    lockers, teaching_lab: lamps t1, t2 ... wake one after the other (--step seconds a lamp; --from first lit; --names t1,t2,..)
    wake    lockers: a dark corridor whose lamps come on one after the other, towards us (--names gives the order), each with its own flicker;
            the last one has caught --found seconds (1.0) before the cut. Times of every lamp: wakes(), and out/clips/marks.json for the sound
    tv      student_room: a programme nobody can see: shots of one to three seconds, each its own light, drifting inside (--list shows the
            looks). --offset: where in the programme this clip begins, so that cuts of the film don't jump in it; --stop: from this second
            the light stands still, a pause; --off: at this second the set is switched off
    cloud   by day: the light goes down and comes back as a cloud passes (--daylight, --sky: the groups; --cloud 1 beside another program)
    beacon  pavement: the light bar's twelve modules lit one after the other, two beams opposite each other going round (--turns a second)
Moves (from <name>_depth.png beside the layers; where there is a <name>.back0, what a near thing uncovers comes from there): push:6 (per cent
that what is in focus grows), arc:3 (degrees that the camera circles it, to the right; minus: to the left), truck:0.2 lift:0.1 (metres sideways
and up, without turning), joined with +. The still is the middle of the move. Speed as in edit/moves.py: half at a cut, whole in the middle;
--soft 0/1: the move comes over the cut before at full speed (1/0: it goes on after this one). The shots of the plan move as edit/moves.py
says. --wind: what the wind moves, see the class Wind.

The print is the stage's: AgX through a table that Blender wrote once (out/stages/agx_base.npz, made by
`<bpy python> -I scenes/stages/hospital_bay_relight.py table`), then the same grade chain in ffmpeg, its grain moving.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "out", "stages"))
TABLE = os.path.join(OUT, "agx_base.npz")
N, LO, HI = 65, -13.0, 9.0                                                          # nodes a side; log2 of scene light
BLOOM = ((3.0, 0.05), (11.0, 0.035), (42.0, 0.030), (150.0, 0.018))


def grade_chain():
    src = open(os.path.join(HERE, "hospital_bay_layers.py")).read()
    env = {}
    a = src.index("GRADE = (")
    exec(src[a:src.index('noise=alls=10:allf=u")', a) + len('noise=alls=10:allf=u")')], env)
    return env["GRADE"]


def table():
    """In Blender: AgX Base Contrast over a cube of logarithmic light."""
    sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "..", "noir-kit")]
    import hospital_bay_layers as ll
    ax = 2.0 ** np.linspace(LO, HI, N)
    b, g, r = np.meshgrid(ax, ax, ax, indexing="ij")
    px = np.stack([r, g, b], -1).reshape(-1, 3).astype(np.float32)
    w = 520
    h = int(np.ceil(len(px) / w))
    im = np.zeros((h * w, 3), np.float32)
    im[:len(px)] = px
    v = ll.view(im.reshape(h, w, 3), 0.0).reshape(-1, 3)[:len(px)].reshape(N, N, N, 3)
    np.savez_compressed(TABLE, lut=v.astype(np.float32))
    print("TABLE", TABLE, v.min(), v.max())


def _numba():
    import numba
    numba.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 2)))

    @numba.njit(parallel=True, fastmath=True, cache=False)
    def look(lin, lut, gain, lo, hi):
        h, w, _ = lin.shape
        n = lut.shape[0]
        k = (n - 1) / (hi - lo)
        out = np.empty((h, w, 3), np.float32)
        for y in numba.prange(h):
            for x in range(w):
                i0 = np.empty(3, np.int64)
                f = np.empty(3, np.float32)
                for c in range(3):
                    v = lin[y, x, c] * gain
                    t = (math.log2(v) - lo) * k if v > 1e-9 else 0.0
                    t = min(max(t, 0.0), n - 1.0001)
                    i0[c] = int(t)
                    f[c] = t - i0[c]
                for c in range(3):
                    s = 0.0
                    for a in range(2):
                        for b in range(2):
                            for d in range(2):
                                wt = (f[2] if a else 1 - f[2]) * (f[1] if b else 1 - f[1]) * (f[0] if d else 1 - f[0])
                                s += wt * lut[i0[2] + a, i0[1] + b, i0[0] + d, c]
                    out[y, x, c] = s
        return out
    return look


class Plate:
    def __init__(self, npz, exposure=-2.0, back=None):
        """back: <name>.back0.layers.npz: the picture with what the near things hide in their place."""
        import cv2
        self.cv2 = cv2
        cv2.setNumThreads(int(os.environ.get("OMP_NUM_THREADS", 2)))
        with np.load(npz) as z:
            self.layers = {n: z[n].astype(np.float32) for n in z.files}
        if back:
            with np.load(back) as z:
                self.hold = z["_hold"].astype(np.float32)
                for n in self.layers:
                    self.layers[n] = self.layers[n] * (1 - self.hold[..., None]) + z[n].astype(np.float32) * self.hold[..., None]
        self.names = list(self.layers)
        self.h, self.w, _ = next(iter(self.layers.values())).shape
        self.ev = exposure
        self.lut = np.load(TABLE)["lut"]
        self.look = _numba()
        # scattering is linear: blur every layer once, a mix is then only a sum
        k = self.h / 1080.0
        for n, a in self.layers.items():
            top = np.minimum(a, 60.0)
            o = a - top * sum(w for _, w in BLOOM)
            for s, w in BLOOM:
                o += w * self._blur(top, s * k)
            self.layers[n] = np.maximum(o, 0.0)

    def _blur(self, a, s):
        cv2 = self.cv2
        q = max(1, int(s / 6))
        if q > 1:
            small = cv2.resize(a, (max(8, self.w // q), max(8, self.h // q)), interpolation=cv2.INTER_AREA)
            return cv2.resize(cv2.GaussianBlur(small, (0, 0), s / q, borderType=cv2.BORDER_REFLECT), (self.w, self.h), interpolation=cv2.INTER_LINEAR)
        return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT)

    def picture(self, gains):
        lin = np.zeros((self.h, self.w, 3), np.float32)
        for n, a in self.layers.items():
            g = np.asarray(gains.get(n, 1.0), np.float32)
            if np.any(g):
                lin += a * g
        return self.print(lin)

    def print(self, lin):
        """Scene light to the display, the last edge taken off as the stills do."""
        d = self.look(lin, self.lut, 2.0 ** self.ev, LO, HI)
        return self.cv2.GaussianBlur(d, (0, 0), 0.55 * self.h / 1080.0)


def measure(a):
    l = a.reshape(-1, 3).astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    p = np.percentile(l, (50, 95, 99))
    return f"mean {l.mean():.1f} median {p[0]:.0f} p95 {p[1]:.0f} p99 {p[2]:.0f} under12 {100 * (l < 12).mean():.0f}%"


def raw(d, seed=7):
    r = np.random.default_rng(seed).random((*d.shape[:2], 1), np.float32) - 0.5
    return np.clip(np.round(d * 255.0 + r), 0, 255).astype(np.uint8)


def write(d, out, grade):
    h, w, _ = d.shape
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", "-vf", grade, out], input=raw(d).tobytes(), check=True)


def parse(s):
    g = {}
    for part in [p for p in (s or "").split(",") if p.strip()]:
        k, v = part.split("=")
        v = [float(x) for x in v.split("/")]
        g[k.strip()] = v[0] if len(v) == 1 else v
    return g


# ---------------------------------------------------------------- programmes
def tube(t, rng, state):
    """One gain for the unsteady tube at every moment: steady, then a fall with the ends still glowing, two or three tries, on again."""
    if not state:
        k, at = [], 0.9
        while at < t[-1] + 1:
            at += rng.uniform(0.9, 2.8)
            k.append((at, rng.uniform(0.05, 0.14), 0.06))
            for _ in range(rng.integers(1, 4)):
                at += rng.uniform(0.07, 0.24)
                k.append((at, rng.uniform(0.03, 0.07), rng.uniform(0.02, 0.45)))
        g = np.ones_like(t)
        for a, d, low in k:
            g = np.where((t >= a) & (t < a + d), low, g)
            after = (t >= a + d) & (t < a + d + 0.5)
            g = np.where(after, np.minimum(g, 0.80 + 0.20 * (t - a - d) / 0.5), g)
        state["g"] = g * (1 + 0.012 * np.sin(2 * np.pi * 7.3 * t + 1.0))
    return state["g"]


def walk(t, k, first, step, last=None, wait=0.5):
    """Lamp k (from 1): a starter's two blinks, then it runs up in a second. Lamps before `first` are on from the beginning."""
    on = (k - first) * step
    if k < first:
        return np.ones_like(t)
    if last and k > last:
        return np.zeros_like(t)
    u = t - wait - on - 0.11 * math.sin(k * 2.4)
    g = np.where(u < 0, 0.0, np.where(u < 0.05, 0.55, np.where(u < 0.17, 0.02, np.where(u < 0.22, 0.75, np.where(u < 0.30, 0.10, 0.80 + 0.20 * np.clip((u - 0.30) / 1.1, 0, 1))))))
    return g


# the level of a tube in each picture between its click and the moment it catches: a strike or two, dark between them, every lamp its own way.
# The near ones strike once only: a flicker that fills the screen more than three times a second can hurt people
STRIKES = ([0.50, 0.04, 0.02, 0.02, 0.02, 0.10], [0.34, 0.05, 0.02, 0.02, 0.02, 0.02, 0.12], [0.58, 0.06, 0.02, 0.02, 0.09], [0.30, 0.03, 0.02, 0.02, 0.66, 0.05, 0.02, 0.08],
           [0.52, 0.04, 0.02, 0.02, 0.02, 0.11], [0.44, 0.03, 0.02, 0.60, 0.05, 0.02, 0.02, 0.07], [0.36, 0.05, 0.02, 0.02, 0.02, 0.10],
           [0.50, 0.04, 0.02, 0.02, 0.02, 0.74, 0.06, 0.02, 0.02, 0.02, 0.88, 0.10, 0.03, 0.03])


def wakes(over, names, first=0.17, found=1.0, fps=24.0):
    """[(click, catches)] of each lamp in seconds from the first picture of a shot that lasts `over` seconds: an even walk, not a clock. names:
    in the order they wake; how a lamp strikes goes with its number (t1 is the one over our heads)."""
    n = len(names)
    a = [len(STRIKES[(int(q[1:]) - 1) % len(STRIKES)]) / fps for q in names]
    c = np.linspace(first + a[0], over - found, n)
    gap = (c[-1] - c[0]) / (n - 1)
    c[1:-1] += gap * np.array([0.07, -0.05, 0.04, -0.08, 0.06, -0.03, 0.05, -0.06])[: n - 2]
    return [(round(round((q - d) * fps) / fps, 4), round(round(q * fps) / fps, 4)) for q, d in zip(c, a)]


def wake(t, over, names, first=0.17, found=1.0, fps=24.0):
    """Gains of every lamp at every moment."""
    out = {}
    for k, (q, (click, catch)) in enumerate(zip(names, wakes(over, names, first, found, fps))):
        s, i = np.array(STRIKES[(int(q[1:]) - 1) % len(STRIKES)]), np.round((np.asarray(t) - click) * fps).astype(int)
        v = np.maximum(np.asarray(t) - catch, 0.0)
        out[q] = np.where(i < 0, 0.0, np.where(i < len(s), s[np.clip(i, 0, len(s) - 1)], 0.80 + 0.20 * (1 - np.exp(-v / 0.45))))
    return out


def cloud(t, over, deep=0.34, start=0.16):
    """Daylight while a cloud passes: it goes down over two seconds and comes back more slowly, never evenly. Two gains: the light in the room,
    and the sky itself, which changes less."""
    t = np.asarray(t, float)
    a, b = over * start, over * 0.62
    down = np.clip((t - a) / max(1.6, 0.34 * over), 0, 1)
    up = np.clip((t - b) / max(1.8, 0.40 * over), 0, 1)
    s = (lambda q: q * q * (3 - 2 * q))
    d = s(down) * (1 - 0.92 * s(up)) * (1 + 0.06 * np.sin(2.1 * t + 0.6))
    return 1.0 - deep * d, 1.0 - 0.45 * deep * d


# the light of a shot on the screen: the colour of its brighter side and of its darker side, where it is brighter (across, up), its level.
# A picture is a mixture: no channel under a third of the strongest, or everything in the room has one colour
LOOKS = {
    "night": ((0.46, 0.58, 1.00), (0.52, 0.42, 0.86), (0.35, -0.2), 0.34), "day": ((0.92, 0.97, 1.00), (0.66, 0.84, 0.62), (-0.25, 0.35), 1.00),
    "white": ((0.98, 1.00, 0.97), (0.84, 0.92, 1.00), (0.0, 0.1), 1.36), "room": ((1.00, 0.84, 0.90), (0.54, 0.50, 0.84), (-0.5, 0.1), 0.42),
    "sea": ((0.66, 0.87, 1.00), (0.38, 0.74, 0.96), (0.1, 0.55), 0.82), "black": ((0.60, 0.75, 1.00), (0.60, 0.75, 1.00), (0.0, 0.0), 0.02),
    "lab": ((0.64, 1.00, 0.86), (0.44, 0.70, 0.92), (0.45, 0.2), 0.70), "face": ((1.00, 0.91, 0.93), (0.46, 0.52, 0.82), (-0.3, -0.25), 0.60),
    "red": ((1.00, 0.36, 0.42), (0.50, 0.30, 0.56), (0.3, -0.3), 0.32), "ice": ((0.74, 0.90, 1.00), (0.52, 0.80, 1.00), (0.5, -0.4), 0.80),
}


def tv_tiles(look, nx=3, ny=2, wob=(0.0, 0.0)):
    c1, c2, (tx, ty), lv = LOOKS[look]
    g = {}
    for j in range(ny):
        for i in range(nx):
            x, y = (i / (nx - 1) - 0.5) * 2 if nx > 1 else 0, (j / (ny - 1) - 0.5) * 2 if ny > 1 else 0
            s = (tx + wob[0]) * x + (ty + wob[1]) * y
            k, u = lv * max(0.05, 1 + s), min(max(0.5 + 0.5 * s / max(0.2, abs(tx) + abs(ty)), 0.0), 1.0)
            g[f"tv{j * nx + i + 1}"] = [k * (q + (p - q) * u) for p, q in zip(c1, c2)]
    return g


def measured():
    """The light of a real screen, 24 values a second (scenes/tv_light.py measures it from a film of our own): [(h, 3)], one for every shot
    of that film that is long enough. A screen is white, never gold: what was warm in the film is taken back to neutral here."""
    out, d = [], os.path.join(OUT, "..", "light")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else ():
        if f.startswith("tv_") and f.endswith(".json"):
            a = np.array(json.load(open(os.path.join(d, f)))["rgb"], float)
            y = a @ np.array([0.2126, 0.7152, 0.0722])
            cut = [0, *(np.nonzero(np.abs(np.diff(y)) > 0.16)[0] + 1), len(a)]
            out += [a[i:j] for i, j in zip(cut, cut[1:]) if j - i > 30]
    white = []
    for a in out:
        y = (a @ np.array([0.2126, 0.7152, 0.0722]))[:, None]
        h = a / y
        h = np.minimum(h, h[:, 2:] * np.array([1.0, 1.03, 1.0])) * np.array([0.95, 0.98, 1.05])       # neither red nor green over blue: a screen's white is cool
        white.append(np.minimum(y, 1.9) ** 0.72 * h / (h @ np.array([0.2126, 0.7152, 0.0722]))[:, None])
    return white


def screen(t, looks, cuts, offset=0.0, stop=None, off=None, least=0.34, lean=1.0):
    """The set's light where one sees what it does to the room: at every cut another programme (looks: names of LOOKS) with its light on another side
    of the glass, so the shadow of what stands before it jumps; between the cuts it drifts, and a measured screen (out/light) gives it its life.
    cuts: seconds from the clip's first picture. looks: one more than cuts, each name or name:side:height (-1 .. 1, from the sitter's left to right) or name:side:height:strength."""
    film = measured()
    if not film:
        raise SystemExit("no measured television light in out/light (scenes/tv_light.py)")
    Y, out, grid = np.array([0.2126, 0.7152, 0.0722]), [], [(i - 1.0, 2.0 * j - 1.0) for j in range(2) for i in range(3)]
    for v in np.asarray(t, float):
        v = min(v, float(stop)) if stop is not None else v
        k = sum(v >= c - 1e-6 for c in cuts)
        name, *at = looks[k].split(":")
        side, high = (float(at[0]) if at else LOOKS[name][2][0]), (float(at[1]) if len(at) > 1 else LOOKS[name][2][1])
        u, c1, c2, lv = v - ([-0.6] + list(cuts))[k], *(np.array(q) for q in LOOKS[name][:2]), LOOKS[name][3]
        a = film[(k * 5 + int(offset)) % len(film)]
        y = a @ Y
        live = float(y[min(int(u * 24) + 7, len(a) - 1)] / y.mean()) ** 0.8
        side, high = side + 0.16 * math.sin(u * 1.1 + k), high + 0.12 * math.sin(u * 0.8 + 2 * k)
        w = np.array([math.exp(lean * (1.5 * side * x + 0.9 * high * z)) for x, z in grid])
        w *= 6 / w.sum()
        g = {}
        for n, (x, z) in enumerate(grid, 1):
            m = 0.5 + 0.5 * math.tanh(1.2 * (side * x + high * z))
            rgb = c2 + (c1 - c2) * m
            g[f"tv{n}"] = rgb / (rgb @ Y) * w[n - 1]
        lv = max(least, lv ** 0.6 * 0.66 * live * (1 + 0.03 * math.sin(u * 5.3 + k))) * (float(at[2]) if len(at) > 2 else 1.0)
        if off is not None:
            lv *= float(np.interp(v - float(off), [0.0, 0.03, 0.09], [1.0, 0.22, 0.0]))
        out.append({q: [float(c * lv) for c in r] for q, r in g.items()})
    return out


def tv(t, seed=1, offset=0.0, stop=None, off=None, least=0.34):
    """The set's light at every moment of a clip: the measured light of a screen, cut as quickly as television is. One programme for the whole
    film: the same seed gives the same cuts, so a clip that begins at `offset` carries on where the last one ended. Each picture is brighter on one
    side, so the shadows jump with the cuts. least: no shot gives the wall less light than this, so that the wall can always be read."""
    rng, film = np.random.default_rng(seed), measured()
    if not film:
        raise SystemExit("no measured television light in out/light (scenes/tv_light.py)")
    mid = [a.mean(0) for a in film]
    t = np.asarray(t, float) + offset
    if stop is not None:
        t = np.minimum(t, offset + float(stop))
    order, at, last = [], -3.0, None
    while at < t[-1] + 2:
        k = int(rng.integers(len(film)))
        dur, tx, ty, lv, a0 = rng.uniform(0.75, 2.5), rng.uniform(-0.55, 0.55), rng.uniform(-0.25, 0.45), rng.uniform(0.86, 1.14), rng.random()
        if last is not None and (k == last or np.abs(np.log(mid[k] / mid[last])).max() < 0.45):        # two shots in a row must not look alike on the wall
            continue
        order.append((at, k, tx, ty, lv, a0))
        at, last = at + dur, k
    out, grid = [], [(i - 1.0, 2.0 * j - 1.0) for j in range(2) for i in range(3)]
    for v in t:
        a, k, tx, ty, lv, a0 = [o for o in order if o[0] <= v][-1]
        u, f = v - a, film[k]
        rgb = f[min(int(a0 * max(0, len(f) - 62)) + int(u * 24), len(f) - 1)]
        other = mid[(k + 1) % len(film)] / mid[(k + 1) % len(film)].max()
        g = {}
        for n, (x, y) in enumerate(grid, 1):
            s = (tx + 0.10 * math.sin(u * 0.9 + a0 * 9)) * x + (ty + 0.08 * math.sin(u * 0.7 + a0 * 7)) * y
            g[f"tv{n}"] = rgb * max(0.08, 1 + s) * (1 - 0.16 * (1 - other) * (s < 0))
        lv *= 1 + 0.06 * math.sin(u * 2.1 + a0 * 20) + 0.03 * math.sin(u * 5.3 + a0 * 31)             # something moves in the picture
        seen = lv * float(np.mean(list(g.values()), 0) @ np.array([0.2126, 0.7152, 0.0722]))
        lv *= max(1.0, least / max(seen, 1e-6))
        if off is not None:                                                         # the backlight dies in two pictures
            lv *= float(np.interp(v - offset - float(off), [0.0, 0.03, 0.09], [1.0, 0.22, 0.0]))
        out.append({q: [float(c * lv) for c in w] for q, w in g.items()})
    return out


def beacon(a, arms=2, width=21.0, peak=3.0, rest=0.02):
    """Gains of a light bar whose beams look along a and the other way (degrees, clockwise from ahead of the car)."""
    g, half = {}, 180.0 / arms
    for k in range(12):
        d = (30.0 * k - a + half) % (2 * half) - half
        g[f"b{k + 1}"] = float(peak * math.exp(-(d / width) ** 2) + rest)
    return g


def programme(name, t, seed, args):
    """[gains for each picture]"""
    rng = np.random.default_rng(seed)
    n = len(t)
    if name == "tube":
        g = tube(t, rng, {})
        return [{"flicker": float(v)} for v in g]
    if name == "tremble":                                                           # the unsteady tube fails once, catches itself, and runs on; before and after it is quite steady
        u = t - float(args.get("--at", 2.0))
        g = np.interp(u, (-0.02, 0.0, 0.06, 0.08, 0.13, 0.15, 0.24, 0.27, 0.36, 0.39, 0.55, 1.5), (1.0, 0.30, 0.22, 0.85, 0.78, 0.16, 0.10, 0.62, 0.70, 0.88, 0.92, 1.0))
        phone = (1 + 0.07 * np.sin(1.7 * t + 0.6) + 0.04 * np.sin(4.3 * t)) * np.interp(t, (0, 1.55, 1.65, 4.0, 4.1, 9), (0.92, 0.92, 1.12, 1.12, 0.96, 0.96))     # he moves something on with his thumb, twice
        lamp = 1 + 0.012 * np.sin(2 * np.pi * 5.1 * t) * np.sin(1.3 * t) - 0.06 * np.exp(-((t - 3.45) / 0.05) ** 2)       # an old tube, hardly seen
        return [{"flicker": float(v), "phone": float(q), "screen": float(q), "fill": float(w), "side": float(w)} for v, q, w in zip(g, phone, lamp)]
    if name == "wake":
        K = wake(t, float(args.get("--over", t[-1])), args.get("--names", "t1,t2,t3,t4,t5,t6,t7,t8").split(","), found=float(args.get("--found", 1.0)))
        return [{q: float(K[q][i]) for q in K} for i in range(n)]
    if name == "walk":
        first, step, last = int(args.get("--from", 1)), float(args.get("--step", 0.9)), int(args.get("--last", 0)) or None
        names = args.get("--names", "t1,t2,t3,t4,t5,t6,t7,t8").split(",")
        K = {q: walk(t, k, first, step, last, float(args.get("--wait", 0.5))) for k, q in enumerate(names, 1)}
        return [{k: float(v[i]) for k, v in K.items()} for i in range(n)]
    if name == "cloud" or "--cloud" in args:                                        # names: the lamps that are daylight, and those that are the sky one sees
        room, sky = cloud(t, float(args.get("--over", t[-1])), float(args.get("--deep", 0.34)))
        g = {**{k: room for k in args.get("--daylight", "day").split(",")}, **{k: sky for k in args.get("--sky", "sky").split(",")}}
        rest = [{} for _ in t] if name == "cloud" else programme(name, t, seed, {k: v for k, v in args.items() if k != "--cloud"})
        return [{**{k: float(v[i]) for k, v in g.items()}, **rest[i]} for i in range(n)]
    if name == "hold":
        return [{} for _ in t]
    if name == "screen":
        return screen(t, str(args["--looks"]).split(","), [float(q) for q in str(args["--cuts"]).split(",")], float(args.get("--offset", 0)), args.get("--stop"), args.get("--off"), float(args.get("--least", 0.34)))
    if name == "tv":
        return tv(t, seed, float(args.get("--offset", 0)), args.get("--stop"), args.get("--off"), float(args.get("--least", 0.34)))
    if name == "beacon":                                                            # b1 .. b12 round the bar; each picture is open for half its time
        w, sh = 360.0 * float(args.get("--turns", 0.95)), 0.5 * (t[1] - t[0] if n > 1 else 1 / 24)
        return [{k: sum(beacon(float(args.get("--start", 0)) + w * (v + sh * q))[k] for q in (0.0, 0.33, 0.67, 1.0)) / 4 for k in beacon(0)} for v in t]
    raise SystemExit(f"unknown programme {name}")


# ---------------------------------------------------------------- a camera that moves, from the still and its depth
def _warp():
    import numba

    @numba.njit(parallel=True, fastmath=True, cache=False)
    def lay(tx, ty, inv, W, H, k, jump, bands):
        """Every small square between four pixels of the still is laid where the moved camera sees it, near over far. tx, ty: where each
        pixel goes (delivered pixels); inv: 1 / depth. Returns where to read the still, and the 1 / depth it came from (0: nothing there)."""
        h, w = tx.shape
        mx, my, z = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        for b in numba.prange(bands):
            r0, r1 = b * H // bands, (b + 1) * H // bands
            for y in range(h - 1):
                for x in range(w - 1):
                    a0, a1, a2, a3 = inv[y, x], inv[y, x + 1], inv[y + 1, x], inv[y + 1, x + 1]
                    lo, hi = min(a0, a1, a2, a3), max(a0, a1, a2, a3)
                    if lo <= 0 or hi > lo * jump + 0.004:                           # nothing there, or an edge: what is behind it is another thing
                        continue
                    x0, x1, x2, x3 = tx[y, x], tx[y, x + 1], tx[y + 1, x], tx[y + 1, x + 1]
                    y0, y1, y2, y3 = ty[y, x], ty[y, x + 1], ty[y + 1, x], ty[y + 1, x + 1]
                    j0, j1 = max(r0, int(math.ceil(min(y0, y1, y2, y3) - 0.02))), min(r1 - 1, int(math.floor(max(y0, y1, y2, y3) + 0.02)))
                    if j0 > j1:
                        continue
                    i0, i1 = max(0, int(math.ceil(min(x0, x1, x2, x3) - 0.02))), min(W - 1, int(math.floor(max(x0, x1, x2, x3) + 0.02)))
                    ex, ey, fx, fy = (x1 - x0 + x3 - x2) / 2, (y1 - y0 + y3 - y2) / 2, (x2 - x0 + x3 - x1) / 2, (y2 - y0 + y3 - y1) / 2
                    d = ex * fy - ey * fx
                    if abs(d) < 1e-6:
                        continue
                    cx, cy = (x0 + x1 + x2 + x3) / 4, (y0 + y1 + y2 + y3) / 4
                    q = (a0 + a1 + a2 + a3) / 4
                    for j in range(j0, j1 + 1):
                        for i in range(i0, i1 + 1):
                            u = ((i - cx) * fy - (j - cy) * fx) / d
                            v = ((j - cy) * ex - (i - cx) * ey) / d
                            if abs(u) <= 0.53 and abs(v) <= 0.53 and q > z[j, i]:
                                z[j, i], mx[j, i], my[j, i] = q, x + 0.5 + u, y + 0.5 + v
        return mx, my, z

    @numba.njit(cache=False)
    def fill(mx, my, z, reach):
        """What the camera newly sees behind an edge: the farther neighbour goes on, mirrored. Also how wide each gap is."""
        H, W = z.shape
        gap = np.zeros((H, W), np.int32)
        for j in range(H):
            i = 0
            while i < W:
                if z[j, i] > 0:
                    i += 1
                    continue
                e = i
                while e < W and z[j, e] <= 0:
                    e += 1
                l, r = i - 1, e
                left = l >= 0 and (r >= W or z[j, l] <= z[j, r])
                for c in range(i, e):
                    gap[j, c] = e - i
                    if left:
                        o = max(l - (c - l), 0)
                        if abs(mx[j, o] - mx[j, l]) > 2.0 * (c - l) + 2 or z[j, o] <= 0:
                            o = l
                        mx[j, c], my[j, c] = mx[j, o], my[j, o]
                    elif r < W:
                        o = min(r + (r - c), W - 1)
                        if abs(mx[j, o] - mx[j, r]) > 2.0 * (r - c) + 2 or z[j, o] <= 0:
                            o = r
                        mx[j, c], my[j, c] = mx[j, o], my[j, o]
                i = e
        return mx, my, gap

    def across(mx, my, z, reach):
        """A gap is closed along its shorter way: beside an upright edge from the side, under a level one from above or below."""
        ay, ax, g2 = fill(my.T.copy(), mx.T.copy(), z.T.copy(), reach)
        mx, my, g1 = fill(mx, my, z, reach)
        up = g2.T < g1
        return np.where(up, ax.T, mx), np.where(up, ay.T, my)
    return lay, across


def curve(t, over, start=True, end=True):
    """How far along its move the camera is at t, 0 at the first picture of a shot and 1 at its cut, as edit/moves.py has it: slower towards an
    end that is soft. After the cut (the spare second) it goes on as fast as it was."""
    x = (np.arange(4000) + 0.5) / 4000

    def rise(q):
        q = np.clip(q / 0.38, 0, 1)
        return q * q * (3 - 2 * q)
    v = 0.5 + 0.5 * (rise(x) if start else 1.0) * (rise(1 - x) if end else 1.0) * np.ones_like(x)
    k = np.asarray(t, float) / over
    return np.interp(k, np.linspace(0, 1, 4001), np.concatenate([[0.0], np.cumsum(v)]) / v.sum()) + np.maximum(k - 1, 0) * v[-1] / v.mean()


def numbers(spec):
    """"push:6+arc:3" -> the numbers of dolly.py: {"dolly": 5.83, "arc": 3.0}"""
    m = {k: float(v) for k, v in (q.split(":") for q in (spec or "").split("+") if ":" in q)}
    g = m.pop("push", 0.0) / 100.0
    return {**m, **({"dolly": 200 * g / (2 + g)} if g else {})}


class Move:
    """A second camera in the set, as dolly.py has it: it circles the held point (`hold` of the picture, `depth` metres away: the plane in
    focus), goes closer to it, slides and rises. The still is the middle of the way. zoom: how much larger the picture is laid, so that
    its border stays outside; None: just enough, and if that is more than 13 % the camera goes less far."""

    def __init__(self, way, npz, size, still, lens, shift=(0.0, 0.0), plane=None, last=1.0, zoom=None, mid=0.5):
        import cv2
        self.mid, self.grow = mid, 0.0
        self.cv2, (self.W, self.H), (self.w, self.h) = cv2, size, still
        self.way = {**dict(dolly=0.0, arc=0.0, truck=0.0, lift=0.0), **{k: float(v) for k, v in way.items() if k in ("dolly", "arc", "truck", "lift")}}
        d = self._depth(npz.replace(".layers.npz", "_depth.png"))
        if d is None:
            raise SystemExit(f"no depth beside {npz}")
        d = cv2.medianBlur(d, 3)
        self.inv = 1.0 / cv2.erode(d, np.ones((3, 3), np.uint8))                    # a near thing keeps its soft edge with it
        plane = way.get("depth", plane)
        self.Z = float(plane) if plane else float(np.median(d[self.h // 3: 2 * self.h // 3, self.w // 3: 2 * self.w // 3]))
        self.f, self.k = lens / 36.0 * self.w, self.W / self.w
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.cx, self.cy = self.w * (0.5 - shift[0]) - 0.5, self.h * 0.5 + shift[1] * self.w - 0.5
        self.X, self.Y = x - self.cx, y - self.cy
        hx, hy = way.get("hold", (0.5, 0.5))
        self.pivot = np.array([(hx * self.w - 0.5 - self.cx) / self.f, (hy * self.h - 0.5 - self.cy) / self.f, 1.0]) * self.Z
        self.lay, self.fill = _warp()
        b = self._depth(npz.replace(".layers.npz", ".back0_depth.png"))
        self.back = None if b is None else 1.0 / cv2.erode(cv2.medianBlur(b, 3), np.ones((3, 3), np.uint8))
        self.room, share = float(zoom or 1.0), 1.0
        if mid == 0.0:                                                              # from the still onwards: the first picture is the still itself, and the border is kept out as the camera goes
            self.room, self.back = 1.0, None
            self.grow = max(0.0, max((self._need(e) - 1) / e for e in np.linspace(0.2, 1.0, 5) * float(last)))
            print("MOVE from the still: " + ", ".join(f"{k} {v:.3g}" for k, v in self.way.items() if v) + f", held point {self.Z:.2f} m away, enlarged by {self.grow * float(last):.3f} at its end", flush=True)
        elif any(self.way.values()):
            full, need = dict(self.way), self._need(float(last))
            while zoom is None and need > 1.13 and share > 0.35:
                share -= 0.1
                self.way = {k: v * share for k, v in full.items()}
                need = self._need(float(last))
            self.room = max(self.room, min(need, 1.14))
            print("MOVE " + ", ".join(f"{k} {v:.3g}" for k, v in full.items() if v) + f": held point {self.Z:.2f} m away, enlarged {self.room:.3f}" + (f", only {share:.0%} of the move, or the border would show" if share < 0.99 else "")
                  + (", with what the near things hide" if self.back is not None else ""), flush=True)

    def _depth(self, f):
        d = self.cv2.imread(f, self.cv2.IMREAD_UNCHANGED) if os.path.exists(f) else None
        return None if d is None else np.maximum(self.cv2.resize(d.astype(np.float32) / 1000.0, (self.w, self.h), interpolation=self.cv2.INTER_NEAREST), 0.05)

    def small(self, d):
        return np.maximum(self.cv2.resize(d.astype(np.float32), (self.w, self.h), interpolation=self.cv2.INTER_NEAREST), 0.05)

    def _need(self, last):
        need, c, r = 1.0, self.w / 2 - 0.5, self.h / 2 - 0.5
        for e in (0.0, last) if self.mid else (last,):
            tx, ty = self._at(e, 1.0)
            l, q, o, u = (float(np.percentile(v, p)) for v, p in ((tx[:, 0], 98), (tx[:, -1], 2), (ty[0], 98), (ty[-1], 2)))
            need = max(need, c / (c - max(0.0, l)), c / (c - max(0.0, self.w - 1 - q)), r / (r - max(0.0, o)), r / (r - max(0.0, self.h - 1 - u)))
        return need

    def pose(self, e):
        """Rotation and place of the second camera (right, down, ahead) at e, 0 .. 1 along the move."""
        k, m = e - self.mid, self.way
        a, d = math.radians(m["arc"]) * k, 1 - m["dolly"] / 100.0 * k
        R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        return R, self.pivot - R.T @ (self.pivot * d) + np.array([m["truck"] * k, -m["lift"] * k, 0.0])

    def _at(self, e, room, blown=None, inv=None):
        """Where every pixel of the still goes (still's pixels) at e, 0 .. 1 along the move. blown: metres that the thing at each pixel
        has been moved by the wind, (right, up) as the camera sees it."""
        inv, f = self.inv if inv is None else inv, self.f
        R, T = (v.astype(np.float32) for v in self.pose(e))
        x, y, z = self.X / f - T[0] * inv, self.Y / f - T[1] * inv, 1.0 - T[2] * inv
        if blown is not None:
            x, y = x + blown[0] * inv, y - blown[1] * inv
        q = f / np.maximum(R[2, 0] * x + R[2, 1] * y + R[2, 2] * z, 0.12)
        c, r = self.w / 2 - 0.5, self.h / 2 - 0.5
        return ((R[0, 0] * x + R[0, 1] * y + R[0, 2] * z) * q + self.cx - c) * room + c, ((R[1, 0] * x + R[1, 1] * y + R[1, 2] * z) * q + self.cy - r) * room + r

    def _lay(self, e, blown, inv):
        tx, ty = self._at(e, self.room + self.grow * e, blown, inv)
        k = self.k
        return self.lay(((tx + 0.5) * k - 0.5).astype(np.float32), ((ty + 0.5) * k - 0.5).astype(np.float32), inv.astype(np.float32), self.W, self.H, k, 1.035, 8)

    def maps(self, e, blown=None, hold=None):
        """Where to read the still (its pixels) for every pixel of the delivered picture; with hold (where the second picture holds) also where
        to read that one, and where it is needed."""
        mx, my, z = self._lay(e, blown, self.inv)
        if hold is None or self.back is None:
            return (*self.fill(mx, my, z, 40), None, None, None)
        bx, by, bz = self._lay(e, None, np.where(hold > 0, self.back, 0))
        use = (z <= 0) & (bz > 0)
        z = np.where(use, bz, z)
        mx, my = self.fill(mx, my, z, 40)
        return mx, my, bx, by, use


class Wind:
    """A breeze through the leaves of a still. Each pixel has its place in the world (from the depth and the camera), and the wind is a
    field in that world: gusts that travel along the hedge, shoots that bend with them, leaves that flutter, each patch in its own time.
    boxes: [(x0, x1, y0, y1, z0, z1, kind)], kind "leaves" or "twigs"; everything else stands still."""

    def __init__(self, mv, cam, boxes, force=1.0, seed=3):
        import numba
        self.mv, self.force = mv, force
        f = np.array(cam["looks"], float)
        r = np.cross(f, (0, 0, 1.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        Z = 1.0 / mv.inv
        a, b = (mv.X / mv.f * Z)[..., None], (-mv.Y / mv.f * Z)[..., None]
        self.P = (np.array(cam["loc"]) + a * r + b * u + Z[..., None] * f).astype(np.float32)
        self.r, self.u = r.astype(np.float32), u.astype(np.float32)
        kind = np.zeros(Z.shape, np.uint8)
        x, y, z = self.P[..., 0], self.P[..., 1], self.P[..., 2]
        for x0, x1, y0, y1, z0, z1, k in boxes:
            kind[(x > x0) & (x < x1) & (y > y0) & (y < y1) & (z > z0) & (z < z1)] = 1 if k == "leaves" else 2
        self.kind = kind
        rng = np.random.default_rng(seed)

        def waves(n, lo, hi, w0, w1):
            k = rng.normal(0, 1, (n, 3))
            k *= (2 * math.pi / rng.uniform(lo, hi, n) / np.linalg.norm(k, axis=1))[:, None]
            return np.concatenate([k, 2 * math.pi * rng.uniform(w0, w1, (n, 1)) * rng.choice([-1, 1], (n, 1)), rng.uniform(0, 6.28, (n, 1))], 1).astype(np.float32)
        self.bend, self.flut, self.glint = waves(7, 0.24, 0.65, 0.55, 1.15), waves(10, 0.055, 0.13, 1.8, 3.9), waves(6, 0.05, 0.11, 1.5, 3.5)
        numba.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 2)))

        @numba.njit(parallel=True, fastmath=True, cache=False)
        def blow(P, kind, t, bend, flut, glint, r, u, force):
            h, w = kind.shape
            dx, dy, g = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.ones((h, w), np.float32)
            nb, nf, ng = len(bend), len(flut), len(glint)
            for j in numba.prange(h):
                for i in range(w):
                    k = kind[j, i]
                    if k == 0:
                        continue
                    x, y, z = P[j, i, 0], P[j, i, 1], P[j, i, 2]
                    s = (y * 0.8 + x * 0.3) - 2.6 * t                               # a gust comes along the hedge at walking pace and a half
                    gust = 0.42 + 0.30 * math.sin(s * 0.95) + 0.20 * math.sin(s * 2.17 + 1.3) + 0.14 * math.sin(t * 1.9 + y * 0.5)
                    gust = max(0.10, gust) * force
                    if k == 1:
                        up = min(max((z - 0.10) / 1.55, 0.0), 1.15)
                        up = 0.25 + 0.75 * up
                        a1, a2, a3 = 0.0, 0.0, 0.0
                        for q in range(nb):
                            v = math.sin(bend[q, 0] * x + bend[q, 1] * y + bend[q, 2] * z + bend[q, 3] * t + bend[q, 4])
                            a1 += v
                            a3 += v * (1.0 if q % 2 else -1.0)
                        for q in range(nf):
                            v = math.sin(flut[q, 0] * x + flut[q, 1] * y + flut[q, 2] * z + flut[q, 3] * t + flut[q, 4])
                            a2 += v * (1.0 if q % 2 else -1.0)
                            a1 += 0.42 * v
                        my = gust * up * (0.0070 + 0.0058 * a1)                     # along the hedge, with the gust
                        mx = gust * up * 0.0030 * a3
                        mz = gust * (0.0030 * a2 - 0.0012 * abs(a1))
                        e = 0.0
                        for q in range(ng):
                            e += math.sin(glint[q, 0] * x + glint[q, 1] * y + glint[q, 2] * z + glint[q, 3] * t + glint[q, 4])
                        g[j, i] = 1.0 + 0.13 * e * min(gust, 1.0)
                    else:                                                           # a bare tree: the thin ends swing, the stem hardly
                        up = max(z - 2.0, 0.0)
                        v = math.sin(0.5 * y + 0.7 * x + 3.7 * t + 0.35 * z) + 0.5 * math.sin(1.9 * y - 1.3 * x + 6.1 * t + 0.9 * z)
                        my = gust * 0.0060 * up * (0.5 + v)
                        mx, mz = 0.3 * my, 0.0
                    dx[j, i] = mx * r[0] + my * r[1]
                    dy[j, i] = mx * u[0] + my * u[1] + mz * u[2]
            return dx, dy, g
        self.blow = blow

    def at(self, t):
        return self.blow(self.P, self.kind, float(t), self.bend, self.flut, self.glint, self.r, self.u, float(self.force))


class Mix:
    """The light of a plate at every picture of a programme; what does not change is summed once."""

    def __init__(self, p, base):
        self.p, self.base, self.still, self.moving = p, base, None, None

    def __call__(self, g):
        p, one = self.p, lambda n: np.asarray(self.base.get(n, 1.0), np.float32)
        zero = np.zeros((p.h, p.w, 3), np.float32)
        mine = tuple(sorted(n for n in g if n in p.layers))
        if mine != self.moving:
            self.still, self.moving = sum((p.layers[n] * one(n) for n in p.layers if n not in mine and np.any(one(n))), zero), mine
        return self.still + sum((p.layers[n] * (np.asarray(g[n], np.float32) * one(n)) for n in mine), zero)


def breath(t, every=4.2, seed=0):
    """Breathing of somebody who sits still, 0 .. 1: in a little quicker than out, a rest, never twice the same."""
    q, v, at, k = np.asarray(t, float) + 1.3, np.zeros(len(t)), 0.0, seed
    while at < q.max() + 1:
        long = every * (1 + 0.10 * math.sin(2.3 * k))
        v += np.interp((q - at) / long, (0, 0.10, 0.25, 0.38, 0.44, 0.52, 0.68, 0.84, 0.94), (0, 0.10, 0.62, 0.96, 1.0, 0.93, 0.45, 0.08, 0), 0, 0) * (1 - 0.12 * (k % 2))
        at, k = at + long, k + 1
    return v


def life(name, t, over):
    """How far a figure is between its two states at every moment."""
    u = lambda a, b: np.clip((np.asarray(t) / over - a) / (b - a), 0, 1)
    s = lambda q: q * q * (3 - 2 * q)
    if name == "sinks":                                                              # he breathes, and with the second breath the head goes down and stays there
        return np.clip(0.10 + 0.66 * s(u(0.12, 0.80)) + 0.24 * (breath(t) - 0.35), 0, 1)
    if name == "leans":
        return np.clip(0.02 + 0.93 * s(u(0.16, 0.74)) + 0.05 * breath(t), 0, 1)
    return np.clip(0.06 + 0.62 * breath(t) + 0.20 * s(u(0.2, 0.9)), 0, 1)


class Life:
    """A figure that moves a little: the box around it in a few steps (hospital_bay_living.py), and every moment between them."""

    def __init__(self, npz, p, base, edge=12):
        import cv2
        self.cv2, self.p, self.base = cv2, p, base
        with np.load(npz.replace(".layers.npz", ".live.npz")) as z:
            self.keys, b = z["_keys"], z["_box"]
            self.img = {n: z[n].astype(np.float32) for n in z.files if n[0] != "_"}
        self.box = np.s_[b[1]:b[3], b[0]:b[2]]
        h, w = b[3] - b[1], b[2] - b[0]
        one = lambda n, lo, hi: np.minimum(np.where(lo, 1e3, np.arange(n) + 0.5), np.where(hi, 1e3, n - np.arange(n) - 0.5))        # no soft edge where the picture ends
        d = np.minimum(one(h, b[1] == 0, b[3] == p.h)[:, None], one(w, b[0] == 0, b[2] == p.w)[None])
        q = np.clip(d / edge, 0, 1)
        self.mask = (q * q * (3 - 2 * q))[..., None].astype(np.float32)
        self.keep = 1 - sum(w for _, w in BLOOM)
        self.veil = veil(npz, p, self.box)
        g = {n: np.asarray(base.get(n, 1.0), np.float32) for n in self.img}
        tone = [np.clip(255 * np.clip(sum(v[k] * (g[n] if n != "rest" else 1) for n, v in self.img.items()) @ np.array([0.3, 0.6, 0.1], np.float32) * 2.0 ** p.ev * 1.6, 0, 1) ** 0.42, 0, 255).astype(np.uint8) for k in range(len(self.keys))]
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.flow = [dis.calc(tone[k], tone[k + 1], None) for k in range(len(tone) - 1)]
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        self.x, self.y = x, y
        print(f"LIFE {len(self.keys)} steps of {w}x{h}, the largest step {max(np.percentile(np.hypot(*np.moveaxis(f, -1, 0)), 99.5) for f in self.flow):.1f} pixels", flush=True)

    def lay(self, lin, g, s):
        cv2 = self.cv2
        q = float(np.clip(s, 0, 1)) * (len(self.keys) - 1)
        k = min(int(q), len(self.keys) - 2)
        u, f = q - k, self.flow[k]
        near = dict(interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        a, b = (self.x - u * f[..., 0], self.y - u * f[..., 1]), (self.x + (1 - u) * f[..., 0], self.y + (1 - u) * f[..., 1])
        new = 0
        for n, v in self.img.items():
            w = np.asarray(g.get(n, 1.0), np.float32) * np.asarray(self.base.get(n, 1.0), np.float32) if n != "rest" else np.float32(1)
            if np.any(w):
                new = new + w * ((1 - u) * cv2.remap(v[k], *a, **near) + u * cv2.remap(v[k + 1], *b, **near))
        new = np.maximum(new, 0) * self.keep + sum(v * (np.asarray(g.get(n, 1.0), np.float32) * np.asarray(self.base.get(n, 1.0), np.float32)) for n, v in self.veil.items())
        lin[self.box] = lin[self.box] * (1 - self.mask) + new * self.mask


class Hand:
    """The clock's second hand goes on, a step for every second (at .5, 1.5, 2.5 ... of the clip): the clock alone, rendered once for each."""

    def __init__(self, npz, p, base, edge=5, bare=False):
        self.base = base
        with np.load(npz.replace(".layers.npz", ".hand.npz")) as z:
            b, self.img = z["_box"], {n: z[n].astype(np.float32) for n in z.files if n[0] != "_"}
        self.box = np.s_[b[1]:b[3], b[0]:b[2]]
        h, w = b[3] - b[1], b[2] - b[0]
        y, x = np.mgrid[0:h, 0:w]
        q = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / edge, 0, 1)
        self.mask = (q * q * (3 - 2 * q))[..., None].astype(np.float32)
        self.keep, self.veil = (1.0, {}) if bare else (1 - sum(w for _, w in BLOOM), veil(npz, p, self.box))

    def lay(self, lin, g, t):
        gain = lambda n: np.asarray(g.get(n, 1.0), np.float32) * np.asarray(self.base.get(n, 1.0), np.float32)
        k = min(int(t + 0.5), len(self.img["rest"]) - 1)
        new = sum(v[k] * (gain(n) if n != "rest" else 1) for n, v in self.img.items()) * self.keep + sum(v * gain(n) for n, v in self.veil.items())
        lin[self.box] = lin[self.box] * (1 - self.mask) + new * self.mask


def spread(a, w):
    """Colours where w is 1, carried on smoothly to where it is 0."""
    import cv2
    steps, a, w = [], a * w[..., None], w.copy()
    while min(w.shape) > 2:
        steps.append((a, w))
        h, v = max(1, w.shape[0] // 2), max(1, w.shape[1] // 2)
        a, w = cv2.resize(a, (v, h), interpolation=cv2.INTER_AREA).reshape(h, v, -1), cv2.resize(w, (v, h), interpolation=cv2.INTER_AREA)
        big = np.maximum(w, 1e-6) / np.maximum(np.minimum(w * 2, 1), 1e-6)              # half a pixel full is enough to speak for it
        a, w = a / big[..., None], np.minimum(w * 2, 1)
    mean = a.reshape(-1, a.shape[-1]).sum(0) / max(float(w.sum()), 1e-6)
    f = a + (1 - np.minimum(w, 1))[..., None] * mean
    for a, w in reversed(steps):
        f = a + (1 - np.minimum(w, 1))[..., None] * cv2.resize(f, (w.shape[1], w.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(*w.shape, -1)
    return f


class Sheets:
    """A picture in sheets (hospital_bay_peel.py): the empty place at the back, and before it every set of things with its own soft edge and its own
    depth. Each goes where the camera sees it, and they are laid over each other in the light of the scene. What the camera uncovers is the
    empty place, nothing else."""

    def __init__(self, npz, p, base, mv, moving):
        import cv2
        self.cv2, self.p, self.base, self.mv = cv2, p, base, mv
        one = lambda n: np.asarray(base.get(n, 1.0), np.float32)
        live = npz.replace(".layers.npz", ".live.npz")
        L = {}
        if os.path.exists(live):
            with np.load(live) as z:
                L = {n: z[n].astype(np.float32) if n[0] != "_" else z[n] for n in z.files}
        apart = tuple(sorted({n for n in L if n[0] != "_" and n != "rest"} | {n for n in moving if n in p.layers}))

        def groups(read):
            out = {"rest": sum(read(n) * one(n) for n in p.layers if n not in apart and np.any(one(n)))}
            return {**out, **{n: read(n) for n in apart}}
        with np.load(npz) as z:
            now = groups(lambda n: z[n].astype(np.float32))
        H, W = p.h, p.w
        sheets, soiled, front = [], np.zeros((H, W), bool), np.zeros((H, W), np.float32)
        with np.load(npz.replace(".layers.npz", ".sheets.npz")) as z:
            self.names = [str(q) for q in z["_sets"]]
            self.figure = int(z["_figure"]) if "_figure" in z.files else 0
            for k in range(1, len(self.names) + 1):
                if f"a{k}" not in z.files:
                    continue
                b = z[f"b{k}"]
                cut, a = np.s_[b[1]:b[3], b[0]:b[2]], z[f"a{k}"].astype(np.float32) / 65535
                t = np.zeros((H, W), np.float32)
                t[cut] = z[f"t{k}"].astype(np.float32)
                part = groups(lambda n: z[f"p{k}_{n}"].astype(np.float32))
                under = {n: v.copy() for n, v in now.items()}
                for n in under:
                    under[n][cut] = now[n][cut] * (1 - t[cut][..., None]) + part[n] * t[cut][..., None]
                ok = (a > 0.5).astype(np.float32)
                y, x = np.nonzero((a > 0.002).any(1))[0], np.nonzero((a > 0.002).any(0))[0]
                box = np.s_[max(0, y[0] - 12):y[-1] + 13, max(0, x[0] - 12):x[-1] + 13]
                F = {n: spread((np.maximum(now[n] - (1 - a[..., None]) * under[n], 0) / np.maximum(a, 0.5)[..., None])[box], ok[box]) for n in now}
                d = z[f"z{k}"]
                inv = spread(np.where(d > 0, 1 / np.maximum(d, 0.05), 0)[..., None].astype(np.float32), (d > 0).astype(np.float32))[..., 0]
                inv = cv2.GaussianBlur(cv2.medianBlur(inv.astype(np.float32), 5), (0, 0), 5.0)
                sheets.append(dict(k=k, a=a[box], F=F, box=box, inv=inv))
                soiled |= (a > 0.02) & (t < 0.98)
                if k == self.figure and "_steps" in z.files:
                    self._steps(sheets[-1], L, z["_steps"].astype(np.float32) / 65535, under, front, a)
                front = np.maximum(front, a)
                now = under
            mv.inv = 1.0 / np.maximum(cv2.erode(cv2.medianBlur(mv.small(z["_empty"]), 3), np.ones((3, 3), np.uint8)), 0.05)
        self.empty, self.sheets, self.soiled, self.groups = now, sheets, soiled, tuple(now)
        self.taken = np.zeros((H, W), np.float32)
        for q in sheets:
            self.taken[q["box"]] = np.maximum(self.taken[q["box"]], q["a"])
        print(f"SHEETS {len(sheets)} over the empty place: " + ", ".join(self.names[q["k"] - 1].split(" *")[0] for q in sheets), flush=True)

    def _steps(self, q, L, A, under, front, a0):
        """The figure in its steps, each with its own soft edge; where something stands before it, it stays as the picture has it."""
        cv2, b = self.cv2, L["_box"]
        cut = np.s_[b[1]:b[3], b[0]:b[2]]
        h, w = b[3] - b[1], b[2] - b[0]
        y0, x0 = q["box"][0].start, q["box"][1].start
        F0 = {}
        for n, v in q["F"].items():                                                 # from the sheet's own box to that of the steps
            full = np.zeros((self.p.h, self.p.w, 3), np.float32)
            full[q["box"]] = v
            got = np.zeros((self.p.h, self.p.w), np.float32)
            got[q["box"]] = 1
            F0[n] = spread(full[cut], got[cut])
        free = cv2.GaussianBlur((cv2.dilate(front[cut], np.ones((5, 5), np.uint8)) < 0.02).astype(np.float32), (0, 0), 2.0)
        free = np.clip(free * 2 - 1, 0, 1)
        self.keys, steps = L["_keys"], []
        for k in range(len(self.keys)):
            a = A[k]
            f = {}
            for n in F0:
                s = np.maximum(L[n][k] - (1 - a[..., None]) * under[n][cut], 0) / np.maximum(a, 0.5)[..., None]
                s = F0[n] * (1 - free[..., None]) + s * free[..., None]
                f[n] = spread(s, ((a > 0.5) | ((free < 0.5) & (a0[cut] > 0.5))).astype(np.float32))
            steps.append((a, f))
        g = {n: np.asarray(self.base.get(n, 1.0), np.float32) if n != "rest" else np.float32(1) for n in F0}
        tone = []
        for a, f in steps:
            v = np.clip(sum(f[n] * g[n] for n in f) @ np.array([0.3, 0.6, 0.1], np.float32) * 2.0 ** self.p.ev * 1.6, 0, 1) ** 0.42
            tone.append(np.clip(255 * (v * a + 0.95 * (1 - a)), 0, 255).astype(np.uint8))
        dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        flow = [dis.calc(tone[k], tone[k + 1], None) for k in range(len(tone) - 1)]
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        q.update(steps=steps, flow=flow, gx=x, gy=y, box=cut, a=steps[0][0], F=steps[0][1])
        print(f"LIFE {len(steps)} steps of {w}x{h}, the largest step {max(np.percentile(np.hypot(*np.moveaxis(f, -1, 0)), 99.5) for f in flow):.1f} pixels", flush=True)

    def _now(self, q, gain, s):
        """(soft edge, colour) of a sheet at this moment."""
        cv2 = self.cv2
        if "steps" not in q or s is None:
            return q["a"], sum(v * gain[n] for n, v in q["F"].items() if np.any(gain[n]))
        e = float(np.clip(s, 0, 1)) * (len(self.keys) - 1)
        k = min(int(e), len(self.keys) - 2)
        u, f = e - k, q["flow"][k]
        near = dict(interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        m, n_ = (q["gx"] - u * f[..., 0], q["gy"] - u * f[..., 1]), (q["gx"] + (1 - u) * f[..., 0], q["gy"] + (1 - u) * f[..., 1])
        (a0, f0), (a1, f1) = q["steps"][k], q["steps"][k + 1]
        c0, c1 = (sum(v * gain[n] for n, v in z.items() if np.any(gain[n])) for z in (f0, f1))
        mix = lambda p, r: (1 - u) * cv2.remap(p, *m, **near) + u * cv2.remap(r, *n_, **near)
        return np.clip(mix(a0, a1), 0, 1), np.maximum(mix(c0, c1), 0)

    def _from(self, q, e):
        """For every delivered pixel that this sheet can reach: where on the sheet to read. (box in the delivered picture, x, y)"""
        cv2, mv = self.cv2, self.mv
        tx, ty = mv._at(e, mv.room + mv.grow * e, None, q["inv"])
        dx, dy = (tx - mv.X - mv.cx).astype(np.float32), (ty - mv.Y - mv.cy).astype(np.float32)
        rows, cols = q["box"]
        cut, k = np.s_[rows, cols], mv.k
        x0, x1 = max(0, int((tx[cut].min() + 0.5) * k) - 2), min(mv.W, int((tx[cut].max() + 0.5) * k) + 3)
        y0, y1 = max(0, int((ty[cut].min() + 0.5) * k) - 2), min(mv.H, int((ty[cut].max() + 0.5) * k) + 3)
        if x1 <= x0 or y1 <= y0:
            return None
        oy, ox = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        ox, oy = (ox + 0.5) / k - 0.5, (oy + 0.5) / k - 0.5
        sx, sy = ox.copy(), oy.copy()
        for _ in range(9):
            sx, sy = ox - cv2.remap(dx, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), oy - cv2.remap(dy, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return np.s_[y0:y1, x0:x1], sx, sy

    def light(self, g, e, s=None, hand=None, t=0.0, check=None):
        """The scene's light in the delivered picture: gains g, the camera at e, the figure at s."""
        cv2, mv, k = self.cv2, self.mv, self.mv.k
        gain = {n: (np.asarray(g.get(n, 1.0), np.float32) * np.asarray(self.base.get(n, 1.0), np.float32)) if n != "rest" else np.float32(1) for n in self.groups}
        enc, dec = (lambda v: np.sqrt(np.sqrt(np.maximum(v, 0)))), (lambda v: np.maximum(v, 0) ** 4)
        lin = sum(v * gain[n] for n, v in self.empty.items() if np.any(gain[n]))
        if hand:
            hand.lay(lin, g, t)
        mx, my, *_ = mv.maps(e)
        self.at = mx, my
        out = dec(cv2.remap(enc(lin), mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT))
        cover = np.zeros((mv.H, mv.W), np.float32)
        past = lambda u, v, W, H: (u < -1.5) | (u > W + 0.5) | (v < -1.5) | (v > H + 0.5)
        over = past(mx, my, self.p.w, self.p.h).astype(np.float32) if check is not None else None       # where the frame looks past the picture's border
        for q in reversed(self.sheets):
            at = self._from(q, e)
            if at is None:
                continue
            box, sx, sy = at
            a, f = self._now(q, gain, s)
            # outside its own box a sheet has no edge, but where the picture ends it goes on
            r0, c0 = q["box"][0].start, q["box"][1].start
            h, w = a.shape
            r1, c1 = r0 + h, c0 + w
            ends = (r0 == 0, r1 >= self.p.h, c0 == 0, c1 >= self.p.w)
            x, y = sx - c0, sy - r0
            x = np.where((x < 0) & ends[2], 0, np.where((x > w - 1) & ends[3], w - 1, x)).astype(np.float32)
            y = np.where((y < 0) & ends[0], 0, np.where((y > h - 1) & ends[1], h - 1, y)).astype(np.float32)
            A = np.clip(cv2.remap(a, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0), 0, 1)[..., None]
            C = dec(cv2.remap(enc(f), x, y, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE))
            if over is not None:
                over[box] = over[box] * (1 - A[..., 0]) + past(sx, sy, self.p.w, self.p.h) * A[..., 0]
            out[box] = out[box] * (1 - A) + C * A
            cover[box] = np.maximum(cover[box], A[..., 0])
        if check is not None:
            self._check(check, e, mx, my, cover)
            n = int((over > 0.02).sum())
            y, x = np.nonzero(over > 0.02)
            print(f"BORDER {check}: {n} pixels from past the still's border" + (f", x {x.min()}-{x.max()}, y {y.min()}-{y.max()}" if n else ""), flush=True)
            if n > 30:
                raise SystemExit("the camera goes past the border of the still: render it wider, or go less far")
        return out

    def _check(self, what, e, mx, my, cover):
        """Nothing that is uncovered may come from a picture that had somebody in it."""
        cv2 = self.cv2
        seen = cover < 0.95
        x, y = np.clip(np.round(mx).astype(int), 0, self.p.w - 1), np.clip(np.round(my).astype(int), 0, self.p.h - 1)
        new = seen & (self.taken[y, x] > 0.5)                                       # the empty place, where something stood in the still
        bad = seen & self.soiled[y, x]
        print(f"CHECK {what}: {100 * new.mean():.2f} % of the picture is newly uncovered, all of it from the empty place; {int(bad.sum())} pixels of it come from a picture with the things still in it", flush=True)
        if bad.sum() > 20:
            raise SystemExit("the clip would show somebody or something twice")

    def scatter(self, lin):
        """The light scattered in the lens, as Plate does it for the still."""
        cv2, k = self.cv2, self.mv.H / 1080.0
        top = np.minimum(lin, 60.0)
        o = lin - top * sum(w for _, w in BLOOM)
        for s, w in BLOOM:
            s, q = s * k, max(1, int(s * k / 6))
            small = cv2.resize(top, (self.mv.W // q, self.mv.H // q), interpolation=cv2.INTER_AREA) if q > 1 else top
            b = cv2.GaussianBlur(small, (0, 0), s / q, borderType=cv2.BORDER_REFLECT)
            o += w * (cv2.resize(b, (self.mv.W, self.mv.H), interpolation=cv2.INTER_LINEAR) if q > 1 else b)
        return np.maximum(o, 0)

    def print(self, lin):
        d = self.p.look(self.scatter(lin), self.p.lut, 2.0 ** self.p.ev, LO, HI)
        return self.cv2.GaussianBlur(d, (0, 0), 0.55 * self.mv.H / 1080.0)


def veil(npz, p, box=np.s_[:, :]):
    """What lies over the picture itself: the light scattered in the lens and in the air, by lamp."""
    keep = 1 - sum(w for _, w in BLOOM)
    with np.load(npz) as z:
        return {n: p.layers[n][box] - (0 if n.startswith("air") else keep * z[n][box].astype(np.float32)) for n in z.files}


class Walk:
    """Somebody who walks through: every picture of them as the clip's own camera sees it, laid over the moved still."""

    def __init__(self, npz, p, base, edge=14):
        import cv2
        self.cv2, self.p, self.base, self.edge = cv2, p, base, edge
        self.z = np.load(npz.replace(".layers.npz", ".walk.npz"))
        self.names = [str(n) for n in self.z["_groups"]]
        self.keep, self.veil = 1 - sum(w for _, w in BLOOM), veil(npz, p)
        self.sum, self.g = None, None

    def lay(self, e, i, g, mx, my):
        cv2, p = self.cv2, self.p
        if f"_box{i}" not in self.z.files:
            return e
        gain = lambda n: np.asarray(g.get(n, 1.0), np.float32) * np.asarray(self.base.get(n, 1.0), np.float32)
        now = {n: np.round(gain(n), 4).tolist() for n in self.veil}
        if now != self.g:
            self.sum, self.g = sum(v * gain(n) for n, v in self.veil.items()), now
        x0, y0, x1, y1 = (int(v) for v in self.z[f"_box{i}"])
        k = e.shape[1] / p.w
        y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        X, Y = (x + 0.5) * k - 0.5, (y + 0.5) * k - 0.5
        over = cv2.remap(self.sum, cv2.remap(mx, X, Y, cv2.INTER_LINEAR), cv2.remap(my, X, Y, cv2.INTER_LINEAR), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        lin = sum(self.z[f"{n}{i}"].astype(np.float32) * (gain(n) if n != "rest" else 1) for n in self.names) * self.keep + over
        d = p.print(np.maximum(lin, 0).astype(np.float32))
        h, w = d.shape[:2]
        q = np.clip(np.minimum(np.minimum(x - x0, x1 - 1 - x) if x0 > 0 and x1 < p.w else 1e3, np.minimum(y - y0, y1 - 1 - y)) / self.edge, 0, 1)
        m = (q * q * (3 - 2 * q)).astype(np.float32)
        X0, Y0, X1, Y1 = int(np.ceil(x0 * k)), int(np.ceil(y0 * k)), min(e.shape[1], int(x1 * k)), min(e.shape[0], int(y1 * k))
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        sx, sy = (xx + 0.5) / k - 0.5 - x0, (yy + 0.5) / k - 0.5 - y0
        big = cv2.remap(d, sx, sy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        m = cv2.remap(m, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
        e = e.copy()
        e[Y0:Y1, X0:X1] = e[Y0:Y1, X0:X1] * (1 - m) + big * m
        return e


def route(o):
    """The move's numbers. --arc: so much of the circle that the editor's rule gives."""
    spec = o.get("--move", "")
    spec = dict(spec) if isinstance(spec, dict) else numbers(spec)
    if "--arc" in o and spec:
        spec["arc"] = spec.get("arc", 0.0) * float(o["--arc"])
    return spec


def way(i):
    """<final>.way.json: where the clip's camera is in every picture of shot i, for hospital_bay_living.py."""
    npz, sec, o = ready(i, {})
    fps, f = 24.0, npz.replace(".layers.npz", ".camera.json")
    cam = json.load(open(f))
    with np.load(npz) as z:
        h, w = z[z.files[0]].shape[:2]
    t = np.arange(int(round(fps * float(o["--seconds"])))) / fps
    e = curve(t, sec, *(float(v) > 0 for v in o.get("--soft", "1/1").split("/")))
    apart = os.path.exists(npz.replace(".layers.npz", ".sheets.npz"))                # then the clip starts at the still itself, as in clip()
    mv = Move(route(o), npz, (1920, 1080), (w, h), float(o["--lens"]), cam["shift"], o.get("--plane"), e[-1], None if apart else o.get("--zoom"), 0.0 if apart else 0.5)
    F = np.array(cam["looks"], float)
    R0 = np.cross(F, (0, 0, 1.0))
    R0 /= np.linalg.norm(R0)
    A = np.stack([R0, -np.cross(R0, F), F])                                          # right, down, ahead in the world
    rows = []
    for k in e:
        R, T = mv.pose(k)
        B, C = R @ A, np.array(cam["loc"]) + T @ A
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = B[0], -B[1], -B[2], C
        rows.append(dict(camera=np.round(m, 7).tolist(), lens=cam["lens"] * (mv.room + mv.grow * k), shift=[v * (mv.room + mv.grow * k) for v in cam["shift"]]))
    json.dump(dict(fps=fps, over=sec, pictures=rows), open(npz.replace(".layers.npz", ".way.json"), "w"))
    print("WAY", i, len(rows), "pictures, enlarged", round(mv.room, 3), flush=True)


def clip(npz, out, o):
    import cv2
    grade = grade_chain().replace("alls=10:allf=u", "alls=10:allf=t+u")
    f = npz.replace(".layers.npz", ".camera.json")
    kept = json.load(open(f)) if os.path.exists(f) else {}                          # as the still was developed, unless this clip says otherwise
    p = Plate(npz, float(o.get("--exposure", kept.get("exposure", -2.0))))
    fps, sec = float(o.get("--fps", 24)), float(o.get("--seconds", 6))
    t = np.arange(int(round(fps * sec))) / fps
    frames = programme(o.get("--program", "hold"), t, int(o.get("--seed", 1)), o)
    whole = o.get("--program") in ("tv", "screen", "beacon", "wake", "walk")        # these say how bright a lamp is; the others how much of its light in the still is left
    base = {**{k: v for k, v in kept.get("gains", {}).items() if not (whole and k in frames[0])}, **parse(o.get("--gains"))}
    W, H = (int(v) for v in o.get("--deliver", f"{p.w}x{p.h}").split("x"))
    spec = route(o)
    goes = any(spec.get(k) for k in ("dolly", "arc", "truck", "lift"))
    boxes = o.get("--wind")
    span = float(o.get("--over", sec))                                              # the move is measured over the shot, not over its spare second
    way = curve(t, span, *(float(v) > 0 for v in o.get("--soft", "1/1").split("/")))
    apart = npz.replace(".layers.npz", ".sheets.npz")
    sheets = goes and not boxes and os.path.exists(apart)
    lives = o.get("--life") and os.path.exists(npz.replace(".layers.npz", ".live.npz"))
    if goes and not sheets and (lives or os.path.exists(npz.replace(".layers.npz", ".walk.npz"))) and not o.get("--unchecked"):
        raise SystemExit("somebody is in this picture and the camera goes round them: hospital_bay_peel.py first, or they are seen twice")
    mv = Move(spec, npz, (W, H), (p.w, p.h), float(o["--lens"]), tuple(float(v) for v in o.get("--shift", "0/0").split("/")), o.get("--plane"), way[-1], None if sheets else o.get("--zoom"), 0.0 if sheets else 0.5) if goes or boxes else None
    wind = Wind(mv, json.load(open(npz.replace(".layers.npz", ".camera.json"))), boxes, float(o.get("--force", 1.0))) if boxes else None
    b0 = npz.replace(".layers.npz", ".back0.layers.npz")
    q = Plate(npz, p.ev, b0) if goes and mv.back is not None and os.path.exists(b0) else None
    light, far = Mix(p, base), Mix(q, base) if q else None
    sheets = Sheets(npz, p, base, mv, tuple(frames[0])) if sheets else None
    figure = Life(npz, p, base) if lives and not sheets else None
    how = life(o.get("--life"), t, span) if lives else None
    hand = Hand(npz, p, base, bare=bool(sheets)) if lives and os.path.exists(npz.replace(".layers.npz", ".hand.npz")) else None
    walker = Walk(npz, p, base) if mv and os.path.exists(npz.replace(".layers.npz", ".walk.npz")) else None
    if q:                                                                           # the same surface in both: better from the one where nothing stands before it
        same = (q.hold > 0.5) & (np.abs(mv.back / mv.inv - 1) < 0.02)
        ys, xs = np.nonzero(q.hold.max(1))[0], np.nonzero(q.hold.max(0))[0]
        box = np.s_[max(0, ys[0] - 4):ys[-1] + 5, max(0, xs[0] - 4):xs[-1] + 5]
    sharp = "unsharp=5:5:0.35:5:5:0," if (W, H) != (p.w, p.h) else ""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    only = [int(v) for v in str(o["--pictures"]).split(",")] if "--pictures" in o else []
    flat = float(o.get("--flat", 0)) / 100.0                                         # per cent closer, the picture as it is: nothing in it uncovers anything

    def picture(i, g):
        if sheets:
            d = sheets.print(sheets.light(g, way[i], how[i] if lives else None, hand, t[i], f"picture {i}" if i in (len(t) - 1, int(round(span * fps)) - 1) or only else None))
            return walker.lay(d, i, g, *sheets.at) if walker else d
        lin, blown = light(g), None
        if figure:
            figure.lay(lin, g, how[i])
        if hand:
            hand.lay(lin, g, t[i])
        if wind:
            ax, ay, tw = wind.at(t[i])
            lin, blown = lin * tw[..., None], (ax, ay)
        d = p.print(lin)
        if mv:
            mx, my, bx, by, use = mv.maps(way[i], blown, q.hold if q else None)
            if q:
                d2 = d.copy()
                d2[box] = q.print(far(g)[box])
                d = np.where(same[..., None], d2, d)
            e = cv2.remap(d, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
            if q and use.any():
                e = np.where(use[..., None], cv2.remap(d2, bx, by, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT), e)
            d = walker.lay(e, i, g, mx, my) if walker else e
        elif flat:
            k, c, r = (1 + flat * way[i]) * W / p.w, p.w / 2 - 0.5, p.h / 2 - 0.5
            d = cv2.warpAffine(d, np.array([[k, 0, W / 2 - 0.5 - k * c], [0, k, H / 2 - 0.5 - k * r]], np.float32), (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        elif (W, H) != (p.w, p.h):
            d = cv2.resize(d, (W, H), interpolation=cv2.INTER_LANCZOS4)
        return d
    part = out.replace(".mp4", ".part.mp4")                                          # whole, or not there
    if only:                                                                         # some pictures by themselves, as they will be in the clip
        for i in only:
            write(np.clip(picture(i, frames[i]), 0, 1), out.replace(".mp4", f"_{i:03d}.png"), sharp + grade)
        return
    pipe = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", sharp + grade + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                             "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", part], stdin=subprocess.PIPE)
    for i, g in enumerate(frames):
        pipe.stdin.write(raw(np.clip(picture(i, g), 0, 1), 7 + i).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("ffmpeg failed")
    os.replace(part, out)
    print("RELIGHT", out, len(frames), "pictures", f"{W}x{H}", flush=True)


# ---------------------------------------------------------------- the shots of the plan that this tool makes
SET = dict(npz="student_room/final_wall_tv.layers.npz", program="screen", move="still", flat=2.0)                       # the set from behind: its light jumps over the wall
RUN = dict(npz="student_room/final_{cam}_tv.layers.npz", program="screen")         # 2.00a to 2.02b: each begins in the light that the one before it ends with
STREET = dict(npz="pavement/final_{cam}_one_in_the_morning.layers.npz", program="hold", wind=[(7.35, 9.3, -9.6, 18.9, 0.06, 2.3, "leaves"), (8.9, 30.0, -9.6, 18.9, 2.0, 12.0, "twigs")])
LAB = dict(npz="teaching_lab/final_{cam}_day.layers.npz")
SHOTS = {
    "0.01a": dict(npz="hospital_bay/final_{cam}_night.layers.npz", program="tremble", at=2.3, life="sinks", frames=127, arc=0.5),
    "2.27b": dict(npz="hospital_bay/final_him_far_night.layers.npz", program="hold", life="breathes"),
    "0.05a": dict(SET, looks="sea:0.1:0.3,night:0.9:0.1,lab:-0.8:0.3,ice:0.6:-0.5", cuts="0.370,1.287,2.162"),                 # frames 9, 31, 52
    "2.00a": dict(SET, looks="ice:-0.7:-0.3,night:0.8:0.2:1.16,sea:-0.2:0.5,lab:0.9:-0.2,night:-0.5:0.2:1.22,sea:0.6:-0.3", cuts="0.708,1.917,2.583,4.292,5.125", offset=3), "2.01a": dict(RUN, life="leans", looks="sea:0.6:-0.3,night:-0.6:0.2,ice:0.5:0.3,lab:-0.4:0.2", cuts="0.958,2.375,4.083", offset=8),
    "2.02a": dict(RUN, looks="lab:-0.4:0.2,sea:0.5:0.3,night:-0.6:-0.1", cuts="0.917,2.292", offset=11), "2.02b": dict(RUN, looks="night:-0.7:0.1:1.22,ice:-0.4:0.3:0.86,sea:-0.6:0.3:0.96", cuts="0.750,1.958", offset=14),
    "2.04a": dict(LAB, program="cloud", life="breathes"), "2.04b": dict(LAB, program="walk", names="t3,t2,t1", step=0.95, wait=0.55),
    "2.05a": dict(npz="student_room/final_{cam}_day.layers.npz", program="cloud"),
    "2.08a": dict(npz="lockers/final_{cam}_night.layers.npz", program="wake", names="t8,t7,t6,t5,t4,t3,t2,t1", found=0.9, life="breathes"),
    "2.10a": dict(SET, looks="night:-0.7:0.1,lab:0.7:0.2,sea:-0.7:-0.2", cuts="0.333,0.875", stop=1.25, offset=6),      # it stops in the word "television" (1.05 to 1.73)
    "2.29a": dict(npz="student_room/final_chair_tv_goes_off.layers.npz", program="screen", looks="sea:0.2:0.3,sea:0.2:0.3", cuts="99", offset=5, off=0.75),
    "2.20a": dict(STREET), "2.21a": dict(STREET), "4.05a": dict(STREET, npz="pavement/final_{cam}_winter_day.layers.npz", force=0.8),
}
EDIT = os.path.join(HERE, "..", "..", "edit")


def travels(shots, k, npz, cam):
    """What the camera does in shot k of the cut, by the editor's own rule: {"--move", "--zoom", "--soft"}; nothing where it stands still."""
    sys.path.insert(0, EDIT)
    import moves
    if "still" in shots[k]["move"] or not any(w in shots[k]["move"] for w in ("push", "pull", "track", "drift", "rise", "slide")):
        return {}
    m = moves.spec(shots, k)
    import depth
    z, lens = depth.load(["millimetres", npz.replace(".layers.npz", "_depth.png")], (1920, 1080))
    way, zoom, _ = moves.rig(m, z, lens, (1920, 1080))
    return {"--move": dict(way), "--zoom": float(zoom), "--soft": f"{int(m['soft_start'])}/{int(m['soft_end'])}"}


def ready(i, extra):
    """(layers, seconds in the cut, everything clip() wants to know) for a shot."""
    plan = {q["id"]: q for q in json.load(open(os.path.join(HERE, "..", "..", "design", "shotplan.json")))["shots"]}
    q, c = plan[i], dict(SHOTS[i])
    npz = os.path.join(OUT, c.pop("npz").format(cam=q["cam"]))
    sec = float(q["sec"])
    o, cam = {"--" + k: v for k, v in c.items() if k != "frames"}, npz.replace(".layers.npz", ".camera.json")
    cut = os.path.join(EDIT, "cut.json")
    if os.path.exists(cut):                                                         # as long as the cut has it, and never shorter than the plan
        S = json.load(open(cut))["shots"]
        k = next((k for k, r in enumerate(S) if r["id"] == i), None)
        if k is not None:
            sec = c.get("frames", S[k]["frames"]) / 24.0
            if "run" in c:
                o["--offset"] = c["offset"] + (S[k]["start"] - next(r["start"] for r in S if r["id"] == c["run"])) / 24.0
            if "move" in c:                                                         # a clip that has a move of its own where the cut says "still"
                S[k]["move"] = c["move"]
                del o["--move"]
            if "--move" not in o and "--move" not in extra:
                o.update(travels(S, k, npz, cam))
    o = {"--seconds": sec + 1.0, "--over": sec, "--deliver": "1920x1080", **o}
    if "--move" in {**o, **extra} or "--wind" in o:
        cam = json.load(open(cam))
        o.update({"--lens": cam["lens"], "--shift": "/".join(str(v) for v in cam["shift"]), "--plane": o.get("--plane", cam["focus"])})
    o.update(extra)
    return npz, sec, o


def shot(i, extra):
    npz, sec, o = ready(i, extra)
    marks(i, sec, o)
    clip(npz, o.get("--out", os.path.join(OUT, "..", "clips", i + ".mp4")), o)


def marks(i, sec, o):
    """out/clips/marks.json: what happens when in a clip, in seconds from its first picture, for the sound and the cut."""
    m = dict(shot=round(sec, 3))
    if o.get("--program") == "wake":
        m["lamps"] = [dict(lamp=q, click=a, hum=b) for q, (a, b) in zip(o["--names"].split(","), wakes(sec, o["--names"].split(","), found=float(o.get("--found", 1.0))))]
    if o.get("--program") == "tremble":
        m["the tube trembles"] = [float(o["--at"]), float(o["--at"]) + 0.55]
        m["the clock's second hand"] = [q + 0.5 for q in range(int(sec + 0.5))]
    if o.get("--program") == "walk":
        m["lamps"] = [dict(lamp=q, click=round(float(o.get("--wait", 0.5)) + (k - int(o.get("--from", 1))) * float(o.get("--step", 0.9)) + 0.11 * math.sin(k * 2.4), 3)) for k, q in enumerate(o["--names"].split(","), 1)]
    for k, w in (("--stop", "the television light stands still"), ("--off", "the television goes off")):
        if k in o:
            m[w] = float(o[k])
    note(i, m)


def note(i, m):
    f = os.path.join(OUT, "..", "clips", "marks.json")
    os.makedirs(os.path.dirname(f), exist_ok=True)
    d = json.load(open(f)) if os.path.exists(f) else {}
    d[i] = m
    json.dump(dict(sorted(d.items())), open(f, "w"), indent=1)


def main():
    a = sys.argv[1:]
    if a[0] == "table":
        return table()
    if a[0] == "way":
        return way(a[1])
    if "--list" in a:
        print(*LOOKS)
        return
    if a[0] == "shot":
        ids = [q for q in a[1:] if q in SHOTS]
        o = {a[i]: a[i + 1] for i in range(1, len(a) - 1) if a[i].startswith("--")}
        for i in ids:
            shot(i, o)
        return
    kind, npz, out = a[:3]
    o = {a[i]: a[i + 1] for i in range(3, len(a) - 1) if a[i].startswith("--")}
    if kind == "still":
        p = Plate(npz, float(o.get("--exposure", -2.0)))
        write(p.picture(parse(o.get("--gains"))), out, grade_chain())
        chk = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", out, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
        print("RELIGHT", out, measure(np.frombuffer(chk, np.uint8)), "| groups", *p.names)
        return
    clip(npz, out, o)


if __name__ == "__main__":
    main()
