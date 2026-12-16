#!/usr/bin/env python3
"""A second score for Crownfall: Princes Without Kingdoms, written in code in the manner of Kensuke Ushio's
"D.V.M.N. -Theme From 'DEVILMAN crybaby'-" (the author's reference, 16 December 2026). Original notes; nothing of
Ushio's melody, bass line or chord order is used.

What the reference is made of, measured here on Apple's official 30 s preview (tempo by beat tracking, Demucs stems,
pitch tracking on the bass, chroma on the rest, spectrograms; Whisper on the voice stem found no words):
  * about 99 BPM, mastered as a wall (-12 dBFS RMS every second, most energy 60-250 Hz);
  * chopped, syncopated breakbeat drums on a 16th grid, saturated;
  * a distorted sub-bass pumping in octave eighths that creeps by semitones around G;
  * dark minor/modal harmony on sustained synths; a wordless "ah" choir enters on top.

This score keeps the film's grid (96 BPM, one beat 0.625 s = 15 frames, 48 bars = 120 s), its call D4 A4 E4 with
beat four left for the answer G, and its landmarks: the bulb (48.75), "the beat" (53.1-55.5), the full call (90) with
beat four empty, the held chord cut dead at 95.0, silence to 105, and the last call answered by his hum at 117.375.
Key G minor (dorian on the call), the answer chord G major.

Everything is synthesised with numpy (PolyBLEP saws, FM bells, synthesised drums, noise risers) except the choir,
which is FluidR3's "Choir Aahs" and "Voice Oohs" played by FluidSynth. Lowered under every voice in the cut, as the
first score is. Output: out/score_dvmn/crownfall_score_dvmn.wav, _unducked.wav, and stems/.
Free and local:  /root/leonxlnx/earshot/.venv/bin/python tools/compose_score_dvmn.py"""
import os, re, ast, subprocess, numpy as np, soundfile as sf, mido
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, lfilter
from scipy.ndimage import binary_closing
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(HERE, *a)
OUT = P('out/score_dvmn'); STEMS = os.path.join(OUT, 'stems'); os.makedirs(STEMS, exist_ok=True)
SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; SR = 48000; DUR = 120.0; B = 0.625; S16 = B / 4; N = int(DUR * SR)
rng = np.random.default_rng(666)
BRIGHT = 1.7      # synth filters opened toward the reference's mid-range
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def m(n):
    s = re.match(r'([A-G])([#b]?)(-?\d)', n); return 12 * (int(s[3]) + 1) + NOTE[s[1]] + {'#': 1, 'b': -1, '': 0}[s[2]]
def ns(s): return [m(x) for x in s.split()] if isinstance(s, str) else list(s)
def hz(k): return 440.0 * 2 ** ((k - 69) / 12)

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

# ---------------- instruments ----------------
def bass(t, k, dur, vel=1.0, c0=1600, c1=380, drive=2.4):
    """distorted sub: sine + two detuned saws through a plucked low-pass, saturated"""
    n = int((dur + 0.03) * SR); f = hz(k); tt = np.arange(n) / SR
    mid = lp((saw(f * 1.005, n) + saw(f * 0.995, n) + 0.4 * saw(f * 2.003, n)) / 2.4, c1 + (c0 - c1) * np.exp(-tt / 0.09), q=1.3)
    y = sat((0.75 * sine(f, n) + 0.95 * mid) * adsr(n, 0.003, 0.14, 0.6, 0.03) * vel, drive) * 0.55
    add('bass', t, y)
