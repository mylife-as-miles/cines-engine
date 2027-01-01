"""The cloth in the nurse's hand swings out and settles: shot 2.27a, made from three plates of one camera.

    $GFXPY scenes/stages/hospital_bay_swing.py <nurse.layers.npz> <nurse_cloth.layers.npz> <nurse_bare.layers.npz> <out.mp4>
            [--seconds 5.6] [--fps 24] [--deliver 1920x1080] [--gains "exam=.25,phone=1,glow=.5"] [--force 1.0] [--still 0.3 out.png]

She has just drawn it and stands still; nothing else in the picture moves. The cloth hangs from its rail and is held at the edge by her
hand: under the hand and along the folds it runs on to the right, comes back, and goes a little less far each time. Every pixel of the
cloth has its place in the room (from the plate's own depth), moves there, and is laid over the plate without the cloth; she stays on top.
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

WALL, EDGE, RAIL, HAND, HEM = -2.575, -0.90, 2.175, 1.40, 0.26                            # x of the wall end and of the free edge; heights
SWING, PERIOD, CALM = 0.115, 1.95, 2.1                                                    # metres at the hem, seconds to and fro, seconds to a third of it


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def sway(x, h, t, force=1.0):
    """Metres (along the rail, away from us) that the cloth at x and height h is off its place of rest at t."""
    u = np.clip((x - WALL) / (EDGE - WALL), 0.0, 1.08)
    s = np.clip((RAIL - h) / (RAIL - HEM), 0.0, 1.02)
    sh = (RAIL - HAND) / (RAIL - HEM)
    free = s ** 1.25
    held = 0.85 * np.clip((s - sh) / (1 - sh), 0.0, 1.05) ** 1.15
    near = step(0.42, 0.06, EDGE - x)                                                       # close to the edge the hand holds it
    hang = free * (1 - near) + held * near
    w = 2 * math.pi / PERIOD
    die = math.exp(-t / CALM)
    along = SWING * force * die * (0.22 + 0.78 * u ** 1.2) * hang * np.cos(w * (t - 0.26) - 1.15 * (1 - u))
    ripple = 0.014 * math.exp(-t / 1.7) * s * (1 - 0.8 * near) * np.sin(2 * math.pi * 3.1 * u + 2.1 * s - 5.2 * t)
    out = 0.045 * force * math.exp(-t / 2.4) * hang * np.cos(0.86 * w * t + 1.0 + 2.6 * u) + force * ripple
    return along, out


class Cloth:
    def __init__(self, full, cloth, bare, gains, force=1.0):
        import cv2
        self.cv2, self.force = cv2, force
        cv2.setNumThreads(int(os.environ.get("OMP_NUM_THREADS", 2)))
        with open(full.replace(".layers.npz", ".camera.json")) as f:
            still = json.load(f)                                                            # as the still was developed, unless the call says otherwise
        gains = gains or still.get("gains", {})
        self.p = rl.Plate(full, still.get("exposure", -2.0))                                # for its print and its scattering
        A, C, B = (self._sum(f, gains) for f in (full, cloth, bare))
        self.h, self.w = A.shape[:2]
        with open(full.replace(".layers.npz", ".camera.json")) as f:
            cam = json.load(f)
        z = cv2.imread(cloth.replace(".layers.npz", "_depth.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 1000.0
        ids = cv2.imread(cloth.replace(".layers.npz", "_ids.png"), cv2.IMREAD_UNCHANGED)
        who = cv2.imread(full.replace(".layers.npz", "_ids.png"), cv2.IMREAD_UNCHANGED)
        soft = lambda m: cv2.resize(m.astype(np.float32), (self.w, self.h), interpolation=cv2.INTER_AREA)
        mask, she = soft(ids == 1), cv2.GaussianBlur(soft(who == 2), (0, 0), 0.5)
        z = np.where(ids == 1, z, 0.0)
        z = soft(z) / np.maximum(mask, 1e-3)                                                # mean depth of the cloth in every pixel that has some
        solid = cv2.erode((mask > 0.995).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        _, lab = cv2.distanceTransformWithLabels((~solid).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        ys, xs = np.nonzero(solid)
        at = np.zeros(lab.max() + 1, np.int64)
        at[lab[ys, xs]] = ys * self.w + xs
        near = at[lab]                                                                      # the nearest pixel that is nothing but cloth
        self.colour = np.where(solid[..., None], C, C.reshape(-1, 3)[near]).astype(np.float32)
        Z = np.where(solid, z, z.ravel()[near]).astype(np.float64)
        f, r = np.array(cam["looks"], float), None
        r = np.cross(f, (0, 0, 1.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        self.r, self.u, self.f = r, u, f
        self.k = cam["lens"] / 36.0 * self.w
        cx, cy = self.w * (0.5 - cam["shift"][0]) - 0.5, self.h * 0.5 + cam["shift"][1] * self.w - 0.5
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.x, self.y = x.astype(np.float32), y.astype(np.float32)
        P = np.array(cam["loc"]) + Z[..., None] * (f + ((x - cx) / self.k)[..., None] * r - ((y - cy) / self.k)[..., None] * u)
        self.X, self.H, self.Z = P[..., 0].astype(np.float32), P[..., 2].astype(np.float32), Z.astype(np.float32)
        reach = cv2.dilate((mask > 0).astype(np.uint8), np.ones((5, 5), np.uint8), iterations=int(0.05 * self.w / 2)) > 0
        have = B.sum(-1) > 0
        self.under = np.where((reach & have)[..., None], B, A)                              # behind the cloth: the plate without it
        self.top, self.she, self.mask = A, she[..., None], mask
        self.soiled, self.worst, self.seen = (mask > 0.02) & ~(reach & have), 0, 0.0       # where the picture behind the cloth still has the cloth in it
        ys, xs = np.nonzero(reach)
        self.box = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)

    def _sum(self, npz, gains):
        with np.load(npz) as q:
            return sum(q[n].astype(np.float32) * np.asarray(gains.get(n, 1.0), np.float32) for n in q.files)

    def moved(self, t):
        """Screen pixels that the cloth of every pixel has moved, and how the slope of its folds changes."""
        y0, y1, x0, x1 = self.box
        X, H, Z = (a[y0:y1, x0:x1] for a in (self.X, self.H, self.Z))
        a, o = sway(X, H, t, self.force)
        _, o2 = sway(X + 0.012, H, t, self.force)
        up = 0.5 * a * a / (RAIL - HEM)
        rx = a * self.r[0] + o * self.r[1]
        ux = a * self.u[0] + o * self.u[1] + up * self.u[2]
        return rx / Z * self.k, -ux / Z * self.k, (o2 - o) / 0.012

    def picture(self, t):
        cv2 = self.cv2
        y0, y1, x0, x1 = self.box
        dx, dy, slope = self.moved(t)
        dx, dy = dx.astype(np.float32), dy.astype(np.float32)
        gx, gy = self.x[:y1 - y0, :x1 - x0], self.y[:y1 - y0, :x1 - x0]
        px, py = gx - dx, gy - dy
        for _ in range(3):                                                                  # from where did the cloth come that is here now
            px = gx - cv2.remap(dx, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            py = gy - cv2.remap(dy, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        near = dict(interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        c = np.maximum(cv2.remap(self.colour[y0:y1, x0:x1], px, py, **near), 0)
        a = np.clip(cv2.remap(self.mask[y0:y1, x0:x1], px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0, 1)[..., None]
        shade = np.clip(1.0 - 0.95 * cv2.remap(slope.astype(np.float32), px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0.72, 1.28)[..., None]
        bare = (a[..., 0] < 0.95) & (self.she[y0:y1, x0:x1, 0] < 0.95)
        self.worst = max(self.worst, int((bare & self.soiled[y0:y1, x0:x1]).sum()))
        self.seen = max(self.seen, float((bare & (self.mask[y0:y1, x0:x1] > 0.5)).sum()) / self.mask.size)
        out = self.under.copy()
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + c * shade * a
        out = out * (1 - self.she) + self.top * self.she
        top = np.minimum(out, 60.0)
        o = out - top * sum(w for _, w in rl.BLOOM)
        for s, w in rl.BLOOM:
            o += w * self.p._blur(top, s * self.h / 1080.0)
        return self.p.print(np.maximum(o, 0.0))


def sound(q):
    """Nothing that the cloth uncovers may come from a picture that had the cloth or her in it."""
    print(f"CHECK the cloth uncovers at most {100 * q.seen:.2f} % of the picture, all of it from the plate without it; {q.worst} pixels come from a picture with the cloth still in it", flush=True)
    if q.worst > 20:
        raise SystemExit("the clip would show the cloth twice")


def make(full, cloth, bare, out, seconds=5.6, fps=24.0, size=(1920, 1080), gains=None, force=1.0, still=None):
    import cv2
    q, (W, H) = Cloth(full, cloth, bare, gains or {}, force), size
    grade = rl.grade_chain()
    big = lambda d: np.clip(cv2.resize(d, (W, H), interpolation=cv2.INTER_LANCZOS4) if (W, H) != (q.w, q.h) else d, 0, 1)
    sharp = "unsharp=5:5:0.35:5:5:0," if (W, H) != (q.w, q.h) else ""
    if still:
        for t, png in still:
            rl.write(big(q.picture(t)), png, sharp + grade)
        return sound(q)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    part = out.replace(".mp4", ".part.mp4")
    pipe = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", sharp + grade.replace("allf=u", "allf=t+u") + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                             "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", part], stdin=subprocess.PIPE)
    n = int(round(seconds * fps))
    for i in range(n):
        pipe.stdin.write(rl.raw(big(q.picture(i / fps)), 7 + i).tobytes())
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("ffmpeg failed")
    sound(q)
    os.replace(part, out)
    print("SWING", out, n, "pictures", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    o = {a[i]: a[i + 1] for i in range(4, len(a) - 1) if a[i].startswith("--")}
    st = [(float(a[i + 1]), a[i + 2]) for i in range(len(a) - 2) if a[i] == "--still"]
    make(a[0], a[1], a[2], a[3], float(o.get("--seconds", 5.6)), float(o.get("--fps", 24)), tuple(int(v) for v in o.get("--deliver", "1920x1080").split("x")), rl.parse(o.get("--gains")),
         float(o.get("--force", 1.0)), st or None)
