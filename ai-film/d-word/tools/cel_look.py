"""Make a generated 2D take look more like hand-drawn cel animation, for free, here.

The author, 1 December 2026: "try to make T01 more hand drawing like cel... You can remove some frames etc and draw on
it to make it more cel animation".

What it does, in order:
1. Timing on twos. The model draws a new picture on every frame (25 a second), which reads as smooth digital motion.
   The take is re-timed to 24 fps and each drawing is held for two frames (12 drawings a second), restarting the count
   at every cut so no drawing is held across a cut. Picture time is kept, so the sound stays in sync.
2. Clean fills. A light edge-preserving smoothing takes the model's fine painterly noise out of the flat colours and
   keeps every detail and colour. (--flatten meanshift and --quant give much flatter fills, but on T01 they shifted
   small colours off model, Stan's red eyes going brown, and smeared the background detail, so they are off by default.)
3. Ink. The dark linework is found in the original drawing and inked again on top in one dark-brown ink, a touch
   heavier, so lines read as drawn lines rather than soft edges.
4. Line boil. Each new drawing's ink is shifted by a small, smooth random warp (well under a pixel to about one), the
   way hand-traced lines shift between drawings. Held frames share the same drawing, so they do not boil.

Layered mode (--layers SPEC.json), the way cels were shot: per cut one painted background plate that never changes
(the cut's median, inked once, no boil) and each character region as a cel over it on its own timing: twos, threes, or
"adaptive" (threes, twos while moving fast). A new drawing that hardly changes the busiest patch of the region is not
used, so holds are dead still; each drawing is taken from the middle of its hold so mouths keep up with the voice.
Grounding (1 Dec 2026): twos are the hand-drawn default, ones for fast action, threes for slow scenes and limited
animation, mixed within a scene; characters on cels over a single reused painted background; smooth generated
in-betweens erase the holds and snap that make drawn animation read as drawn.

Usage: cel_look.py IN.mp4 OUT.mp4 [--layers SPEC.json] [--stills DIR] (stills writes before/after crops instead).
"""
import argparse
import os
import subprocess
import sys

import cv2
import numpy as np

INK_BGR = np.array([28, 24, 38], np.float32)  # the sheets' dark brown line


def find_cuts(frames, thresh=20.0):
    cuts, prev = [0], None
    for i, f in enumerate(frames):
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (320, 180)).astype(np.float32)
        if prev is not None and np.abs(g - prev).mean() > thresh:
            cuts.append(i)
        prev = g
    return cuts


