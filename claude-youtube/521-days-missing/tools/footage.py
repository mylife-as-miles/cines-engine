#!/usr/bin/env python3
"""footage.py: real news footage for the edit, cut, cropped and graded from design/edit/footage.json.

    FOOTAGE_SRC=<folder[:folder ...] of the source clips> <gfx python> tools/footage.py make [id ...]   -> out/footage/<id>.mp4
    ... tools/footage.py try id frame[,frame ...] OUT.jpg ['{"grade": {...}}']                a few finished frames, no clip
    ... tools/footage.py check [id ...]                                                       what the finished clips measure

The clips come out as 1920x1080, exactly 24 fps, the exact frame count, H.264 crf 12, yuv420p, BT.709, without sound. The
assembler takes them as they are (kind "clip", look "none": no grade, grain or vignette of its own), so the film's print
from scenes/shoot.py (curves, colour, vignette, grain) is laid on here. A tone in design/edit/tones.json would come on top.

The source clips stay outside the repository: parts of them hold pictures that are never shown. Two fences keep them out,
and the tool stops when a shot would cross one:
  "within"   the first and last source frame a shot may read (one picture between two cuts, nothing beside it)
  "inside"   [x0, y0, x1, y1] in source pixels: the crop never leaves it, on any frame

A source ("sources"): "file", "fps", "size" (1920x1080 unless said), "begins" (the time of its first picture, 0 unless said).
A shot (design/edit/footage.json, "shots"):
  "source", "start"   the clip, and the source time of the film's first frame. Film frame k shows the source picture that is
                      on screen in the middle of that frame: nothing is blended or slowed, so lips stay with the voice
  "frames"            film frames
  "each"              true: every source frame once, one for each film frame (30 pictures a second then run at 0.8 of their speed)
  "hold"              the last so many film frames keep the last picture of the source while the crop and the grain go on
                      (a frozen frame the narrator may begin over: choose one with open eyes)
  "between"           [first, last] source frame, in place of "start": for a phone video that repeats its pictures (stop and go).
                      Only the pictures that differ are taken, in even steps, and the film frames between two of them are made
                      from both by their motion. For leaves and bark only: never with a person in the crop
  "crop"              [[x, y, width], [x, y, width]] at the first and the last frame, 16:9; between them an even move with
                      soft ends, sub-pixel. "turn": the crop is turned by so many degrees about its own middle (a sheet of
                      paper that lies aslant, so that a line above it stays outside)
  "steady"            {"region": [x0, y0, x1, y1], "but": [...], "keep": 0.2, "smooth": 0.6}: a hand-held picture is held on
                      what stands in the region; "keep" is the share of its slow sway that stays, "size": 0 leaves its size
                      alone. "crop" then counts in the pixels of the shot's middle frame. "plane": [[x, y], ...] in place of
                      "region" holds a flat thing (a screen) by its corners in the middle frame, also when it turns away
  "fields"            true: the source is interlaced (comb lines on what moves); its half pictures are taken apart when read
  "clean"             0 to 1, the clean-up of compression noise (motion-compensated over five frames, then a light local one)
  "crisp"             what the enlargement gets back in fine contrast (0.4 is light)
  "glide"             for leaves and bark (not for people): smooths along the edges, never across them, so that the steps of
                      the compression blocks go; the reach in film pixels
  "still"             {"area": [[x, y], ...], "of": 5, "soft": 0.008}: in this part of the frame (shares of it; a tree trunk, never
                      a person) the middle value of so many neighbouring frames, so that a loose hair flying past is gone
  "soften"            [{"area": [[x, y], ...], "by": 20, "soft": 0.008}]: this part of the frame (a maker's name, never a person)
                      is blurred by so many film pixels, until it cannot be read. For a place that moves (a player's name in a
                      filmed game): "follow": [[source frame, x, y], ...], "size": [w, h], "turn": degrees, in source pixels
  "grade"             a name from "grades" or an entry of its own; {"like": name, ...} changes single values
A grade works on the light itself (linear):
  "ev", "out"         stops over the frame, and outside the pools on top of it
  "pools"             [{"xy", "r", "soft", "to": {"xy", "r"}}] in shares of the frame, as in tools/tone.py
  "shades"            [{"xy", "r", "soft", "ev", "to"}] soft windows that go down by their own stops (a bright corner, a sign)
  "sat", "out_sat"    colour left, in the pools and outside
  "hues"              [{"at": degrees, "width", "sat", "ev", "where": "out"}] calms one family of colours
  "curve"             [[in, out] ...] the luma curve on the display scale: its top is the white of the picture
  "shade", "light"    [r, g, b] colour of the dark and of the bright parts
  "vignette", "grain" shares of the film print's own; "fine": a finer grain on top, in 8-bit steps
"""
import json, math, os, re, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from numba import njit, prange
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
PLAN, OUT = ROOT / "design/edit/footage.json", ROOT / "out/footage"
W, H, FPS = 1920, 1080, 24
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
cv2.setNumThreads(int(os.environ.get("NUMBA_NUM_THREADS", "2")))


# ------------------------------------------------------------------------------------------------ the plan

def plan():
    d = json.loads(PLAN.read_text())
    for i, s in d["shots"].items():
        g = s["grade"]
        if isinstance(g, str):
            s["grade"] = dict(d["grades"][g])
        elif "like" in g:
            s["grade"] = {**d["grades"][g["like"]], **{k: v for k, v in g.items() if k != "like"}}
        q = d["sources"][s["source"]]
        s.update(id=i, fps=q["fps"], file=q["file"], size=q.get("size", [1920, 1080]), begins=q.get("begins", 0.0))
    return d


