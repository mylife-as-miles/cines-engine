"""Light that moves, from one render: mixes the kept light layers of a picture (see hospital_bay_layers.py) into stills or clips.
No Blender at mixing time: runs in the graphics Python, a few pictures a second.

    $GFXPY scenes/stages/hospital_bay_relight.py still <x.layers.npz> <out.png> [--gains "bay=1,hall=.5,flicker=.2/.3/.4"] [--exposure -2]
    $GFXPY scenes/stages/hospital_bay_relight.py clip  <x.layers.npz> <out.mp4> --program tube|walk|tv|beacon [--seconds 6] [--fps 24] [--seed 1] [--gains ...]

A gain is a number or r/g/b. Programs:
    tube    hospital_bay: the unsteady tube: long steady spells, a dip, a stutter, it catches again
    walk    lockers: lamps t1 .. t8 wake one after the other as somebody walks (--step seconds a lamp; --from first lit)
    tv      student_room: a programme nobody can see: shots of one to five seconds, each its own light, drifting inside (--list shows the looks)
    beacon  pavement: the light bar's twelve modules lit one after the other, two beams opposite each other going round (--turns a second)

The print is the stage's: AgX through a table that Blender wrote once (out/stages/agx_base.npz, made by
`<bpy python> -I scenes/stages/hospital_bay_relight.py table`), then the same grade chain in ffmpeg.
"""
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
        d = self.look(lin, self.lut, 2.0 ** self.ev, LO, HI)
        return self.cv2.GaussianBlur(d, (0, 0), 0.55 * self.h / 1080.0) if self.h >= 800 else d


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


def walk(t, k, first, step, last=None):
    """Lamp k (from 1): a starter's two blinks, then it runs up in a second."""
    on = (k - first) * step
    if k < first:
        return np.ones_like(t)
    if last and k > last:
        return np.zeros_like(t)
    u = t - 0.5 - on
    g = np.where(u < 0, 0.0, np.where(u < 0.05, 0.55, np.where(u < 0.17, 0.02, np.where(u < 0.22, 0.75, np.where(u < 0.30, 0.10, 0.80 + 0.20 * np.clip((u - 0.30) / 1.1, 0, 1))))))
    return g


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
    if name == "walk":
        first, step, last = int(args.get("--from", 1)), float(args.get("--step", 0.9)), int(args.get("--last", 0)) or None
        K = {f"t{k}": walk(t, k, first, step, last) for k in range(1, 9)}
        return [{k: float(v[i]) for k, v in K.items()} for i in range(n)]
    if name == "tv":
        names, order, at = [k for k in LOOKS if k not in ("black", "red")], [], 0.0
        last = None
        while at < t[-1] + 1:
            k = names[rng.integers(len(names))]
            if k == last:
                continue
            if rng.random() < 0.12:
                order.append((at, "black", 0, 0, 0))
                at += rng.uniform(0.15, 0.5)
            order.append((at, k, rng.uniform(-0.5, 0.5), rng.uniform(-0.3, 0.3), rng.uniform(0.85, 1.2)))
            at += rng.uniform(0.9, 3.6)
            last = k
        out = []
        for v in t:
            a, k, sx, sy, lv = [o for o in order if o[0] <= v][-1]
            u = v - a
            g = tv_tiles(k, wob=(sx * math.sin(u * 0.9 + sx * 9), sy * math.sin(u * 0.7 + sy * 7)))
            lv *= 1 + 0.10 * math.sin(u * 2.1 + sx * 20) + 0.05 * math.sin(u * 5.3 + sy * 31)
            out.append({q: [c * lv for c in w] for q, w in g.items()})
        return out
    if name == "beacon":                                                            # b1 .. b12 round the bar; each picture is open for half its time
        w, sh = 360.0 * float(args.get("--turns", 0.95)), 0.5 * (t[1] - t[0] if n > 1 else 1 / 24)
        return [{k: sum(beacon(float(args.get("--start", 0)) + w * (v + sh * q))[k] for q in (0.0, 0.33, 0.67, 1.0)) / 4 for k in beacon(0)} for v in t]
    raise SystemExit(f"unknown programme {name}")


def main():
    a = sys.argv[1:]
    if a[0] == "table":
        return table()
    if "--list" in a:
        print(*LOOKS)
        return
    kind, npz, out = a[:3]
    o = {a[i]: a[i + 1] for i in range(3, len(a) - 1) if a[i].startswith("--")}
    grade = grade_chain()
    p = Plate(npz, float(o.get("--exposure", -2.0)))
    base = parse(o.get("--gains"))
    if kind == "still":
        d = p.picture(base)
        write(d, out, grade)
        chk = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", out, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
        print("RELIGHT", out, measure(np.frombuffer(chk, np.uint8)), "| groups", *p.names)
        return
    fps, sec = float(o.get("--fps", 24)), float(o.get("--seconds", 6))
    t = np.arange(int(round(fps * sec))) / fps
    frames = programme(o["--program"], t, int(o.get("--seed", 1)), o)
    pipe = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{p.w}x{p.h}", "-r", str(fps), "-i", "-", "-vf", grade.replace("alls=4:allf=u", "alls=4:allf=t+u") + ",format=yuv420p",
                             "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i, g in enumerate(frames):
        pipe.stdin.write(raw(p.picture({**base, **g}), 7 + i).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("ffmpeg failed")
    print("RELIGHT", out, len(frames), "pictures")


if __name__ == "__main__":
    main()
