#!/usr/bin/env python3
"""A standalone track written in code in the manner of Kensuke Ushio's "D.V.M.N. -Theme From 'DEVILMAN crybaby'-"
(the author's reference, 16 December 2026). Original notes: none of Ushio's melody, bass line or chord order is used.

What the reference is made of, measured on Apple's official 30 s preview (beat tracking, Demucs stems, pitch tracking
on the bass, chroma, earshot bands; Whisper on the voice stem found no words):
  * about 99.4 BPM; mastered as a wall (-8.9 LUFS, LRA 0.9 LU, clipped to 0 dBFS);
  * chopped, syncopated breakbeat drums on a 16th grid, saturated;
  * a distorted sub-bass pumping in octave eighths that creeps by semitones around G;
  * dark minor/modal harmony on sustained synths; a wordless "ah" choir entering on top;
  * stems: bass 3.3 dB and the rest of the harmony 5.7 dB over the drums (RMS).
The full track runs 3:34 (iTunes metadata); this one is the same length, in a song shape of its own:
intro, build, drop, breakdown, build, drop, a half-time choir bridge, a last drop that lifts to G major, and an outro.

Everything is synthesised with numpy (PolyBLEP saws, FM bells, synthesised drums, noise risers) except the choir,
FluidR3's "Choir Aahs" and "Voice Oohs" played by FluidSynth. Free and local:
  /root/leonxlnx/earshot/.venv/bin/python tools/compose.py
Writes out/dvmn_style.wav (24-bit master) and out/dvmn_style.m4a."""
import os, re, subprocess, numpy as np, soundfile as sf, mido, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, lfilter, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(HERE, *a)
OUT = P('out'); os.makedirs(OUT, exist_ok=True)
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; SR = 48000
BPM = 99.4; B = 60 / BPM; S16 = B / 4; BAR = 4 * B; BARS = 88
DUR = BARS * BAR + 2.0; N = int(DUR * SR)                      # 214.5 s, the reference's length
TARGET_LUFS, CEIL_DB = -10.0, -1.7
rng = np.random.default_rng(666)
BRIGHT = 1.7
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(n):
    if not isinstance(n, str): return int(n)
    s = re.match(r'([A-G])([#b]?)(-?\d)', n); return 12 * (int(s[3]) + 1) + NOTE[s[1]] + {'#': 1, 'b': -1, '': 0}[s[2]]
def ns(s): return [m(x) for x in s.split()] if isinstance(s, str) else [m(x) for x in s]
def hz(k): return 440.0 * 2 ** ((k - 69) / 12)
def bar(i, beat=0.0, s16=0): return (i - 1) * BAR + beat * B + s16 * S16

TRACKS = ['drums', 'bass', 'pad', 'lead', 'stab', 'glass', 'arp', 'choir', 'fx', 'drone']
TR = {k: np.zeros((N, 2)) for k in TRACKS}
def add(track, t, y, pan=0.5):
    if y.ndim == 1: y = np.stack([y * np.cos(pan * np.pi / 2), y * np.sin(pan * np.pi / 2)], 1) * np.sqrt(2)
    i = int(round(t * SR))
    if i < 0: y = y[-i:]; i = 0
    if i >= N: return
    n = min(len(y), N - i); TR[track][i:i + n] += y[:n]

# ---------------- oscillators, envelopes, filters ----------------
def saw(f, n, ph0=None):
    f = np.broadcast_to(np.asarray(f, float), (n,)); dt = f / SR
    ph = ((rng.random() if ph0 is None else ph0) + np.cumsum(dt)) % 1.0; y = 2 * ph - 1
    a = ph < dt; x = ph[a] / dt[a]; y[a] -= x + x - x * x - 1
    b = ph > 1 - dt; x = (ph[b] - 1) / dt[b]; y[b] -= x * x + x + x + 1
    return y
def sine(f, n, ph0=0.0):
    f = np.broadcast_to(np.asarray(f, float), (n,)); return np.sin(2 * np.pi * (ph0 + np.cumsum(f / SR)))
def adsr(n, a, d, s, r):
    t = np.arange(n) / SR; on = max(n / SR - r, 1e-4)
    lv = lambda x: np.where(x < a, x / max(a, 1e-4), s + (1 - s) * np.exp(-(x - a) / max(d, 1e-4)))
    e = lv(t); rel = t >= on; e[rel] = lv(np.array([on]))[0] * np.exp(-(t[rel] - on) / max(r / 4, 1e-4))
    k = min(n, int(0.002 * SR)); e[-k:] *= np.linspace(1, 0, k); return e
