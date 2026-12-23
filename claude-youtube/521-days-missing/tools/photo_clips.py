"""Moving shots of the FBI's two photographs on our desk, and of real news pictures on our screens, each from ONE render.

The renders (light layers, kept outside Git) come from scenes/stages/evidence_photos.py, gamer_screen.py and call_laptop.py; this
program moves a camera over them, changes the light, lays the news picture into the screen, develops every frame through the film's
own tone curve (scenes/agx_table.py) and print (scenes/shoot.py GRADE, fresh grain), and writes a finished 1920x1080, 24 fps clip.

    python tools/photo_clips.py <p1|p3|p4|s1|s2> <out.mp4> --layers DIR [--frames N] [--news d.mp4] [--stills DIR:f,f,f] [--only f,f] [--fast]

  p1  v2-03-02   the lamp comes on over the first print, a glide to the second, back until both are in the frame (120 frames)
  p3  v2-07-05   one print standing between blank pages, slow push (72)
  p4  v2-08-06   one print clipped to blank pages in an open plain folder, slow push (78)
  s1  v2-05-09   the game's real voting screen, as shown in a station's report, on the monitor in the player's room (84)
  s2  v2-08-04   the picture of the FBI's own public post on the agents' laptop (96)

--frames N keeps the timing of the first N frames of p1 (its times are named below) and stretches the slow pushes to N.
The accused is not convicted: his photographs get the lamp's light and the film's print like everything else on the desk, no more.
A flat thing seen by a moving camera is one homography, so p1 and p4 are exact camera moves over a plane, not a zoom.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

import cv2
import numba as nb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS = 1920, 1080, 24
LENS, SENSOR = 60.0, 36.0
nb.set_num_threads(min(4, nb.config.NUMBA_NUM_THREADS))


# ---------------------------------------------------------------- the film's tone curve and print
def grade():
    m = re.search(r'^GRADE = \((.*?)\)\s*(?:#.*)?$', (ROOT / "scenes/shoot.py").read_text(), re.S | re.M)
    g = "".join(re.findall(r'"([^"]*)"', m.group(1)))
    return g.replace("allf=u", "allf=t+u")


class Curve:
    def __init__(self, path):
        with np.load(path) as z:
            self.lut, self.lo, self.hi, self.n = z["lut"], float(z["lo"]), float(z["hi"]), int(z["n"])

    def __call__(self, lin, exposure):
        return _develop(lin, self.lut, self.lo, self.hi, self.n, np.float32(2.0 ** exposure))


@nb.njit(parallel=True, fastmath=True, cache=True)
def _develop(a, lut, lo, hi, n, k):
    h, w, _ = a.shape
    out = np.empty_like(a)
    s = (n - 1) / (hi - lo)
    for y in nb.prange(h):
        t = np.empty(3)
        i = np.empty(3, np.int64)
        for x in range(w):
            for c in range(3):
                v = a[y, x, c] * k
                q = (math.log2(max(v, 1e-9) / 0.18) - lo) * s
                q = min(max(q, 0.0), n - 1.000001)
                i[c] = int(q)
                t[c] = q - i[c]
            for c in range(3):
                acc = 0.0
                for d in range(8):
                    r, g, b = d & 1, (d >> 1) & 1, (d >> 2) & 1
                    wt = (t[0] if r else 1 - t[0]) * (t[1] if g else 1 - t[1]) * (t[2] if b else 1 - t[2])
                    acc += wt * lut[i[0] + r, i[1] + g, i[2] + b, c]
                out[y, x, c] = acc
    return out


@nb.njit(parallel=True, fastmath=True, cache=True)
def _sample(src, m, w, h, ss, acc, weight):
    """acc += weight * src seen through the homography m (output pixel -> source pixel), Catmull-Rom, ss x ss points a pixel."""
    sh, sw, nc = src.shape
    k = weight / (ss * ss)
    for y in nb.prange(h):
        wx, wy = np.empty(4), np.empty(4)
        for x in range(w):
            for j in range(ss):
                for i in range(ss):
                    u, v = x + (i + 0.5) / ss, y + (j + 0.5) / ss
                    q = m[2, 0] * u + m[2, 1] * v + m[2, 2]
                    px = (m[0, 0] * u + m[0, 1] * v + m[0, 2]) / q - 0.5
                    py = (m[1, 0] * u + m[1, 1] * v + m[1, 2]) / q - 0.5
                    ix, iy = math.floor(px), math.floor(py)
                    for f, wv in ((px - ix, wx), (py - iy, wy)):
                        f2, f3 = f * f, f * f * f
                        wv[0] = -0.5 * f3 + f2 - 0.5 * f
                        wv[1] = 1.5 * f3 - 2.5 * f2 + 1.0
                        wv[2] = -1.5 * f3 + 2.0 * f2 + 0.5 * f
                        wv[3] = 0.5 * f3 - 0.5 * f2
                    for b in range(4):
                        sy = min(max(iy + b - 1, 0), sh - 1)
                        for a in range(4):
                            sx = min(max(ix + a - 1, 0), sw - 1)
                            g = k * wx[a] * wy[b]
                            for c in range(nc):
                                acc[y, x, c] += g * src[sy, sx, c]


def look(src, maps, ss=2):
    """The mean of the source seen through several homographies (one shutter's worth of a camera move), scene linear."""
    acc = np.zeros((H, W, src.shape[2]), np.float32)
    for m in maps:
        _sample(src, np.asarray(m, np.float64), W, H, ss, acc, np.float32(1.0 / len(maps)))
    return np.maximum(acc, 0.0)


ONLY = None


def frames(n):
    return ONLY or range(n)


class Sheet:
    """Instead of a clip: a few of its frames, finished, one PNG each (for looking at)."""
    def __init__(self, out):
        self.out, self.i = Path(out), 0

    def add(self, display):
        f = self.out.with_name(f"{self.out.stem}_{ONLY[self.i]:03d}.png")
        self.i += 1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-i", "-", "-vf", grade(), "-frames:v", "1", str(f)],
                       input=(np.clip(display, 0, 1) * 65535.0 + 0.5).astype("<u2").tobytes(), check=True)

    def close(self):
        print("wrote", self.i, "frames beside", self.out, flush=True)


