#!/usr/bin/env python3
"""Dex's own "mm-hm": a small closed-mouth murmur, synthesised (round 4: nothing from the narrator).

    /home/user/leonxlnx/earshot/.venv/bin/python tools/murmur.py [--lab]
        -> audio/sfx/murmur.flac, audio/sfx/murmur_check.json

A source-filter voice, built the way a closed-mouth hum is made:
- the source is a train of Rosenberg glottal pulses (flow derivative) on a pitch contour, with jitter and shimmer, a soft
  lax-voice tilt and breath noise gated by the open phase of each pulse;
- the filter is the nasal tract with the lips shut: a cascade of resonators (nasal formants near 300, 1050, 2250 and
  3100 Hz) and the anti-resonance the closed mouth adds (near 900 Hz), so the energy sits low and dull;
- the "h" between the two hums is breathy nasal air: the voicing sags, the breath noise rises, the pitch dips;
- a little room, because Dex is at the table and the narrator is not.

Pitch: Dex sits at 190-230 Hz. The narrator's pitch in vo.wav runs 74-139 Hz (5th-95th percentile, 172 Hz at the 99th),
so the murmur shares no pitch with him. The second hum starts 0.167 s after the first: one drawing apart, so the two
syllables land on the Look agent's two mouth drawings (mmhm1, mmhm2).
--lab synthesises a small grid of variants and lets earshot choose ("mm-hmm with the mouth closed" against a word,
a hummed note, a cartoon boop and a cough); without it the chosen settings (CHOSEN) are rendered and re-checked.
"""
import json, os, sys
import numpy as np
import soundfile as sf
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
A = lambda *p: os.path.join(ROOT, *p)
SR = 48000
LAB = '/tmp/claude-0/-home-user/8a62f68b-8b0e-5610-a72d-0c00b1ecdab5/scratchpad/murmur_lab'
QUERY = "a person murmuring 'mm-hmm' with the mouth closed"
ALTS = ['a man saying a word', 'a man humming a note', 'a soft cartoon boop', 'a man coughing']

S2 = 1 / 6                       # second hum's onset: one drawing (12 a second) after the first
BASE = dict(f0=200.0, rise=1.12, oq=0.62, tilt=1800.0, jitter=0.012, shimmer=0.06, breath=0.10, h_breath=0.55,
            h_floor=0.10, nasal_scale=1.06, room=0.12, dur=0.42, seed=3, n1_bw=90.0, creak=0.0)
# from three --lab rounds (40 variants, earshot forced choice alone): a breathy voice (0.25), a rising second hum
# (x1.3) and creak at the end read as a murmur; clean, tonal or roomy versions read as a cartoon boop (75-99 %).
# The same settings vary with the noise seed (57-89 %); seed 11 reads best, like choosing a take.
CHOSEN = dict(breath=0.25, rise=1.3, creak=0.8, dur=0.42, room=0.15, h_breath=0.8, h_floor=0.03, seed=11)


def contour(n, P):
    """f0 per sample: hum 1 level and slightly falling, a dip through the "h", hum 2 rising then settling (assent)"""
    f, r = P['f0'], P['rise']
    pts = [(0.0, f * 1.02), (S2 - 0.06, f * 0.99), (S2 - 0.01, f * 0.95), (S2 + 0.03, f * 0.96),
           (S2 + 0.12, f * r), (P['dur'] - 0.06, f * (1 + (r - 1) * 0.45)), (P['dur'], f * 0.97)]
    t = np.arange(n) / SR; T, F = zip(*pts)
    return np.exp(np.interp(t, T, np.log(F)))


def envelope(n, P):
    """loudness of the voicing: a soft attack, the sag of the "h", hum 2 a little longer, a slow release"""
    t = np.arange(n) / SR
    pts = [(0.0, 0.0), (0.025, 0.85), (S2 - 0.065, 1.0), (S2 - 0.025, P['h_floor']), (S2 + 0.005, P['h_floor'] * 1.5),
           (S2 + 0.045, 1.0), (P['dur'] - 0.13, 0.85), (P['dur'] - 0.04, 0.25), (P['dur'], 0.0)]
    T, V = zip(*pts)
    return np.interp(t, T, V)


def breath_env(n, P):
    t = np.arange(n) / SR
    pts = [(0.0, 0.0), (0.02, P['breath']), (S2 - 0.06, P['breath']), (S2 - 0.03, P['h_breath']), (S2 + 0.01, P['h_breath']),
           (S2 + 0.04, P['breath']), (P['dur'] - 0.05, P['breath'] * 1.4), (P['dur'], 0.0)]
    T, V = zip(*pts)
    return np.interp(t, T, V)


def glottal(f0, P, rng):
    """Rosenberg pulses, period by period: flow derivative and the open-phase gate"""
    n = len(f0); src = np.zeros(n); gate = np.zeros(n); i = 0
    cr0 = n - int(0.12 * SR); alt = 1
    while i < n:
        cr = P['creak'] * max(0.0, (i - cr0) / (n - cr0)) if i > cr0 else 0.0
        alt = -alt
        T0 = SR / f0[i] * (1 + cr * 0.9) * (1 + P['jitter'] * (1 + 4 * cr) * rng.standard_normal() + 0.12 * cr * alt)
        L = max(8, int(round(T0)))
        Tp, Tn = P['oq'] * L * 0.62, P['oq'] * L * 0.38
        t = np.arange(L + 1, dtype=float)
        g = np.where(t < Tp, 0.5 * (1 - np.cos(np.pi * t / Tp)),
                     np.where(t < Tp + Tn, np.cos(np.pi * (t - Tp) / (2 * Tn)), 0.0))
        d = np.diff(g) * (1 + P['shimmer'] * (1 + 4 * cr) * rng.standard_normal()) * (1 - 0.5 * cr * (alt > 0))
        k = min(L, n - i); src[i:i + k] = d[:k]; gate[i:i + k] = (t[:k] < Tp + Tn)
        i += L
    return src, gate


