"""Light that moves, from one render: a clip mixed from the kept light layers of drive_night or shared_hall. No Blender, no new
render; the graphics Python, a few pictures a second.

    /root/venv-gfx/bin/python scenes/stages/drive_night_move.py <base.npz[,extra.npz]> <out.mp4> <programme> [--seconds 4.5] [--tail 1] [--fps 24]
        [--mix sky:1.6,gold:4] [--push 1.03] [--at 0.5,0.5] [--deliver 1920x1080] [--nograde] [--still 1.2 out.png]

--seconds is the shot's length in the plan: everything happens inside it. --tail is what the editor gets to cut into: the
programme goes on, nothing new begins.

Programmes
    hold       nothing moves but the push
    beacon     the police light going round the brick: blue0 .. blue5, two beams opposite each other (--turns a second)
    arrive     her headlights: head0 .. head5 one after the other, a stop, then out
    sets       neighbours: four rooms with the same moving light, tv0 .. tv3; they go dark one by one, the last does not
    steps      a step behind the shut door darkens line0, line1, line2 one after the other
    pulse      the blue of a patrol car far off, in the glass of the hall (group blue), turning

Gains of other groups are constant. The tone is Blender's own AgX Base Contrast through the table in out/stages/agx_base.npz
(written once by hospital_bay_relight.py), then the glow of lamps and windows (edit/halo.py), the film's grade out of scenes/shoot.py and its moving grain (edit/grain.py).
"""
import math
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "..", "out", "stages", "agx_base.npz")
LO, HI = -13.0, 9.0                                                                        # log2 of scene light at the table's ends
HALO = ((2.2, 0.03),)                                                                       # the lens alone: the glow of lamps and windows is the editor's (edit/halo.py)
HALL_HALO = HALO


def grade():
    """The film's print as scenes/shoot.py has it, its grain at the end."""
    return "".join(re.findall(r'"([^"]*)"', re.search(r"GRADE = \((.*?)\)\nCOLD", open(os.path.join(HERE, "..", "shoot.py")).read(), re.S).group(1)))


def roll(pictures, size, out, camera, fps=24, deliver=(1920, 1080), graded=True):
    """Print a clip the way the film is printed: the pictures (uint16 rgb, `size`) through `camera` (an ffmpeg filter: look, move,
    size), then lamps and windows glow (edit/halo.py), then the print with moving grain (edit/grain.py)."""
    import threading
    part = os.path.splitext(out)[0] + ".part.mp4"                                              # the clip has its name only when it is whole
    sys.path.insert(0, os.path.join(HERE, "..", "..", "edit"))
    import grain
    import halo
    W, H = deliver
    one = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{size[0]}x{size[1]}", "-r", f"{fps:g}", "-i", "-", "-vf", camera, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def feed():
        for q in pictures:
            one.stdin.write(q.tobytes())
        one.stdin.close()
    th = threading.Thread(target=feed, daemon=True)
    th.start()
    two, n = None, 0
    while True:
        raw = one.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        rgb = halo.halo(np.frombuffer(raw, np.uint8).reshape(H, W, 3))
        if two is None:
            vf = grain.moving(grade(), sum(ord(c) * (i + 7) for i, c in enumerate(os.path.basename(out))) % 9973, grain.level(rgb)) if graded else "null"
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
            two = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps:g}", "-i", "-", "-filter_complex" if ";" in vf else "-vf", vf + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", part], stdin=subprocess.PIPE)
        two.stdin.write(rgb.tobytes())
        n += 1
    th.join()
    two.stdin.close()
    if one.wait() or two.wait():
        raise RuntimeError("ffmpeg failed")
    os.replace(part, out)
    return n


def cube(path):
    """The table as a .cube file: red runs fastest."""
    lut = np.load(TABLE)["lut"]
    n = lut.shape[0]
    with open(path, "w") as f:
        f.write(f"LUT_3D_SIZE {n}\n")
        np.savetxt(f, np.clip(lut.reshape(-1, 3), 0, 1), fmt="%.6f")
    return path


def blur(a, s):
    import cv2
    return cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT) if s < 30 else cv2.resize(
        cv2.GaussianBlur(cv2.resize(a, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), (0, 0), s / 4, borderType=cv2.BORDER_REFLECT), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR)