class Clip:
    """Display 0..1 frames in, the film's print and the film's encoding out. `stills` = {frame: path}: graded PNGs as well."""
    def __init__(self, out, n, stills=None):
        self.out, self.n, self.i = Path(out), n, 0
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.tmp = self.out.with_name("." + self.out.stem + ".part.mp4")
        self.stills = stills or {}
        yuv = "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", grade() + "," + yuv,
             "-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-profile:v", "high", "-crf", "11", "-preset", "veryfast", "-aq-mode", "3", "-threads", "3",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-movflags", "+faststart", str(self.tmp)],
            stdin=subprocess.PIPE)

    def add(self, display):
        self.p.stdin.write((np.clip(display, 0, 1) * 65535.0 + 0.5).astype("<u2").tobytes())
        self.i += 1
        if self.i % 12 == 0:
            print(f"{self.out.name} {self.i}/{self.n}", flush=True)

    def close(self):
        self.p.stdin.close()
        if self.p.wait():
            raise SystemExit("ffmpeg failed")
        self.tmp.replace(self.out)
        for f, path in self.stills.items():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(self.out), "-vf", f"select=eq(n\\,{f})", "-frames:v", "1", str(path)], check=True)
        print("wrote", self.out, flush=True)


# ---------------------------------------------------------------- a camera over the desk
def pose(aim, width, elev, yaw, roll=0.0, z=0.0):
    """A camera whose frame is `width` metres wide at `aim` = (x, y) on the plane z: (3x3 rotation, camera to world; position)."""
    e, a = math.radians(elev), math.radians(yaw)
    d = LENS / SENSOR * width
    back = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])     # from the aim to the camera
    right = np.array([math.cos(a), math.sin(a), 0.0])
    up = np.cross(back, right)
    r = math.radians(roll)
    right, up = right * math.cos(r) + up * math.sin(r), up * math.cos(r) - right * math.sin(r)
    return np.stack([right, up, back], axis=1), np.array([aim[0], aim[1], z]) + back * d


