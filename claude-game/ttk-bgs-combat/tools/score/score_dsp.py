#!/usr/bin/env python3
"""BGS fight score: the shared sound code of the bank builder (score_bank.py) and the renderer (score_render.py).
Adapted from TWELVE's tools/score_dsp.py (cines-engine, ai-film/twelve).

Everything runs at 48 kHz in float. A sampled note is built from a recorded note in the bank: its own attack, its
sustain extended by cross-faded segments of its own loop region when the note is longer than the recording, and
either its own recorded release (bow lifted, key let go) or a slow fade, then resampled once to the asked pitch.
Changed for this score: the room is a bright concert hall (TWELVE's dark church is kept as an option), and the hybrid
voices of an action score are synthesised here (sub hits, a noise-and-tone riser, a reverse swell), with a
true-peak limiter and loudness helpers for mastering.
"""
import math
import numpy as np
import soundfile as sf
import soxr
from scipy import signal

SR = 48000


# ---------------------------------------------------------------------------------------------- small helpers

def db(v):
    return 20.0 * math.log10(max(float(v), 1e-12))


def lin(d):
    return 10.0 ** (d / 20.0)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) if len(x) else 0.0


def as2d(x):
    x = np.asarray(x, dtype=np.float32)
    return x[:, None] if x.ndim == 1 else x


def to_stereo(x):
    x = as2d(x)
    return np.repeat(x, 2, axis=1) if x.shape[1] == 1 else x[:, :2]


def mono(x):
    x = as2d(x)
    return x.mean(axis=1)


def read(path, sr=SR):
    """any audio file as float32 (n, ch) at `sr`"""
    x, r = sf.read(path, always_2d=True, dtype='float32')
    if r != sr:
        x = soxr.resample(x, r, sr, quality='VHQ').astype(np.float32)
    return x


def write(path, x, subtype='PCM_16'):
    sf.write(path, as2d(x), SR, subtype=subtype, format='FLAC' if path.endswith('.flac') else None)


def varispeed(x, ratio):
    """play `ratio` times faster (and higher), like a tape or a sampler: the length becomes len / ratio"""
    if abs(ratio - 1.0) < 1e-9:
        return np.asarray(x, dtype=np.float32)
    return soxr.resample(np.asarray(x, dtype=np.float32), SR * ratio, SR, quality='VHQ').astype(np.float32)


def rcos(n):
    """raised-cosine rise 0 -> 1 over n samples"""
    if n <= 0:
        return np.ones(0, dtype=np.float32)
    return (0.5 - 0.5 * np.cos(np.pi * (np.arange(n) + 0.5) / n)).astype(np.float32)


def eqpow(n):
    """equal-power cross-fade pair (in, out) over n samples"""
    t = (np.arange(n) + 0.5) / max(n, 1)
    return np.sin(0.5 * np.pi * t).astype(np.float32)[:, None], np.cos(0.5 * np.pi * t).astype(np.float32)[:, None]


def fades(x, fin=0.0, fout=0.0, declick=0.002):
    x = as2d(x).copy()
    n = len(x)
    a = min(n, max(int(fin * SR), int(declick * SR)))
    b = min(n, max(int(fout * SR), int(declick * SR)))
    if a:
        x[:a] *= rcos(a)[:, None]
    if b:
        x[n - b:] *= rcos(b)[::-1][:, None]
    return x


def sos_filter(x, kind, fc, order=2):
    nyq = 0.5 * SR
    if kind == 'lowpass' and fc >= nyq * 0.98:
        return as2d(x)
    if kind == 'highpass' and fc <= 5:
        return as2d(x)
    sos = signal.butter(order, fc, btype=kind, fs=SR, output='sos')
    return signal.sosfilt(sos, as2d(x), axis=0).astype(np.float32)


def lowpass(x, fc, order=2):
    return sos_filter(x, 'lowpass', fc, order)


def highpass(x, fc, order=2):
    return sos_filter(x, 'highpass', fc, order)


def onepole_lp(x, fc):
    """a gentle 6 dB/octave darkening (a softer bow, a further player)"""
    if fc >= 0.45 * SR:
        return as2d(x)
    a = math.exp(-2.0 * math.pi * fc / SR)
    return signal.lfilter([1 - a], [1, -a], as2d(x), axis=0).astype(np.float32)


def pan_gains(pan):
    p = (min(1.0, max(-1.0, pan)) + 1.0) * 0.25 * math.pi
    return math.cos(p) * math.sqrt(2.0), math.sin(p) * math.sqrt(2.0)


def place(x, pan=0.0, width=1.0):
    """mono -> panned stereo (centre = the same level in both sides); stereo -> balance and width"""
    x = as2d(x)
    gl, gr = pan_gains(pan)
    if x.shape[1] == 1:
        return np.concatenate([x * gl, x * gr], axis=1)
    m = 0.5 * (x[:, 0] + x[:, 1]); s = 0.5 * (x[:, 0] - x[:, 1]) * width
    return np.stack([(m + s) * gl, (m - s) * gr], axis=1).astype(np.float32)