def lp(x, fc, q=0.707, block=256, kind='low'):
    """time-varying RBJ biquad (low or high pass), coefficients per block"""
    n = len(x); fc = np.broadcast_to(np.asarray(fc, float), (n,)); y = np.empty(n); zi = np.zeros(2)
    for i in range(0, n, block):
        f = min(max(fc[min(i + block // 2, n - 1)], 20.0), SR * 0.45); w = 2 * np.pi * f / SR
        al = np.sin(w) / (2 * q); c = np.cos(w); a0 = 1 + al
        bb = [(1 - c) / 2, 1 - c, (1 - c) / 2] if kind == 'low' else [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        y[i:i + block], zi = lfilter(np.array(bb) / a0, [1, -2 * c / a0, (1 - al) / a0], x[i:i + block], zi=zi)
    return y
def sat(x, drive): return np.tanh(drive * x) / np.tanh(drive)
def bandf(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x, axis=0)
def noise(n): return rng.standard_normal(n)
def shelf(x, f0, gain_db, kind):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; c, sn = np.cos(w), np.sin(w); al = sn / 2 * np.sqrt(2); sA = 2 * np.sqrt(A) * al
    if kind == 'low':
        bb = [A * ((A + 1) - (A - 1) * c + sA), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sA)]
        aa = [(A + 1) + (A - 1) * c + sA, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sA]
    else:
        bb = [A * ((A + 1) + (A - 1) * c + sA), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sA)]
        aa = [(A + 1) - (A - 1) * c + sA, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sA]
    return lfilter(np.array(bb) / aa[0], np.array(aa) / aa[0], x, axis=0)
def peak(x, f0, gain_db, q=0.9):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    return lfilter(np.array([1 + al * A, -2 * c, 1 - al * A]) / (1 + al / A), np.array([1, -2 * c / (1 + al / A), (1 - al / A) / (1 + al / A)]), x, axis=0)

# ---------------- instruments ----------------
def bass(t, k, dur, vel=1.0, c0=1600, c1=380, drive=2.8):
    """distorted sub: sine + two detuned saws through a plucked low-pass, saturated"""
    n = int((dur + 0.03) * SR); f = hz(k); tt = np.arange(n) / SR
    mid = lp((saw(f * 1.005, n) + saw(f * 0.995, n) + 0.4 * saw(f * 2.003, n)) / 2.4, c1 + (c0 - c1) * np.exp(-tt / 0.09), q=1.3)
    y = sat((0.95 * sine(f, n) + 0.95 * mid) * adsr(n, 0.003, 0.14, 0.6, 0.03) * vel, drive) * 0.55
    add('bass', t, y)
def reese(t0, t1, k, vel=1.0, cut=380, lfo=0.25, fin=0.6):
    """a held, slowly beating distorted bass"""
    n = int((t1 - t0) * SR); f = hz(k); tt = np.arange(n) / SR
    x = (saw(f * 1.007, n) + saw(f * 0.993, n) + 0.8 * sine(f, n)) / 2.5
    x = lp(x, cut * (1 + 0.5 * np.sin(2 * np.pi * lfo * tt)), q=1.1)
    e = np.minimum(1, tt / fin) * np.minimum(1, (t1 - t0 - tt) / 0.3)
    add('bass', t0, sat(x * e * vel, 2.0) * 0.5)
def supersaw(t, keys, dur, vel=0.5, cut=2500, a=0.01, d=0.3, s=0.8, r=0.6, det=0.012, voices=7, cut_env=None,
             track='pad', width=0.9, q=0.9):
    n = int((dur + r) * SR); L = np.zeros(n); R = np.zeros(n)
    for k in ns(keys):
        f = hz(k)
        for j in range(voices):
            p = (j - (voices - 1) / 2) / ((voices - 1) / 2); w = saw(f * (1 + p * det), n)
            pan = 0.5 + 0.5 * width * p; L += w * np.cos(pan * np.pi / 2); R += w * np.sin(pan * np.pi / 2)
    fc = (cut if cut_env is None else cut_env(np.arange(n) / SR)) * BRIGHT
    e = adsr(n, a, d, s, r) * vel / np.sqrt(voices * len(ns(keys)))
    add(track, t, np.stack([lp(L, fc, q), lp(R, fc, q)], 1) * e[:, None])
def glass(t, k, vel=0.5, dur=3.2, pan=0.5, track='glass'):
    """muffled electric-piano tine with a glass sparkle (two FM pairs)"""
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(k)
    ep = np.sin(2 * np.pi * f * tt + (1.4 * np.exp(-tt / 0.35) + 0.15) * np.sin(2 * np.pi * f * tt))
    gl = np.sin(2 * np.pi * f * tt + 1.2 * np.exp(-tt / 0.15) * np.sin(2 * np.pi * f * 3.5 * tt))
    amp = np.exp(-tt / 1.0) * (1 - np.exp(-tt / 0.0015)); y = (ep + 0.3 * gl) * amp * vel
    k2 = int(0.25 * n); y[-k2:] *= np.linspace(1, 0, k2); add(track, t, lp(y, 4200), pan)
def pluck(t, k, vel=0.4, pan=0.5, c0=3200, dec=0.22):
    n = int(max(0.5, 4 * dec) * SR); tt = np.arange(n) / SR; f = hz(k)
    x = lp((saw(f * 1.003, n) + saw(f * 0.997, n)) / 2, 300 + c0 * np.exp(-tt / 0.06), q=1.1)
    add('arp', t, x * np.exp(-tt / dec) * (1 - np.exp(-tt / 0.002)) * vel, pan)
def lead(phrase, vel=0.5, cut=2400, track='lead', glide=0.045):
    """a legato saw lead with glide and delayed vibrato: phrase = [(t, beats, note), ...]"""
    t0 = phrase[0][0]; t1 = phrase[-1][0] + phrase[-1][1] * B; n = int((t1 - t0 + 0.6) * SR); tt = np.arange(n) / SR + t0
    st = np.zeros(n); amp = np.zeros(n); since = np.zeros(n)
    for ta, bt, k in phrase:
        sel = tt >= ta; st[sel] = m(k); since[sel] = tt[sel] - ta
        a = np.clip((tt - ta) / 0.012, 0, 1) * (tt >= ta); end = ta + bt * B
        a = a * np.where(tt < end, 1.0, np.exp(-(tt - end) / 0.08)); amp = np.maximum(amp, a)
    g = np.exp(-1 / (glide * SR)); st = lfilter([1 - g], [1, -g], st, zi=[st[0] * g])[0]
    vib = 0.22 * np.clip((since - 0.35) / 0.4, 0, 1) * np.sin(2 * np.pi * 5.1 * tt)
    f = hz(st + vib); x = (saw(f * 1.004, n) + saw(f * 0.996, n) + 0.5 * saw(f * 0.5, n)) / 2.5
    x = sat(lp(x, cut, q=1.0) * amp * vel, 1.4); k2 = int(0.05 * SR); x[-k2:] *= np.linspace(1, 0, k2)
    add(track, t0, x)
def drone(t0, t1, keys, vel=0.3, cut=500, fin=2.0, fout=2.0):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for k in ns(keys): x += saw(hz(k) * 1.003, n) + saw(hz(k) * 0.997, n) + sine(hz(k), n)
    x = lp(x, cut * (1 + 0.35 * np.sin(2 * np.pi * 0.11 * tt)), q=0.8)
    e = np.minimum(1, tt / fin) * np.minimum(1, (t1 - t0 - tt) / fout)
    add('drone', t0, x * e * vel / len(ns(keys)))

# ---------------- drums (synthesised) ----------------
def k_kick(vel=1.0):
    n = int(0.6 * SR); tt = np.arange(n) / SR; f = 52 + 110 * np.exp(-tt / 0.045) + 40 * np.exp(-tt / 0.004)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.3)
    click = lp(noise(n), 9000, kind='high') * np.exp(-tt / 0.003) * 0.35
    return sat(body + click, 2.2) * vel
def k_snare(vel=1.0):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    tone = (0.9 * np.sin(2 * np.pi * 185 * tt) + 0.45 * np.sin(2 * np.pi * 330 * tt)) * np.exp(-tt / 0.09)
    nz = bandf(noise(n), 700, 5000) * np.exp(-tt / 0.13)
    return sat(tone + 0.85 * nz, 2.6) * vel
def k_hat(vel=1.0, open_=False):
    n = int((0.35 if open_ else 0.08) * SR); tt = np.arange(n) / SR
    met = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)) / 6
    x = lp(lp(0.6 * noise(n) + met, 7000, kind='high'), 15000) * np.exp(-tt / (0.2 if open_ else 0.028))
    return x * vel * 0.42
