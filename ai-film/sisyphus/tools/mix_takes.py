#!/usr/bin/env python3
"""SISYPHUS's soundtrack from the takes' own sound (Weave / HappyWan), after the
author heard cut v1's locally made sound and asked "why is the sound different!?
And weird!?" (14 Dec).

L1 (fixed; its sound is the take's, unchanged), C1 and L2 are laid end to end on
the picture's clock, joined with 20 ms equal-power crossfades so no cut clicks;
clipped runs are rebuilt by cubic interpolation; the last 0.3 s of L2 fades and
the title is silent. Then the handbook's master: one linear gain to the target
plus the 4x true-peak limiter (tools/mix.py), lowering the target if the limiter
would work over 3 dB more than 0.5 % of the time.

  ~/leonxlnx/earshot/.venv/bin/python tools/mix_takes.py --parts L1.mp4 C1.mp4 L2.mp4 \
      --title-len 2.0 --out out/cut/mix_takes.wav
"""
import argparse
import subprocess
import sys

import numpy as np
import soundfile as sf

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import mix  # noqa: E402

SR = mix.SR
FPS = 24


def audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-f', 'f32le', '-ac', '2',
                          '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def frames(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v',
                          '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', path],
                         capture_output=True, text=True).stdout
    return int(out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--parts', nargs='+', required=True)
    ap.add_argument('--title-len', type=float, default=2.0)
    ap.add_argument('--target', type=float, default=-16.0)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    xf = int(0.02 * SR)
    total = sum(frames(p) for p in a.parts) / FPS + a.title_len
    bus = np.zeros((int(round(total * SR)), 2))
    t = 0
    for k, p in enumerate(a.parts):
        n = frames(p)
        x = audio(p)
        if np.abs(x).max() >= 0.995:
            print(f'{p}: {(np.abs(x) >= 0.995).sum()} clipped samples rebuilt')
            x = mix.declip(x)
        want = int(round(n / FPS * SR))
        x = np.pad(x, ((0, max(0, want - len(x))), (0, 0)))[:want]
        g = np.ones(want)
        if k > 0:
            g[:xf] = np.sin(np.linspace(0, np.pi / 2, xf)) ** 2
        tail = int(0.3 * SR) if k == len(a.parts) - 1 else xf
        g[-tail:] = np.minimum(g[-tail:], np.cos(np.linspace(0, np.pi / 2, tail)) ** 2)
        x = x * g[:, None]
        s = int(round(t / FPS * SR))
        bus[s:s + want] += x[:len(bus) - s]
        print(f'{p}: from {t / FPS:.3f} s, {mix.integrated(x):.1f} LUFS')
        t += n

    target = a.target
    for _ in range(8):
        gain = target - mix.integrated(bus)
        y, g = mix.limiter(bus * mix.lin(gain), mix.MAX_TP - 0.5)
        work = float((g < mix.lin(-3)).mean()) * 100
        if work <= 0.5:
            break
        target -= 1.0
    sf.write(a.out, y.astype(np.float32), SR, subtype='FLOAT')
    print(f'target {target:.1f} LUFS, gain {gain:+.1f} dB, limiter over 3 dB {work:.2f} % of the time, '
          f'integrated {mix.integrated(y):.1f} LUFS')


if __name__ == '__main__':
    main()
