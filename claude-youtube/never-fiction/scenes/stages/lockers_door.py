"""A metal door comes down: shot 2.08b, made from two pictures of the same camera, one with the door shut, one with it open.

    $GFXPY scenes/stages/lockers_door.py <shut.layers.npz> <open.layers.npz> <out.mp4> [--seconds 3.9] [--fps 24] [--deliver 1920x1080]
            [--start 0.30] [--fall 1.05] [--up 1: it goes up instead] [--gains "t1=1,t2=1"] [--still 0.9 out.png]

The door is a plane. Every pixel that looks at it knows where on the door's plane it looks, so the sheet is the shut picture's own,
carried up by as much as the foot of the door is off the floor, lit by the light of the height where it is now, and smeared along its
way while the shutter is open. Below the foot we see the open picture, its light going as the gap closes. It falls by its own weight,
strikes the floor, comes back two centimetres, rattles, and stands still. The blow is printed, in seconds: the sound goes there.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import hospital_bay_relight as rl  # noqa: E402

HALF, Y0, PITCH, DOOR, UP, NUMBER = 0.80, -2.6, 1.24, 0.98, 1.38, 5                       # as in lockers.py
YM, PLANE = Y0 + PITCH * (NUMBER + 0.5), HALF + 0.004
LAMP = (0.06, 2.74)                                                                       # x and height of the tubes
FOOT = 0.074                                                                              # the bar and its seal


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def height(t, start, fall):
    """How far the door's foot is off the floor at t, and the moment it strikes."""
    hit = start + fall
    if t <= start:
        return UP
    if t < hit:
        u = (t - start) / fall
        return UP * (1 - (0.16 * u + 0.84 * u ** 2.15))
    at, h = t - hit, 0.0
    for high, long in ((0.021, 0.150), (0.006, 0.085)):
        if at < long:
            return high * 4 * (at / long) * (1 - at / long)
        at -= long
    return h


def opens(t, start, rise):
    """The same door pushed up by hand: heavy at first, then its spring takes it; it knocks at the top and hangs."""
    if t <= start:
        return 0.0
    if t < start + rise:
        u = (t - start) / rise
        a, b = u ** 1.9, (1 - u) ** 1.55
        return UP * a / (a + b)
    at = t - start - rise
    return UP - (0.016 * math.sin(math.pi * at / 0.16) if at < 0.16 else 0.004 * math.sin(math.pi * (at - 0.16) / 0.10) if at < 0.26 else 0.0)