def reese(t0, t1, k, vel=1.0, cut=380, lfo=0.25):
    """a held, slowly beating distorted bass"""
    n = int((t1 - t0) * SR); f = hz(k); tt = np.arange(n) / SR
    x = (saw(f * 1.007, n) + saw(f * 0.993, n) + 0.8 * sine(f, n)) / 2.5
    x = lp(x, cut * (1 + 0.5 * np.sin(2 * np.pi * lfo * tt)), q=1.1)
    e = np.minimum(1, tt / 0.6) * np.minimum(1, (t1 - t0 - tt) / 0.4)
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
def lead(phrase, vel=0.5, cut=2400, track='lead'):
    """a mournful legato saw lead with glide and delayed vibrato: phrase = [(t, beats, note), ...]"""
    t0 = phrase[0][0]; t1 = phrase[-1][0] + phrase[-1][1] * B; n = int((t1 - t0 + 0.6) * SR); tt = np.arange(n) / SR + t0
    st = np.zeros(n); amp = np.zeros(n); since = np.zeros(n)
    for ta, bt, k in phrase:
        sel = tt >= ta; st[sel] = m(k) if isinstance(k, str) else k; since[sel] = tt[sel] - ta
        a = np.clip((tt - ta) / 0.05, 0, 1) * (tt >= ta); end = ta + bt * B
        a = a * np.where(tt < end, 1.0, np.exp(-(tt - end) / 0.12)); amp = np.maximum(amp, a)
    g = np.exp(-1 / (0.045 * SR)); st = lfilter([1 - g], [1, -g], st, zi=[st[0] * g])[0]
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
    n = int(0.6 * SR); tt = np.arange(n) / SR; f = 43 + 115 * np.exp(-tt / 0.032) + 40 * np.exp(-tt / 0.004)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.3)
    click = lp(noise(n), 9000, kind='high') * np.exp(-tt / 0.003) * 0.35
    return sat(body + click, 2.2) * vel
def k_snare(vel=1.0):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    tone = (0.6 * np.sin(2 * np.pi * 188 * tt) + 0.3 * np.sin(2 * np.pi * 336 * tt)) * np.exp(-tt / 0.06)
    nz = bandf(noise(n), 900, 6500) * np.exp(-tt / 0.15)
    return sat(tone + 1.1 * nz, 2.6) * vel
def k_hat(vel=1.0, open_=False):
    n = int((0.35 if open_ else 0.08) * SR); tt = np.arange(n) / SR
    met = sum(np.sign(np.sin(2 * np.pi * f * tt)) for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)) / 6
    x = lp(lp(0.6 * noise(n) + met, 7000, kind='high'), 15000) * np.exp(-tt / (0.2 if open_ else 0.028))
    return x * vel * 0.5
def k_crash(vel=1.0, dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    L = lp(noise(n), 3200, kind='high'); R = lp(noise(n), 3200, kind='high')
    e = np.exp(-tt / 0.9) * (1 - np.exp(-tt / 0.001)); return np.stack([L * e, R * e], 1) * vel * 0.5
def k_boom(vel=1.0, dur=3.0):
    n = int(dur * SR); tt = np.arange(n) / SR; f = 30 + 32 * np.exp(-tt / 0.4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 1.1) + lp(noise(n), 180) * np.exp(-tt / 0.08) * 0.6
    return sat(x, 1.6) * vel
def tick(t, vel=0.1, pan=None):
    n = int(0.05 * SR); tt = np.arange(n) / SR; f = rng.choice([1800, 2400, 3100, 4200, 5600])
    y = np.sin(2 * np.pi * f * tt + 2.5 * np.sin(2 * np.pi * f * 1.41 * tt)) * np.exp(-tt / 0.008) * vel
    add('fx', t, y, rng.uniform(0.15, 0.85) if pan is None else pan)

KICKS = []      # (time, weight) of the full kicks, for the side-chain
PAT = {         # 16 steps a bar: X hit, x ghost, o open hat
 'A':     {'K': 'X.....X...X.....', 'S': '....X..x.x..X...', 'H': 'X.x.X.x.XxX.x.Xx'},
 'B':     {'K': 'X.X.......X..x..', 'S': '....X..x....X.xx', 'H': 'X.x.X.x.X.x.XoX.'},
 'HALF':  {'K': 'X.........X.....', 'S': '........X.......', 'H': 'x.x.x.x.x.x.x.x.'},
 'HALFB': {'K': 'X......X..X.....', 'S': '........X..x....', 'H': 'x.xxx.x.x.xxx.x.'},
 'FILL':  {'K': 'X.....X.X.......', 'S': '....X..xX.xXXXXX', 'H': 'X.x.X.x.........'},
 'DRIVE': {'K': 'X..X..X...X..X..', 'S': '....X..x....X..x', 'H': 'XxXxXxXxXxXxXxXx'},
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
def impact(t, vel=1.0):
    add('fx', t, k_boom(vel)); add('fx', t, k_crash(vel * 0.5)); hit(t, 'K', 'X', vel)

# ---------------- choir (FluidSynth) ----------------
CHOIR = []      # (t, dur, keys, vel)
def choir(t, d, keys, vel=60): CHOIR.append((t, d, ns(keys), vel))
def render_choir():
    mf = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mf.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=625000)); msgs = []
    for c, prog, cents in [(0, 52, 0), (1, 53, -6)]:
        msgs += [(0, 0, mido.Message('program_change', channel=c, program=prog)),
                 (0, 1, mido.Message('control_change', channel=c, control=91, value=0)),
                 (0, 1, mido.Message('control_change', channel=c, control=93, value=0)),
                 (0, 2, mido.Message('pitchwheel', channel=c, pitch=int(cents / 200 * 8191)))]
        for t, d, keys, v in CHOIR:
            for k in keys:
                vv = int(np.clip(v + rng.normal(0, 3) - (8 if c else 0), 1, 127))
                msgs += [(t, 4, mido.Message('note_on', channel=c, note=k, velocity=vv)), (t + d, 3, mido.Message('note_off', channel=c, note=k, velocity=0))]
    msgs.sort(key=lambda x: (x[0], x[1])); last = 0
    for t, _, msg in msgs:
        tick_ = int(round(t / B * 960)); msg.time = tick_ - last; last = tick_; tr.append(msg)
    mid = os.path.join(STEMS, 'choir.mid'); wav = os.path.join(STEMS, 'choir_dry.wav'); mf.save(mid)
    subprocess.run(['fluidsynth', '-ni', '-q', '-g', '0.6', '-r', str(SR), '-R', '0', '-C', '0', '-o', 'audio.file.format=float',
                    '-F', wav, SF2, mid], check=True, capture_output=True)
    x, _ = sf.read(wav, always_2d=True); os.remove(wav); TR['choir'] += np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]

