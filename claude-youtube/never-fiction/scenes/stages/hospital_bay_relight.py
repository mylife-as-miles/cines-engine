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
    wake    lockers: a dark corridor whose lamps come on one after the other, away from us, each with its own flicker; the last one has
            caught --found seconds (1.0) before the cut. Times of every lamp: wakes(), and out/clips/marks.json for the sound
    tv      student_room: a programme nobody can see: shots of one to three seconds, each its own light, drifting inside (--list shows the
            looks). --offset: where in the programme this clip begins, so that cuts of the film don't jump in it; --stop: from this second
            the light stands still, a pause; --off: at this second the set is switched off
    beacon  pavement: the light bar's twelve modules lit one after the other, two beams opposite each other going round (--turns a second)
Moves (from <name>_depth.png beside the layers): push:3 pull:3 (per cent, on the plane of --plane metres), drift:5 (the camera slides to the
right, minus to the left, and keeps looking at that plane: what is far away shifts by this share of the width), track:6 (the same without
turning back); drift:2.5+push:1 is both. Speed as in edit/moves.py: half at a cut, whole in the middle; --soft 0/1: the move comes over the
cut before at full speed (1/0: it goes on after this one). --wind: what the wind moves, see the class Wind.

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
    exec(src[a:src.index('noise=alls=4:allf=u")', a) + len('noise=alls=4:allf=u")')], env)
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
    def __init__(self, npz, exposure=-2.0):
        import cv2
        self.cv2 = cv2
        cv2.setNumThreads(int(os.environ.get("OMP_NUM_THREADS", 2)))
        with np.load(npz) as z:
            self.layers = {n: z[n].astype(np.float32) for n in z.files}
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


def wakes(over, n=8, first=0.17, found=1.0, fps=24.0):
    """[(click, catches)] of each lamp in seconds from the first picture of a shot that lasts `over` seconds: an even walk, not a clock."""
    a = [len(STRIKES[k % len(STRIKES)]) / fps for k in range(n)]
    c = np.linspace(first + a[0], over - found, n)
    gap = (c[-1] - c[0]) / (n - 1)
    c[1:-1] += gap * np.array([0.07, -0.05, 0.04, -0.08, 0.06, -0.03, 0.05, -0.06])[: n - 2]
    return [(round(round((q - d) * fps) / fps, 4), round(round(q * fps) / fps, 4)) for q, d in zip(c, a)]


def wake(t, over, names, first=0.17, found=1.0, fps=24.0):
    """Gains of every lamp at every moment."""
    out = {}
    for k, (q, (click, catch)) in enumerate(zip(names, wakes(over, len(names), first, found, fps))):
        s, i = np.array(STRIKES[k % len(STRIKES)]), np.round((np.asarray(t) - click) * fps).astype(int)
        v = np.maximum(np.asarray(t) - catch, 0.0)
        out[q] = np.where(i < 0, 0.0, np.where(i < len(s), s[np.clip(i, 0, len(s) - 1)], 0.80 + 0.20 * (1 - np.exp(-v / 0.45))))
    return out


LOOKS = {                                                                           # the light of a shot on the screen: mean colour, its tilt across and up, its level
    "night": ((0.10, 0.22, 0.62), (0.35, -0.2), 0.45), "day": ((0.72, 0.86, 1.00), (-0.25, 0.35), 1.15), "white": ((0.90, 0.96, 1.00), (0.0, 0.1), 1.55),
    "room": ((0.22, 0.34, 0.52), (-0.5, 0.1), 0.50), "sea": ((0.16, 0.52, 0.80), (0.1, 0.55), 0.95), "black": ((0.05, 0.07, 0.12), (0.0, 0.0), 0.10),
    "lab": ((0.30, 0.66, 0.72), (0.45, 0.2), 0.80), "face": ((0.46, 0.50, 0.66), (-0.15, -0.25), 0.72), "red": ((0.52, 0.10, 0.16), (0.3, -0.3), 0.42),
}


def tv_tiles(look, nx=3, ny=2, wob=(0.0, 0.0)):
    c, (tx, ty), lv = LOOKS[look]
    g = {}
    for j in range(ny):
        for i in range(nx):
            x, y = (i / (nx - 1) - 0.5) * 2 if nx > 1 else 0, (j / (ny - 1) - 0.5) * 2 if ny > 1 else 0
            k = lv * max(0.05, 1 + (tx + wob[0]) * x + (ty + wob[1]) * y)
            g[f"tv{j * nx + i + 1}"] = [k * v for v in c]
    return g


