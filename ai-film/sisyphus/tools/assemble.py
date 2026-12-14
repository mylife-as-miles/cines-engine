#!/usr/bin/env python3
"""Assemble SISYPHUS's picture: L1 (fixed) -> C1 -> L2 -> title, 1920x1080, 24 fps.

The live-to-cel join (the treatment's T1, planned as the bridge TB1) is made
here for free as a registered match cut on the eye. L1 ends on the 100 mm
push-in to his eye; over its last 36 frames that push carries on digitally,
eased, about a fixed point, until the live iris (measured on L1's last frame
at 831, 427, on a gamma-lifted crop) sits exactly where C1's drawn iris
opens (958, 552) at its size (2.8 times larger). Then a straight cut: the same eye, now drawn. No dissolve.

C1 is used as it came: its ink section measured clean already (paper 250, no
colour, no grey wash), so the ink pass is not applied.

The 0:59 join, ink to live, stays a hard cut on the impact, as the bible has it.

L2 came back about a stop brighter than L1 (median grey 70-84 against 35-55)
with a lighter, pinker stone, so it is graded toward L1's low-key look: a
gamma of 1.25 on each channel (midtones down, highlights kept) and colour at
0.88 around the grey. Nothing else is graded.

  python3 tools/assemble.py --l1 out/fix/L1_t1_fix.mp4 --c1 out/intake/take_0543.mp4 \
      [--l2 L2.mp4] --title out/title/S14_title.mp4 --out out/cut/picture.mp4

Writes a picture-only file (crf 14) and prints the start of each part in
seconds, for the mix.
"""
import argparse
import subprocess

import numpy as np
from PIL import Image

W, H, FPS = 1920, 1080, 24
LIVE_IRIS = np.array([831.0, 427.0])
CEL_IRIS = np.array([958.0, 552.0])
K = 2.8          # cel iris diameter / live iris diameter (about 215 / 77 px)
PUSH_FRAMES = 36


def smootherstep(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (u * 6 - 15) + 10)


def frames(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', path, '-vf', f'scale={W}:{H},fps={FPS}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.stdout.close()
    p.wait()


def count(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v',
                          '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout
    return int(out.strip())


def push(frame, k):
    """Zoom by K**k about the fixed point of x' = CEL_IRIS + K (x - LIVE_IRIS)."""
    if k <= 0:
        return frame
    s = K ** k
    fixed = (CEL_IRIS - K * LIVE_IRIS) / (1 - K)
    a = 1.0 / s
    c = fixed[0] - fixed[0] / s
    f = fixed[1] - fixed[1] / s
    im = Image.fromarray(frame).transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f),
                                          resample=Image.BICUBIC)
    return np.asarray(im)


L2_GAMMA, L2_SAT = 1.25, 0.88
_LUT = (255.0 * (np.arange(256) / 255.0) ** L2_GAMMA).astype(np.float32)


def grade_l2(frame):
    x = _LUT[frame]
    g = x.mean(2, keepdims=True)
    y = g + (x - g) * L2_SAT
    return np.clip(y + 0.5, 0, 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--l1', required=True)
    ap.add_argument('--c1', required=True)
    ap.add_argument('--l2')
    ap.add_argument('--title', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                            '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', a.out],
                           stdin=subprocess.PIPE)
    n_l1 = count(a.l1)
    starts, t = {}, 0
    parts = [('L1', a.l1), ('C1', a.c1)] + ([('L2', a.l2)] if a.l2 else []) + [('title', a.title)]
    for name, path in parts:
        starts[name] = t
        for i, fr in enumerate(frames(path)):
            if name == 'L1' and i >= n_l1 - PUSH_FRAMES:
                u = (i - (n_l1 - PUSH_FRAMES)) / (PUSH_FRAMES - 1)
                fr = push(fr, smootherstep(u))
            if name == 'L2':
                fr = grade_l2(fr)
            enc.stdin.write(np.ascontiguousarray(fr).tobytes())
            t += 1
    enc.stdin.close()
    enc.wait()
    for name, f0 in starts.items():
        print(f'{name} starts at frame {f0} = {f0 / FPS:.3f} s')
    print(f'total {t} frames = {t / FPS:.3f} s')


if __name__ == '__main__':
    main()