# ---------------- harmony ----------------
#        pad voicing          bass root   choir
CH = {'Gm': ('G3 Bb3 D4 F4', 'G1', 'G3 Bb3 D4'), 'Eb': ('G3 Bb3 Eb4', 'Eb2', 'Bb3 Eb4 G4'), 'Cm': ('G3 C4 Eb4', 'C2', 'G3 C4 Eb4'),
      'D': ('F#3 A3 D4', 'D2', 'A3 D4 F#4'), 'Dsus': ('G3 A3 D4', 'D2', 'A3 D4 G4'), 'Ab': ('Ab3 C4 Eb4', 'Ab1', 'Ab3 C4 Eb4'),
      'G': ('G3 B3 D4', 'G1', 'B3 D4 G4'), 'D5': ('A3 D4 E4', 'D2', 'A3 D4'), 'Gm9': ('G3 Bb3 D4 A4', 'G1', 'G3 Bb3 D4')}
GALLOP = 'L.LHL.LHL.LHL.HL'; EIGHTS = 'L.H.L.H.L.H.L.H.'; QUART = 'L...L...L...L...'
def bass_bar(t0, root, nxt=None, pat=GALLOP, vel=1.0, c0=1600, length=1.0, drive=2.4):
    r = m(CH[root][1]); nx = m(CH[nxt][1]) if nxt else r; hits = [i for i, c in enumerate(pat) if c != '.']
    for i, s in enumerate(hits):
        k = r + (12 if pat[s] == 'H' else 0)
        if s == hits[-1] and nx != r: k = nx + (1 if nx < r else -1)          # creep in by a semitone
        gap = (hits[i + 1] if i + 1 < len(hits) else len(pat)) - s
        bass(t0 + s * S16 + (0.012 if s % 2 else 0), k, gap * S16 * 0.88 * length, vel, c0, drive=drive)
def arp_bar(t0, chord, step=S16, vel=0.35, c0=3200, up=0, t1=None):
    keys = ns(CH[chord][0]) + [k + 12 for k in ns(CH[chord][0])[:2]]; order = keys + keys[-2:0:-1]; i = 0; t = t0
    while t < (t1 or t0 + 2.5) - 1e-6:
        pluck(t, order[i % len(order)] + up, vel * (1.15 if i % 4 == 0 else 1), 0.3 + 0.4 * (i % 2), c0); t += step; i += 1

# =====================================================================================================
# I. the call (0-30)
drone(0.0, 14.2, 'G1 D2', 0.4, cut=320, fin=3.0, fout=0.8)
for t in np.arange(2.5, 13.75, S16):
    if rng.random() < 0.38: tick(t, 0.05 + 0.04 * rng.random())
