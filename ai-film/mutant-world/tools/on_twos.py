"""Put a Kling take on twos, with ones where the whole picture sweeps, the way The D-Word was timed.

The author, 19 December 2026, on part 1: "can you make it 24 frames per second? And also have it just the same way we
did in D words, in 1s and 2s". The takes already play at 24 fps; what changes is exposure, how long each drawing stays
on screen.

Measured on part 1 (320x180 grey, mean change frame to frame): about half of Kling's frames repeat the one before, but
its fast moments get a new, smoothly in-betweened picture on every frame, which reads as AI motion.

What it does (after The D-Word's cel_look.py --full, without its fills and re-inking, which would flatten the painted
sky and grass):
1. Cuts are found much as in The D-Word (mean grey change at 320x180), but a cut must be a lone jump (over 35 and three
   times the change either side), because Kling's blasts and impact frames change as much as a cut. Every cut starts
   a new drawing.
2. Twos: each drawing is held two frames, 12 a second. The drawing shown is the second frame of its pair, so the
   picture is never late against the voices.
3. Ones where the picture sweeps: where the mean change, averaged over 6 frames, is above --ones (default 9), every
   frame is its own drawing, because twos would strobe on a turning background, a blast or a hit (the author's notes:
   "Fast bursts with wide gaps between drawings typically shift to 1s so the arc doesn't strobe").
4. Still areas dead still: where a new drawing differs from what is on screen by less than --gate (8, Lab, largest
   channel), the old drawing stays (mask opened 3x3, grown 7x7, feathered 9x9), as in The D-Word.
Picture time and frame count are unchanged, so the sound stays in sync.

Usage: on_twos.py IN.mp4 [IN2.mp4 ...] --out OUT.mp4 [--timing timing.txt] [--crf 14] [--swap N:F=G ...]
Several inputs are joined end to end first (each one's cuts kept), so a whole part can be timed in one pass.
Raw frames can also go to stdout (--out -) for a following ffmpeg that adds subtitles and sound.
--swap is a free picture fix that keeps the frame count: in input N (from 1), frame F (or frames F-F2) shows that
input's frame G instead. It is applied before the timing is planned, so cuts and ones see the fixed picture.
"""
import argparse
import subprocess
import sys

import cv2
import numpy as np


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout.strip()
    w, h = map(int, out.split(","))
    return w, h


def small_grey(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=320:180,format=gray", "-f", "rawvideo",
                          "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 180, 320).astype(np.float32)


def parse_swaps(specs, counts):
    """['3:485-489=484', ...] -> {global frame: global source frame}"""
    offs = np.cumsum([0] + list(counts)).tolist()
    out = {}
    for spec in specs or []:
        inp, rest = spec.split(":")
        frm, src = rest.split("=")
        a, _, b = frm.partition("-")
        i = int(inp) - 1
        a, b, src = int(a), int(b or a), int(src)
        assert 0 <= a <= b < counts[i] and 0 <= src < counts[i], spec
        for f in range(a, b + 1):
            out[offs[i] + f] = offs[i] + src
    return out


def plan(inputs, ones_thr=9.0, cut_thr=35.0, window=6, swaps=None):
    """Per output frame: which source frame it shows, and whether it starts a new drawing."""
    greys = [small_grey(p) for p in inputs]
    g = np.concatenate(greys)
    swap = parse_swaps(swaps, [len(x) for x in greys])
    g = g[[swap.get(i, i) for i in range(len(g))]]
    n = len(g)
    d = np.concatenate([[0.0], np.abs(np.diff(g, axis=0)).mean((1, 2))])  # d[i]: change from frame i-1 to i
    starts = set(np.cumsum([0] + [len(x) for x in greys[:-1]]).tolist())  # each take's first frame
    # A cut is a lone jump: over cut_thr and three times the change on either side. The D-Word's plain "over 20"
    # took Kling's blasts and impact frames here for cuts (26 in 12 s of take B, where there are 3).
    nb = np.maximum(np.concatenate([d[:1], d[:-1]]), np.concatenate([d[1:], d[-1:]]))
    cuts = sorted(starts | {i for i in range(1, n) if d[i] > cut_thr and d[i] > 3 * nb[i]})
    k = np.ones(window) / window
    sweep = np.convolve(d, k, mode="same") > ones_thr
    show, new, step = [0] * n, [False] * n, [2] * n
    cut_set = set(cuts)
    i = 0
    while i < n:
        if sweep[i]:
            show[i], new[i], step[i] = i, True, 1
            i += 1
            continue
        j = i + 1  # the pair (i, j) shares one drawing unless j starts a cut or a sweep
        if j < n and j not in cut_set and not sweep[j]:
            show[i] = show[j] = j
            new[i], step[i], step[j] = True, 2, 2
            i += 2
        else:
            show[i], new[i], step[i] = i, True, 2
            i += 1
    return show, new, step, cuts, d, sweep, swap


def frames(inputs, w, h):
    for p in inputs:
        proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}:flags=lanczos",
                                 "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        size = w * h * 3
        while True:
            buf = proc.stdout.read(size)
            if len(buf) < size:
                break
            yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        proc.wait()