def source_file(s):
    for folder in os.environ.get("FOOTAGE_SRC", "").split(os.pathsep):
        if folder and (Path(folder) / s["file"]).exists():
            return Path(folder) / s["file"]
    raise SystemExit(f"{s['file']}: set FOOTAGE_SRC to the folders of the source clips (they are not kept in the repository)")


def source_frames(s):
    """The source frame of every film frame: the one on screen in the middle of it."""
    n = s["frames"] - s.get("hold", 0)
    f = [int(math.floor((s["start"] - s["begins"] + (k + 0.5) / FPS) * s["fps"] + 1e-6)) for k in range(n)]
    if s.get("each"):
        f = [round((s["start"] - s["begins"]) * s["fps"]) + k for k in range(n)]
    f += f[-1:] * (s["frames"] - n)
    a, b = s["within"]
    if f[0] < a or f[-1] > b:
        raise SystemExit(f"{s['id']}: needs source frames {f[0]}-{f[-1]}, may only read {a}-{b}")
    return f


def ease(u):
    return 0.5 * u + 0.5 * u * u * (3 - 2 * u)                         # an even move whose ends are soft, never a full stop


def window(s, k):
    """Film frame k's window as a matrix: film pixel (x, y, 1) -> source pixel of the calm picture."""
    (x0, y0, w0), (x1, y1, w1) = s["crop"]
    e = ease(k / max(1, s["frames"] - 1))
    w = w0 * (w1 / w0) ** e
    q = (w - w0) / (w1 - w0) if abs(w1 - w0) > 1e-9 else e              # the corner goes with the width: one straight move
    m = w / W
    M = np.array([[m, 0, x0 + (x1 - x0) * q], [0, m, y0 + (y1 - y0) * q], [0, 0, 1.0]])
    if s.get("turn"):
        a, c = math.radians(s["turn"]), M @ np.array([W / 2, H / 2, 1.0])
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
        R[:2, 2] = c[:2] - R[:2, :2] @ c[:2]
        M = R @ M
    return M


# ------------------------------------------------------------------------------------------------ reading

