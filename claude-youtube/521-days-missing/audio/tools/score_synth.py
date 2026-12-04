#!/usr/bin/env python3
"""The working score, synthesised here for free: a bed so the first cut is not silent. Not the film's real score.

    <python with numpy> audio/tools/score_synth.py [cue ...]     -> audio/score/<cue>.flac (48 kHz, 24-bit, stereo)

Everything is made from sine partials in numpy (no samples, no models), in tune at A = 440, with one synthetic room
(a stereo decaying-noise impulse, RT about 2.6 s, darker as it decays) by FFT convolution. Instruments:
  felt piano   additive partials with a little inharmonicity, two strings a cent apart, soft felt attack, the upper
               partials quieter and shorter-lived the softer the note (velocity), a two-stage decay, a damper on release
  pad / drone  soft additive partials (1/k^2), three voices a few cents apart, slow breathing, a little dark air
  high note    a near-pure tone with a slow 4.5 Hz vibrato and a breathy band of noise: fragile, glassy
Home key C minor; the connection's motif C-Eb-G-F (up, up, a step back: reaching out) turns to E-flat major in
chapters 6-7 and to A-flat major at the end. No drums, nothing percussive but the felt of the piano. audio/SCORE.md
has the plan; audio/score/placements.json places these on the voice clock (audio/tools/mix.py plays them).
"""
import os
import subprocess
import sys

import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "audio/score")
RNG = np.random.default_rng(521)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


N = {n: i for i, n in enumerate(["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"])}


def m(name):
    """'Eb4' -> MIDI 63."""
    return N[name[:-1]] + 12 * (int(name[-1]) + 1)


def buf(sec):
    return np.zeros((int(sec * SR), 2), np.float64)


def add(b, x, t):
    i = int(round(t * SR))
    j = min(len(b), i + len(x))
    if j > i:
        b[i:j] += x[:j - i]


def pan(x, p):
    """p in -1..1, equal power."""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


# ------------------------------------------------------------------------------------------------------ instruments
def piano(note, vel=0.5, hold=None, ring=7.0):
    """One felt-piano note. hold: seconds until the damper (None: let it ring for `ring` s)."""
    f0 = hz(m(note) if isinstance(note, str) else note)
    dur = (hold + 0.5) if hold else ring
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(t)
    B = 0.00025 * (f0 / 261.6) ** 0.5
    t0 = 3.2 * (f0 / 261.6) ** -0.55                       # low notes ring longer
    for k in range(1, 40):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        a = k ** -1.4 * np.exp(-(k - 1) * (1.15 - vel) * 0.55)     # felt: soft notes have few upper partials
        tk = t0 / (1 + 0.35 * (k - 1))
        env = 0.62 * np.exp(-t / (0.32 * tk)) + 0.38 * np.exp(-t / (2.4 * tk))
        ph = RNG.uniform(0, 2 * np.pi)
        x += a * env * (np.sin(2 * np.pi * fk * t + ph) + 0.55 * np.sin(2 * np.pi * fk * 1.0006 * t + ph + 0.7))
    att = int(0.007 * SR)
    x[:att] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, att))
    th = RNG.standard_normal(int(0.03 * SR)) * np.exp(-np.arange(int(0.03 * SR)) / (0.006 * SR))   # the felt's thump
    th = lowpass(th, 900)
    x[:len(th)] += th * 0.08 * vel
    if hold:
        d = int(hold * SR)
        r = len(x) - d
        x[d:] *= np.exp(-np.arange(r) / (0.09 * SR))
    return x * vel / 6.0


def pad(notes, dur, att=3.0, rel=3.0, bright=1.0, breathe=0.06):
    t = np.arange(int(dur * SR)) / SR
    x = np.zeros((len(t), 2))
    for i, n in enumerate(notes):
        f0 = hz(m(n) if isinstance(n, str) else n)
        for v, c in enumerate((-4.0, 0.0, 4.5)):
            f = f0 * 2 ** (c / 1200)
            y = np.zeros_like(t)
            for k in range(1, 14):
                if k * f > 5000 * bright:
                    break
                y += (k ** -2.0) * np.exp(-(k - 1) * (0.5 / bright)) * np.sin(2 * np.pi * k * f * t + RNG.uniform(0, 6.28))
            lfo = 1 + 0.25 * np.sin(2 * np.pi * (breathe + 0.013 * v + 0.007 * i) * t + RNG.uniform(0, 6.28))
            x += pan(y * lfo, (v - 1) * 0.5)
    env = np.ones(len(t))
    a_, r_ = int(att * SR), int(rel * SR)
    env[:a_] = np.sin(np.linspace(0, np.pi / 2, a_)) ** 2
    env[-r_:] *= np.cos(np.linspace(0, np.pi / 2, r_)) ** 2
    return x * env[:, None] / (6.0 * max(1, len(notes)) ** 0.5)