def plane_to_px(rot, pos, lens, w, h, z):
    """Homography from the plane's (x, y, 1) to pixels (top-left origin) of a camera with a 36 mm wide sensor."""
    f = lens / SENSOR * w
    k = np.array([[f, 0, -w / 2], [0, -f, -h / 2], [0, 0, -1.0]])                             # camera looks along -z, y up
    r = rot.T
    cols = np.stack([r[:, 0], r[:, 1], r @ (np.array([0, 0, z]) - pos)], axis=1)
    return k @ cols


def plate_map(note, z):
    m = np.array(note["matrix"])
    w, h = note["res"]
    return plane_to_px(m[:3, :3], m[:3, 3], note["lens"], w, h, z)


def through(plate, cam, z):
    return plate @ np.linalg.inv(plane_to_px(*cam, LENS, W, H, z))


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def path(keys, n, sigma=3.0, sub=8):
    """Keys = {frame: vector}: smootherstep between them, then rounded in time, so that the move never starts or stops with a jerk.
    Returns a function of the (fractional) frame."""
    ks = sorted(keys)
    pad = 40
    t = np.arange(-pad * sub, (n + pad) * sub + 1) / sub
    v = np.empty((len(t), len(keys[ks[0]])))
    for i, x in enumerate(t):
        if x <= ks[0]:
            v[i] = keys[ks[0]]
        elif x >= ks[-1]:
            v[i] = keys[ks[-1]]
        else:
            j = next(j for j in range(len(ks) - 1) if ks[j] <= x < ks[j + 1])
            s = smooth((x - ks[j]) / (ks[j + 1] - ks[j]))
            v[i] = np.array(keys[ks[j]]) * (1 - s) + np.array(keys[ks[j + 1]]) * s
    r = int(4 * sigma * sub)
    q = np.arange(-r, r + 1)
    g = np.exp(-0.5 * (q / (sigma * sub)) ** 2)
    g /= g.sum()
    v = np.stack([np.convolve(np.pad(c, r, mode="edge"), g, mode="valid") for c in v.T], axis=1)
    return lambda x: np.array([np.interp(x, t, c) for c in v.T])


def layers_of(folder, name):
    with np.load(Path(folder) / f"{name}.npz") as z:
        d = {k: np.ascontiguousarray(z[k].astype(np.float32)) for k in z.files}
    note = Path(folder) / f"{name}.json"
    return d, (json.loads(note.read_text()) if note.exists() else {})