def k_crash(vel=1.0, dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    L = lp(noise(n), 3200, kind='high'); R = lp(noise(n), 3200, kind='high')
    e = np.exp(-tt / 0.9) * (1 - np.exp(-tt / 0.001)); return np.stack([L * e, R * e], 1) * vel * 0.5
def k_boom(vel=1.0, dur=3.0):
    n = int(dur * SR); tt = np.arange(n) / SR; f = 30 + 32 * np.exp(-tt / 0.4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 1.1) + lp(noise(n), 180) * np.exp(-tt / 0.08) * 0.6
    return sat(x, 1.6) * vel
def tom(t, f0, vel=0.8, pan=0.5):
    n = int(0.5 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.5 * np.exp(-tt / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.22) + bandf(noise(n), 200, 2500) * np.exp(-tt / 0.03) * 0.3
    add('drums', t, sat(x, 2.0) * vel, pan)
def tick(t, vel=0.1, pan=None):
    n = int(0.05 * SR); tt = np.arange(n) / SR; f = rng.choice([1800, 2400, 3100, 4200, 5600])
    y = np.sin(2 * np.pi * f * tt + 2.5 * np.sin(2 * np.pi * f * 1.41 * tt)) * np.exp(-tt / 0.008) * vel
    add('fx', t, y, rng.uniform(0.15, 0.85) if pan is None else pan)

KICKS = []      # (time, weight) of the full kicks, for the side-chain
PAT = {         # 16 steps a bar: X hit, x ghost, o open hat
 'A':     {'K': 'X.....X...X.....', 'S': '....X..x.x..X...', 'H': 'X.x.X.x.XxX.x.Xx'},
 'B':     {'K': 'X.X.......X..x..', 'S': '....X..x....X.xx', 'H': 'X.x.X.x.X.x.XoX.'},
 'C':     {'K': 'X.....X.X.....X.', 'S': '....X..x.x.XX..x', 'H': 'X.xxX.x.X.x.XoX.'},
 'D':     {'K': 'X..X..X...X.....', 'S': '....X..xx.x.X..X', 'H': 'XxXxX.x.XxXxX.xx'},
 'HALF':  {'K': 'X.........X.....', 'S': '........X.......', 'H': 'x.x.x.x.x.x.x.x.'},
 'HALFB': {'K': 'X......X..X.....', 'S': '........X..x....', 'H': 'x.xxx.x.x.xxx.x.'},
 'FILL':  {'K': 'X.....X.X.......', 'S': '....X..xX.xXXXXX', 'H': 'X.x.X.x.........'},
 'PULSE': {'K': 'X...X...X...X...', 'S': '................', 'H': '................'},
}
def hit(t, lane, ch, vel, filt=None, sc=True):
    v = vel * (1.0 if ch in 'XO' else 0.4) * rng.uniform(0.92, 1.06)
    y = {'K': lambda: k_kick(v), 'S': lambda: k_snare(v), 'H': lambda: k_hat(v * (1 if ch != 'o' else 1.2), ch == 'o')}[lane]()
    if filt is not None:
        kind, fc = filt; y = lp(y, fc, kind=kind) if kind in ('low', 'high') else bandf(y, *fc)
    add('drums', t, y, {'K': 0.5, 'S': 0.47, 'H': 0.62}[lane])
    if lane == 'K' and ch == 'X' and sc: KICKS.append((t, vel))
def drum_bar(t0, name, vel=1.0, filt=None, steps=(0, 16), ramp=False, lanes='KSH', sc=True):
    p = PAT[name]
    for lane in lanes:
        for s in range(*steps):
            ch = p[lane][s]
            if ch == '.': continue
            t = t0 + s * S16 + (0.012 if s % 2 else 0) + rng.normal(0, 0.003)
            f = filt(t) if callable(filt) else filt
            hit(t, lane, ch, vel * ((0.45 + 0.55 * s / 15) if ramp and lane == 'S' else 1.0), f, sc)
def roll(t0, t1, rate, v0, v1, filt=None):
    t = t0
    while t < t1 - 1e-6:
        hit(t, 'S', 'X', v0 + (v1 - v0) * (t - t0) / (t1 - t0), filt, False); t += rate
def riser(t0, t1, vel=0.3, lo=300, hi=9000):
    n = int((t1 - t0) * SR); tt = np.arange(n) / SR; u = tt / (t1 - t0)
    x = lp(lp(noise(n), lo * (hi / lo) ** u, q=3.0), lo * (hi / lo) ** u * 0.5, kind='high') * u ** 2 * vel
    add('fx', t0, np.stack([x, np.roll(x, 240)], 1))
def reverse_crash(t_end, dur=1.8, vel=0.5):
    y = k_crash(vel, dur)[::-1]; add('fx', t_end - dur, y)
def crash(t, vel=0.6): add('fx', t, k_crash(vel))
def impact(t, vel=1.0):
    add('fx', t, k_boom(vel)); add('fx', t, k_crash(vel * 0.5)); hit(t, 'K', 'X', vel)

# ---------------- choir (FluidSynth) ----------------
CHOIR = []      # (t, dur, keys, vel, kind)
def choir(t, d, keys, vel=60, kind='ah'): CHOIR.append((t, d, ns(keys), vel, kind))
CHANNELS = [(0, 52, 0), (1, 53, -6), (2, 52, 8), (3, 53, 5)]   # (channel, GM program, cents): aahs, oohs, doubled
KIND = {'ah': (0, 1, 2), 'oo': (1, 3)}
def render_choir():
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=int(round(B * 1e6)))); msgs = []
    for c, prog, cents in CHANNELS:
        msgs += [(0, 0, mido.Message('program_change', channel=c, program=prog)),
                 (0, 1, mido.Message('control_change', channel=c, control=91, value=0)),
                 (0, 1, mido.Message('control_change', channel=c, control=93, value=0)),
                 (0, 2, mido.Message('pitchwheel', channel=c, pitch=int(cents / 200 * 8191)))]
    for t, d, keys, v, kind in CHOIR:
        for c in KIND[kind]:
            lag = 0.012 * c                                             # the doubled voices a touch late
            for k in keys:
                vv = int(np.clip(v + rng.normal(0, 3) - (8 if c in (1, 3) else 0), 1, 127))
                msgs += [(t + lag, 4, mido.Message('note_on', channel=c, note=k, velocity=vv)),
                         (t + lag + d, 3, mido.Message('note_off', channel=c, note=k, velocity=0))]
    msgs.sort(key=lambda x: (x[0], x[1])); last = 0
    for t, _, msg in msgs:
        tick_ = int(round(t / B * 960)); msg.time = tick_ - last; last = tick_; tr.append(msg)
    mid = os.path.join(OUT, 'choir.mid'); wav = os.path.join(OUT, 'choir_dry.wav'); mf.save(mid)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.6', '-r', str(SR), '-R', '0', '-C', '0', '-o', 'audio.file.format=float',
                    '-F', wav, SF2, mid], check=True, capture_output=True)
    x, _ = sf.read(wav, always_2d=True); os.remove(wav); TR['choir'] += np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]

