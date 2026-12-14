#!/usr/bin/env python3
"""Pencil line shading on the stone in C1's ink section (the author: "add line shading like pencil drawings").

Runs on the output of tools/c1_2d.py (strict twos, pure ink from frame 250). The take's stone is almost pure
white and hatching the frame's own grey tone only furred every anti-aliased outline, so the shading is drawn
from the stone's form instead:

1. Track: the stone's circle is found on every new drawing (cv2.HoughCircles at half size), the candidate
   nearest the track is kept, gaps are interpolated, and the track is smoothed (median of 5, mean of 3).
2. Shade: the stone is lit as a sphere from the upper left, the brighter sky behind him in the bible
   (he faces right, his face in gentle shade), so the shadow crescent falls on the lower right, away from
   the man pushing from the left.
3. Pencil: straight hatching (about 40 degrees, 7 px apart) where the shade passes ~0.45, a cross-hatch
   (about -50 degrees, 8 px) where it passes ~0.72; ~1.1 px strokes, anti-aliased, with a hand wobble and
   breaks anchored to the stone (they travel with it), plus a fine wobble re-seeded per drawing
   (seed 1974 + drawing) so it boils very slightly, as redrawn pencil does. Graphite: 0.7 toward the ink.
4. Composite by darkening only, inside the circle (r - 3), never where the man's lines are (ink inside the
   circle, grown and closed, is kept clear), faded in over the drain (234 -> 250, as c1_2d.py).

Odd frames repeat the even frame exactly, so the twos survive. Frames before --ramp pass through.

  python3 tools/c1_hatch.py out/cel/C1_2d.mp4 out/cel/C1_2d_hatch.mp4
"""
import argparse, json, subprocess
import numpy as np
import cv2

INK = 17.0
L = np.array([-0.55, -0.6, 0.58]); L = L / np.linalg.norm(L)
PAD = 700


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_streams", "-of", "json", p],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    return j["width"], j["height"], j["r_frame_rate"]