class Door:
    def __init__(self, shut, opened, gains):
        import cv2
        self.cv2 = cv2
        with open(shut.replace(".layers.npz", ".camera.json")) as f:
            ev = json.load(f).get("exposure", -2.0)
        self.A, self.B = rl.Plate(shut, ev), rl.Plate(opened, ev)
        self.h, self.w = self.A.h, self.A.w
        with open(shut.replace(".layers.npz", ".camera.json")) as f:
            cam = json.load(f)
        self.loc, fwd = np.array(cam["loc"], np.float64), np.array(cam["looks"], np.float64)
        self.f = cam["lens"] / 36.0 * self.w
        self.cx, self.cy = self.w * (0.5 - cam["shift"][0]) - 0.5, self.h * 0.5 + cam["shift"][1] * self.w - 0.5
        r = np.cross(fwd, (0, 0, 1.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, fwd)
        self.R = np.stack([r, u, fwd])
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        d = fwd + ((x - self.cx) / self.f)[..., None] * r - ((y - self.cy) / self.f)[..., None] * u
        self.ray = d
        k = (PLANE - self.loc[0]) / np.where(np.abs(d[..., 0]) < 1e-6, 1e-6, d[..., 0])
        self.Y, self.Z = self.loc[1] + k * d[..., 1], self.loc[2] + k * d[..., 2]          # where on the door's plane each pixel looks
        da, db = (self._depth(q) for q in (shut, opened))
        inside = (np.abs(self.Y - YM) < DOOR / 2) & (self.Z > -0.01) & (self.Z < UP + 0.3) & (k > 0)
        hole = inside & (np.abs(db - da) > 0.012 + 0.05 * np.clip(0.25 - self.Z, 0, 0.25))
        hole |= inside & (self.Z < 0.10) & (np.abs(self.Y - YM) < DOOR / 2 - 0.045) & (self.Z > 0.0)
        self.hole = cv2.GaussianBlur(cv2.morphologyEx(hole.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 0.6)
        P = self.loc + db[..., None] * d                                                   # what is behind the open door, in the room
        deep = np.maximum(P[..., 0] - PLANE, 0.0)
        self.cut = P[..., 2] + (LAMP[1] - P[..., 2]) * deep / (deep + PLANE - LAMP[0])      # the lamp reaches it while the foot is above this height
        gains = {**cam.get("gains", {}), **gains}
        self.a, self.b = (self._sum(p, gains) for p in (self.A, self.B))
        self._profile()
        ys, xs = np.nonzero(self.hole > 0)
        self.box = (max(ys.min() - 2, 0), min(ys.max() + 3, self.h), max(xs.min() - 2, 0), min(xs.max() + 3, self.w))

    def _depth(self, npz):
        d = self.cv2.imread(npz.replace(".layers.npz", "_depth.png"), self.cv2.IMREAD_UNCHANGED).astype(np.float32) / 1000.0
        return self.cv2.resize(d, (self.w, self.h), interpolation=self.cv2.INTER_NEAREST)

    def _sum(self, p, gains):
        return sum((a * np.asarray(gains.get(n, 1.0), np.float32) for n, a in p.layers.items() if np.any(np.asarray(gains.get(n, 1.0)))), np.zeros((self.h, self.w, 3), np.float32))

    def at(self, Y, Z):
        """Pixel of a point of the door's plane."""
        p = np.stack([np.full_like(Y, PLANE), Y, Z], -1) - self.loc
        x, y, z = (p @ self.R[i] for i in range(3))
        return (self.cx + self.f * x / z).astype(np.float32), (self.cy - self.f * y / z).astype(np.float32)

    def _profile(self):
        """How bright the shut door is at every height, its ribs smoothed away: the light it takes on its way down."""
        zs = np.linspace(0.10, 1.34, 125)
        X, Y = self.at(np.repeat(np.linspace(YM - 0.30, YM + 0.30, 25)[None], len(zs), 0), np.repeat(zs[:, None], 25, 1))
        ok = (X > 1) & (X < self.w - 2) & (Y > 1) & (Y < self.h - 2)
        s = self.cv2.remap(self.a, X, Y, self.cv2.INTER_LINEAR).mean(-1)
        v = np.array([s[i][ok[i]].mean() if ok[i].any() else np.nan for i in range(len(zs))])
        good = np.isfinite(v)
        v = np.interp(zs, zs[good], v[good])
        k = np.hanning(23)[1:-1]
        k /= k.sum()
        self.pz, self.pv = zs, np.convolve(np.pad(v, 10, mode="edge"), k, mode="valid")

    def light(self, z):
        return np.interp(z, self.pz, self.pv)

    def picture(self, zb, dz=0.0):
        """Scene light with the door's foot at zb, having moved dz while the shutter was open."""
        k = min(max(zb / UP, 0.0), 1.0) ** 0.8
        out = self.a * (1 - k) + self.b * k                                                # floor and walls: what the gap gives them goes with it
        y0, y1, x0, x1 = self.box
        Y, Z, m = self.Y[y0:y1, x0:x1], self.Z[y0:y1, x0:x1], self.hole[y0:y1, x0:x1, None]
        n = 1 if dz < 0.002 else min(21, 3 + 2 * int(dz / 0.008))
        sheet, cover = np.zeros((*Y.shape, 3), np.float32), np.zeros(Y.shape, np.float32)
        for q in np.linspace(-0.5, 0.5, n) if n > 1 else (0.0,):
            b = zb + q * dz
            on = Z - b
            vis = smooth(-0.0015, 0.0015, on).astype(np.float32)
            X_, Y_ = self.at(Y, np.maximum(on, 0.001))
            s = self.cv2.remap(self.a, X_, Y_, self.cv2.INTER_CUBIC, borderMode=self.cv2.BORDER_REFLECT)
            gain = self.light(Z) / np.maximum(self.light(np.maximum(on, 0.12)), 1e-6)
            sheet += np.maximum(s, 0) * (gain.astype(np.float32) * vis)[..., None]
            cover += vis
        sheet, cover = sheet / n, (cover / n)[..., None]
        lit = smooth(-0.05, 0.05, zb - self.cut[y0:y1, x0:x1]) / np.maximum(smooth(-0.05, 0.05, UP - self.cut[y0:y1, x0:x1]), 0.02)
        was = smooth(-0.05, 0.05, UP - self.cut[y0:y1, x0:x1])
        rest = (0.10 + 0.90 * min(zb / UP, 1.0))
        room = self.b[y0:y1, x0:x1] * (was * (0.20 * rest + 0.80 * np.minimum(lit, 1.0)) + (1 - was) * rest)[..., None].astype(np.float32)
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m) + (sheet + room * (1 - cover)) * m
        return out


def make(shut, opened, out, seconds=3.9, fps=24.0, size=(1920, 1080), start=0.30, fall=1.05, gains=None, still=None, up=False):
    import cv2
    D = Door(shut, opened, gains or {})
    W, H = size
    grade = rl.grade_chain()
    n = int(round(seconds * fps))
    go = opens if up else height
    print(f"DOOR " + ("knocks at the top" if up else "strikes the floor") + f" at {start + fall:.2f} s (picture {int(round((start + fall) * fps))})", flush=True)

    def frame(i):
        t = i / fps
        a, b = go(t, start, fall), go(t + 0.5 / fps, start, fall)
        d = D.A.print(D.picture((a + b) / 2, abs(a - b)))
        return np.clip(cv2.resize(d, (W, H), interpolation=cv2.INTER_LANCZOS4) if (W, H) != (D.w, D.h) else d, 0, 1)
    sharp = "unsharp=5:5:0.35:5:5:0," if (W, H) != (D.w, D.h) else ""
    if still:
        for t, png in still:
            rl.write(frame(int(round(t * fps))), png, sharp + grade)
        return
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    rl.note(os.path.splitext(os.path.basename(out))[0], {"the door starts up": start, "knocks at the top": round(start + fall, 3)} if up else
            {"the door lets go": start, "strikes": round(start + fall, 3), "strikes again": round(start + fall + 0.150, 3), "touches last": round(start + fall + 0.235, 3)})
    pipe = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", sharp + grade.replace("allf=u", "allf=t+u") + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                             "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out.replace(".mp4", ".part.mp4")], stdin=subprocess.PIPE)
    rest = None
    for i in range(n):
        quiet = i / fps > start + fall + 0.30
        if not quiet or rest is None:
            rest = frame(i)
        pipe.stdin.write(rl.raw(rest, 7 + i).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("ffmpeg failed")
    os.replace(out.replace(".mp4", ".part.mp4"), out)
    print("DOOR", out, n, "pictures", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    o = {a[i]: a[i + 1] for i in range(3, len(a) - 1) if a[i].startswith("--")}
    st = [(float(a[i + 1]), a[i + 2]) for i in range(len(a) - 2) if a[i] == "--still"]
    make(a[0], a[1], a[2], float(o.get("--seconds", 3.91)), float(o.get("--fps", 24)), tuple(int(v) for v in o.get("--deliver", "1920x1080").split("x")), float(o.get("--start", 0.30)),
         float(o.get("--fall", 1.05)), rl.parse(o.get("--gains")), st or None, "--up" in o)
