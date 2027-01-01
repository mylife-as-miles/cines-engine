#!/usr/bin/env python3
"""Is a finished clip right for the film? One frame after the other, never more than two in memory.

    <gfx python> edit/clip_check.py out/clips/1.02b.mp4 [more clips] [--sheet sheet.png]      first, middle and last picture of each, in the order given

Looks at: size, 24 pictures a second, H.264 yuv420p BT.709, decode errors, length (edit/cut.json, if the clip is named after its shot), brightness,
the border of a picture, pictures that stand still, and THE BEAT OF THE GRAIN: how strong the grain is in its weak pictures against its strong ones
(0.85 or more is steady; each second on its own); PICTURES LAID OVER EACH OTHER: where only every 2nd to 8th picture was drawn and the ones between were mixed from
their two neighbours, everything that moves is seen twice; and THE SHEET of the two real photographs (hers, and the police's): its four corners, white border and all, must lie
inside the frame in the first picture, the last one the cut needs and the very last one. An encoder with a cap too tight for grain (-maxrate 24M) gives four pictures all of it and eight half of it, twice a second;
one sees it only in movement. The cure is no cap, crf 16, and encoding again from the pictures, never from the clip.
Ends with 1 if something is wrong. check.py uses grain() for every shot of the film.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv2  # noqa: E402
import numpy as np  # noqa: E402
from cut import clip_length  # noqa: E402

STEADY = .85
LIGHT = (30, 120)                                                     # mean brightness of a shot: a day picture may reach 120
BRIGHTER = {}                                                         # {shot: its own upper limit}, when the lead decides so
AT = ((.1, .1), (.1, .8), (.8, .1), (.8, .8), (.45, .05), (.45, .9))      # patches of 96 pixels; the strongest and the weakest do not count

JUMP = 8.0                                                              # how far a moving edge must leap at a drawn picture to be seen twice in the ones between (levels)
PRINTS = {("photo", ""): ("her photograph", "maria_released_wmp.jpg", 4.2 / 118), ("evidence_table", "custody"): ("the police photograph", "day_custody_wmp.jpg", 3.2 / 40)}      # (place, camera): name, file, white border as a part of its width


def outline(a):
    """Half size, without grain and without the slow changes of light: only what has an edge stays."""
    s = cv2.GaussianBlur(cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (0, 0), 1.0); return s - cv2.blur(s, (13, 13))


def leap(a, b, c):
    """How far the middle one of three outlines is from the mean of its neighbours, where it is farthest. A picture mixed from its neighbours is exactly their mean."""
    return float(np.partition(np.abs(b - (a + c) / 2).ravel(), -600)[-600:].mean())


def twice(q):
    """q: the leap at picture 1, 2, 3 ... Steady in a real movement; if only every p-th picture was drawn it leaps there and is still in between. Gives (p, the pictures between that show it) or None."""
    q = np.asarray(q)
    for p in range(2, 9):
        show = set()
        for a in range(len(q) - 3 * p):                                 # four drawn pictures in a row that leap, all between them still: one or two alone may be a lamp that flickers
            w = q[a:a + 3 * p + 1]; d = np.arange(len(w)) % p == 0
            if w[d].min() > JUMP and np.percentile(w[~d] / np.interp(np.arange(len(w)), np.flatnonzero(d), w[d])[~d], 80) < .6: show.update((a + 1 + np.flatnonzero(~d)).tolist())
        if show: return p, sorted(show)
    return None


def corners(a, which):
    """Where the sheet of a real photograph lies in a picture: its four corners with the white border, found by laying the file over it. None if it cannot be found."""
    p = cv2.imread(os.path.join(HERE, "..", "out", "archive", "photos", which[1]), cv2.IMREAD_GRAYSCALE); z = 900 / p.shape[1]; p = cv2.resize(p, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
    sift = cv2.SIFT_create(4000); light = cv2.createCLAHE(3, (8, 8)); (kp, dp), (ka, da) = (sift.detectAndCompute(light.apply(x), None) for x in (p, a.astype(np.uint8)))
    good = [m[0] for m in cv2.BFMatcher().knnMatch(dp, da, k=2) if len(m) > 1 and m[0].distance < .75 * m[1].distance]
    if len(good) < 12: return None
    M, fit = cv2.findHomography(np.float32([kp[m.queryIdx].pt for m in good]), np.float32([ka[m.trainIdx].pt for m in good]), cv2.RANSAC, 4.0)
    if M is None or fit.sum() < 12: return None
    h, w = p.shape; e = which[2] * w; return cv2.perspectiveTransform(np.float32([[[-e, -e], [w + e, -e], [w + e, h + e], [-e, h + e]]]), M)[0]


def strength(a):
    """How strong the grain is in one picture (grey, float, full size)."""
    h, w = a.shape; q = []
    for y, x in AT: p = a[int(y * h):int(y * h) + 96, int(x * w):int(x * w) + 96]; q.append(float(np.median(np.abs(p - cv2.GaussianBlur(p, (0, 0), 1.5)))) * 1.48)
    return float(np.mean(sorted(q)[1:5]))


def beat(v):
    """Weak pictures against strong ones, 1 is perfectly steady: in every second on its own, because over a whole clip the camera changes what lies in the patches."""
    r = [float(np.percentile(w, 10) / max(np.percentile(w, 90), 1e-6)) for i in range(0, max(1, len(v) - 23), 12) for w in [v[i:i + 24]] if len(w) > 12]
    return float(np.median(r)) if r else 1.0


def walk(f, start=0.0, n=None):
    """Every picture from a moment on, in grey, one at a time."""
    w, h = (int(x) for x in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(",")[:2])
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-threads", "2", "-ss", f"{start:.4f}", "-i", f, *(["-frames:v", str(n)] if n else []), "-an", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    while len(b := ff.stdout.read(w * h)) == w * h: yield np.frombuffer(b, np.uint8).reshape(h, w).astype(np.float32)
    err = ff.stderr.read().decode(errors="replace").strip(); ff.wait()
    if err: raise RuntimeError(err.splitlines()[0])


def grain(f, start=0.0, n=48):
    """The beat of the grain in n pictures of a film, and how strong the grain is."""
    v = [strength(a) for a in walk(f, start, n)]; return beat(v), float(np.median(v)) if v else 0.0


def clip(f, want, which=None, first_used=0):
    top = BRIGHTER.get(os.path.splitext(os.path.basename(f))[0], LIGHT[1])
    import check
    bad, see, fine = [], [], []
    if not clip_length(f): print(f"WRONG  {f}: cannot be read; it is half written"); return False, 0
    v = next(s for s in json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f], capture_output=True, text=True, check=True).stdout)["streams"] if s["codec_type"] == "video")
    got = (v["width"], v["height"], v["r_frame_rate"], v["codec_name"], v.get("pix_fmt"), *(v.get(k) for k in ("color_primaries", "color_transfer", "color_space", "color_range")))
    if got[:5] != (1920, 1080, "24/1", "h264", "yuv420p"): bad.append("made as " + " ".join(map(str, got[:5])))
    if got[5:] == (None,) * 4: see.append("no colour information in the file: the film converts it rightly, on its own it is shown a few levels off. Put scale=out_color_matrix=bt709:out_range=tv before format=yuv420p, and the four bt709 tags")
    elif got[5:] != ("bt709", "bt709", "bt709", "tv"): bad.append("colour tags " + " ".join(map(str, got[5:])) + " instead of bt709, tv")
    luma, g, moved, leaps, edges, kept, last, first = [], [], [], [], [], {}, None, None
    try:
        for a in walk(f):
            luma.append(float(a.mean())); g.append(strength(a)); moved.append(1.0 if last is None else float(np.abs(a - last).mean())); last = a; i = len(luma) - 1
            edges = [*edges[-2:], outline(a)]
            if len(edges) == 3: leaps.append(leap(*edges))
            if first is None: first = a
            if which and i in (first_used, (want or 0) - 1): kept[i] = a
    except RuntimeError as e: bad.append(f"decode errors: {e}")
    n = len(luma)
    if want and n < want: bad.append(f"{n} pictures, the cut needs {want}")
    if min(luma) < 6: bad.append(f"black at {int(np.argmin(luma)) / 24:.2f} s")
    if not LIGHT[0] <= np.mean(luma) <= top: bad.append(f"mean brightness {np.mean(luma):.0f}, it should lie between {LIGHT[0]} and {top}")
    if min(moved) < .02: bad.append(f"picture {int(np.argmin(moved))} is the one before it again")
    if t := twice(leaps): bad.append(f"pictures laid over each other: only every {t[0]}{'nd' if t[0] == 2 else 'rd' if t[0] == 3 else 'th'} one is drawn, the ones between show what moves twice; {len(t[1])} of them, the first are {', '.join(map(str, t[1][:6]))}, the last {t[1][-1]}")
    for i, a in sorted({**kept, n - 1: last}.items()) if which else ():
        c = corners(a, which)
        if c is None: see.append(f"{which[0]} was not found in picture {i}: look whether its whole sheet is in the frame"); continue
        h, w = a.shape; free = [c[:, 0].min(), c[:, 1].min(), w - 1 - c[:, 0].max(), h - 1 - c[:, 1].max()]; say = ", ".join(f"{v:.0f} {side}" for v, side in zip(free, ("left", "above", "right", "below")))
        (bad if min(free) < 0 else fine).append(f"{which[0]} {'is cut off' if min(free) < 0 else 'is whole'} in picture {i}; free round its sheet, in pixels: {say}")
    for name, a in (("first", first), ("last", last)):
        if b := check.border(a): see.append(f"perhaps the border of the picture in the {name} one: {', '.join(b)}")
    r = beat(g)
    if r < STEADY: bad.append(f"the grain beats: {r:.2f}, weak {np.percentile(g, 10):.2f} against strong {np.percentile(g, 90):.2f}" + ("; the light changes a lot too, look at it" if np.percentile(luma, 10) < .8 * np.percentile(luma, 90) else ""))
    rate = os.path.getsize(f) * 8 / (n / 24) / 1e6
    print(f"{'WRONG' if bad else 'right'}  {f}: {n} pictures ({n / 24:.2f} s" + (f", the cut needs {want}" if want else "") + f"), brightness {min(luma):.0f} to {max(luma):.0f}, grain {np.median(g):.2f}, steady {r:.2f}, {rate:.0f} Mbit/s")
    for x in bad: print("       wrong: " + x)
    for x in see: print("       look:  " + x)
    for x in fine: print("              " + x)
    return not bad, n


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("clips", nargs="+"); a.add_argument("--sheet"); a = a.parse_args()
    shots = json.load(open(os.path.join(HERE, "cut.json"), encoding="utf8"))["shots"]; need = {s["id"]: s["frames"] + s["picture"].get("from", 0) for s in shots}; fine, rows = True, []
    where = {s["id"]: (PRINTS.get((s["place"], "")) or PRINTS.get((s["place"], s["cam"])), s["picture"].get("from", 0)) for s in shots}
    for f in a.clips:
        i = os.path.splitext(os.path.basename(f))[0]; ok, n = clip(f, need.get(i), *where.get(i, ())); fine &= ok
        if a.sheet and n: import check; rows.append([check.grab(f, i, (640, 360)) for i in (0, n // 2, n - 1)])
    if a.sheet: check.sheet(rows, a.sheet); print(a.sheet)
    sys.exit(0 if fine else 1)


if __name__ == "__main__":
    main()