# ---------------- harmony ----------------
#        pad voicing      bass root  choir
CH = {'Gm': ('G3 Bb3 D4', 'G1', 'G4 Bb4 D5'), 'Eb': ('G3 Bb3 Eb4', 'Eb2', 'G4 Bb4 Eb5'), 'D': ('F#3 A3 D4', 'D2', 'F#4 A4 D5'),
      'Cm': ('G3 C4 Eb4', 'C2', 'G4 C5 Eb5'), 'Ab': ('Ab3 C4 Eb4', 'Ab1', 'Ab4 C5 Eb5'), 'Bb': ('F3 Bb3 D4', 'Bb1', 'F4 Bb4 D5'),
      'G': ('G3 B3 D4', 'G1', 'G4 B4 D5'), 'Am': ('A3 C4 E4', 'A1', 'A4 C5 E5'), 'F': ('F3 A3 C4', 'F1', 'F4 A4 C5')}
LOOP_A = ['Gm', 'Gm', 'Eb', 'D']; LOOP_B = ['Cm', 'Ab', 'Eb', 'D']; LOOP_C = ['Eb', 'Bb', 'Cm', 'D']; LOOP_D = ['G', 'Am', 'F', 'G']
#   L root, H octave, U a semitone up, D a semitone down; the last hit creeps into the next chord by a semitone
EIGHTS = 'L.H.L.H.L.H.L.H.'; CREEP = 'L.H.L.H.U.H.L.D.'; GALLOP = 'L.LHL.LHL.LHL.HL'; DROP_BASS = [EIGHTS, CREEP, EIGHTS, GALLOP]
def bass_bar(t0, root, nxt=None, pat=EIGHTS, vel=1.0, c0=1600, length=1.0, drive=2.8):
    r = m(CH[root][1]); nx = m(CH[nxt][1]) if nxt else r; hits = [i for i, c in enumerate(pat) if c != '.']
    for i, s in enumerate(hits):
        k = r + {'L': 0, 'H': 12, 'U': 1, 'D': -1}[pat[s]]
        if s == hits[-1] and nx != r: k = nx + (1 if nx < r else -1)
        gap = (hits[i + 1] if i + 1 < len(hits) else len(pat)) - s
        bass(t0 + s * S16 + (0.012 if s % 2 else 0), k, gap * S16 * 0.88 * length, vel, c0, drive=drive)
def arp_bar(t0, chord, step=S16, vel=0.35, c0=3200, up=0, t1=None):
    keys = ns(CH[chord][0]) + [k + 12 for k in ns(CH[chord][0])[:2]]; order = keys + keys[-2:0:-1]; i = 0; t = t0
    while t < (t1 or t0 + BAR) - 1e-6:
        pluck(t, order[i % len(order)] + up, vel * (1.15 if i % 4 == 0 else 1), 0.3 + 0.4 * (i % 2), c0); t += step; i += 1
def seq(b0, chords, after=None):
    return [(b0 + j, ch, chords[j + 1] if j + 1 < len(chords) else (after or ch)) for j, ch in enumerate(chords)]
def riff(t0, items, vel=0.45, cut=2600, up=0, pl=0.2, track='lead'):
    """items in 16ths: (step, length, note)"""
    lead([(t0 + s * S16, ln / 4, m(k) + up) for s, ln, k in items], vel, cut, track)
    for s, ln, k in items:
        if pl: pluck(t0 + s * S16, m(k) + up, pl, 0.5, 2600, dec=0.12)
def theme(t0, items, vel=0.4, cut=2000, up=0, track='lead'):
    """items in beats: (beat, length, note)"""
    lead([(t0 + b * B, ln, m(k) + up) for b, ln, k in items], vel, cut, track, glide=0.07)

MOTIF = 'D5 Eb5 D5 A4 Bb4 A4 G4 F#4'                  # the cell everything grows from: semitone neighbours around G
MOTIF_MAJ = 'D5 E5 D5 B4 C5 B4 A4 G4'
RIFF_A = [(0, 3, 'D5'), (3, 3, 'Eb5'), (6, 2, 'D5'), (8, 4, 'A4'), (12, 2, 'Bb4'), (14, 2, 'A4'),
          (16, 3, 'G4'), (19, 3, 'F#4'), (22, 2, 'G4'), (24, 8, 'D4'),
          (32, 3, 'Eb5'), (35, 3, 'F5'), (38, 2, 'Eb5'), (40, 4, 'Bb4'), (44, 2, 'C5'), (46, 2, 'Bb4'),
          (48, 3, 'A4'), (51, 3, 'G4'), (54, 2, 'F#4'), (56, 4, 'D4'), (60, 4, 'A4')]