def env_db(x, hop_s=0.05):
    m = mono(x)
    hop = max(1, int(hop_s * SR))
    k = len(m) // hop
    if k == 0:
        return np.array([db(rms(m))])
    e = np.sqrt(np.mean(m[:k * hop].reshape(k, hop) ** 2, axis=1) + 1e-20)
    return 20 * np.log10(e)


def measure_pitch(x, lo_hz, hi_hz, t0=None, t1=None):
    """median f0 (as a fractional MIDI note) of the steady part, by pYIN"""
    import librosa
    m = mono(x)
    a = int((t0 or 0) * SR); b = int(t1 * SR) if t1 else len(m)
    seg = m[a:b]
    if len(seg) < SR // 4:
        return None
    seg = soxr.resample(seg, SR, 24000)
    fl = 4096 if lo_hz > 30 else 8192
    f0 = librosa.yin(seg, fmin=lo_hz, fmax=hi_hz, sr=24000, frame_length=fl, hop_length=512)
    f0 = f0[(f0 > lo_hz * 1.01) & (f0 < hi_hz * 0.99)]
    if len(f0) < 5:
        return None
    return float(librosa.hz_to_midi(np.median(f0)))


# ---------------------------------------------------------------------------------------------- the room

_IR_CACHE = {}


def _image_early(dims, src, lis, order, refl, n, seed, lp=5000.0):
    """early reflections of a shoebox room by the image-source method, one tap list per ear (a head apart); the
    direct sound is left to the dry path"""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 2))
    c = 343.0
    d0 = math.dist(src, lis)
    for ch, e in enumerate((-0.085, 0.085)):
        li = (lis[0], lis[1] + e, lis[2])
        for nx in range(-order, order + 1):
            for ny in range(-order, order + 1):
                for nz in range(-order, order + 1):
                    o = abs(nx) + abs(ny) + abs(nz)
                    if o == 0 or o > order:
                        continue
                    p = [k * L + (s_ if k % 2 == 0 else L - s_) for k, s_, L in zip((nx, ny, nz), src, dims)]
                    d = math.dist(p, li)
                    i = int((d - d0) / c * SR)
                    if 0 <= i < n:
                        out[i, ch] += refl ** o / d * rng.uniform(0.75, 1.0) * (1 if rng.random() < 0.85 else -1)
    return signal.sosfilt(signal.butter(1, lp, 'lowpass', fs=SR, output='sos'), out, axis=0)


