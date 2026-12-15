#!/usr/bin/env python3
"""Rebuild each take's sound from its Demucs stems (tools/separate_takes.sh) into out/takes_audio/<TAKE>.wav, 48 kHz stereo,
the same length as the take, ready for tools/assemble.py.

Per take:
  * notch the steady whines Kling left in the room (KW1 393/221/194 Hz, KW2 444 Hz, AE1 7,666 Hz);
  * stationary noise reduction on the room stem (keeps transients: ticks, clicks, steps), lighter on the voices;
  * Korvenia only: the gramophone's lines are moved off the old woman's moving lips into frames where her mouth is closed,
    and each recording is given its age (young, middle, old: narrower and narrower band);
  * the hums are nudged in tune with the film's answer note G: the old man's recorded hum to A2, her hum to G3 (196 Hz),
    Sisyphus's last hum in KW2 to G2 (98 Hz);
  * a little of each place's room (synthetic impulse responses): Korvenia's small room, Solforiz's theatre,
    Aethelgard's stone hall, the KWIND-15 tower. The takes came back dry.
Free and local. Run with a Python that has librosa, scipy, soundfile and noisereduce:
    /root/leonxlnx/earshot/.venv/bin/python tools/clean_takes.py"""
import os, numpy as np, soundfile as sf, librosa, noisereduce as nr
from scipy.signal import iirnotch, filtfilt, butter, sosfiltfilt, fftconvolve, resample_poly
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(HERE, *a)
SR = 44100; OUT = P('out/takes_audio'); os.makedirs(OUT, exist_ok=True)
STEM = {'KW1': 'KW1_1080', 'KW2': 'KW2', 'KO1': 'KO1', 'SO1': 'SO1', 'AE1': 'AE1'}
NOTCH = {'KW1': [393, 221, 194], 'KW2': [444], 'AE1': [7666]}
# place: (RT60 s, low-pass Hz, wet dB)
ROOM = {'KO1': (0.5, 5000, -17), 'SO1': (1.2, 6000, -16), 'AE1': (2.2, 4500, -15), 'KW1': (1.6, 5000, -17), 'KW2': (1.6, 5000, -17)}
# Korvenia: recordings moved (source start, source end, new start), in take seconds, and the age each is played at
KO_MOVES = [(6.40, 7.20, 5.62, 'middle'), (8.05, 9.10, 6.32, 'middle'), (10.40, 10.95, 11.00, 'old'), (13.85, 14.90, 11.75, 'old')]
KO_STAY = [(1.70, 3.45, 'young'), (4.40, 5.15, 'young'), (18.55, 20.45, 'old')]
AGE = {'young': (180, 5000), 'middle': (250, 4000), 'old': (300, 3200)}
# hum nudges: (take, start, end, semitones)
HUMS = [('KO1', 18.55, 19.60, 12 * np.log2(110 / 105)), ('KO1', 21.55, 23.05, 12 * np.log2(196 / 192)),
        ('KW2', 13.90, 17.10, 12 * np.log2(98 / 95))]

def fade(n, sr=SR, ms=25):
    k = min(n // 2, int(sr * ms / 1000)); w = np.ones(n); r = np.linspace(0, 1, k)
    w[:k] = r; w[n - k:] = r[::-1]; return w[:, None]

def band(x, lo, hi):
    return sosfiltfilt(butter(2, [lo, hi], btype='band', fs=SR, output='sos'), x, axis=0)

def notch(x, freqs):
    for f in freqs:
        b, a = iirnotch(f, 30, SR); x = filtfilt(b, a, x, axis=0)
    return x

def denoise(x, prop):
    return np.stack([nr.reduce_noise(y=x[:, c], sr=SR, stationary=True, prop_decrease=prop, n_fft=2048) for c in range(x.shape[1])], 1)

def ir(rt60, lp, seed):
    rng = np.random.default_rng(seed); n = int(SR * rt60 * 1.2); t = np.arange(n) / SR
    out = []
    for c in range(2):
        h = rng.standard_normal(n) * np.exp(-6.91 * t / rt60)
        h[:int(0.012 * SR)] = 0                                   # pre-delay
        for d, g in [(0.007, .5), (0.013, .35), (0.021, .25)]:   # a few early reflections
            h[int((d + 0.002 * c) * SR)] += g * np.sqrt(np.sum(h ** 2)) * 0.02
        out.append(h)
    h = np.stack(out, 1); h = sosfiltfilt(butter(2, lp, fs=SR, output='sos'), h, axis=0)
    return h / np.sqrt(np.sum(h ** 2) / 2)

def shift(x, a, b, st):
    i, j = int(a * SR), int(b * SR); seg = x[i:j]
    y = np.stack([librosa.effects.pitch_shift(seg[:, c].copy(), sr=SR, n_steps=st) for c in range(2)], 1)
    w = fade(len(seg), ms=40); x[i:j] = seg * (1 - w) + y * w; return x

for take, stem in STEM.items():
    v, sr = sf.read(P(f'out/stems/{stem}_44k/vocals.wav'), always_2d=True)
    r, _ = sf.read(P(f'out/stems/{stem}_44k/no_vocals.wav'), always_2d=True)
    assert sr == SR
    if take in NOTCH: v, r = notch(v, NOTCH[take]), notch(r, NOTCH[take])
    r = denoise(r, 0.75); v = denoise(v, 0.45)
    if take == 'KO1':
        src = v.copy(); nv = v.copy()
        hiss = src[int(9.25 * SR):int(10.25 * SR)]          # the gramophone's hiss between two lines, no voice in it
        for a, b, d, age in KO_MOVES:                       # take the recordings out where they were, leave the hiss
            i, j = int(a * SR), int(b * SR); w = fade(j - i)
            nv[i:j] = nv[i:j] * (1 - w) + np.resize(hiss, (j - i, 2)) * w
        for a, b, d, age in KO_MOVES:                       # and lay them in where her mouth is closed
            i, j = int(a * SR), int(b * SR); k = int(d * SR); seg = band(src[i:j], *AGE[age]) * 1.25 * fade(j - i)
            nv[k:k + len(seg)] += seg
        for a, b, age in KO_STAY:                           # the recordings that stay where they are, aged in place
            i, j = int(a * SR), int(b * SR); w = fade(j - i); nv[i:j] = nv[i:j] * (1 - w) + band(nv[i:j], *AGE[age]) * 1.25 * w
        v = nv
    for t, a, b, st in HUMS:
        if t == take: v = shift(v, a, b, st)
    # the voices alone, as they now sit in time, so the score can make room for them (tools/compose_score.py)
    sf.write(os.path.join(OUT, f'{take}_voice.wav'), resample_poly(v, 160, 147, axis=0).astype(np.float32), 48000, subtype='FLOAT')
    dry = v + r
    rt, lp, wet = ROOM[take]
    y = dry + fftconvolve(dry, ir(rt, lp, sum(map(ord, take))), axes=0)[:len(dry)] * 10 ** (wet / 20)
    y = resample_poly(y, 160, 147, axis=0)
    pk = np.max(np.abs(y))
    if pk > 0.89: y *= 0.89 / pk                             # scale, never clip
    sf.write(os.path.join(OUT, f'{take}.wav'), y.astype(np.float32), 48000, subtype='FLOAT')
    print(take, f'{len(y) / 48000:.2f}s peak {20 * np.log10(np.max(np.abs(y)) + 1e-9):.1f} dBFS')