for i, k in enumerate(ns('D4 A4 E4')):                                 # on the amber pulse
    glass(0.60 + i * B, k, 0.55); glass(0.60 + i * B, k + 12, 0.18, pan=0.7)
for i, k in enumerate(ns('G3 D4 A4 Bb4 D5 A4 Bb4 A4 G3 D4 A4 Bb4 D5 A4 F4 D4')):   # Korvenia: a muffled music box
    glass(5.0 + i * B / 2, k, 0.22, 1.6, pan=0.35 + 0.3 * (i % 2))
for i, k in enumerate(ns('D4 A4 E4')): glass(10.0 + i * B, k, 0.6)    # Solforiz: the call
for i, k in enumerate(ns('D4 A4')): glass(12.5 + i * B, k, 0.5)       # ...and it breaks off
# Aethelgard: Eb Cm D, the bass wakes, distant war drums
for t, ch, nx in [(13.75, 'Eb', 'Eb'), (15.0, 'Eb', 'Cm'), (16.25, 'Cm', 'Cm'), (17.5, 'Cm', 'D'), (18.75, 'D', 'Gm')]:
    bass_bar(t, ch, nx, EIGHTS[:8], 0.7, c0=500 + 60 * (t - 13.75))
    choir(t, 1.25, CH[ch][2], 50)
supersaw(13.75, CH['Eb'][0], 2.5, 0.35, cut=900, a=0.8, r=0.5); supersaw(16.25, CH['Cm'][0], 2.5, 0.35, cut=1000, a=0.4, r=0.5)
supersaw(18.75, CH['D'][0], 1.25, 0.4, cut=1300, a=0.2, r=0.3)
drum_bar(15.0, 'HALF', 0.55, ('low', 700), lanes='KS'); drum_bar(17.5, 'HALF', 0.62, ('low', 900), lanes='KS')   # distant war drums
reverse_crash(20.0, 1.25, 0.35)
# the tender theme: Gm Gm Eb Cm
impact(20.0, 0.5)
for t, ch, nx in [(20.0, 'Gm', 'Gm'), (22.5, 'Gm', 'Eb'), (25.0, 'Eb', 'Cm'), (27.5, 'Cm', 'Dsus')]:
    bass_bar(t, ch, nx, EIGHTS, 0.75, c0=900); arp_bar(t, ch, S16, 0.22, 2200)
    supersaw(t, CH[ch][0], 2.5, 0.32, cut=1400, a=0.3, r=0.6); choir(t, 2.5, CH[ch][2], 46)
    drum_bar(t, 'HALFB', 0.5, ('low', 2500), lanes='KS'); drum_bar(t, 'HALFB', 0.3, None, lanes='H')
lead([(22.5, 1, 'D4'), (23.125, 1, 'A4'), (23.75, 1, 'E4'), (24.375, 1, 'G4'), (25.0, 2, 'F4'), (26.25, 1, 'Eb4'),
      (26.875, 1, 'D4'), (27.5, 1, 'Bb3'), (28.125, 1, 'D4'), (28.75, 2.4, 'C4')], 0.45, 2000)
for t, k in [(22.5, 'D4'), (23.125, 'A4'), (23.75, 'E4'), (24.375, 'G4')]: glass(t, m(k) - 12, 0.25, 2.0)

# II. the wait (30-65)
supersaw(30.0, CH['Dsus'][0], 5.0, 0.3, cut=1100, a=1.2, r=1.0); choir(30.0, 5.0, CH['Dsus'][2], 48)
reese(30.0, 35.4, m('D2'), 0.7, cut=260); glass(30.0, m('D5'), 0.3, 3.0)
for i, t in enumerate(np.arange(35.0, 46.25 - 1e-6, B)):              # the heartbeat
    hit(t, 'K', 'X', 0.35 + 0.035 * i, ('low', 500 + 60 * i))