RIFF_B = [(0, 3, 'Eb5'), (3, 3, 'D5'), (6, 2, 'C5'), (8, 4, 'G4'), (12, 2, 'Ab4'), (14, 2, 'G4'),
          (16, 3, 'C5'), (19, 3, 'Bb4'), (22, 2, 'Ab4'), (24, 8, 'Eb4'),
          (32, 3, 'G4'), (35, 3, 'Bb4'), (38, 2, 'Eb5'), (40, 4, 'D5'), (44, 2, 'Eb5'), (46, 2, 'F5'),
          (48, 3, 'F#5'), (51, 3, 'A5'), (54, 2, 'G5'), (56, 8, 'F#5')]
THEME_C = [(0, 2, 'G4'), (2, 1, 'Bb4'), (3, 1, 'Eb5'), (4, 3, 'D5'), (7, 1, 'C5'), (8, 2, 'Eb5'), (10, 1, 'D5'), (11, 1, 'C5'),
           (12, 3, 'D5'), (15, 1, 'A4'), (16, 2, 'G4'), (18, 1, 'Bb4'), (19, 1, 'Eb5'), (20, 3, 'F5'), (23, 1, 'D5'),
           (24, 1, 'Eb5'), (25, 1, 'D5'), (26, 1, 'C5'), (27, 1, 'G4'), (28, 4, 'F#4')]
RIFF_D = [(0, 3, 'D5'), (3, 3, 'E5'), (6, 2, 'D5'), (8, 4, 'B4'), (12, 2, 'C5'), (14, 2, 'B4'),
          (16, 3, 'A4'), (19, 3, 'C5'), (22, 2, 'E5'), (24, 8, 'E5'),
          (32, 3, 'F5'), (35, 3, 'E5'), (38, 2, 'C5'), (40, 4, 'A4'), (44, 2, 'C5'), (46, 2, 'E5'),
          (48, 3, 'D5'), (51, 3, 'B4'), (54, 2, 'D5'), (56, 8, 'G5')]
GATES = []      # (t0, t1, tracks): silence between t0 and t1
def gap(b, names=('drums', 'bass', 'pad', 'lead', 'stab', 'glass', 'arp', 'choir', 'drone')):
    """the beat of nothing before a drop: bar b, beat 4"""
    GATES.append((bar(b, 3), bar(b + 1) - 0.004, names)); reverse_crash(bar(b + 1), B * 1.6, 0.55)

def drop(b0, loops_riffs, vel=1.0, pats=('A', 'B', 'A', 'C'), choir_vel=82, low_choir=False, arp=False, after='Gm',
         riff_up=0, glass_double=False, impact_vel=1.0):
    chords = [c for lp_, _ in loops_riffs for c in lp_]
    for j, (b, ch, nx) in enumerate(seq(b0, chords, after)):
        t = bar(b)
        if j % 8 == 0: impact(t, impact_vel if j == 0 else 0.6)
        elif j % 4 == 0: crash(t, 0.45)
        if j % 8 == 7: drum_bar(t, pats[j % 4], vel, steps=(0, 12)); drum_bar(t, 'FILL', vel, steps=(12, 16), ramp=True)
        else: drum_bar(t, pats[j % 4], vel)
        bass_bar(t, ch, nx, DROP_BASS[j % 4], 1.0, c0=2400)
        supersaw(t, CH[ch][0], BAR, 0.5, cut=2200, a=0.02, d=0.4, s=0.85, r=0.25)
        if j % 4 == 0:                                                  # a chopped stab on the phrase's downbeat
            supersaw(t, [k + 12 for k in ns(CH[ch][0])] + [m(CH[ch][1]) + 24], 0.45, 0.7, cut=3400, a=0.003, d=0.15, s=0.4, r=0.15, track='stab')
        choir(t, BAR * 0.97, CH[ch][2], choir_vel, 'ah')
        if low_choir: choir(t, BAR * 0.97, [k - 12 for k in ns(CH[ch][2])], choir_vel - 18, 'oo')
        if arp: arp_bar(t, ch, S16, 0.16, 2600, t1=t + BAR)
    b = b0
    for lp_, rf in loops_riffs:
        if rf is not None:
            riff(bar(b), rf, 0.45, 2800, riff_up)
            if glass_double:
                for s, ln, k in rf: glass(bar(b) + s * S16, m(k) + 12 + riff_up, 0.16, 1.2, pan=0.65)
        b += len(lp_)

# =====================================================================================================
# I. intro (bars 1-8): the cell on glass in the dark, the choir far off, war drums approaching
drone(0.0, bar(9), 'G1 D2', 0.4, cut=300, fin=5.0, fout=0.4)
nb = int(bar(9) * SR); add('fx', 0.0, lp(noise(nb), 2500) * 0.02 * np.minimum(1, np.arange(nb) / (6 * SR)))
for t in np.arange(bar(1, 2), bar(9), S16):
    if rng.random() < 0.3: tick(t, 0.04 + 0.04 * rng.random())
for i, k in enumerate(ns(MOTIF)): glass(bar(2) + i * B, k, 0.5, 2.6, pan=0.4 + 0.2 * (i % 2))
choir(bar(3), 6 * BAR - 0.2, 'G3 D4', 44, 'oo')
for i, k in enumerate(ns(MOTIF)): glass(bar(5) + i * B, k, 0.55, 2.4); glass(bar(5) + i * B, k - 12, 0.25, 2.4, pan=0.35)
supersaw(bar(5), 'G2 D3 Bb3', 4 * BAR, 0.3, cut=450, a=4.0, r=0.4)
far = lambda t: ('low', 350 * (1800 / 350) ** np.clip((t - bar(5)) / (4 * BAR), 0, 1))
for b in range(5, 9): drum_bar(bar(b), 'HALF' if b < 7 else 'HALFB', 0.55, far, lanes='KS' if b < 7 else 'KSH')
reese(bar(7), bar(9), m('G1'), 0.5, cut=220, fin=2.0)
reverse_crash(bar(9), BAR / 2, 0.4)