def air(dur, lo=200, hi=2500):
    n = int(dur * SR)
    x = np.stack([bandpass(RNG.standard_normal(n), lo, hi), bandpass(RNG.standard_normal(n), lo, hi)], 1)
    return x / (np.abs(x).max() + 1e-9)


def high_note(note, dur, att=6.0, rel=6.0):
    f0 = hz(m(note))
    t = np.arange(int(dur * SR)) / SR
    vib = 2 ** ((3.0 / 1200) * np.sin(2 * np.pi * 4.5 * t) * np.clip(t / 4, 0, 1))
    ph = 2 * np.pi * np.cumsum(f0 * vib) / SR
    x = np.sin(ph) + 0.12 * np.sin(2 * ph + 0.4) + 0.03 * np.sin(3 * ph + 1.1)
    br = bandpass(RNG.standard_normal(len(t)), f0 * 0.8, f0 * 2.2) * 0.12
    y = x + br / (np.abs(br).max() + 1e-9) * 0.15
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * 0.05 * t + 1.0)
    env = np.ones(len(t)) * swell
    a_, r_ = int(att * SR), int(rel * SR)
    env[:a_] *= np.sin(np.linspace(0, np.pi / 2, a_)) ** 2
    env[-r_:] *= np.cos(np.linspace(0, np.pi / 2, r_)) ** 2
    return pan(y * env, 0.15) * 0.3


# ------------------------------------------------------------------------------------------------------ filters, room
def _fmask(n, fn):
    f = np.fft.rfftfreq(n, 1 / SR)
    return fn(f)


def lowpass(x, fc):
    X = np.fft.rfft(x)
    X *= _fmask(len(x), lambda f: 1 / np.sqrt(1 + (f / fc) ** 4))
    return np.fft.irfft(X, len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x)
    X *= _fmask(len(x), lambda f: 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4))
    return np.fft.irfft(X, len(x))


def room_ir(rt=2.6, pre=0.022):
    n = int((rt * 1.3) * SR)
    t = np.arange(n) / SR
    ir = np.zeros((n, 2))
    bands = [(20, 250, 1.15), (250, 1000, 1.0), (1000, 3000, 0.75), (3000, 7000, 0.5), (7000, 20000, 0.3)]
    for ch in range(2):
        noise = RNG.standard_normal(n)
        for lo, hi, k in bands:
            ir[:, ch] += bandpass(noise, lo, hi) * np.exp(-6.9 * t / (rt * k))
    d = int(pre * SR)
    ir = np.concatenate([np.zeros((d, 2)), ir[:-d]])
    for dt, g, side in ((0.011, 0.5, 0), (0.017, 0.45, 1), (0.029, 0.35, 0), (0.037, 0.3, 1)):   # a few early reflections
        ir[int(dt * SR), side] += g * np.abs(ir).max()
    return ir / np.sqrt((ir ** 2).sum(0)).max()


IR = None


def reverb(x, wet=0.32):
    global IR
    if IR is None:
        IR = room_ir()
    n = len(x) + len(IR)
    nf = 1 << (n - 1).bit_length()
    y = np.zeros((n, 2))
    for ch in range(2):
        y[:, ch] = np.fft.irfft(np.fft.rfft(x[:, ch], nf) * np.fft.rfft(IR[:, ch], nf), nf)[:n]
    dry = np.concatenate([x, np.zeros((len(IR), 2))])
    return dry * (1 - wet) + y * wet * 1.6


def fold(x, length):
    """Cut to `length` s, the ring past it added back onto the head: a seamless loop of exactly that length."""
    L = int(length * SR)
    y = x[:L].copy()
    tail = x[L:]
    while len(tail):
        k = min(L, len(tail))
        y[:k] += tail[:k]
        tail = tail[k:]
    return y


