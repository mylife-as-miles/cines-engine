#!/usr/bin/env python3
"""Is a finished clip right for the film? One frame after the other, never more than two in memory.

    <gfx python> edit/clip_check.py out/clips/1.02b.mp4 [more clips] [--sheet sheet.png]      first, middle and last picture of each, in the order given

Looks at: size, 24 pictures a second, H.264 yuv420p BT.709, decode errors, length (edit/cut.json, if the clip is named after its shot), brightness,
the border of a picture, pictures that stand still, and THE BEAT OF THE GRAIN: how strong the grain is in its weak pictures against its strong ones
(0.85 or more is steady; each second on its own). An encoder with a cap too tight for grain (-maxrate 24M) gives four pictures all of it and eight half of it, twice a second;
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
LIGHT = (30, 140)                                                     # mean brightness of a shot
BRIGHTER = {"0.03a": 150}                                             # her photograph in gold: the one bright picture of the opening, after the dark phone. Decided by the lead; she is not darkened for a rule
AT = ((.1, .1), (.1, .8), (.8, .1), (.8, .8), (.45, .05), (.45, .9))      # patches of 96 pixels; the strongest and the weakest do not count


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


def clip(f, want):
    top = BRIGHTER.get(os.path.splitext(os.path.basename(f))[0], LIGHT[1])
    import check
    bad, see = [], []
    if not clip_length(f): print(f"WRONG  {f}: cannot be read; it is half written"); return False, 0
    v = next(s for s in json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", f], capture_output=True, text=True, check=True).stdout)["streams"] if s["codec_type"] == "video")
    got = (v["width"], v["height"], v["r_frame_rate"], v["codec_name"], v.get("pix_fmt"), *(v.get(k) for k in ("color_primaries", "color_transfer", "color_space", "color_range")))
    if got[:5] != (1920, 1080, "24/1", "h264", "yuv420p"): bad.append("made as " + " ".join(map(str, got[:5])))
    if got[5:] == (None,) * 4: see.append("no colour information in the file: the film converts it rightly, on its own it is shown a few levels off. Put scale=out_color_matrix=bt709:out_range=tv before format=yuv420p, and the four bt709 tags")
    elif got[5:] != ("bt709", "bt709", "bt709", "tv"): bad.append("colour tags " + " ".join(map(str, got[5:])) + " instead of bt709, tv")
    luma, g, moved, last, first = [], [], [], None, None
    try:
        for a in walk(f):
            luma.append(float(a.mean())); g.append(strength(a)); moved.append(1.0 if last is None else float(np.abs(a - last).mean())); last = a
            if first is None: first = a
    except RuntimeError as e: bad.append(f"decode errors: {e}")
    n = len(luma)
    if want and n < want: bad.append(f"{n} pictures, the cut needs {want}")
    if min(luma) < 6: bad.append(f"black at {int(np.argmin(luma)) / 24:.2f} s")
    if not LIGHT[0] <= np.mean(luma) <= top: bad.append(f"mean brightness {np.mean(luma):.0f}, it should lie between {LIGHT[0]} and {top}")
    if min(moved) < .02: bad.append(f"picture {int(np.argmin(moved))} is the one before it again")
    for name, a in (("first", first), ("last", last)):
        if b := check.border(a): see.append(f"perhaps the border of the picture in the {name} one: {', '.join(b)}")
    r = beat(g)
    if r < STEADY: bad.append(f"the grain beats: {r:.2f}, weak {np.percentile(g, 10):.2f} against strong {np.percentile(g, 90):.2f}" + ("; the light changes a lot too, look at it" if np.percentile(luma, 10) < .8 * np.percentile(luma, 90) else ""))
    rate = os.path.getsize(f) * 8 / (n / 24) / 1e6
    print(f"{'WRONG' if bad else 'right'}  {f}: {n} pictures ({n / 24:.2f} s" + (f", the cut needs {want}" if want else "") + f"), brightness {min(luma):.0f} to {max(luma):.0f}, grain {np.median(g):.2f}, steady {r:.2f}, {rate:.0f} Mbit/s")
    for x in bad: print("       wrong: " + x)
    for x in see: print("       look:  " + x)
    return not bad, n


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("clips", nargs="+"); a.add_argument("--sheet"); a = a.parse_args()
    need = {s["id"]: s["frames"] + s["picture"].get("from", 0) for s in json.load(open(os.path.join(HERE, "cut.json"), encoding="utf8"))["shots"]}; fine, rows = True, []
    for f in a.clips:
        ok, n = clip(f, need.get(os.path.splitext(os.path.basename(f))[0])); fine &= ok
        if a.sheet and n: import check; rows.append([check.grab(f, i / 24, (640, 360)) for i in (0, n // 2, n - 1)])
    if a.sheet: check.sheet(rows, a.sheet); print(a.sheet)
    sys.exit(0 if fine else 1)


if __name__ == "__main__":
    main()