# II. build (bars 9-16): the bass wakes on the minor loop, the drums open, the cell returns as a pluck
impact(bar(9), 0.5)
for j, (b, ch, nx) in enumerate(seq(9, LOOP_A * 2, 'Gm')):
    bass_bar(bar(b), ch, nx, EIGHTS, 0.7 + 0.03 * j, c0=600 + 170 * j)
    supersaw(bar(b), CH[ch][0], BAR, 0.32, cut=900 + 120 * j, a=0.25, r=0.4)
    choir(bar(b), BAR * 0.97, [k - 12 for k in ns(CH[ch][2])], 50, 'oo')
    if b < 16: drum_bar(bar(b), 'A' if j % 2 == 0 else 'B', 0.75, ('low', 1500 * (7000 / 1500) ** (j / 6)))
    if b >= 13: arp_bar(bar(b), ch, S16, 0.16 + 0.02 * (b - 13), 1800 + 300 * (b - 13))
for i, k in enumerate(ns(MOTIF)): pluck(bar(13) + i * B, k, 0.45, 0.5, 2400, dec=0.5); glass(bar(13) + i * B, k, 0.3, 1.6)
drum_bar(bar(16), 'FILL', 0.85, steps=(0, 12), ramp=True); roll(bar(16, 2), bar(16, 3), S16 / 2, 0.5, 0.9)
riser(bar(13), bar(16, 3), 0.25); gap(16)

# III. drop (bars 17-32): the wall. Choir on top, the riff enters at 21, the second loop at 25
drop(17, [(LOOP_A, None), (LOOP_A, RIFF_A), (LOOP_B, None), (LOOP_B, RIFF_B)], after='Eb')

# IV. breakdown (bars 33-40): the theme on glass, then on the lead; a heartbeat underneath
for j, (b, ch, nx) in enumerate(seq(33, LOOP_C * 2, 'Gm')):
    supersaw(bar(b), CH[ch][0], BAR, 0.3, cut=1000 + 80 * j, a=0.3, r=0.5)
    choir(bar(b), BAR * 0.97, [k - 12 for k in ns(CH[ch][2])], 46 + 2 * j, 'oo')
    if b < 37: reese(bar(b), bar(b + 1), m(CH[ch][1]) + (12 if m(CH[ch][1]) < m('C2') else 0), 0.5, cut=260, fin=0.3)
    else: bass_bar(bar(b), ch, nx, EIGHTS, 0.5 + 0.05 * (b - 37), c0=400 + 100 * (b - 37))
impact(bar(33), 0.55)
for b, ln, k in THEME_C[:10]: glass(bar(33) + b * B, m(k), 0.55, 2.8); glass(bar(33) + b * B, m(k) + 12, 0.18, 2.0, pan=0.7)
theme(bar(37), [(b - 16, ln, k) for b, ln, k in THEME_C[10:]], 0.38, 1800)
for b, ln, k in THEME_C[10:]: glass(bar(37) + (b - 16) * B, m(k) + 12, 0.25, 1.8, pan=0.65)
for i, t in enumerate(np.arange(bar(37), bar(41) - 1e-6, B)): hit(t, 'K', 'X', 0.4 + 0.03 * i, ('low', 400 + 50 * i))

# V. build (bars 41-48): half time, then the break; the cell on glass and pluck
for j, (b, ch, nx) in enumerate(seq(41, LOOP_A * 2, 'Gm')):
    bass_bar(bar(b), ch, nx, EIGHTS if j < 4 else CREEP, 0.75 + 0.03 * j, c0=900 + 180 * j)
    supersaw(bar(b), CH[ch][0], BAR, 0.36, cut=1100 + 140 * j, a=0.15, r=0.4)
    choir(bar(b), BAR * 0.97, CH[ch][2], 56 + 2 * j, 'oo')
    if b < 45: drum_bar(bar(b), 'HALFB', 0.8, ('low', 1200 * (5000 / 1200) ** (j / 3)))
    elif b < 48: drum_bar(bar(b), 'C' if b == 46 else 'A', 0.9)
    arp_bar(bar(b), ch, S16 if j >= 4 else B / 2, 0.18, 2000 + 200 * j)
for i, k in enumerate(ns(MOTIF)):
    glass(bar(43) + i * B, k, 0.45, 1.6); glass(bar(43) + i * B, k + 12, 0.15, 1.2, pan=0.7); pluck(bar(45) + i * B, k, 0.4, 0.4, 2800, dec=0.3)
drum_bar(bar(48), 'FILL', 0.95, steps=(0, 12), ramp=True); roll(bar(48, 1), bar(48, 2), S16, 0.5, 0.75); roll(bar(48, 2), bar(48, 3), S16 / 2, 0.75, 1.0)
riser(bar(45), bar(48, 3), 0.3); gap(48)

# VI. drop (bars 49-64): bigger: the riff from the start, a low choir under the high one, the arp running
drop(49, [(LOOP_A, RIFF_A), (LOOP_A, RIFF_A), (LOOP_B, RIFF_B), (LOOP_B, RIFF_B)], vel=1.05, pats=('A', 'C', 'B', 'D'),
     choir_vel=88, low_choir=True, arp=True, after='Ab', glass_double=True)

# VII. bridge (bars 65-72): half time; the cell sung slowly by the choir, a tritone over Ab
for b, ch in [(65, 'Ab'), (67, 'Gm'), (69, 'Ab'), (71, 'D')]:
    impact(bar(b), 0.9 if b in (65, 69) else 0.5)
    supersaw(bar(b), ns(CH[ch][0]) + [m(CH[ch][0].split()[0]) - 12], 2 * BAR, 0.5, cut=1500, a=0.05, d=0.8, s=0.8, r=0.3)
    reese(bar(b), bar(b + 2), m(CH[ch][1]), 0.9, cut=500, fin=0.05)
    for bb in (b, b + 1):
        bass(bar(bb), m(CH[ch][1]), 0.55, 1.0, 2200, drive=3.0); bass(bar(bb, 2, 2), m(CH[ch][1]) + 12, 0.3, 0.8, 2000)
        if bb < 71: drum_bar(bar(bb), 'HALFB', 1.0)
    choir(bar(b), 2 * BAR * 0.97, [k - 12 for k in ns(CH[ch][2])], 62, 'oo')