def church_ir(rt=5.2, seed=7, length=None, predelay=0.035, lp=3800.0, hp=60.0, dims=(42.0, 17.0, 16.0),
              src=(9.0, 8.0, 3.0), lis=(31.0, 6.5, 1.7), order=5, refl=0.86, early_db=-2.0, scale=None,
              early_lp=5000.0):
    """A large stone church, dark: a stereo impulse response. The first reflections are worked out from the
    room's shape (a nave 42 x 17 x 16 m, the player near one end, the listener most of the way down; image
    sources to the fifth bounce, each bounce losing a little, darker with each); under them a diffuse tail of
    band-limited decaying noise, each octave with its own decay (the lows ring about `rt` s, the highs die early,
    as they do in stone and air), building up from `predelay` s. Low- and high-passed, unit energy per side, so a
    send of 1.0 gives a tail about as loud as the dry sound. The direct sound is the dry path's."""
    key = ('church', rt, seed, length, predelay, lp, hp, dims, src, lis, order, refl, early_db, tuple(scale or ()),
           early_lp)
    if key in _IR_CACHE:
        return _IR_CACHE[key]
    length = length or (rt * 1.25)
    n = int(length * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    edges = [20, 90, 180, 355, 710, 1400, 2800, 5600, 11000, 20000]
    scale = list(scale or [1.05, 1.05, 1.0, 0.92, 0.8, 0.62, 0.45, 0.28, 0.16])
    late = np.zeros((n, 2), dtype=np.float64)
    for ch in range(2):
        noise = rng.standard_normal(n)
        acc = np.zeros(n)
        for (lo, hi), s_ in zip(zip(edges[:-1], edges[1:]), scale):
            sos = signal.butter(2, [lo, hi], btype='bandpass', fs=SR, output='sos')
            acc += signal.sosfilt(sos, noise) * np.exp(-6.91 * t / (rt * s_))
        acc *= 1.0 - np.exp(-t / 0.03)
        late[:, ch] = acc
    pd = int(predelay * SR)
    late = np.concatenate([np.zeros((pd, 2)), late])[:n]
    late /= np.sqrt(np.sum(late ** 2, axis=0, keepdims=True)) + 1e-12
    early = _image_early(dims, src, lis, order, refl, n, seed, early_lp)
    k0, k1 = int(0.06 * SR), int(0.14 * SR)
    fade = np.ones(n); fade[k0:k1] = np.linspace(1, 0, k1 - k0); fade[k1:] = 0
    early *= fade[:, None]
    early /= np.sqrt(np.sum(early ** 2, axis=0, keepdims=True)) + 1e-12
    ir = late + lin(early_db) * early
    ir = signal.sosfilt(signal.butter(2, lp, 'lowpass', fs=SR, output='sos'), ir, axis=0)
    ir = signal.sosfilt(signal.butter(2, hp, 'highpass', fs=SR, output='sos'), ir, axis=0)
    ir /= np.sqrt(np.sum(ir ** 2, axis=0, keepdims=True)) + 1e-12
    ir = ir.astype(np.float32)
    _IR_CACHE[key] = ir
    return ir


REVERBS = {
    # the BGS score's one room: a bright concert hall, about 2.1 s in the mids, the lows a little longer, the top
    # end open (the highs still die before the lows, as in air); a shoebox 38 x 25 x 15 m, the orchestra on the
    # stage and the listener in the stalls, reflections to the fourth bounce
    'hall': dict(rt=2.1, seed=21, lp=11000.0, hp=38.0, predelay=0.022, dims=(38.0, 25.0, 15.0), src=(8.0, 12.5, 2.0),
                 lis=(22.0, 11.0, 1.4), order=4, refl=0.88, early_db=-1.0, early_lp=9000.0,
                 scale=[1.25, 1.2, 1.1, 1.02, 1.0, 0.93, 0.8, 0.62, 0.42]),
    'church': dict(rt=5.2, seed=7, lp=3800.0),
    'church_far': dict(rt=6.0, seed=8, lp=2600.0, predelay=0.05, lis=(39.0, 9.5, 1.7)),
    'room': dict(rt=0.8, seed=3, lp=7000.0, predelay=0.006, hp=90.0, dims=(7.0, 4.5, 3.0), src=(2.0, 2.0, 1.2),
                 lis=(5.2, 3.1, 1.6), order=4, refl=0.8, early_db=0.0),
}


def reverb_ir(name):
    if name in (None, 'none', 'dry'):
        return None
    p = dict(REVERBS[name])
    return church_ir(**p)


def convolve(x, ir):
    """true-stereo-ish: left through the IR's left side, right through its right side (mono goes through both)"""
    x = to_stereo(x)
    out = np.zeros((len(x) + len(ir) - 1, 2), dtype=np.float32)
    for c in range(2):
        out[:, c] = signal.oaconvolve(x[:, c], ir[:, c]).astype(np.float32)
    return out


# ---------------------------------------------------------------------------------------------- sampled notes

def analyse_sustain(x, min_loop_s=1.5):
    """where a sustained recording's steady part starts and ends: (loop_start_s, loop_end_s, release_at_s)"""
    e = env_db(x, 0.05)
    e = signal.medfilt(e, 5)
    hop = 0.05
    top = np.percentile(e[e > e.max() - 30], 75)
    on = np.flatnonzero(e >= top - 4.0)
    if len(on) == 0:
        n = len(x) / SR
        return 0.3 * n, 0.8 * n, 0.85 * n
    first, last = on[0] * hop, (on[-1] + 1) * hop
    ls, le = first + 0.3, last - 0.25
    if le - ls < min_loop_s:
        n = len(x) / SR
        ls, le = max(0.2, 0.25 * n), max(0.2 * n + min_loop_s, last - 0.1)
        le = min(le, n - 0.05)
    return round(ls, 3), round(le, 3), round(min(last, len(x) / SR - 0.05), 3)


def extend_loop(x, need, ls, le, rng, xf_s=0.6):
    """x (n, ch): continue its sustain to `need` samples by appending randomly chosen stretches of its own loop
    region [ls, le) (samples), each joined to the last with an equal-power cross-fade, so there is no click and no
    audible repeat. Returns the extended sustain (without the recording's own release)."""
    x = as2d(x)
    if need <= le:
        return x[:need]
    L_loop = le - ls
    k = int(min(xf_s * SR, L_loop / 3))
    y = np.zeros((need + 2 * L_loop + k, x.shape[1]), dtype=np.float32)
    y[:le] = x[:le]
    p = le
    target = rms(x[ls:le])
    while p < need:
        L = int(rng.uniform(0.55, 1.0) * (L_loop - k))
        L = max(L, k + 1)
        s = int(rng.integers(max(ls, k), max(max(ls, k) + 1, le - L)))
        seg = x[s - k:s + L].copy()
        g = target / (rms(seg) + 1e-9)
        seg *= float(min(lin(4), max(lin(-4), g)))
        fi, fo = eqpow(k)
        y[p - k:p] = y[p - k:p] * fo + seg[:k] * fi
        y[p:p + L] = seg[k:k + L]
        p += L
    return y[:need]


class Sample:
    def __init__(self, data, root, loop=None, release_at=None, sustain=True):
        self.data = as2d(data)
        self.root = float(root)                 # the note it sounds, in fractional MIDI (tuning included)
        self.loop = loop                        # (start_s, end_s) or None
        self.release_at = release_at            # seconds: where its own release begins
        self.sustain = sustain


def render_sample_note(smp, midi, dur, attack=0.0, release=0.5, rng=None, natural_release_max=1.2, xf_s=0.6):
    """one note from a recorded sample, `dur` s held then released, at `midi` (fractional allowed)"""
    rng = rng or np.random.default_rng(0)
    ratio = 2.0 ** ((midi - smp.root) / 12.0)
    x = smp.data
    off = int(dur * SR * ratio)                                  # note-off, in the recording's own samples
    rel = max(release, 0.0)
    if smp.sustain and smp.loop:
        ls, le = int(smp.loop[0] * SR), int(smp.loop[1] * SR)
        ra = int((smp.release_at or smp.loop[1]) * SR)
        if rel <= natural_release_max and smp.release_at:
            # the player's own release: cross-fade into the recording's tail at note-off
            xr = int(0.18 * SR)
            body = extend_loop(x[:ra], off + xr, ls, min(le, ra), rng, xf_s) if off + xr > ra else x[:off + xr]
            tail = x[max(0, ra - xr):]
            fi, fo = eqpow(xr)
            n_tail = len(tail)
            y = np.zeros((off + n_tail, x.shape[1]), dtype=np.float32)
            y[:off] = body[:off]
            y[off:off + xr] = body[off:off + xr] * fo + tail[:xr] * fi
            y[off + xr:off + n_tail] = tail[xr:]
            src = y
            env_rel_s = 0.0
        else:
            need = int((dur + rel) * SR * ratio) + 32
            src = extend_loop(x[:ra], need, ls, min(le, ra), rng, xf_s) if need > ra else x[:need]
            env_rel_s = rel
    else:
        need = int((dur + rel) * SR * ratio) + 32
        src = x[:need]
        env_rel_s = rel
    out = varispeed(src, ratio)
    n_dur = int(dur * SR)
    if env_rel_s > 0:
        n_end = min(len(out), n_dur + int(env_rel_s * SR))
        out = out[:n_end].copy()
        r = n_end - n_dur
        if r > 0:
            out[n_dur:n_end] *= rcos(r)[::-1][:, None]
    a = int(max(attack, 0.002) * SR)
    a = min(a, len(out))
    out[:a] *= rcos(a)[:, None]
    b = min(len(out), int(0.004 * SR))
    out[len(out) - b:] *= rcos(b)[::-1][:, None]
    return out


# ---------------------------------------------------------------------------------------------- music box

def _hash01(*vals):
    h = 2166136261
    for v in vals:
        for ch in repr(v).encode():
            h = ((h ^ ch) * 16777619) & 0xffffffff
    return h / 0xffffffff


def music_box_note(midi, vel=0.6, ring=None, seed=0):
    """A comb-and-pin music box tine, plucked by a pin: the tine's own bending modes (a clamped bar: 1, 6.27, 17.55,
    34.4 times the fundamental, each split into a slowly beating pair by the comb's base), a bright 2 ms pluck, the
    pin's tiny click, and the small wooden box it is screwed to. An old comb: every tine a few cents off, always the
    same few cents for the same note. Rings for 1 to 2.5 s by register."""
    f0 = 440.0 * 2 ** ((midi - 69) / 12.0)
    detune_c = (_hash01('mbtune', int(round(midi))) - 0.5) * 22.0           # +-11 cents, fixed per tine
    f0 *= 2 ** (detune_c / 1200.0)
    rng = np.random.default_rng(int(_hash01('mb', midi, seed) * 1e9))
    t60 = float(np.clip(2.4 * (523.25 / f0) ** 0.45, 0.9, 3.2))
    dur = ring or (t60 * 1.15 + 0.1)
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    modes = [(1.0, 1.0, 1.0), (6.267, 0.22 + 0.15 * vel, 0.16), (17.55, 0.06 + 0.06 * vel, 0.045), (34.39, 0.02 + 0.03 * vel, 0.02)]
    for k, (ratio, amp, tf) in enumerate(modes):
        f = f0 * ratio * (1 + rng.uniform(-0.004, 0.004) * (k > 0))
        if f > 0.45 * SR:
            continue
        tau = t60 * tf / 6.91
        split = rng.uniform(0.25, 0.9) * (1 if k == 0 else 2.0)
        ph = rng.uniform(0, 2 * np.pi, 2)
        e = np.exp(-t / tau)
        y += amp * e * (0.78 * np.sin(2 * np.pi * f * t + ph[0]) + 0.22 * np.sin(2 * np.pi * (f + split) * t + ph[1]))
    # the pluck: a very short bright burst as the pin lets the tine go
    m = int(0.004 * SR)
    burst = rng.standard_normal(m) * np.exp(-np.arange(m) / (0.0007 * SR))
    burst = signal.sosfilt(signal.butter(2, [2500, 9000], 'bandpass', fs=SR, output='sos'), burst)
    y[:m] += burst * 0.35 * (0.5 + vel)
    # the pin's click, a hair before the note (the pin catching the tine), very faint
    c = int(0.0015 * SR)
    click = rng.standard_normal(c) * np.hanning(c)
    click = signal.sosfilt(signal.butter(2, 3500, 'highpass', fs=SR, output='sos'), click)
    pre = int(0.012 * SR)
    y = np.concatenate([np.zeros(pre), y])
    y[:c] += click * 0.2
    # the pin dragging off the tip of the tine: a short gritty scrape just after the pluck, very quiet
    g = int(0.02 * SR)
    grit = rng.standard_normal(g) * np.exp(-np.arange(g) / (0.004 * SR))
    grit = signal.sosfilt(signal.butter(2, [1500, 6000], 'bandpass', fs=SR, output='sos'), grit)
    o = pre + int(0.005 * SR)
    y[o:o + g] += grit * 0.15
    # the box: a few short wooden resonances under the tine
    body = np.zeros(int(0.12 * SR)); tb = np.arange(len(body)) / SR
    for fb, tb60, g in [(310, 0.05, 1.0), (560, 0.04, 0.8), (930, 0.035, 0.6), (1480, 0.03, 0.45), (2350, 0.02, 0.3),
                        (3600, 0.015, 0.2)]:
        body += g * np.exp(-6.91 * tb / tb60) * np.sin(2 * np.pi * fb * tb + rng.uniform(0, 6.28))
    body /= np.sqrt(np.sum(body ** 2)) + 1e-12
    wet = signal.fftconvolve(y, body)[:len(y)]
    y = 0.8 * y + 0.35 * wet * (rms(y) / (rms(wet) + 1e-12))
    y = signal.sosfilt(signal.butter(1, 9500, 'lowpass', fs=SR, output='sos'), y)     # old metal, not glass
    y = signal.sosfilt(signal.butter(2, 180, 'highpass', fs=SR, output='sos'), y)
    a = int(0.25 * SR) + pre
    y = y / (rms(y[pre:a]) + 1e-12) * lin(-20)
    y = fades(y, 0, min(0.15, dur * 0.2))[:, 0]
    return y.astype(np.float32), pre / SR


# ---------------------------------------------------------------------------------------------- sub-bass

def sub_drone(midi, length, seed=0, beat_hz=None, harm_db=-26.0):
    """A sub-bass drone felt more than heard: two sines a fraction of a hertz apart (a slow beating about 8 dB deep
    every 4 to 9 s, like two organ pipes not quite in tune), a whisper of the octave so a small speaker can hint at it, and a slow drift in level.
    Normalised to -20 dBFS RMS."""
    f = 440.0 * 2 ** ((midi - 69) / 12.0)
    n = int(length * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    beat = beat_hz or rng.uniform(0.11, 0.23)
    ph = rng.uniform(0, 2 * np.pi, 4)
    y = np.sin(2 * np.pi * f * t + ph[0]) + 0.45 * np.sin(2 * np.pi * (f + beat) * t + ph[1])   # beats ~8 dB deep
    y += lin(harm_db) * np.sin(2 * np.pi * 2 * f * t + ph[2])
    drift = 1.0 + 0.18 * np.sin(2 * np.pi * rng.uniform(0.03, 0.06) * t + ph[3])
    y *= drift
    y = signal.sosfilt(signal.butter(2, 140, 'lowpass', fs=SR, output='sos'), y)
    y = y / (rms(y) + 1e-12) * lin(-20)
    return y.astype(np.float32)


# ---------------------------------------------------------------------------------------------- loops and beds

def loopify(x, xf_s=1.5):
    """make a recording seamless as a loop: its last `xf_s` s are cross-faded (equal power) over its first ones, and
    the result is that much shorter, so playing it end-to-start-to-end never jumps"""
    x = as2d(x)
    k = int(xf_s * SR)
    n = len(x) - k
    y = x[:n].copy()
    fi, fo = eqpow(k)
    y[:k] = x[:k] * fi + x[n:n + k] * fo
    return y


def tile(x, need, offset):
    """a seamless loop played from `offset` samples for `need` samples"""
    x = as2d(x)
    if len(x) == 0:
        return np.zeros((need, x.shape[1]), dtype=np.float32)
    reps = (offset % len(x) + need) // len(x) + 2
    big = np.concatenate([x] * reps, axis=0)
    o = offset % len(x)
    return big[o:o + need]


def true_peak(x):
    up = soxr.resample(as2d(x), SR, SR * 4, quality='HQ')
    return float(np.max(np.abs(up))) if len(up) else 0.0


def clicks(x, floor_db=-70.0):
    """crude click finder: the worst moments where the part of the signal above 6 kHz spikes, in dB against the
    whole signal's level around it (a click from a bad join reads above about -20 dB; a smooth bowed or sung tone
    stays below about -35 dB). Returns [(time s, dB), ...] for the worst five."""
    m = mono(x)
    hp = signal.sosfilt(signal.butter(4, 6000, 'highpass', fs=SR, output='sos'), m)
    loc = np.sqrt(np.maximum(signal.filtfilt([1 - 0.9995], [1, -0.9995], m.astype(np.float64) ** 2), 0) + 1e-20)
    loc = np.maximum(loc, lin(floor_db))
    score = 20 * np.log10(np.abs(hp) / loc + 1e-12)
    idx = []
    order = np.argsort(score)[::-1]
    for i in order:
        if all(abs(i - j) > SR // 10 for j in idx):
            idx.append(i)
        if len(idx) == 5:
            break
    return [(round(i / SR, 3), round(float(score[i]), 1)) for i in idx]


# ---------------------------------------------------------------------------------------------- hybrid voices

def sub_hit(midi=26, length=1.6, drop=12.0, seed=0, click_db=-18.0):
    """An action score's sub hit: a sine that falls `drop` semitones onto `midi` over its first 60 ms (the punch),
    then holds and decays (about 1 s to -40 dB), a trace of the second harmonic so a small speaker hears it, and a
    2 ms click on top for the transient. Normalised to -14 dBFS peak-window RMS (as the struck samples)."""
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    t = np.arange(n) / SR
    f_end = 440.0 * 2 ** ((midi - 69) / 12.0)
    f = f_end * 2 ** ((drop / 12.0) * np.exp(-t / 0.022))
    ph = 2 * np.pi * np.cumsum(f) / SR + rng.uniform(0, 2 * np.pi)
    env = np.exp(-t / 0.28) * (1 - np.exp(-t / 0.0015))
    y = np.sin(ph) * env + lin(-16) * np.sin(2 * ph) * env
    c = int(0.003 * SR)
    click = rng.standard_normal(c) * np.exp(-np.arange(c) / (0.0006 * SR))
    click = signal.sosfilt(signal.butter(2, [900, 5000], 'bandpass', fs=SR, output='sos'), click)
    y[:c] += click * lin(click_db) * 6
    y = np.tanh(1.6 * y) / np.tanh(1.6)
    y = signal.sosfilt(signal.butter(2, 900, 'lowpass', fs=SR, output='sos'), y)
    y = fades(y, 0.0, 0.08)[:, 0]
    return (y / (_peak_rms(y) + 1e-12) * lin(-14)).astype(np.float32)


def riser(length=2.0, midi=62, seed=0, noise=0.6, tone=0.5):
    """A riser that ends at its last sample (put its end on the hit): band-passed noise whose band climbs from
    300 Hz to 8 kHz, under three saw-like voices a fifth and an octave apart gliding up an octave onto `midi`,
    both swelling (an exponential crescendo, the last 10 % at full). Stereo (the noise decorrelated per side).
    Normalised to -20 dBFS RMS over its last half second."""
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    t = np.arange(n) / SR
    k = t / length
    out = np.zeros((n, 2))
    # noise: a moving band, block by block (a 10 ms hop is smooth enough for a sweep)
    hop = int(0.01 * SR)
    for ch in range(2):
        w = rng.standard_normal(n)
        y = np.zeros(n)
        zi = None
        for i in range(0, n, hop):
            fc = 300.0 * (8000.0 / 300.0) ** (k[min(i, n - 1)] ** 1.4)
            sos = signal.butter(2, [fc / 1.6, min(fc * 1.6, 0.45 * SR)], 'bandpass', fs=SR, output='sos')
            if zi is None:
                zi = signal.sosfilt_zi(sos) * 0.0
            y[i:i + hop], zi = signal.sosfilt(sos, w[i:i + hop], zi=zi)
        out[:, ch] = y * noise
    f_end = 440.0 * 2 ** ((midi - 69) / 12.0)
    glide = 2 ** (-(1 - k) ** 1.6)                                      # an octave below, gliding up onto the note
    tones = np.zeros(n)
    for mult, amp, det in ((1.0, 1.0, 0.0), (1.5, 0.5, 0.003), (2.0, 0.45, -0.002), (0.5, 0.6, 0.001)):
        ph = 2 * np.pi * np.cumsum(f_end * mult * (1 + det) * glide) / SR + rng.uniform(0, 6.28)
        # a band-limited saw from its first eight partials
        for h in range(1, 9):
            if f_end * mult * h * 2 < 0.45 * SR:
                tones += amp * np.sin(h * ph) / h
    tones = signal.sosfilt(signal.butter(2, 3500, 'lowpass', fs=SR, output='sos'), tones)
    out += (tones * tone / (rms(tones) + 1e-12) * rms(out[:, 0]))[:, None] * np.array([[0.9, 1.1]])
    swell = (np.exp(4.0 * np.minimum(k / 0.9, 1.0)) - 1) / (np.e ** 4 - 1)
    out *= swell[:, None]
    out = fades(out, 0.05, 0.004)
    tail = out[-int(0.5 * SR):]
    return (out / (rms(tail) + 1e-12) * lin(-20)).astype(np.float32)


_SAW = {}


def _saw_table(f0, size=4096, top_hz=9000.0):
    """one cycle of a band-limited saw for a fundamental of f0 (its partials stop under top_hz), cached by pitch"""
    k = max(1, int(top_hz / max(f0, 1.0)))
    if k not in _SAW:
        x = np.arange(size) / size
        h = np.arange(1, k + 1)[:, None]
        _SAW[k] = (np.sin(2 * np.pi * h * x) / h).sum(axis=0).astype(np.float32) * (2 / np.pi)
    return _SAW[k]


def _osc(table, f, n, phase0=0.0):
    """read a one-cycle table at frequency f (Hz, scalar or per sample), linear interpolation"""
    size = len(table)
    ph = (phase0 + np.cumsum(np.broadcast_to(np.asarray(f, np.float64), (n,))) / SR) % 1.0
    i = ph * size
    i0 = i.astype(np.int64) % size
    fr = (i - np.floor(i)).astype(np.float32)
    return table[i0] * (1 - fr) + table[(i0 + 1) % size] * fr


def synth_bass(midi, dur, vel=0.8, seed=0, bright=1.0):
    """The hybrid pulse under the orchestra: two band-limited saws a few cents either side of the note (their mean is
    the note: tuning stays exact) and a sine an octave down, plucked: a low-pass that closes from bright to dark in
    about 90 ms, a 2 ms attack, a 35 ms release after `dur`, a little saturation for bite. Mono, normalised to
    -14 dBFS peak-window RMS at vel 1 (as the struck samples)."""
    rng = np.random.default_rng(seed)
    f = 440.0 * 2 ** ((midi - 69) / 12.0)
    n = int((dur + 0.04) * SR)
    t = np.arange(n) / SR
    tab = _saw_table(f)
    y = 0.5 * (_osc(tab, f * 2 ** (6 / 1200), n, rng.uniform()) + _osc(tab, f * 2 ** (-6 / 1200), n, rng.uniform()))
    y = y + 0.55 * np.sin(2 * np.pi * (f / 2) * t + rng.uniform(0, 6.28))
    hi = sos_filter(y, 'lowpass', min(0.45 * SR, (900 + 2600 * vel) * bright), 2)[:, 0]
    lo = sos_filter(y, 'lowpass', 260.0, 2)[:, 0]
    e = np.exp(-t / 0.09)
    y = hi * e + lo * (1 - e)
    amp = np.minimum(1.0, t / 0.002) * np.where(t < dur, 1.0, np.exp(-(t - dur) / 0.012))
    y = np.tanh(1.8 * y * amp) / np.tanh(1.8)
    y = fades(y, 0.0, 0.004)[:, 0]
    return (y / (_peak_rms(y) + 1e-12) * lin(-14)).astype(np.float32)


def hybrid_hit(midi=38, length=1.2, seed=0, crack=1.0):
    """A designed hit for the cuts: a sine body falling an octave onto `midi` in 25 ms, a 1.5-6 kHz noise crack that
    dies in 25 ms (`crack` scales it: 0 leaves the 1-4 kHz band to the effects), three inharmonic metal partials
    ringing 0.3 s, saturated together. Starts on its first sample. Mono, -14 dBFS peak-window RMS."""
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    t = np.arange(n) / SR
    f_end = 440.0 * 2 ** ((midi - 69) / 12.0)
    fb = f_end * 2 ** (np.exp(-t / 0.025))
    body = np.sin(2 * np.pi * np.cumsum(fb) / SR) * np.exp(-t / 0.16)
    noise = rng.standard_normal(n)
    noise = signal.sosfilt(signal.butter(2, [1500, 6000], 'bandpass', fs=SR, output='sos'), noise)
    noise *= np.exp(-t / 0.025) * crack * 1.4
    ring = sum(a * np.sin(2 * np.pi * f_end * 4 * r * t + rng.uniform(0, 6.28)) for r, a in
               ((1.0, 0.16), (2.76, 0.09), (5.4, 0.05))) * np.exp(-t / 0.3)
    y = body + noise + ring
    y = np.tanh(1.4 * y) / np.tanh(1.4)
    y = fades(y, 0.0, 0.06)[:, 0]
    return (y / (_peak_rms(y) + 1e-12) * lin(-14)).astype(np.float32)


def kick(midi=33, length=0.35, seed=0, click=1.0):
    """The hybrid kick under the stage theme's drums: a sine falling two octaves onto `midi` in 30 ms and dying in
    about 0.2 s, a 2 ms click on top (`click` scales it), saturated. Starts on its first sample. Mono, normalised to
    -14 dBFS peak-window RMS."""
    rng = np.random.default_rng(seed)
    n = int(length * SR)
    t = np.arange(n) / SR
    f_end = 440.0 * 2 ** ((midi - 69) / 12.0)
    f = f_end * 2 ** (2.0 * np.exp(-t / 0.03))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09) * (1 - np.exp(-t / 0.0004))
    c = int(0.002 * SR)
    ck = rng.standard_normal(c) * np.exp(-np.arange(c) / (0.0004 * SR))
    ck = signal.sosfilt(signal.butter(2, [1500, 7000], 'bandpass', fs=SR, output='sos'), ck)
    y[:c] += ck * 0.5 * click
    y = np.tanh(1.5 * y) / np.tanh(1.5)
    y = fades(y, 0.0, 0.03)[:, 0]
    return (y / (_peak_rms(y) + 1e-12) * lin(-14)).astype(np.float32)


def hat(length=0.06, seed=0, tone=1.0):
    """A closed hi-hat (or, longer, an open one): noise over 7 kHz with a metallic band near 10 kHz, an instant
    attack and an exponential decay over `length`. Air for the drive; nothing in the voice's band. Mono, -14 dBFS
    peak-window RMS."""
    rng = np.random.default_rng(seed)
    n = int((length + 0.03) * SR)
    t = np.arange(n) / SR
    w = rng.standard_normal(n)
    y = signal.sosfilt(signal.butter(4, 7000, 'highpass', fs=SR, output='sos'), w)
    y += tone * 0.6 * signal.sosfilt(signal.butter(2, [9000, 11500], 'bandpass', fs=SR, output='sos'), w)
    y *= np.exp(-t / (length / 3.5))
    y = fades(y, 0.0, 0.01)[:, 0]
    return (y / (_peak_rms(y, 0.01) + 1e-12) * lin(-14)).astype(np.float32)


def reverse_swell(x, length=None, ir=None, wet=1.0):
    """A sound's reverberated tail, reversed: swells up from nothing and ends on the attack's moment (put the end on
    the hit). `x` is a struck sample (a crash, a hit, a chord); it is put through the hall and turned round."""
    y = as2d(x)
    if ir is not None:
        y = to_stereo(y) * (1 - wet) + convolve(y, ir)[:len(y) + len(ir) - 1] * wet if wet < 1 else convolve(y, ir)
    y = y[::-1].copy()
    if length:
        n = int(length * SR)
        y = y[-n:] if len(y) >= n else np.pad(y, ((n - len(y), 0), (0, 0)))
    y = fades(y, min(0.3, len(y) / SR / 3), 0.003)
    tail = y[-int(0.25 * SR):]
    return (y / (rms(tail) + 1e-12) * lin(-20)).astype(np.float32)


def _peak_rms(x, win_s=0.05):
    m = mono(x).astype(np.float64)
    w = max(1, int(win_s * SR))
    if len(m) < w:
        return rms(m)
    c = np.cumsum(np.concatenate([[0.0], m ** 2]))
    return float(np.sqrt(np.max((c[w:] - c[:-w]) / w)))


peak_rms = _peak_rms


# ---------------------------------------------------------------------------------------------- mastering

def glue(x, threshold_db=-18.0, ratio=2.0, attack_s=0.012, release_s=0.18, knee_db=6.0):
    """a gentle bus compressor (RMS-ish detector on the stereo max, soft knee), the mix's glue"""
    x = as2d(x).astype(np.float32)
    det = np.max(np.abs(x), axis=1).astype(np.float64)
    # a 5 ms RMS detector, then attack/release smoothing in dB (block-wise, 1 ms, fast enough in numpy)
    hop = int(0.001 * SR)
    k = len(det) // hop
    blocks = np.sqrt(np.mean(det[:k * hop].reshape(k, hop) ** 2, axis=1) + 1e-20)
    lv = 20 * np.log10(blocks + 1e-12)
    over = lv - threshold_db
    gr = np.where(over <= -knee_db / 2, 0.0,
                  np.where(over >= knee_db / 2, over * (1 - 1 / ratio),
                           (1 - 1 / ratio) * (over + knee_db / 2) ** 2 / (2 * knee_db)))
    a = math.exp(-1.0 / (attack_s * 1000)); r = math.exp(-1.0 / (release_s * 1000))
    g = np.empty_like(gr); e = 0.0
    for i, v in enumerate(gr):
        c = a if v > e else r
        e = c * e + (1 - c) * v
        g[i] = e
    gain = np.repeat(10 ** (-g / 20), hop)
    gain = np.concatenate([gain, np.full(len(det) - len(gain), gain[-1] if len(gain) else 1.0)])
    return (x * gain[:, None]).astype(np.float32)


def limit(x, ceiling_db=-1.5, lookahead_s=0.002, release_s=0.08):
    """a look-ahead brick-wall limiter on the true peak (4x oversampled): the gain needed to keep every
    inter-sample peak under `ceiling_db`, held over the look-ahead, released smoothly, applied with the look-ahead
    delay so the gain is down before the peak arrives. Returns the limited signal (same length)."""
    x = as2d(x).astype(np.float32)
    up = soxr.resample(x, SR, SR * 4, quality='HQ')
    pk = np.max(np.abs(up), axis=1)
    n = len(x)
    pk = np.max(pk[:n * 4].reshape(n, 4), axis=1) if len(pk) >= n * 4 else np.pad(pk, (0, n * 4 - len(pk))).reshape(n, 4).max(1)
    ceil = lin(ceiling_db) * 0.995
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    la = max(1, int(lookahead_s * SR))
    # hold the lowest gain over the look-ahead window (a running minimum, by a sliding window of size la)
    from scipy.ndimage import minimum_filter1d
    held = minimum_filter1d(need, size=2 * la + 1, mode='nearest')
    rel = math.exp(-1.0 / (release_s * SR))
    g = np.empty_like(held); e = 1.0
    for i, v in enumerate(held):
        e = v if v < e else rel * e + (1 - rel) * v
        g[i] = e
    # a short smoothing so the gain never steps (2 ms raised cosine)
    w = np.hanning(la * 2 + 1); w /= w.sum()
    g = np.minimum(np.convolve(g, w, mode='same'), held)
    return (x * g[:, None]).astype(np.float32)


def loudness(x):
    import pyloudnorm as pyln
    return float(pyln.Meter(SR).integrated_loudness(as2d(x).astype(np.float64)))


def master(x, lufs=-16.0, ceiling_db=-1.5, glue_db=None, tries=4):
    """one gain to `lufs` integrated, the limiter at `ceiling_db` true peak, repeated until both hold (the limiter
    takes a little loudness off, the next pass gives it back)"""
    y = as2d(x).astype(np.float32)
    if glue_db is not None:
        y = glue(y, glue_db)
    for _ in range(tries):
        L = loudness(y)
        y = y * lin(lufs - L)
        y = limit(y, ceiling_db)
        if abs(loudness(y) - lufs) < 0.15 and true_peak(y) <= lin(ceiling_db + 0.05):
            break
    return y