def swapped(src, swap, n):
    """The source frames in order, with each swapped frame replaced by its source (which may come before or after)"""
    last = {}
    for i in range(n):
        last[swap.get(i, i)] = i
    cache, nxt = {}, 0
    for i in range(n):
        j = swap.get(i, i)
        while nxt <= j:
            cache[nxt] = next(src)
            nxt += 1
        yield cache[j]
        for k in [k for k in cache if last.get(k, -1) <= i]:
            del cache[k]


def render(inputs, show, new, cuts, w, h, gate=8.0, swap=None):
    """Yield output frames. Reads ahead one frame, because a pair shows its second frame."""
    cut_set = set(cuts)
    src = swapped(frames(inputs, w, h), swap or {}, len(show))
    buf = {}
    nxt = 0
    shown = ref = None
    lab = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32)
    for k in range(len(show)):
        want = show[k]
        while nxt <= want:
            buf[nxt] = next(src)
            nxt += 1
        for old in [x for x in buf if x < want]:
            del buf[old]
        if new[k]:
            img = buf[want].astype(np.float32)
            L = lab(buf[want])
            if shown is None or k in cut_set:
                shown, ref = img, L
            else:
                m = (np.abs(L - ref).max(2) > gate).astype(np.uint8) * 255
                m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                m = cv2.dilate(m, np.ones((7, 7), np.uint8))
                a = (cv2.GaussianBlur(m, (9, 9), 0).astype(np.float32) / 255.0)[:, :, None]
                shown = shown * (1 - a) + img * a
                ref = ref * (1 - a) + L * a
        yield np.clip(shown, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True, help="an .mp4, or - for raw bgr24 frames on stdout")
    ap.add_argument("--size", default=None, help="WxH; default the first input's")
    ap.add_argument("--ones", type=float, default=9.0)
    ap.add_argument("--gate", type=float, default=8.0)
    ap.add_argument("--crf", type=int, default=14)
    ap.add_argument("--timing", default=None, help="write the exposure sheet here")
    ap.add_argument("--swap", action="append", help="N:F=G or N:F-F2=G, input N's frame(s) F show its frame G")
    a = ap.parse_args()
    w, h = map(int, a.size.split("x")) if a.size else probe(a.inputs[0])
    show, new, step, cuts, d, sweep, swap = plan(a.inputs, a.ones, swaps=a.swap)
    n = len(show)
    drawings = sum(new)
    print(f"{n} frames, {len(cuts)} cuts, {drawings} drawings ({drawings / n * 24:.1f} a second), "
          f"ones on {sum(1 for s in step if s == 1)} frames", file=sys.stderr)
    if a.timing:
        with open(a.timing, "w") as f:
            f.write("frame\ttime\tshows\tnew\ton\tchange\tcut\n")
            cs = set(cuts)
            for k in range(n):
                f.write(f"{k}\t{k / 24:.3f}\t{swap.get(show[k], show[k])}\t{int(new[k])}\t{step[k]}s\t{d[k]:.2f}"
                        f"\t{int(k in cs)}\n")
    if a.out == "-":
        out = sys.stdout.buffer
        for img in render(a.inputs, show, new, cuts, w, h, a.gate, swap):
            out.write(img.tobytes())
        return
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow",
                            "-sws_flags", "bicubic+accurate_rnd+full_chroma_int", "-pix_fmt", "yuv420p", a.out],
                           stdin=subprocess.PIPE)
    for img in render(a.inputs, show, new, cuts, w, h, a.gate, swap):
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    enc.wait()
    print("wrote", a.out, file=sys.stderr)


if __name__ == "__main__":
    main()