def soft_glow(a, terms):
    """Sum of blurred copies (sigma in pixels of the frame, weight), the wide ones on a small copy."""
    out = np.zeros_like(a)
    for s, w in terms:
        f = 1 if s < 8 else (4 if s < 50 else 8)
        b = a if f == 1 else cv2.resize(a, (W // f, H // f), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(b, (0, 0), s / f, borderType=cv2.BORDER_REFLECT)
        out += w * (b if f == 1 else cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC))
    return out


# ---------------------------------------------------------------- the clips
def p1(a, curve):
    """The desk almost dark; the lamp comes on by frame 14; close on the first print while his name is said (22-52); from 58 to
    88 over to the second; both in the frame by 116."""
    L, note = layers_of(a.layers, "photos_pair")
    z = note["top"] + 0.0009
    plate = plate_map(note, z)
    c1, c2 = (np.array(note["prints"][f"pair_{k}"])[:2, 3] for k in ("harmel_1", "harmel_2"))
    n = a.frames or 120
    # aim x, aim y, width, elevation, yaw, roll
    mid = (c1 + c2) / 2
    keys = {0: (c1[0] - 0.011, c1[1] + 0.0006, 0.246, 74.0, -2.8, 0.0), 58: (c1[0] - 0.007, c1[1] + 0.0012, 0.222, 76.0, -1.2, 0.0),
            89: (c2[0] - 0.0195, c2[1] + 0.0008, 0.222, 76.0, 0.8, 0.0), 117: (mid[0], mid[1] - 0.0005, 0.314, 79.0, 0.5, 0.0),
            max(150, n): (mid[0], mid[1] - 0.0005, 0.320, 79.5, 0.3, 0.0)}
    way = path(keys, n, 2.6)
    both = np.concatenate([L["lamp"], L["room"]], axis=2)
    step = SENSOR / note["lens"] * (note["matrix"][2][3] - z) / note["res"][0]                    # metres of desk in one pixel of the plate
    for f in frames(n):
        shots = []
        v = np.abs(way(f + 0.25) - way(f - 0.25))[:3]
        px = math.hypot(v[0], v[1]) / 0.23 * W + v[2] / 0.23 * W * 0.5
        m = 1 if a.fast else int(min(17, max(1, round(px / 2.2))))
        for i in range(m):
            x = way(f + ((i + 0.5) / m - 0.5) * 0.5)
            shots.append(through(plate, pose(x[:2], x[2], x[3], x[4], x[5], z), z))
        finer = way(f)[2] / W > 1.08 * step   # more than one plate pixel a frame pixel
        s = look(both, shots, 2 if (finer and m <= 4 and not a.fast) else 1)
        lamp = 0.0 if f < 3 else 1.0 - math.exp(-(f - 2.4) / 2.5)
        if f >= 15:
            lamp = 1.0
        clip.add(curve(s[..., :3] * np.float32(lamp * P1_LAMP) + s[..., 3:] * np.array(P1_ROOM, np.float32), note["exposure"]))


P1_LAMP, P1_ROOM = 0.90, (0.50, 0.42, 0.34)             # the night: weak, and less blue than the set's own, so that no face goes blue


def p3(a, curve):
    """A plain slow push (the picture is a deep one with a shallow focus, so nothing but the frame moves)."""
    L, note = layers_of(a.layers, "photos_late")
    n = a.frames or 72
    lin = L["lamp"] * np.float32(1.0) + L["room"] * np.float32(1.0)
    _push(lin, note, n, curve, (0.60, 0.47), 1.0, 1.075, a.fast)


def _push(lin, note, n, curve, at, s0, s1, fast):
    h, w = lin.shape[:2]
    for f in frames(n):
        s = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * f / max(n - 1, 1))
        k = w / W / s
        m = [[k, 0, at[0] * w * (1 - 1 / s)], [0, k, at[1] * h * (1 - 1 / s)], [0, 0, 1]]
        clip.add(curve(look(lin, [m], 1 if fast else 2), note["exposure"]))


def p4(a, curve):
    """Straight and calm: the camera comes a hand's breadth closer to the folder, over its plane."""
    L, note = layers_of(a.layers, "photos_folder")
    pr = np.array(note["prints"]["folder_harmel_1"])
    z = note["top"] + 0.0020
    plate = plate_map(note, z)
    n = a.frames or 78
    lin = L["lamp"] * np.float32(0.62) + L["room"] * np.float32(1.0)
    way = path({-30: (pr[0, 3] - 0.018, pr[1, 3] - 0.004, 0.286, 73.5, -1.5), n + 30: (pr[0, 3] - 0.010, pr[1, 3] - 0.001, 0.224, 76.5, 1.0)}, n, 2.0)
    linear = lambda f: way(-30 + (n + 60) * _even((f + 30) / (n + 60)))                          # noqa: E731
    for f in frames(n):
        x = linear(f)
        clip.add(curve(look(lin, [through(plate, pose(x[:2], x[2], x[3], x[4], 0.0, z), z)], 1 if a.fast else 2), note["exposure"]))