bass_bar(35.0, 'D', 'D', EIGHTS, 0.55, c0=320); bass_bar(37.5, 'D', 'D', EIGHTS, 0.6, c0=380)
bass_bar(40.0, 'D', 'D', EIGHTS, 0.65, c0=450); bass_bar(42.5, 'D', 'D', EIGHTS, 0.7, c0=520); bass_bar(45.0, 'D', 'D', EIGHTS[:4], 0.75, c0=600)
supersaw(35.0, 'D3 G3 Bb3', 5.0, 0.28, cut=800, a=1.0, r=0.5); supersaw(40.0, 'D3 F#3 A3', 6.25, 0.3, cut=900, a=0.6, r=0.2)
glass(40.0, m('D5'), 0.6, 4.0); pluck(41.25, m('A4'), 0.55, 0.65, 1800, dec=0.9); lead([(42.5, 5, 'E4')], 0.35, 1400)   # one note from each world
riser(42.5, 46.25, 0.25)
for i, k in enumerate(ns('D4 A4 E4')):                                 # the call
    t = 46.25 + i * B; glass(t, k, 0.75, 1.5); glass(t, k + 12, 0.35, 1.2, pan=0.7)
    supersaw(t, [k, k + 12], 0.5, 0.55, cut=4000, a=0.005, d=0.15, s=0.5, r=0.2, track='stab'); choir(t, 0.55, [k], 70)
    bass(t, m('D2'), 0.5, 0.9, 1800); hit(t, 'K', 'X', 0.8)
reverse_crash(48.75, 0.62, 0.6)                                        # a beat of air, sucked in
impact(48.75, 1.0)                                                     # the bulb
drum_bar(48.75, 'DRIVE', 1.0, steps=(0, 8))
bass_bar(48.75, 'Gm', 'Gm', GALLOP[:8], 1.0, c0=2600)
supersaw(48.75, 'G2 D3 G3 D4 A4 Bb4 D5', 1.25, 0.9, cut=3800, a=0.005, d=0.4, s=0.85, r=0.05, track='stab')
choir(48.75, 1.25, 'G3 D4 Bb4 D5', 100)
GATES = [(48.75, 50.0, ['drums', 'bass', 'stab', 'choir', 'arp'])]   # everything with the bulb dies at 50
drone(50.0, 53.4, 'G1', 0.5, cut=140, fin=0.05, fout=0.5)
for t in np.arange(50.6, 53.0, S16):
    if rng.random() < 0.3: tick(t, 0.04)
drum_bar(53.125, 'A', 0.7, ('band', (250, 4500)), sc=False)         # "the beat", small and dry, to "Places?"
for i, k in enumerate(ns('D4 A4 E4 A4 ' * 4)):
    t = 53.125 + i * B / 2
    if t < 55.5: pluck(t, k, 0.3, 0.4 + 0.2 * (i % 2), 1600)
GATES.append((53.0, 55.5, ['drums', 'arp']))
supersaw(56.25, CH['Eb'][0], 1.25, 0.26, cut=700, a=0.6, r=0.5); supersaw(57.5, CH['Cm'][0], 2.5, 0.26, cut=700, a=0.5, r=0.6)   # after "Places?"
bass(56.25, m('Eb2'), 1.25, 0.45, 400); bass(57.5, m('C2'), 2.4, 0.5, 400)
impact(60.0, 0.55)                                                     # the families of the fallen
reese(60.0, 65.2, m('G1'), 0.85, cut=320, lfo=0.2); drone(60.0, 65.2, 'D2 G2', 0.35, cut=400, fin=1.0, fout=0.3)
choir(60.0, 5.0, 'G3 D4', 55); choir(61.25, 3.75, 'Bb3', 45)