def tv(t, seed=1, offset=0.0, stop=None, off=None):
    """The set's light at every moment of a clip. One programme for the whole film: the same seed gives the same cuts, so a clip that
    begins at `offset` carries on where the last one ended."""
    rng = np.random.default_rng(seed)
    t = np.asarray(t, float) + offset
    if stop is not None:
        t = np.minimum(t, offset + float(stop))
    names, order, at, last = [k for k in LOOKS if k not in ("black", "red")], [], -3.0, None
    while at < t[-1] + 2:
        k = names[rng.integers(len(names))]
        dur, black, sx, sy, lv = rng.uniform(0.75, 2.5), rng.random() < 0.10, rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.3), rng.uniform(0.85, 1.2)
        if k == last or (last and abs(LOOKS[k][2] - LOOKS[last][2]) < 0.12):        # two shots in a row must not look alike on the wall
            continue
        if black:
            order.append((at, "black", 0, 0, 1))
            at += 0.25
        order.append((at, k, sx, sy, lv))
        at += dur
        last = k
    out = []
    for i, v in enumerate(t):
        a, k, sx, sy, lv = [o for o in order if o[0] <= v][-1]
        u = v - a
        g = tv_tiles(k, wob=(sx * math.sin(u * 0.9 + sx * 9), sy * math.sin(u * 0.7 + sy * 7)))
        lv *= 1 + 0.10 * math.sin(u * 2.1 + sx * 20) + 0.05 * math.sin(u * 5.3 + sy * 31)
        if off is not None:                                                         # the backlight dies in two pictures
            lv *= float(np.interp(v - offset - float(off), [0.0, 0.03, 0.09], [1.0, 0.22, 0.0]))
        out.append({q: [c * lv for c in w] for q, w in g.items()})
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
    if name == "wake":
        K = wake(t, float(args.get("--over", t[-1])), args.get("--names", "t1,t2,t3,t4,t5,t6,t7,t8").split(","), found=float(args.get("--found", 1.0)))
        return [{q: float(K[q][i]) for q in K} for i in range(n)]
    if name == "walk":
        first, step, last = int(args.get("--from", 1)), float(args.get("--step", 0.9)), int(args.get("--last", 0)) or None
        names = args.get("--names", "t1,t2,t3,t4,t5,t6,t7,t8").split(",")
        K = {q: walk(t, k, first, step, last, float(args.get("--wait", 0.5))) for k, q in enumerate(names, 1)}
        return [{k: float(v[i]) for k, v in K.items()} for i in range(n)]
    if name == "hold":
        return [{} for _ in t]
    if name == "tv":
        return tv(t, seed, float(args.get("--offset", 0)), args.get("--stop"), args.get("--off"))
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
                    if hi > lo * jump + 0.004:                                      # an edge: what is behind it is another thing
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
        """What the camera newly sees behind an edge: the farther neighbour goes on, mirrored."""
        H, W = z.shape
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
        return mx, my
    return lay, fill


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


