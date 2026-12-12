#!/usr/bin/env python3
"""The free pass on every ink take (shots 06-08; design/BIBLE.md section 5).

1. Black and white only: each frame to grey, then paper pushed to pure white (#FFFFFF) and ink to the film's
   black (#111111) by a soft threshold (a smoothstep of width --soft around --level), so a model's grey wash or
   colour drift cannot survive while stroke edges stay anti-aliased.
2. Hold and burst (optional, --cadence): the bible's "hold poses under load, then release in short bursts".
   Motion per frame is the mean grey change at 320x180; where it is below --lo the drawing on screen is held
   (a new drawing only every --hold frames), between --lo and --hi on twos, above --hi on ones. The take's length
   and sound are unchanged: held frames repeat the drawing on screen, they are not inserted.

  python3 tools/ink_pass.py IN.mp4 OUT.mp4 [--level 150] [--soft 40] [--cadence --lo 1.2 --hi 4.0 --hold 4]

The output is yuv444p, crf 12, for the assembly to conform once (ai-film-d-word.md: re-encodes must not drift).
"""
import argparse, json, subprocess
import numpy as np

INK, PAPER = 17.0, 255.0


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_streams", "-of", "json", p],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    n, d = map(int, j["r_frame_rate"].split("/"))
    return j["width"], j["height"], f"{n}/{d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--level", type=float, default=150.0, help="grey level that splits ink from paper")
    ap.add_argument("--soft", type=float, default=40.0, help="width of the soft edge, in grey levels")
    ap.add_argument("--cadence", action="store_true")
    ap.add_argument("--lo", type=float, default=1.2)
    ap.add_argument("--hi", type=float, default=4.0)
    ap.add_argument("--hold", type=int, default=4)
    a = ap.parse_args()
    w, h, rate = probe(a.inp)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.inp, "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}",
                            "-r", rate, "-i", "-", "-i", a.inp, "-map", "0:v", "-map", "1:a?", "-c:a", "copy",
                            "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv444p", a.out],
                           stdin=subprocess.PIPE)
    lo_edge, hi_edge = a.level - a.soft / 2, a.level + a.soft / 2
    shown, since, prev_small = None, 0, None
    steps = {"hold": 0, "twos": 0, "ones": 0}
    while True:
        buf = dec.stdout.read(w * h)
        if len(buf) < w * h:
            break
        g = np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
        t = np.clip((g - lo_edge) / (hi_edge - lo_edge), 0, 1)
        t = t * t * (3 - 2 * t)
        bw = INK + (PAPER - INK) * t
        if a.cadence:
            small = bw[::6, ::6]
            motion = 0.0 if prev_small is None else float(np.abs(small - prev_small).mean())
            prev_small = small
            step = a.hold if motion < a.lo else (2 if motion < a.hi else 1)
            steps["hold" if step == a.hold else "twos" if step == 2 else "ones"] += 1
            if shown is None or since >= step:
                shown, since = bw, 0
            since += 1
            frame = shown
        else:
            frame = bw
        enc.stdin.write(np.round(frame).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    if a.cadence:
        print("frames by cadence:", steps)


if __name__ == "__main__":
    main()