# III. the answer (65-95)
opening = lambda t: ('low', 500 * (2600 / 500) ** np.clip((t - 65) / 5, 0, 1))
drum_bar(65.0, 'HALFB', 0.5, opening); drum_bar(67.5, 'A', 0.55, opening)
bass_bar(65.0, 'Cm', 'Eb', EIGHTS, 0.8, c0=1100); bass_bar(67.5, 'Eb', 'D', GALLOP, 0.85, c0=1400)
arp_bar(65.0, 'Cm', B / 2, 0.3, 2400); arp_bar(67.5, 'Eb', S16, 0.3, 2800)
supersaw(65.0, CH['Cm'][0], 2.5, 0.5, cut=1500, a=0.2); supersaw(67.5, CH['Eb'][0], 2.5, 0.55, cut=1900, a=0.1)
choir(65.0, 2.5, CH['Cm'][2], 52); choir(67.5, 2.5, CH['Eb'][2], 58)
drone(70.0, 73.9, 'D3 A3', 0.3, cut=600, fin=0.3, fout=0.4); reese(70.0, 73.9, m('D2'), 0.45, cut=200)   # room for his hums
for i, k in enumerate(ns('G2 D3 G3 B3 D4 G4')): glass(73.65 + i * 0.05, k, 0.22, 3.5, pan=0.3 + 0.08 * i)   # her G blooms, under her hum
supersaw(73.65, CH['G'][0], 3.85, 0.3, cut=1400, a=1.2, r=0.5); choir(74.9, 2.6, CH['G'][2], 52)
bass(73.65, m('G1'), 3.8, 0.5, 500)
lead([(75.0, 1, 'B4'), (75.625, 1, 'D5'), (76.25, 2, 'E5'), (77.5, 1, 'Eb5'), (78.125, 1, 'D5'), (78.75, 1, 'Eb5'), (79.375, 4, 'F5')], 0.5, 2600)
supersaw(77.5, CH['Eb'][0], 2.5, 0.45, cut=2400, a=0.1); choir(77.5, 2.5, CH['Eb'][2], 66)
bass_bar(77.5, 'Eb', 'Cm', GALLOP, 0.9, c0=1600); drum_bar(77.5, 'HALF', 0.8, steps=(0, 12)); drum_bar(77.5, 'FILL', 0.85, steps=(12, 16), ramp=True)
under = ('low', 1700)                                                  # the throne room and the theatre: drums kept out of the voices
for t, ch, nx in [(80.0, 'Cm', 'Ab'), (82.5, 'Ab', 'Eb'), (85.0, 'Eb', 'D')]:
    bass_bar(t, ch, nx, GALLOP, 0.85, c0=1500); drum_bar(t, 'HALFB', 0.55, under)
    supersaw(t, CH[ch][0], 2.5, 0.42, cut=2000, a=0.1); choir(t, 2.5, CH[ch][2], 62); arp_bar(t, ch, S16, 0.22, 2200)
drum_bar(87.5, 'A', 0.8, steps=(0, 12)); drum_bar(87.5, 'FILL', 0.9, steps=(12, 16), ramp=True)   # the laugh
bass_bar(87.5, 'D', 'D', GALLOP, 0.95, c0=2200); supersaw(87.5, CH['D'][0], 2.5, 0.5, cut=3000, a=0.05); choir(87.5, 2.5, CH['D'][2], 74)
for i, k in enumerate(ns('D4 A4 E4')): glass(87.5 + i * B, k + 12, 0.45, 1.2); lead([(87.5 + i * B, 0.9, k + 12)], 0.4, 3200)
riser(87.5, 90.0, 0.15, 400, 10000)
for i, k in enumerate(ns('D4 A4 E4')):                                 # the full call; beat four empty
    t = 90.0 + i * B; impact(t, 0.9); hit(t, 'S', 'X', 1.0)
    supersaw(t, [k - 24, k - 12, k, k + 12], 0.6, 1.0, cut=4200, a=0.003, d=0.25, s=0.85, r=0.12, track='stab')
    choir(t, 0.6, [k - 12, k, k + 12], 112); glass(t, k + 12, 0.6, 1.0); bass(t, m('D2'), 0.58, 1.1, 3000, drive=3.0)
GATES.append((90.0, 91.875, ['bass', 'stab', 'choir', 'drums', 'glass']))
impact(92.5, 1.1)                                                      # one held chord, unanswered (D, not G)
supersaw(92.5, 'D2 A2 D3 A3 D4 E4 A4 D5 E5', 2.5, 1.0, cut=3800, a=0.01, d=1.0, s=0.9, r=0.05, track='stab')
choir(92.5, 2.5, 'D4 A4 E5', 112); reese(92.5, 95.0, m('D2'), 1.0, cut=900); bass_bar(92.5, 'D', 'D', GALLOP, 1.0, c0=3000, drive=3.0)
drum_bar(92.5, 'DRIVE', 1.05, steps=(0, 12)); roll(94.375, 95.0, S16 / 2, 0.6, 1.2); riser(92.5, 95.0, 0.16, 500, 11000)