class Move:
    """Where each pixel of the delivered picture comes from. spec as in the head of this file; last: how far the move gets (1: to the cut)."""

    def __init__(self, spec, npz, size, still, lens, shift=(0.0, 0.0), plane=None, last=1.0):
        import cv2
        self.cv2, (self.W, self.H), (self.w, self.h) = cv2, size, still
        self.amt = dict(push=0.0, pull=0.0, drift=0.0, track=0.0)
        for part in spec.split("+"):
            k, v = (part.split(":") + ["0"])[:2]
            if k != "hold":
                self.amt[k] = float(v) / 100.0
        d = cv2.imread(npz.replace(".layers.npz", "_depth.png"), cv2.IMREAD_UNCHANGED)
        if d is None:
            raise SystemExit(f"no depth beside {npz}")
        d = cv2.resize(d.astype(np.float32) / 1000.0, (self.w, self.h), interpolation=cv2.INTER_NEAREST)
        d = cv2.medianBlur(np.maximum(d, 0.05), 3)
        self.inv = 1.0 / cv2.erode(d, np.ones((3, 3), np.uint8))                    # a near thing keeps its soft edge with it
        self.Z = float(plane) if plane else float(np.median(d[self.h // 3: 2 * self.h // 3, self.w // 3: 2 * self.w // 3]))
        self.f, self.k = lens / 36.0 * self.w, self.W / self.w
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.X, self.Y = x - self.w * (0.5 - shift[0]) + 0.5, y - (self.h * 0.5 + shift[1] * self.w) + 0.5
        self.cx, self.cy = self.w * (0.5 - shift[0]) - 0.5, self.h * 0.5 + shift[1] * self.w - 0.5
        self.lay, self.fill = _warp()
        self.room = 1.0
        if self.amt["drift"] or self.amt["track"]:                                  # a little inside the picture, so that no edge comes in
            need = 1.0
            for e in (0.0, float(last)):
                tx, ty = self._at(e, 1.0)
                c, r = self.w / 2 - 0.5, self.h / 2 - 0.5
                l, q, o, u = float(tx[:, 0].max()), float(tx[:, -1].min()), float(ty[0].max()), float(ty[-1].min())
                need = max(need, c / (c - max(0.0, l)), c / (c - max(0.0, self.w - 1 - q)), r / (r - max(0.0, o)), r / (r - max(0.0, self.h - 1 - u)))
            self.room = min(need, 1.12)
            print(f"MOVE {spec}: enlarged {self.room:.3f} so that no edge shows{' (it would take %.3f)' % need if need > self.room else ''}; plane {self.Z:.2f} m", flush=True)

    def _at(self, e, room, blown=None):
        """Where every pixel of the still goes (still's pixels) at e, 0 .. 1 along the move. blown: metres that the thing at each pixel
        has been moved by the wind, (right, up) as the camera sees it."""
        inv, Z, a = self.inv, self.Z, self.amt
        x, y = (self.X, self.Y) if blown is None else (self.X + blown[0] * inv * self.f, self.Y - blown[1] * inv * self.f)
        for k in ("drift", "track"):
            if a[k]:
                x = x - a[k] * self.w * Z * (e - 0.5) * (inv - (1 / Z if k == "drift" else 0.0))
        dz = Z * ((1 - 1 / (1 + a["push"])) * e + (1 - 1 / (1 + a["pull"])) * (1 - e))
        if dz:
            w = 1.0 / np.maximum(1 - dz * inv, 0.15)
            x, y = x * w, y * w
        c, r = self.w / 2 - 0.5, self.h / 2 - 0.5
        return (x + self.cx - c) * room + c, (y + self.cy - r) * room + r

    def maps(self, e, blown=None):
        """Where to read the still (its pixels) for every pixel of the delivered picture."""
        tx, ty = self._at(e, self.room, blown)
        k = self.k
        tx, ty = ((tx + 0.5) * k - 0.5).astype(np.float32), ((ty + 0.5) * k - 0.5).astype(np.float32)
        mx, my, z = self.lay(tx, ty, self.inv.astype(np.float32), self.W, self.H, k, 1.035, 8)
        return self.fill(mx, my, z, 40)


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


def clip(npz, out, o):
    import cv2
    grade = grade_chain().replace("alls=4:allf=u", "alls=4:allf=t+u")
    p = Plate(npz, float(o.get("--exposure", -2.0)))
    base = parse(o.get("--gains"))
    fps, sec = float(o.get("--fps", 24)), float(o.get("--seconds", 6))
    t = np.arange(int(round(fps * sec))) / fps
    frames = programme(o.get("--program", "hold"), t, int(o.get("--seed", 1)), o)
    W, H = (int(v) for v in o.get("--deliver", f"{p.w}x{p.h}").split("x"))
    spec = o.get("--move", "")
    boxes = o.get("--wind")
    if boxes and not spec:
        spec = "hold"
    span = float(o.get("--over", sec))                                              # the move is measured over the shot, not over its spare second
    way = curve(t, span, *(float(v) > 0 for v in o.get("--soft", "1/1").split("/")))
    mv = Move(spec, npz, (W, H), (p.w, p.h), float(o["--lens"]), tuple(float(v) for v in o.get("--shift", "0/0").split("/")), o.get("--plane"), way[-1]) if spec and spec != "still" else None
    wind = Wind(mv, json.load(open(npz.replace(".layers.npz", ".camera.json"))), boxes, float(o.get("--force", 1.0))) if boxes else None
    sharp = "unsharp=5:5:0.35:5:5:0," if (W, H) != (p.w, p.h) else ""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    pipe = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", sharp + grade + ",format=yuv420p",
                             "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    still, moving = None, None
    for i, g in enumerate(frames):
        mine = tuple(sorted(n for n in g if n in p.layers))
        if mine != moving:                                                          # what does not change is summed once
            still = sum((p.layers[n] * np.asarray(base.get(n, 1.0), np.float32) for n in p.layers if n not in mine and np.any(np.asarray(base.get(n, 1.0)))), np.zeros((p.h, p.w, 3), np.float32))
            moving = mine
        lin = still + sum((p.layers[n] * (np.asarray(g[n], np.float32) * np.asarray(base.get(n, 1.0), np.float32)) for n in mine), np.zeros((p.h, p.w, 3), np.float32))
        blown = None
        if wind:
            ax, ay, tw = wind.at(t[i])
            lin, blown = lin * tw[..., None], (ax, ay)
        d = p.print(lin)
        if mv:
            mx, my = mv.maps(way[i], blown)
            d = cv2.remap(d, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        elif (W, H) != (p.w, p.h):
            d = cv2.resize(d, (W, H), interpolation=cv2.INTER_LANCZOS4)
        pipe.stdin.write(raw(np.clip(d, 0, 1), 7 + i).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("ffmpeg failed")
    print("RELIGHT", out, len(frames), "pictures", f"{W}x{H}", flush=True)


# ---------------------------------------------------------------- the shots of the plan that this tool makes
ROOM = dict(npz="student_room/final_{cam}_tv.layers.npz", program="tv", gains="street=1,day=0")
STREET = dict(npz="pavement/final_{cam}_one_in_the_morning.layers.npz", program="hold", wind=[(7.35, 9.3, -9.6, 18.9, 0.06, 2.3, "leaves"), (8.9, 30.0, -9.6, 18.9, 2.0, 12.0, "twigs")])
SHOTS = {
    "0.05a": dict(ROOM, seed=5, offset=40.0),
    "2.00a": dict(ROOM, seed=5, offset=0.0), "2.01a": dict(ROOM, seed=5, offset=6.5, move="push:3"),
    "2.02a": dict(ROOM, seed=5, offset=12.4, move="drift:2.5+push:1"), "2.02b": dict(ROOM, seed=5, offset=16.0, move="drift:2.5+push:1"),
    "2.04b": dict(npz="teaching_lab/final_{cam}_day.layers.npz", program="walk", names="t3,t2,t1", step=0.95, wait=0.55, move="drift:4.9", soft="0/1"),
    "2.08a": dict(npz="lockers/final_{cam}_night.layers.npz", program="wake", gains="yard=0.12"),
    "2.10a": dict(ROOM, seed=5, offset=60.0, stop=1.25),
    "2.29a": dict(ROOM, npz="student_room/final_chair_tv_goes_off.layers.npz", seed=5, offset=80.0, off=0.75),
    "2.20a": dict(STREET, move="push:3"), "2.21a": dict(STREET), "4.05a": dict(STREET, npz="pavement/final_{cam}_winter_day.layers.npz", gains="", move="push:3", force=0.8),
}


def shot(i, extra):
    plan = {q["id"]: q for q in json.load(open(os.path.join(HERE, "..", "..", "design", "shotplan.json")))["shots"]}
    q, c = plan[i], dict(SHOTS[i])
    npz = os.path.join(OUT, c.pop("npz").format(cam=q["cam"]))
    sec = float(q["sec"])
    cut = os.path.join(HERE, "..", "..", "edit", "cut.json")
    if os.path.exists(cut):                                                         # as long as the cut has it, and never shorter than the plan
        sec = max([sec] + [r["frames"] / 24.0 for r in json.load(open(cut))["shots"] if r["id"] == i])
    o = {"--seconds": sec + 1.0, "--over": sec, "--deliver": "1920x1080", **{"--" + k: v for k, v in c.items()}}
    if "--move" in o or "--wind" in o:
        cam = json.load(open(npz.replace(".layers.npz", ".camera.json")))
        o.update({"--lens": cam["lens"], "--shift": "/".join(str(v) for v in cam["shift"]), "--plane": o.get("--plane", cam["focus"])})
        o.setdefault("--move", "hold")
    o.update(extra)
    marks(i, sec, o)
    clip(npz, o.get("--out", os.path.join(OUT, "..", "clips", i + ".mp4")), o)


def marks(i, sec, o):
    """out/clips/marks.json: what happens when in a clip, in seconds from its first picture, for the sound and the cut."""
    m = dict(shot=round(sec, 3))
    if o.get("--program") == "wake":
        m["lamps"] = [dict(click=a, hum=b) for a, b in wakes(sec, found=float(o.get("--found", 1.0)))]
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