def over(files, feather=10):
    """Kept layers of several files as one set: a later file's groups replace those of the same name, inside its box if it has
    one, with a soft border (a wide one where there was nothing of that group before)."""
    L = {}
    for f in files:
        z = np.load(f)
        m = {}
        for n in z.files:
            if n == "BOX":
                continue
            a = z[n].astype(np.float32)
            if "BOX" in z.files:
                wide = n not in L
                if wide not in m:
                    h, w = a.shape[:2]
                    x0, y0, x1, y1 = z["BOX"] * (w, h, w, h)
                    f_ = h / 9.0 if wide else feather
                    e = lambda q, lo, hi, top: np.clip(np.minimum((q - lo - 2) / f_ if lo > 1 else 1.0, (hi - 2 - q) / f_ if hi < top - 1 else 1.0), 0, 1)     # not where the box ends with the picture
                    k = (e(np.arange(h) + 0.5, y0, y1, h)[:, None] * e(np.arange(w) + 0.5, x0, x1, w)[None])[..., None].astype(np.float32)
                    m[wide] = k * k * (3 - 2 * k)
                a = a * m[True] if wide else L[n] * (1 - m[False]) + a * m[False]
            L[n] = a
    return L


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- programmes: seconds -> gains
def beacon(t, T, turns=1.15, amount=1.0, **_):
    """Six directions sixty degrees apart. A beam is some forty degrees wide, and a bar has two, back to back."""
    g, ph = {}, (t * turns) % 1.0
    for i in range(6):
        d = min(abs((ph * 2 - i / 3.0 + 1) % 2 - 1), 1.0)                                   # two beams: twice a turn past each direction
        g[f"blue{i}"] = amount * (1.55 * math.exp(-(d / 0.20) ** 2) + 0.03)
    return g


def arrive(t, T, **_):
    """In from the road over the brick, a stop, a moment, and out: the filament takes a tenth of a second to die."""
    at = np.array((0.00, 0.55, 1.00, 1.42, 1.85, 2.30)) * (T / 3.4)
    off = T * 0.845
    g = {}
    for i in range(6):
        a = 1.0 if i == 0 else smooth(at[i - 1], at[i], t)
        b = 0.0 if i == 5 else smooth(at[i], at[i + 1], t)
        g[f"head{i}"] = a * (1 - b) * (1.0 if t < off else math.exp(-(t - off) / 0.060))
    return g


def sets(t, T, **_):
    """The same programme in four rooms; three sleep before the end."""
    rs = np.random.RandomState(11)
    cuts = np.concatenate([[0], np.cumsum(rs.uniform(0.35, 1.5, 40))])
    i = int(np.searchsorted(cuts, t, side="right")) - 1
    lv, hue = rs.uniform(0.35, 1.35, 41)[i], rs.uniform(-1, 1, 41)[i]
    k = lv * (1 + 0.10 * math.sin(t * 9.1) + 0.07 * math.sin(t * 23.7))
    c = np.array((0.80 + 0.22 * hue, 0.95, 1.15 - 0.20 * hue)) * k
    out = (T * 0.30, T * 0.52, None, T * 0.74)                                              # tv2 is the one that stays
    return {f"tv{n}": tuple(c * (1.0 if e is None or t < e else 0.0)) for n, e in enumerate(out)}


def steps(t, T, **_):
    """Somebody passes inside, from the left to the right, and back a little."""
    g = {}
    for i in range(3):
        d = min(abs(t - (T * 0.36 + 0.30 * i)), abs(t - (T * 0.80 - 0.22 * i)) if i > 0 else 9.0)
        g[f"line{i}"] = 1.0 - 0.94 * math.exp(-(d / 0.24) ** 4)
    return g


def wake(t, T, **_):
    """The house wakes: a lamp in the hall, the room beside it, then the two upstairs; after that the blue goes round on the brick."""
    g = {}
    for i, t0 in enumerate((0.55, 1.15, 1.95, 2.45)):
        u = t - t0
        g[f"inside{i}"] = float(smooth(0.0, 0.07, u) * (1.0 + 0.22 * np.exp(-max(u, 0.0) / 0.12)))
    b = float(smooth(2.7, 3.3, t))
    g.update({n: v * b for n, v in beacon(t, T).items()})
    return g


def sweep(t, T, amount=1.0, **_):
    """The two lamps of the patrol car come up the well, one after the other, each with its own turn (1.30 and 1.38 seconds), and
    pass slowly from left to right over banister, wall and door. Two passes are never less than 0.45 s apart: under two a second."""
    g, n = {}, 7
    for k, turn, first, part in (("a", 1.30, 0.10, 1.0), ("b", 1.38, 0.62, 0.72)):
        for i in range(n):
            v = 0.035
            for q in range(-1, int((T + 3) / turn) + 1):
                c = -2.6 + (t - first - q * turn) / 1.02 * (n + 4.2)
                v += float(np.exp(-((i - c) / 1.35) ** 2))
            g[f"sweep{k}{i}"] = v * part * amount
    return g


def pulse(t, T, turns=1.15, **_):
    ph = (t * turns * 2) % 1.0
    d = min(ph, 1 - ph)
    return {"blue": 1.5 * math.exp(-(d / 0.16) ** 2) + 0.05}


PROGRAMMES = dict(hold=lambda t, T, **_: {}, wake=wake, sweep=sweep, beacon=beacon, arrive=arrive, sets=sets, steps=steps, pulse=pulse)