def read(s, a, b):
    """Source frames a..b as Y, U, V planes; never outside the shot's own picture."""
    a, b = max(a, s["within"][0]), min(b, s["within"][1])
    n, (SW, SH) = b - a + 1, s["size"]
    raw = subprocess.run(["ffmpeg", "-v", "error", *(["-ss", f"{(a - 0.5) / s['fps'] + s['begins']:.6f}"] if a else []), "-i", str(source_file(s)), "-frames:v", str(n),
                          *(["-vf", "bwdif=mode=send_frame:parity=auto:deint=all"] if s.get("fields") else []), "-an", "-fps_mode", "passthrough", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(n, SW * SH * 3 // 2)
    c = v[:, SW * SH:].reshape(n, 2, SH // 2, SW // 2)
    return a, v[:, :SW * SH].reshape(n, SH, SW), c[:, 0], c[:, 1]


# ------------------------------------------------------------------------------------------------ holding a hand-held picture

def similarity(p, q, mask, near=None):
    """How the picture under the mask went from p to q (2x3), from tracked points."""
    pts = cv2.goodFeaturesToTrack(p, 400, 0.01, 11, mask=mask, blockSize=7)
    n, ok, _ = cv2.calcOpticalFlowPyrLK(p, q, pts, None, winSize=(31, 31), maxLevel=4)
    b, ok2, _ = cv2.calcOpticalFlowPyrLK(q, p, n, None, winSize=(31, 31), maxLevel=4)
    good = (ok.ravel() == 1) & (ok2.ravel() == 1) & (np.abs(b - pts).reshape(-1, 2).max(1) < 0.7)
    m, _ = cv2.estimateAffinePartial2D(pts[good], n[good], method=cv2.RANSAC, ransacReprojThreshold=1.5, maxIters=4000, confidence=0.999)
    return np.vstack([m, [0, 0, 1]])


def flat(p, q, mask):
    """The same for a flat thing under the mask, exactly (3x3, with its perspective)."""
    pts = cv2.goodFeaturesToTrack(p, 500, 0.004, 7, mask=mask, blockSize=5)
    n, ok, _ = cv2.calcOpticalFlowPyrLK(p, q, pts, None, winSize=(25, 25), maxLevel=4)
    b, ok2, _ = cv2.calcOpticalFlowPyrLK(q, p, n, None, winSize=(25, 25), maxLevel=4)
    good = (ok.ravel() == 1) & (ok2.ravel() == 1) & (np.abs(b - pts).reshape(-1, 2).max(1) < 0.7)
    return cv2.findHomography(pts[good], n[good], cv2.RANSAC, 1.2, maxIters=5000, confidence=0.999)[0]


def steady_plane(corner, first, Y, ids, ref):
    """For each frame the similarity that lays the flat thing of the middle frame best on that frame."""
    size = Y.shape[2], Y.shape[1]
    base = cv2.fillPoly(np.zeros(Y.shape[1:], np.uint8), [np.int32(corner)], 255)
    T = {ref: np.eye(3)}
    for way in (1, -1):
        i = ref
        while ids[0] <= i + way <= ids[-1]:
            mask = cv2.warpPerspective(base, T[i], size, flags=cv2.INTER_NEAREST)
            T[i + way] = flat(Y[i - first], Y[i + way - first], mask) @ T[i]
            i += way
    yy, xx = np.nonzero(base[::16, ::16])
    p = np.stack([xx * 16.0, yy * 16.0, np.ones(len(xx))])
    z = p[0] + 1j * p[1]
    res = {}
    for i in T:
        if i != ref:
            back = cv2.warpPerspective(Y[i - first], np.linalg.inv(T[i]), size, flags=cv2.INTER_LINEAR)
            T[i] = T[i] @ flat(Y[ref - first], back, base)
        q = T[i] @ p
        w = (q[0] + 1j * q[1]) / q[2]
        a = (np.conj(z - z.mean()) * (w - w.mean())).sum() / (np.abs(z - z.mean()) ** 2).sum()
        b = w.mean() - a * z.mean()
        res[i] = np.array([[a.real, -a.imag, b.real], [a.imag, a.real, b.imag], [0, 0, 1.0]])
    return res


def steady(s, first, Y, frames):
    """For each source frame: calm picture -> that frame (3x3). Without "steady" nothing moves."""
    st, (SW, SH) = s.get("steady"), s["size"]
    ids = sorted(set(frames))
    if not st:
        return {i: np.eye(3) for i in ids}
    key = json.dumps([st, ids[0], ids[-1], s["file"]])
    memo = OUT / f".steady_{s['id']}.json"
    if memo.exists() and (d := json.loads(memo.read_text()))["key"] == key:
        T = {int(k): np.array(v) for k, v in d["t"].items()}
    else:
        mask = np.zeros((SH, SW), np.uint8)
        x0, y0, x1, y1 = st.get("region", [0, 0, SW, SH])
        mask[y0:y1, x0:x1] = 255
        for bx in st.get("but", []):
            mask[bx[1]:bx[3], bx[0]:bx[2]] = 0
        ref = (ids[0] + ids[-1]) // 2
        T = steady_plane(st["plane"], first, Y, ids, ref) if "plane" in st else {ref: np.eye(3)}
        for way in (1, -1) if "plane" not in st else ():
            i = ref
            while ids[0] <= i + way <= ids[-1]:
                T[i + way] = similarity(Y[i - first], Y[i + way - first], mask) @ T[i]
                i += way
        for i in T:                                                     # and once more straight against the middle frame: no creep
            if i != ref and "plane" not in st:
                back = cv2.warpAffine(Y[i - first], np.linalg.inv(T[i])[:2], (SW, SH), flags=cv2.INTER_LINEAR)
                T[i] = T[i] @ similarity(Y[ref - first], back, mask)
        OUT.mkdir(parents=True, exist_ok=True)
        memo.write_text(json.dumps({"key": key, "t": {str(i): T[i].tolist() for i in T}}))
    order = sorted(T)
    x, y = zip(*st["plane"]) if "plane" in st else (st["region"][0::2], st["region"][1::2])
    c = np.array([(min(x) + max(x)) / 2, (min(y) + max(y)) / 2, 1.0])
    path = np.array([[*(T[i] @ c - c)[:2], math.log(math.hypot(T[i][0, 0], T[i][1, 0])), math.atan2(T[i][1, 0], T[i][0, 0])] for i in order])
    slow = gaussian_filter1d(path, float(st.get("smooth", 0.6)) * s["fps"], axis=0, mode="nearest")
    keep = np.array([st.get("keep", 0.2)] * 4, np.float64)
    want = slow * keep + path.mean(0) * (1 - keep)
    if st.get("size", 1) == 0:                                          # its size is the camera's own walk: leave it
        want[:, 2] = path[:, 2]
    res = {}
    for i, w in zip(order, want):
        z, a = math.exp(w[2]), w[3]
        R = np.array([[z * math.cos(a), -z * math.sin(a), 0], [z * math.sin(a), z * math.cos(a), 0], [0, 0, 1.0]])
        R[:2, 2] = c[:2] + w[:2] - R[:2, :2] @ c[:2]
        res[i] = T[i] @ np.linalg.inv(R)
    return res


def corners(M):
    p = M @ np.array([[0, W, 0, W], [0, 0, H, H], [1, 1, 1, 1.0]])
    return p[0].min(), p[1].min(), p[0].max(), p[1].max()


def fence(s, frames, hold):
    """The window of every frame, checked against the shot's fence; returns them and the smallest distance to each side."""
    x0, y0, x1, y1 = s["inside"]
    ms, room = [], np.full(4, 1e9)
    for k, i in enumerate(frames):
        M = hold[i] @ window(s, k)
        a, b, c, d = corners(M)
        room = np.minimum(room, [a - x0, b - y0, x1 - c, y1 - d])
        ms.append(M)
    if room.min() < 0:
        raise SystemExit(f"{s['id']}: the crop leaves its fence {s['inside']}: room left, top, right, bottom {np.round(room, 1).tolist()}")
    return ms, room


# ------------------------------------------------------------------------------------------------ clean-up and enlargement

_DIS = {}


def flow(a, b):
    if "d" not in _DIS:
        _DIS["d"] = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        _DIS["d"].setUseSpatialPropagation(True)
    return _DIS["d"].calc(a, b, None)


def clean(j, box, Y, U, V, amount):
    """Frame j inside the box: compression noise averaged away over the neighbours where they show the same thing (moving
    parts are followed, and left alone where they changed: a mouth keeps its own shape), then a light local smoothing."""
    x0, y0, x1, y1 = box
    y = Y[j, y0:y1, x0:x1]
    u, v = (c[j, y0 // 2:y1 // 2, x0 // 2:x1 // 2].astype(np.float32) for c in (U, V))
    ref = y.astype(np.float32)
    if amount <= 0:
        return ref, u, v
    h, w = y.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    acc, tot = ref.copy(), np.ones_like(ref)
    au, av, tc = u.copy(), v.copy(), np.ones_like(u)
    soft = cv2.GaussianBlur(y, (0, 0), 1.0)
    for d, share in ((-1, 0.9), (1, 0.9), (-2, 0.6), (2, 0.6)):
        if not 0 <= j + d < len(Y):
            continue
        o = Y[j + d, y0:y1, x0:x1]
        f = flow(soft, cv2.GaussianBlur(o, (0, 0), 1.0))
        mx, my = gx + f[..., 0], gy + f[..., 1]
        wy = cv2.remap(o.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        e = cv2.GaussianBlur((wy - ref) ** 2, (0, 0), 1.6)
        k = share * amount * np.exp(-e / (2 * 3.2 ** 2))
        acc += k * wy
        tot += k
        kc = cv2.resize(k, (u.shape[1], u.shape[0]), interpolation=cv2.INTER_AREA)
        cx, cy = cv2.resize(mx, (u.shape[1], u.shape[0]), interpolation=cv2.INTER_AREA) / 2 - 0.25, cv2.resize(my, (u.shape[1], u.shape[0]), interpolation=cv2.INTER_AREA) / 2 - 0.25
        au += kc * cv2.remap(np.ascontiguousarray(U[j + d, y0 // 2:y1 // 2, x0 // 2:x1 // 2]).astype(np.float32), cx, cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        av += kc * cv2.remap(np.ascontiguousarray(V[j + d, y0 // 2:y1 // 2, x0 // 2:x1 // 2]).astype(np.float32), cx, cy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        tc += kc
    acc /= tot
    near = cv2.bilateralFilter(acc, 5, 5.0, 1.3)
    acc += (near - acc) * 0.6 * amount
    return acc, cv2.GaussianBlur(au / tc, (0, 0), 0.7), cv2.GaussianBlur(av / tc, (0, 0), 0.7)


def motion(a, b):
    """How the film-size picture a goes to b, in film pixels (found at half size)."""
    p, q = (np.clip(cv2.GaussianBlur(cv2.resize(x, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1.2), 0, 255).astype(np.uint8) for x in (a, b))
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    d.setUseSpatialPropagation(True)
    return cv2.resize(cv2.GaussianBlur(d.calc(p, q, None), (0, 0), 2.0), (W, H), interpolation=cv2.INTER_LINEAR) * 2


def between(a, b, u, ab, ba):
    """The picture at the share u of the way from a to b: both real pictures are led along their motion to that moment and
    laid together; where they do not agree (a leaf that turned away), the nearer one counts."""
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    fa, fb = -(1 - u) * u * ab + u * u * ba, (1 - u) ** 2 * ab - u * (1 - u) * ba
    a, b = ([cv2.remap(x, gx + f[..., 0].astype(np.float32), gy + f[..., 1].astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for x in p] for p, f in ((a, fa), (b, fb)))
    off = np.clip((cv2.GaussianBlur(np.abs(a[0] - b[0]), (0, 0), 3.0) - 5) / 15, 0, 1)
    v = (u + (min(1.0, max(0.0, (u - 0.5) / 0.4 + 0.5)) - u) * off).astype(np.float32)
    return tuple(p + (q - p) * v for p, q in zip(a, b))


def _taps(n=2048):
    t = np.zeros((n + 1, 6), np.float32)
    for p in range(n + 1):
        x = np.arange(-2, 4) - p / n
        k = np.sinc(x) * np.sinc(x / 3) * (np.abs(x) < 3)
        t[p] = k / k.sum()
    return t


_LZ = _taps()


@njit(parallel=True, fastmath=True, cache=True)
def _lanczos(src, m, taps, ring, out):
    """Lanczos-3 at exact places; "ring" holds the overshoot beside hard edges to what the four nearest pixels show."""
    h, w = src.shape
    n = taps.shape[0] - 1
    for Y in prange(out.shape[0]):
        for X in range(out.shape[1]):
            sx = m[0, 0] * (X + 0.5) + m[0, 1] * (Y + 0.5) + m[0, 2] - 0.5
            sy = m[1, 0] * (X + 0.5) + m[1, 1] * (Y + 0.5) + m[1, 2] - 0.5
            ix, iy = int(np.floor(sx)), int(np.floor(sy))
            px, py = int((sx - ix) * n + 0.5), int((sy - iy) * n + 0.5)
            acc = 0.0
            for b in range(6):
                yy = min(h - 1, max(0, iy + b - 2))
                row = 0.0
                for a in range(6):
                    row += src[yy, min(w - 1, max(0, ix + a - 2))] * taps[px, a]
                acc += row * taps[py, b]
            ax, bx = min(w - 1, max(0, ix)), min(w - 1, max(0, ix + 1))
            ay, by = min(h - 1, max(0, iy)), min(h - 1, max(0, iy + 1))
            p, q, r, s = src[ay, ax], src[ay, bx], src[by, ax], src[by, bx]
            lo, hi = min(min(p, q), min(r, s)), max(max(p, q), max(r, s))
            out[Y, X] = acc * (1 - ring) + min(hi, max(lo, acc)) * ring


@njit(parallel=True, fastmath=True, cache=True)
def _glide(a, tx, ty, reach, out):
    h, w = a.shape
    for y in prange(h):
        for x in range(w):
            L = reach[y, x]
            acc, tot = a[y, x], 1.0
            if L > 0.3:
                n = int(L * 1.8) + 1
                for way in (-1.0, 1.0):
                    for k in range(1, n + 1):
                        px, py = x + way * k * tx[y, x], y + way * k * ty[y, x]
                        if px < 0 or py < 0 or px > w - 1.001 or py > h - 1.001:
                            break
                        i, j = int(px), int(py)
                        fx, fy = px - i, py - j
                        q = np.exp(-0.5 * (k / L) ** 2)
                        acc += q * ((a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy)
                        tot += q
            out[y, x] = acc / tot


def glide(a, reach):
    """Smoothing along the direction every edge runs in, as far as there is one."""
    b = cv2.GaussianBlur(a, (0, 0), 1.6)
    gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0), cv2.Sobel(b, cv2.CV_32F, 0, 1)
    j11, j22, j12 = (cv2.GaussianBlur(q, (0, 0), 3.2) for q in (gx * gx, gy * gy, gx * gy))
    d = np.sqrt((j11 - j22) ** 2 + 4 * j12 ** 2)
    ang = 0.5 * np.arctan2(2 * j12, j11 - j22)
    sure = d / (j11 + j22 + 4.0)
    out = np.empty_like(a)
    _glide(a, -np.sin(ang), np.cos(ang), (reach * sure).astype(np.float32), out)
    return out


def enlarge(y, u, v, M, box, crisp, along=0.0):
    """The window of the cleaned planes at film size."""
    off = np.array([[1, 0, -box[0]], [0, 1, -box[1]], [0, 0, 1.0]])
    ml = off @ M
    half = np.array([[0.5, 0, 0.25], [0, 0.5, 0], [0, 0, 1.0]])        # H.264 colour sits on the left luma pixel, between two rows
    mc = half @ ml
    a, b, c = (np.empty((H, W), np.float32) for _ in range(3))
    _lanczos(y, ml, _LZ, 0.3, a)
    _lanczos(u, mc, _LZ, 0.6, b)
    _lanczos(v, mc, _LZ, 0.6, c)
    if along > 0:
        a = glide(a, along)
    if crisp > 0:
        z = W / math.hypot(M[0, 0] * W, M[1, 0] * W)
        d = a - cv2.GaussianBlur(a, (0, 0), 0.85 * z)
        d2 = a - cv2.GaussianBlur(a, (0, 0), 2.2 * z)
        lo, hi = cv2.erode(a, np.ones((5, 5), np.uint8)), cv2.dilate(a, np.ones((5, 5), np.uint8))
        s = a + crisp * d / (1 + np.abs(d) / 12) + 0.35 * crisp * d2 / (1 + np.abs(d2) / 16)
        a = np.minimum(hi + 2.0, np.maximum(lo - 2.0, s))
    return a, b, c


# ------------------------------------------------------------------------------------------------ the grade and the film's print

def film_print():
    """Curves, colour, vignette and grain of scenes/shoot.py GRADE, read from there: one print for everything in the film."""
    m = re.search(r'^GRADE = \((.*?)\)\s*(?:#.*)?$', (ROOT / "scenes/shoot.py").read_text(), re.S | re.M)
    t = "".join(re.findall(r'"([^"]*)"', m.group(1)))
    lut = np.empty((3, 4097), np.float32)
    for i, c in enumerate("rgb"):
        p = np.array([list(map(float, q.split("/"))) for q in re.search(rf"\b{c}='([^']+)'", t).group(1).split()])
        lut[i] = np.clip(CubicSpline(p[:, 0], p[:, 1], bc_type="natural")(np.linspace(0, 1, 4097)), 0, 1)
    return {"lut": lut, "sat": float(re.search(r"saturation=([\d.]+)", t).group(1)),
            "angle": math.pi / float(re.search(r"angle=PI/([\d.]+)", t).group(1)), "noise": float(re.search(r"alls=(\d+)", t).group(1))}


def spot(p, u, sw=320, sh=180):
    """One soft window at the share u of the shot: 1 inside, 0 outside (as in tools/tone.py)."""
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    q = p.get("to", {})
    mid = [a + (b - a) * u for a, b in zip(p["xy"], q.get("xy", p["xy"]))]
    rad = [a + (b - a) * u for a, b in zip(p["r"], q.get("r", p["r"]))]
    d = np.sqrt((((xx + 0.5) / sw - mid[0]) / rad[0]) ** 2 + (((yy + 0.5) / sh - mid[1]) / rad[1]) ** 2)
    soft = float(p.get("soft", 0.8))
    k = np.clip((1 + soft * 0.5 - d) / max(1e-3, soft), 0, 1)
    return k * k * (3 - 2 * k)


def light_maps(g, u):
    """How much of the pools' light falls on each place (0 to 1), and the stops of the soft dark windows."""
    full = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    m = full(np.maximum.reduce([spot(p, u) for p in g["pools"]])).clip(0, 1) if g.get("pools") else np.ones((H, W), np.float32)
    return m, full(sum((spot(p, u) * float(p["ev"]) for p in g.get("shades", [])), np.zeros((180, 320), np.float32)))


_G22 = (np.linspace(0, 1.25, 5121) ** 2.2).astype(np.float32)          # display -> light, up to 125 %
_G45 = (np.linspace(0, 1, 8193) ** (2 / 2.2)).astype(np.float32)       # the root of light -> display


@njit(parallel=True, fastmath=True, cache=True)
def _grade(y, u, v, pool, gain, vig, g22, g45, curve, lut, sat, out_sat, hues, shade, light, psat, fine, noise, res):
    n = curve.shape[0] - 1
    for j in prange(y.shape[0]):
        for i in range(y.shape[1]):
            l = (y[j, i] - 16.0) * (1.0 / 219.0)
            cb, cr = (u[j, i] - 128.0) * (1.0 / 224.0), (v[j, i] - 128.0) * (1.0 / 224.0)
            r, g, b = l + 1.5748 * cr, l - 0.1873 * cb - 0.4681 * cr, l + 1.8556 * cb
            mx, mn = max(r, max(g, b)), min(r, min(g, b))
            m = pool[j, i]
            s, stops, f = out_sat + (sat - out_sat) * m, 0.0, gain[j, i]
            c = mx - mn
            if c > 0.01 and mx > 0.02:                                  # the families of colour that are to be calmer
                if mx == r:
                    h = (g - b) / c
                elif mx == g:
                    h = 2.0 + (b - r) / c
                else:
                    h = 4.0 + (r - g) / c
                h = (h * 60.0) % 360.0
                k0 = min(1.0, max(0.0, (c / mx - 0.06) / 0.18))
                for q in range(hues.shape[0]):
                    d = abs(h - hues[q, 0])
                    d = min(d, 360.0 - d)
                    k = min(1.0, max(0.0, (1.0 - d / hues[q, 1]) * 1.6)) * k0
                    k = k * k * (3 - 2 * k)
                    if hues[q, 4] > 0:
                        k *= 1.0 - m
                    s *= 1.0 + (hues[q, 2] - 1.0) * k
                    stops += hues[q, 3] * k
            if stops != 0.0:
                f *= 2.0 ** stops
            r = g22[int(min(1.25, max(0.0, r)) * 4096.0)] * f
            g = g22[int(min(1.25, max(0.0, g)) * 4096.0)] * f
            b = g22[int(min(1.25, max(0.0, b)) * 4096.0)] * f
            L = 0.2126 * r + 0.7152 * g + 0.0722 * b
            d = g45[int(np.sqrt(min(1.0, L)) * 8192.0)] if L < 1.0 else L ** (1 / 2.2)
            t = min(1.0, d) * n
            a = int(t)
            if a >= n:
                o = curve[n]
            else:
                o = curve[a] + (curve[a + 1] - curve[a]) * (t - a)
            z = (o ** 2.2) / (L + 1e-6) if L > 1e-6 else 0.0
            L *= z
            hot = min(1.0, max(0.0, (d - 0.72) / 0.3))                  # the brightest parts lose colour, as on film
            s *= 1.0 - 0.45 * hot * hot
            r, g, b = L + (r * z - L) * s, L + (g * z - L) * s, L + (b * z - L) * s
            w = min(1.0, max(0.0, (o - 0.06) / 0.3))                    # the shade's own colour stays in the dark, skin is left alone
            w = w * w * (3 - 2 * w)
            r *= shade[0] + (light[0] - shade[0]) * w
            g *= shade[1] + (light[1] - shade[1]) * w
            b *= shade[2] + (light[2] - shade[2]) * w
            r = g45[int(np.sqrt(min(1.0, max(0.0, r))) * 8192.0)]
            g = g45[int(np.sqrt(min(1.0, max(0.0, g))) * 8192.0)]
            b = g45[int(np.sqrt(min(1.0, max(0.0, b))) * 8192.0)]
            r, g, b = lut[0, int(r * 4096.0)], lut[1, int(g * 4096.0)], lut[2, int(b * 4096.0)]
            L = 0.299 * r + 0.587 * g + 0.114 * b
            q2, e = vig[j, i] * 255.0, fine[j, i]
            res[j, i, 0] = np.uint16(min(255.0, max(0.0, (L + (r - L) * psat) * q2 + e + noise[j, i, 0])) * 257.0 + 0.5)
            res[j, i, 1] = np.uint16(min(255.0, max(0.0, (L + (g - L) * psat) * q2 + e + noise[j, i, 1])) * 257.0 + 0.5)
            res[j, i, 2] = np.uint16(min(255.0, max(0.0, (L + (b - L) * psat) * q2 + e + noise[j, i, 2])) * 257.0 + 0.5)


_FIX = {}


def finish(s, k, planes):
    """The cleaned, enlarged planes of film frame k -> the finished picture, 16 bit RGB."""
    g = s["grade"]
    if _FIX.get("id") != s["id"]:
        p = film_print()
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot(xx + 0.5 - W / 2, yy + 0.5 - H / 2) / math.hypot(W / 2, H / 2)
        vig = np.cos(p["angle"] * r) ** 4
        x, y = np.array(g["curve"], np.float64).T
        rs = np.random.RandomState(11)
        fine = cv2.GaussianBlur(rs.randn(1500, 2500).astype(np.float32), (0, 0), 0.75)
        _FIX.clear()
        _FIX.update(id=s["id"], p=p, vig=(1 + (vig - 1) * float(g.get("vignette", 1.0))).astype(np.float32),
                    curve=PchipInterpolator(x, y)(np.linspace(0, 1, 2049)).clip(0, 1).astype(np.float32),
                    fine=(fine / fine.std() * float(g.get("fine", 0.0))).astype(np.float32),
                    noise=(rs.rand(1300, 2300, 3).astype(np.float32) - 0.5) * np.float32(p["noise"] * float(g.get("grain", 1.0))),
                    hues=np.array([[h["at"], h["width"], h.get("sat", 1.0), h.get("ev", 0.0), 1.0 if h.get("where") == "out" else 0.0] for h in g.get("hues", [])] or
                                  [[0, 1, 1, 0, 0]], np.float32))
    F = _FIX
    if "pool" not in F or any("to" in p for p in g.get("pools", []) + g.get("shades", [])):
        F["pool"], dark = light_maps(g, ease(k / max(1, s["frames"] - 1)))
        F["gain"] = np.exp2(float(g.get("ev", 0.0)) + float(g.get("out", 0.0)) * (1 - F["pool"]) + dark).astype(np.float32)
    rs = np.random.RandomState(1000 + k)                                # every frame its own piece of the grain
    a, b, c, d = rs.randint(0, 1500 - H), rs.randint(0, 2500 - W), rs.randint(0, 1300 - H), rs.randint(0, 2300 - W)
    sat, res = float(g.get("sat", 1.0)), np.empty((H, W, 3), np.uint16)
    _grade(*planes, F["pool"], F["gain"], F["vig"], _G22, _G45, F["curve"], F["p"]["lut"], sat, float(g.get("out_sat", sat)), F["hues"], np.float32(g.get("shade", [1, 1, 1])),
           np.float32(g.get("light", [1, 1, 1])), F["p"]["sat"], np.ascontiguousarray(F["fine"][a:a + H, b:b + W]), np.ascontiguousarray(F["noise"][c:c + H, d:d + W]), res)
    return res


# ------------------------------------------------------------------------------------------------ the commands

def pictures(s, only=None):
    """The finished frames, one after another (or only the named ones)."""
    pair, on, at = s.get("between"), [], None
    if pair:                                                            # a stuttering source: only the pictures that differ, in even steps
        if pair[0] < s["within"][0] or pair[1] > s["within"][1]:
            raise SystemExit(f"{s['id']}: needs source frames {pair}, may only read {s['within']}")
        first, Y, U, V = read(s, *pair)
        new = [0] + [j for j in range(1, len(Y)) if np.abs(Y[j, ::4, ::4].astype(np.int16) - Y[j - 1, ::4, ::4]).mean() > 3]
        print(f"{s['id']}: {len(new)} of {len(Y)} source pictures differ: {[first + j for j in new]}", flush=True)
        first, Y, U, V = 0, Y[new], U[new], V[new]
        at = np.linspace(0, len(new) - 1, s["frames"])
        frames = [min(int(t), len(new) - 2) for t in at]
        hold = steady({**s, "file": f"{s['file']} {pair}"}, 0, Y, range(len(new)))
        on, more = fence(s, [i + 1 for i in frames], hold)
    else:
        frames = source_frames(s)
        first, Y, U, V = read(s, frames[0] - 2, frames[-1] + 2)
        hold, more = steady(s, first, Y, frames), 1e9
    ms, room = fence(s, frames, hold)
    room = np.minimum(room, more)
    bs = np.array([corners(m) for m in ms + on])
    m, (SW, SH) = 24, s["size"]                                         # the part of the source that is worked on, on even pixels
    box = (max(0, int(bs[:, 0].min() - m)) // 2 * 2, max(0, int(bs[:, 1].min() - m)) // 2 * 2,
           min(SW, int(bs[:, 2].max() + m) // 2 * 2), min(SH, int(bs[:, 3].max() + m) // 2 * 2))
    lo, hi = pair or (frames[0], frames[-1])
    print(f"{s['id']}: source frames {lo}-{hi} ({lo / s['fps'] + s['begins']:.3f}-{(hi + 1) / s['fps'] + s['begins']:.3f} s), window {bs[0].round(1).tolist()} -> {bs[-1].round(1).tolist()}, "
          f"room to the fence {room.round(1).tolist()}", flush=True)
    done, flows, near, still = {}, {}, {}, s.get("still")

    def sized(i, M):
        if i not in done:
            for o in [o for o in done if not i - 1 <= o <= i]:
                del done[o]
            done[i] = clean(i - first, box, Y, U, V, float(s.get("clean", 0.8)))
        return enlarge(*done[i], M, box, float(s.get("crisp", 0.4)), float(s.get("glide", 0.0)))

    def large(k):
        a = sized(frames[k], ms[k])
        if not pair or at[k] - frames[k] < 0.02:
            return a
        b = sized(frames[k] + 1, on[k])
        if flows.get("of") != frames[k]:                                # the two ways of one pair serve all film frames between them
            flows.update(of=frames[k], ab=motion(a[0], b[0]), ba=motion(b[0], a[0]))
        return between(a, b, at[k] - frames[k], flows["ab"], flows["ba"])

    def place(o):
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.round(np.array(o["area"], float) * (W, H)).astype(np.int32)], 255)
        m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), float(o.get("soft", 0.008)) * W)
        ys, xs = np.where(m > 0.004); p = np.s_[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        return p, m[p]

    if still:
        n = int(still.get("of", 5)); part, m = place(still)
    blind = [(*place(o), float(o["by"])) for o in s.get("soften", []) if "area" in o]

    def moving(k):
        """The softened places that go with something in the source, as they stand on film frame k."""
        res = []
        for o in s.get("soften", []):
            if "follow" in o:
                f, x, y = np.array(o["follow"], float).T
                a, (w, h) = math.radians(o.get("turn", 0)), o["size"]
                c, d = np.array([w / 2 * math.cos(a), w / 2 * math.sin(a)]), np.array([-h / 2 * math.sin(a), h / 2 * math.cos(a)])
                m = np.array([np.interp(frames[k], f, x), np.interp(frames[k], f, y)])
                q = np.linalg.inv(ms[k]) @ np.array([[*(m + i * c + j * d), 1.0] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).T
                if q[0].max() > 0 and q[0].min() < W and q[1].max() > 0 and q[1].min() < H:
                    res.append((*place({**o, "area": (q[:2].T / (W, H)).tolist()}), float(o["by"])))
        return res
    for k in range(s["frames"]) if only is None else only:
        if not still:
            now = large(k)
            for p, w, by in blind + moving(k):                                    # what must not be read
                for x in now:
                    x[p] += w * (cv2.GaussianBlur(x, (0, 0), by)[p] - x[p])
            yield finish(s, k, now); continue
        a = max(0, min(s["frames"] - n, k - n // 2))
        near = {j: near[j] if j in near else large(j) for j in range(a, a + n)}
        now = [p.copy() for p in near[k]]
        for i, p in enumerate(now):
            p[part] += m * (np.median([near[j][i][part] for j in near], axis=0) - p[part])
        yield finish(s, k, now)


def make(s):
    OUT.mkdir(parents=True, exist_ok=True)
    out, tmp = OUT / f"{s['id']}.mp4", OUT / f".{s['id']}.part.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-r", str(FPS), "-c:v", "libx264",
                          "-crf", "12", "-preset", "veryfast", "-aq-mode", "3", "-threads", os.environ.get("NUMBA_NUM_THREADS", "2"), *TAGS, "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    for img in pictures(s):
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"{s['id']}: the encoder failed")
    r = probe(tmp)
    if (r["frames"], r["size"], r["rate"]) != (s["frames"], f"{W}x{H}", f"{FPS}/1"):
        raise SystemExit(f"{s['id']}: made {r}, wanted {s['frames']} frames")
    tmp.replace(out)
    print(f"  {out.relative_to(ROOT)}  {r['frames']} frames", flush=True)


def probe(f):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-of", "json", str(f)], capture_output=True, text=True).stdout)["streams"]
    v = next(x for x in r if x["codec_type"] == "video")
    return {"frames": int(v["nb_read_packets"]), "size": f"{v['width']}x{v['height']}", "rate": v["r_frame_rate"], "pix": v["pix_fmt"],
            "colour": "/".join(v.get(k, "?") for k in ("color_space", "color_primaries", "color_transfer", "color_range")), "sound": any(x["codec_type"] == "audio" for x in r)}


def check(s):
    """What the finished clip measures: format, brightness (8-bit luma), and whether an edge is black or stands still."""
    f = OUT / f"{s['id']}.mp4"
    if not f.exists():
        print(f"{s['id']}: not made yet"); return
    r = probe(f)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "scale=480:270:flags=area:in_color_matrix=bt709,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 270, 480, 3).astype(np.float32)
    y = a @ np.float32([0.2126, 0.7152, 0.0722])
    edge = {"left": y[:, :, :2], "right": y[:, :, -2:], "top": y[:, :2], "bottom": y[:, -2:]}
    ok = (r["frames"], r["size"], r["rate"], r["pix"], r["sound"]) == (s["frames"], f"{W}x{H}", f"{FPS}/1", "yuv420p", False)
    print(f"{s['id']}: {'ok' if ok else 'WRONG'} {r['frames']} of {s['frames']} frames, {r['size']}, {r['rate']}, {r['pix']}, {r['colour']}, {'sound!' if r['sound'] else 'no sound'}\n"
          f"  luma mean {y.mean():.1f} (frames {y.mean((1, 2)).min():.1f}-{y.mean((1, 2)).max():.1f}), p1 {np.percentile(y, 1):.0f}, p50 {np.percentile(y, 50):.0f}, p90 {np.percentile(y, 90):.0f}, "
          f"p99 {np.percentile(y, 99):.0f}, max {y.max():.0f}; edges' mean {({k: round(float(v.mean()), 1) for k, v in edge.items()})}")


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("make", "try", "check"):
        raise SystemExit(__doc__)
    P = plan()["shots"]
    if sys.argv[1] == "try":
        s = P[sys.argv[2]]
        if len(sys.argv) > 5:
            for k, v in json.loads(sys.argv[5]).items():
                s[k] = {**s[k], **v} if isinstance(v, dict) and isinstance(s.get(k), dict) else v
        got = [cv2.cvtColor((x >> 8).astype(np.uint8), cv2.COLOR_RGB2BGR) for x in pictures(s, [int(k) for k in sys.argv[3].split(",")])]
        cv2.imwrite(sys.argv[4], np.vstack(got), [1, 93])
        for x in got:
            l = x @ np.float32([0.0722, 0.7152, 0.2126])
            print(f"  mean {l.mean():.1f}  p1 {np.percentile(l, 1):.0f}  p50 {np.percentile(l, 50):.0f}  p90 {np.percentile(l, 90):.0f}  p99 {np.percentile(l, 99):.0f}")
    else:
        for i in sys.argv[2:] or list(P):
            {"make": make, "check": check}[sys.argv[1]](P[i])