# ------------------------------------------------------------------------------------------------------ the cues
def cue_pulse():
    """01 / 08: a single subdued low pulse on C, 50 bpm, a low C-G drone faint under it. 48 s loop."""
    L, beat = 48.0, 60 / 50
    b = buf(L + 8)
    t = 0.0
    k = 0
    while t < L:
        x = piano("C2", 0.32, hold=0.9) + 0.6 * piano("C1", 0.25, hold=0.9)
        body = np.sin(2 * np.pi * hz(m("C2")) * np.arange(int(0.9 * SR)) / SR) * np.exp(-np.arange(int(0.9 * SR)) / (0.25 * SR)) * 0.05
        x[:len(body)] += body
        add(b, pan(x * (1.0 if k % 4 else 1.12), 0.0), t)
        t += beat
        k += 1
    b[:int(L * SR)] += pad(["C2", "G2"], L, att=0.01, rel=0.01, bright=0.5, breathe=0.05) * 0.35
    y = reverb(b, 0.28)
    return fold(y, L)


def cue_drone():
    """A held low drone: C2 and G2 with a faint Eb3 breathing in and out, dark air. 60 s loop."""
    L = 60.0
    x = pad(["C2", "G2"], L + 6, att=0.01, rel=0.01, bright=0.6, breathe=0.04)
    e = pad(["Eb3"], L + 6, att=0.01, rel=0.01, bright=0.5, breathe=0.03)
    t = np.arange(len(e)) / SR
    x += e * (0.35 + 0.35 * np.sin(2 * np.pi * t / L))[:, None]
    x += air(L + 6, 150, 1200) * 0.01
    y = reverb(x, 0.2)
    return fold(y[int(3 * SR):], L)


def cue_tick():
    """02: a sparse ticking texture: very short, damped high felt notes at uneven gaps (not a clock). 40 s loop."""
    L = 40.0
    b = buf(L + 8)
    notes = ["C6", "G5", "Eb6", "G5", "C6", "D6", "G5", "Bb5"]
    t, k = 0.4, 0
    gaps = [1.6, 2.1, 1.3, 2.6, 1.8, 1.4, 2.3, 1.9]
    while t < L - 1:
        add(b, pan(piano(notes[k % len(notes)], 0.28, hold=0.07), RNG.uniform(-0.5, 0.5)), t)
        t += gaps[k % len(gaps)]
        k += 1
    b[:int(L * SR)] += pad(["C3", "G3"], L, att=0.01, rel=0.01, bright=0.4) * 0.12
    return fold(reverb(b, 0.42), L)