class Film:
    """Layers that remember their own bleed, so a frame is only a sum."""

    def __init__(self, files, mix, halo=HALO):
        L = over(files)
        self.mix, self.halo, self.L, self.B = mix, halo, L, {}
        self.h, self.w = next(iter(L.values())).shape[:2]
        self.still, self.moving = None, ()

    def bled(self, n):
        if n not in self.B:
            a = self.L[n].astype(np.float32)
            k, c = self.h / 1080.0, np.minimum(a, 40.0)
            self.B[n] = a * (1 - sum(w for _, w in self.halo)) + sum(w * blur(c, max(s * k, 0.3)) for s, w in self.halo)
        return self.B[n]

    def frame(self, g):
        """Scene light for these gains; groups not named keep the mix."""
        mv = tuple(sorted(n for n in g if n in self.L))
        if self.still is None or mv != self.moving:
            self.still = np.zeros((self.h, self.w, 3), np.float32)
            for n in self.L:
                if n not in mv:
                    k = np.asarray(self.mix.get(n, 1.0), np.float32)
                    if np.any(k):
                        self.still += self.bled(n) * k
            self.moving = mv
        out = self.still.copy()
        for n in mv:
            k = np.asarray(g[n], np.float32) * np.asarray(self.mix.get(n, 1.0), np.float32)
            if np.any(np.abs(k) > 1e-4):
                out += self.bled(n) * k
        return out


def pictures(lst, out, deliver, fps):
    """A clip from finished pictures (16 bit, before the print), one path a line; a picture may come again and again."""
    import cv2
    P = open(lst).read().split()
    W, H = (int(v) for v in deliver.split("x"))
    h, w = cv2.imread(P[0], cv2.IMREAD_UNCHANGED).shape[:2]

    def read():
        last = None
        for p in P:
            if p != last:
                q = cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., 2::-1]
                q, last = (q.astype(np.uint16) * 257 if q.dtype == np.uint8 else q).copy(order="C"), p
            yield q
    n = roll(read(), (w, h), out, f"scale={W}:{H}:flags=lanczos" + (",unsharp=5:5:0.35:5:5:0" if W > w else ""), float(fps), (W, H))
    print(f"CLIP {out}: {n} pictures printed")


def main(a):
    if a[0] == "pictures":
        return pictures(*a[1:5])
    o = lambda k, d: a[a.index(k) + 1] if k in a else d
    files, out, name = a[0].split(","), os.path.abspath(a[1]), a[2]
    T, fps = float(o("--seconds", 4.5)), float(o("--fps", 24))
    mix = {q.split(":")[0]: float(q.split(":")[1]) for q in o("--mix", "").split(",") if ":" in q}
    hall = "shared_hall" in os.path.basename(files[0])
    F = Film(files, mix, HALL_HALO if hall else HALO)
    W, H = (int(v) for v in o("--deliver", "1920x1080").split("x"))
    push, (cx, cy) = float(o("--push", 1.0)), (float(v) for v in o("--at", "0.5,0.5").split(","))
    kw = {k: float(o("--" + k, 0)) for k in ("turns", "amount") if "--" + k in a}
    tmp = tempfile.mkdtemp(prefix="move_")
    lut = cube(os.path.join(tmp, "agx.cube"))
    enc = lambda x: (np.clip((np.log2(np.maximum(x, 2.0 ** LO)) - LO) / (HI - LO), 0, 1) * 65535 + 0.5).astype(np.uint16)
    vf = f"lut3d=file={lut}:interp=tetrahedral"
    crisp = ",unsharp=5:5:0.35:5:5:0" if W > F.w else ""                                       # as scenes/shoot.py does when it enlarges
    ready = lambda z: (f",zoompan=z='{z}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}':d=1:s={W}x{H}:fps={fps:g}" if z != "1" else f",scale={W}:{H}:flags=lanczos") + crisp
    tail = "" if "--nograde" in a else "," + grade()
    src = ["-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{F.w}x{F.h}", "-r", f"{fps:g}", "-i", "-"]
    if "--still" in a:
        t, png = float(o("--still", 0)), a[a.index("--still") + 2]
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *src, "-vf", vf + ready("1") + tail, "-frames:v", "1", "-pix_fmt", "rgb24", png], input=enc(F.frame(PROGRAMMES[name](t, T, **kw))).tobytes(), check=True)
        print("MOVE still", png)
        return
    n = int(round((T + float(o("--tail", 0))) * fps))
    z = "1" if push == 1.0 else f"1+({push}-1)*(1-cos(PI*min(on/{max(n - 1, 1)},1)))/2"
    big = f",scale={W * 2}:{H * 2}:flags=lanczos" if push != 1.0 else ""                     # a slow push must not step from pixel to pixel
    roll((enc(F.frame(PROGRAMMES[name](i / fps, T, **kw))) for i in range(n)), (F.w, F.h), out, vf + big + ready(z), fps, (W, H), "--nograde" not in a)
    print(f"MOVE {out}: {n} pictures, {n / fps:g} s, {name}")


if __name__ == "__main__":
    main(sys.argv[1:])