CHANT = [(65, 0, 'D5'), (65, 2, 'Eb5'), (66, 0, 'D5'), (66, 2, 'A4'), (67, 0, 'Bb4'), (67, 2, 'A4'), (68, 0, 'G4'), (68, 2, 'F#4'),
         (69, 0, 'D5'), (69, 2, 'Eb5'), (70, 0, 'D5'), (70, 2, 'A4'), (71, 0, 'Bb4'), (71, 2, 'A4')]
for b, bt, k in CHANT:
    choir(bar(b, bt), 2 * B * 0.95, [m(k), m(k) - 12], 98, 'ah'); glass(bar(b, bt), m(k), 0.4, 2.0)
for b in (66, 68, 70):
    for i, f0 in enumerate((165, 135, 110, 88)): tom(bar(b, 3, i), f0, 0.85, 0.3 + 0.13 * i)
choir(bar(72), BAR * 0.7, ['F#4', 'F#3'], 98, 'ah')
drum_bar(bar(71), 'A', 0.9); drum_bar(bar(72), 'FILL', 1.0, steps=(0, 8))
roll(bar(72, 0), bar(72, 1), B / 2, 0.5, 0.7); roll(bar(72, 1), bar(72, 2), S16, 0.7, 0.9); roll(bar(72, 2), bar(72, 3), S16 / 2, 0.9, 1.15)
riser(bar(69), bar(72, 3), 0.32, 400, 11000); gap(72)

# VIII. last drop (bars 73-84): it lifts to G major; then Eb, F, G
drop(73, [(LOOP_D, RIFF_D), (LOOP_D, RIFF_D)], vel=1.05, pats=('B', 'A', 'C', 'D'), choir_vel=92, low_choir=True, arp=True,
     after='Eb', glass_double=True, impact_vel=1.15)
for j, (b, ch, nx) in enumerate(seq(81, ['Eb', 'F', 'G', 'G'], 'G')):
    t = bar(b)
    if j == 0: crash(t, 0.6)
    if j == 3: drum_bar(t, 'A', 1.05, steps=(0, 8)); drum_bar(t, 'FILL', 1.05, steps=(8, 16), ramp=True)
    else: drum_bar(t, ('C', 'B', 'A')[j], 1.05)
    bass_bar(t, ch, nx, DROP_BASS[j], 1.0, c0=2600)
    supersaw(t, CH[ch][0], BAR, 0.55, cut=2600, a=0.02, d=0.4, s=0.9, r=0.25)
    choir(t, BAR * 0.97, CH[ch][2], 96, 'ah'); choir(t, BAR * 0.97, [k - 12 for k in ns(CH[ch][2])], 76, 'oo')
    arp_bar(t, ch, S16, 0.18, 2800, t1=t + BAR)
lead([(bar(81), 2, 'G5'), (bar(81, 2), 1, 'F5'), (bar(81, 3), 1, 'Eb5'), (bar(82), 2, 'F5'), (bar(82, 2), 1, 'G5'), (bar(82, 3), 1, 'A5'),
      (bar(83), 7.5, 'G5')], 0.45, 2800)
for t_, k in [(bar(81), 'G5'), (bar(82), 'F5'), (bar(83), 'B5')]: glass(t_, m(k), 0.3, 2.4, pan=0.65)

# IX. outro (bars 85-88): one last hit, the major chord rings out, the cell once more in major
impact(bar(85), 1.1)
supersaw(bar(85), 'G2 D3 G3 B3 D4', 3.5 * BAR, 0.5, cut=1600, a=0.01, d=3.0, s=0.4, r=1.5)
choir(bar(85), 3.6 * BAR, 'G3 B3 D4 G4', 74, 'ah'); choir(bar(85), 3.6 * BAR, 'G2 D3', 60, 'oo')
reese(bar(85), bar(88, 2), m('G1'), 0.7, cut=300, fin=0.02); drone(bar(85), DUR - 0.5, 'G1 D2', 0.35, cut=250, fin=0.5, fout=3.0)
for i, k in enumerate(ns(MOTIF_MAJ)): glass(bar(86) + i * B, k, 0.4, 3.0, pan=0.4 + 0.2 * (i % 2))

# =====================================================================================================
render_choir()
t = np.arange(N) / SR
for a, b_, names in GATES:                                             # hard stops before each drop
    g = np.ones(N); i, j = int(a * SR), int(b_ * SR); k = int(0.006 * SR)
    g[i:j] = 0; g[i - k:i] = np.linspace(1, 0, k); g[j:j + k] = np.linspace(0, 1, k)
    for nm in names: TR[nm][i - k:j + k] *= g[i - k:j + k, None]
sc = np.ones(N)                                                        # side-chain: everything breathes under the kick
for tk, v in KICKS:
    i = int(tk * SR); n = int(0.35 * SR); e = 1 - 0.45 * min(v, 1) * np.exp(-np.arange(n) / (0.11 * SR))
    sc[i:i + n] = np.minimum(sc[i:i + n], e[:max(0, min(n, N - i))])
for nm, depth in [('pad', 1.0), ('bass', 0.6), ('arp', 0.8), ('choir', 0.25), ('drone', 0.8), ('lead', 0.3)]:
    TR[nm] *= (1 - depth * (1 - sc))[:, None]
d = TR['drums']; d = sosfilt(butter(2, 12000, fs=SR, output='sos'), 0.6 * d + 0.55 * sat(d * 1.8, 2.5), axis=0)
TR['drums'] = shelf(peak(d, 120, 4.0), 55, -5, 'low')   # the reference's drums: boomy body, dark top

def hall(seed=7, rt=2.6, lp_hz=6500):
    g = np.random.default_rng(seed); nn = int(SR * rt * 1.3); tt = np.arange(nn) / SR
    h = g.standard_normal((nn, 2)) * np.exp(-6.91 * tt / rt)[:, None]; h[:int(0.02 * SR)] = 0
    h = sosfiltfilt(butter(2, lp_hz, fs=SR, output='sos'), h, axis=0); h = sosfiltfilt(butter(1, 150, btype='high', fs=SR, output='sos'), h, axis=0)
    return h / np.sqrt(np.sum(h ** 2) / 2)