def cue_rhythm():
    """04: a faint steady rhythm, low and muted (not a countdown): C3 C3 G2 C3 in quarters at 66 bpm. 58.2 s loop."""
    beat = 60 / 66
    bars = 16
    L = bars * 4 * beat
    b = buf(L + 8)
    pat = ["C3", "C3", "G2", "C3"]
    bass = ["C2", "C2", "Ab1", "Ab1", "Eb2", "Eb2", "Bb1", "Bb1"]
    for i in range(bars * 4):
        v = 0.30 if i % 4 == 0 else 0.22
        add(b, pan(piano(pat[i % 4], v, hold=beat * 0.45), -0.15), i * beat)
    for i in range(bars):
        add(b, pan(piano(bass[(i // 2) % len(bass)], 0.25, hold=4 * beat * 0.95), 0.1), i * 4 * beat)
    b[:int(L * SR)] += pad(["C3", "Eb3", "G3"], L, att=0.01, rel=0.01, bright=0.45) * 0.18
    return fold(reverb(b, 0.3), L)


def cue_high():
    """05: the fragile high note: a G5 held, a soft Ab5 rubbing in once, over a faint low C. 50 s (looped as it runs)."""
    L = 50.0
    x = high_note("G5", L, att=8, rel=0.01)
    y = high_note("Ab5", 12, att=5, rel=6) * 0.35
    add(x, y, 22.0)
    x += pad(["C3", "G3"], L, att=0.01, rel=0.01, bright=0.4) * 0.25
    return fold(reverb(x, 0.38), L)


MOTIF_Eb = [("Eb4", 0), ("G4", 1), ("Bb4", 2), ("Ab4", 3.5)]


def cue_cautious():
    """06: brighter but cautious: the motif in E-flat major, sparse, over a held Eb-Bb; every second phrase ends
    on C (the relative minor's doubt). 60.0 s loop (8 phrases of 7.5 s)."""
    L = 60.0
    b = buf(L + 8)
    beat = 60 / 64
    ends = ["Ab4", "C5", "Ab4", "G4"]
    for p in range(8):
        t0 = p * 7.5
        for i, (n, at) in enumerate(MOTIF_Eb):
            n = ends[p % 4] if i == 3 else n
            add(b, pan(piano(n, 0.36 if i < 3 else 0.3, ring=6.0), 0.1), t0 + at * beat)
        if p % 2:
            add(b, pan(piano("Eb3", 0.25, ring=6.0), -0.2), t0)
    b[:int(L * SR)] += pad(["Eb3", "Bb3"], L, att=0.01, rel=0.01, bright=0.6) * 0.22
    return fold(reverb(b, 0.33), L)


def cue_forward():
    """07: moving forward, grounded: a quiet eighth-note pulse on the low piano under Eb - Bb/D - Cm - Ab, the motif
    on top every two bars. 72 bpm; 53.3 s loop (16 bars)."""
    beat = 60 / 72
    bars = 16
    L = bars * 4 * beat
    b = buf(L + 8)
    prog = [("Eb2", ["Eb3", "G3", "Bb3"]), ("D2", ["D3", "F3", "Bb3"]), ("C2", ["C3", "Eb3", "G3"]), ("Ab1", ["Ab2", "C3", "Eb3"])]
    for bar in range(bars):
        root, ch = prog[(bar // 2) % 4]
        for e in range(8):
            add(b, pan(piano(root if e % 2 == 0 else root[:-1] + str(int(root[-1]) + 1), 0.2 if e % 4 else 0.26,
                             hold=beat * 0.4), -0.2), (bar * 4 + e / 2) * beat)
        if bar % 2 == 0:
            for i, (n, at) in enumerate(MOTIF_Eb):
                add(b, pan(piano(n, 0.32, ring=5.0), 0.15), (bar * 4 + at) * beat)
    for bar in range(0, bars, 2):
        root, ch = prog[(bar // 2) % 4]
        add(b, pad(ch, 8 * beat + 1.5, att=1.2, rel=1.5, bright=0.5) * 0.2, bar * 4 * beat)
    return fold(reverb(b, 0.3), L)


def cue_handoff():
    """07: one clean beat for each hand-off: a single low octave Bb, let ring. 7 s."""
    x = pan(piano("Bb2", 0.4, ring=7.0) + 0.7 * piano("Bb3", 0.32, ring=7.0), 0.0)
    return reverb(x, 0.35)[:int(7.0 * SR)]


def cue_swell():
    """09, only after 'found alive and brought to safety': Ab major opening to Eb major, rising slowly over 12 s,
    held, then thinning. 34 s, not looped."""
    L = 34.0
    a = pad(["Ab2", "Eb3", "Ab3", "C4", "Eb4"], 18.0, att=11.0, rel=5.0, bright=0.9, breathe=0.05)
    e = pad(["Eb2", "Bb2", "Eb3", "G3", "Bb3", "Eb4"], 20.0, att=5.0, rel=9.0, bright=0.85, breathe=0.05)
    b = buf(L + 2)
    add(b, a, 0.0)
    add(b, e, 13.0)
    for t, n in ((12.0, "C5"), (15.0, "Eb5"), (19.5, "Bb4")):
        add(b, pan(piano(n, 0.3, ring=7.0), 0.1), t)
    return reverb(b, 0.35)[:int(L * SR)]


def cue_neutral():
    """10: the neutral documentary bed: Cm - Ab - Eb - Bb, eight seconds each, no melody. 64 s loop."""
    L = 64.0
    b = buf(L + 10)
    for i, ch in enumerate([["C3", "G3", "Eb4"], ["Ab2", "Eb3", "C4"], ["Eb3", "Bb3", "G4"], ["Bb2", "F3", "D4"]] * 2):
        add(b, pad(ch, 10.0, att=3.0, rel=3.5, bright=0.55, breathe=0.04), i * 8.0)
    return fold(reverb(b, 0.25), L)


def cue_piano():
    """11-12: gentle piano: slow broken chords Ab - Eb/G - Fm - Cm at 60 bpm, the motif (now in A-flat) on top every
    second bar, very soft. 64 s loop."""
    beat = 1.0
    b = buf(64 + 9)
    prog = [["Ab2", "Eb3", "C4"], ["G2", "Eb3", "Bb3"], ["F2", "C3", "Ab3"], ["C3", "G3", "Eb4"]]
    motif = [("C5", 0), ("Eb5", 1), ("G5", 2), ("F5", 3.5)]
    for bar in range(16):
        ch = prog[bar % 4]
        for i, n in enumerate(ch):
            add(b, pan(piano(n, 0.3 - 0.03 * i, ring=6.5), -0.25 + 0.2 * i), (bar * 4 + i * 0.5) * beat)
        if bar % 4 == 1:
            for n, at in motif:
                add(b, pan(piano(n, 0.27, ring=6.0), 0.2), (bar * 4 + at) * beat)
    return fold(reverb(b, 0.36), 64.0)


def cue_last():
    """12: the last note: an A-flat chord low, then C5 alone, both left to decay naturally (no fade). 14 s."""
    b = buf(16)
    add(b, pan(piano("Ab1", 0.3, ring=14) + piano("Eb2", 0.26, ring=14) + piano("C3", 0.24, ring=14), -0.1), 0.0)
    add(b, pan(piano("C5", 0.3, ring=12), 0.15), 1.6)
    y = reverb(b, 0.38)[:int(15.5 * SR)]
    return y


CUES = {"pulse": cue_pulse, "drone": cue_drone, "tick": cue_tick, "rhythm": cue_rhythm, "high": cue_high,
        "cautious": cue_cautious, "forward": cue_forward, "handoff": cue_handoff, "swell": cue_swell,
        "neutral": cue_neutral, "piano": cue_piano, "last": cue_last}


def write(x, path):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (-3 / 20)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "flac",
                    "-sample_fmt", "s32", "-bits_per_raw_sample", "24", path],
                   input=np.ascontiguousarray(x, np.float64).tobytes(), check=True)


def main(ids):
    os.makedirs(OUT, exist_ok=True)
    for k, fn in CUES.items():
        if ids and k not in ids:
            continue
        x = fn()
        p = os.path.join(OUT, f"{k}.flac")
        write(x, p)
        print(f"{k}: {len(x) / SR:.1f} s -> {os.path.relpath(p, ROOT)}", flush=True)


CHECK = {"pulse": "a soft low heartbeat-like pulse, slow, dark", "drone": "a low dark sustained drone",
         "tick": "sparse soft high piano notes", "rhythm": "a soft low repeated piano rhythm",
         "high": "a fragile sustained high tone", "cautious": "a gentle soft piano melody, hopeful",
         "forward": "a gentle moving piano accompaniment", "handoff": "a single soft low piano note",
         "swell": "a slow warm swelling string pad", "neutral": "slow soft sustained chords, ambient",
         "piano": "gentle soft solo piano, reflective", "last": "a single soft piano chord ringing out"}
ALTS = ["drums and percussion", "a person singing", "a choir", "an electric guitar", "a ticking clock countdown"]


def check(ids):
    """earshot: each cue against what it should be and what it must not be (drums, voice, choir, a countdown)."""
    os.environ.setdefault("EARSHOT_THREADS", "2")
    import json
    from earshot import api
    rep = {}
    for k in CUES:
        if ids and k not in ids:
            continue
        f = os.path.join(OUT, f"{k}.flac")
        r = api.match(f, CHECK[k], alts=ALTS)
        rep[k] = {"check": CHECK[k], "alts": ALTS, "match": r}
        try:
            rep[k]["describe"] = api.describe(f)
        except Exception as e:
            rep[k]["describe"] = {"error": str(e)}
        print(k, json.dumps(r, default=str)[:300], flush=True)
        json.dump(rep, open(os.path.join(OUT, "check.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--check"]:
        check(sys.argv[2:])
    else:
        main(sys.argv[1:])