# IV. the return (95-120)
choir(105.0, 12.4, 'A4 D5', 40); supersaw(105.0, 'D4 A4', 12.4, 0.2, cut=700, a=3.0, r=1.0)
add('fx', 105.0, lp(noise(int(14 * SR)), 3000) * 0.012 * np.minimum(1, np.arange(int(14 * SR)) / (3 * SR)))
drone(111.75, 117.6, 'D2', 0.45, cut=150, fin=1.5, fout=0.4)
for i, k in enumerate(ns('D4 A4 E4')):                                 # the call, soft; beat four is his hum
    glass(115.5 + i * B, k + 12, 0.35, 2.5); glass(115.5 + i * B, k, 0.4, 2.8)
supersaw(117.375, CH['G'][0], 2.7, 0.3, cut=1200, a=0.4, r=0.4); choir(117.375, 2.6, CH['G'][2], 46)
for i, k in enumerate(ns('G2 D3 B3 G4')): glass(117.45 + i * 0.06, k, 0.3, 2.6)
bass(117.375, m('G1'), 2.6, 0.5, 300)

# =====================================================================================================
render_choir()
t = np.arange(N) / SR
for a, b, names in GATES:                                              # hard stops
    g = np.ones(N); i, j = int(a * SR), int(b * SR); k = int(0.008 * SR)
    g[j:j + int(0.6 * SR)] = 0; g[j - k:j] *= np.linspace(1, 0, k)
    nxt = j + int(0.6 * SR)
    for nm in names: TR[nm][j - k:nxt] *= g[j - k:nxt, None]
# side-chain: pads, bass, arp and choir breathe under the kick
sc = np.ones(N)
for tk, v in KICKS:
    i = int(tk * SR); n = int(0.35 * SR); e = 1 - 0.45 * min(v, 1) * np.exp(-np.arange(n) / (0.11 * SR))
    sc[i:i + n] = np.minimum(sc[i:i + n], e[:max(0, min(n, N - i))])
for nm, depth in [('pad', 1.0), ('bass', 0.6), ('arp', 0.8), ('choir', 0.5), ('drone', 0.8)]:
    TR[nm] *= (1 - depth * (1 - sc))[:, None]
# drum bus: saturated and squeezed, as the reference's drums are
d = TR['drums']; TR['drums'] = sosfilt(butter(2, 8000, fs=SR, output='sos'), 0.6 * d + 0.55 * sat(d * 1.8, 2.5), axis=0)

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
LEVEL = {'drums': -10, 'bass': -2, 'pad': 2, 'lead': 0, 'stab': 3, 'glass': -2, 'arp': 0, 'choir': 7, 'fx': -6, 'drone': -13}   # set against the reference's proportions
SEND = {'drums': (0.0, 0.35), 'bass': (0.0, 0.0), 'pad': (0.45, 0), 'lead': (0.4, 0), 'stab': (0.3, 0), 'glass': (0.55, 0), 'arp': (0.35, 0),
        'choir': (0.6, 0), 'fx': (0.3, 0), 'drone': (0.2, 0)}
mix = np.zeros((N, 2))
for nm in TRACKS:
    x = TR[nm] * 10 ** (LEVEL[nm] / 20)
    if nm in ('glass', 'lead', 'arp'): x = echo(x, fb=0.3 if nm == 'lead' else 0.38)
    hs, rs = SEND[nm]
    if hs: x = x + hs * 0.4 * fftconvolve(x, HALL, axes=0)[:N]
    if rs: x = x + rs * 0.4 * fftconvolve(x, ROOM, axes=0)[:N]
    TR[nm] = x; mix += x
    sf.write(os.path.join(STEMS, nm + '.flac'), np.clip(x, -1, 1), SR, subtype='PCM_24')
    print(f'{nm:6s} rms {20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12):6.1f} dBFS  peak {20 * np.log10(np.max(np.abs(x)) + 1e-12):5.1f}')

# glue: a slow bus compressor (3:1 above -20 dBFS RMS) and a little saturation, toward the reference's wall
def shelf(x, f0, gain_db, kind):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; c, sn = np.cos(w), np.sin(w); al = sn / 2 * np.sqrt(2); sA = 2 * np.sqrt(A) * al
    if kind == 'low':
        bb = [A * ((A + 1) - (A - 1) * c + sA), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sA)]
        aa = [(A + 1) + (A - 1) * c + sA, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sA]
    else:
        bb = [A * ((A + 1) + (A - 1) * c + sA), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sA)]
        aa = [(A + 1) - (A - 1) * c + sA, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sA]
    return lfilter(np.array(bb) / aa[0], np.array(aa) / aa[0], x, axis=0)