def _even(u):
    """The inverse of smootherstep, so that a pair of keys far outside the shot gives a steady speed inside it."""
    t = np.linspace(0, 1, 2001)
    return float(np.interp(u, smooth(t), t))


def srgb_to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4).astype(np.float32)


def news(path, times, box=None):
    """Frames of a report nearest to `times` (seconds in the file), RGB 0..1; box = (x0, y0, x1, y1) in fractions."""
    c = cv2.VideoCapture(str(path))
    rate = c.get(cv2.CAP_PROP_FPS)
    want = [int(round(t * rate)) for t in times]
    got, lo = {}, min(want)
    c.set(cv2.CAP_PROP_POS_FRAMES, lo)
    for i in range(lo, max(want) + 1):
        ok, f = c.read()
        if ok and i in want:
            if box:
                h, w = f.shape[:2]
                f = f[int(round(box[1] * h)):int(round(box[3] * h)), int(round(box[0] * w)):int(round(box[2] * w))]
            got[i] = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    return [got[i] for i in want]


def on_screen(base, picture, pins, matte, gain=0.94, glow=((5, 0.10), (26, 0.09), (110, 0.08)), black=(0.012, 0.013, 0.020)):
    """A lit display laid over the developed room (display values): the picture through the screen's four corners, the panel's own
    black lifted a little by the glass, its edges the render's own matte, then the light it spreads in the lens."""
    h, w = picture.shape[:2]
    q = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(pins))
    big = cv2.warpPerspective(picture, q, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    lit = np.clip(big, 0, 1) * gain
    lit = 1.0 - (1.0 - lit) * (1.0 - np.array(black, np.float32))
    m = np.clip(matte, 0, 1)[..., None]
    out = base * (1.0 - m) + lit * m
    g = soft_glow(lit * m, glow)
    return 1.0 - (1.0 - np.clip(out, 0, 1)) * (1.0 - np.clip(g, 0, 1))


def move2d(w, h, at, s):
    k = w / W / s
    return np.array([[k, 0, at[0] * w * (1 - 1 / s)], [0, k, at[1] * h * (1 - 1 / s)], [0, 0, 1.0]])


def s1(a, curve):
    """The report's own voting screen. It stands 1.6 s in the report, so it runs slower here (nothing on it moves fast); half a second
    of the 'emergency meeting' card before it, its red on the desk."""
    L, note = layers_of(a.layers, "gamer_close")
    n = a.frames or 84
    lead = 12
    t = [58.40 + i / FPS for i in range(lead)] + list(np.linspace(59.095, 60.68, n - lead))
    pics = news(a.news, t)
    room = np.concatenate([L["room"] * np.float32(0.9) + L["strip"] * np.float32(0.70), L["spill"], L["face"][..., :1]], axis=2)
    h, w = room.shape[:2]
    pins = np.array(note["pins"]) * [w, h]
    top = np.percentile(room[..., 6], 99)
    for f in frames(n):
        s = math.exp(math.log(1.045) * f / max(n - 1, 1))
        m = move2d(w, h, (0.44, 0.46), s)
        r = look(room, [m], 1 if a.fast else 2)
        pic = hide_label(pics[f])
        col = srgb_to_lin(pic).mean((0, 1))
        base = curve(r[..., :3] + r[..., 3:6] * (col * S1_SPILL).astype(np.float32), note["exposure"])
        q = np.linalg.inv(m) @ np.concatenate([pins, np.ones((4, 1))], axis=1).T
        clip.add(on_screen(base, pic, (q[:2] / q[2]).T, r[..., 6] / top, gain=1.0))


S1_SPILL = 11.0


def hide_label(p):
    """The station's label stands behind the microphone; the few pixels that its soft edge might let through are the card's dark."""
    h, w = p.shape[:2]
    q = p.copy()
    y0, y1, x0, x1 = int(0.068 * h), int(0.128 * h), int(0.055 * w), int(0.170 * w)
    q[y0:y1, x0:x1] = np.array([0.17, 0.18, 0.18], np.float32) if p[y1 + 4:y1 + 12, x0:x1].mean() > 0.10 else p[y1 + 4:y1 + 6, x0:x1].mean((0, 1))
    return q


def s2(a, curve):
    """The picture of the FBI's own public post, and only the picture, on a plain dark page."""
    L, note = layers_of(a.layers, "call_room_laptop")
    n = a.frames or 96
    h, w = L["lap_face"].shape[:2]
    pins = np.array(note["pins"]) * [w, h]
    pic = news(a.news, [114.0], (0.1594, 0.0, 0.6226, 1.0))[0]
    page = np.full((900, 1440, 3), (0.095, 0.100, 0.115), np.float32)
    ph, pw = pic.shape[:2]
    k = 900 / ph
    big = cv2.resize(pic, (int(pw * k), 900), interpolation=cv2.INTER_CUBIC)
    x0 = (1440 - big.shape[1]) // 2
    page[:, x0:x0 + big.shape[1]] = np.clip(big, 0, 1)
    col = srgb_to_lin(page).mean((0, 1))
    cold = sum(L[g] * np.float32(v) for g, v in S2_MIX.items() if g in L)
    spill = L["lap_light"].mean(axis=2, keepdims=True) * (np.array(S2_SCREEN, np.float32))
    room = np.concatenate([cold + spill, L["lap_face"].max(axis=2, keepdims=True)], axis=2)
    top = np.percentile(room[..., 3][room[..., 3] > 0.3 * room[..., 3].max()], 50)
    print("page's mean colour", col, flush=True)
    for f in frames(n):
        s = math.exp(math.log(1.06) * f / max(n - 1, 1))
        m = move2d(w, h, (0.47, 0.52), s)
        r = look(room, [m], 1 if a.fast else 2)
        lin = r[..., :3]
        lin = lin * np.float32(0.91) + soft_glow(lin, ((14, 0.05), (60, 0.04)))
        q = np.linalg.inv(m) @ np.concatenate([pins, np.ones((4, 1))], axis=1).T
        clip.add(on_screen(curve(lin, note["exposure"] + 0.3), page, (q[:2] / q[2]).T, r[..., 3] / top, gain=0.96))


S2_MIX = dict(street=1.8, street_people=0.05, window=5.0, down=0.85, pend=1.0, hall=6.5, slash=1.0, key=1.0, rim=1.7, room=5.0)
S2_SCREEN = (0.34, 0.42, 0.60)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("p1", "p3", "p4", "s1", "s2"))
    ap.add_argument("out")
    ap.add_argument("--layers", required=True)
    ap.add_argument("--table")
    ap.add_argument("--frames", type=int)
    ap.add_argument("--news")
    ap.add_argument("--stills")
    ap.add_argument("--only", help="frames f,f,f: PNGs of these beside <out>, no clip")
    ap.add_argument("--fast", action="store_true")
    args = ap.parse_args()
    table = Curve(args.table or Path(args.layers) / "agx.npz")
    stills = {}
    if args.stills:
        d, fr = args.stills.split(":")
        Path(d).mkdir(parents=True, exist_ok=True)
        stills = {int(f): Path(d) / f"{args.what}_{int(f):03d}.png" for f in fr.split(",")}
    ONLY = [int(f) for f in args.only.split(",")] if args.only else None
    clip = Sheet(args.out) if ONLY else Clip(args.out, args.frames or {"p1": 120, "p3": 72, "p4": 78, "s1": 84, "s2": 96}[args.what], stills)
    {"p1": p1, "p3": p3, "p4": p4, "s1": s1, "s2": s2}[args.what](args, table)
    clip.close()