HALL, ROOM = hall(7, 3.0), hall(11, 0.9, 8000)
def echo(x, dt=0.75 * B, fb=0.38, taps=5):
    y = x.copy(); cur = x; sh = int(dt * SR); sos = butter(1, 2800, fs=SR, output='sos')
    for i in range(taps):
        cur = sosfilt(sos, np.roll(cur, sh, axis=0)[:, ::-1], axis=0) * fb; cur[:sh] = 0; y = y + cur
    return y
LEVEL = {'drums': -10, 'bass': 0, 'pad': 3.5, 'lead': 1.5, 'stab': 3.5, 'glass': -0.5, 'arp': 1.5, 'choir': 10, 'fx': -6, 'drone': -13}
SEND = {'drums': (0.0, 0.35), 'bass': (0.0, 0.0), 'pad': (0.45, 0), 'lead': (0.4, 0), 'stab': (0.3, 0), 'glass': (0.55, 0), 'arp': (0.35, 0),
        'choir': (0.45, 0), 'fx': (0.3, 0), 'drone': (0.2, 0)}
mix = np.zeros((N, 2))
for nm in TRACKS:
    x = TR[nm] * 10 ** (LEVEL[nm] / 20)
    if nm in ('glass', 'lead', 'arp'): x = echo(x, fb=0.3 if nm == 'lead' else 0.38)
    hs, rs = SEND[nm]
    if hs: x = x + hs * 0.4 * fftconvolve(x, HALL, axes=0)[:N]
    if rs: x = x + rs * 0.4 * fftconvolve(x, ROOM, axes=0)[:N]
    TR[nm] = x; mix += x

# the reference's stem proportions, checked in the drops (RMS dB over the drums; reference: bass +3.3, rest +5.7)
db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
for name, (b0, b1) in {'drop 17-32': (17, 33), 'drop 49-64': (49, 65), 'drop 73-84': (73, 85)}.items():
    s = slice(int(bar(b0) * SR), int(bar(b1) * SR)); dr = db(TR['drums'][s])
    rest = sum(TR[k][s] for k in TRACKS if k not in ('drums', 'bass', 'choir'))
    print(f'{name}: drums {dr:5.1f} dBFS, bass {db(TR["bass"][s]) - dr:+4.1f}, rest {db(rest) - dr:+4.1f}, choir {db(TR["choir"][s]) - dr:+4.1f}')
del TR

mix = shelf(shelf(mix, 60, -2, 'low'), 1500, 2, 'high')              # tilt toward the reference's balance (measured)
mix *= 0.9 / (np.max(np.abs(mix)) + 1e-9)
rms = np.sqrt(lfilter([1 - np.exp(-1 / (0.05 * SR))], [1, -np.exp(-1 / (0.05 * SR))], mix.mean(1) ** 2) + 1e-12)
gr = np.minimum(0, (-20 - 20 * np.log10(rms)) * (1 - 1 / 3)); gr = lfilter([1 - np.exp(-1 / (0.15 * SR))], [1, -np.exp(-1 / (0.15 * SR))], gr)
mix = mix * 10 ** (gr / 20)[:, None]; pk = np.max(np.abs(mix)); mix = sat(mix / pk * 1.2, 1.3) * pk / 1.2
mix *= np.clip(t / 0.3, 0, 1)[:, None] * np.clip((DUR - t) / 6.0, 0, 1)[:, None] ** 1.5
# the song's shape, set after the bus compressor so the quiet sections stay quiet (dB at bar positions)
SHAPE = [(1, -9), (5, -7), (8.75, -5.5), (9, -3.5), (16.75, -1.5), (17, 0), (32.99, 0), (33, -5.5), (40.99, -4.5), (41, -4.5),
         (48.75, -2), (49, 0), (84.99, 0), (85.5, 0), (87, -2), (BARS + 1, -2)]
mix *= 10 ** (np.interp(t, [bar(1) + (b - 1) * BAR for b, _ in SHAPE], [g for _, g in SHAPE]) / 20)[:, None]

# master: gain, then a look-ahead true-peak limiter, toward the reference's wall
def tp_env(x):
    up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1); return up[:len(x) * 4].reshape(-1, 4).max(1)
def limit(x, ceil_db, look=0.004, rel=0.15, blk=32):
    c = 10 ** (ceil_db / 20); nb = -(-len(x) // blk); pk = np.pad(tp_env(x), (0, nb * blk - len(x))).reshape(nb, blk).max(1)
    need = np.minimum(1, c / (pk + 1e-12)); L = max(1, int(look * SR / blk))
    need = minimum_filter1d(need, 2 * L + 3); g = np.empty(nb); cur = 1.0; ar = np.exp(-blk / (rel * SR))
    for i in range(nb):
        cur = need[i] if need[i] < cur else need[i] + (cur - need[i]) * ar; g[i] = cur
    g = uniform_filter1d(g, 2 * L + 1); gs = np.interp(np.arange(len(x)), np.arange(nb) * blk + blk / 2, g)
    return x * gs[:, None], gs
meter = pyln.Meter(SR); gain_db = TARGET_LUFS - meter.integrated_loudness(mix)
for it in range(4):
    out, gs = limit(mix * 10 ** (gain_db / 20), CEIL_DB)
    lu = meter.integrated_loudness(out); gain_db += TARGET_LUFS - lu
    if abs(TARGET_LUFS - lu) < 0.1: break
red = -20 * np.log10(gs + 1e-12)
print(f'master {lu:.1f} LUFS; limiter over 3 dB on {(red > 3).mean() * 100:.1f}% of samples, over 6 dB on {(red > 6).mean() * 100:.2f}%, max {red.max():.1f} dB')
sf.write(os.path.join(OUT, 'dvmn_style.wav'), out.astype(np.float32), SR, subtype='PCM_24')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'dvmn_style.wav'), '-c:a', 'aac', '-b:a', '256k',
                os.path.join(OUT, 'dvmn_style.m4a')], check=True)
print('wrote out/dvmn_style.wav and out/dvmn_style.m4a,', round(DUR, 2), 's')