mix = shelf(shelf(mix, 70, -4, 'low'), 1500, 4, 'high')               # tilt toward the reference's balance (measured)
mix *= 0.9 / (np.max(np.abs(mix)) + 1e-9)
rms = np.sqrt(lfilter([1 - np.exp(-1 / (0.05 * SR))], [1, -np.exp(-1 / (0.05 * SR))], mix.mean(1) ** 2) + 1e-12)
gr = np.minimum(0, (-20 - 20 * np.log10(rms)) * (1 - 1 / 3)); gr = lfilter([1 - np.exp(-1 / (0.15 * SR))], [1, -np.exp(-1 / (0.15 * SR))], gr)
mix = mix * 10 ** (gr / 20)[:, None]; pk = np.max(np.abs(mix)); mix = sat(mix / pk * 1.2, 1.3) * pk / 1.2

# silence after the dead cut at 95.0 until 105; fade to black at 120
gate = np.ones(N); gate[(t >= 95.0) & (t < 105.0)] = 0
cut = (t >= 94.995) & (t < 95.0); gate[cut] = np.linspace(1, 0, cut.sum())
gate *= np.clip((t - 105.0) / 3.0, 0, 1) * (t >= 105) + (t < 95.0); gate *= np.clip((120.0 - t) / 0.8, 0, 1)

# make room for every voice in the cut (as tools/compose_score.py does, deeper: this score is denser)
SH = ast.literal_eval(re.search(r'SHOTS=(\[.*?\])\n', open(P('tools/assemble.py')).read(), re.S)[1])
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l for l in r.splitlines() if l.strip().startswith('I:')][-1].split()[1])
lev = {'KW1': 6.0}
for tk in {s[3] for s in SH} - {'KW1'}: lev[tk] = -24.0 - lufs(P('out/takes_audio', tk + '.wav'))
voice = np.zeros(N)
for s, st, fr, tk, a, b in SH:
    f = P('out/takes_audio', tk + '_voice.wav')
    if not os.path.exists(f): continue
    L = fr / 24; off = min(3 / 24, max(0, (b - a) - L)) if a > 0 else 0
    x, _ = sf.read(f, always_2d=True); x = x.mean(1); i0 = int((a + off) * SR); seg = x[i0:i0 + int(L * SR)]
    voice[int(st / 24 * SR):int(st / 24 * SR) + len(seg)] = seg * 10 ** (lev[tk] / 20)
hop = SR // 50; fr_db = np.array([20 * np.log10(np.sqrt(np.mean(voice[i:i + hop] ** 2)) + 1e-9) for i in range(0, N, hop)])
sm = np.convolve(fr_db, np.ones(15) / 15, mode='same')
duck_db = np.interp(sm, [-50, -42, -34], [0, -4, -14])
duck_db = np.where(binary_closing(duck_db < -8, structure=np.ones(int(0.6 * 50))), np.minimum(duck_db, -14), duck_db)
ft = np.arange(len(duck_db)) / 50; duck_db[(ft >= 89.6) & (ft < 95.0)] = 0
d = np.zeros_like(duck_db); cur = 0.0; lead_ = np.concatenate([duck_db[20:], np.zeros(20)])         # down 0.4 s ahead of a line
for i, target in enumerate(np.minimum(duck_db, lead_)): cur += (target - cur) / (6 if target < cur else 50); d[i] = cur
d = d * (1 - np.clip((ft - 89.3) / 0.5, 0, 1) * (ft < 95.0))
duck = 10 ** (np.interp(t, np.arange(len(d)) * hop / SR, d) / 20); np.save(os.path.join(STEMS, 'duck_db.npy'), d)
out = mix * (gate * duck)[:, None]; out *= 0.5 / (np.max(np.abs(out)) + 1e-9)
sf.write(os.path.join(OUT, 'crownfall_score_dvmn.wav'), out.astype(np.float32), SR, subtype='FLOAT')
alone = mix * gate[:, None]; alone *= 0.5 / (np.max(np.abs(alone)) + 1e-9)
sf.write(os.path.join(OUT, 'crownfall_score_dvmn_unducked.wav'), alone.astype(np.float32), SR, subtype='FLOAT')
print('lowered under voices', round((d < -4).mean() * 100, 1), '% of the film; wrote out/score_dvmn/crownfall_score_dvmn.wav')