def smooth_noise(rng, h, w, scale, amp):
    n = rng.standard_normal((h // scale + 3, w // scale + 3)).astype(np.float32)
    return cv2.resize(n, (w + scale * 3, h + scale * 3), interpolation=cv2.INTER_CUBIC)[:h, :w] * amp


def track(inp, ramp, n_frames_hint=None):
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", inp, "-vf", "scale=960:540", "-f", "rawvideo",
                            "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    cands, n = {}, 0
    while True:
        buf = dec.stdout.read(960 * 540)
        if len(buf) < 960 * 540:
            break
        if n >= ramp and n % 2 == 0:
            g = np.frombuffer(buf, np.uint8).reshape(540, 960)
            sm = cv2.GaussianBlur(g, (0, 0), 2)
            c = cv2.HoughCircles(sm, cv2.HOUGH_GRADIENT, dp=1.5, minDist=200, param1=80, param2=40,
                                 minRadius=60, maxRadius=260)
            cands[n] = [] if c is None else (c[0][:6] * 2).tolist()
        n += 1
    dec.wait()
    keys = sorted(cands)
    # start from the frame where the stone is surest (pure ink, first candidate), track both ways
    start = 320 if 320 in cands and cands[320] else next(k for k in keys if cands[k])
    pts = {start: cands[start][0]}
    help_frames = []

    def walk(order):
        prev = pts[start]
        for k in order:
            best, bd = None, 1e9
            for c in cands[k]:
                d = np.hypot(c[0] - prev[0], c[1] - prev[1]) + abs(c[2] - prev[2])
                if d < bd:
                    best, bd = c, d
            if best is not None and bd < 110:
                pts[k] = best; prev = best
            else:
                help_frames.append(k)

    i0 = keys.index(start)
    walk(keys[i0 + 1:]); walk(keys[:i0][::-1])
    have = sorted(pts)
    arr = np.array([pts[k] for k in have], float)
    full = np.stack([np.interp(keys, have, arr[:, j]) for j in range(3)], axis=1)
    # median of 5 then mean of 3
    med = np.stack([np.median(full[max(0, i - 2):i + 3], axis=0) for i in range(len(full))])
    sm = np.stack([med[max(0, i - 1):i + 2].mean(axis=0) for i in range(len(med))])
    return {k: sm[i] for i, k in enumerate(keys)}, sorted(help_frames), full


def hatch_mask(cx, cy, r, d_idx, x0, y0, w, h, fixed, gray):
    yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32)
    dx, dy = (xx - cx) / r, (yy - cy) / r
    rr = dx * dx + dy * dy
    nz = np.sqrt(np.clip(1 - rr, 0, 1))
    ndl = dx * L[0] + dy * L[1] + nz * L[2]
    shade = 1 - np.maximum(0, ndl)
    # stone-anchored noise (travels with the stone)
    ox, oy = int(round(x0 - cx)) + PAD, int(round(y0 - cy)) + PAD
    wob_a = fixed[0][oy:oy + h, ox:ox + w]
    brk_a = fixed[1][oy:oy + h, ox:ox + w]
    wob_b = fixed[2][oy:oy + h, ox:ox + w]
    brk_b = fixed[3][oy:oy + h, ox:ox + w]
    rng = np.random.default_rng(1974 + d_idx)
    boil = smooth_noise(rng, h, w, 60, 0.5) + smooth_noise(rng, h, w, 12, 0.3)

    def layer(angle, sp, wob, brk):
        a = np.deg2rad(angle)
        u = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a) + wob + boil
        v = -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)      # along the stroke
        k = np.round(u / sp)                                    # which stroke
        d = np.abs(u - sp * k)
        line = np.clip(0.55 + 0.5 - d, 0, 1)          # ~1.1 px stroke, 1 px anti-aliased edge
        # pencil breaks: dashes along each stroke, each stroke its own phase (anchored to the stone)
        dash = np.sin(v / 23.0 + 7.31 * k) + 0.5 * np.sin(v / 9.1 + 3.17 * k) + 0.25 * brk
        return line * np.clip((dash + 0.95) * 2.5, 0, 1)

    fa = np.clip((shade - 0.45) / 0.15, 0, 1)
    fb = np.clip((shade - 0.72) / 0.13, 0, 1)
    pencil = np.maximum(layer(40, 7.0, wob_a, brk_a) * fa, layer(-50, 8.0, wob_b, brk_b) * fb)
    inside = np.clip((r - 3) - np.sqrt(rr) * r, 0, 1.5) / 1.5
    # keep clear of the man (and the stone's own drawn marks): ink inside the circle, grown and closed
    ink = (gray < 140).astype(np.uint8)
    inner = (ink * (np.sqrt(rr) * r < r - 22)).astype(np.uint8)
    # only large ink shapes are the man; the stone's own small rim dashes and crater marks are hatched over
    nlab, lab, stats, _ = cv2.connectedComponentsWithStats(inner, connectivity=8)
    big = np.zeros(nlab, np.uint8)
    big[1:] = (stats[1:, cv2.CC_STAT_AREA] >= 600)
    man = big[lab]
    man = cv2.dilate(man, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    man = cv2.morphologyEx(man, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    clear = 1 - cv2.GaussianBlur(man.astype(np.float32), (0, 0), 4)
    return pencil * inside * np.clip(clear, 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--ramp", type=int, default=234)
    ap.add_argument("--ink", type=int, default=250)
    ap.add_argument("--strength", type=float, default=0.7)
    a = ap.parse_args()
    w, h, rate = probe(a.inp)
    trk, helped, raw = track(a.inp, a.ramp)
    ks = sorted(trk)
    print(f"track: {len(ks)} drawings {ks[0]}-{ks[-1]}; interpolated (no candidate near track): {helped or 'none'}")
    for k in ks[::12]:
        print(f"  frame {k}: cx {trk[k][0]:.0f} cy {trk[k][1]:.0f} r {trk[k][2]:.0f}")
    frng = np.random.default_rng(1974)
    S = 2 * PAD
    fixed = [smooth_noise(frng, S, S, 90, 1.5) + smooth_noise(frng, S, S, 12, 0.3),
             smooth_noise(frng, S, S, 40, 1.0),
             smooth_noise(frng, S, S, 90, 1.5) + smooth_noise(frng, S, S, 12, 0.3),
             smooth_noise(frng, S, S, 40, 1.0)]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                            "-r", rate, "-i", "-", "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:a", "copy",
                            "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv444p", a.out],
                           stdin=subprocess.PIPE)
    n, shown = 0, None
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        if n < a.ramp:
            shown = buf
        elif n % 2 == 0:
            f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).copy()
            cx, cy, r = trk[n]
            x0, y0 = max(0, int(cx - r - 4)), max(0, int(cy - r - 4))
            x1, y1 = min(w, int(cx + r + 5)), min(h, int(cy + r + 5))
            if x1 > x0 and y1 > y0:
                k = min(1.0, (n - a.ramp) / max(1, a.ink - a.ramp)); k = k * k * (3 - 2 * k)
                crop = f[y0:y1, x0:x1].astype(np.float32)
                gray = cv2.cvtColor(f[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY)
                p = hatch_mask(cx, cy, r, n // 2, x0, y0, x1 - x0, y1 - y0, fixed, gray) * a.strength * k
                hatched = crop - (crop - INK) * p[..., None]
                f[y0:y1, x0:x1] = np.round(np.minimum(crop, hatched)).clip(0, 255).astype(np.uint8)
            shown = f.tobytes()
        enc.stdin.write(shown)
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"{n} frames written to {a.out}")


if __name__ == "__main__":
    main()
