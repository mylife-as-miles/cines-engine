"""Make a voice sound as if it comes over the building's PA, for free: only inside the given time spans.

The author, 2 December 2026, on take 3's Announcer: "Make the announcer voice seem like it's from a broadcast".

Inside each span the take's sound (there, the Announcer's line) goes through what a ceiling PA does to a voice:
- a small horn speaker: the lows below about 380 Hz and the highs above about 3.6 kHz gone, a lift in the upper mids;
- a little speaker drive (soft clipping);
- the same line arriving again from the speakers further down the floor: echoes at 95, 190 and 310 ms, each quieter
  and duller, alternating left and right;
- the big floor's reverb (about 1.4 s), whose tail carries on after the line ends, under what follows.
The span is matched to the take's own loudness and crossfaded in and out (60 ms). Picture copied untouched.

Usage: pa_voice.py IN.mp4 OUT.mp4 T0-T1[,T0-T1...]
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000


def band(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def low(x, hi, order=2):
    return sosfilt(butter(order, hi, btype="low", fs=SR, output="sos"), x)


def reverb_ir(rt60=1.4, seed=7):
    rng = np.random.default_rng(seed)
    n = int(rt60 * 1.2 * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-6.9 * t / rt60)[:, None]
    ir[: int(0.02 * SR)] = 0  # a short gap before the room answers
    for c in range(2):
        ir[:, c] = band(ir[:, c], 300, 3000, 2)
    return ir / np.sqrt((ir ** 2).sum(0))[None, :]


def pa(voice):
    """voice: mono. Returns stereo, longer than the input by the echo and reverb tail."""
    x = band(voice, 380, 3600)
    x = x + 0.35 * band(voice, 1300, 2600, 2)  # the horn's nasal upper-mid lift
    peak = np.abs(x).max() + 1e-9
    k = 2.2
    x = np.tanh(k * x / peak) / np.tanh(k) * peak  # speaker drive
    tail = int(1.8 * SR)
    out = np.zeros((len(x) + tail, 2))
    out[: len(x), 0] += x
    out[: len(x), 1] += x
    for i, (ms, db, cutoff) in enumerate(((95, -8, 3000), (190, -14, 2400), (310, -20, 1800))):
        d = int(ms / 1000 * SR)
        e = low(x, cutoff) * 10 ** (db / 20)
        out[d:d + len(x), i % 2] += e          # alternating sides: speakers down the floor
        out[d:d + len(x), 1 - i % 2] += 0.5 * e
    ir = reverb_ir()
    for c in range(2):
        out[:, c] += 10 ** (-11 / 20) * fftconvolve(out[: len(x) + tail, c], ir[:, c])[: len(x) + tail]
    return out


def main():
    inp, outp, spans = sys.argv[1], sys.argv[2], sys.argv[3]
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "in.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-vn", "-ac", "2", "-ar", str(SR), wav], check=True)
    a, _ = sf.read(wav, always_2d=True)
    out = a.copy()
    fade = int(0.06 * SR)
    for span in spans.split(","):
        t0, t1 = (float(v) for v in span.split("-"))
        s0, s1 = int(t0 * SR), min(len(a), int(t1 * SR))
        dry = a[s0:s1]
        wet = pa(dry.mean(1))
        rms_dry = np.sqrt((dry ** 2).mean())
        rms_wet = np.sqrt((wet[: s1 - s0] ** 2).mean())
        wet *= rms_dry / (rms_wet + 1e-9)
        env = np.ones(s1 - s0)
        env[:fade] = np.linspace(0, 1, fade)
        env[-fade:] = np.linspace(1, 0, fade)
        out[s0:s1] = dry * (1 - env)[:, None] + wet[: s1 - s0] * env[:, None]
        tail = wet[s1 - s0:]
        n = min(len(tail), len(out) - s1)
        if n > 0:  # the echoes and the room carry on after the line, under what follows
            tail = tail[:n] * np.linspace(1, 0, n)[:, None] ** 0.5
            out[s1:s1 + n] += tail
        print(f"PA on {t0:.2f}-{t1:.2f} s (tail {n / SR:.2f} s)")
    peak = np.abs(out).max()
    if peak > 0.89:
        out *= 0.89 / peak
    wav2 = os.path.join(tmp, "out.wav")
    sf.write(wav2, out, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-i", wav2, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", outp], check=True)  # no -shortest: it cut the copied picture short
    print("wrote", outp)


if __name__ == "__main__":
    main()
