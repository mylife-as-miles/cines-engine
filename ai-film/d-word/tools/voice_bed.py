"""Take an old line out of a take's sound, keeping the take's background, ready for the new line to be laid in.

Uses the split from tools/separate_dialogue.py (out/voice/K0N_voice.wav + K0N_bg.wav == the take's sound at 48 kHz)
and the line spans of edit/voice/lines.json. For a line spoken over start-end:

    bed = voice * (1 - w) + bg + fill * w

w is 1 over start-end with 30 ms raised-cosine ramps just outside each edge, so outside the line nothing changes
(sample for sample the take's own sound) and inside it only the voice stem goes. `fill` puts back the dialogue's own
room tone, which the separation leaves in the VOICE stem (the hiss and air that come with the CapCut voices between
their words): it is grains of the voice stem from the nearest unpitched stretch next to the line (see the `fill` column
in audio/voices/separation_check.json), laid end to end with sine crossfades. Without it the window is 9-22 dB quieter
than the take around it once the old words are gone (K11's lines), which shows in the new line's pauses.

The new line is then added on top of the bed at the line's start (fitted to start-end). Several lines in one take:
call remove() for each, in turn, on the same bed.

Usage: voice_bed.py K11 L50[,L51...] OUT.wav [--no-fill]   (writes the whole take's sound with those lines taken out)
"""
import argparse
import json
import os
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000


def load(take, d=os.path.join(ROOT, "out/voice")):
    v, sr = sf.read(os.path.join(d, f"{take}_voice.wav"), dtype="float64")
    b, _ = sf.read(os.path.join(d, f"{take}_bg.wav"), dtype="float64")
    assert sr == SR
    return v, b


def lines_of(take):
    tk = take.split("_")[0]
    return [ln for ln in json.load(open(os.path.join(ROOT, "edit/voice/lines.json"))) if ln["take"] == tk]


def ramp_window(n, s0, s1, r=0.03):
    t = np.arange(n) / SR
    w = np.zeros(n)
    w[(t >= s0) & (t <= s1)] = 1
    a = (t > s0 - r) & (t < s0)
    w[a] = 0.5 - 0.5 * np.cos(np.pi * (t[a] - (s0 - r)) / r)
    c = (t > s1) & (t < s1 + r)
    w[c] = 0.5 + 0.5 * np.cos(np.pi * (t[c] - s1) / r)
    return w


def pitched(x, floor_db=-50.0):
    """True if any 40 ms frame (10 ms hop) of x is pitched 70-450 Hz and louder than floor_db."""
    from scipy.signal import butter, sosfiltfilt
    m = sosfiltfilt(butter(4, [70, 1000], btype="band", fs=SR, output="sos"), x.mean(axis=1))
    n, hop, lo, hi = int(0.04 * SR), int(0.01 * SR), int(SR / 450), int(SR / 70)
    for i in range(0, len(m) - n, hop):
        f = m[i:i + n] - m[i:i + n].mean()
        e = np.mean(f ** 2)
        if 10 * np.log10(e + 1e-20) < floor_db:
            continue
        ac = np.correlate(f, f, "full")[n - 1:]
        if ac[0] > 0 and (ac[lo:hi] / ac[0]).max() > 0.5:
            return True
    return False


def fill_span(v, lines, s0, s1, reach=6.0, length=0.2):
    """The nearest `length` s of the voice stem outside every line (padded 0.1 s), within `reach` s, with no pitched
    frame over -50 dBFS and below -35 dBFS: the dialogue's room tone between words."""
    free = np.ones(len(v), bool)
    for ln in lines:
        free[max(0, int((ln["start"] - 0.1) * SR)):int((ln["end"] + 0.1) * SR)] = False
    n, step = int(length * SR), int(0.025 * SR)
    cands = []
    for i in range(max(0, int((s0 - reach) * SR)), min(len(v) - n, int((s1 + reach) * SR)), step):
        if free[i:i + n].all():
            c = (i + n / 2) / SR
            cands.append((s0 - c if c < s0 else c - s1, i))
    for _, i in sorted(cands):
        seg = v[i:i + n]
        if 10 * np.log10(np.mean(seg ** 2) + 1e-20) > -35 or pitched(seg):
            continue
        return i / SR, (i + n) / SR
    return None


def room_fill(src, n, seed=0, grain=0.1):
    """n samples of src's texture: grains of `grain` s from random places in src, sine windows at 50 % overlap
    (power kept for noise-like sound)."""
    rng = np.random.default_rng(seed)
    g = min(int(grain * SR), len(src)) // 2 * 2
    h = g // 2
    win = np.sin(np.pi * (np.arange(g) + 0.5) / g)[:, None]
    out = np.zeros((n + g, src.shape[1]))
    for k in range(0, n + h, h):
        j = rng.integers(0, len(src) - g + 1)
        out[k:k + g] += src[j:j + g] * win
    return out[h:h + n]


def remove(bed_voice, bg, s0, s1, fill_src=None, seed=0):
    """Returns (voice part kept, bed) with the line s0-s1 taken out of the voice stem and, if fill_src is given,
    the room tone laid in under the window."""
    w = ramp_window(len(bg), s0, s1)[:, None]
    kept = bed_voice * (1 - w)
    fill = 0
    if fill_src is not None:
        fill = room_fill(fill_src, len(bg), seed=seed) * w
    return kept, kept + bg + fill


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("take")
    ap.add_argument("ids")
    ap.add_argument("out")
    ap.add_argument("--no-fill", action="store_true")
    a = ap.parse_args()
    v, b = load(a.take)
    lines = lines_of(a.take)
    keep_v = v.copy()
    fills = np.zeros_like(v)
    for k, lid in enumerate(a.ids.split(",")):
        ln = next(x for x in lines if x["id"] == lid)
        s0, s1 = ln["start"], ln["end"]
        w = ramp_window(len(b), s0, s1)[:, None]
        keep_v = keep_v * (1 - w)
        span = None if a.no_fill else fill_span(v, lines, s0, s1)
        if span is not None:
            src = v[int(span[0] * SR):int(span[1] * SR)]
            fills = fills * (1 - w) + room_fill(src, len(b), seed=k) * w
        print(f"{lid} {s0:.2f}-{s1:.2f}: old line out" + (f", room tone from the voice stem at {span[0]:.2f}-"
                                                           f"{span[1]:.2f} s" if span else ", no fill"))
    sf.write(a.out, (keep_v + b + fills).astype(np.float32), SR, subtype="FLOAT")


if __name__ == "__main__":
    sys.exit(main())
