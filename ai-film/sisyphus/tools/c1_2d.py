#!/usr/bin/env python3
"""C1 made to read as hand-drawn 2D, not a rendered 3D move (the author's note on cut v2).

The D-Word answer, simplified for one take with no cuts:

1. Strict twos: every drawing is held exactly two frames (frame n shows source frame n - n % 2), so the
   take moves at 12 drawings a second inside 24 fps, as cel animation does. The smooth in-between
   motion of a video model is what reads as 3D.
2. Colour cel (frames before --drain): flat fills by a bilateral filter (7, 14, 5, as d-word/tools/cel_look.py),
   run on each new drawing only, so a held drawing is the same picture twice and nothing boils.
   The d-word --full pass is not used: its still-area hold mixed old and new pixels and mottled the
   flat sky and the paper.
3. Ink (frames from --ink): pure black #111111 on white #FFFFFF by the soft threshold of tools/ink_pass.py,
   which takes out the grey shading on the stone (the rendered-sphere look). Between --ramp and --ink
   the threshold is blended in, so the drain does not pop.

  python3 tools/c1_2d.py IN.mp4 OUT.mp4 [--drain 180] [--ramp 234] [--ink 250] [--level 150] [--soft 40]

Length and sound are unchanged (the sound is copied), so the cut's mix stays in sync.
Output is yuv444p, crf 12, for assemble.py to conform once.
"""
import argparse, json, subprocess
import numpy as np
import cv2

INK, PAPER = 17.0, 255.0


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_streams", "-of", "json", p],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    return j["width"], j["height"], j["r_frame_rate"]


def ink(rgb, level, soft):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    t = np.clip((g - (level - soft / 2)) / soft, 0, 1)
    t = t * t * (3 - 2 * t)
    bw = INK + (PAPER - INK) * t
    return np.repeat(bw[..., None], 3, axis=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--drain", type=int, default=180, help="first frame of the colour drain (fills stop)")
    ap.add_argument("--ramp", type=int, default=234, help="first frame where the ink threshold starts to blend in")
    ap.add_argument("--ink", type=int, default=250, help="first frame of pure ink")
    ap.add_argument("--level", type=float, default=150.0)
    ap.add_argument("--soft", type=float, default=40.0)
    a = ap.parse_args()
    w, h, rate = probe(a.inp)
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
        if n % 2 == 0:  # a new drawing; odd frames hold it
            rgb = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            if n < a.drain:
                out = cv2.bilateralFilter(rgb, 7, 14, 5)
            elif n < a.ramp:
                out = rgb
            else:
                k = min(1.0, (n - a.ramp) / max(1, a.ink - a.ramp))
                k = k * k * (3 - 2 * k)
                out = np.round(rgb.astype(np.float32) * (1 - k) + ink(rgb, a.level, a.soft) * k).astype(np.uint8)
            shown = np.ascontiguousarray(out)
        enc.stdin.write(shown.tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"{n} frames, twos throughout; fills < {a.drain}, ink from {a.ink} (blend from {a.ramp})")


if __name__ == "__main__":
    main()