def reson(x, f, bw):
    C = -np.exp(-2 * np.pi * bw / SR); B = 2 * np.exp(-np.pi * bw / SR) * np.cos(2 * np.pi * f / SR); A0 = 1 - B - C
    return signal.lfilter([A0], [1, -B, -C], x)


def antireson(x, f, bw):
    C = -np.exp(-2 * np.pi * bw / SR); B = 2 * np.exp(-np.pi * bw / SR) * np.cos(2 * np.pi * f / SR); A0 = 1 - B - C
    return signal.lfilter([1 / A0, -B / A0, -C / A0], [1], x)


def nasal(x, s, n1_bw=90.0):
    for f, bw in ((300, n1_bw), (1050, 220), (2250, 260), (3100, 320)):
        x = reson(x, f * s, bw)
    return antireson(x, 900 * s, 160)


def synth(P):
    rng = np.random.default_rng(P['seed'])
    n = int(P['dur'] * SR)
    f0 = contour(n, P)
    src, gate = glottal(f0, P, rng)
    src = signal.lfilter(*signal.butter(1, P['tilt'], fs=SR), src)          # lax, soft voice: a steeper tilt
    src /= np.sqrt(np.mean(src ** 2)) + 1e-12
    noise = signal.sosfilt(signal.butter(2, [300, 5000], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n))
    noise /= np.sqrt(np.mean(noise ** 2))
    voiced = src * envelope(n, P)
    air = noise * breath_env(n, P) * (0.35 + 0.65 * gate)
    y = nasal(voiced + air, P['nasal_scale'], P['n1_bw'])
    y = signal.sosfiltfilt(signal.butter(2, 70, 'highpass', fs=SR, output='sos'), y)
    if P['room'] > 0:                                                         # a small room around the table
        m = int(0.30 * SR); t = np.arange(m) / SR
        ir = rng.standard_normal(m) * np.exp(-t * 6.9 / 0.28); ir[:int(0.004 * SR)] = 0
        ir = signal.sosfilt(signal.butter(2, 3500, fs=SR, output='sos'), ir); ir /= np.sqrt(np.sum(ir ** 2))
        wet = np.zeros(n + m); c = signal.fftconvolve(y, ir)[:n + m]; wet[:len(c)] = c
        y = np.concatenate([y, np.zeros(m)]) + P['room'] * wet
    k = int(0.004 * SR); y[:k] *= np.linspace(0, 1, k)
    tail = int(0.02 * SR); y[-tail:] *= np.linspace(1, 0, tail)
    return (y / np.abs(y).max() * 0.5).astype(np.float32)


def check(path):
    from earshot import api
    m = api.match(path, QUERY, alts=ALTS)
    return {'p': round(float(m['p_vs_alts']), 3), 'z': round(float(m['z']), 2), 'alts': {x['query']: round(float(x['p']), 3) for x in m['alts']}}


def pitch(y):
    import librosa
    x = librosa.resample(y.astype(float), orig_sr=SR, target_sr=16000)
    f0, vf, _ = librosa.pyin(x, fmin=120, fmax=320, sr=16000, frame_length=1024, hop_length=160)
    f = f0[vf & np.isfinite(f0)]
    return [round(float(np.min(f)), 1), round(float(np.median(f)), 1), round(float(np.max(f)), 1)] if len(f) else None


def lab():
    os.makedirs(LAB, exist_ok=True)
    grid = []
    v6 = dict(breath=0.35, rise=1.3, creak=0.8, dur=0.42, room=0.15, h_breath=0.8, h_floor=0.03)
    for seed in (3, 11, 23):
        for tweak in ({}, {'creak': 0.6}, {'breath': 0.25}, {'f0': 215.0}, {'f0': 190.0}):
            grid.append({**v6, **tweak, 'seed': seed})
    res = []
    for k, g in enumerate(grid):
        P = {**BASE, **g}; p = os.path.join(LAB, f'v{k:02d}.wav')
        sf.write(p, synth(P), SR, subtype='PCM_24')
        r = check(p); res.append({'v': k, **g, **r})
        print(k, g, r['p'], r['z'], r['alts'], flush=True)
    res.sort(key=lambda r: -r['p'])
    json.dump(res, open(os.path.join(LAB, 'lab.json'), 'w'), indent=1)
    print('best', res[:3])


def main():
    if '--lab' in sys.argv:
        return lab()
    P = {**BASE, **CHOSEN}
    y = synth(P)
    out = A('audio', 'sfx', 'murmur.flac'); sf.write(out, y, SR, subtype='PCM_24')
    rep = {'file': 'audio/sfx/murmur.flac', 'made_by': 'tools/murmur.py (source-filter synthesis; no recording, no narrator)',
           'settings': P, 'second_hum_onset_s': round(S2, 4), 'duration_s': round(len(y) / SR, 3),
           'f0_hz_min_median_max': pitch(y), 'narrator_f0_hz_p5_p95_p99': [73.8, 139.4, 172.1],
           'earshot': {'query': QUERY, **check(out)}}
    json.dump(rep, open(A('audio', 'sfx', 'murmur_check.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