def palette_for(frames, k=28):
    sample = np.concatenate([cv2.resize(f, (480, 270)).reshape(-1, 3) for f in frames[:: max(1, len(frames) // 6)]])
    lab = cv2.cvtColor(sample.reshape(-1, 1, 3), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32)
    rng = np.random.default_rng(7)
    lab = lab[rng.choice(len(lab), min(len(lab), 60000), replace=False)]
    _, _, centers = cv2.kmeans(lab, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 3,
                               cv2.KMEANS_PP_CENTERS)
    return centers


def ink_mask(img, dark_l=72, contrast=16, min_area=60):
    """The drawn linework only: thin, clearly darker than its surroundings, and long enough to be a line, so the
    painted background's soft shading edges are not inked as broken dashes."""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    L = lab[:, :, 0]
    local = cv2.adaptiveThreshold(L, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY_INV, 11, contrast)
    dark = (L < dark_l).astype(np.uint8) * 255
    m = cv2.bitwise_and(local, dark)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] >= min_area
    m = keep[lbl].astype(np.uint8) * 255
    return m


def boil_field(h, w, rng, amp):
    gx = cv2.resize(rng.standard_normal((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    gy = cv2.resize(rng.standard_normal((h // 64 + 2, w // 64 + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    xx, yy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return xx + gx * amp, yy + gy * amp


def draw(img, centers, rng, quant=0.0, boil=0.8, ink_alpha=0.9, flatten="light"):
    if flatten == "meanshift":  # strong flat fills; loses background detail and shifts small colours (eyes)
        hh, ww = img.shape[:2]
        small = cv2.resize(img, (ww // 2, hh // 2), interpolation=cv2.INTER_AREA)
        small = cv2.pyrMeanShiftFiltering(small, 6, 14)
        flat = cv2.bilateralFilter(cv2.resize(small, (ww, hh), interpolation=cv2.INTER_LINEAR), 7, 20, 5)
    else:  # "light": only takes the model's fine painterly noise out of the fills, keeps every detail and colour
        flat = cv2.bilateralFilter(img, 7, 14, 5)
    h, w = flat.shape[:2]
    if quant > 0:
        lab = cv2.cvtColor(flat, cv2.COLOR_BGR2LAB).astype(np.float32)
        px = lab.reshape(-1, 3)
        idx = np.empty(len(px), np.int32)
        c2 = (centers ** 2).sum(1)
        for s in range(0, len(px), 262144):
            p = px[s:s + 262144]
            idx[s:s + 262144] = (c2[None, :] - 2.0 * p @ centers.T).argmin(1)
        idx = cv2.medianBlur(idx.reshape(h, w).astype(np.uint8), 5).reshape(-1)  # no stray islands of colour
        q = centers[idx].reshape(h, w, 3)
        mixed = lab * (1 - quant) + q * quant
        out = cv2.cvtColor(np.clip(mixed, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    else:
        out = flat.astype(np.float32)
    m = ink_mask(img)
    m = cv2.dilate(m, np.ones((2, 2), np.uint8))
    if boil > 0:
        mx, my = boil_field(h, w, rng, boil)
        m = cv2.remap(m, mx, my, cv2.INTER_LINEAR)
    a = (cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32) / 255.0 * ink_alpha)[:, :, None]
    out = out * (1 - a) + INK_BGR * a
    return np.clip(out, 0, 255).astype(np.uint8)


def clean_and_ink(img, rng, boil, ink_alpha=0.9):
    """One drawing: fills cleaned, lines inked again; boil > 0 shifts this drawing's ink slightly."""
    return draw(img, None, rng, 0.0, boil, ink_alpha)


def render_layers(frames, src_fps, cuts, spec, out_fps, rng, hold_thr=5.0, fast_thr=6.0, diff_thr=14, feather=9):
    """The cel way: per cut, one painted background plate that never changes (the temporal median of the cut, inked
    once, no boil), and each character region as a cel layer over it, re-drawn on its own timing:
    step 2 (twos), 3 (threes), or "adaptive" (threes, but twos while the region moves fast). A new drawing that hardly
    differs from the one on screen is not used, so holds are dead still instead of shimmering."""
    duration = len(frames) / src_fps
    n_out = int(round(duration * out_fps))
    cut_t = [c / src_fps for c in cuts]
    h, w = frames[0].shape[:2]
    plates, plate_lab = {}, {}
    for ci in range(len(cuts) - 1):
        seg = np.stack(frames[cuts[ci]:cuts[ci + 1]])
        plate = np.median(seg, 0).astype(np.uint8)
        plate_lab[ci] = cv2.cvtColor(plate, cv2.COLOR_BGR2LAB).astype(np.float32)
        plates[ci] = clean_and_ink(plate, rng, 0.0)
    cel_cache = {}

    def cel(src, ci):
        if src not in cel_cache:
            if len(cel_cache) > 12:
                cel_cache.pop(next(iter(cel_cache)))
            lab = cv2.cvtColor(frames[src], cv2.COLOR_BGR2LAB).astype(np.float32)
            m = (np.abs(lab - plate_lab[ci]).max(2) > diff_thr).astype(np.uint8) * 255
            m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
            m = cv2.dilate(m, np.ones((7, 7), np.uint8))
            m = cv2.GaussianBlur(m, (feather * 2 + 1, feather * 2 + 1), 0).astype(np.float32) / 255.0
            cel_cache[src] = (clean_and_ink(frames[src], np.random.default_rng(src), 0.8), m[:, :, None])
        return cel_cache[src]

    def region_motion(a, b, x0, x1):
        """(overall, local): the mean change, and the change in the busiest small patch (a mouth, a blink), so a
        talking mouth is never held while the rest of the face is still."""
        xa, xb = int(x0 * w), int(x1 * w)
        da = cv2.resize(frames[a][:, xa:xb], None, fx=0.25, fy=0.25).astype(np.float32)
        db = cv2.resize(frames[b][:, xa:xb], None, fx=0.25, fy=0.25).astype(np.float32)
        d = np.abs(da - db).mean(2)
        blocks = cv2.resize(d, (max(1, d.shape[1] // 8), max(1, d.shape[0] // 8)), interpolation=cv2.INTER_AREA)
        return float(d.mean()), float(blocks.max())

    state = {}  # (cut, region) -> [shown_src, next_change_k]
    log = []
    for k in range(n_out):
        t = k / out_fps
        ci = max(i for i in range(len(cut_t) - 1) if cut_t[i] <= t + 1e-6)
        out = plates[ci].astype(np.float32)
        for ri, r in enumerate(spec[ci]):
            key = (ci, ri)
            look = 2 if r["step"] == 2 else 3  # take each drawing from the middle of the frames it will be held for,
            src_now = min(cuts[ci + 1] - 1, max(cuts[ci], int(round((t + (look - 1) / 2 / out_fps) * src_fps))))  # so
            # a held mouth is never behind the voice
            if key not in state:
                state[key] = [src_now, k]
            shown, due = state[key]
            if k >= due:
                motion, local = region_motion(shown, src_now, r["x0"], r["x1"])
                if local >= hold_thr:
                    shown = src_now  # a new drawing
                step = r["step"]
                if step == "adaptive":
                    step = 2 if motion >= fast_thr else 3
                state[key] = [shown, k + int(step)]
                log.append((k, ri, shown, round(local, 2), step))
            img, m = cel(shown, ci)
            xa, xb = int(r["x0"] * w), int(r["x1"] * w)
            mm = np.zeros((h, w, 1), np.float32)
            mm[:, xa:xb] = m[:, xa:xb]
            out = out * (1 - mm) + img.astype(np.float32) * mm
        yield np.clip(out, 0, 255).astype(np.uint8), ci, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--stills", default=None)
    ap.add_argument("--quant", type=float, default=0.0)
    ap.add_argument("--flatten", default="light", choices=["light", "meanshift"])
    ap.add_argument("--boil", type=float, default=0.8)
    ap.add_argument("--fps", type=float, default=24.0)
    ap.add_argument("--step", type=int, default=2)
    ap.add_argument("--layers", default=None, help="JSON: per cut, a list of regions {x0, x1, step: 2|3|adaptive}")
    a = ap.parse_args()

    cap = cv2.VideoCapture(a.inp)
    src_fps = cap.get(cv2.CAP_PROP_FPS)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    cuts = find_cuts(frames) + [len(frames)]
    print("source", len(frames), "frames at", src_fps, "cuts at", cuts[:-1], file=sys.stderr)
    palettes = [palette_for(frames[cuts[i]:cuts[i + 1]]) for i in range(len(cuts) - 1)]
    rng = np.random.default_rng(11)

    if a.stills:
        os.makedirs(a.stills, exist_ok=True)
        for ci in range(len(cuts) - 1):
            mid = (cuts[ci] + cuts[ci + 1]) // 2
            after = draw(frames[mid], palettes[ci], rng, a.quant, a.boil, flatten=a.flatten)
            cv2.imwrite(os.path.join(a.stills, f"cut{ci + 1}_before.png"), frames[mid])
            cv2.imwrite(os.path.join(a.stills, f"cut{ci + 1}_after.png"), after)
        return

    duration = len(frames) / src_fps
    n_out = int(round(duration * a.fps))
    if a.layers:
        import json
        spec = json.loads(open(a.layers).read() if os.path.exists(a.layers) else a.layers)
        tmp = a.out + ".video.mp4"
        h, w = frames[0].shape[:2]
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                                "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                                "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        log = []
        for img, ci, log in render_layers(frames, src_fps, cuts, spec, a.fps, rng):
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        enc.wait()
        with open(a.out + ".timing.txt", "w") as f:
            for row in log:
                f.write("frame %d region %d drawing %d local-change %.2f step %s\n" % row)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.inp, "-map", "0:v", "-map", "1:a", "-c:v",
                        "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", a.out], check=True)
        os.remove(tmp)
        print("wrote", a.out, file=sys.stderr)
        return
    cut_times = [c / src_fps for c in cuts]
    tmp = a.out + ".video.mp4"
    h, w = frames[0].shape[:2]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}",
                            "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
                            "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    cache = {}
    for k in range(n_out):
        t = k / a.fps
        ci = max(i for i in range(len(cut_times) - 1) if cut_times[i] <= t + 1e-6)
        k0 = int(np.ceil(cut_times[ci] * a.fps - 1e-6))  # first output frame of this cut
        kd = k0 + ((k - k0) // a.step) * a.step  # the drawing this frame holds
        src = min(len(frames) - 1, max(cuts[ci], int(round(kd / a.fps * src_fps))))
        if src not in cache:
            cache.clear()
            cache[src] = draw(frames[src], palettes[ci], rng, a.quant, a.boil, flatten=a.flatten)
        enc.stdin.write(cache[src].tobytes())
    enc.stdin.close()
    enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", a.inp, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", a.out], check=True)
    os.remove(tmp)
    print("wrote", a.out, n_out, "frames at", a.fps, file=sys.stderr)


if __name__ == "__main__":
    main()
